"""Watch-only front door for the lake world.

Sits between the public internet and the world's own server. It lets people WATCH (the 3D page and the chat feed)
and nothing else: joining, sending actions, resetting and so on are blocked. It also counts how many people are
watching right now and how many different visitors there have been in total (a random id kept in the viewer's own
browser; no names, no IP addresses are stored).

Usage:  python3 lake_proxy.py [--listen 8091] [--world 8090] [--token-file token.txt] [--stats lake_stats.json]
"""
import argparse, base64, datetime, gzip, json, os, re, socket, struct, threading, time, zlib, http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qsl, urlencode

ap = argparse.ArgumentParser()
ap.add_argument("--listen", type=int, default=8091)
ap.add_argument("--world", type=int, default=8090)
ap.add_argument("--token-file", default="token.txt")
ap.add_argument("--stats", default="lake_stats.json")
ap.add_argument("--bind", default="127.0.0.1")
ap.add_argument("--history", default="")
ap.add_argument("--delay", type=int, default=0, help="seconds the public page runs behind the real world")
ap.add_argument("--owner-listen", type=int, default=0, help="second port with NO delay, for the owner (this computer only)")
ap.add_argument("--defs", default="")
ap.add_argument("--no-record", action="store_true", help="serve the saved history only; do not record new frames (used after a run has ended)")
A = ap.parse_args()

ALLOWED_GET = ("/spectate/", "/renderer", "/assets", "/static", "/ui/", "/favicon")
HOP = {"connection", "keep-alive", "proxy-authenticate", "proxy-authorization", "te", "trailers", "transfer-encoding", "upgrade", "content-length"}
LOCK = threading.Lock()
try:
    STATS = json.load(open(A.stats))
except Exception:
    STATS = {"ids": {}}
LAST = {}  # id -> last ping time (only in memory)
STARTED = time.time()


def token():
    try:
        t = open(A.token_file).read().strip()
        return t.split("=", 1)[1] if "=" in t else t
    except Exception:
        return ""


def with_token(path):
    u = urlsplit(path)
    q = dict(parse_qsl(u.query, keep_blank_values=True))
    if "spectator_token" not in q and token():
        q["spectator_token"] = token()
    return u.path + ("?" + urlencode(q) if q else "")


def allowed_get(path):
    p = urlsplit(path).path
    return p == "/" or any(p.startswith(x) for x in ALLOWED_GET)


def save():
    tmp = A.stats + ".tmp"
    json.dump(STATS, open(tmp, "w"))
    import os
    os.replace(tmp, A.stats)


def counts():
    now = time.time()
    with LOCK:
        watching = sum(1 for t in LAST.values() if now - t < 30)
        return {"watching": watching, "total": len(STATS["ids"])}


# ---------------------------------------------------------------------------------------------
# Recorder: keeps the last few hours of the world (one picture per second) so viewers can scrub back.
# It watches the world exactly like a viewer does, and keeps the pictures in memory (nothing is written to disk).
# ---------------------------------------------------------------------------------------------
HIST = []          # compressed pictures, one per second
HDEFS = {}         # entity id -> full description (looks), as first seen
HLOCK = threading.Lock()
HSTART = [0]
HW = []            # wall-clock time (ms) of each picture
IID = [None]       # the world instance id


def _rd(sock, buf, n):
    while len(buf[0]) < n:
        d = sock.recv(65536)
        if not d:
            raise EOFError
        buf[0] += d
    r = buf[0][:n]
    buf[0] = buf[0][n:]
    return r


