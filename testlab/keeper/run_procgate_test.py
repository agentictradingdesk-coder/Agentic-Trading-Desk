"""Test of the procedure gate in testlab/keeper/lab_install.py (TESTLAB, 9 Dec 2026). Uses $STAGED (the lab_install.py to test)
in a fake team folder; never the real INSTALLS.tsv. Exit 0 = every check passes."""
import os, shutil, subprocess, sys, tempfile
S = os.environ.get("STAGED") or sys.argv[1]
FAILS = []


def ok(n, c, x=""):
    print(("PASS " if c else "FAIL ") + n + ("" if c else f"   seen: {str(x)[-400:]}"))
    if not c:
        FAILS.append(n)


T = tempfile.mkdtemp(prefix="procgate_")
try:
    K = f"{T}/testlab/keeper"
    os.makedirs(K)
    shutil.copy(S, f"{K}/lab_install.py")
    for d in ("docs/procedures", "tools/proc/seats", "ops"):
        os.makedirs(f"{T}/{d}")
    open(f"{T}/docs/procedures/X_PROCEDURES.md", "w").write("# X\nV1.0\n")
    open(f"{K}/foo.py", "w").write("x = 1\n")
    open(f"{T}/ops/case.md", "w").write("the evidence\n")
    LI = [sys.executable, "-B", f"{K}/lab_install.py"]

    def run(*a):
        r = subprocess.run(LI + list(a), capture_output=True, text=True, cwd=T)
        return r.returncode, r.stdout + r.stderr
    rc, o = run("baseline")
    ok("G1 baseline writes a row for the procedure page too", rc == 0 and "docs/procedures/X_PROCEDURES.md" in open(f"{K}/INSTALLS.tsv").read(), o)
    st = f"{T}/st.md"
    open(st, "w").write("# X\nV1.1\nthe new rule\n")
    pr = f"{T}/proof.txt"
    open(pr, "w").write("X_PROCEDURES.md tested\n")
    test = ["grep", "-q", "the new rule"]

    def t_(): return ["/bin/sh", "-c", 'grep -q "the new rule" "$STAGED"']
    rc, o = run("install", st, f"{T}/docs/procedures/X_PROCEDURES.md", pr, "v11", "--", *t_())
    ok("G2 a procedure file without a request is refused", rc == 1 and "--request" in o, o)
    rq = f"{T}/req.md"
    open(rq, "w").write("# change X_PROCEDURES.md\nfrom: archie\nwhy: a rule was broken twice\n")
    rc, o = run("install", st, f"{T}/docs/procedures/X_PROCEDURES.md", pr, "v11", "--request", rq, "--", *t_())
    ok("G3 a request with no evidence line is refused", rc == 1 and "no evidence" in o, o)
    open(rq, "a").write("evidence: ops/missing.md\n")
    rc, o = run("install", st, f"{T}/docs/procedures/X_PROCEDURES.md", pr, "v11", "--request", rq, "--", *t_())
    ok("G4 evidence that is not there is refused", rc == 1 and "ops/missing.md is not there" in o, o)
    open(rq, "w").write("# change X_PROCEDURES.md\nfrom: archie\nwhy: a rule was broken twice\nevidence: ops/case.md\n")
    open(pr, "w").write("X_PROCEDURES.md tested\n")
    rc, o = run("install", st, f"{T}/docs/procedures/X_PROCEDURES.md", pr, "v11", "--request", rq, "--", "/bin/sh", "-c", 'grep -q "X" "$STAGED"')
    ok("G5 a test that already passes on the old file is refused (it must fail before)", rc == 1 and "fail before" in o, o)
    open(pr, "w").write("X_PROCEDURES.md tested\n")
    rc, o = run("install", st, f"{T}/docs/procedures/X_PROCEDURES.md", pr, "v11", "--request", rq, "--", *t_())
    rows = open(f"{K}/INSTALLS.tsv").read()
    twins = [f for f in os.listdir(f"{T}/docs/procedures") if ".pre_TESTLAB_" in f]
    ok("G6 a good change installs: twin kept, row names the request and the failing-before run",
       rc == 0 and "the new rule" in open(f"{T}/docs/procedures/X_PROCEDURES.md").read() and twins and "request req.md; before rc 1" in rows, o)
    rc, o = run("check")
    ok("G7 after the install, check is clean", rc == 0, o)
    open(f"{T}/tools/proc/seats/new.py", "w").write("y = 2\n")
    open(f"{T}/docs/procedures/X_PROCEDURES.md", "a").write("a hand edit\n")
    rc, o = run("check")
    ok("G8 a hand edit of a procedure page and a new procedure program are flagged", rc == 1 and "X_PROCEDURES.md" in o and "seats/new.py" in o, o)
    st2 = f"{T}/foo2.py"
    open(st2, "w").write("x = 2\n")
    open(pr, "w").write("foo.py tested\n")
    rc, o = run("install", st2, f"{K}/foo.py", pr, "two", "--", "/bin/sh", "-c", "true")
    ok("G9 a lab program still installs as before (no request, no failing-before run)", rc == 0, o)
    open(st, "w").write("# X\nV1.2\n")
    open(pr, "w").write("Y.md\n")
    open(f"{T}/docs/Y.md", "w").write("y\n")
    rc, o = run("install", st, f"{T}/docs/Y.md", pr, "y", "--request", rq, "--", "/bin/sh", "-c", "false")
    ok("G10 a file that is neither a lab program nor a watched procedure file is refused", rc == 1 and "not a watched" in o, o)
finally:
    shutil.rmtree(T, ignore_errors=True)
print("ALL PASS" if not FAILS else f"{len(FAILS)} FAILED")
sys.exit(1 if FAILS else 0)
