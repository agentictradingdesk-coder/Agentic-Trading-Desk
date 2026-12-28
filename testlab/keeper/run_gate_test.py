"""install gate test (8 Dec 2026 TESTLAB): a copy of lab_install.py in a scratch keeper folder, with a fake program."""
import os, sys, subprocess, time, glob, shutil
kd = sys.argv[1]; LI = os.path.join(kd, "lab_install.py"); team = os.path.dirname(os.path.dirname(kd))
res = []
def ok(n, c, x=""):
    res.append(bool(c)); print(("PASS " if c else "FAIL ") + n, str(x)[:1500])
def li(*a):
    r = subprocess.run([sys.executable, "-B", LI, *a], capture_output=True, text=True, cwd=team)
    return r.returncode, (r.stdout + r.stderr).strip()
for p in glob.glob(os.path.join(kd, "foo.py*")) + glob.glob(os.path.join(kd, "bar.py")) + [os.path.join(kd, "INSTALLS.tsv")]:
    if os.path.exists(p): os.remove(p)
foo = os.path.join(kd, "foo.py"); open(foo, "w").write("X = 1\n"); open(os.path.join(kd, "test_foo.py"), "w").write("")
rc, out = li("baseline"); rows = open(os.path.join(kd, "INSTALLS.tsv")).read()
ok("G1 baseline: a row for each watched program, none for test_*", rc == 0 and "foo.py" in rows and "lab_install.py" in rows and "test_foo.py" not in rows, out)
rc, out = li("check"); ok("G2 after the baseline nothing is flagged", rc == 0, out)
open(foo, "a").write("Y = 2\n"); rc, out = li("check")
ok("G3 a live edit is flagged", rc == 1 and "CHANGED WITHOUT THE GATE" in out and "foo.py" in out, out)
open(foo, "w").write("X = 1\n")
sc = os.path.join(team, "stage_gate_tmp"); os.makedirs(sc, exist_ok=True)
stg = os.path.join(sc, "foo.py"); open(stg, "w").write("X = 3\n"); time.sleep(1.1)
proof = os.path.join(sc, "PROOF.txt"); open(proof, "w").write("tested foo.py: X is 3\n")
T = ["--", sys.executable, "-c", "import os,sys; sys.exit(0 if open(os.environ['STAGED']).read()=='X = 3\\n' else 5)"]
rc, out = li("install", stg, foo, os.path.join(sc, "NOPE.txt"), "x1", *T); ok("G4a no proof: refused", rc == 1 and "no proof" in out, out)
open(os.path.join(sc, "OTHER.txt"), "w").write("tested something else\n")
rc, out = li("install", stg, foo, os.path.join(sc, "OTHER.txt"), "x1", *T); ok("G4b proof not naming the file: refused", rc == 1 and "does not name" in out, out)
os.utime(proof, (time.time() - 100, time.time() - 100))
rc, out = li("install", stg, foo, proof, "x1", *T); ok("G4c proof older than the staged file: refused", rc == 1 and "older" in out, out)
os.utime(proof, None)
rc, out = li("install", stg, foo, proof, "x1", "--", sys.executable, "-c", "import sys; sys.exit(3)"); ok("G4d failing test: refused", rc == 1 and "exited 3" in out, out)
rc, out = li("install", stg, foo, proof, "x 1", *T); ok("G4e label not one word: refused", rc == 1 and "label" in out, out)
rc, out = li("install", stg, foo, proof, "x1"); ok("G4f no test command: refused (usage)", rc != 0, out[:60])
open(stg + ".same", "w").write("X = 1\n")
ok("G4g live file unchanged after every refusal", open(foo).read() == "X = 1\n")
rc, out = li("install", stg, foo, proof, "x1", *T)
tw = glob.glob(foo + ".pre_TESTLAB_*_x1")
ok("G5 a good install: live replaced, twin kept, row written", rc == 0 and open(foo).read() == "X = 3\n" and len(tw) == 1 and open(tw[0]).read() == "X = 1\n", out)
rc, out = li("check"); ok("G5b after the install nothing is flagged", rc == 0, out)
open(os.path.join(kd, "bar.py"), "w").write("Z = 1\n"); rc, out = li("check")
ok("G6 a new program with no row is flagged", rc == 1 and "bar.py" in out and "never" in out, out)
for p in glob.glob(os.path.join(kd, "foo.py*")) + [os.path.join(kd, "bar.py"), os.path.join(kd, "test_foo.py"), os.path.join(kd, "INSTALLS.tsv")]:
    if os.path.exists(p): os.remove(p)
shutil.rmtree(sc)
print(f"{sum(res)}/{len(res)}")
