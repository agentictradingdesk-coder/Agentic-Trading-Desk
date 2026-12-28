#!/usr/bin/env python3
"""Learn from a hundred companies, test on a hundred others. Is that an honest test?

needs: shares
takes: 13 s
came out: no, when both halves have the same days. Then the learner is right in 66.7 of 100 cases, and in 66.4 in an empty market. On an honest walk through time it is right in 50.1, less often than the mug with 53.1
The question: is the share higher the next evening? 200 companies with all their days, 2013 to 2018. The clues: its own change today and over five days, and what the whole market
did. The days of a week go up or down together, so whoever has seen half of the companies on a day knows the answer for the other half.
"""
import os
import sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

LIKE = 25
dice = np.random.default_rng(33)


def over_five(x):
    total = np.cumsum(x, axis=-1)
    return np.concatenate([np.zeros(x.shape[:-1] + (5,)), total[..., 5:] - total[..., :-5]], axis=-1)


def learn(clues, higher, new):
    _, like = cKDTree(clues.reshape(-1, 5)).query(new.reshape(-1, 5), k=LIKE, workers=-1)
    return higher.reshape(-1)[like].mean(axis=1) > 0.5


def versions(change):
    """{name: right in 100}. change: one line for each company, one column for each day."""
    companies, days = change.shape
    market = change.mean(axis=0)
    wild = np.array([abs(market[max(0, i - 19):i + 1]).mean() for i in range(days)])
    d = np.arange(25, days - 1)
    of_all = [np.broadcast_to(x[d], (companies, len(d))) for x in (market, over_five(market), wild)]
    clues = np.stack([change[:, d], over_five(change)[:, d], *of_all], axis=-1)
    clues = clues / clues.reshape(-1, 5).std(axis=0)
    clues[..., 2:] *= 3                                           # what the market did is the same for all companies of a day
    higher, cut, half = change[:, d + 1] > 0, int(len(d) * 0.6), companies // 2
    return {"the mug: always says higher": 100 * higher[:, cut:].mean(),
            "an honest walk through time": 100 * np.mean(learn(clues[:, :cut], higher[:, :cut], clues[:, cut:]) == higher[:, cut:].reshape(-1)),
            "learns from 100 companies, tested on 100 others, same days": 100 * np.mean(learn(clues[:half], higher[:half], clues[half:]) == higher[half:].reshape(-1))}


def main():
    closes = {name: dict(rows) for name, rows in prices.share_closes().items()}
    days = sorted({day for own in closes.values() for day in own})
    whole = [name for name, own in closes.items() if len(own) == len(days)]
    some = dice.permutation(whole)[:200]
    price = np.array([[closes[name][day] for day in days] for name in some])
    change = 100 * (price[:, 1:] / price[:, :-1] - 1)
    print(f"{len(some)} of the {len(whole)} companies with a line on every day, {change.shape[1]:,} days")
    real = versions(change)
    empty = [versions(change[:, dice.permutation(change.shape[1])]) for _ in range(3)]
    print(f"right in 100{'':50} real days   3 empty markets")
    for name, right in real.items():
        print(f"{name:<62}{right:10.1f}{np.mean([e[name] for e in empty]):18.1f}")


if __name__ == "__main__":
    main()
