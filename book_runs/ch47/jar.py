#!/usr/bin/env python3
"""A jar that fills with every day that falls short of the promise. When it is full, the rule stops. How soon does it stop a bad rule, and how often a good one?

needs: nothing
takes: 3 s
came out: a jar of size 27.7 stops the good rule within a year in 9.6 of 100 cases, and a rule that has become a plain coin in 52.2, half of them within 351 days. Waiting for three bad months stops the good one in 13.2 and the coin in 43.5
The good rule is right on 54 of 100 days, so it promises 0.08 of a usual move a day. Every day the jar takes in half the promise minus the day's result, and it never holds less
than nothing (E. S. Page, 1954). Its size is chosen so that a good rule fills it within a year in 10 of 100 cases. 4,000 lives.
"""
import numpy as np

LIVES, DAYS, YEAR = 4000, 1500, 365
HALF_THE_PROMISE = 0.04
NEVER = 10**9
dice = np.random.default_rng(41)


def results(right, days):
    """One usual move won or lost on every day."""
    return np.where(dice.random((LIVES, days)) < right, 1.0, -1.0)


def jar(result):
    """What is in the jar at the end of every day."""
    level, days = np.zeros(LIVES), np.zeros(result.shape)
    for day in range(result.shape[1]):
        level = np.maximum(0, level + HALF_THE_PROMISE - result[:, day])
        days[:, day] = level
    return days


def first_day(hit):
    return np.where(hit.any(axis=1), hit.argmax(axis=1) + 1, NEVER)


def three_bad_months(result):
    """The day on which the third month in a row ends with fewer than 15 right days of 30."""
    bad = (result > 0).reshape(LIVES, -1, 30).sum(axis=2) < 15
    in_a_row, row = np.zeros(bad.shape, int), np.zeros(LIVES, int)
    for month in range(bad.shape[1]):
        row = np.where(bad[:, month], row + 1, 0)
        in_a_row[:, month] = row
    return first_day(in_a_row >= 3) * 30


def middle(days):
    m = np.median(days)
    return "never" if m >= NEVER else f"day {m:.0f}"


def main():
    fullest = jar(results(0.54, YEAR)).max(axis=1)
    for q in (0.10, 0.05, 0.01):
        print(f"size of a jar that a good rule fills within a year in {100 * q:.0f} of 100 cases: {np.quantile(fullest, 1 - q):.1f}")
    size = np.quantile(fullest, 0.90)
    print("\nthe jar                     stopped within a year, of 100    half of them are stopped by")
    for right in (0.54, 0.52, 0.50, 0.48, 0.46):
        day = first_day(jar(results(right, DAYS)) >= size)
        print(f"right on {100 * right:.0f} of 100 days{100 * (day <= YEAR).mean():33.1f}{middle(day):>31}")
    print("\nthree bad months in a row")
    for right in (0.54, 0.50, 0.46):
        day = three_bad_months(results(right, DAYS))
        print(f"right on {100 * right:.0f} of 100 days{100 * (day <= 360).mean():33.1f}{middle(day):>31}")


if __name__ == "__main__":
    main()
