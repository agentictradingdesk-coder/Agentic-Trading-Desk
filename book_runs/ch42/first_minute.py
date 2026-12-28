#!/usr/bin/env python3
"""The answer was yes, and nothing is left of it in money. Where did the gain go?

needs: bitcoin, coins
takes: 1 s
came out: for Ether 0.138 of the 0.216 in 100 came in the first minute after the fall, before anybody could buy. Half of Bitcoin's falls, 1,383 of 2,810, lie in 2017, when a minute like that had 8 trades in it
This was looked at after the drawer was open. It was not on the page that was written before, so it explains, and it proves nothing.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

COINS = (("BTC", "Bitcoin", "2017-08", "2023-12"), ("ETH", "Ether", "2017-09", "2025-08"), ("SOL", "Solana", "2020-09", "2025-08"), ("ZEC", "Zcash", "2019-04", "2025-08"))


def main():
    for short, name, since, until in COINS:
        minute, close, trades = prices.minutes(short, "close", "trades", since=since, until=until)
        at = prices.sharp_falls(minute, close)
        first, whole, late = (100 * (close[at + b] / close[at + a] - 1) for a, b in ((0, 1), (0, 15), (1, 16)))
        before = 100 * (close[at - 1] / close[at - 2] - 1) >= 0.4
        year = np.array([int(prices.as_text(m // 1440)[:4]) for m in minute[at]])
        print(f"{name}, {len(at):,} falls: from the fall to 15 minutes later {whole.mean():+.3f} in 100, of that in the first minute {first.mean():+.3f}. Bought one minute later {late.mean():+.3f}")
        print("     year   falls   trades in that minute   it had jumped up the minute before, of 100   to 15 minutes   in the first minute")
        for y in np.unique(year):
            own = year == y
            print(f"     {y}{own.sum():8,}{int(np.median(trades[at[own]])):24,}{100 * before[own].mean():44.0f}{whole[own].mean():+16.3f}{first[own].mean():+22.3f}")
        if year[0] == 2017:
            own = year > 2017
            print(f"     without 2017: {own.sum():,} falls, higher after 15 minutes {100 * (whole[own] > 0).mean():.1f} of 100, bought one minute later {late[own].mean():+.3f}")


if __name__ == "__main__":
    prices.need("coins")
    main()
