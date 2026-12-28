#!/usr/bin/env python3
"""Two programs are written from the same page. How often do they disagree?

needs: bitcoin, shares
takes: 2 s
came out: when the second program takes the last full hour on the clock, and not the last sixty minutes, it misses 53.6 of 100 unusual moments of the first one. When it only looks one minute later, 7.2
The page says: "imbalance: dollars bought minus dollars sold, divided by both together, over the last hour." Four honest ways to read it differently. Bitcoin, every minute from January
2024 to August 2025. A moment is unusual when the reading is beyond 0.23. The companies: did the share rise on that day, against last evening or against this morning?
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

UNUSUAL, APART = 0.23, 0.02


def bitcoin():
    _, traded, money, bought = prices.minutes("BTC", "traded", "money", "bought", since="2024-01")
    bought_coins = prices.minutes("BTC", "bought_coins", since="2024-01")[1]
    one_minute = np.where(money > 0, 2 * bought / np.where(money > 0, money, 1) - 1, 0)
    sums = {name: np.r_[0, np.cumsum(x)] for name, x in (("money", money), ("bought", bought), ("traded", traded), ("bought coins", bought_coins), ("minutes", one_minute))}
    now = np.arange(200, len(money) - 5)

    def imbalance(end, up="bought", all_="money"):
        both = sums[all_][end] - sums[all_][end - 60]
        return (2 * (sums[up][end] - sums[up][end - 60]) - both) / both

    first = imbalance(now)
    others = {"one minute later: the minute that has just begun is in it": imbalance(now + 1), "counted in coins, not in dollars": imbalance(now, "bought coins", "traded"),
              "the average of the sixty minutes": (sums["minutes"][now] - sums["minutes"][now - 60]) / 60, "the last full hour on the clock": imbalance(now - now % 60)}
    unusual = abs(first) >= UNUSUAL
    print(f"Bitcoin, {len(now):,} moments, {100 * unusual.mean():.1f} of 100 are unusual for the first program\n{'the second program':<60}differs by 0.02   misses, of 100 unusual ones   has too many, of 100 of its own")
    for name, x in others.items():
        own = abs(x) >= UNUSUAL
        print(f"{name:<60}{100 * (abs(x - first) >= APART).mean():15.1f}{100 * (~own[unusual]).mean():31.1f}{100 * (~unusual[own]).mean():34.1f}")


def shares():
    differ = []
    for rows in prices.share_rows("open", "close").values():
        for (_, _, evening), (_, morning, close) in zip(rows, rows[1:]):
            if close != evening and close != morning:
                differ.append((close > evening) != (close > morning))
    print(f"did the share rise on that day? Against last evening and against this morning, the answers differ on {100 * np.mean(differ):.1f} of 100 days ({len(differ):,})")


if __name__ == "__main__":
    bitcoin()
    shares()
