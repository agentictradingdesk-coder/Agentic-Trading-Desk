#!/usr/bin/env python3
"""Two interns have the same mark. Are they the same intern?

needs: bitcoin, shares
takes: 2 s
came out: one is right in 53.8 of 100 hours of Bitcoin, the other one in 53.4, and they say the opposite in 36.6 of 100
Two very simple ones. The first one bets against the last hour, the second one against the last four hours, January 2018 to August 2025. For the companies: against yesterday, and
against the last five days.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402


def answers(close, long):
    """(what the first one says, what the second one says, what came), where all three are up or down."""
    step = np.log(close[1:] / close[:-1])
    first, second = -np.sign(step[long - 1:-1]), -np.sign(np.lib.stride_tricks.sliding_window_view(step[:-1], long).sum(axis=1))
    came = np.sign(step[long:])
    some = (first != 0) & (second != 0) & (came != 0)
    return first[some], second[some], came[some]


def show(name, first, second, came):
    print(f"{name}, {len(came):,}: the first one is right in {100 * (first == came).mean():.1f} of 100, the second one in {100 * (second == came).mean():.1f}. They say the opposite in {100 * (first != second).mean():.1f}")


def main():
    minute, close = prices.minutes("BTC", "close", since="2018-01")
    last = np.r_[np.diff(minute // 60) != 0, True]
    show("Bitcoin, hours", *answers(close[last], 4))
    shares = [answers(np.array([price for _, price in rows]), 5) for rows in prices.share_closes().values() if len(rows) >= 30]
    show("the companies, days", *(np.concatenate(x) for x in zip(*shares)))


if __name__ == "__main__":
    main()
