"""door.text_made test (8 Dec 2026 TESTLAB). args: keeper dir, real trial folder, scratch dir."""
import os, sys, shutil, importlib.util
kd, real, sc = sys.argv[1:4]
sys.path.insert(0, kd)
spec = importlib.util.spec_from_file_location("door", os.path.join(kd, "door.py")); D = importlib.util.module_from_spec(spec); spec.loader.exec_module(D)
res = []
def ok(n, c, x=""):
    res.append(bool(c)); print(("PASS " if c else "FAIL ") + n, x)
r = D.text_made(real)
ok("D1 the real tick_step_lines trial: its stamped text counts", r == ["out/err_stamped.txt", "out/tick_20261208.log"], r)
t = os.path.join(sc, "trial_planted"); shutil.rmtree(t, ignore_errors=True)
os.makedirs(t + "/in"); os.makedirs(t + "/out/sub")
open(t + "/in/a.log", "w").write("line one\n")
open(t + "/out/a.log", "w").write("line one\n")           # a byte copy of the input
open(t + "/out/empty.txt", "w").write("")                  # empty
ok("D2 a copy of an input and an empty file do not count", D.text_made(t) == [], D.text_made(t))
open(t + "/out/sub/a.log", "w").write("line one\n2026-12-08T18:00:00Z step go start\n")
ok("D3 a changed text file (in a sub folder) counts", D.text_made(t) == ["out/sub/a.log"], D.text_made(t))
shutil.rmtree(t + "/out"); 
ok("D4 no out folder: nothing", D.text_made(t) == [])
shutil.rmtree(t)
# the card rule: a card naming parquet outputs never uses text
s_parq = {"card": {"command": "python src/x.py IN OUT_DIR", "outputs": "OUT_DIR/rows.parquet"}}
s_text = {"card": {"command": "src/tick_lines.py mark LOG STEP start | stamp"}}
ok("D5 card_outputs: parquet named / none named", D.card_outputs(s_parq) == ["rows.parquet"] and D.card_outputs(s_text) == [])
print(f"{sum(res)}/{len(res)}")
