#!/usr/bin/env python3
"""The card says 0.31. Is that a lot?

needs: bitcoin, coins, shares
takes: 2 s
came out: over one minute Bitcoin's reading is 0.31 or more in 54.76 of 100 cases, over one hour in 3.67, over a whole day never. For Zcash it is that high in 26.98 of 100 hours
The reading: dollars bought minus dollars sold, divided by both together, whichever way it points. Four coins, January 2024 to August 2025. The companies: on how many days in five
years does a share move by 3 in 100 or more?
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

COINS = {"BTC": "Bitcoin", "ETH": "Ether", "SOL": "Solana", "ZEC": "Zcash"}


def coin(short):
    minute, money, bought = prices.minutes(short, "money", "bought", since="2024-01")
    for length, name in ((1, "minute"), (60, "hour"), (1440, "day")):
        first = np.r_[0, np.flatnonzero(np.diff(minute // length)) + 1]
        all_, up = np.add.reduceat(money, first), np.add.reduceat(bought, first)
        reading = np.sort(abs(2 * up[all_ > 0] / all_[all_ > 0] - 1))
        print(f"{COINS[short]:<8} over one {name:<7}{len(reading):8,} readings: 0.31 or more in {100 * (reading >= 0.31).mean():5.2f} of 100. One in ten is above {reading[int(0.9 * len(reading))]:.3f}")


def shares():
    wild = []
    for name, rows in prices.share_closes().items():
        move = [abs(b / a - 1) for (_, a), (_, b) in zip(rows, rows[1:])]
        if len(move) > 1200:
            wild.append((sum(m >= 0.03 for m in move), name))
    wild.sort()
    print(f"days of 3 in 100 or more in five years: the calmest companies {', '.join(f'{name} {n}' for n, name in wild[:3])}; one in the middle {wild[len(wild) // 2][0]}; "
          f"the wildest {', '.join(f'{name} {n}' for n, name in wild[-3:])}")


if __name__ == "__main__":
    prices.need("coins")
    for c in COINS:
        coin(c)
    shares()
