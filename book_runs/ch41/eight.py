#!/usr/bin/env python3
"""Eight famous rules from old articles are tried once more. What is left of them?

needs: shares, bitcoin
takes: 2 s
came out: four of the eight pointed in the right direction, and four did not. Last year's winners went on winning, +18.9 in 100 a year after costs, but that is 22 times and only 1.6 spreads away from nothing
505 companies, February 2013 to December 2015: the later years stay in the drawer. A rule sorts the companies, the best tenth is bought and the worst tenth is sold, and what one side
brings more than the other is counted. Costs: 0.1 in 100 for each side, for as much of it as really changes. Further than two spreads from nothing is rarely luck, when it is one try.
"""
import datetime
import os
import sys
import warnings

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

LAST = "2015-12-31"


def board():
    """(the days, {open, high, close, volume: one line for each company, one column for each day}). Nothing (nan) where the file has no line."""
    lines = {name: [r for r in rows if r[0] <= LAST] for name, rows in prices.share_rows("open", "high", "close", "volume").items()}
    lines = {name: rows for name, rows in sorted(lines.items()) if rows}
    days = sorted({r[0] for rows in lines.values() for r in rows})
    place, out = {d: i for i, d in enumerate(days)}, np.full((4, len(lines), len(days)), np.nan)
    for i, rows in enumerate(lines.values()):
        for r in rows:
            out[:, i, place[r[0]]] = r[1:]
    return days, dict(zip(("open", "high", "close", "volume"), out))


def tenths(year, name, close, likes, hold, start):
    """likes(day): one number for each company, the higher the more the article likes it. Every `hold` days the lists are made new."""
    gains, changed, before = [], [], None
    for t in range(start, close.shape[1] - hold, hold):
        score = likes(t)
        there = np.flatnonzero(~np.isnan(score) & ~np.isnan(close[:, t + hold]) & ~np.isnan(close[:, t]))
        order, n = there[np.argsort(score[there])], len(there) // 10
        bad, good = order[:n], order[-n:]
        gains.append(100 * (np.mean(close[good, t + hold] / close[good, t]) - np.mean(close[bad, t + hold] / close[bad, t])))
        lists = set(good), set(bad)
        changed.append(1 if before is None else sum(len(now - old) for now, old in zip(lists, before)) / (2 * n))
        before = lists
    gains, times = np.array(gains), 252 / hold
    paid = gains - 2 * 0.1 * np.array(changed)
    print(f"{year} {name:<56}{gains.mean() * times:+6.1f} in 100 a year, after costs {paid.mean() * times:+6.1f}. {len(gains)} times, the right way in {100 * (gains > 0).mean():.0f} of 100, {gains.mean() * len(gains) ** 0.5 / gains.std():+.1f} spreads from nothing")


def days_against_days(year, name, change, own, per_year=0):
    a, b = change[own], change[~own]
    apart = (a.mean() - b.mean()) / (a.var() / len(a) + b.var() / len(b)) ** 0.5
    print(f"{year} {name:<56}{a.mean():+.3f} in 100 a day, on the other days {b.mean():+.3f}. {len(a)} days, {apart:+.1f} spreads" + (f", in a year {a.mean() * per_year:+.1f}" if per_year else ""))


def companies():
    days, b = board()
    close, high, volume = b["close"], b["high"], b["volume"]
    change = np.full_like(close, np.nan)
    change[:, 1:] = 100 * (close[:, 1:] / close[:, :-1] - 1)
    tenths(1990, "last week's losers beat last week's winners", close, lambda t: 1 - close[:, t] / close[:, t - 5], 5, 5)
    tenths(1993, "last year's winners go on winning", close, lambda t: close[:, t - 21] / close[:, t - 252], 21, 252)
    tenths(2004, "shares near their highest price of the year do better", close, lambda t: close[:, t] / np.nanmax(high[:, t - 251:t + 1], axis=1), 21, 252)
    tenths(2006, "calm shares do better than wild ones", close, lambda t: -np.nanstd(change[:, t - 20:t + 1], axis=1), 21, 21)
    tenths(2001, "after an unusually busy day a share goes up", close, lambda t: volume[:, t] / np.nanmedian(volume[:, t - 49:t], axis=1), 5, 50)
    average, dates = np.nanmean(change[:, 1:], axis=0), [datetime.date.fromisoformat(d) for d in days]
    last = [i for i in range(len(days) - 1) if dates[i].month != dates[i + 1].month]
    turn = np.isin(np.arange(len(days)), [i + k for i in last for k in range(4)])
    days_against_days(1987, "the last day of a month and the first three are good", average, turn[1:], 48)
    days_against_days(1980, "Mondays are bad", average, np.array([d.weekday() == 0 for d in dates])[1:], 52)
    night = np.nanmean(100 * (b["open"][:, 1:] / close[:, :-1] - 1), axis=0)
    day = np.nanmean(100 * (close[:, 1:] / b["open"][:, 1:] - 1), axis=0)
    print(f"2008 {'the night is good and the day is not':<56}night {night.mean():+.3f} in 100, day {day.mean():+.3f}. In a year {252 * night.mean():+.1f} and {252 * day.mean():+.1f}. Only the nights, after costs {252 * (night.mean() - 0.1):+.1f}")


def bitcoin():
    days, change = prices.bitcoin_days()
    dates, one = [datetime.date.fromisoformat(d) for d in days], datetime.timedelta(1)
    days_against_days("    ", "Bitcoin, the last day of a month and the first three", change, np.array([(d + one).month != d.month or d.day <= 3 for d in dates]))
    days_against_days("    ", "Bitcoin, Mondays", change, np.array([d.weekday() == 0 for d in dates]))
    grown = np.cumsum(np.log1p(change / 100))
    good_year, tomorrow = (grown[365:] - grown[:-365] > 0)[:-1], change[366:]
    print(f"     Bitcoin, a day after a good year {tomorrow[good_year].mean():+.3f} in 100 ({good_year.sum():,} days), after a bad year {tomorrow[~good_year].mean():+.3f} ({(~good_year).sum():,} days)")


if __name__ == "__main__":
    warnings.simplefilter("ignore", RuntimeWarning)               # a company that is not there yet has a median of nothing
    companies()
    bitcoin()
