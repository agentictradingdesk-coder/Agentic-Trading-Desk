#!/usr/bin/env python3
"""Thirty shares that fall on the same Tuesday are one Tuesday. How many cases do you really have?

needs: shares
takes: 2 s
came out: 1,765 falls [of 5 in 100] or more in three years, but on only 449 days. Together they are worth about 313 cases that have nothing to do with each other
505 American companies, 2013 to 2015. The question: is the share higher the next evening? The falls of one day go up or down together, so the average wavers 2.4 times as much as
it would if every fall counted by itself.
"""
import collections
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402


def main():
    falls = collections.defaultdict(list)                         # {day: [higher the next evening?]}
    for rows in prices.share_closes().values():
        for (_, before), (day, close), (_, after) in zip(rows, rows[1:], rows[2:]):
            if "2013-01-01" <= day <= "2015-12-31" and close / before - 1 <= -0.05:
                falls[day].append(float(after > close))
    n, mean = sum(map(len, falls.values())), np.mean(np.concatenate(list(falls.values())))
    fullest = sorted(falls, key=lambda d: -len(falls[d]))
    print(f"{n:,} falls on {len(falls)} days, higher the next evening {100 * mean:.1f} of 100")
    wavers = sum(sum(x - mean for x in day) ** 2 for day in falls.values()) / n**2
    alone = mean * (1 - mean) / n
    print(f"worth about {mean * (1 - mean) / wavers:.0f} independent cases: the average wavers {(wavers / alone) ** 0.5:.1f} times as much as if every fall counted by itself")
    print(f"the ten fullest days hold {sum(len(falls[d]) for d in fullest[:10])} falls: "
          + "; ".join(f"{d}, {len(falls[d])} falls, {100 * np.mean(falls[d]):.0f} of 100 higher" for d in fullest[:5]))


if __name__ == "__main__":
    main()
