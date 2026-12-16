"""Keeps the lake run going on its own.
Waits until the start time in lake_autostart.txt, starts lake_longrun.py, and if it ever stops
before it has properly finished, starts it again (it resumes from its last save).
Started by the Windows task called LakeRun (and kept alive by the LakeWatchdog task)."""
import os, sys, time, subprocess, datetime, collections

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
NT = os.name == "nt"
DEFAULT_ARGS = "--name long1 --hours 30 --limit 250 --model-cap 40 --delay 300 --no-browser"


def log(msg):
    try:
        if os.path.exists("runner.log") and os.path.getsize("runner.log") > 500000:
            os.replace("runner.log", "runner.log.old")
        with open("runner.log", "a", encoding="utf-8") as f:
            f.write("[%s] %s\n" % (datetime.datetime.now().strftime("%a %d %H:%M:%S"), msg))
    except Exception:
        pass


def start_time():
    try:
        return datetime.datetime.strptime(open("lake_autostart.txt", encoding="utf-8").read().strip().splitlines()[0][:16], "%Y-%m-%d %H:%M")
    except Exception:
        return None


def get_args():
    try:
        a = open("lake_args.txt", encoding="utf-8").read().split()
        if a:
            return a
    except Exception:
        pass
    return DEFAULT_ARGS.split()


def run_name(a):
    return a[a.index("--name") + 1] if "--name" in a else "run1"


def ended(name):
    try:
        return "Run ended" in open(os.path.join("run_" + name, "run.log"), encoding="utf-8", errors="ignore").read()
    except Exception:
        return False


def main():
    if NT:
        os.system("title LAKE RUN - leave this window alone (it keeps the run going)")
    st = start_time()
    if st and datetime.datetime.now() < st:
        log("waiting until %s" % st)
        srv = None
        try:
            import hold_page  # shows a 'starting soon' page on the public link while we wait
            srv = hold_page.serve(int(os.environ.get("LAKE_HOLD_PORT", "8091")))
            log("holding page %s" % ("is up" if srv else "could not start"))
        except Exception as e:
            log("holding page error: %s" % e)
        while datetime.datetime.now() < st:
            time.sleep(20)
        if srv:
            try:
                srv.shutdown()
                srv.server_close()
            except Exception:
                pass
    starts = collections.deque(maxlen=10)
    while True:
        a = get_args()
        name = run_name(a)
        if ended(name):
            # the run is over: keep the public page up for watching only (no AI models, no cost)
            log("run %s has ended; starting the watch-only page" % name)
            flags = 0x08000000 if NT else 0
            out = open("long_console.log", "a", encoding="utf-8")
            open("runner.pid", "w").write(str(os.getpid()))
            p = subprocess.Popen([sys.executable, "lake_viewonly.py", "--name", name], cwd=HERE, stdout=out, stderr=subprocess.STDOUT, creationflags=flags)
            rc = p.wait()
            log("watch-only page exited with code %s; starting it again in 30s" % rc)
            time.sleep(30)
            continue
        if os.path.exists("STOP") and not os.path.isdir("run_" + name):
            log("STOP file present before the run began; leaving it alone")
        recent = [t for t in starts if time.time() - t < 3600]
        if len(recent) >= 6:
            log("ALERT: 6 restarts in the last hour, pausing 15 minutes")
            open("lake_ALERT.txt", "w").write("Too many restarts at %s\n" % datetime.datetime.now())
            time.sleep(900)
        starts.append(time.time())
        cmd = [sys.executable, "lake_longrun.py"] + a
        log("starting: %s" % " ".join(cmd[1:]))
        flags = 0x08000000 if NT else 0
        out = open("long_console.log", "a", encoding="utf-8")
        p = subprocess.Popen(cmd, cwd=HERE, stdout=out, stderr=subprocess.STDOUT, creationflags=flags)
        open("runner.pid", "w").write(str(os.getpid()))
        rc = p.wait()
        log("lake_longrun exited with code %s" % rc)
        if ended(name):
            log("run %s ended properly" % name)
            return
        if NT:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
        time.sleep(20)


try:
    main()
except KeyboardInterrupt:
    pass
