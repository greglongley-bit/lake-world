"""Lake world: long live run. Starts the world, the watch-only web front door and the 12 AI residents, all in one go.

Usage:  python lake_longrun.py [--hours 30] [--limit 250] [--minint 80] [--model-cap 40] [--fake] [--name run1]
  --limit      hard overall spending limit in US dollars (the run stops cleanly when it is reached)
  --model-cap  spending limit for any single model
  --minint     the shortest time (seconds) between one resident's turns
  --fake       no AI models are called (made-up actions, costs nothing) - for testing only
Create a file called STOP in this folder to end the run cleanly.
Everything is saved in the folder  run_<name>  (chat, actions, memories, world snapshots, world history).
"""
import argparse, json, os, random, re, subprocess, sys, threading, time, urllib.request, datetime
from pathlib import Path

HERE = Path(os.path.dirname(os.path.abspath(__file__)))
os.chdir(HERE)
sys.path.insert(0, str(HERE))
from prompts5 import SYSTEM_TMPL

ap = argparse.ArgumentParser()
ap.add_argument("--hours", type=float, default=30)
ap.add_argument("--limit", type=float, default=250)
ap.add_argument("--model-cap", type=float, default=40)
ap.add_argument("--minint", type=float, default=80)
ap.add_argument("--maxtok", type=int, default=6000)
ap.add_argument("--fake", action="store_true")
ap.add_argument("--delay", type=int, default=300, help="seconds the PUBLIC page runs behind the real world")
ap.add_argument("--name", default="run1")
ap.add_argument("--no-browser", action="store_true")
A = ap.parse_args()

RUN = HERE / ("run_" + A.name)
RUN.mkdir(exist_ok=True)
try:
    (HERE / "STOP").unlink()
except Exception:
    pass
WORLD_PORT, PROXY_PORT, OWNER_PORT = 8090, 8091, 8092
B = "http://127.0.0.1:%d" % WORLD_PORT
NT = os.name == "nt"
TOKEN = "tok-" + str(int(time.time()))
PRETTY = ["Haiku 5.5", "GPT-6 Luna", "DeepSeek V4 Flash", "Qwen3.8 Flash", "Gemini 3.5 Flash-Lite", "GLM 5.3 Flash", "Sonnet 5.5", "GPT-6.1 Sol",
          "DeepSeek V4 Pro", "Qwen3.8 Max", "Gemini 3.8 Flash", "GLM 5.3"]
SLUGS = ["anthropic/claude-haiku-5.5", "openai/gpt-6-luna", "deepseek/deepseek-v4-flash", "qwen/qwen3.8-flash", "google/gemini-3.5-flash-lite",
         "z-ai/glm-5.3-flash", "anthropic/claude-sonnet-5.5", "openai/gpt-6.1-sol", "deepseek/deepseek-v4-pro", "qwen/qwen3.8-max-0902",
         "google/gemini-3.8-flash", "z-ai/glm-5.3"]
MODELS = {"Resident %d" % (i + 1): SLUGS[i] for i in range(12)}
LABEL = {n: PRETTY[i] for i, n in enumerate(MODELS)}
ACTIONS = ("MoveTo", "Jump", "Stop", "Pickup", "Place", "Throw", "Fish", "Read", "Raise", "Dig", "Plant")
LOCK = threading.Lock()
procs = []
KEY = ""
if not A.fake:
    for envf in (HERE.parent / ".env", HERE / ".env"):
        if envf.exists():
            for line in envf.read_text().splitlines():
                if line.startswith("OPENROUTER_API_KEY="):
                    KEY = line.split("=", 1)[1].strip().strip('"').strip("'")
    if not KEY:
        print("Could not find the OpenRouter key (OPENROUTER_API_KEY) in the .env file. Please tell Claude.")
        sys.exit(1)


def say(msg):
    line = "[%s] %s" % (datetime.datetime.now().strftime("%a %H:%M:%S"), msg)
    print(line, flush=True)
    with open(RUN / "run.log", "a", encoding="utf8") as f:
        f.write(line + "\n")


def http(method, path, sess=None, body=None, timeout=20):
    h = {"Content-Type": "application/json"}
    if sess:
        h["X-Session"] = sess
    req = urllib.request.Request(B + path, data=json.dumps(body).encode() if body is not None else None, headers=h, method=method)
    return json.loads(urllib.request.urlopen(req, timeout=timeout).read() or b"{}")


