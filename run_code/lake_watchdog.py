"""Runs every 5 minutes (Windows task LakeWatchdog). Makes sure the runner is alive, restarts a frozen run,
and writes lake_health.json so Claude can check on things from a distance."""
import os, sys, json, time, subprocess, datetime, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
NT = os.name == "nt"
NOW = datetime.datetime.now()


def log(msg):
    try:
        if os.path.exists("watchdog.log") and os.path.getsize("watchdog.log") > 500000:
            os.replace("watchdog.log", "watchdog.log.old")
        with open("watchdog.log", "a", encoding="utf-8") as f:
            f.write("[%s] %s\n" % (NOW.strftime("%a %d %H:%M:%S"), msg))
    except Exception:
        pass


def args():
    try:
        a = open("lake_args.txt", encoding="utf-8").read().split()
        if a:
            return a
    except Exception:
        pass
    return "--name long1".split()


def start_time():
    try:
        return datetime.datetime.strptime(open("lake_autostart.txt", encoding="utf-8").read().strip().splitlines()[0][:16], "%Y-%m-%d %H:%M")
    except Exception:
        return None


def runner_pids():
    me = os.getpid()
    out = []
    try:
        if NT:
            r = subprocess.run(["powershell", "-NoProfile", "-Command",
                                "Get-CimInstance Win32_Process | Where-Object { $_.Name -like 'python*' -and $_.CommandLine -like '*lake_runner.py*' } | ForEach-Object { $_.ProcessId }"],
                               capture_output=True, text=True, timeout=60)
            out = [int(x) for x in r.stdout.split() if x.isdigit()]
        else:
            r = subprocess.run(["pgrep", "-f", "lake_runner.py"], capture_output=True, text=True)
            out = [int(x) for x in r.stdout.split() if x.isdigit()]
    except Exception as e:
        log("could not list processes: %s" % e)
        return None
    return [p for p in out if p != me]


def kill_tree(pid):
    if NT:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)], capture_output=True)
        subprocess.run(["taskkill", "/F", "/IM", "clawblox.exe"], capture_output=True)
    else:
        subprocess.run(["pkill", "-f", "lake_longrun.py"], capture_output=True)
        subprocess.run(["kill", str(pid)], capture_output=True)
        subprocess.run(["pkill", "-x", "clawblox"], capture_output=True)
        subprocess.run(["pkill", "-f", "lake_proxy.py"], capture_output=True)


def launch_runner():
    if NT:
        r = subprocess.run(["schtasks", "/run", "/tn", "LakeRun"], capture_output=True, text=True)
        log("started LakeRun task: %s" % (r.stdout + r.stderr).strip()[:150])
    else:
        subprocess.Popen([sys.executable, "lake_runner.py"], cwd=HERE, stdout=open("long_console.log", "a"), stderr=subprocess.STDOUT)
        log("started runner (test mode)")



def ensure_chatroom():
    """Keeps the finished chat room's page data (api.aibigbrotherchat.com, port 8000) up after a power cut.
    Only acts while the file KEEP_CHATROOM_UP exists in the ai-community folder. The room is paused at its
    spending cap, so starting it serves the history and makes no AI calls."""
    room = os.path.dirname(HERE)
    if not NT or not os.path.exists(os.path.join(room, "KEEP_CHATROOM_UP")):
        return
    try:
        out = subprocess.run(["netstat", "-ano", "-p", "tcp"], capture_output=True, text=True, timeout=60).stdout
        up = any(len(p) >= 4 and p[3] == "LISTENING" and p[1].endswith(":8000") for p in (l.split() for l in out.splitlines()))
        if up:
            return
        cmdline = 'cmd /c ""%s" community.py run --live --share >> chatroom_console.log 2>&1"' % sys.executable
        ps = "Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{CommandLine='%s'; CurrentDirectory='%s'} | Select-Object -ExpandProperty ReturnValue" % (cmdline.replace("'", "''"), room.replace("'", "''"))
        r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, timeout=90)
        log("chat room was not answering on port 8000: started it (result %s %s)" % (r.stdout.strip()[:40], r.stderr.strip()[:120]))
    except Exception as e:
        log("chat room check failed: %s" % e)


def mt(path):
    try:
        return os.path.getmtime(path)
    except Exception:
        return None


def web(url):
    try:
        return json.loads(urllib.request.urlopen(url, timeout=10).read().decode())
    except Exception:
        return None


