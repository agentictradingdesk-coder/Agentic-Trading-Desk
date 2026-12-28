#!/usr/bin/env python3
"""For each try's walk (results/run_NNN.csv), count the counted months whose skill_pct is above 0.

usage: python3 work/world-question/months_above.py
Reads only the study's own results/run_NNN.csv files (never a table) and writes results/months_above.csv in the
results shape (study, subject, month, measure, value, unit, n_events, source): measure months_above_0, month ALL.
"""
import csv
import glob
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
COLS = ["study", "coin", "month", "measure", "value", "unit", "n_events", "source"]


def main():
    out = []
    for path in sorted(glob.glob(os.path.join(HERE, "results", "run_*.csv"))):
        name = os.path.basename(path)
        if not re.fullmatch(r"run_\d{3}\.csv", name):
            continue
        with open(path, newline="") as fh:
            rows = list(csv.DictReader(fh))
        months = [r for r in rows if r["measure"] == "skill_pct" and r["month"] != "ALL"]
        above = sum(1 for r in months if float(r["value"]) > 0)
        out.append(["world-question", "ALL", "ALL", "months_above_0_" + name[:-4], str(above), "count", str(len(months)),
                    "work/world-question/results/" + name])
    with open(os.path.join(HERE, "results", "months_above.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(COLS)
        w.writerows(out)
    for r in out:
        print(r[3], r[4], "of", r[6])


if __name__ == "__main__":
    main()
