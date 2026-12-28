#!/usr/bin/env python3
"""The question is on paper, the line is drawn, the drawer is opened once. What is the answer?

needs: bitcoin, coins, shares
takes: 3 s
came out: Bitcoin is higher a quarter of an hour after a sharp fall in 58.8 of 100 cases, at ordinary moments in 50.4. That is no, because the line asks for 10 more. Ether and Zcash say yes. After costs the average trade loses with all four
PLAN_BEFORE_LOOKING.md was written before this program was run for the first time, and nothing in it was changed since. The program looks at its fingerprint first. (The plan says chapter
36 where the book says 42 today.) Then it does what the plan says, and nothing else.
"""
import hashlib
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

PLAN = os.path.join(os.path.dirname(os.path.realpath(__file__)), "PLAN_BEFORE_LOOKING.md")
FINGERPRINT = "a286a3dea5222b1f5fb3fef287e30f4340a559dfdd8f74aa2c6e24206c83e13e"
DRAWER = (("BTC", "2017-08", "2023-12"), ("ETH", "2017-09", "2025-08"), ("SOL", "2020-09", "2025-08"), ("ZEC", "2019-04", "2025-08"))
LATER, COSTS, COSTS_SHARES = 15, 0.2, 0.1


def as_good(dice, higher, counts, at, real, times=1000):
    """All falls are moved together by the same step to other moments, a thousand times. How many times is that as good as the real falls?"""
    good = 0
    for step in dice.integers(1, len(higher) - 1, times):
        there = (at + step) % len(higher)
        there = there[counts[there]]
        good += 100 * higher[there].mean() >= real if len(there) else 50 >= real
    return good


def verdict(n, share, usual, good):
    if n < 30:
        return "NOT ENOUGH TO SAY"
    return "YES" if share - usual >= 10 and good < 50 else "NO"


def coin(name, since, until):
    minute, close = prices.minutes(name, "close", since=since, until=until)
    later = close[LATER:]
    higher = np.r_[later > close[:-LATER], np.zeros(LATER, bool)]
    counts = np.r_[minute[LATER:] - minute[:-LATER] == LATER, np.zeros(LATER, bool)]
    at = prices.sharp_falls(minute, close, hold=LATER)
    share, usual = 100 * higher[at].mean(), 100 * higher[counts].mean()
    good = as_good(np.random.default_rng(36), higher, counts, at, share)
    trade = 100 * (close[at + LATER + 1] / close[at + 1] - 1)
    print(f"{name}, {len(at):,} falls: higher after {LATER} minutes {share:.1f} of 100, at ordinary moments {usual:.1f}, difference {share - usual:+.1f}. As good by shuffling: {good} of 1,000. {verdict(len(at), share, usual, good)}")
    print(f"     the money: bought one minute later {trade.mean():+.3f} in 100 on average, after costs {trade.mean() - COSTS:+.3f}. The trade in the middle {np.median(trade):+.3f}. Above zero after costs {100 * (trade > COSTS).mean():.0f} of 100")
    years = [int(prices.as_text(m // 1440)[:4]) for m in minute[at]]
    for year in sorted(set(years)):
        own = np.array(years) == year
        low, high = np.searchsorted(minute, [prices.first_minute(f"{y}-01") for y in (year, year + 1)])
        ordinary = higher[low:high][counts[low:high]]
        print(f"     {year} {own.sum():5} falls, higher {100 * higher[at[own]].mean():.1f}, at ordinary moments {100 * ordinary.mean():.1f}; a trade {trade[own].mean():+.3f}, after costs {trade[own].mean() - COSTS:+.3f}")


def shares():
    dice, rows = np.random.default_rng(36), list(prices.share_rows("open", "close").values())
    for title, since, until in (("Doc's years", "2013-01-01", "2015-12-31"), ("the drawer", "2016-01-01", "2018-12-31")):
        days = [(b[0], b[2] / a[2] - 1 <= -0.05, c[2] > b[2], 100 * (c[2] / c[1] - 1)) for r in rows for a, b, c in zip(r, r[1:], r[2:]) if since <= b[0] <= until]
        date, fell, higher, trade = (np.array(x) for x in zip(*days))
        at = np.flatnonzero(fell)
        share, usual = 100 * higher[at].mean(), 100 * higher.mean()
        good = as_good(dice, higher, np.ones(len(higher), bool), at, share)
        print(f"the companies, {title}: {len(at):,} falls of 5 in 100 on {len(set(date[at]))} days, higher the next evening {share:.1f} of 100, on ordinary days {usual:.1f}, difference {share - usual:+.1f}. "
              f"As good by shuffling: {good} of 1,000. {verdict(len(at), share, usual, good)}")
        print(f"     the money: bought the next morning, sold that evening {trade[at].mean():+.3f} in 100, after costs {trade[at].mean() - COSTS_SHARES:+.3f}, on ordinary days {trade.mean():+.3f}")


def main():
    with open(PLAN, "rb") as fh:
        if hashlib.sha256(fh.read()).hexdigest() != FINGERPRINT:
            sys.exit("The plan is not the one that was written before looking. An answer to a changed question is worth nothing.")
    print("the plan is the one that was written before looking")
    for name, since, until in DRAWER:
        coin(name, since, until)
    shares()


if __name__ == "__main__":
    prices.need("coins")
    main()
