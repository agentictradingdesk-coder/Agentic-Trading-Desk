#!/usr/bin/env python3
"""The jar on a real rule and real days. When would it have stopped "up today, down tomorrow"?

needs: bitcoin
takes: 1 s
came out: a jar made from the year 2018 is full on 23 October 2023, after 1,756 days. "Three bad months in a row" would have stopped the same rule in June 2019, before its two best years [2020 and 2021]
Bitcoin, day by day until October 2024. The jar takes in, every day, half of what the rule promised minus what it brought, in 100, before costs. Its size is chosen so that a year as
good as 2018 fills it in 10 of 100 cases. The costs, where they are named, are 0.2 in 100 for every change of place.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

COST = 0.2
dice = np.random.default_rng(1)


def rule():
    """(the days, what the rule brings on each, does it change its place?)"""
    day, change = prices.bitcoin_days()
    place = np.where(change[:-1] > 0, -1, 1)
    return np.array(day[1:]), place * change[1:], np.r_[1, abs(np.diff(place)) / 2]


def size_of_jar(promise, lives=3000, days=365):
    """The size that a rule as good as promised, give or take what these days can tell, fills within a year in 10 of 100 lives."""
    draw = dice.choice(promise, (lives, days)) + dice.normal(0, promise.std() / np.sqrt(len(promise)), (lives, 1))
    level = fullest = np.zeros(lives)
    for i in range(days):
        level = np.maximum(0, level + promise.mean() / 2 - draw[:, i])
        fullest = np.maximum(fullest, level)
    return np.quantile(fullest, 0.9)


def levels(brings, half):
    level, out = 0.0, []
    for x in brings:
        level = max(0.0, level + half - x)
        out.append(level)
    return np.array(out)


def the_jar(day, brings, first, last):
    learned, runs = (day >= first) & (day <= last), day > last
    promise = brings[learned]
    size = size_of_jar(promise)
    level = levels(brings[runs], promise.mean() / 2)
    full = np.flatnonzero(level >= size)
    print(f"made from {first} to {last}: promised {promise.mean():.3f} in 100 a day, size {size:.1f}. " + ("It has never been full" if not len(full) else
          f"Full on {day[runs][full[0]]}, after {full[0]:,} days. Until then the rule brought {brings[runs][:full[0] + 1].mean():.3f} a day, since then {brings[runs][full[0] + 1:].mean():.3f}"))
    return day[runs], level, size, full


def main():
    day, brings, moves = rule()
    year, month = np.array([d[:4] for d in day]), np.array([d[:7] for d in day])
    print("year by year, a day in 100: " + ", ".join(f"{y} {brings[year == y].mean():+.2f} (right on {100 * (brings[year == y] > 0).mean():.0f} of 100 days)" for y in np.unique(year)))
    runs, level, size, full = the_jar(day, brings, "2018-01-01", "2018-12-31")
    the_jar(day, brings, "2018-01-01", "2019-12-31")
    print("how full, in 100: " + ", ".join(f"{d} {100 * level[np.argmax(runs >= d)] / size:.0f}" for d in ("2019-06-30", "2019-12-31", "2020-03-13", "2020-12-31", "2021-12-31", "2022-12-31", "2023-10-23")))
    early = level[runs < "2022-01-01"]
    empty = np.flatnonzero(level[:full[0]] == 0)[-1]
    print(f"the closest it came before 2022: {100 * early.max() / size:.0f} on {runs[early.argmax()]}. The last time it was empty: {runs[empty]}, {full[0] - empty} days before it was full")
    row, stops = 0, []
    for m in np.unique(month[day >= "2019-01-01"]):
        row = row + 1 if brings[month == m].sum() < 0 else 0
        if row == 3:
            stops.append(m)
    print(f"three bad months in a row: {', '.join(stops)}")
    net = brings - COST * moves
    for first, last in (("2019-01-01", "2021-12-31"), ("2022-01-01", "2023-10-23"), ("2023-10-24", "2024-12-31")):
        some = (day >= first) & (day <= last)
        print(f"{first} to {last}: {365 * brings[some].mean():+.1f} in 100 a year before costs, {365 * net[some].mean():+.1f} after costs")


if __name__ == "__main__":
    main()
