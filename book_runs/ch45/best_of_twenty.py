#!/usr/bin/env python3
"""Twenty settings of one rule are tried on the old years. Does the best one still work afterwards?

needs: bitcoin, coins, shares
takes: 5 s
came out: with Ether the setting that had earned most in total, +153.4 in 100 over 493 trades, lost 17.4 in the years after. To see a true gain of 0.1 in 100 per trade, Bitcoin's own setting needs about 1,245 trades
How far does the price have to fall within a minute, and how long do we hold? Four falls, five times. The coins: chosen until the end of 2022, used from 2023 to August 2025, costs 0.2 in 100.
The companies: chosen until the end of 2015, used after that, costs 0.1.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

COINS = (("BTC", "Bitcoin"), ("ETH", "Ether"), ("SOL", "Solana"), ("ZEC", "Zcash"))


def coin(short):
    minute, close = prices.minutes(short, "close")
    cut = prices.first_minute("2023-01")
    for fall in (0.6, 0.8, 1.0, 1.5):
        for hold in (5, 15, 30, 60, 240):
            at = prices.sharp_falls(minute, close, fall, hold)
            gain = 100 * (close[at + hold + 1] / close[at + 1] - 1) - 0.2
            yield (fall, hold), gain[minute[at] < cut], gain[minute[at] >= cut]


def companies():
    rows = list(prices.share_rows("open", "close").values())
    for fall in (3, 5, 7, 10):
        for hold in (1, 2, 3, 5, 10):
            old, new = [], []
            for r in rows:
                last = -99
                for i in range(1, len(r) - hold):
                    if r[i][2] / r[i - 1][2] - 1 <= -fall / 100 and i >= last + hold:
                        (old if r[i][0] < "2016" else new).append(100 * (r[i + hold][2] / r[i + 1][1] - 1) - 0.1)
                        last = i
            yield (fall, hold), np.array(old), np.array(new)


def report(name, unit, page, settings):
    settings = list(settings)
    print(f"{name}: of 20 settings {sum(old.mean() > 0 for _, old, _ in settings)} earned something before, {sum(new.mean() > 0 for _, _, new in settings)} after")
    place = sorted((new.mean() for _, _, new in settings), reverse=True)
    for title, worth in (("per trade", np.mean), ("in total ", np.sum)):
        (fall, hold), old, new = max(settings, key=lambda s: worth(s[1]))
        print(f"   the best before, {title}: a fall of {fall}, held for {hold} {unit}. Before {len(old):,} trades, {old.mean():+.3f} each, {old.sum():+.1f} together. After {len(new):,} trades, {new.mean():+.3f} each, {new.sum():+.1f} together, "
              f"place {1 + place.index(new.mean())} of 20")
    new = next(new for key, _, new in settings if key == page)
    print(f"   the setting on the page, {page[0]} and {page[1]} {unit}: after, {len(new):,} trades, {new.mean():+.3f} each, one trade spreads by {new.std():.2f}. To see a true gain of 0.1 in 100 it needs {((1.645 + 1.282) * new.std() / 0.1) ** 2:,.0f} trades")


if __name__ == "__main__":
    prices.need("coins")
    for c, title in COINS:
        report(title, "minutes", (0.8, 15), coin(c))
    report("the companies", "days", (5, 1), companies())
