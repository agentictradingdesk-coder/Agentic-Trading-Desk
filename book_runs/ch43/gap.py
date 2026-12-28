#!/usr/bin/env python3
"""You sell in the middle of a sharp fall. What does the gap between the two prices cost, and what do five seconds of waiting cost?

needs: quotes, bitcoin
takes: 4 s
came out: for a trade of 1,000 dollars the gap usually costs 0.0033 dollars, in the minute of the fall 0.0414, and 2.58 at its worst moment. After five seconds of waiting the price is another by 2.11 dollars, and in 34 of 47 falls it had gone on falling
The 48 sharp falls of Bitcoin (0.8 in 100 within a minute) between 16 May 2023 and March 2024, the only months for which the exchange has published every change of the two best prices, for its
contract on Bitcoin. All numbers are those of the fall in the middle, in dollars for a trade of 1,000. One of the falls was never 0.8 in 100 deep in the prices of the contract.
The half hour before is called quiet, and in four of the 48 cases it was not: another fall lies in it.
"""
import concurrent.futures
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

TRADE = 1000


def weighted(second, x, start, end):
    """The average of x from start to end, every value for as long as it stood there."""
    own = (second >= start) & (second < end)
    if own.sum() < 2:
        return np.nan
    edges = np.append(second[own], end)
    return (x[own] * np.diff(edges)).sum() / (edges[-1] - edges[0])


def at(second, x, moment):
    """What stood there at a moment, when it is not older than 20 seconds."""
    i = np.searchsorted(second, moment, side="right") - 1
    return x[i] if i >= 0 and moment - second[i] < 20 else np.nan


def measure(job):
    """{what: number} of one fall. job: (the file of its day, the second in which its minute begins)."""
    path, fall = job
    with np.load(path) as z:
        rows = z["rows"]
    rows = rows[(rows[:, 0] >= 1000 * (fall - prices.BEFORE)) & (rows[:, 0] <= 1000 * (fall + prices.AFTER))]
    second, (bid, bid_size, ask, ask_size) = rows[:, 0] / 1000, rows[:, 1:].T
    middle = (bid + ask) / 2
    gap, there = TRADE * (ask - bid) / middle, np.minimum(bid * bid_size, ask * ask_size)
    before, during = (fall - 1800, fall - 300), (fall, fall + 60)
    quiet, falling = ((second >= a) & (second < b) for a, b in (before, during))
    out = {"gap before": weighted(second, gap, *before), "gap in the fall": weighted(second, gap, *during), "widest in the fall": gap[falling].max(),
           "money before": weighted(second, there, *before), "money in the fall": weighted(second, there, *during)}
    if quiet.sum() >= 100:
        steps = np.searchsorted(second, np.arange(fall - 1800, fall - 305, 5), side="right") - 1
        price = middle[steps[steps >= 0]]
        out |= {"widest before": gap[quiet].max(), "five seconds before": np.median(TRADE * abs(price[1:] / price[:-1] - 1))}
    first = np.flatnonzero(falling & (middle / at(second, middle, fall) - 1 <= -0.008))
    if len(first):                                                # the moment in which somebody could have seen the fall
        i = first[0]
        out |= {"seen after": second[i] - fall} | {f"after {s}": TRADE * (at(second, middle, second[i] + s) / middle[i] - 1) for s in (1, 5, 10)}
    return out


def main():
    prices.need("quotes")
    jobs = [(path, fall) for path, _, falls in prices.wanted("quotes") for fall in falls]
    with concurrent.futures.ProcessPoolExecutor() as pool:
        rows = list(pool.map(measure, jobs))

    def middle(what):
        return np.nanmedian([r.get(what, np.nan) for r in rows])

    print(f"{len(rows)} sharp falls. For a trade of {TRADE:,} dollars, in dollars{'':<14}in the quiet half hour before   in the minute of the fall")
    print(f"   the gap, on average{'':<40}{middle('gap before'):18.4f}{middle('gap in the fall'):28.4f}")
    print(f"   the gap, at its widest{'':<37}{middle('widest before'):18.4f}{middle('widest in the fall'):28.4f}")
    print(f"   by how much the price is another after five seconds{'':<8}{middle('five seconds before'):18.4f}{abs(middle('after 5')):28.4f}")
    print(f"   how many dollars could be traded at the best price{'':<9}{middle('money before'):18,.0f}{middle('money in the fall'):28,.0f}")
    seen = [r["after 5"] for r in rows if not np.isnan(r.get("after 5", np.nan))]
    print(f"the fall could be seen {middle('seen after'):.0f} seconds after its minute had begun. After 1, 5 and 10 seconds more the price was {middle('after 1'):+.2f}, {middle('after 5'):+.2f} and {middle('after 10'):+.2f}. After five it had gone on falling in {sum(s < 0 for s in seen)} of {len(seen)}")


if __name__ == "__main__":
    main()
