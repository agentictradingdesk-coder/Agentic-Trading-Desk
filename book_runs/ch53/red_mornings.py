#!/usr/bin/env python3
"""Every morning you ask whether yesterday's prices are complete. How often is the answer no?

needs: bitcoin, coins, shares
takes: 2 s
came out: for Bitcoin on 33 of 2,936 days, about 1 in 100, and since January 2024 on none. For the 505 companies on 28 of 1,259 days
A coin's day is complete when all its 1,440 minutes are there. A day of the companies is complete when every company that has lines before and after it has one on it, with all its
prices.
"""
import collections
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

COINS = {"BTC": "Bitcoin", "ETH": "Ether", "SOL": "Solana", "ZEC": "Zcash"}


def coin(short):
    minute, trades = prices.minutes(short, "trades")
    minute, at = np.unique(minute, return_index=True)
    first = minute[0] // 1440
    there, still = (np.bincount(m // 1440 - first)[1:] for m in (minute, np.r_[minute[trades[at] == 0], minute[-1]]))        # the first day begins in the middle
    still[-1] -= 1                                                # the last minute was only put in so that both have the same length
    missing = 1440 - there
    days = np.array([prices.as_text(first + 1 + i) for i in range(len(there))])
    bad = missing > 0
    print(f"{COINS[short]}, {days[0]} to {days[-1]}, {len(days):,} days: minutes are missing on {bad.sum()} ({100 * bad.mean():.1f} of 100), an hour or more on {(missing >= 60).sum()}. "
          f"All there, but some without a trade: on {((there == 1440) & (still > 0)).sum():,}")
    print(f"   by year: {dict(collections.Counter(d[:4] for d in days[bad].tolist()))}. The last ones: {', '.join(f'{d} {n} minutes' for d, n in list(zip(days[bad], missing[bad]))[-5:])}")
    if short == "BTC":
        months = collections.Counter({d[:7]: 0 for d in days.tolist()})
        months.update(d[:7] for d in days[bad].tolist())
        n = list(months.values())
        print(f"   {len(n)} months: {n.count(0)} without such a day, {n.count(1)} with one, {len(n) - n.count(0) - n.count(1)} with more. Since January 2024: {(days[bad] >= '2024').sum()} days")


def shares():
    of_company, empty = collections.defaultdict(set), set()
    for line in prices.share_lines():
        of_company[line["Name"]].add(line["date"])
        if not all(line[c] for c in ("open", "high", "low", "close", "volume")):
            empty.add(line["date"])
    days = sorted(set().union(*of_company.values()))
    holes = collections.Counter()
    for own in of_company.values():
        first, last = min(own), max(own)
        holes.update(d for d in days if first < d < last and d not in own)
    print(f"{len(of_company)} companies, {len(days):,} days: a company is missing on {len(holes)}, a price is empty on {len(empty)}, one of the two on {len(set(holes) | empty)}")
    print("   the most companies missing: " + ", ".join(f"{d} {n}" for d, n in sorted(holes.items(), key=lambda h: (-h[1], h[0]))[:6]))


if __name__ == "__main__":
    prices.need("coins")
    for name in COINS:
        coin(name)
    shares()
