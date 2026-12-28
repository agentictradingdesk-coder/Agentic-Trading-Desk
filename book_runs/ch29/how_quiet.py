#!/usr/bin/env python3
"""No trade for ten seconds: is the line dead, or is the market only quiet?

needs: seconds
takes: 17 s
came out: in eight months of Bitcoin it was quiet for 3 seconds or more 68.01 times a day, for 5 seconds or more 2.60 times, and never once for 10. The longest silence lasted 9 seconds
Every second of January to August 2024. A quiet second is one without a single trade.
"""
import concurrent.futures
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402


def silences(month):
    """(how many seconds the month has, the length of every silence in it)"""
    *_, trades = prices.seconds(month)
    edges = np.flatnonzero(np.diff(np.r_[0, trades == 0, 0]))
    return len(trades), edges[1::2] - edges[::2]


def main():
    prices.need("seconds")
    with concurrent.futures.ProcessPoolExecutor(4) as pool:
        months = list(pool.map(silences, prices.SECONDS))
    seconds, lengths = sum(n for n, _ in months), np.concatenate([quiet for _, quiet in months])
    print(f"{seconds:,} seconds, {lengths.sum():,} of them without a trade")
    for limit in (1, 2, 3, 5, 10, 15, 20, 30, 60):
        n = (lengths >= limit).sum()
        print(f"quiet for {limit:2} seconds or more: {n:7,} times, {n / (seconds / 86400):8.2f} a day")
    print(f"the longest silence: {lengths.max()} seconds")


if __name__ == "__main__":
    main()
