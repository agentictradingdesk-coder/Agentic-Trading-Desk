#!/usr/bin/env python3
"""The goal says "make money". Is that a goal? Let a coin decide, every evening.

needs: shares, bitcoin
takes: 4 s
came out: with 473 American companies the coin made money in 56.9 of 100 tries, after costs, and it never once beat the chair, which bought on the first day and did not move again
Heads: we hold everything tomorrow. Tails: nothing. Ten thousand coins. Costs at every change: 0.05 in 100 for the shares, 0.1 for Bitcoin. The chair pays the same, once in and once out.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

COINS, AT_ONCE = 10_000, 500


def companies():
    """(the days, what a purse becomes that puts the same amount into each company on the first day)"""
    lines = [dict(rows) for rows in prices.share_closes().values()]
    days = sorted({d for own in lines for d in own})
    full = [[own.get(d, np.nan) for d in days] for own in lines if len(own) >= len(days) - 5]
    value = np.array(full)
    for i in range(1, len(days)):
        value[:, i] = np.where(np.isnan(value[:, i]), value[:, i - 1], value[:, i])      # a day without a line: the price of the day before
    return days, np.nanmean(value / value[:, :1], axis=0), f"{len(full)} companies"


def bitcoin():
    day, close = prices.daily("BTC")
    return [prices.as_text(d) for d in day], close, "Bitcoin"


def worst_fall(purse):
    return (1 - purse / np.maximum.accumulate(purse, axis=-1)).max(axis=-1)


def throw(dice, change, year, costs):
    """What becomes of 1 dollar with each coin: {free: [end, worst fall], paid: [end, worst fall], year: end of that year alone}"""
    held = dice.random((AT_ONCE, len(change))) < 0.5
    nothing = np.zeros((AT_ONCE, 1))
    moves = abs(np.diff(np.hstack([nothing, held, nothing]), axis=1))
    grows = np.where(held, 1 + change, 1.0)
    paid = grows * (1 - costs) ** moves[:, :-1]
    free, purse = np.cumprod(grows, axis=1), np.cumprod(paid, axis=1) * (1 - costs) ** moves[:, -1:]
    return {"free": np.array([free[:, -1], worst_fall(free)]), "with costs": np.array([purse[:, -1], worst_fall(purse)])} | {y: np.prod(paid[:, year == y], axis=1)[None] for y in np.unique(year)}


def main():
    dice = np.random.default_rng(25)
    for (days, value, name), costs in ((companies(), 0.0005), (bitcoin(), 0.001)):
        change, year = value[1:] / value[:-1] - 1, np.array([d[:4] for d in days[1:]])
        tries = [throw(dice, change, year, costs) for _ in range(COINS // AT_ONCE)]
        out = {k: np.hstack([t[k] for t in tries]) for k in tries[0]}
        chair = value[-1] / value[0] * (1 - costs) ** 2
        print(f"{name}, {days[0]} to {days[-1]}, {len(change):,} days. The chair: 10,000 become {10000 * chair:,.0f}, worst fall {100 * worst_fall(value / value[0]):.1f} in 100")
        for title in ("free", "with costs"):
            end, fall = out[title]
            print(f"   the coin, {title}: 10,000 become {10000 * np.median(end):,.0f} in the middle. It made money in {100 * (end > 1).mean():.1f} of 100 tries, more than the chair in {100 * (end > chair).mean():.2f}, worst fall {100 * np.median(fall):.1f}")
        for y in np.unique(year):
            if (year == y).sum() >= 100:
                print(f"      {y}: the chair {100 * (np.prod(1 + change[year == y]) - 1):+.0f} in 100, coins that made money {100 * (out[y][0] > 1).mean():.0f} of 100")


if __name__ == "__main__":
    main()
