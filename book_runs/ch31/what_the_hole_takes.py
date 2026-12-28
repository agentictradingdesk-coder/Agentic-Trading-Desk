#!/usr/bin/env python3
"""One and a half lines in a hundred are missing. Does it matter which?

needs: bitcoin, shares
takes: 3 s
came out: when the missing minutes of Bitcoin are drawn by lot, 1.4 of 100 sharp moves of half a percent go with them. When the busiest minutes are missing, 37.2 of 100, and of the moves of 2 in 100 even 79.1
A recorder does not lose its lines by lot: it loses them when there is the most to write down. 1.45 in 100 of the lines are taken away, once by lot, once the busiest ones (dollars
traded against the middle of the same 30 days). Bitcoin by the minute, 2018 to August 2025, and 505 American companies by the day, 2013 to 2018.
"""
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

LOST = 0.0145
dice = random.Random(24)


def show(name, move, busy, sizes):
    n, k = len(move), round(len(move) * LOST)
    lot, busiest = np.zeros(n, bool), np.zeros(n, bool)
    lot[dice.sample(range(n), k)] = True
    busiest[np.argsort(-busy, kind="stable")[:k]] = True
    print(f"{name}: {n:,} lines, {k:,} are taken away")
    for size in sizes:
        sharp = move >= size
        print(f"   moves of {size} in 100 or more: {sharp.sum():6,}. Gone by lot: {100 * lot[sharp].mean():4.1f} of 100. Gone with the busiest: {100 * busiest[sharp].mean():4.1f} of 100")


def main():
    minute, first, last, money, trades = prices.minutes("BTC", "open", "close", "money", "trades", since="2018-01")
    some = trades > 0
    move, money, month = 100 * abs(last[some] / first[some] - 1), money[some], minute[some] // (30 * 1440)
    busy = np.empty(len(move))
    for m in np.unique(month):
        busy[month == m] = money[month == m] / (np.median(money[month == m]) or 1)
    show("Bitcoin, minutes", move, busy, (0.3, 0.5, 1, 2))
    move, busy = [], []
    for rows in prices.share_rows("close", "volume").values():
        usual = np.median([volume for *_, volume in rows])
        for (_, before, _), (_, close, volume) in zip(rows, rows[1:]):
            move.append(100 * abs(close / before - 1))
            busy.append(volume / usual)
    show("companies, days", np.array(move), np.array(busy), (3, 5, 10))


if __name__ == "__main__":
    main()
