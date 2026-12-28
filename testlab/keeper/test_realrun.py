"""test_realrun.py (TESTLAB 8 Dec 2026): one real-day runner per tool. Args: <keeper dir with real_runner.py and flow_guard.py> <scratch>.
The runner with a tool name does only that tool and skips a tool another live runner holds; the guard starts one runner per waiting
tool, at most REAL_SLOTS, leaves an older all-tools runner its own requests and never starts a second runner for a tool."""
import importlib.util, json, os, shutil, subprocess, sys, tempfile, time
KD, SC = sys.argv[1], sys.argv[2]
ok = []
def check(n, c): ok.append(bool(c)); print(("PASS " if c else "FAIL ") + n)
LAB = tempfile.mkdtemp(dir=SC); TL = os.path.join(LAB, "testlab"); K = os.path.join(TL, "keeper")
os.makedirs(K); os.makedirs(os.path.join(LAB, "ops", "flow_guard"))
shutil.copy(os.path.join(KD, "real_runner.py"), K); shutil.copy(os.path.join(KD, "flow_guard.py"), K)
open(os.path.join(K, "keeper.py"), "w").write(
    "import os, time\ndef load(h): return {'card': {}}\ndef judge_run(h, s, kind): return (1.0, 0.1), ''\n"
    "def notify(h, s, who): open(os.path.join(h, '.keeper', 'woken'), 'w').close()\ndef receipt(*a, **k): pass\n"
    "def code_hash(h): return 'x'\ndef tool_env_bin(h): return '/usr/bin'\n")
def tool(n):
    h = os.path.join(TL, "tools", n, ".keeper"); os.makedirs(h, exist_ok=True)
    json.dump({"key": "k_" + n, "real_first": "a", "real_second": "b"}, open(os.path.join(h, "v1_run_request"), "w"))
    return os.path.dirname(h)
t1, t2 = tool("t1"), tool("t2")
run = lambda *a: subprocess.run([sys.executable, "-B", os.path.join(K, "real_runner.py"), *a], capture_output=True, text=True, timeout=60)
r = run("t1")
check("a runner named t1 writes t1's V1 result", json.load(open(os.path.join(t1, ".keeper", "v1_run.json")))["key"] == "k_t1")
check("... and leaves t2's request alone", os.path.exists(os.path.join(t2, ".keeper", "v1_run_request"))
      and not os.path.exists(os.path.join(t2, ".keeper", "v1_run.json")))
check("... and leaves no lock behind", not os.path.exists(os.path.join(t1, ".keeper", "real_runner.lock")))
lk = os.path.join(t2, ".keeper", "real_runner.lock"); os.mkdir(lk); open(os.path.join(lk, "pid"), "w").write(str(os.getpid()))
run("t2")
check("a tool held by another live runner is skipped", not os.path.exists(os.path.join(t2, ".keeper", "v1_run.json")))
open(os.path.join(lk, "pid"), "w").write("999999")
run("t2")
check("a lock of a dead runner is taken over", json.load(open(os.path.join(t2, ".keeper", "v1_run.json")))["key"] == "k_t2")
# the guard
tool("t1"); tool("t2"); tool("t3")
spec = importlib.util.spec_from_file_location("fg_rr", os.path.join(K, "flow_guard.py")); fg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fg)
calls = []
fg.spawn = lambda cmd, logname, now, what, dry: calls.append(cmd)
fg.alive = lambda p: True                                     # door and release: not this test's business
fg.real_args = lambda: []; fg.proc_since = lambda p: None
def named(): return sorted(c[-1] for c in calls if c[-2].endswith("real_runner.py"))
fg.helpers("2026-12-08T17:00:00Z", False)
check("the guard starts one real runner per waiting tool", named() == ["t1", "t2", "t3"])
calls.clear(); fg.REAL_SLOTS = 2; fg.helpers("2026-12-08T17:00:00Z", False)
check("at most REAL_SLOTS at once", named() == ["t1", "t2"])
calls.clear(); fg.REAL_SLOTS = 4; fg.real_args = lambda: ["python -B " + os.path.join(K, "real_runner.py") + " t1"]
fg.helpers("2026-12-08T17:00:00Z", False)
check("no second runner for a tool that has one (and it holds a slot)", named() == ["t2", "t3"])
calls.clear(); fg.real_args = lambda: ["python -B " + os.path.join(K, "real_runner.py")]; fg.proc_since = lambda p: time.time() + 5
fg.helpers("2026-12-08T17:00:00Z", False)
check("an older all-tools runner alive: no runner starts", named() == [])
calls.clear(); fg.proc_since = lambda p: time.time() - 3600
for n in ("t1", "t2", "t3"):                                   # a member's k check rewrites the request after the runner began
    os.utime(os.path.join(TL, "tools", n, ".keeper", "v1_run_request"))
fg.helpers("2026-12-08T17:00:00Z", False)
check("... even for a request newer than it (16:49:42Z: a rewritten request started a second runner on echo_share)", named() == [])
calls.clear(); fg.real_args = lambda: []; fg.proc_since = lambda p: None
fg.helpers("2026-12-08T17:00:00Z", False)
check("once it is gone, each waiting tool gets its own", named() == ["t1", "t2", "t3"])
shutil.rmtree(LAB)
print("ALL PASS" if all(ok) else "FAILED", f"{sum(ok)}/{len(ok)}"); sys.exit(0 if all(ok) else 1)
