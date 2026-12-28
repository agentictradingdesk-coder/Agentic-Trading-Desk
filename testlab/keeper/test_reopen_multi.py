"""A ruling reopens several locked test files at once (2026-12-08T17:34Z, TESTLAB). usage: test_reopen_multi.py <keeper dir> <scratch dir> <tool home>"""
import os, sys, shutil, tempfile, json
sys.path.insert(0, sys.argv[1]); import keeper as K
res = []
def rec(n, ok, d=""):
    res.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else " | " + str(d)[:300]))
def fresh():
    d = tempfile.mkdtemp(dir=sys.argv[2]); h = os.path.join(d, os.path.basename(sys.argv[3]))
    shutil.copytree(sys.argv[3], h, ignore=shutil.ignore_patterns("scratch", "receipts", "__pycache__", ".pytest_cache"))
    os.makedirs(os.path.join(h, "receipts"), exist_ok=True)
    s = K.load(h); s["blocked"] = None; s["reopen"] = None
    for x in ("tests/test_feed_fill_before_build.py", "tests/test_real_day_edge.py", "tests/conftest.py"):
        s["locks"][x] = K.sha(os.path.join(h, x))       # a state with all three locked, whatever the live tool is doing now
    return h, s
def touch(h, rel):
    with open(os.path.join(h, rel), "a") as fh: fh.write("\n# changed by the ruling\n")
A, B, C = "tests/test_feed_fill_before_build.py", "tests/test_real_day_edge.py", "tests/conftest.py"
K.pytest = lambda h: (0, 1, 0, "1 passed", 0.0)          # the full suite is not this test's business
h, s = fresh(); f = K.flow(s)
K.reopen(h, s, f, A + "," + B, "ruling test", "owner")
rec("both files leave the locks, the reopen names both", A not in s["locks"] and B not in s["locks"] and s["reopen"]["files"] == [A, B], s["reopen"])
touch(h, A); touch(h, B)
m = K.check_reopen(h, s)
rec("both reopened files changed: the reopen closes and locks both again", m == [] and s["reopen"] is None and s["locks"][A] == K.sha(os.path.join(h, A)) and s["locks"][B] == K.sha(os.path.join(h, B)), m)
h, s = fresh(); f = K.flow(s)
K.reopen(h, s, f, A + "," + B, "ruling test", "owner"); touch(h, A); touch(h, C)
m = K.check_reopen(h, s)
rec("a third locked file changed is still refused", any(C in x for x in m) and s["reopen"] is not None, m)
h, s = fresh(); f = K.flow(s)
K.reopen(h, s, f, A, "ruling test", "owner"); touch(h, A)
m = K.check_reopen(h, s)
rec("one file, as before: closes and locks it again", m == [] and s["reopen"] is None and s["locks"][A] == K.sha(os.path.join(h, A)), m)
h, s = fresh(); f = K.flow(s)
K.reopen(h, s, f, A, "ruling test", "owner"); touch(h, B)
m = K.check_reopen(h, s)
rec("one file reopened, the other changed: refused, as before", any(B in x for x in m), m)
print(("ALL PASS " if all(res) else "FAILED ") + f"{sum(res)}/{len(res)}")
sys.exit(0 if all(res) else 1)
