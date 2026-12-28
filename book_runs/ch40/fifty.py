#!/usr/bin/env python3
"""Fifty falls, one after the other. How many days are they really, and what does each of them look like?

needs: bitcoin
takes: 1 s
came out: 50 falls, but on only 32 days, and 8 of them on one single day, 5 August. A quarter of an hour later the price was higher after 35 of them
Bitcoin, January to August 2024: the price falls by 0.8 in 100 or more within one minute, and the quarter of an hour after a fall is not counted again.
"""
import collections
import datetime
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

FALL, WAIT = -0.8, 15


def main():
    minute, close, money = prices.minutes("BTC", "close", "money", since="2024-01", until="2024-08")
    change = np.r_[0, 100 * (close[1:] / close[:-1] - 1)]
    follows = np.r_[False, np.diff(minute) == 1]
    falls = []
    for i in np.flatnonzero((change <= FALL) & follows):
        if (not falls or minute[i] >= minute[falls[-1]] + WAIT) and i + WAIT < len(minute) and minute[i + WAIT] - minute[i] == WAIT:
            falls.append(i)
    days = collections.Counter()
    print("London's winter time   the fall   15 minutes later   times the usual trading   the hour before")
    for i in falls:
        when = datetime.datetime.fromtimestamp(int(minute[i]) * 60, datetime.timezone.utc)
        days[f"{when:%d %b}"] += 1
        after, before = 100 * (close[i + WAIT] / close[i] - 1), 100 * (close[i - 1] / close[i - 61] - 1)
        print(f"{when:%d %b %a %H:%M}{change[i]:15.2f}{after:+19.2f}{money[i] / np.median(money[max(0, i - 1440):i]):26.0f}{before:+18.1f}")
    print(f"{len(falls)} falls on {len(days)} days, higher after a quarter of an hour: {sum(close[i + WAIT] > close[i] for i in falls)}. "
          f"The fullest days: {', '.join(f'{day} {n}' for day, n in days.most_common(6))}")


if __name__ == "__main__":
    main()
