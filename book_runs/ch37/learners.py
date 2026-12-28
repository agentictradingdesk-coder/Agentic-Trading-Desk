#!/usr/bin/env python3
"""Three learners say every evening how likely a wild day is tomorrow. One learned once, one learns from everything, one only from the last weeks. Who is best?

needs: bitcoin, shares
takes: 2 s
came out: for Bitcoin the learner that only looks at the last sixty days is best, score 0.1880. The one that learned once, in the first year, gets 0.2392: it still says 47.7 in 100, and only 25.6 of 100 days are wild now. For the companies the three are nearly equal
A wild day of Bitcoin moves by more than 3 in 100 from midnight to midnight. For the companies: how many of them move by more than 2 in 100? Their last sixty days are 42 trading days.
The first year is only for learning. The score is the distance squared, smaller is better.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

NAMES = ("learned once, in the first year", "learns from everything", "learns from the last sixty days")


def three(wild, first, window):
    """What each of the three says for every day, from what is known on the evening before."""
    n = len(wild)
    return (np.full(n, wild[:first].mean()), np.array([wild[:i].mean() if i else 0.5 for i in range(n)]), np.array([wild[max(0, i - window):i].mean() if i else 0.5 for i in range(n)]))


def report(title, days, wild, first, window):
    """wild: 1 or 0 for one thing, a share between 0 and 1 for many."""
    says, year, month = three(wild, first, window), np.array([d[:4] for d in days]), np.array([d[:7] for d in days])
    score = [p**2 * (1 - wild) + (1 - p) ** 2 * wild for p in says]
    months = np.unique(month[first:])
    monthly = np.array([[s[month == m].mean() for m in months] for s in score])
    print(f"{title}, after the first {first} days: wild {100 * wild[first:].mean():.1f} of 100, in the first year {100 * wild[:first].mean():.1f}")
    for name, s, best in zip(NAMES, score, (monthly == monthly.min(axis=0)).sum(axis=1)):
        print(f"   {name:<33}score {s[first:].mean():.4f}, best of the three in {best} of {len(months)} months. By year: " + "  ".join(f"{y} {s[first:][year[first:] == y].mean():.3f}" for y in np.unique(year[first:])))
    print(f"   on the last day they say {', '.join(f'{100 * p[-1]:.1f}' for p in says)} in 100")
    return says


def main():
    days, change = prices.bitcoin_days()
    wild = (abs(change) > 3).astype(float)
    says = report("Bitcoin", days, wild, 365, 60)
    quarter = np.array([f"{d[:4]} {(int(d[5:7]) + 2) // 3}" for d in days])
    print("   by quarter: how many of 100 days were wild, and what the three had said on average")
    for q in np.unique(quarter[365:]):
        print(f"      {q}{100 * wild[quarter == q].mean():7.1f}   " + "".join(f"{100 * p[quarter == q].mean():7.1f}" for p in says))
    moved = {}
    for rows in prices.share_closes().values():
        for (_, a), (day, b) in zip(rows, rows[1:]):
            moved.setdefault(day, []).append(abs(b / a - 1) > 0.02)
    days = sorted(moved)
    report("the companies", days, np.array([np.mean(moved[d]) for d in days]), sum(d < "2014-02-08" for d in days), 42)


if __name__ == "__main__":
    main()