def _ws_messages(port, path):
    s = socket.create_connection(("127.0.0.1", port), timeout=10)
    key = base64.b64encode(os.urandom(16)).decode()
    s.sendall(("GET %s HTTP/1.1\r\nHost: 127.0.0.1:%d\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: %s\r\nSec-WebSocket-Version: 13\r\n\r\n" % (path, port, key)).encode())
    buf = [b""]
    while b"\r\n\r\n" not in buf[0]:
        d = s.recv(4096)
        if not d:
            raise EOFError
        buf[0] += d
    head, rest = buf[0].split(b"\r\n\r\n", 1)
    if b" 101 " not in head.split(b"\r\n")[0]:
        raise EOFError
    buf[0] = rest
    s.settimeout(30)
    msg = b""
    while True:
        b1, b2 = _rd(s, buf, 2)
        l = b2 & 127
        if l == 126:
            l = struct.unpack(">H", _rd(s, buf, 2))[0]
        elif l == 127:
            l = struct.unpack(">Q", _rd(s, buf, 8))[0]
        data = _rd(s, buf, l)
        op = b1 & 15
        if op == 8:
            raise EOFError
        if op in (1, 2, 0):
            msg += data
            if b1 & 128:
                yield msg
                msg = b""


def _r3(v):
    return [round(x, 3) for x in v]


def load_history():
    # reload what was saved before a restart
    if A.defs and os.path.exists(A.defs):
        try:
            for k, v in json.load(open(A.defs)).items():
                HDEFS[int(k) if str(k).isdigit() else k] = v
        except Exception:
            pass
    if A.history and os.path.exists(A.history):
        try:
            with open(A.history, "rb") as f:
                while True:
                    h = f.read(4)
                    if len(h) < 4:
                        break
                    n = struct.unpack(">I", h)[0]
                    b = f.read(n)
                    if len(b) < n:
                        break
                    HIST.append(b)
                    HW.append(json.loads(zlib.decompress(b))["w"])
            if HIST:
                HSTART[0] = json.loads(zlib.decompress(HIST[0]))["w"]
        except Exception:
            pass


def recorder():
    hf = open(A.history, "ab") if A.history else None
    ndefs = [len(HDEFS)]
    lastdefs = [time.time()]
    while True:
        try:
            cur = {"ents": {}, "players": [], "status": "playing", "tick": 0}
            nextsnap = 0
            tk = token()
            for raw in _ws_messages(A.world, "/spectate/ws?spectator_token=" + tk):
                try:
                    j = json.loads(raw)
                except Exception:
                    continue
                if "players" not in j or "entities" not in j:
                    continue
                if j.get("type") == "spectator_delta":
                    for e in j["entities"]:
                        i = e.get("id")
                        if "add" in e:
                            cur["ents"][i] = e["add"]
                            with HLOCK:
                                HDEFS[i] = e["add"]
                        elif "rm" in e:
                            cur["ents"].pop(i, None)
                        elif i in cur["ents"]:
                            if "p" in e:
                                cur["ents"][i]["position"] = e["p"]
                            if "r" in e:
                                cur["ents"][i]["rotation"] = e["r"]
                else:
                    cur["ents"] = {e["id"]: e for e in j["entities"]}
                    with HLOCK:
                        for e in j["entities"]:
                            HDEFS[e["id"]] = e
                if j.get("instance_id"):
                    IID[0] = j["instance_id"]
                cur["players"] = j["players"]
                cur["status"] = j.get("game_status", "playing")
                cur["tick"] = j.get("tick", 0)
                now = time.time()
                if now >= nextsnap:
                    nextsnap = now + 1.0
                    pl = []
                    for p in cur["players"]:
                        a = p.get("attributes") or {}
                        pl.append({"id": p.get("id"), "name": p.get("name"), "position": _r3(p["position"]), "root_part_id": p.get("root_part_id"),
                                   "health": p.get("health", 100), "humanoid_state": p.get("humanoid_state"),
                                   "attributes": {k: v for k, v in a.items() if not k.startswith("View")}})
                    ents = [[i, _r3(e["position"]), _r3([x for row in e["rotation"] for x in row]) if e.get("rotation") else None] for i, e in cur["ents"].items() if e.get("position")]
                    snap = {"w": int(now * 1000), "tick": cur["tick"], "st": cur["status"], "pl": pl, "e": ents}
                    blob = zlib.compress(json.dumps(snap, separators=(",", ":")).encode(), 6)
                    with HLOCK:
                        if not HIST:
                            HSTART[0] = snap["w"]
                        HIST.append(blob)
                        HW.append(snap["w"])
                    if hf:
                        hf.write(struct.pack(">I", len(blob)) + blob)
                        hf.flush()
                    if A.defs and time.time() - lastdefs[0] > 30 and len(HDEFS) != ndefs[0]:
                        lastdefs[0] = time.time()
                        ndefs[0] = len(HDEFS)
                        try:
                            with HLOCK:
                                data = json.dumps({str(i): e for i, e in HDEFS.items()})
                            open(A.defs + ".tmp", "w").write(data)
                            os.replace(A.defs + ".tmp", A.defs)
                        except Exception:
                            pass
        except Exception:
            pass
        time.sleep(2)


