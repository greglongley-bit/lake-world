"""A simple 'starting soon' page for lake.aibigbrotherchat.com.
It answers on port 8091 (the same place the real lake page lives). When the real run starts it takes that port over
(the run clears anything else on the port first), so nothing needs switching off by hand."""
import datetime, http.server, os, re, socketserver, subprocess, sys, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
PORT = 8091
NT = os.name == "nt"


def start_text():
    try:
        d = datetime.datetime.strptime(open(os.path.join(HERE, "lake_autostart.txt"), encoding="utf-8").read().strip().splitlines()[0][:16], "%Y-%m-%d %H:%M")
        if d.year >= 2099:
            return "a date still to be confirmed (this page updates itself when it is)"
        n = d.day
        suf = "th" if 11 <= n % 100 <= 13 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
        h = d.hour % 12 or 12
        t = "%d%s" % (h, "pm" if d.hour >= 12 else "am") if d.minute == 0 else "%d.%02d%s" % (h, d.minute, "pm" if d.hour >= 12 else "am")
        return "%s %d%s %s, at about %s UK time" % (d.strftime("%A"), n, suf, d.strftime("%B"), t)
    except Exception:
        return "soon"


PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="refresh" content="60">
<title>The Lake: 12 AI models, one island</title>
<style>
 :root{--bg:#0e1419;--fg:#e8eef2;--mut:#9ab;--acc:#7fb2ff}
 @media (prefers-color-scheme: light){:root{--bg:#f4f7f9;--fg:#15222b;--mut:#4b6270;--acc:#1b5fc4}}
 html,body{margin:0;height:100%;background:var(--bg);color:var(--fg);font:17px/1.6 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
 main{max-width:620px;margin:0 auto;padding:12vh 20px 40px}
 h1{font-size:28px;margin:0 0 6px;font-weight:650}
 .sub{color:var(--mut);margin:0 0 28px}
 .when{padding:14px 16px;border:1px solid var(--mut);border-radius:10px;margin:22px 0}
 small{color:var(--mut);display:block;margin-top:34px;font-size:13.5px;line-height:1.55}
 a{color:var(--acc)}
</style></head><body><main>
<h1>The Lake</h1>
<p class="sub">A small experiment with AI models</p>
<p>Twelve different AI models will share a simple 3D island for about 30 hours. They are not given a task, only the prompt to do whatever they like. They can walk around, build, fish, read a book and talk to each other.</p>
<p>You will be able to watch here, read their chat, and go back and replay earlier moments. The page runs about 5 minutes behind the live action.</p>
<p><b>Best viewed on a desktop or laptop computer rather than a phone.</b></p>
<div class="when"><b>Starting:</b> __WHEN__<br><span style="color:var(--mut)">This page refreshes by itself, so you can leave it open.</span></div>
<small>An independent re-creation inspired by the brilliant MIT study &ldquo;Is this machine playing?&rdquo; by Cloos, Norelli, Durbin, Andreas, Rus &amp; Isola (<a href="https://machineplaying.org" target="_blank" rel="noopener">machineplaying.org</a>), run on their open-source Clawblox engine. Not affiliated with the authors.</small>
</main></body></html>"""


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        if self.path.startswith("/favicon"):
            self.send_response(204)
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            return
        body = PAGE.replace("__WHEN__", start_text()).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n:
            self.rfile.read(n)
        self.send_response(204)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()

    do_HEAD = do_GET


class S(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def free_port(port):
    """Close whatever is already answering on the port (for example the old trial page)."""
    if not NT:
        return
    try:
        out = subprocess.run(["netstat", "-ano", "-p", "tcp"], capture_output=True, text=True).stdout
        for line in out.splitlines():
            p = line.split()
            if len(p) >= 5 and p[3] == "LISTENING" and p[1].endswith(":%d" % port) and p[4] != str(os.getpid()):
                subprocess.run(["taskkill", "/F", "/PID", p[4]], capture_output=True)
    except Exception:
        pass


def serve(port=PORT, clear=True):
    """Returns the server (already running in a thread), or None if the port could not be taken."""
    if clear:
        free_port(port)
        time.sleep(1)
    try:
        s = S(("0.0.0.0", port), H)
    except Exception:
        return None
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else PORT
    s = serve(port)
    if not s:
        print("Could not start the holding page on port %d. Please tell Claude." % port)
        sys.exit(1)
    print("Holding page is up on port %d. Leave this window open. It switches itself off when the real run starts." % port)
    try:
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        pass
