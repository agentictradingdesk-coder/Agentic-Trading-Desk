#!/usr/bin/env python3
"""After a crash, everybody finds a sign that somebody should have seen. How often is the sign there on any other day?

needs: bitcoin, coins, shares
takes: 5 s
came out: on the day before a crash of Bitcoin at least one of ten signs was there in 75 of 100 cases. On all the other days in 64
Ten signs, written down before looking: something is among the highest or the lowest tenth of its last 100 days. A crash is the worst day in 100, for a company a fall of 10 in 100 or
more. August 2017 to August 2025, and the 505 companies from 2013 to 2018.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

SIGNS = ["much trade", "little trade", "a wide day", "a narrow day", "a big rise", "a big fall", "a big rise in a week", "a big fall in a week", "closed near the top", "closed near the bottom"]


def place(x, days=100):
    """Where a value stands among the 100 days before it: 0 = below all, 1 = above all."""
    out = np.full(len(x), np.nan)
    before, now = np.lib.stride_tricks.sliding_window_view(x[:-1], days), x[days:, None]
    known = np.isfinite(before).all(axis=1) & np.isfinite(now[:, 0])
    out[days:] = np.where(known, (before < now).mean(axis=1) + 0.5 * (before == now).mean(axis=1), np.nan)
    return out


def signs(high, low, close, volume):
    """(the ten signs of every day, are the last 100 days known?, the change on the day after)"""
    change = np.r_[np.nan, close[1:] / close[:-1] - 1]
    week = np.r_[[np.nan] * 5, close[5:] / close[:-5] - 1]
    where = np.where(high > low, (close - low) / np.where(high > low, high - low, 1), 0.5)
    places = [place(x) for x in (volume, (high - low) / close, change, week, where)]
    return np.array([sign for p in places for sign in (p >= 0.9, p <= 0.1)]), np.isfinite(sum(places)), np.r_[change[1:], np.nan]


def report(name, crash, other):
    print(f"{name}: {crash.shape[1]} crashes. At least one sign on the day before in {100 * crash.any(axis=0).mean():.0f} of 100, on the {other.shape[1]:,} other days in {100 * other.any(axis=0).mean():.0f}. "
          f"Two or more in {100 * (crash.sum(axis=0) >= 2).mean():.0f} against {100 * (other.sum(axis=0) >= 2).mean():.0f}")
    for sign, a, b in zip(SIGNS, crash, other):
        print(f"   {sign:<24}before a crash {100 * a.mean():3.0f}   other days {100 * b.mean():3.0f}")


def coin(name, short):
    minute, high, low, close, traded = prices.minutes(short, "high", "low", "close", "traded")
    first = np.r_[0, np.flatnonzero(np.diff(minute // 1440)) + 1]
    found, known, next_ = signs(np.maximum.reduceat(high, first), np.minimum.reduceat(low, first), close[np.r_[first[1:] - 1, len(close) - 1]], np.add.reduceat(traded, first))
    known &= np.isfinite(next_)
    limit = np.sort(next_[known])[round(known.sum() / 100) - 1]
    print(f"a crash of {name} is a fall of {-100 * limit:.1f} in 100 or more")
    report(name, found[:, known & (next_ <= limit)], found[:, known & (next_ > limit)])


def shares():
    crash, other = [], []
    for name, rows in prices.share_rows("high", "low", "close", "volume").items():
        if len(rows) < 200:
            continue
        found, known, next_ = signs(*np.array([row[1:] for row in rows]).T)
        real = np.array([(name, row[0]) not in prices.NO_FALLS for row in rows[1:]] + [True])
        known &= np.isfinite(next_) & real
        crash.append(found[:, known & (next_ <= -0.10)])
        other.append(found[:, known & (next_ > -0.10)])
    report("the companies", np.concatenate(crash, axis=1), np.concatenate(other, axis=1))


if __name__ == "__main__":
    prices.need("coins")
    coin("Bitcoin", "BTC")
    coin("Ether", "ETH")
    shares()
