#!/usr/bin/env python3
"""Made-up markets in which the truth is known: how often does a fair referee say yes?

needs: nothing
takes: 2 s
came out: with 30 falls, the referee says yes to nothing in 5.0 of 100 markets, and to a pattern that is really there ([60 instead of 50 in 100]) in only 28.5. To find it nine times in ten it needs about 213 falls
Usually the price is higher afterwards in 50 of 100 cases. After a fall it is really 50 + something. The referee says yes when it was at least so many points more often than
usual, and when luck does as well in fewer than 5 of 100 tries. 20,000 markets for each number.
"""
import numpy as np
from scipy.stats import binom

MARKETS, LUCK = 20000, 0.05
dice = np.random.default_rng(30)


def yes(falls, extra, line):
    """In how many of 100 markets the referee says yes, when a fall really adds so many points."""
    higher = dice.binomial(falls, 0.5 + extra / 100, MARKETS)
    by_luck = binom.sf(higher - 1, falls, 0.5)
    return 100 * np.mean((higher / falls - 0.5 >= line / 100 - 1e-12) & (by_luck < LUCK))


def falls_needed(extra):
    """So many falls until a true pattern is found nine times in ten (the line for luck only)."""
    def found(n):
        return binom.sf(binom.isf(LUCK, n, 0.5), n, 0.5 + extra / 100)
    n = 10
    while not (found(n) >= 0.9 and found(n + 7) >= 0.9):          # it goes up in small steps, so one good number is not enough
        n = int(n * 1.02) + 1
    return n


def main():
    for line, sizes in ((10, (30, 50, 100, 200, 400, 1000)), (5, (30, 50, 100, 200, 400, 1000, 3000))):
        print(f"yes in 100 markets, when it has to be {line} points more often than usual\n falls    +0     +5    +10    +20  points are really there")
        for n in sizes:
            print(f"{n:6,}" + "".join(f"{yes(n, extra, line):7.1f}" for extra in (0, 5, 10, 20)))
    print("falls needed to find a true pattern nine times in ten")
    for extra in (20, 10, 5, 2, 1):
        print(f"  +{extra:<3} points: about {falls_needed(extra):,}")


if __name__ == "__main__":
    main()
