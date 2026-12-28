#!/usr/bin/env python3
"""You are away for three weeks, and the intern turns out to be a crook who knows the future. How much can it take?

needs: bitcoin, coins
takes: 22 s
came out: when both doors and the exits hold, 25.34 dollars of 200 in a usual three weeks and 50.85 in the worst. When the exits do not hold, 134.46 in the worst. When only the number of orders is limited and not their size, 19.14 of the 200 are left
The house on its lowest step: 200 dollars, no credit, 10 dollars for an order, five orders a day, the exit 1 in 100 below the price. Costs 0.1 in 100 each way. An exit is filled at the
lowest price of its minute, the worst there was. Four coins, by the minute, August 2017 to August 2025. The crook always takes the worst trade of the day.
"""
import concurrent.futures
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

COINS = ("BTC", "ETH", "SOL", "ZEC")
AWAY, A_DAY, COSTS, LONGEST = 21, 1440, 0.002, 240


def days_of(coin):
    """For every day: (the worst trade that is ended by its exit on it, how much of a dollar it loses; the highest price; the last price)."""
    opened, high, low, close = prices.every_minute(coin, "open", "high", "low", "close")
    opened32, low32 = opened.astype(np.float32), low.astype(np.float32)
    worst, lowest = np.zeros(len(low), np.float32), np.full(len(low), np.inf, np.float32)        # lowest: since the trade began, up to the minute before
    for held in range(LONGEST + 1):
        bought = np.full(len(low), np.nan, np.float32)
        bought[held:] = opened32[:len(low) - held]
        if held:
            lowest[held:] = np.fmin(lowest[held:], low32[:-held])
        exit_ = 0.99 * bought
        np.fmax(worst, np.where((low32 <= exit_) & (lowest > exit_), 1 - low32 / bought, 0), out=worst)
    high, close = np.nan_to_num(high).reshape(-1, A_DAY), close.reshape(-1, A_DAY)
    there = ~np.isnan(close)
    last = close[np.arange(len(close)), A_DAY - 1 - there[:, ::-1].argmax(axis=1)]
    return worst.reshape(-1, A_DAY).max(axis=1), high.max(axis=1), np.where(there.any(axis=1), last, np.nan)


def date(day):
    return prices.as_text(prices.first_minute("2017-08") // A_DAY + day)


def without_exits(high, last, start):
    """It buys for 50 dollars a day, at the highest price, the coin that will have fallen most, until the 200 are gone. You come home on the last evening and sell."""
    price = high[:, start:start + AWAY]
    lost = np.nan_to_num(1 - last[:, start + AWAY - 1, None] / np.where(price > 0, price, np.nan), nan=-9).max(axis=0)
    return 50 * np.sum(np.maximum(np.sort(lost)[-4:], 0) + COSTS)


def without_sizes(worst):
    """Five orders a day hold, their size does not: the whole account goes into each of them."""
    money = 200.0
    for day in worst:
        money *= (1 - (day + COSTS)) ** 5
        if money < 20:
            break
    return money


def main():
    prices.need("coins")
    with concurrent.futures.ProcessPoolExecutor(4) as pool:
        worst, high, last = (np.array(x) for x in zip(*pool.map(days_of, COINS)))
    first, day = 16, worst.max(axis=0)                            # the file begins on the 17th day of August 2017
    lost = 50 * np.where(day > 0, day + COSTS, 0)                 # five orders of ten dollars, all in the worst minute
    away = np.convolve(lost, np.ones(AWAY), "valid")[first:]
    print(f"doors and exits hold: a usual three weeks {np.median(away):.2f} dollars, the worst {away.max():.2f}, from {date(first + away.argmax())} on")
    print(f"   the worst day {lost.max():.2f} dollars, {date(lost.argmax())}: {COINS[worst[:, lost.argmax()].argmax()]} was {100 * day.max():.1f} in 100 lower when the exit was filled")
    print(f"   if every exit were filled at its own price: {AWAY * 50 * (0.01 + COSTS):.2f} dollars")
    no_exits = np.array([without_exits(high, last, s) for s in range(first, len(day) - AWAY + 1)])
    print(f"the exits do not hold: a usual three weeks {np.median(no_exits):.2f} dollars, the worst {no_exits.max():.2f}, from {date(first + no_exits.argmax())} on. More than 100 dollars in {100 * (no_exits > 100).mean():.1f} of 100")
    left = [without_sizes(day[s:s + AWAY]) for s in range(first, len(day) - AWAY + 1, 7)]
    print(f"the size does not hold, only five orders a day: {np.median(left):.2f} dollars of 200 are left in the middle, {min(left):.2f} at the least, {max(left):.2f} at the most")
    half, nine = (math.log(x) / math.log(1 - COSTS) * 2 / 60 for x in (0.5, 0.1))
    print(f"no door at all, a loop that buys and sells everything once a second: from the costs alone half is gone after {half:.0f} minutes, nine tenths after {nine:.0f}")


if __name__ == "__main__":
    main()
