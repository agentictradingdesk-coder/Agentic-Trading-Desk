#!/usr/bin/env python3
"""Is anything missing in the exchange's own files?

needs: bitcoin
takes: 5 s
came out: 8,562 of 4,229,040 minutes are missing, in 34 holes on 33 days. The longest one is 2,010 minutes long and begins on 8 February 2018. One minute stands in the files twice
Bitcoin, one line for every minute, from the first trade in August 2017 to August 2025. A minute without a single trade is not a hole: it has a line, and the line says so.
"""
import collections
import datetime
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402


def as_time(minute):
    return datetime.datetime.fromtimestamp(int(minute) * 60, datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")


def main():
    minute, trades = prices.minutes("BTC", "trades")
    there = np.unique(minute)
    step = np.diff(there)
    holes = [(there[i] + 1, step[i] - 1) for i in np.flatnonzero(step > 1)]            # (first missing minute, how many)
    due = prices.first_minute(prices.next_month(prices.LAST)) - there[0]
    print(f"the first trade: {as_time(there[0])}. Since then there should be {due:,} minutes")
    print(f"missing: {due - len(there):,} minutes in {len(holes)} holes, on {len({as_time(first + i)[:10] for first, n in holes for i in range(n)})} days")
    print(f"there twice: {len(minute) - len(there)}. There, but without a single trade: {(trades == 0).sum():,}")
    print("the longest: " + "; ".join(f"{as_time(first)}, {n:,} minutes" for first, n in sorted(holes, key=lambda h: -h[1])[:12]))
    years = collections.Counter()
    for first, n in holes:
        years[as_time(first)[:4]] += int(n)
    print("by year: " + ", ".join(f"{year} {n:,}" for year, n in sorted(years.items())))


if __name__ == "__main__":
    main()