import bisect


def _visible(delay):
    # number of pictures old enough to be shown (older than `delay` seconds)
    if delay <= 0:
        return len(HIST)
    return bisect.bisect_right(HW, int(time.time() * 1000) - delay * 1000)


def hist_info(delay=0):
    with HLOCK:
        return {"count": _visible(delay), "start": HSTART[0], "delay": delay, "iid": IID[0]}


def hist_frames(frm, n, delay=0):
    with HLOCK:
        cap = _visible(delay)
        frm = max(0, frm)
        blobs = HIST[frm:min(frm + n, cap)]
    return {"first": frm, "frames": [json.loads(zlib.decompress(b)) for b in blobs]}


def hist_defs():
    with HLOCK:
        out = {}
        for i, e in HDEFS.items():
            d = {k: v for k, v in e.items() if k not in ("position", "rotation")}
            out[str(i)] = d
        return out


# ---- speed-ups for lots of viewers: shared answers are made once and reused, and big answers are squashed ----
RC = {}            # key -> (expires, content_type, raw bytes, gzipped bytes or None)
RC_LOCK = threading.Lock()


def rc_get(key):
    with RC_LOCK:
        e = RC.get(key)
        if e and e[0] > time.time():
            return e
    return None


def rc_put(key, ttl, ctype, raw):
    with RC_LOCK:
        if len(RC) > 400:
            now = time.time()
            for k in [k for k, v in RC.items() if v[0] < now]:
                RC.pop(k, None)
            if len(RC) > 400:
                RC.clear()
        e = [time.time() + ttl, ctype, raw, None]
        RC[key] = e
        return e


def squashable(ctype):
    c = (ctype or "").lower()
    return "json" in c or c.startswith("text/") or "javascript" in c or "xml" in c or "svg" in c


# the viewer code and replay blocks get saved by browsers for hours; a per-launch tag in their addresses stops an old run's data being reused
CACHE_BUST_JS = ("(function(){var V='7',T='__TAG__';var of=window.fetch;window.fetch=function(i,o){try{var u=typeof i==='string'?i:((i&&i.url)||'');if(typeof i==='string'&&u.indexOf('/lake-history/frames')>=0&&u.indexOf('r='+T)<0){return of.call(this,u+(u.indexOf('?')>=0?'&':'?')+'r='+T,o)}if(u.indexOf('/renderer/manifest')>=0&&u.indexOf('v='+V)<0){var nu=u+(u.indexOf('?')>=0?'&':'?')+'v='+V;return of.call(this,nu,o).then(function(r){return r.clone().text().then(function(t){try{var j=JSON.parse(t);if(j.entry_url&&j.entry_url.indexOf('v=')<0){j.entry_url+='?v='+V;t=JSON.stringify(j)}}catch(e){}return new Response(t,{status:r.status,headers:{'content-type':'application/json'}})})})}}catch(e){}return of.apply(this,arguments)}})();".replace('__TAG__', str(int(time.time())))).encode()

