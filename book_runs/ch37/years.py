#!/usr/bin/env python3
"""One number for seven years. What did it look like in each of them?

needs: bitcoin, shares
takes: 2 s
came out: "it will go the other way tomorrow" was right on 54.4 of 100 days of Bitcoin in all, on 48.1 in 2017 and on 58.7 in 2020. A normal day was 2.64 in 100 in 2017 and 1.00 in 2023
Bitcoin from August 2017 to October 2024, 505 companies from 2013 to 2018.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402


def bitcoin():
    days, change = prices.bitcoin_days()
    year = np.array([d[:4] for d in days])
    before, after = change[:-1], change[1:]
    right, gain = (after > 0) != (before > 0), np.where(before > 0, -after, after)
    print(f"Bitcoin: the other way was right on {100 * right.mean():.1f} of 100 days and brought {gain.mean():+.3f} in 100 a day before costs")
    print("     year   days   right, of 100   a day brought, in 100   a normal day, in 100   days of more than 3 in 100, of 100")
    for y in np.unique(year):
        own = year[1:] == y
        print(f"     {y}{own.sum():7}{100 * right[own].mean():16.1f}{gain[own].mean():+24.2f}{np.median(abs(change[year == y])):23.2f}{100 * (abs(change[year == y]) > 3).mean():37.1f}")
    print(f"the day after a fall {after[before < 0].mean():+.3f} in 100, the day after a rise {after[before > 0].mean():+.3f}, any day {after.mean():+.3f}")


def companies():
    out = {}
    for rows in prices.share_closes().values():
        change = [100 * (b / a - 1) for (_, a), (_, b) in zip(rows, rows[1:])]
        for i in range(1, len(change)):
            out.setdefault(rows[i + 1][0][:4], []).append(((change[i] > 0) != (change[i - 1] > 0), abs(change[i])))
    print("the companies: " + "; ".join(f"{y} right {100 * np.mean([r for r, _ in out[y]]):.1f} of 100, a normal day {np.median([c for _, c in out[y]]):.2f} in 100" for y in sorted(out)))


if __name__ == "__main__":
    bitcoin()
    companies()
