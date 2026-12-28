"""release_watch drill (TESTLAB 9 Dec 2026): a planted lab with 3 finished tools (one released, one held with a reason in its own
log, one held and fixed after the hold), one open tool, and scripts calling MODEL1 and a released tool's dev src.
STAGED = the release_watch.py to test. PASS when: held lists exactly the 2 unreleased finished tools with the reason, writes one
note each (not twice on a second run), sets the fixed tool's marker aside; callers finds both planted calls and not the tool's
own src nor a twin."""
import os, subprocess, sys, tempfile, time
P = os.environ["STAGED"]; w = tempfile.mkdtemp(prefix="rwdrill_"); lab, rel, tlab = (os.path.join(w, x) for x in ("lab", "rel", "tlab"))
def put(p, s=""):
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write(s)
for t in ("rel_ok", "held_a", "held_fixed"): put(f"{lab}/testlab/tools/{t}/STATUS.md", "All steps passed\n")
put(f"{lab}/testlab/tools/open_one/STATUS.md", "at B3\n")
os.makedirs(f"{rel}/TestLab/rel_ok/REL_OK_V1_0"); os.symlink("REL_OK_V1_0", f"{rel}/TestLab/rel_ok/current")
put(f"{lab}/ops/flow_guard/release_held_a.log", "tests from the copy\nNOT RELEASED: tests failed from the copy: 2 failed\n")
put(f"{lab}/ops/flow_guard/release_held_held_a"); put(f"{lab}/ops/flow_guard/release_held_held_fixed")
time.sleep(1.1); put(f"{lab}/testlab/tools/held_fixed/src/x.py", "fixed = 1\n")
put(f"{lab}/work/s1/a.py", "sys.path.insert(0, '/V/MODEL1/tool_v4')\n")
put(f"{lab}/work/s1/b.py", "run('testlab/tools/rel_ok/src/rel_ok.py')\n")
put(f"{lab}/work/s1/b.py.pre_X", "run('testlab/tools/rel_ok/src/rel_ok.py')\n")
put(f"{lab}/testlab/tools/rel_ok/tests/t.py", "SRC='testlab/tools/rel_ok/src/rel_ok.py'\n")
env = dict(os.environ, RW_LAB=lab, RW_REL=rel, RW_TLAB=tlab)
r1 = subprocess.run([sys.executable, P, "held"], capture_output=True, text=True, env=env)
r2 = subprocess.run([sys.executable, P, "held"], capture_output=True, text=True, env=env)
c = subprocess.run([sys.executable, P, "callers"], capture_output=True, text=True, env=env)
c2 = subprocess.run([sys.executable, P, "callers"], capture_output=True, text=True, env=env)
cn = [f for f in os.listdir(f"{lab}/ops/labowner") if f.endswith("_calls_from_work.md")]
notes = sorted(f for f in os.listdir(f"{lab}/ops/labowner") if "_release_held_" in f)
fails = []
if r1.returncode != 1 or "HELD held_a - NOT RELEASED: tests failed from the copy: 2 failed" not in r1.stdout: fails.append("held_a reason " + r1.stdout + r1.stderr)
if "HELD held_fixed" not in r1.stdout or "rel_ok" in r1.stdout or "open_one" in r1.stdout: fails.append("held list " + r1.stdout)
if len(notes) != 2: fails.append(f"notes {notes}")
if os.path.exists(f"{lab}/ops/flow_guard/release_held_held_fixed") or not any(".aside_" in f for f in os.listdir(f"{lab}/ops/flow_guard")): fails.append("fixed marker not set aside")
if not os.path.exists(f"{lab}/ops/flow_guard/release_held_held_a"): fails.append("unfixed marker moved")
if c.returncode != 1 or "work/s1/a.py" not in c.stdout or "work/s1/b.py -" not in c.stdout: fails.append("callers missed " + c.stdout + c.stderr)
if ".pre_X" in c.stdout or "rel_ok/tests" in c.stdout: fails.append("callers flagged a twin or the tool's own home " + c.stdout)
if len(cn) != 1: fails.append(f"calls notes {cn} (one on the first scan, none on the second)")
print("FAIL: " + " | ".join(fails) if fails else "PASS release_watch drill"); sys.exit(1 if fails else 0)