class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "lake-proxy"

    def log_message(self, *a):
        pass

    def send_body(self, code, body, ctype, cc="no-store", entry=None, extra=()):
        ae = (self.headers.get("Accept-Encoding") or "").lower()
        enc = False
        if len(body) >= 600 and "gzip" in ae and squashable(ctype):
            if entry is not None:
                if entry[3] is None:
                    entry[3] = gzip.compress(entry[2], 5)
                body = entry[3]
            else:
                body = gzip.compress(body, 5)
            enc = True
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        for k, v in extra:
            self.send_header(k, v)
        if enc:
            self.send_header("Content-Encoding", "gzip")
        self.send_header("Vary", "Accept-Encoding")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", cc)
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, code, obj, key=None, ttl=0, cc="no-store"):
        if key is not None:
            e = rc_get(key)
            if e is None:
                e = rc_put(key, ttl, "application/json", json.dumps(obj, separators=(",", ":")).encode())
            return self.send_body(code, e[2], e[1], cc, e)
        return self.send_body(code, json.dumps(obj).encode(), "application/json", cc)

    def deny(self, code=403):
        self.send_json(code, {"error": "not allowed"})

    def do_POST(self):
        if urlsplit(self.path).path != "/lake-stats/ping":
            n = int(self.headers.get("Content-Length") or 0)
            if n:
                self.rfile.read(min(n, 100000))
            return self.deny(403)
        n = min(int(self.headers.get("Content-Length") or 0), 2000)
        try:
            vid = str(json.loads(self.rfile.read(n) or b"{}").get("id", ""))
        except Exception:
            vid = ""
        if not re.fullmatch(r"[A-Za-z0-9-]{8,64}", vid):
            return self.deny(400)
        with LOCK:
            new = vid not in STATS["ids"]
            if new:
                STATS["ids"][vid] = int(time.time())
            LAST[vid] = time.time()
        if new:
            with LOCK:
                save()
        self.send_json(200, counts())

    def do_GET(self):
        path = self.path
        u = urlsplit(path)
        if u.path == "/lake-stats":
            return self.send_json(200, counts())
        if u.path == "/lake-history/info":
            return self.send_json(200, hist_info(self.server.delay))
        if u.path == "/lake-history/defs":
            e = rc_get("defs")
            if e is None:
                e = rc_put("defs", 5, "application/json", json.dumps(hist_defs(), separators=(",", ":")).encode())
            return self.send_body(200, e[2], e[1], "no-store", e)
        if u.path == "/lake-history/frames":
            q = dict(parse_qsl(u.query))
            try:
                frm, n = int(q.get("from", 0)), max(1, min(int(q.get("n", 30)), 120))
                with HLOCK:
                    cap = _visible(self.server.delay)
                key = ("fr", frm, n, cap)
                e = rc_get(key)
                if e is None:
                    e = rc_put(key, 600, "application/json", json.dumps(hist_frames(frm, n, self.server.delay), separators=(",", ":")).encode())
                done = (max(0, frm) + n) <= cap  # a full block of the past never changes
                return self.send_body(200, e[2], e[1], "public, max-age=120" if done else "no-store", e)
            except Exception:
                return self.deny(400)
        if not allowed_get(path):
            return self.deny(404)
        if self.server.delay > 0:
            # the public page runs behind real time: no live picture feed, and the chat is held back the same amount
            if u.path.startswith("/spectate/ws"):
                return self.deny(404)
            if u.path.startswith("/spectate/") and u.path != "/spectate/chat/messages":
                return self.deny(404)
            if u.path == "/spectate/chat/messages":
                return self.delayed_chat(path)
        # the page needs the viewing token in its address so its own scripts can read the chat feed
        if u.path == "/" and "spectator_token" not in u.query and token():
            self.send_response(302)
            self.send_header("Location", "/?spectator_token=" + token())
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if (self.headers.get("Upgrade") or "").lower() == "websocket":
            return self.tunnel(with_token(path))
        try:
            cacheable = not u.path.startswith("/spectate/")
            # pictures, scripts and styles can be kept for 5 minutes by browsers and by Cloudflare; the page itself never
            shared = "public, max-age=300" if (cacheable and u.path != "/" and not u.path.endswith((".html", ".htm")) and not u.path.startswith("/renderer")) else "no-store"
            if cacheable:
                e = rc_get(("static", path))
                if e is not None:
                    return self.send_body(200, e[2], e[1], shared, e)
            c = http.client.HTTPConnection("127.0.0.1", A.world, timeout=30)
            hdrs = {k: v for k, v in self.headers.items() if k.lower() not in HOP and k.lower() not in ("host", "accept-encoding")}
            hdrs["Host"] = "127.0.0.1:%d" % A.world
            c.request("GET", with_token(path), headers=hdrs)
            r = c.getresponse()
            body = r.read()
            ctype = r.getheader("Content-Type") or "application/octet-stream"
            if r.status == 200 and u.path == "/" and "text/html" in ctype:
                # cache-buster: Cloudflare keeps the viewer code for 4 hours, so ask for it under a new address each version
                body = body.replace(b"<head>", b"<head><script>" + CACHE_BUST_JS + b"</script>", 1)
            if r.status == 200 and cacheable and len(body) < 8000000:
                e = rc_put(("static", path), 300, ctype, body)
                return self.send_body(200, body, ctype, shared, e)
            if r.status == 200:
                return self.send_body(200, body, ctype, "no-store")
            self.send_response(r.status)
            for k, v in r.getheaders():
                if k.lower() not in HOP and k.lower() not in ("cache-control", "etag", "last-modified", "expires"):
                    self.send_header(k, v)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        except Exception:
            self.deny(502)

    def delayed_chat(self, path):
        e = rc_get(("chat", path))
        if e is not None:
            return self.send_body(200, e[2], e[1], "no-store", e)
        try:
            c = http.client.HTTPConnection("127.0.0.1", A.world, timeout=30)
            c.request("GET", with_token(path), headers={"Host": "127.0.0.1:%d" % A.world})
            r = c.getresponse()
            data = json.loads(r.read())
        except Exception:
            return self.deny(502)
        limit = time.time() - self.server.delay
        keep = []
        for m in data.get("messages", []):
            try:
                t = re.sub(r"(\.\d{1,9})", "", str(m.get("created_at", "")))
                ts = datetime.datetime.fromisoformat(t.replace("Z", "+00:00")).timestamp()
            except Exception:
                continue
            if ts <= limit:
                keep.append(m)
        data["messages"] = keep
        return self.send_json(200, data, key=("chat", path), ttl=2)

    def tunnel(self, path):
        try:
            up = socket.create_connection(("127.0.0.1", A.world), timeout=10)
        except Exception:
            return self.deny(502)
        lines = ["GET %s HTTP/1.1" % path, "Host: 127.0.0.1:%d" % A.world]
        for k, v in self.headers.items():
            if k.lower() not in ("host",):
                lines.append("%s: %s" % (k, v))
        up.sendall(("\r\n".join(lines) + "\r\n\r\n").encode())
        cl = self.connection
        up.settimeout(None); cl.settimeout(None)
        def pump(a, b):
            try:
                while True:
                    d = a.recv(65536)
                    if not d:
                        break
                    b.sendall(d)
            except Exception:
                pass
            for s in (a, b):
                try:
                    s.shutdown(socket.SHUT_RDWR)
                except Exception:
                    pass
        t = threading.Thread(target=pump, args=(up, cl), daemon=True); t.start()
        pump(cl, up)
        self.close_connection = True

    def do_PUT(self): self.deny(405)
    def do_DELETE(self): self.deny(405)
    def do_PATCH(self): self.deny(405)


class S(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 128
    delay = 0


load_history()
if not A.no_record:
    threading.Thread(target=recorder, daemon=True).start()
else:
    # no recorder to learn the world's id from, so read it from the world's own start-up log
    try:
        _m = re.search(r"(?:Restored|Created|instance)[^0-9a-f]{0,20}([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})", open("engine-err.log", errors="ignore").read() + open("engine.log", errors="ignore").read(), re.I)
        IID[0] = _m.group(1) if _m else "3b264939-6e4e-455e-af33-2441f9d1d88d"
    except Exception:
        IID[0] = "3b264939-6e4e-455e-af33-2441f9d1d88d"
print("Watch-only front door on %s:%d (page runs %d s behind) -> world on 127.0.0.1:%d" % (A.bind, A.listen, A.delay, A.world), flush=True)
pub = S((A.bind, A.listen), H)
pub.delay = A.delay
if A.owner_listen:
    own = S(("127.0.0.1", A.owner_listen), H)
    own.delay = 0
    threading.Thread(target=own.serve_forever, daemon=True).start()
    print("Owner live view (no delay, this computer only) on 127.0.0.1:%d" % A.owner_listen, flush=True)
pub.serve_forever()
