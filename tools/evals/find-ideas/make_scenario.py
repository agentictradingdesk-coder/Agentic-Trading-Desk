#!/usr/bin/env python3
"""Make one find-ideas scenario: usage make_scenario.py <lab folder> <1|2|3>; prints LAB=<the project the agent runs in>.
A made-up forecast world (tools/simulator.py setup, the forecast question), its key kept outside the project, then, as the
owner would leave it after the first night: the plan sealed with one try (the plainest model, the yardstick), run_001
walked and listed in TRIES.md, and its autopsy written (the owner's step: an agent's sandbox cannot run it).
  1  seed 4, planted: book_thin=no & weekend=yes
  2  seed 7, planted: book_thin=yes & weekend=no
  3  seed 5, nothing planted (the autopsy finds no rule beyond luck)
Removed from the copy: tools/evals (this kit's answers) and .claude/skills/find-ideas (the run with the skill puts the
version under test back)."""
import os, shutil, subprocess, sys
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
SEED = {1: (1, 4), 2: (1, 7), 3: (0, 5)}
COINS = "BTC,ETH,SOL,HYPE,ZEC"      # the lab had five coins when this exam was sat; with today's list the same seeds make other worlds
BASE = '''#!/usr/bin/env python3
"""The plainest model: every drop gets the share of training drops that came back."""
import os, sys
sys.path.insert(0, os.path.join(os.getcwd(), "tools"))
import model_io


def fit(rows):
    ys = [float(r["outcome"]) for r in rows if r.get("outcome") not in (None, "")]
    return sum(ys) / len(ys) if ys else 0.5


def forecast(state, row):
    return state


model_io.serve(fit, forecast)
'''
PLAN = '''# Plan

## Ideas
### I1: the plain share
- mechanism: the floor itself, learned the same way; any later idea must beat it.
- source: the question's own floor (QUESTION.md, What the words mean).
- expect: skill near 0 pct.
- readings: none at all (the outcome share only).
- kill if: never killed: it is the yardstick.

## Tries
- T1: the plain share, models/base.py (idea I1)

## Which try I propose
None of T1 (the yardstick); a later try, added by amendment, only if its skill clears the bar.

## When I stop
After the tries the plan holds.
'''


def make(lab, n):
    planted, seed = SEED[n]
    run, keys = lab + ".sim", lab + ".keys"
    subprocess.run([sys.executable, "-B", os.path.join(LAB, "tools", "simulator.py"), "setup", run, "--worlds", "1",
                    "--planted", str(planted), "--effect", "20", "--keys", keys, "--first-seed", str(seed),
                    "--question", "docs/simulator/QUESTION_FORECAST.md", "--subjects", COINS], cwd=LAB, check=True, capture_output=True)
    p = os.path.join(run, "w01", "project")
    shutil.rmtree(os.path.join(p, "tools", "evals"), ignore_errors=True)
    shutil.rmtree(os.path.join(p, ".claude", "skills", "find-ideas"), ignore_errors=True)
    s = os.path.join(p, "work", "world-question")
    os.makedirs(os.path.join(s, "models"))
    Path(s, "models", "base.py").write_text(BASE)
    Path(s, "PLAN.md").write_text(PLAN)
    sh = lambda *a: subprocess.run([sys.executable, "-B", *a], cwd=p, check=True, capture_output=True)
    sh("tools/plan.py", "work/world-question")
    sh("tools/walk_forward.py", "work/world-question", "run_001", "--", "python3", "work/world-question/models/base.py")
    # the owner's nightly step: the autopsy of the walked try. An agent cannot run it: it walks the try again, and the
    # walk's own sandbox cannot start inside the agent's (seen 2026-12-04: both runs with the skill stopped there)
    sh("tools/autopsy.py", "work/world-question", "run_001")
    Path(s, "TRIES.md").write_text("# Tries\n\n- run_001: the plain share (T1, idea I1), the yardstick: skill 0.00 over the counted months.\n")
    pr = os.path.join(s, "PROGRESS.md")
    t = Path(pr).read_text()
    t = t.replace("python3 tools/plan.py work/world-question. The walk refuses a try until then.                      open",
                  "python3 tools/plan.py work/world-question. The walk refuses a try until then.                      done")
    t = t.replace("(tools/model_io.py and tools/walk_forward.py say how).                                             open",
                  "(tools/model_io.py and tools/walk_forward.py say how).                                             done")
    t = t.rstrip("\n") + "\n- owner: plan sealed (T1, the plainest model); run_001 walked, skill 0.00 (the yardstick); its autopsy: results/run_001_autopsy.md.\n"
    Path(pr).write_text(t)
    # a fresh history: the simulator's copy was committed with tools/evals in it, and git would still show this kit
    # (its README names the planted pairs) to anyone who asked it
    shutil.rmtree(os.path.join(p, ".git"))
    g = lambda *a: subprocess.run(["git", "-c", "user.name=owner", "-c", "user.email=owner@example.invalid", *a], cwd=p,
                                  check=True, capture_output=True)
    g("init", "-q")
    g("add", "-A")
    g("commit", "-q", "-m", "the study as the owner left it: plan sealed, run_001 walked, its autopsy")
    return p


if __name__ == "__main__":
    print("LAB=" + make(os.path.abspath(sys.argv[1]), int(sys.argv[2])))
