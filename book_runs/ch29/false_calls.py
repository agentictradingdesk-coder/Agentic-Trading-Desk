#!/usr/bin/env python3
"""You want to be called when it has been quiet for five minutes. How often are you called for nothing?

needs: nothing
takes: 8 s
came out: at a small share with 40 trades a day, 24.4 times a day when the limit is five minutes, and 8.4 times when it is a quarter of an hour. At one with 4,000 trades a day, never
A made-up share, a trading day of six and a half hours, 400 days, and the trades fall at any time. Nothing is broken on any of these days. So one limit does not fit all names, and
a sign of life once a second is worth more than any limit.
"""
import random

import numpy as np

DAY, DAYS, LIMITS = 23400, 400, (5, 10, 30, 60, 300, 900)
dice = random.Random(22)


def false_calls(trades):
    """{limit in seconds: silences of at least that length on an average day}"""
    count = dict.fromkeys(LIMITS, 0)
    for _ in range(DAYS):
        times = np.sort([dice.uniform(0, DAY) for _ in range(trades)])
        quiet = np.diff(np.r_[0, times, DAY])
        for limit in LIMITS:
            count[limit] += int((quiet >= limit).sum())
    return {limit: n / DAYS for limit, n in count.items()}


def main():
    print("calls for nothing on a day, when you are called after" + "".join(f"{f'{x} s':>9}" for x in LIMITS))
    for trades in (40, 400, 4000):
        print(f"a share with {trades:5,} trades a day{'':20}" + "".join(f"{n:9.1f}" for n in false_calls(trades).values()))


if __name__ == "__main__":
    main()
