#!/usr/bin/env python3
"""You have changed something, and this week is different from last week. Was it you?

needs: bitcoin, coins, shares
takes: 2 s
came out: nothing was changed at all, and this week differs from last week by a fifth or more in 53 of 100 weeks of Bitcoin. Two things measured side by side in the same week never do: the largest difference is 1.08 times
How lively is the market (the average move in a minute, or in a day)? Once this week against last week, once the even minutes against the odd ones of the same week. Bitcoin and Ether,
January 2018 to August 2025. The companies: month against month, and one half of the names against the other half.
"""
import collections
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402


def times(a, b):
    """How many times as large the larger one is."""
    return np.maximum(a / b, b / a)


def show(name, all_, one, other):
    then, beside = times(all_[1:], all_[:-1]), times(one, other)
    print(f"{name}, {len(all_)}: this one against the last one, a fifth or more in {100 * (then >= 1.2).mean():.0f} of 100, half or more in {100 * (then >= 1.5).mean():.0f}, the middle {np.sort(then)[len(then) // 2]:.2f} times. "
          f"Side by side, a fifth or more in {100 * (beside >= 1.2).mean():.1f} of 100, the largest {beside.max():.2f} times")


def coin(name, short):
    minute, close = prices.minutes(short, "close", since="2018-01")
    next_ = np.diff(minute) == 1
    move, minute = 100 * abs(close[1:] / close[:-1] - 1)[next_], minute[1:][next_]
    week = (minute - 4 * 1440) // 10080                           # weeks begin on a Monday
    week -= week[0]

    def average(some):
        return (np.bincount(week[some], move[some]) / np.bincount(week[some]))[1:-1]
    show(f"{name}, weeks", average(slice(None)), average(minute % 2 == 0), average(minute % 2 == 1))


def shares():
    moves = collections.defaultdict(lambda: ([], []))             # {month: (moves of one half of the names, of the other half)}
    for i, (_, rows) in enumerate(sorted(prices.share_closes().items())):
        for (_, before), (day, close) in zip(rows, rows[1:]):
            moves[day[:7]][i % 2].append(100 * abs(close / before - 1))
    months = [moves[m] for m in sorted(moves)[1:-1]]
    show("the companies, months", np.array([np.mean(a + b) for a, b in months]), np.array([np.mean(a) for a, _ in months]), np.array([np.mean(b) for _, b in months]))


if __name__ == "__main__":
    prices.need("coins")
    coin("Bitcoin", "BTC")
    coin("Ether", "ETH")
    shares()
