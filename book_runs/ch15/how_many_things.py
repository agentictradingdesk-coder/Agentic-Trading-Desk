#!/usr/bin/env python3
"""Forty-eight numbers about the last hours. How many different things do they say?

needs: bitcoin, shares
takes: 5 s
came out: the 48 readings of Bitcoin fall into 24 groups, and 15 directions hold 90 in 100 of everything that they tell. The 36 readings of the companies fall into 22 groups
Eight readings over six lengths of time, Bitcoin, January to August 2025. Six readings over six lengths, 505 American companies. Two readings say the same when their ranks agree by 0.8
or more in either direction. Groups are joined as long as they agree by 0.8 on average.
"""
import os
import sys

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform
from scipy.stats import rankdata

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402


def groups(title, readings):
    """readings: {name: one number for every moment}"""
    agree = np.corrcoef([rankdata(x) for x in readings.values()])
    apart = 1 - abs(agree)
    np.fill_diagonal(apart, 0)
    group = fcluster(linkage(squareform(apart, checks=False), "average"), 0.2, "distance")
    share = np.cumsum(np.sort(np.linalg.eigvalsh(agree))[::-1]) / len(agree)
    print(f"{title}: {len(readings)} readings at {len(next(iter(readings.values()))):,} moments, {group.max()} groups, and {np.searchsorted(share, 0.9) + 1} directions hold 90 in 100 of everything")
    for g in range(1, group.max() + 1):
        print("   " + ", ".join(name for name, own in zip(readings, group) if own == g))


def bitcoin():
    _, high, low, close, money, trades, bought = prices.minutes("BTC", "high", "low", "close", "money", "trades", "bought", since="2025-01")
    money, trades, bought = (np.r_[0, np.cumsum(x)] for x in (money, trades, bought))
    now, out = np.arange(300, len(close) - 1, 15), {}
    for n, length in ((5, "5 minutes"), (15, "15 minutes"), (30, "30 minutes"), (60, "1 hour"), (120, "2 hours"), (240, "4 hours")):
        windows = [np.lib.stride_tricks.sliding_window_view(x, n)[now - n + 1] for x in (high, low)]
        move = close[now] / close[now - n] - 1
        paid, deals, up = (x[now + 1] - x[now + 1 - n] for x in (money, trades, bought))
        out |= {f"{name}, {length}": x for name, x in (
            ("move", move), ("size of the move", abs(move)), ("range", windows[0].max(axis=1) / windows[1].min(axis=1) - 1), ("dollars", paid), ("trades", deals),
            ("bought minus sold", 2 * up - paid), ("imbalance", (2 * up - paid) / paid), ("dollars per trade", paid / deals))}
    groups("Bitcoin", out)


def shares():
    out = {}
    for rows in prices.share_rows("high", "low", "close", "volume").values():
        high, low, close, volume = np.array([r[1:] for r in rows]).T
        if len(close) < 700:
            continue
        swing = abs(np.diff(np.log(close), prepend=np.log(close[0])))
        for t in range(260, len(close), 20):
            for days in (1, 5, 20, 60, 120, 250):
                last = slice(t - days + 1, t + 1)
                move = close[t] / close[t - days] - 1
                for name, x in (("move", move), ("size of the move", abs(move)), ("range", high[last].max() / low[last].min() - 1), ("dollars", np.mean(close[last] * volume[last])),
                                ("daily swing", swing[last].mean()), ("shares traded", volume[last].mean())):
                    out.setdefault(f"{name}, {days} days", []).append(x)
    groups("the companies", out)


if __name__ == "__main__":
    bitcoin()
    shares()
