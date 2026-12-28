#!/usr/bin/env python3
"""The crook with shares: the exchange sleeps, and the exit sleeps with it. How much can it take overnight?

needs: shares
takes: 2 s
came out: 9.75 dollars in a usual three weeks, 34.65 in the worst of all. A share opens more than 10 in 100 lower in one night of 2,494
It buys in the evening. The exit stands 1 in 100 below, but nobody trades at night, so it is filled at the first price of the next morning. The door knows five companies, drawn by lot,
2,000 times. Five orders of ten dollars a day, costs 0.1 in 100 each way, 15 trading days. 505 companies, 2013 to 2018. The 22 nights in which a company had only split a part off are out.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

AWAY, COSTS = 15, 0.002


def nights():
    """(the companies, the days, how much each company was lower in the morning than on the evening before: one line for each company)"""
    lines = prices.share_rows("open", "close")
    names, days = sorted(lines), sorted({r[0] for rows in lines.values() for r in rows})
    place, board = {d: i for i, d in enumerate(days)}, np.full((2, len(names), len(days)), np.nan)
    for i, name in enumerate(names):
        for day, opened, close in lines[name]:
            board[:, i, place[day]] = opened, close
    fall = 1 - board[0][:, 1:] / board[1][:, :-1]
    for name, day in prices.NO_FALLS:
        fall[names.index(name), place[day] - 1] = 0
    return names, days, fall


def main():
    names, days, fall = nights()
    there = np.isfinite(fall).sum()
    fall = np.nan_to_num(fall)
    print(f"{len(names)} companies, {len(days):,} days, {there:,} nights")
    for x in (5, 10, 20):
        n = (fall > x / 100).sum()
        print(f"   more than {x:2} in 100 lower in the morning: {n:,} nights, one of {there / n:,.0f}")
    company, night = np.unravel_index(fall.argmax(), fall.shape)
    print(f"   the worst: {names[company]}, {days[night + 1]}, {100 * fall.max():.1f} in 100")
    dice, usual, worst = np.random.default_rng(61), [], []
    for _ in range(2000):
        five = dice.choice(len(names), 5, replace=False)
        lost = 50 * (np.maximum(fall[five].max(axis=0), 0.01) + COSTS)
        away = np.convolve(lost, np.ones(AWAY), "valid")
        worst.append(away.max())
        usual.append(away[dice.integers(0, len(away))])
    print(f"three weeks: usually {np.median(usual):.2f} dollars, in the worst three weeks of five companies {np.median(worst):.2f}, in the worst of all {max(worst):.2f}")


if __name__ == "__main__":
    main()
