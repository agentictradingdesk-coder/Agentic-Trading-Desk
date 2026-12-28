import os, sys, tempfile, time
sys.path.insert(0, sys.argv[1]); import keeper as K
ok = []
def check(n, c): ok.append(bool(c)); print(("PASS " if c else "FAIL ") + n)
h = tempfile.mkdtemp(dir=sys.argv[2])
for p in ("src/a.py", "tests/test_a.py", "scratch/v1_first_20261208T163211Z/out_11/rows.parquet", "scratch/mine/x.txt"):
    os.makedirs(os.path.dirname(os.path.join(h, p)), exist_ok=True); open(os.path.join(h, p), "w").write("x")
hf = K.home_files(h)
check("home_files leaves out the keeper's V1 judge runs", not any(x.startswith("scratch/v1_") for x in hf))
check("home_files keeps a member's own scratch and the code", {"src/a.py", "tests/test_a.py", "scratch/mine/x.txt"} <= hf)
sn = K.snapshot(h)
check("the step snapshot leaves out scratch/v1_", not any(x.startswith("scratch/v1_") for x in sn) and "scratch/mine/x.txt" in sn)
sys.path.insert(0, sys.argv[3]); import scratch_check as SC
lab = tempfile.mkdtemp(dir=sys.argv[2]); mark = time.time() - 5
for p in ("testlab/tools/echo_share/scratch/v1_first_X/out_2/a", "testlab/tools/echo_share/scratch/left.txt"):
    os.makedirs(os.path.dirname(os.path.join(lab, p)), exist_ok=True); open(os.path.join(lab, p), "w").write("x")
found = [os.path.relpath(x, lab) for x in SC.left(lab, "tester6", "-", mark)]
check("scratch_check does not send the keeper's v1 runs to a member", found == ["testlab/tools/echo_share/scratch/left.txt"])
print("ALL PASS" if all(ok) else "FAILED", f"{sum(ok)}/{len(ok)}"); sys.exit(0 if all(ok) else 1)
