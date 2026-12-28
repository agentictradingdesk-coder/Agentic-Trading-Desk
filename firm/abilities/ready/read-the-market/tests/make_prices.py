#!/usr/bin/env python3
"""Makes tests/prices.csv: six shares that do not exist, 170 days. On the last day OAK falls alone, with many more people trading than usual."""
import csv
import datetime
import os
import random

r, day, days = random.Random(5), datetime.date(2026, 4, 27), []
while len(days) < 170:
    if day.weekday() < 5:
        days.append(day.isoformat())
    day += datetime.timedelta(1)
out, market = [], [r.gauss(0.0002, 0.006) for _ in days]
market[-1] = 0.001
for n, name in enumerate(("OAK", "ALDER", "BIRCH", "CEDAR", "ELM", "PINE")):
    price = 30 + 20 * n
    for k, d in enumerate(days):
        own, vol = r.gauss(0, 0.007 + 0.001 * n), r.lognormvariate(11, 0.35)
        if name == "OAK" and k == len(days) - 1:
            own, vol = -0.062, 60000 * 5.2
        price *= 1 + market[k] + own
        out.append((d, name, f"{price:.2f}", int(vol)))
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "prices.csv"), "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(("date", "name", "close", "volume"))
    w.writerows(sorted(out))
