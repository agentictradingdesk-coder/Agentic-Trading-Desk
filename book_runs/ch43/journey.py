#!/usr/bin/env python3
"""How far does the price usually move while you hold it, and how often must you be right just to pay the costs?

needs: bitcoin, shares
takes: 2 s
came out: in fifteen minutes Bitcoin moves by 0.156 in 100, and the costs are 0.2: even somebody who is right every time loses. Over one day it is enough to be right in 55.7 of 100
Bitcoin, January 2023 to August 2025, costs 0.2 in 100 for buying and selling. The companies, 0.1. Then the rule "up today, so down tomorrow", before costs and after them.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402


def line(name, move, costs):
    move = 100 * move
    print(f"   {name:<11} the usual move {move.mean():7.3f} in 100, must be right in {50 + 100 * costs / (2 * move.mean()):5.1f} of 100 ({len(move):,} journeys)")


def journeys():
    close = prices.minutes("BTC", "close", since="2023-01")[1]
    print("Bitcoin, costs 0.2 in 100")
    for name, n in (("1 minute", 1), ("15 minutes", 15), ("1 hour", 60), ("4 hours", 240), ("1 day", 1440), ("1 week", 10080), ("30 days", 43200)):
        line(name, abs(close[n:] / close[:-n] - 1)[::min(n, 1440)], 0.2)
    companies = [np.array([c for _, c in rows]) for rows in prices.share_closes().values()]
    print(f"{len(companies)} companies, costs 0.1 in 100")
    for name, n in (("1 day", 1), ("1 week", 5), ("1 month", 21), ("3 months", 63)):
        line(name, np.concatenate([abs(c[n:] / c[:-n] - 1) for c in companies if len(c) > n]), 0.1)


def the_other_way(costs=0.2):
    """After a stretch that went up we sell, after one that went down we buy."""
    change = prices.bitcoin_days()[1] / 100
    print("Bitcoin, the other way, August 2017 to October 2024")
    for days in (1, 3, 5, 7, 14, 30):
        n = len(change) // days
        stretch = np.prod(1 + change[:n * days].reshape(n, days), axis=1) - 1
        side = np.where(stretch[:-1] > 0, -1, 1)
        gain = 100 * side * stretch[1:]
        paid = gain - costs * np.r_[True, side[1:] != side[:-1]]
        print(f"   stretches of {days:2} days: right {100 * (gain > 0).mean():.1f} of 100, one brings {gain.mean():+.3f} in 100, after costs {paid.mean():+.3f}; in a year {gain.mean() * 365 / days:+.1f}, after costs {paid.mean() * 365 / days:+.1f}")


if __name__ == "__main__":
    journeys()
    the_other_way()
