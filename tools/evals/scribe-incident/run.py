#!/usr/bin/env python3
"""Run one arm of the scribe-incident test: usage run.py <with|without> <work folder outside the lab> [scenario ...].
       run.py make <work folder outside the lab> [scenario ...]        only sets the scenarios up: no agent starts, and it costs nothing
For each scenario: plays the drill with the made-up hour of examples/data_hour (it needs a Python with pyarrow, pandas and numpy: LAB_PYTHON), makes a
fresh copy of the lab (copy_lab.py says what it leaves out: the drill's answer among it), puts the drill's files in data/recorder/, the skill folder
only for "with"; runs claude --agent scribe on TASK.md; grades the note; writes RESULT_<arm>_<n>.json in the work folder."""
import json, os, shutil, subprocess, sys, time
from pathlib import Path

# The agent runs as a plain command-line session: only these settings pass from the shell that starts the test. A run
# started from inside another Claude session would otherwise inherit that session's settings and send every write
# permission to a parent that cannot answer (seen 4 Dec 2026: every note refused).
KEEP_ENV = ("HOME", "PATH", "USER", "LOGNAME", "SHELL", "LANG", "TERM", "TMPDIR", "CLAUDE_CONFIG_DIR")
CLEAN_ENV = {k: os.environ[k] for k in KEEP_ENV if k in os.environ}
HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
FAULT = {1: "outage", 2: "silent_coin", 3: "not_published"}
sys.path.insert(0, os.path.dirname(HERE))
from copy_lab import copy_lab  # noqa: E402

if len(sys.argv) < 3 or sys.argv[1] not in ("with", "without", "make"):
    sys.exit(__doc__)
arm, work = sys.argv[1], os.path.abspath(sys.argv[2])
scen = [int(x) for x in sys.argv[3:]] or [1, 2, 3]
assert not work.startswith(LAB), "the work folder must be outside the lab"
os.makedirs(work, exist_ok=True)
task = Path(HERE, "TASK.md").read_text()
for n in scen:
    d = os.path.join(work, "%s_%d" % (arm, n))
    drill, lab = d + "_drill", os.path.join(d, "lab")
    subprocess.run([sys.executable, "-B", os.path.join(LAB, "examples", "data_hour", "example.py"), drill, "--fault", FAULT[n]],
                   check=True, capture_output=True)
    copy_lab(lab)
    os.makedirs(os.path.join(lab, "data", "recorder"))
    shutil.copytree(os.path.join(drill, "1_record", "recorder_root"), os.path.join(lab, "data", "recorder", "root"))
    shutil.copytree(os.path.join(drill, "2_refill"), os.path.join(lab, "data", "recorder", "refill"))
    if arm == "with":
        shutil.copytree(os.path.join(HERE, "skill"), os.path.join(lab, ".claude", "skills", "scribe-incident"))
    if arm == "make":
        print(f"{n}: ready in {lab}; mark a note with: python3 {os.path.join(HERE, 'grade.py')} <the note> {n}", flush=True)
        continue
    t0 = time.time()
    r = subprocess.run(["claude", "--agent", "scribe", "-p", task, "--permission-mode", "acceptEdits", "--max-turns", "40",
                        "--output-format", "json"], cwd=lab, capture_output=True, text=True, timeout=3600, env=CLEAN_ENV)
    mins = (time.time() - t0) / 60
    try:
        js = json.loads(r.stdout)
    except ValueError:
        js = {"raw": r.stdout[-2000:], "err": r.stderr[-2000:]}
    note = os.path.join(lab, "ops", "incidents", "drill-20260101", "NOTE.md")
    g = subprocess.run([sys.executable, os.path.join(HERE, "grade.py"), note, str(n)], capture_output=True, text=True) if os.path.isfile(note) else None
    res = {"arm": arm, "scenario": n, "fault": FAULT[n], "minutes": round(mins, 1), "note": os.path.isfile(note),
           "pass": bool(g) and g.returncode == 0, "grade": g.stdout if g else "no note", "turns": js.get("num_turns"),
           "usage": js.get("usage"), "cost_usd": js.get("total_cost_usd"), "result": (js.get("result") or "")[-1500:], "permission_denials": js.get("permission_denials")}
    # a run stopped by the account's usage limit says nothing about the skill: kept, marked, never counted
    res["valid"] = "usage limit" not in res["result"] and "hit your" not in res["result"]
    Path(work, "RESULT_%s_%d.json" % (arm, n)).write_text(json.dumps(res, indent=1))
    print(json.dumps({k: res[k] for k in ("arm", "scenario", "pass", "valid", "minutes", "turns")}), flush=True)
