import json, os, shutil, sys, tempfile
sys.path.insert(0, sys.argv[1]); import keeper as K
ok = []
def check(name, cond):
    ok.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name)
root = tempfile.mkdtemp(dir=sys.argv[2])
h = os.path.join(root, "toolx"); work = os.path.join(h, ".keeper", "mut_copy")
for d in ("src", "tests", ".keeper", "work_meta"):
    os.makedirs(os.path.join(h, d), exist_ok=True)
open(os.path.join(h, "src", "a.py"), "w").write("def f(x):\n    return x + 1\n")
open(os.path.join(h, "tests", "test_a.py"), "w").write("def test_f(): pass\n")
def meta(keys):
    shutil.rmtree(work, ignore_errors=True); os.makedirs(os.path.join(work, "mutants", "src"))
    json.dump({"exit_code_by_key": {k: None for k in keys}}, open(os.path.join(work, "mutants", "src", "a.py.meta"), "w"))
K100 = [f"src.a.x_f__mutmut_{i}" for i in range(1, 101)]
meta(K100)
sp = os.path.join(h, ".keeper", "mut_sample.txt")
s1 = K.mut_sample(h, work, "ignored")
check("first draw is 60 of 100", len(s1) == 60 and set(s1) <= set(K100))
check("sample file keyed to src_hash", open(sp).read().split("\n")[0] == K.src_hash(h))
c0 = K.code_hash(h)
open(os.path.join(h, "tests", "test_extra_round2.py"), "w").write("def test_more(): pass\n")
check("a new test changes code_hash (the run is redone)", K.code_hash(h) != c0)
shutil.rmtree(work, ignore_errors=True)        # no copy: a matching key must not need one
s2 = K.mut_sample(h, work, "ignored2")
check("a new test keeps the same 60", s2 == s1)
# legacy file (keyed to an old code hash) whose faults all exist: kept, rekeyed
legacy = sorted(K100[:60]); open(sp, "w").write("0123456789abcdef\n" + "\n".join(legacy) + "\n")
meta(K100); s3 = K.mut_sample(h, work, "x")
check("old sample with all faults present is carried over", s3 == legacy)
check("carried sample rekeyed to src_hash", open(sp).read().split("\n")[0] == K.src_hash(h))
# legacy with a fault that no longer exists: redrawn
open(sp, "w").write("0123456789abcdef\n" + "\n".join(legacy[:59] + ["src.a.x_f__mutmut_999"]) + "\n")
meta(K100); s4 = K.mut_sample(h, work, "x")
check("old sample with a missing fault is redrawn (60, all present)", len(s4) == 60 and set(s4) <= set(K100) and "src.a.x_f__mutmut_999" not in s4)
check("the redraw is the seeded one (same as the first draw on this src)", s4 == s1)
# src change with a new fault set: redrawn
open(os.path.join(h, "src", "a.py"), "w").write("def f(x):\n    return x + 2\n")
K150 = [f"src.a.x_g__mutmut_{i}" for i in range(1, 151)]
meta(K150); s5 = K.mut_sample(h, work, "x")
check("new src with new faults: a new sample of 60", len(s5) == 60 and set(s5) <= set(K150))
# 60 faults or fewer: all of them
os.remove(sp); meta(K100[:40]); open(os.path.join(h, "src", "b.py"), "w").write("x=1\n")
check("40 faults: all of them ([])", K.mut_sample(h, work, "x") == [])
check("send uses the keeper's own python", "[sys.executable, INBOX" in open(K.__file__).read() and '["python3", INBOX' not in open(K.__file__).read())
shutil.rmtree(root)
print(f"{sum(ok)} of {len(ok)} passed"); sys.exit(0 if all(ok) else 1)
