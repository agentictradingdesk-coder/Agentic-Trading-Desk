#!/usr/bin/env python3
"""Makes prices.csv, good.csv and lucky.csv: six shares that do not exist, 250 days.

In these prices, and we put it there, a share that falls hard comes back a little in the next three days. good.csv buys after such a fall. lucky.csv buys on days
that a coin has chosen, and shows the luckiest of forty coins.
"""
import csv
import datetime
import os
import random

r, day, days = random.Random(3), datetime.date(2026, 1, 5), []
while len(days) < 250:
    if day.weekday() < 5:
        days.append(day.isoformat())
    day += datetime.timedelta(1)
HERE = os.path.dirname(os.path.abspath(__file__))
prices, falls = {}, []
for n, name in enumerate("OAK ELM FIR ALDER BIRCH CEDAR".split()):
    price, back = 30.0 + 25 * n, 0
    for k, d in enumerate(days):
        move = r.gauss(0, 0.012) + (0.0038 if back > 0 else 0)
        back -= 1
        o, c = price * (1 + r.gauss(0, 0.002)), price * (1 + move)
        if move < -0.017:
            back = 3
            falls.append((name, k))
        prices[name, k] = [round(x, 2) for x in (o, max(o, c) * (1 + abs(r.gauss(0, 0.002))), min(o, c) * (1 - abs(r.gauss(0, 0.002))), c)]
        price = c


def trades(when):
    return [(name, "long", days[k], days[k + 1], days[k + 3], prices[name, k + 1][0], prices[name, k + 3][3]) for name, k in sorted(when, key=lambda x: x[1]) if k + 3 < len(days)]


def save(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)


best = max((trades([(n, k) for n in "OAK ELM FIR ALDER BIRCH CEDAR".split() for k in range(240) if random.Random(f"{coin} {n} {k}").random() < 0.05]) for coin in range(40)),
           key=lambda ts: sum(t[6] / t[5] - 1 for t in ts) / len(ts))
HEAD = ("name", "side", "known", "in", "out", "price_in", "price_out")
save("prices.csv", ("date", "name", "open", "high", "low", "close"), [(days[k], n, *(f"{x:.2f}" for x in p)) for (n, k), p in sorted(prices.items(), key=lambda x: (x[0][1], x[0][0]))])
save("good.csv", HEAD, trades(falls))
save("lucky.csv", HEAD, best)
