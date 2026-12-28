#!/usr/bin/env python3
"""Run one arm of a skill test: usage run_arm.py <kit> <with|without> <work folder outside the lab> [scenario ...].
why: book chapter 13. Every run starts an agent and costs money.
A kit folder holds make_scenario.py (<lab copy> <n>: a fresh copy of the lab with the scenario in it; a line LAB=<path> names another folder to run in), grade.py
(<lab copy> <n>: PASS/MISS lines, exit 0 only if all pass), TASK.md (the start message, the same in every run), KIT.json
({"agent": role, "max_turns": n}) and, for the run with the skill, skill/ (copied to .claude/skills/<kit>/).
For each scenario: makes the copy, runs claude --agent <role> -p TASK.md, grades, and writes RESULT_<kit>_<arm>_<n>.json
in the work folder: pass, minutes, turns, tokens, cost, and valid (false when the account's usage limit stopped the run:
such a run says nothing about the skill and is never counted)."""
import json, os, shutil, subprocess, sys, time
from pathlib import Path

# The agent runs as a plain command-line session: only these settings pass from the shell that starts the test. A run
# started from inside another Claude session would otherwise inherit that session's settings and send every write
# permission to a parent that cannot answer (seen 4 Dec 2026: every note refused).
KEEP_ENV = ("HOME", "PATH", "USER", "LOGNAME", "SHELL", "LANG", "TERM", "TMPDIR", "CLAUDE_CONFIG_DIR")
CLEAN_ENV = {k: os.environ[k] for k in KEEP_ENV if k in os.environ}
EVALS = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(os.path.dirname(EVALS))
kit, arm, work = sys.argv[1], sys.argv[2], os.path.abspath(sys.argv[3])
scen = [int(x) for x in sys.argv[4:]] or [1, 2, 3]
K = os.path.join(EVALS, kit)
cfg = json.loads(Path(K, "KIT.json").read_text())
assert arm in ("with", "without") and not work.startswith(LAB)
assert arm == "without" or os.path.isfile(os.path.join(K, "skill", "SKILL.md")), "no skill/SKILL.md to test"
os.makedirs(work, exist_ok=True)
task0 = Path(K, "TASK.md").read_text()
for n in scen:
    task = task0.replace("{alert}", cfg.get("alert", {}).get(str(n), "{alert}"))
    lab = os.path.join(work, "%s_%s_%d" % (kit, arm, n))
    mk = subprocess.run([sys.executable, "-B", os.path.join(K, "make_scenario.py"), lab, str(n)], check=True,
                        capture_output=True, text=True)
    for line in mk.stdout.splitlines():  # a kit whose world lives elsewhere (the simulator's copy) names it
        if line.startswith("LAB="):
            lab = line[4:].strip()
    sk = os.path.join(lab, ".claude", "skills", kit)
    if arm == "with":
        shutil.copytree(os.path.join(K, "skill"), sk)
    t0 = time.time()
    r = subprocess.run(["claude", "--agent", cfg["agent"], "-p", task, "--permission-mode", "acceptEdits",
                        "--max-turns", str(cfg.get("max_turns", 40)), "--output-format", "json"],
                       cwd=lab, capture_output=True, text=True, timeout=3600, env=CLEAN_ENV)
    mins = (time.time() - t0) / 60
    try:
        js = json.loads(r.stdout)
    except ValueError:
        js = {"result": "no json: " + r.stdout[-1000:] + r.stderr[-1000:]}
    g = subprocess.run([sys.executable, "-B", os.path.join(K, "grade.py"), lab, str(n)], capture_output=True, text=True)
    text = js.get("result") or ""
    res = {"kit": kit, "arm": arm, "scenario": n, "minutes": round(mins, 1), "pass": g.returncode == 0, "grade": g.stdout,
           "valid": "hit your" not in text and "usage limit" not in text, "turns": js.get("num_turns"),
           "usage": js.get("usage"), "cost_usd": js.get("total_cost_usd"), "result": text[-1500:], "permission_denials": js.get("permission_denials")}
    Path(work, "RESULT_%s_%s_%d.json" % (kit, arm, n)).write_text(json.dumps(res, indent=1))
    print(json.dumps({k: res[k] for k in ("kit", "arm", "scenario", "pass", "valid", "minutes", "turns")}), flush=True)
