#!/usr/bin/env python3
"""A coin that is right 54 times in 100, and a thousand bets in a row. How much of your money do you put on each?

needs: nothing
takes: 8 s
came out: with 8 of every 100 dollars on each bet, 100 dollars become 2461.66 in the middle case, and half of the money is gone at some point in 100.0 of 100 lives. With 16 it is only 94.58, with 25 nothing
The coin is good all the time, only the stake changes. Every bet wins or loses the stake, 20,000 lives for each. At the end the same stakes with a coin that is right in 51 of 100:
whoever is a little too sure of the coin puts on too much.
"""
import numpy as np

LIVES, BETS = 20000, 1000
dice = np.random.default_rng(40)


def lives(wins, stake):
    """100 dollars after each bet, as sums of logarithms."""
    lose = np.log1p(-stake) if stake < 1 else -np.inf
    return np.cumsum(np.where(wins, np.log1p(stake), lose), axis=1)


def deepest_fall(path):
    """The largest part of the highest amount so far that was lost again, for every life."""
    start = np.zeros((len(path), 1))
    top = np.maximum.accumulate(np.concatenate([start, path], axis=1), axis=1)[:, 1:]
    down = np.nan_to_num(path - top, nan=-np.inf, neginf=-np.inf)
    return 1 - np.exp(down.min(axis=1))


def main():
    print(f"100 dollars after {BETS:,} bets, right in 54 of 100")
    print(" stake     middle  bad tenth  good tenth   below 100   once half gone   once nine tenths gone   deepest fall, middle")
    wins = dice.random((LIVES, BETS)) < 0.54
    for stake in (0.01, 0.02, 0.04, 0.08, 0.16, 0.25, 0.5, 1.0):
        path = lives(wins, stake)
        end, fall = 100 * np.exp(path[:, -1]), deepest_fall(path)
        print(f"{100 * stake:6.0f}{np.median(end):11.2f}{np.quantile(end, 0.1):11.2f}{np.quantile(end, 0.9):12.1f}{100 * (end < 100).mean():12.1f}"
              f"{100 * (fall >= 0.5).mean():17.1f}{100 * (fall >= 0.9).mean():24.1f}{100 * np.median(fall):23.1f}")
    print("the same, right in 51 of 100")
    wins = dice.random((LIVES, BETS)) < 0.51
    for stake in (0.01, 0.04, 0.08, 0.16):
        end = 100 * np.exp(lives(wins, stake)[:, -1])
        print(f"{100 * stake:6.0f}{np.median(end):11.2f}{'':23}{100 * (end < 100).mean():12.1f}")


if __name__ == "__main__":
    main()
