"""flow guard S16 test (8 Dec 2026 TESTLAB): the staged flow_guard.py and lab_install.py in a scratch keeper folder; its LAB is
the scratch folder, so the guard log and LIVE_EDITS.tsv are written there, never in the lab's ops/."""
import os, sys, subprocess, importlib.util, datetime, shutil
kd = sys.argv[1]; res = []
def ok(n, c, x=""):
    res.append(bool(c)); print(("PASS " if c else "FAIL ") + n, str(x)[:300])
spec = importlib.util.spec_from_file_location("fg", os.path.join(kd, "flow_guard.py")); FG = importlib.util.module_from_spec(spec); spec.loader.exec_module(FG)
assert FG.LAB.endswith("scratch_testlab"), FG.LAB
gl = os.path.join(FG.LAB, "ops", "flow_guard"); os.makedirs(gl, exist_ok=True)
for p in ("INSTALLS.tsv", "LIVE_EDITS.tsv", "foo.py"):
    if os.path.exists(os.path.join(kd, p)): os.remove(os.path.join(kd, p))
foo = os.path.join(kd, "foo.py"); open(foo, "w").write("X = 1\n")
subprocess.run([sys.executable, "-B", os.path.join(kd, "lab_install.py"), "baseline"], check=True, capture_output=True)
now = datetime.datetime.now(datetime.timezone.utc)
ok("F1 as installed: no case", FG.live_edits(now, False) == {})
open(foo, "a").write("Y = 2\n")
c = FG.live_edits(now, False); rec = open(os.path.join(kd, "LIVE_EDITS.tsv")).read().splitlines()
ok("F2 a live edit: one case naming the file, one record row, one guard line", len(c) == 1 and "foo.py" in list(c)[0] and len(rec) == 2
   and sum("S16" in x for x in open(os.path.join(gl, "guard.tsv")).read().splitlines()) == 1, list(c))
c2 = FG.live_edits(now, False); rec2 = open(os.path.join(kd, "LIVE_EDITS.tsv")).read().splitlines()
ok("F3 the next minute: the case stays, no second record row", c2 == c and len(rec2) == 2)
open(foo, "w").write("X = 1\n")
ok("F4 put back: no case (the guard then closes it)", FG.live_edits(now, False) == {})
li = os.path.join(kd, "lab_install.py"); keep = open(li).read(); open(li, "a").write("\ndef broken(:\n")
c5 = FG.live_edits(now, False); open(li, "w").write(keep)
ok("F5 a broken gate never stops the guard: no case, one failure line", c5 == {} and "the install gate check failed" in open(os.path.join(gl, "guard.tsv")).read())
st = {}
FG.owner_case(st, list(c)[0], c[list(c)[0]], now, False)
ok("F6 the case reaches the lab owner's cases page", list(c)[0] in open(os.path.join(FG.TL, "LABOWNER_CASES.md")).read())
for p in ("INSTALLS.tsv", "LIVE_EDITS.tsv", "foo.py", "../LABOWNER_CASES.md"):
    if os.path.exists(os.path.join(kd, p)): os.remove(os.path.join(kd, p))
shutil.rmtree(os.path.join(FG.LAB, "ops"))
print(f"{sum(res)}/{len(res)}")
