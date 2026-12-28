#!/usr/bin/env python3
"""The mug says every day how often the price has gone up until now. Who does better than a mug?

needs: bitcoin, shares
takes: 2 s
came out: "it will go the other way tomorrow" is right on 54.4 of 100 days of Bitcoin, more often than the mug with 51.4, and still scores worse, 0.2725 against 0.2502, because it says 70 every time
The score: how far from what happened (1 or 0), squared, on average. 0 is perfect, 0.25 is what somebody gets who always says 50. Bitcoin, August 2017 to October 2024, and 505
companies from 2013 to 2018. The first 30 days are only for learning. For the companies the mug counts all of them together.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402


def table(name, up, before, mug):
    says = {"the mug: how often it went up until now": mug, "50, every day": np.full(len(up), 0.5), "it goes up, and I am certain": np.ones(len(up)), "like today, 70 in 100": np.where(before, 0.7, 0.3),
            "like today, and I am certain": before.astype(float), "the other way, 70 in 100": np.where(before, 0.3, 0.7), "any number between 30 and 70": np.random.default_rng(1).uniform(0.3, 0.7, len(up))}
    print(f"{name}: {len(up):,} days, up on {100 * up.mean():.1f} of 100")
    beat = np.mean((mug - up) ** 2)
    for title, p in says.items():
        score = np.mean((p - up) ** 2)
        print(f"   {title:<42} score {score:.4f}, against the mug {100 * (1 - score / beat):+8.2f} in 100. Right on {100 * ((p > 0.5) == (up > 0)).mean():.1f} of 100 days")


def bitcoin():
    up = prices.bitcoin_days()[1] > 0
    mug = np.r_[0.5, np.cumsum(up)[:-1] / np.arange(1, len(up))]
    table("Bitcoin", up[31:].astype(float), up[30:-1], mug[31:])


def companies():
    lines = [(np.array([d for d, _ in rows[1:]]), np.diff([c for _, c in rows]) > 0) for rows in prices.share_closes().values()]
    days, place = np.unique(np.concatenate([d for d, _ in lines]), return_inverse=True)
    all_up = np.concatenate([up for _, up in lines])
    n, higher = np.bincount(place), np.bincount(place, weights=all_up)
    mug = np.r_[0.5, np.cumsum(higher)[:-1] / np.cumsum(n)[:-1]]
    long = [(up, mug[np.searchsorted(days, d)]) for d, up in lines if len(up) > 40]
    table(f"{len(lines)} companies", np.concatenate([up[31:] for up, _ in long]).astype(float), np.concatenate([up[30:-1] for up, _ in long]), np.concatenate([m[31:] for _, m in long]))


if __name__ == "__main__":
    bitcoin()
    companies()
