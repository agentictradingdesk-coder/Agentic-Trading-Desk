#!/usr/bin/env python3
"""Makes tests/prices.csv: twelve shares that do not exist, eighty days, and seven things on the last day that somebody has to notice."""
import csv
import datetime
import os
import random

NAMES = "ALDER BIRCH CEDAR ELM FIR HAZEL LARCH MAPLE OAK PINE ROWAN WILLOW".split()
r = random.Random(7)
day, days = datetime.date(2026, 8, 31), []
while len(days) < 80:
    if day.weekday() < 5:
        days.append(day.isoformat())
    day += datetime.timedelta(1)
rows = []
for n, name in enumerate(NAMES):
    price, calm = 20 + 13 * n, 0.004 + 0.0015 * n
    for k, d in enumerate(days):
        old, price = price, price * (1 + r.gauss(0, calm))
        last = k == len(days) - 1
        c = price
        if name == "BIRCH" and last:
            c = old * 0.503                                                    # a split, 1 to 2
        if name == "FIR" and last:
            c = old * 10.02                                                    # the point in the wrong place
        if name == "MAPLE" and last:
            c = old * 1.187                                                    # a real jump: somebody wants to buy the company
        if name == "ELM" and k >= len(days) - 6:
            c = price = old                                                    # frozen
        high, low = max(old, c) * (1 + calm / 3), min(old, c) * (1 - calm / 3)
        volume = int(r.lognormvariate(12, 0.4))
        if name == "PINE" and last:
            continue                                                           # missing
        if name == "ROWAN" and last:
            c = high * 1.05                                                    # outside of its own day
        row = [d, name, f"{old:.2f}", f"{high:.2f}", f"{low:.2f}", f"{c:.2f}", volume]
        rows.append(row)
        if name == "HAZEL" and last:
            rows.append(row[:5] + [f"{c * 1.01:.2f}", volume])                 # there twice
        price = c if name in ("BIRCH", "MAPLE") else price
rows.sort(key=lambda x: (x[0], x[1]))
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "prices.csv"), "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["date", "name", "open", "high", "low", "close", "volume"])
    w.writerows(rows)
