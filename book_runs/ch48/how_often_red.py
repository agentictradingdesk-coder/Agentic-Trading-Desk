#!/usr/bin/env python3
"""You own something, and you look at its price every so often. How often is it lower than at your last look?

needs: bitcoin, shares
takes: 2 s
came out: whoever looks at Bitcoin every hour sees it lower 49.2 times in 100, whoever looks once a week 46.4 times, and a year later it was lower for 28.0 of 100 starting days. The market is the same, only the looking is different
Bitcoin from 2018 to August 2025, and 505 American companies from 2013 to 2018.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402


def main():
    minute, close = prices.minutes("BTC", "close", since="2018-01")
    every = np.arange(minute[0], minute[-1] + 1)
    price = close[np.searchsorted(minute, every, side="right") - 1]               # in a missing minute the price is the last one
    print("Bitcoin: you look every    looks   lower in 100   the same   higher   a usual step in 100")
    for step, name in ((1, "minute"), (15, "15 minutes"), (60, "hour"), (1440, "day"), (10080, "week"), (43200, "30 days"), (131400, "quarter")):
        seen = price[::step]
        change = np.diff(seen)
        print(f"{name:>23}{len(change):10,}{100 * (change < 0).mean():14.1f}{100 * (change == 0).mean():11.1f}{100 * (change > 0).mean():9.1f}{100 * np.median(abs(np.diff(np.log(seen)))):21.2f}")
    day = price[::1440]
    print(f"from any day to the same time 30 days later: lower in {100 * (day[30:] < day[:-30]).mean():.1f} of 100 cases, a year later in {100 * (day[365:] < day[:-365]).mean():.1f}")
    closes = [np.array([price for _, price in rows]) for rows in prices.share_closes().values()]
    print("the companies: lower in 100 cases")
    for step, name in ((1, "a day later"), (5, "a week"), (21, "a month"), (63, "a quarter"), (252, "a year")):
        change = np.concatenate([c[step:] - c[:-step] for c in closes if len(c) > step])
        print(f"{name:>23}{100 * (change < 0).mean():24.1f}   ({len(change):,} cases)")


if __name__ == "__main__":
    main()
