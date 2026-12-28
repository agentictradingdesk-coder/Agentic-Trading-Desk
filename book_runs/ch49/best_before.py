#!/usr/bin/env python3
"""How old may a price be before it goes bad?

needs: seconds
takes: 14 s
came out: after 10 seconds Bitcoin's price is off by more than 0.1 in 100 in 1.3 of 100 cases, and in the wild seconds in 52. After an hour it is off by 0.236 in 100 in the middle case
Every second of January to August 2024: how far is the price from the one so many seconds ago? Once for all seconds, and once for the wild ones: from one minute before to five
minutes after a fall of 1 in 100 within a minute.
"""
import concurrent.futures
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

AGES = ((1, "1 second"), (5, "5 seconds"), (10, "10 seconds"), (30, "30 seconds"), (60, "1 minute"), (300, "5 minutes"), (660, "11 minutes"), (3600, "1 hour"))


def closes(month):
    return prices.seconds(month)[1]


def main():
    prices.need("seconds")
    with concurrent.futures.ProcessPoolExecutor(4) as pool:
        price = np.concatenate(list(pool.map(closes, prices.SECONDS)))
    wild = np.zeros(len(price), bool)
    for i in np.flatnonzero(price[60:] / price[:-60] - 1 <= -0.01) + 60:
        wild[max(0, i - 60):i + 300] = True
    print(f"{len(price):,} seconds, {wild.sum():,} of them are wild\n{'':12}all seconds{'':47}wild seconds")
    print(f"{'age':<12}middle case   worst of 100   off by 0.1 in 100   by 0.5     middle case   off by 0.1   by 0.5")
    for seconds, name in AGES:
        off = 100 * abs(price[seconds:] / price[:-seconds] - 1)
        w = off[wild[seconds:]]
        print(f"{name:<12}{np.median(off):11.3f}{np.quantile(off, 0.99):15.2f}{100 * (off > 0.1).mean():20.1f}{100 * (off > 0.5).mean():9.2f}{np.median(w):16.2f}{100 * (w > 0.1).mean():13.0f}{100 * (w > 0.5).mean():9.0f}")
    eleven = 100 * (price[660:] / price[:-660] - 1)
    print(f"within 11 minutes the price has fallen by {-eleven.min():.2f} in 100 at the most, and risen by {eleven.max():.2f}")


if __name__ == "__main__":
    main()
