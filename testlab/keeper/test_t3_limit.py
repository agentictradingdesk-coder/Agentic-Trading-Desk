"""Test of keeper.t3_measure time limit (8 Dec 2026 TESTLAB). args: keeper dir, scratch dir."""
import os, sys, shutil, json, importlib.util
kd, sc = sys.argv[1], sys.argv[2]
spec = importlib.util.spec_from_file_location("K", os.path.join(kd, "keeper.py")); K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)
res = []
def ok(name, cond, extra=""):
    res.append((name, bool(cond))); print(("PASS " if cond else "FAIL ") + name, extra)
h = os.path.join(sc, "toolx"); shutil.rmtree(h, ignore_errors=True)
os.makedirs(os.path.join(h, "src")); os.makedirs(os.path.join(h, "tests")); os.makedirs(os.path.join(h, ".keeper"))
open(os.path.join(h, "src", "toolx.py"), "w").write("def f(x):\n    return x + 1\n")
open(os.path.join(h, "tests", "conftest.py"), "w").write("import sys, os\nsys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))\n")
open(os.path.join(h, "tests", "test_toolx.py"), "w").write("import time, toolx\ndef test_known_a():\n    assert toolx.f(1) == 2\ndef test_known_slow():\n    time.sleep(int(open(__file__ + '.sleep').read()))\n    assert True\n")
# planted OLD results: a junit saying 3 passed and a coverage file
open(os.path.join(h, ".keeper", "junit.xml"), "w").write('<testsuites><testsuite><testcase name="old_one"/><testcase name="old_two"/><testcase name="old_three"/></testsuite></testsuites>')
open(os.path.join(h, ".keeper", "cov"), "w").write("old")
# 1. slow run past the limit
open(os.path.join(h, "tests", "test_toolx.py.sleep"), "w").write("20")
K.T3_LIMIT_OUTSIDE = 6
writable = K.guard_log_writable()
lim_used = 6 if writable else 600
if not writable:
    print("NOTE: guard log not writable here: inside limit 600 applies; test 1 uses sleep 0 path only")
m = K.t3_measure(h) if writable else None
if writable:
    ok("T1 a run past its limit is one failed row", len(m["res"]) == 1 and m["res"][0][0] == K.T3_TIME_ROW and m["res"][0][1] is False, str(m["res"])[:160])
    ok("T2 the old junit is not read as this run's", not any(n.startswith("old_") for n, _, _ in m["res"]))
    ok("T3 the line count says there is none", K.cov_missed(m["rep"]) == -1 and "limit" in m["rep"], m["rep"])
    ok("T4 old files are gone", not os.path.exists(os.path.join(h, ".keeper", "junit.xml")))
    ok("T5 stopped near the limit", m["secs"] < 15, f"{m['secs']:.1f} s")
# 2. a fast run measures normally
open(os.path.join(h, "tests", "test_toolx.py.sleep"), "w").write("0")
K.T3_LIMIT_OUTSIDE = 120
m2 = K.t3_measure(h)
ok("T6 a run within its limit gives a row per test", sorted(n for n, _, _ in m2["res"]) == ["test_known_a", "test_known_slow"] and all(o for _, o, _ in m2["res"]), str(m2["res"]))
ok("T7 its line count is real", K.cov_missed(m2["rep"]) == 0, m2["rep"].strip().splitlines()[-1] if m2["rep"].strip() else "")
# 3. check_T3 turns the time row into one plain failure
s = {"locks": {}, "runs": [], "round": 1, "card": {}, "steps": {}}
orig_meas, orig_locks = K.t3_measure, K.locks_changed
K.t3_measure = lambda h_: {"res": [(K.T3_TIME_ROW, False, "the whole test run passed its 1800 s limit and was stopped, so nothing was measured: x")], "out": "", "secs": 1.0, "rep": "no line count"}
K.locks_changed = lambda h_, s_: []
K.guard_log_writable = lambda: True
fails = K.check_T3(h, s)
ok("T8 check_T3 gives one failure naming the limit", len(fails) == 1 and "limit" in fails[0] and fails[0].startswith("TESTER:"), str(fails)[:200])
ok("T9 a receipt row says the run passed its limit", s["runs"] and s["runs"][-1]["check"] == "the whole test run within its time limit" and s["runs"][-1]["ok"] is False)
print(f"{sum(o for _, o in res)}/{len(res)}")
shutil.rmtree(h, ignore_errors=True)
