#!/usr/bin/env python3
"""Thirty-two versions of one question, and the best one is written down. How often does luck do as well?

needs: bitcoin
takes: 1 s
came out: asked about this one version alone, luck does as well in 231 of 1,000 shuffled markets. Asked fairly, the best of all 32 against the best of all 32, in 783
The question: after a rise (or a fall) over so many days, is Bitcoin higher some days later more often than usual? Rise or fall, over 5, 10, 20 or 60 days, 5 or 10 days ahead, and
the day ends at midnight in London or in New York. August 2017 to October 2024.
"""
import itertools
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

MIDNIGHT = {0: "London", 5: "New York"}
VERSIONS = list(itertools.product(MIDNIGHT, (5, 10, 20, 60), (5, 10), (1, -1)))        # (midnight, over days, days ahead, after a rise or a fall)


def search(price):
    """Every version: (points away from usual, cases, higher in 100, usual in 100)"""
    out = []
    for midnight, over, ahead, way in VERSIONS:
        p = price[midnight]
        past, higher = p[over:-ahead] - p[:-over - ahead], p[over + ahead:] > p[over:-ahead]
        some = past * way > 0
        out.append((100 * abs(higher[some].mean() - higher.mean()), int(some.sum()), 100 * higher[some].mean(), 100 * higher.mean()))
    return out


def main():
    price = {midnight: np.log(prices.daily("BTC", until="2024-10", midnight=midnight)[1]) for midnight in MIDNIGHT}
    found = search(price)
    best = max(range(len(VERSIONS)), key=lambda i: found[i][0])
    midnight, over, ahead, way = VERSIONS[best]
    points, cases, higher, usual = found[best]
    print(f"{len(VERSIONS)} versions. The best one: after a {'rise' if way > 0 else 'fall'} over {over} days, looking {ahead} days ahead, the day ends in {MIDNIGHT[midnight]}: "
          f"{cases:,} cases, higher in {higher:.1f} of 100, usually {usual:.1f}. That is {points:.1f} points")
    dice = np.random.default_rng(5)
    steps = {m: np.diff(p) for m, p in price.items()}
    days = min(map(len, steps.values()))
    alone = all_ = 0
    for _ in range(1000):
        order = dice.permutation(days)
        empty = search({m: np.r_[0, np.cumsum(s[:days][order])] for m, s in steps.items()})
        alone += empty[best][0] >= points
        all_ += max(e[0] for e in empty) >= points
    print(f"1,000 shuffled markets: this one version does as well in {alone}, the best of the {len(VERSIONS)} in {all_}")


if __name__ == "__main__":
    main()