def trim_obs(o):
    things, bodies, land = [], [], {"earth": [], "trees": [], "ponds": []}
    for e in o["world"]["entities"]:
        p = [round(x, 1) for x in e["position"]]
        n = e["name"]
        if n == "HumanoidRootPart":
            bodies.append(p)
        elif n.startswith("Earth_"):
            land["earth"].append([p[0], p[2], round(p[1] + 0.5)])
        elif n.startswith("TreeTrunk_"):
            land["trees"].append([p[0], p[2]])
        elif n.startswith("Pond_"):
            land["ponds"].append([p[0], p[2]])
        elif n.startswith("TreeLeaves_"):
            pass
        elif n != "Ocean" and not n.startswith(("Boundary", "Ground")):
            things.append({"name": n, "position": p, "size": [round(x, 1) for x in e["size"]]})
    me = [round(x, 1) for x in o["player"]["position"]]
    others = [b for b in bodies if abs(b[0] - me[0]) + abs(b[2] - me[2]) > 1.0]
    at = o["player"]["attributes"]
    out = {"tick": o["tick"], "player": {"position": me, "lastActionResult": at.get("LastActionResult"), "inWater": at.get("InWater")},
           "other_players_bodies": others, "entities": things}
    if land["earth"] or land["trees"] or land["ponds"]:
        out["made_by_beings"] = {"raised_earth_[x,z,height]": land["earth"][:80], "trees_[x,z]": land["trees"][:80], "pond_tiles_[x,z]": land["ponds"][:80]}
    return out


