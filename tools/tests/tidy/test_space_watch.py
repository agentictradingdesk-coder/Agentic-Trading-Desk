"""Planted tests of space_watch.py (no agent, no real drive, no real inbox). usage: python3 test_space_watch.py [<space_watch.py>]"""
import calendar, os, subprocess, sys, tempfile
TOOL = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "space_watch.py")); fails = []
t = tempfile.mkdtemp(prefix="sw_")
inbox = os.path.join(t, "inbox.py")
open(inbox, "w").write("import sys\nopen(%r,'a').write(' '.join(sys.argv[1:5])+'\\n')\n" % os.path.join(t, "SENT"))
st = os.path.join(t, "state"); flag = os.path.join(t, "receipts", "STOP_SCRATCH.txt"); hl = os.path.join(t, "hours.log")
open(hl, "w").write("2026-12-24T09:41:00Z 20261224T09 rc=0 seconds=900\n")
cfg = os.path.join(t, "sw.toml")
open(cfg, "w").write(f'state = "{st}"\nstop_file = "{flag}"\ninbox = "{inbox}"\nalarm_to = ["maestro", "tidy"]\n'
                     f'hours_log = "{hl}"\nhour_lock = "{t}/HOUR.lock"\nstop_scratch_gb = 150\nresume_scratch_gb = 170\nfall_gb = 20\n'
                     f'[drives]\nwdblack = "/Volumes/WDBLACK"\n')
def run(gb, hhmm, *more):
    df = os.path.join(t, "df"); open(df, "w").write("" if gb is None else f"wdblack {int(gb * 1e9)}\n")
    now = calendar.timegm((2026, 12, 24, int(hhmm[:2]), int(hhmm[2:]), 0))
    return subprocess.run([sys.executable, TOOL, "--settings", cfg, "--now", str(now), "--df", df, *more], capture_output=True, text=True)
def sent():
    p = os.path.join(t, "SENT"); return open(p).read().splitlines() if os.path.exists(p) else []
def check(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name); (fails.append(name), print("   ", info[-500:])) if not ok else None
r = run(200, "0900"); check("S1 200 GB at 09:00: no flag, no message", r.returncode == 0 and not os.path.exists(flag) and sent() == [], r.stdout + r.stderr)
r = run(140, "0910"); check("S2 140 GB: flag written, one SAFETY to maestro and tidy", os.path.isfile(flag) and len(sent()) == 2 and "SAFETY" in sent()[0], r.stdout + r.stderr)
r = run(139, "0920"); check("S3 still low: no second SAFETY", len(sent()) == 2, r.stdout)
r = run(160, "0930"); check("S4 160 GB (under the 170 resume): flag stays", os.path.isfile(flag), r.stdout)
r = run(118, "1015"); check("S5 lost 22 GB since 09:20 (over an hour): one fast-fall message each", len(sent()) == 4 and "lost" in sent()[-1], r.stdout + "\n".join(sent()))
r = run(117, "1025"); check("S6 fall message not repeated within the hour", len(sent()) == 4, r.stdout)
r = run(117, "1056"); check("S7 10:56, no hours.log line for 20261224T10: one 'no hour ran' message each", len(sent()) == 6 and "no hour ran" in sent()[-1], r.stdout + "\n".join(sent()))
r = run(117, "1058"); check("S8 not repeated in the same hour", len(sent()) == 6, r.stdout)
os.makedirs(os.path.join(t, "HOUR.lock")); r = run(117, "1156"); os.rmdir(os.path.join(t, "HOUR.lock"))
check("S9 an hour still running is not reported", len(sent()) == 6, r.stdout)
r = run(175, "1200"); check("S10 175 GB, above 170: flag removed", not os.path.exists(flag), r.stdout)
r = run(None, "1210"); r2 = run(None, "1220"); check("S11 the drive cannot be read: one SAFETY each, and not again", len(sent()) == 8 and "cannot be read" in sent()[-1], r.stdout + r2.stdout)
run(140, "1230"); n = len(sent()); run(None, "1240"); check("S12 a full drive that cannot be read is not taken for an empty one: the flag stays", os.path.isfile(flag) and len(sent()) == n + 2)
import shutil; shutil.rmtree(st); n = len(sent()); r = run(90, "1250", "--dry"); check("S13 --dry writes nothing and sends nothing", not os.path.exists(st) and len(sent()) == n and "free wdblack=90.0GB" in r.stdout, r.stdout + r.stderr)
shutil.rmtree(t); print(f"{13 - len(fails)} of 13 pass"); sys.exit(1 if fails else 0)
