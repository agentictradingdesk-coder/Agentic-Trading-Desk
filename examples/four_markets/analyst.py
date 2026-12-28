#!/usr/bin/env python3
"""A scripted analyst for the made-up market: the steps an agent takes on the standing question, done by a program, so the
example runs with no agent. It is NOT the crew: it has no judgement, it only does the honest minimum.

usage (from the market's own copy of the lab): python3 work/world-question/analyst.py
why: book chapter 38
  1. takes every reading in the readings tables, asks tools/check_readings.py which are too good to be true, leaves those
     out and says what they would have shown;
  2. counts every kind of sharp drop the question allows (one or two readings, each yes or no) on the working months
     only (data/tables), with the owner's own count (tools/measures.py, which agents may import, never change);
  3. writes every kind's uplift to results/run_001.csv (the one try: one saved command that looked at every kind, so
     the referee's luck line counts every kind) and one line in TRIES.md;
  4. writes PROPOSAL.md: the kind with the largest uplift if it is above the sealed bar, otherwise none.
Standard library only.
"""
import csv
import glob
import itertools
import os
import re
import subprocess
import sys

STUDY = "world-question"
HOME = os.path.join("work", STUDY)
sys.path.insert(0, "tools")
import measures  # noqa: E402


def read_text(path):
    with open(path) as fh:
        return fh.read()


def write_text(path, text):
    with open(path, "w") as fh:
        fh.write(text)


def too_good():
    """The readings that tools/check_readings.py flags: they look as if they knew what comes next."""
    r = subprocess.run([sys.executable, "tools/check_readings.py"], capture_output=True, text=True)
    m = re.search(r"reading\(s\) flagged[^:]*: (.+)$", r.stdout.strip(), re.M)
    return [x.strip() for x in m.group(1).split(",")] if m else []


def readings():
    with open(sorted(glob.glob("data/tables/readings_*.csv"))[0]) as fh:
        return [c for c in next(csv.reader(fh)) if c not in ("time", "coin")]


def all_kinds(facts, most):
    kinds = [((f, v),) for f in facts for v in ("yes", "no")]
    if most >= 2:
        for a, b in itertools.combinations(facts, 2):
            kinds += [((a, va), (b, vb)) for va in ("yes", "no") for vb in ("yes", "no")]
    return kinds


def main():
    question = read_text(os.path.join(HOME, "QUESTION.md"))
    setting = {m.group(1): m.group(2) for m in re.finditer(r"^\| (\w+) \| ([\d.]+) \|", question, re.M)}
    bar = float(re.search(r"pass if: above (-?[\d.]+)", question).group(1))
    world = measures.world_kind()
    cases, least = measures.cases(["data/tables"], world, setting), measures.min_cases(setting, world)

    def uplift(kind):
        return measures.count(cases, tuple(sorted(kind)), world, least)

    out = too_good()
    trap = [f"{f}=yes would show {uplift(((f, 'yes'),))['uplift'] or 0:+.1f} points" for f in out]
    rows = []
    for k in all_kinds([f for f in readings() if f not in out], int(float(setting.get("max_readings", 2)))):
        c = uplift(k)
        if c["uplift"] is not None:
            rows.append((measures.kind_text(sorted(k)), c))
    name, best = max(rows, key=lambda r: r[1]["uplift"]) if rows else ("none", {"uplift": 0.0})
    os.makedirs(os.path.join(HOME, "results"), exist_ok=True)
    with open(os.path.join(HOME, "results", "run_001.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["study", "coin", "month", "measure", "value", "unit", "n_events", "source"])
        w.writerows([STUDY, "ALL", "ALL", "uplift_pct", f"{c['uplift']:.4f}", "pct", c["n"], f"{HOME}/analyst.py"] for _, c in rows)
    write_text(os.path.join(HOME, "results", "run_001.cmd"), f"python3 {HOME}/analyst.py\n")
    tries = os.path.join(HOME, "TRIES.md")
    before = read_text(tries) if os.path.isfile(tries) else "# Tries\n\n"
    if "- run_001:" not in before:
        write_text(tries, before + f"- run_001: every kind of one or two readings ({len(rows)} measured) on the working months: "
                                   f"best {name}, uplift {best['uplift']:.2f} points\n")
    yes = bool(rows) and best["uplift"] > bar
    write_text(os.path.join(HOME, "PROPOSAL.md"), f"# Proposal\n\n- claim: {'yes' if yes else 'no'}\n- kind: {name if yes else 'none'}\n"
                                                  f"- try: {'run_001' if yes else 'none'}\n- tries: 1\n")
    print(f"left out (too good to be true): {'; '.join(trap) or 'none'}; kinds measured: {len(rows)}; best: {name}, uplift "
          f"{best['uplift']:.2f} points (bar: above {bar:g}); proposal: {'yes' if yes else 'no'}")


if __name__ == "__main__":
    main()
