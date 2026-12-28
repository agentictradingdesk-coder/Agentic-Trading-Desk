#!/usr/bin/env python3
"""An hour is over. How long do you wait before you seal it?

needs: nothing
takes: 6 s
came out: sealed at once, 54 of the hour's trades are not in it yet; after ten seconds 2.5; after two minutes none
The exchange's public files do not say when a trade reached the recorder. So the delays are drawn here, like those that were measured on an ordinary Sunday: half of them under
0.17 seconds, one in a hundred over 3 seconds, a few much later. 190 trades a second, 200 hours; only the last half minute of an hour matters.
"""
import random
import statistics

dice = random.Random(5)


def delay():
    u = dice.random()
    if u < 0.97:
        return dice.uniform(0.08, 0.25)
    if u < 0.99:
        return dice.uniform(0.25, 3)
    return dice.uniform(3, 15) if u < 0.9999 else dice.uniform(15, 120)


def end_of_an_hour(seconds=30, trades=190):
    """[(when it was traded, counted from the end of the hour; how long it took to arrive)]"""
    return [(-dice.uniform(0, seconds), delay()) for _ in range(seconds * trades)]


def main():
    missing = {wait: [] for wait in (0, 1, 2, 5, 10, 30, 60, 120)}
    for _ in range(200):
        trades = end_of_an_hour()
        for wait, counts in missing.items():
            counts.append(sum(traded + late > wait for traded, late in trades))
    for wait, counts in missing.items():
        print(f"sealed {wait:3} seconds after the end of the hour: {statistics.mean(counts):.1f} of its trades are not in it yet (at most {max(counts)})")


if __name__ == "__main__":
    main()
