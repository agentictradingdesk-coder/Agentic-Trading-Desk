#!/usr/bin/env python3
"""What can one week tell you about a rule?

needs: nothing
takes: 2 s
came out: a good rule loses money in 43 of 100 weeks, a coin in 50. In one week the good one has the better result in 43 of 100 cases, and the coin in 33. In a good year of 52 weeks, at least four in a row are lost in 64 of 100 cases
The good rule is right in 54 of 100 trades, the coin in 50, a win is as large as a loss, and the costs are already taken off. Five trades a week.
"""
from math import comb

import numpy as np

dice = np.random.default_rng(45)


def ends_lower(trades, right):
    """How often fewer than half of the trades are right (exact)."""
    return sum(comb(trades, k) * right**k * (1 - right) ** (trades - k) for k in range(trades + 1) if 2 * k < trades)


def longest_row(lost):
    """The longest row of lost weeks in every year."""
    row = longest = np.zeros(len(lost))
    for week in range(lost.shape[1]):
        row = np.where(lost[:, week], row + 1, 0)
        longest = np.maximum(longest, row)
    return longest


def main():
    for trades, name in ((5, "a week, 5 trades"), (21, "a month, 21"), (63, "a quarter, 63"), (251, "a year, 251")):
        print(f"{name:<18} the good rule loses money in {100 * ends_lower(trades, 0.54):3.0f} of 100, a coin in {100 * ends_lower(trades, 0.5):3.0f}")
    for trades in (5, 21, 251):
        good, coin = dice.binomial(trades, 0.54, 200000), dice.binomial(trades, 0.5, 200000)
        print(f"both side by side, {trades:3} trades: the good one is ahead in {100 * (good > coin).mean():.0f} of 100, level in {100 * (good == coin).mean():.0f}, "
              f"the coin is ahead in {100 * (good < coin).mean():.0f}")
    lost = dice.binomial(5, 0.54, (20000, 52)) < 2.5
    longest = longest_row(lost)
    print(f"the good rule in a year of 52 weeks: {lost.sum(axis=1).mean():.1f} lost weeks, the longest row of them is {np.median(longest):.0f} in the middle case, "
          f"and at least 4 in {100 * (longest >= 4).mean():.0f} of 100 years")


if __name__ == "__main__":
    main()
