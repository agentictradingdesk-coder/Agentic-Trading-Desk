"""Timed wait test (8 Dec 2026 TESTLAB): keeper waituntil, scheduler seat, flow guard S15. args: keeper dir, real tool home, scratch dir.
Runs on a copy of one real tool's home; flow_guard.release_waits gets a stub keeper module (k) pointing at the copy, and its
log() is replaced, so nothing in the lab's ops/ is written."""
import os, sys, json, shutil, subprocess, datetime, importlib.util, types
kd, real, sc = sys.argv[1:4]
res = []
def ok(n, c, x=""):
    res.append(bool(c)); print(("PASS " if c else "FAIL ") + n, x)
tl = os.path.join(sc, "wtl"); shutil.rmtree(tl, ignore_errors=True)
h = os.path.join(tl, "tools", os.path.basename(real)); os.makedirs(os.path.join(h, ".keeper"))
for x in os.listdir(real):
    p = os.path.join(real, x)
    if os.path.isfile(p): shutil.copy2(p, h)
shutil.copy2(os.path.join(real, ".keeper", "state.json"), os.path.join(h, ".keeper", "state.json"))
s0 = json.load(open(os.path.join(h, ".keeper", "state.json"))); s0["blocked"] = None
json.dump(s0, open(os.path.join(h, ".keeper", "state.json"), "w"))
py = os.path.join(os.path.dirname(kd), ".venv", "bin", "python")
env = dict(os.environ, KEEPER_HOME=h)
def k(*a):
    r = subprocess.run([py, "-B", os.path.join(kd, "keeper.py"), *a], capture_output=True, text=True, env=env, timeout=60)
    return r.returncode, (r.stdout + r.stderr).strip()
now = datetime.datetime.now(datetime.timezone.utc)
past = (now - datetime.timedelta(minutes=5)).strftime("%Y-%m-%dT%H:%MZ")
far = (now + datetime.timedelta(hours=60)).strftime("%Y-%m-%dT%H:%MZ")
soon = (now + datetime.timedelta(minutes=2)).strftime("%Y-%m-%dT%H:%MZ")
rc, out = k("waituntil", past, "day 20261208 whole and its zips published")
ok("W1 a time in the past is refused", rc == 1 and "REFUSED" in out, out[:90])
rc, out = k("waituntil", far, "day 20261208 whole and its zips published")
ok("W2 a time over 48 h ahead is refused", rc == 1, out[:60])
rc, out = k("waituntil", soon, "short")
ok("W3 a reason under 10 letters is refused", rc == 1)
rc, out = k("waituntil", soon, "day 20261208 whole and its zips published")
s = json.load(open(os.path.join(h, ".keeper", "state.json")))
ok("W4 a good wait is kept as the block text", rc == 0 and str(s["blocked"]).startswith(f"WAIT UNTIL {soon}: "), str(s["blocked"])[:80])
# scheduler: the tool is held (leaves the batch, raises nothing)
spec = importlib.util.spec_from_file_location("sch", os.path.join(kd, "scheduler.py")); SCH = importlib.util.module_from_spec(spec); spec.loader.exec_module(SCH)
spec = importlib.util.spec_from_file_location("K", os.path.join(kd, "keeper.py")); K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)
K.TL = tl
real_listdir = os.listdir
t = None
src = SCH.tools.__code__
try:
    import inspect
    out_t = {}
    # scheduler.tools reads TL/tools; call it with a keeper whose TL is the copy
    SCH.TL = tl
    out_t = SCH.tools(K)
    t = out_t.get(os.path.basename(h))
except Exception as e:
    print("note: scheduler.tools on the copy:", repr(e)[:120])
ok("W5 the scheduler holds it (no seat, not blocked)", t is not None and t["held"] and not t["blocked"], {kk: t[kk] for kk in ("held", "blocked")} if t else None)
rec = {"entered": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "blocked_since": None}
ok("W6 it leaves the batch at once", t is not None and SCH.why_out(t, rec, now, SCH.cfg()) is not None, SCH.why_out(t, rec, now, SCH.cfg()) if t else "")
# flow guard S15 on the copy
spec = importlib.util.spec_from_file_location("FG", os.path.join(kd, "flow_guard.py")); FG = importlib.util.module_from_spec(spec); spec.loader.exec_module(FG)
FG.TL = tl
logs = []; FG.log = lambda now_, who, what, dry: logs.append(what)
woke = []
kstub = types.SimpleNamespace(spath=K.spath, load=K.load, save=K.save, notify=lambda h_, s_, b_: woke.append(h_))
FG.release_waits(kstub, now, False)
s = json.load(open(os.path.join(h, ".keeper", "state.json")))
ok("W7 before its time: still waiting, nobody woken", str(s["blocked"]).startswith("WAIT UNTIL") and not woke and not logs)
FG.release_waits(kstub, now + datetime.timedelta(minutes=3), False)
s = json.load(open(os.path.join(h, ".keeper", "state.json")))
ok("W8 at its time: block cleared, member woken, the reason told", s["blocked"] is None and woke == [h] and "zips published" in s["failures"][0], s["failures"][0][:80])
shutil.rmtree(tl)
print(f"{sum(res)}/{len(res)}")
