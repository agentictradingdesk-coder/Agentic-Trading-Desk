#!/usr/bin/env python3
"""The same three weeks, and the intern is no crook. It only knows nothing. How much is gone?

needs: bitcoin, coins
takes: 2 s
came out: 2.94 dollars [of 200] in the middle, 7.03 or more in one of 100 cases, and at the worst 9.91. In 4.9 of 100 cases there is more than before
Five orders a day at any minute, in any of the four coins. Ten dollars each, the exit 1 in 100 below, filled at the lowest price of that minute, otherwise sold after four hours. Costs
0.1 in 100 each way. Four thousand times three weeks, from August 2020, when all four coins have a price, to August 2025.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

AWAY, TIMES, A_DAY, HELD, COSTS = 21, 4000, 1440, 240, 0.002
ALL_FOUR = 1107                                                   # days after 1 August 2017


def main():
    prices.need("coins")
    dice = np.random.default_rng(61)
    lines = [prices.every_minute(c, "open", "low", "close") for c in ("BTC", "ETH", "SOL", "ZEC")]
    days = len(lines[0][0]) // A_DAY
    start = dice.integers(ALL_FOUR, days - AWAY, size=TIMES)
    day = np.repeat((start[:, None] + np.arange(AWAY)).ravel(), 5)
    minute = day * A_DAY + dice.integers(0, A_DAY - HELD - 1, size=len(day))
    coin = dice.integers(0, 4, size=len(day))
    gain = np.zeros(len(day))
    for c, (opened, low, close) in enumerate(lines):
        for part in np.array_split(np.flatnonzero(coin == c), 12):                               # in parts, because it needs less memory
            bought = opened[minute[part]]
            while_held = low[minute[part][:, None] + np.arange(HELD)]
            out = while_held <= 0.99 * bought[:, None]
            sold = np.where(out.any(axis=1), while_held[np.arange(len(part)), out.argmax(axis=1)], close[minute[part] + HELD - 1])
            gain[part] = np.nan_to_num(10 * (sold / bought - 1 - COSTS))                          # no price in that minute: no trade
    away = gain.reshape(TIMES, AWAY * 5).sum(axis=1)
    print(f"{TIMES:,} times three weeks: in the middle {np.median(away):+.2f} dollars, one of 100 is {np.quantile(away, 0.01):+.2f} or worse, the worst of all {away.min():+.2f}, the best {away.max():+.2f}. More than before in {100 * (away > 0).mean():.1f} of 100")
    print(f"a single trade: the worst {gain.min():+.2f} dollars, ended by its exit in {100 * (gain <= -0.1).mean():.1f} of 100")


if __name__ == "__main__":
    main()
