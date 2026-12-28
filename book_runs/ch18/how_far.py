#!/usr/bin/env python3
"""The answer is a range, and the range is too wide. What makes it narrower: more companies, or more days?

needs: shares
takes: 4 s
came out: with 50 companies the range is 4.24 points wide, and ten times as many bring it only to 3.53. One year alone gives 7.25, five years 3.53. After three falls in a row, more companies of the same days tell nearly the same thing again
The question of chapter 16: after three falling days, is a company higher the next day more often than on all days? Whole days are drawn again 600 times, and the range is where 95 of 100
results lie. 505 companies, 2013 to 2018. With fewer companies: the average of six groups drawn by lot.
"""
import functools
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

TIMES = 600


@functools.cache
def drawn(days):
    """TIMES times as many days as there are, drawn from them by lot."""
    dice = random.Random(5)
    return np.array([[dice.randrange(days) for _ in range(days)] for _ in range(TIMES)])


def width(cases, first=0, last=10**6):
    """cases: [(number of the day, higher?, three falls before it?)] of some companies. How wide is the range, on the days from first to last?"""
    day, higher, after = (np.concatenate(x) for x in zip(*cases))
    own = (day >= first) & (day < last)
    day, higher, after = day[own], higher[own], after[own]
    every = np.bincount(day)
    there = every > 0
    counts = [np.bincount(day, weights=w, minlength=len(every))[there] for w in (after, higher & after, np.ones(len(day)), higher)]
    n, up, n_all, up_all = (c[drawn(there.sum())].sum(axis=1) for c in counts)
    results = np.sort(100 * (up / n - up_all / n_all))
    return results[int(0.975 * TIMES)] - results[int(0.025 * TIMES)]


def main():
    closes = {name: np.array([c for _, c in rows]) for name, rows in prices.share_closes().items()}
    dates = {name: [d for d, _ in rows][4:] for name, rows in prices.share_closes().items()}
    days = sorted({d for own in dates.values() for d in own})
    place, cases = {d: i for i, d in enumerate(days)}, {}
    for name in sorted(closes):
        up, down = np.diff(closes[name]) > 0, np.diff(closes[name]) < 0
        cases[name] = np.array([place[d] for d in dates[name]], int), up[3:], down[2:-1] & down[1:-2] & down[:-3]
    lots, names, year = random.Random(1), sorted(cases), len(days) // 5
    print(f"{len(days):,} days, {len(names)} companies, {sum(after.sum() for _, _, after in cases.values()):,} times three falls\nmore companies, all days")
    for n in (5, 25, 50, 100, 250):
        found = [width([cases[name] for name in lots.sample(names, n)]) for _ in range(6)]
        print(f"   {n:3} companies: {np.mean(found):.2f} points wide (six groups: {' '.join(f'{w:.1f}' for w in found)})")
    print(f"   {len(names)} companies: {width(cases.values()):.2f} points wide\nmore days, all companies")
    for years in (1, 2, 3, 4, 5):
        found = [width(cases.values(), year * k, year * (k + years) if years < 5 else len(days)) for k in range(6 - years)]
        print(f"   {years} year{'s' if years > 1 else ' '}: {np.mean(found):.2f} points wide ({' '.join(f'{w:.1f}' for w in found)})")
    print(f"to be 1 point wide, and not {width(cases.values()):.2f}, it takes {width(cases.values()) ** 2:.0f} times as many days, {5 * width(cases.values()) ** 2:.0f} years")


if __name__ == "__main__":
    main()
