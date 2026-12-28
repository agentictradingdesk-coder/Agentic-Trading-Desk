#!/usr/bin/env python3
"""Every step of this market is thrown with a coin. What is the best pattern that a keen reader finds in it?

needs: nothing
takes: 1 s
came out: 500 patterns tried, and the best one is "if Zcash falls on a Friday and Quillstone has fallen on the Thursday": higher the next day 10 times of 11, 91 in 100
Ten names, one year of 52 weeks with five days. The pattern: one name falls on some weekday, another one has fallen the day before. Is the first one higher the day after?
"""
import numpy as np

NAMES = ["Bitcoin", "Ether", "Solana", "Hyperliquid", "Zcash", "Thistlewick", "Marrowby", "Copperfen", "Lanternhill", "Quillstone"]
WEEK = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
DAYS, ENOUGH = 260, 10


def main():
    rises = np.random.default_rng(20261224).random((DAYS, len(NAMES))) < 0.5
    found, tried = [], 0
    for weekday in range(5):
        for a, name in enumerate(NAMES):
            for b, other in enumerate(NAMES):
                tried += 1
                days = np.array([d for d in range(weekday, DAYS - 1, 5) if d > 0 and not rises[d, a] and not rises[d - 1, b]])
                if len(days) >= ENOUGH:
                    found.append((rises[days + 1, a].mean(), len(days), WEEK[weekday], name, WEEK[weekday - 1], other))
    print(f"patterns tried: {tried}. The five best:")
    for share, n, day, name, day_before, other in sorted(found, reverse=True)[:5]:
        print(f"if {name} falls on a {day} and {other} has fallen on the {day_before}: {n} times, higher the next day {round(share * n)} of {n}, {100 * share:.0f} in 100")


if __name__ == "__main__":
    main()
