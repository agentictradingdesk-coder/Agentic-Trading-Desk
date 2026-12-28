#!/usr/bin/env python3
"""It has been quiet for three weeks. How much does that show?

needs: nothing
takes: 1 s
came out: after 21 quiet days trouble may still come once in 7.5 days. To be 95 in 100 sure that it is rarer than once a year takes 1,092 quiet days, about three years
The exact form of the "rule of three": after n quiet days the chance of trouble on a day is below 3/n, if you want to be right in 95 of 100 cases.
"""
import math

SURE = 0.95


def quiet_days_for(chance):
    return math.ceil(math.log(1 - SURE) / math.log(1 - chance))


def still_possible(days):
    return 1 - (1 - SURE) ** (1 / days)


def main():
    for days in (7, 14, 20, 21, 28, 90, 365):
        chance = still_possible(days)
        print(f"{days:3} quiet days: trouble may still come on {100 * chance:.2f} of 100 days, once in {1 / chance:.1f}")
    print()
    for name, days in (("once a week", 7), ("once a month", 30), ("once a year", 365), ("once in ten years", 3650)):
        needed = quiet_days_for(1 / days)
        print(f"95 in 100 sure that it is rarer than {name}: {needed:,} quiet days, {needed / 365:.1f} years")
    print()
    for days in (7, 8, 10, 14, 30):
        print(f"trouble once in {days} days on average: three quiet weeks happen in {100 * (1 - 1 / days) ** 21:.1f} of 100 such houses")


if __name__ == "__main__":
    main()
