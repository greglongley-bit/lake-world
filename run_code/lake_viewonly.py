"""Brings the lake world's public page back up for watching ONLY, after the run has ended (for example after a power cut).
Starts the world from the run's last saved picture and the watch-only front door. It never calls an AI model, never spends
money and never writes to the run's turn or state files. Started by lake_runner.py when the run has already ended.
Usage: python lake_viewonly.py --name long1 [--delay 300]"""
import os, sys, re, time, subprocess, pathlib, argparse, datetime

HERE = pathlib.Path(__file__).resolve().parent
os.chdir(HERE)
ap = argparse.ArgumentParser()
ap.add_argument("--name", default="long1")
ap.add_argument("--delay", type=int, default=300)
A, _ = ap.parse_known_args()
RUN = HERE / ("run_" + A.name)
WORLD_PORT, PROXY_PORT, OWNER_PORT = 8090, 8091, 8092
NT = os.name == "nt"
procs = []
# the run-only copy of the picture history (never written to); falls back to the full file if it is missing
HIST = RUN / "world_history_run.bin"
if not HIST.exists():
    HIST = RUN / "world_history.bin"


def say(msg):
    line = "[%s] %s" % (datetime.datetime.now().strftime("%a %d %H:%M:%S"), msg)
    print(line, flush=True)
    try:
        with open("viewonly.log", "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


def start():
    snap = RUN / "snap.json"
    if not snap.exists():
        say("no saved picture (%s) to show; stopping" % snap)
        sys.exit(1)
    if NT:
        subprocess.run(["taskkill", "/F", "/IM", "clawblox.exe"], capture_output=True)
        try:
            out = subprocess.run(["netstat", "-ano", "-p", "tcp"], capture_output=True, text=True).stdout
            for line in out.splitlines():
                parts = line.split()
                if len(parts) >= 5 and parts[3] == "LISTENING" and any(parts[1].endswith(":%d" % p) for p in (PROXY_PORT, WORLD_PORT, OWNER_PORT)):
                    if parts[4] != str(os.getpid()):
                        subprocess.run(["taskkill", "/F", "/PID", parts[4]], capture_output=True)
        except Exception:
            pass
        time.sleep(1)
        try:
            import ctypes
            ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)  # keep the computer awake
        except Exception:
            pass
    for f in ("engine.log", "engine-err.log", "token.txt"):
        try:
            os.remove(f)
        except Exception:
            pass
    exe = str(HERE / ("clawblox.exe" if NT else "clawblox"))
    env = dict(os.environ, WORLD_OPERATOR_TOKEN="tok-" + str(int(time.time())))
    nowin = 0x08000000 if NT else 0
    procs.append(subprocess.Popen([exe, "run", str(HERE / "world"), "--port", str(WORLD_PORT), "--resume", str(snap)],
                                  stdout=open("engine.log", "w"), stderr=open("engine-err.log", "w"), env=env, creationflags=nowin))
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
        say("the world did not start (see engine.log and engine-err.log)")
        return False
    open("token.txt", "w").write("spectator_token=" + tok)
    procs.append(subprocess.Popen([sys.executable, "lake_proxy.py", "--listen", str(PROXY_PORT), "--world", str(WORLD_PORT),
                                   "--history", str(HIST), "--defs", str(RUN / "world_defs.json"), "--no-record",
                                   "--delay", str(A.delay), "--owner-listen", str(OWNER_PORT)],
                                  stdout=open("proxy.log", "w"), stderr=subprocess.STDOUT, creationflags=nowin))
    say("VIEW ONLY: world and public page started (no AI models, no cost)")
    return True


def stop():
    for p in procs:
        try:
            p.terminate()
        except Exception:
            pass
    procs.clear()


# only ONE watch-only page may run at a time. Two of them fight (each stops the other's world on start), which takes the
# public page down. A second copy waits here quietly and takes over only if the first one goes away.
import socket
_lock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
if NT:
    try:
        _lock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
    except Exception:
        pass
_told = False
while True:
    try:
        _lock.bind(("127.0.0.1", 8093))
        _lock.listen(1)
        break
    except OSError:
        if not _told:
            say("another watch-only page is already running; standing by")
            _told = True
        time.sleep(60)

try:
    while True:
        if start():
            while all(p.poll() is None for p in procs):
                time.sleep(30)
            say("a part stopped; restarting both")
        stop()
        time.sleep(20)
except KeyboardInterrupt:
    stop()
