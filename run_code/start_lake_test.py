"""Private test of the lake world page (no AI models are called, nothing costs money).

It starts the world, starts the watch-only front door, then replays the recorded run so there is something to look at.
Open http://localhost:8091/ in a browser. Open it in a second window (or a private window) to see the
"watching now" and "total visitors" numbers go up.
"""
import json, os, re, subprocess, sys, time, threading, urllib.request, webbrowser

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
SPEED = float(sys.argv[1]) if len(sys.argv) > 1 else 3.0
WORLD_PORT, PROXY_PORT = 8090, 8091
B = "http://127.0.0.1:%d" % WORLD_PORT
MODELS = ['Haiku 5.5', 'GPT-6 Luna', 'DeepSeek V4 Flash', 'Qwen3.8 Flash', 'Gemini 3.5 Flash-Lite', 'GLM 5.3 Flash', 'Sonnet 5.5',
          'GPT-6.1 Sol', 'DeepSeek V4 Pro', 'Qwen3.8 Max', 'Gemini 3.8 Flash', 'GLM 5.3']
ACT = ('MoveTo', 'Jump', 'Stop', 'Pickup', 'Place', 'Throw', 'Fish', 'Read', 'Raise', 'Dig', 'Plant')
procs = []
NOWIN = 0x08000000 if os.name == 'nt' else 0


def stop_all():
    for p in procs:
        try:
            p.terminate()
        except Exception:
            pass


def http(method, path, sess=None, body=None):
    h = {"Content-Type": "application/json"}
    if sess:
        h["X-Session"] = sess
    r = urllib.request.Request(B + path, data=json.dumps(body).encode() if body is not None else None, headers=h, method=method)
    return json.loads(urllib.request.urlopen(r, timeout=20).read() or b"{}")


def main():
    if os.name == 'nt':
        subprocess.run(["taskkill", "/F", "/IM", "clawblox.exe"], capture_output=True)
        # also stop any old front door left running from an earlier launch (it would block the new one)
        try:
            out = subprocess.run(["netstat", "-ano", "-p", "tcp"], capture_output=True, text=True).stdout
            for line in out.splitlines():
                parts = line.split()
                if len(parts) >= 5 and parts[3] == "LISTENING" and (parts[1].endswith(":%d" % PROXY_PORT) or parts[1].endswith(":%d" % WORLD_PORT)):
                    if parts[4] != str(os.getpid()):
                        subprocess.run(["taskkill", "/F", "/PID", parts[4]], capture_output=True)
        except Exception:
            pass
        time.sleep(1)
    for f in ("engine.log", "engine-err.log", "token.txt"):
        try:
            os.remove(f)
        except Exception:
            pass
    exe = os.path.join(HERE, "clawblox.exe" if os.name == 'nt' else "clawblox")
    env = dict(os.environ, WORLD_OPERATOR_TOKEN="test-only")
    procs.append(subprocess.Popen([exe, "run", os.path.join(HERE, "world"), "--port", str(WORLD_PORT)],
                                  stdout=open("engine.log", "w"), stderr=open("engine-err.log", "w"), env=env, creationflags=NOWIN))
    tok = None
    for _ in range(90):
        time.sleep(1)
        try:
            m = re.search(r"spectator_token=([a-f0-9-]+)", open("engine.log").read() + open("engine-err.log").read())
        except Exception:
            m = None
        if m:
            tok = m.group(1)
            break
    if not tok:
        print("The world did not start. Please send me the files engine.log and engine-err.log from this folder.")
        return
    open("token.txt", "w").write("spectator_token=" + tok)
    procs.append(subprocess.Popen([sys.executable, "lake_proxy.py", "--listen", str(PROXY_PORT), "--world", str(WORLD_PORT)],
                                  stdout=open("proxy.log", "w"), stderr=subprocess.STDOUT, creationflags=NOWIN))
    time.sleep(2)
    sess = []
    for i in range(1, 13):
        sess.append(http("POST", "/join?name=Resident%d" % i)["session"])
    events = [json.loads(l) for l in open("events.jsonl", encoding="utf8") if l.strip()]
    events = sorted([e for e in events if e.get("model") in MODELS and e.get("action")], key=lambda e: e["t"])
    print("")
    print("=" * 60)
    print("READY. Open this address in your browser:")
    print("      http://localhost:%d/" % PROXY_PORT)
    print("(Opening it for you now.) To test the visitor counters, open the")
    print("same address in a second window, or a private/incognito window.")
    print("The residents you will see are a replay of the recorded run.")
    print("Close this window to switch everything off.")
    print("=" * 60)
    try:
        webbrowser.open("http://localhost:%d/" % PROXY_PORT)
    except Exception:
        pass
    t0 = time.time()
    for e in events:
        wait = e["t"] / SPEED - (time.time() - t0)
        if wait > 0:
            time.sleep(wait)
        i = MODELS.index(e["model"])
        try:
            if e["action"] == "Chat":
                http("POST", "/chat", sess[i], {"content": str(e.get("content", ""))[:500]})
            elif e["action"] in ACT:
                http("POST", "/input", sess[i], {"type": e["action"], "data": e.get("data") or {}})
        except Exception:
            pass
    print("The replay has finished. The page stays up so you can keep testing. Close this window to stop.")
    while True:
        time.sleep(60)


try:
    main()
except KeyboardInterrupt:
    pass
finally:
    stop_all()
