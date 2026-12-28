#!/usr/bin/env python3
"""Makes tests/prices.csv: eight shares that do not exist, seventy days. On the last day OAK falls, MAPLE jumps, and FIR does something odd."""
import csv
import datetime
import os
import random

r, day, days = random.Random(11), datetime.date(2026, 9, 14), []
while len(days) < 70:
    if day.weekday() < 5:
        days.append(day.isoformat())
    day += datetime.timedelta(1)
LAST = {"OAK": 0.941, "MAPLE": 1.072, "FIR": 0.963, "ALDER": 1.004, "BIRCH": 1.012, "CEDAR": 0.998, "ELM": 1.003, "PINE": 0.995}
out = []
for n, (name, last) in enumerate(LAST.items()):
    price, calm = 24 + 17 * n, 0.008 + 0.001 * n
    for k, d in enumerate(days):
        price *= last if k == len(days) - 1 else 1 + r.gauss(0.0004, calm if name != "FIR" else 0.005)
        out.append((d, name, f"{price:.2f}"))
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "prices.csv"), "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(("date", "name", "close"))
    w.writerows(sorted(out))