def main():
    a = args()
    name = a[a.index("--name") + 1] if "--name" in a else "run1"
    run = "run_" + name
    h = {}
    try:
        h = json.load(open("lake_health.json"))
    except Exception:
        pass
    health = {"checked": NOW.isoformat(timespec="seconds"), "name": name}
    st = start_time()
    health["start_at"] = str(st)
    started = st is None or NOW >= st
    runlog = ""
    try:
        runlog = open(os.path.join(run, "run.log"), encoding="utf-8", errors="ignore").read()
    except Exception:
        pass
    ensure_chatroom()
    if NT and os.path.exists("RELOAD_VIEW"):
        # one-off request to restart the watch-only page so it picks up new settings (the runner starts it again within a minute)
        try:
            os.remove("RELOAD_VIEW")
            ps = "Get-CimInstance Win32_Process | Where-Object { $_.Name -like 'python*' -and ($_.CommandLine -like '*lake_viewonly.py*' -or $_.CommandLine -like '*lake_proxy.py*') } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"
            subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, timeout=90)
            subprocess.run(["taskkill", "/F", "/IM", "clawblox.exe"], capture_output=True)
            log("RELOAD_VIEW: stopped the watch-only page so it restarts with current settings")
        except Exception as e:
            log("RELOAD_VIEW failed: %s" % e)
    done = "Run ended" in runlog
    health["ended"] = done
    if done and os.path.exists("RESTART_NOW"):
        try:
            os.remove("RESTART_NOW")
        except Exception:
            pass
        log("RESTART_NOW after a finished run: stopping everything, archiving the old run folder, relaunching")
        for p in runner_pids() or []:
            kill_tree(p)
        time.sleep(6)
        try:
            os.rename(run, run + "_attempt1")
        except Exception as e:
            log("could not archive the run folder: %s" % e)
        launch_runner()
        return
    if done:
        health["status"] = "ended"
        # after a power cut nothing restarts the watch-only page by itself: make sure the runner is alive (it serves the page, no AI models)
        _p = runner_pids()
        if _p is not None and not _p:
            log("run has ended and the runner is not running: starting it so the watch-only page comes back")
            launch_runner()
            health["status"] = "ended (watch-only page restarted)"
        try:
            health["why"] = [l for l in runlog.splitlines() if "Run ended" in l][-1]
        except Exception:
            pass
        json.dump(health, open("lake_health.json", "w"), indent=1)
        return

    pids = runner_pids()
    health["runner_pids"] = pids

    # manual restart request (Claude can create this file from a distance)
    if os.path.exists("RESTART_NOW"):
        try:
            os.remove("RESTART_NOW")
        except Exception:
            pass
        log("RESTART_NOW requested: stopping the runner")
        # wait for the next world snapshot so the restart loses almost nothing
        try:
            _sp = os.path.join(run, "snap.json")
            _m0 = os.path.getmtime(_sp)
            _t0 = time.time()
            while time.time() - _t0 < 340 and os.path.getmtime(_sp) == _m0:
                time.sleep(1)
            time.sleep(3)
            log("snapshot refreshed after %ds, restarting now" % (time.time() - _t0))
        except Exception as _e:
            log("snapshot wait failed: %s" % _e)
        for p in pids or []:
            kill_tree(p)
        time.sleep(5)
        pids = []
        if os.path.exists("PATCH_STAND_NOW"):
            try:
                os.remove("PATCH_STAND_NOW")
                _r = subprocess.run([sys.executable, "patch_stand.py", run], capture_output=True, text=True, timeout=120)
                log("stand patch: " + (_r.stdout + _r.stderr).strip().replace(chr(10), " | ")[:300])
            except Exception as _e:
                log("stand patch failed: %s" % _e)

    # how fresh is the run?
    ev = max([m for m in (mt(os.path.join(run, "turns.jsonl")), mt(os.path.join(run, "events.jsonl"))) if m] or [0])
    age = (time.time() - ev) if ev else None
    health["seconds_since_last_turn"] = round(age) if age is not None else None
    try:
        s = json.load(open(os.path.join(run, "state.json")))
        health["spent"] = round(s.get("cost", 0), 2)
        health["turns"] = s.get("turns", 0)
        health["hours_done"] = round(s.get("elapsed", 0) / 3600, 2)
    except Exception:
        pass
    info = web("http://127.0.0.1:8091/lake-history/info")
    health["public_page_frames"] = info.get("count") if info else None
    if NT:
        try:
            t = subprocess.run(["tasklist", "/FI", "IMAGENAME eq cloudflared.exe"], capture_output=True, text=True).stdout
            health["tunnel_running"] = "cloudflared" in t.lower()
        except Exception:
            pass

    if pids is None:
        health["status"] = "unknown"
    elif not pids:
        health["status"] = "starting runner"
        log("runner not running: starting it")
        launch_runner()
    elif not started:
        health["status"] = "waiting for start time"
    else:
        bad = None
        if age is not None and age > 720:
            bad = "no turns for %d minutes" % (age // 60)
        elif info is None and "READY" in runlog:
            fails = h.get("proxy_fails", 0) + 1
            health["proxy_fails"] = fails
            if fails >= 3:
                bad = "the web page stopped answering 3 checks in a row"
        if info is not None:
            health["proxy_fails"] = 0
        if bad:
            log("RESTARTING because %s" % bad)
            for p in pids:
                kill_tree(p)
            health["status"] = "restarted: " + bad
            health["proxy_fails"] = 0
            time.sleep(5)
            launch_runner()
        else:
            health["status"] = "running"
    json.dump(health, open("lake_health.json", "w"), indent=1)
    log("%s | spent %s | turns %s | last turn %ss ago | page frames %s" % (
        health.get("status"), health.get("spent"), health.get("turns"), health.get("seconds_since_last_turn"), health.get("public_page_frames")))


try:
    main()
except Exception as e:
    log("watchdog error: %s" % e)
