"""ruling check test (8 Dec 2026 TESTLAB keeper part 2): the staged keeper.py on a scratch lab (its TL is the scratch folder);
notify is replaced, so no member is woken."""
import os, sys, json, time, shutil, importlib.util, io, contextlib
kd, real = sys.argv[1], sys.argv[2]
TLs = os.path.dirname(kd); h = os.path.join(TLs, "tools", "faketool"); rd = os.path.join(TLs, "rulings")
shutil.rmtree(h, ignore_errors=True); shutil.rmtree(rd, ignore_errors=True); os.makedirs(os.path.join(h, ".keeper")); os.makedirs(rd)
shutil.copy2(os.path.join(real, ".keeper", "state.json"), os.path.join(h, ".keeper", "state.json"))
open(os.path.join(h, "ASK.md"), "w").write("# ask\n")
os.environ["KEEPER_HOME"] = h
spec = importlib.util.spec_from_file_location("K", os.path.join(kd, "keeper.py")); K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)
assert K.TL == TLs, K.TL
K.notify = lambda *a, **k: None
res = []
def ok(n, c, x=""):
    res.append(bool(c)); print(("PASS " if c else "FAIL ") + n, str(x)[:220])
def rule(d):
    b = io.StringIO()
    with contextlib.redirect_stdout(b):
        rc = K.main(["_rule", "faketool", d])
    return rc, b.getvalue().strip()
def draft(name, text, age=0):
    p = os.path.join(TLs, name); open(p, "w").write(text)
    if age: os.utime(p, (time.time() - age, time.time() - age))
    return p
rc, out = rule(draft("d1.md", "Answers the block: go on.")); ok("R1 no ruling yet: filed as ruling 1", rc == 0 and os.path.exists(os.path.join(rd, "faketool_1.md")), out)
os.utime(os.path.join(rd, "faketool_1.md"), (time.time() - 400, time.time() - 400))
d2 = draft("d2.md", "Answers the block: do X.", age=300)
open(os.path.join(rd, "faketool_2.md"), "w").write("the other lab owner's ruling\n")
rc, out = rule(d2); ok("R2 a ruling filed after the draft and not named: refused, naming it", rc == 1 and "faketool_2.md" in out, out)
ok("R2b nothing filed by the refusal", sorted(os.listdir(rd)) == ["faketool_1.md", "faketool_2.md"])
d3 = draft("d3.md", "Answers the block. Read ruling 2 (it stands); also do Y.", age=300)
rc, out = rule(d3); ok("R3 the draft names 'ruling 2': filed", rc == 0 and os.path.exists(os.path.join(rd, "faketool_3.md")), out)
d4 = draft("d4.md", "Answers the block: Z.", age=300)
open(os.path.join(rd, "faketoolx_9.md"), "w").write("another tool\n"); open(os.path.join(rd, "faketool_extra_9.md"), "w").write("another tool\n")
os.utime(os.path.join(rd, "faketool_3.md"), (time.time() - 400, time.time() - 400))
os.utime(os.path.join(rd, "faketool_2.md"), (time.time() - 400, time.time() - 400)); os.utime(os.path.join(rd, "faketool_1.md"), (time.time() - 400, time.time() - 400))
rc, out = rule(d4); ok("R4 newer rulings of other tools do not count; older ones of this tool neither; numbered 4 (a longer tool's file not counted)", rc == 0 and os.path.exists(os.path.join(rd, "faketool_4.md")), out)
d5 = draft("d5.md", "Answers the block, after reading faketool_4: W.", age=300)
os.utime(os.path.join(rd, "faketool_4.md"), None)
rc, out = rule(d5); ok("R5 the draft names the file faketool_4: filed", rc == 0, out)
d6 = draft("d6.md", "Answers the block: V. See ruling 40.", age=300)
os.utime(os.path.join(rd, "faketool_5.md"), None); open(os.path.join(rd, "faketool_4.md"), "a").write("")
rc, out = rule(d6); ok("R6 'ruling 40' does not count as naming ruling 4 or 5: refused", rc == 1 and "faketool_5.md" in out, out)
shutil.rmtree(os.path.join(TLs, "tools")); shutil.rmtree(rd)
for x in ("d1.md", "d2.md", "d3.md", "d4.md", "d5.md", "d6.md"):
    os.remove(os.path.join(TLs, x))
print(f"{sum(res)}/{len(res)}")
