#!/usr/bin/env python3
"""An alarm rings. How often is it news?

needs: bitcoin, coins, shares
takes: 2 s
came out: 2,569 times has Bitcoin moved by 1 in 100 or more within a minute, but those are only 906 events: 65 of 100 rings belong to a trouble that has already rung. The busiest day had 171 rings
Coins: a bell rings when the price moves by 1 (or 2) in 100 from one minute to the next, January 2018 to August 2025. Rings with less than an hour between them are one event.
Companies: it rings when one of the 505 closes 5 (or 10) in 100 lower than the day before.
"""
import collections
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402


def coin(name, short, since):
    minute, close = prices.minutes(short, "close", since=since)
    change, next_ = abs(close[1:] / close[:-1] - 1), np.diff(minute) == 1
    for limit in (0.01, 0.02):
        rings = minute[1:][next_ & (change >= limit)]
        new = np.r_[True, np.diff(rings) >= 60]
        sizes = np.diff(np.r_[np.flatnonzero(new), len(rings)])
        days = np.sort(np.unique(rings // 1440, return_counts=True)[1])[::-1]
        print(f"{name}, {100 * limit:.0f} in 100 in a minute, {(minute[-1] - minute[0]) / 525960:.1f} years: {len(rings):,} rings, {new.sum():,} events. {100 * (1 - new.mean()):.0f} of 100 rings are no news. "
              f"The busiest day {days[0]} rings, the ten busiest {100 * days[:10].sum() / len(rings):.0f} of 100, the biggest event {sizes.max()}, the middle one {np.median(sizes):.0f}")


def shares():
    rings = {0.05: collections.Counter(), 0.10: collections.Counter()}
    for rows in prices.share_closes().values():
        for (_, before), (day, close) in zip(rows, rows[1:]):
            for limit, days in rings.items():
                days[day] += close / before - 1 <= -limit
    for limit, days in rings.items():
        n, top = sum(days.values()), days.most_common(10)
        print(f"the companies, {100 * limit:.0f} in 100 lower: {n:,} rings on {sum(x > 0 for x in days.values())} of 1,259 days. The busiest: {', '.join(f'{d} {x}' for d, x in top[:3])}. "
              f"The ten busiest hold {100 * sum(x for _, x in top) / n:.0f} of 100")


if __name__ == "__main__":
    prices.need("coins")
    coin("Bitcoin", "BTC", "2018-01")
    coin("Solana", "SOL", "")
    shares()
