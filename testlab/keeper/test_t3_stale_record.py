"""outside_t3 refuses a record from a run stopped by its limit (8 Dec 2026 TESTLAB). args: keeper dir, real record, scratch dir"""
import os, sys, json, shutil, importlib.util
kd, rec, sc = sys.argv[1:4]
spec = importlib.util.spec_from_file_location("K", os.path.join(kd, "keeper.py")); K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)
res = []
def ok(n, c, x=""):
    res.append(bool(c)); print(("PASS " if c else "FAIL ") + n, x)
h = os.path.join(sc, "toolstale"); shutil.rmtree(h, ignore_errors=True)
os.makedirs(h + "/src"); os.makedirs(h + "/tests"); os.makedirs(h + "/.keeper")
open(h + "/src/a.py", "w").write("x = 1\n"); open(h + "/tests/test_a.py", "w").write("def test_known_a():\n    pass\n")
hh = K.code_hash(h)
r = json.load(open(rec)); r["hash"] = hh                     # a real record, on this code
r["out"] = "timed out after 600 s"; r["res"] = [x for x in r["res"] if x[0] != getattr(K, "T3_TIME_ROW", "")]   # as the 18:09Z one: stopped, old rows
json.dump(r, open(h + "/.keeper/t3_outside.json", "w"))
out = K.outside_t3(h)
ok("S1 the real stale record (out 'timed out after 600 s', 26 old rows) is refused: a WAIT", isinstance(out, list) and out[0].startswith("WAIT"), str(out)[:80])
ok("S2 a run is asked on this code", open(h + "/.keeper/t3_run_request").read() == hh)
os.remove(h + "/.keeper/t3_run_request")
if hasattr(K, "T3_TIME_ROW"):
    r2 = dict(r, res=[[K.T3_TIME_ROW, False, "the whole test run passed its 1800 s limit"]], out="timed out after 1800 s")
    json.dump(r2, open(h + "/.keeper/t3_outside.json", "w"))
    out2 = K.outside_t3(h)
    ok("S3 a record from the new runner (time row) is read as a result", isinstance(out2, dict) and out2["res"][0][0] == K.T3_TIME_ROW)
r3 = dict(r, out="....\n26 passed in 400s")
json.dump(r3, open(h + "/.keeper/t3_outside.json", "w"))
out3 = K.outside_t3(h)
ok("S4 a finished run's record is read as before", isinstance(out3, dict) and len(out3["res"]) == len(r["res"]) and not os.path.exists(h + "/.keeper/t3_run_request"))
shutil.rmtree(h)
print(f"{sum(res)}/{len(res)}")
