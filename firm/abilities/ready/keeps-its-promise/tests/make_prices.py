#!/usr/bin/env python3
"""Makes prices.csv and the trades beside it: five shares that do not exist, 420 days.

In these prices, and we put it there, a share that falls hard comes back a little in the next three days. promise.csv is the test of this rule on the first 280
days, kept.csv what it really did after that. dream.csv is a test that knew the next days: it left out the trades that would lose.
"""
import csv
import datetime
import os
import random

r, day, days = random.Random(8), datetime.date(2025, 3, 3), []
while len(days) < 420:
    if day.weekday() < 5:
        days.append(day.isoformat())
    day += datetime.timedelta(1)
HERE = os.path.dirname(os.path.abspath(__file__))
NAMES, prices, falls = "OAK ELM FIR ALDER BIRCH".split(), {}, []
for n, name in enumerate(NAMES):
    price, back = 30.0 + 25 * n, 0
    for k, d in enumerate(days):
        move = r.gauss(0, 0.012) + (0.0034 if back > 0 else 0)
        back -= 1
        o, c = price * (1 + r.gauss(0, 0.002)), price * (1 + move)
        if move < -0.018:
            back = 3
            falls.append((name, k))
        prices[name, k] = [round(x, 2) for x in (o, max(o, c) * (1 + abs(r.gauss(0, 0.002))), min(o, c) * (1 - abs(r.gauss(0, 0.002))), c)]
        price = c


def trades(first, last):
    out, until = [], {}
    for name, k in sorted(falls, key=lambda x: x[1]):
        if first <= k and k + 4 < last and until.get(name, 0) <= k:
            until[name] = k + 3
            out.append((name, "long", days[k], days[k + 1], days[k + 4], prices[name, k + 1][0], prices[name, k + 4][0]))
    return out


def save(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)


HEAD = ("name", "side", "known", "in", "out", "price_in", "price_out")
save("prices.csv", ("date", "name", "open", "high", "low", "close"), [(days[k], n, *(f"{x:.2f}" for x in p)) for (n, k), p in sorted(prices.items(), key=lambda x: (x[0][1], x[0][0]))])
save("promise.csv", HEAD, trades(20, 280))
save("kept.csv", HEAD, trades(280, 420))
save("dream.csv", HEAD, [t for t in trades(20, 280) if t[6] > t[5] * 1.002])
