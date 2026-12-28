#!/usr/bin/env python3
"""A price has fallen on three days in a row. Is the next day different?

needs: shares, bitcoin
takes: 3 s
came out: after three falls 54.3 of 100 companies are higher the next day, on all days 52.1. But the 58,736 cases are only 1,240 different days: whole days drawn again, the difference lies between 0.44 and 3.93 points. Bitcoin: 56.4 after 280 cases, 51.4 on all days
505 American companies from 2013 to 2018, and Bitcoin from midnight to midnight in London, August 2017 to August 2025. On one single day, 470 of 492 companies had fallen three times.
"""
import math
import os
import random
import statistics
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402


def cases(rows):
    """[(day, its change, were the three days before it falls?)] of one company."""
    change = [b[1] / a[1] - 1 for a, b in zip(rows, rows[1:])]
    return [(rows[i + 1][0], change[i], max(change[i - 3:i]) < 0) for i in range(3, len(change))]


def by_day(some):
    """{day: [how many, how many of them higher]}"""
    out = {}
    for day, change, _ in some:
        count = out.setdefault(day, [0, 0])
        count[0] += 1
        count[1] += change > 0
    return out


def days_drawn_again(after, every, times=2000):
    """The difference in points, when whole days are drawn again and again: from where to where it lies in 95 of 100 tries."""
    dice, days, out = random.Random(5), sorted(every), []
    for _ in range(times):
        draw = dice.choices(days, k=len(days))
        n, higher = (sum(after[d][i] for d in draw if d in after) for i in (0, 1))
        n_all, higher_all = (sum(every[d][i] for d in draw) for i in (0, 1))
        out.append(100 * (higher / n - higher_all / n_all))
    out.sort()
    return out[50], out[1949]


def companies():
    every = [c for rows in prices.share_closes().values() for c in cases(rows)]
    after = [c for c in every if c[2]]
    higher, higher_all = (100 * np.mean([c[1] > 0 for c in some]) for some in (after, every))
    print(f"the companies: {len(after):,} times after three falls, higher the next day {higher:.1f} of 100, by {100 * np.mean([c[1] for c in after]):.3f} in 100 on average")
    print(f"               {len(every):,} days in all, higher {higher_all:.1f} of 100, by {100 * np.mean([c[1] for c in every]):.3f}")
    days, all_days = by_day(after), by_day(every)
    full = sorted(days, key=lambda d: -days[d][0])
    print(f"they are {len(days):,} different days. The 50 fullest hold {100 * sum(days[d][0] for d in full[:50]) / len(after):.0f} of 100 cases, a day in the middle holds {days[full[len(full) // 2]][0]}")
    print("the fullest: " + "; ".join(f"{d}, {days[d][0]} of {all_days[d][0]} companies" for d in full[:5]))
    within = [100 * (days[d][1] / days[d][0] - all_days[d][1] / all_days[d][0]) for d in sorted(days) if days[d][0] >= 5]
    print(f"against the other companies on the same day ({len(within):,} days): {statistics.mean(within):.2f} points more, give or take {2 * statistics.stdev(within) / len(within) ** 0.5:.2f}")
    low, high = days_drawn_again(days, all_days)
    print(f"the difference is {higher - higher_all:.2f} points. Counted case by case: give or take {200 * math.sqrt(0.25 / len(after)):.2f}. Whole days drawn again: between {low:.2f} and {high:.2f}")


def bitcoin():
    day, close = prices.daily("BTC")
    every = cases(list(zip(day, close)))
    after = [c for c in every if c[2]]
    print(f"Bitcoin: {len(day) - 1:,} days, {len(after)} times after three falls, higher {100 * np.mean([c[1] > 0 for c in after]):.1f} of 100, give or take {200 * math.sqrt(0.25 / len(after)):.1f}; "
          f"on all days {100 * np.mean([c[1] > 0 for c in every]):.1f}")


if __name__ == "__main__":
    companies()
    bitcoin()
