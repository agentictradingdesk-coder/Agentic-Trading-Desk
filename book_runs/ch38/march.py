#!/usr/bin/env python3
"""Somebody has smoothed the prices, so that they look nicer. What is a rule worth that reads the smooth column?

needs: bitcoin
takes: 1 s
came out: with the smooth column the rule is right on 78.4 of 100 days, on 22 to 28 of the 31 days of a March. Moved by one day, so that it only knows what has been, it is right on 52.9
The smooth price of a day is the average of the day before, the day itself and the day after. The rule: when the smooth price is above today's price, say "up". It does not know that
one third of its number is tomorrow. Bitcoin, August 2017 to October 2024.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402


def main():
    day, change = prices.bitcoin_days()
    price = np.exp(np.r_[0, np.cumsum(np.log1p(change / 100))])
    n, dates = len(price), np.array(["", *day])
    smooth = np.full(n, np.nan)
    smooth[1:-1] = (price[:-2] + price[1:-1] + price[2:]) / 3
    up = np.r_[price[1:] > price[:-1], False]                      # is it higher the next day?
    right = {"the smooth column": (smooth > price) == up, "moved by one day": (np.r_[np.nan, smooth[:-1]] > price) == up}
    print(f"{'right days':<14}" + "".join(f"{name:>20}" for name in right))
    for year in range(2018, 2025):
        march = np.char.startswith(dates, f"{year}-03")
        print(f"March {year}    " + "".join(f"{f'{r[march].sum()} of {march.sum()}':>20}" for r in right.values()))
    print(f"{'all days':<14}" + "".join(f"{100 * r[3:n - 1].mean():13.1f} of 100" for r in right.values()))


if __name__ == "__main__":
    main()