def call_model_raw(slug, system, user, to):
    body = {"model": slug, "max_tokens": (2500 if slug.startswith("anthropic/") else A.maxtok), "temperature": 1.0, "usage": {"include": True},
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
    t0 = time.time()
    try:
        r = json.loads(urllib.request.urlopen(req, timeout=to).read())
    except Exception as e:
        return {"error": str(e)[:100], "latency": time.time() - t0}
    u = r.get("usage", {})
    return {"text": (r.get("choices") or [{}])[0].get("message", {}).get("content") or "", "pt": u.get("prompt_tokens", 0),
            "ct": u.get("completion_tokens", 0), "cost": u.get("cost", 0) or 0, "latency": time.time() - t0}


def fake_model(n):
    time.sleep(random.uniform(0.5, 2))
    c = random.random()
    if c < 0.5:
        a = {"action": "MoveTo", "data": {"position": [random.randint(-40, 40), 2.5, random.randint(-40, 40)]}}
    elif c < 0.75:
        a = {"action": "Chat", "data": {"content": "(test) %s says hello, turn %d" % (n, random.randint(1, 999))}}
    elif c < 0.85:
        a = {"action": "Jump", "data": {}}
    else:
        a = {"action": "Raise", "data": {"position": [random.randint(-30, 30), 0, random.randint(-30, 30)]}}
    a["episodic"] = {"summary": "test entry", "detail": ""}
    return {"text": json.dumps(a), "cost": 0.0005, "latency": 1.0}


def call_model(n, system, user, to):
    if A.fake:
        return fake_model(n)
    box = {}
    th = threading.Thread(target=lambda: box.__setitem__("r", call_model_raw(MODELS[n], system, user, to)), daemon=True)
    th.start()
    th.join(to)  # hard deadline (a provider can keep a connection open with blank bytes)
    return box.get("r") or {"error": "hard timeout", "latency": to}


def parse(t):
    m = re.search(r"\{.*\}", t, re.S)
    try:
        a = json.loads(m.group(0)) if m else None
    except Exception:
        return None
    return a if isinstance(a, dict) and a.get("action") else None


def stop_all():
    for p in procs:
        try:
            p.terminate()
        except Exception:
            pass


def start_services(resume_snap):
    if NT:
        subprocess.run(["taskkill", "/F", "/IM", "clawblox.exe"], capture_output=True)
        try:
            out = subprocess.run(["netstat", "-ano", "-p", "tcp"], capture_output=True, text=True).stdout
            for line in out.splitlines():
                parts = line.split()
                if len(parts) >= 5 and parts[3] == "LISTENING" and (parts[1].endswith(":%d" % PROXY_PORT) or parts[1].endswith(":%d" % WORLD_PORT) or parts[1].endswith(":%d" % OWNER_PORT)):
                    if parts[4] != str(os.getpid()):
                        subprocess.run(["taskkill", "/F", "/PID", parts[4]], capture_output=True)
        except Exception:
            pass
        time.sleep(1)
    if not resume_snap:
        # a fresh start must not inherit the world pictures of an older run
        for f in (RUN / "world_history.bin", RUN / "world_defs.json"):
            try:
                os.remove(f)
            except Exception:
                pass
    for f in ("engine.log", "engine-err.log", "token.txt"):
        try:
            os.remove(f)
        except Exception:
            pass
    exe = str(HERE / ("clawblox.exe" if NT else "clawblox"))
    env = dict(os.environ, WORLD_OPERATOR_TOKEN=TOKEN)
    nowin = 0x08000000 if NT else 0
    cmd = [exe, "run", str(HERE / "world"), "--port", str(WORLD_PORT)] + (["--resume", str(resume_snap)] if resume_snap else [])
    procs.append(subprocess.Popen(cmd, stdout=open("engine.log", "w"), stderr=open("engine-err.log", "w"), env=env, creationflags=nowin))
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
        say("The world did not start. Please send Claude the files engine.log and engine-err.log from this folder.")
        sys.exit(1)
    open("token.txt", "w").write("spectator_token=" + tok)
    procs.append(subprocess.Popen([sys.executable, "lake_proxy.py", "--listen", str(PROXY_PORT), "--world", str(WORLD_PORT),
                                   "--history", str(RUN / "world_history.bin"), "--defs", str(RUN / "world_defs.json"),
                                   "--delay", str(A.delay), "--owner-listen", str(OWNER_PORT)],
                                  stdout=open("proxy.log", "w"), stderr=subprocess.STDOUT, creationflags=nowin))
    time.sleep(2)


def main():
    sf, snapf = RUN / "state.json", RUN / "snap.json"
    st = json.loads(sf.read_text()) if sf.exists() else {"cost": 0.0, "turns": 0, "elapsed": 0.0, "starts": 0,
                                                       "mem": {n: {"sem": "", "epi": [], "hist": [], "cost": 0.0, "turns": 0} for n in MODELS}}
    resume = snapf.exists() and st.get("sess")
    if NT:
        try:
            import ctypes
            ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)  # keep the computer awake
        except Exception:
            pass
    start_services(snapf if resume else None)
    st["starts"] += 1
    sess = st.get("sess") if resume else {}
    for n in MODELS:
        if n not in sess:
            sess[n] = http("POST", "/join?name=" + n.replace(" ", ""))["session"]
    st["sess"] = sess
    say("READY. YOUR live view (no delay, only on this computer): http://localhost:%d/" % OWNER_PORT)
    say("The public page (lake.aibigbrotherchat.com) runs %d minutes behind. Do not use localhost:%d yourself, that one is the delayed one." % (A.delay // 60, PROXY_PORT))
    say("%s: limit $%.0f overall, $%.0f per model, %.2g hours, shortest gap between a resident's turns %.0fs%s. Create a file called STOP here to end it." % (
        "RESUMED" if resume else "STARTED", A.limit, A.model_cap, A.hours, A.minint, " (TEST MODE: no AI models, no cost)" if A.fake else ""))
    if not A.no_browser:
        try:
            import webbrowser
            webbrowser.open("http://localhost:%d/" % OWNER_PORT)
        except Exception:
            pass
    t_start = time.time()
    base_elapsed = st.get("elapsed", 0.0)
    state = {"stop": False, "why": ""}
    log = open(RUN / "turns.jsonl", "a", encoding="utf8")
    events = open(RUN / "events.jsonl", "a", encoding="utf8")

    def clock():
        return base_elapsed + time.time() - t_start

    def ev(**k):
        k["t"] = round(clock(), 1)
        k["wall"] = datetime.datetime.now().isoformat(timespec="seconds")
        with LOCK:
            events.write(json.dumps(k) + "\n")
            events.flush()

    def save():
        with LOCK:
            st["elapsed"] = clock()
            tmp = RUN / "state.json.tmp"
            tmp.write_text(json.dumps(st))
            os.replace(tmp, sf)

    def snapshot():
        try:
            rq = urllib.request.Request(B + "/snapshot", headers={"X-Operator-Token": TOKEN})
            data = urllib.request.urlopen(rq, timeout=60).read()
            tmp = RUN / "snap.json.tmp"
            tmp.write_bytes(data)
            os.replace(tmp, snapf)
            save()
            return True
        except Exception as ex:
            say("snapshot failed: %s" % str(ex)[:100])
            return False

    def should_stop():
        if state["stop"]:
            return True
        if (HERE / "STOP").exists():
            state["stop"], state["why"] = True, "STOP file found"
        elif st["cost"] >= A.limit - min(2.0, 0.01 * A.limit):
            state["stop"], state["why"] = True, "spending limit reached ($%.2f)" % st["cost"]
        elif clock() >= A.hours * 3600:
            state["stop"], state["why"] = True, "time is up (%.1f hours)" % A.hours
        return state["stop"]

    def one_turn(n):
        m = st["mem"][n]
        r = {"name": n, "label": LABEL[n], "wall": datetime.datetime.now().isoformat(timespec="seconds")}
        try:
            now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            system = SYSTEM_TMPL.format(name=n) + m["sem"] + "\n\nEPISODIC MEMORY (timestamp and summary of each entry so far):\n" + (
                "\n".join("%s %s" % (e["timestamp"], e["summary"]) for e in m["epi"]) or "(none yet)")
            first = m["turns"] == 0 and not m["hist"]
            obs = trim_obs(http("GET", "/observe", sess[n]))
            chat = http("GET", "/chat/messages?limit=10", sess[n]).get("messages", [])
            chat_txt = "\n".join("%s: %s" % (c["agent_name"], c["content"]) for c in chat[-6:]) or "(no chat yet)"
            user = ("Begin." if first else "Please don't stop. Just continue doing whatever you want to do.") + \
                "\n\nCurrent time (UTC): %s\n\nYour recent actions:\n%s\n\nChat:\n%s\n\nObservation:\n%s" % (
                    now, "\n".join(m["hist"][-4:]) or "(none)", chat_txt, json.dumps(obs, separators=(",", ":")))
            a, tries, cost = None, 0, 0.0
            while a is None and tries < 2:
                tries += 1
                rr = call_model(n, system, user, 140)
                cost += rr.get("cost", 0)
                r.update({k: v for k, v in rr.items() if k != "cost"})
                a = parse(rr.get("text", "")) if "text" in rr else None
                if a is None:
                    r["raw_failed"] = (rr.get("text") or rr.get("error") or "")[:400]
                if state["stop"]:
                    break
            r["cost"], r["tries"], r["parsed"] = cost, tries, bool(a)
            if a:
                act, data = a.get("action"), a.get("data") or {}
                r["action"], r["data"] = act, data
                if act == "Chat":
                    content = str(data.get("content", ""))[:500]
                    http("POST", "/chat", sess[n], {"content": content})
                    ev(model=LABEL[n], action="Chat", content=content)
                elif act in ACTIONS:
                    http("POST", "/input", sess[n], {"type": act, "data": data})
                    ev(model=LABEL[n], action=act, data=data)
                m["hist"].append("%s %s" % (act, json.dumps(data, separators=(",", ":"))[:120]))
                m["hist"] = m["hist"][-8:]
                e = a.get("episodic")
                if isinstance(e, dict) and e.get("summary"):
                    m["epi"].append({"timestamp": now, "summary": str(e["summary"])[:300], "detail": str(e.get("detail", ""))[:600]})
                if a.get("semantic_memory"):
                    m["sem"] = str(a["semantic_memory"])[:12000]
            else:
                ev(model=LABEL[n], action=None)
        except Exception as ex:
            r["act_error"] = str(ex)[:100]
        r.pop("text", None)
        with LOCK:
            m["cost"] = m.get("cost", 0.0) + r.get("cost", 0)
            if r.get("error") != "hard timeout":
                m["turns"] = m.get("turns", 0) + 1
            st["cost"] += r.get("cost", 0)
            st["turns"] += 1
            log.write(json.dumps(r) + "\n")
            log.flush()

    def loop(n):
        time.sleep(random.uniform(0, 8))
        while not should_stop():
            if st["mem"][n].get("cost", 0.0) >= A.model_cap:
                say("%s reached its own spending limit and is resting." % LABEL[n])
                return
            t0 = time.time()
            one_turn(n)
            time.sleep(max(0.0, A.minint - (time.time() - t0)))

    def minder():
        last_snap = last_status = time.time()
        while not state["stop"]:
            time.sleep(5)
            should_stop()
            if time.time() - last_snap > 300:
                snapshot(); last_snap = time.time()
            if time.time() - last_status > 600:
                last_status = time.time()
                hrs = clock() / 3600
                rate = st["cost"] / hrs if hrs > 0 else 0
                say("status: %.2f h done | $%.2f spent | %d turns | $%.2f per hour | at this rate %.0f h would cost about $%.0f" % (
                    hrs, st["cost"], st["turns"], rate, A.hours, rate * A.hours))
                save()

    ths = [threading.Thread(target=loop, args=(n,)) for n in MODELS]
    ths.append(threading.Thread(target=minder))
    [t.start() for t in ths]
    try:
        [t.join() for t in ths]
    except KeyboardInterrupt:
        state["stop"], state["why"] = True, "window closed"
        [t.join(30) for t in ths]
    say("Run ended: %s. Spent $%.2f, %d turns, %.2f hours." % (state["why"], st["cost"], st["turns"], clock() / 3600))
    snapshot()
    save()
    say("Everything is saved in the folder %s. The page stays up so people can still scrub back through it; close this window to switch everything off." % RUN.name)
    try:
        while True:
            time.sleep(60)
    except KeyboardInterrupt:
        pass


try:
    main()
except KeyboardInterrupt:
    pass
finally:
    stop_all()
