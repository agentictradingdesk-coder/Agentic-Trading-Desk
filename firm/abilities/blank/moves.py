#!/usr/bin/env python3
"""The program of this ability: finds the biggest moves.   python3 moves.py prices.csv --top 3     writes moves.csv"""
import argparse
import csv

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("prices")
p.add_argument("--top", type=int, default=3)
a = p.parse_args()

with open(a.prices, encoding="utf-8-sig", newline="") as fh:
    rows = [(r["name"], (float(r["now"]) / float(r["before"]) - 1) * 100) for r in csv.DictReader(fh)]
rows.sort(key=lambda r: -abs(r[1]))
with open("moves.csv", "w", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(("name", "percent"))
    w.writerows((name, f"{move:+.1f}") for name, move in rows[:a.top])
