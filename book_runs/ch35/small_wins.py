#!/usr/bin/env python3
"""A rule that is right 93 times in 100. Is it a good rule?

needs: shares, bitcoin
takes: 2 s
came out: with the companies it is right in 92.8 of 100 trades, and 1,000 dollars become 1,231 in the middle company. Whoever just holds the share has 1,699. With Bitcoin it is right in 95.6 of 100, and 1,000 dollars in every trade lose 12,522
Buy a share, sell it as soon as it is 1 in 100 higher, give up when it is 10 lower, and buy again the next morning. Buying and selling cost 0.1 in 100 together. One trade that is
wrong eats ten that are right. With Bitcoin: sell when it is 0.5 in 100 higher, by the minute, August 2017 to October 2024, costs 0.2.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

TAKE, GIVE_UP, COST = 1.01, 0.9, 0.001


def follow(rows):
    """(what one dollar became, [(right?, days)])"""
    money, trades, start = 1.0, [], 0
    while start < len(rows) - 1:
        entry = rows[start][1]
        for day in range(start, len(rows)):
            _, _, high, low, _ = rows[day]
            if low <= entry * GIVE_UP or high >= entry * TAKE:
                right = low > entry * GIVE_UP                     # when both happen on one day, the bad one counts
                break
        else:                                                     # the file ends before the trade does
            return money * rows[-1][4] / entry * (1 - COST), trades
        money *= (TAKE if right else GIVE_UP) * (1 - COST)
        trades.append((right, day - start + 1))
        start = day + 1
    return money, trades


def bitcoin(take=0.5, give_up=10, costs=0.2):
    """What every trade brings in 100, one trade after the other. When both happen in one minute, the bad one counts."""
    _, first, high, low = prices.minutes("BTC", "open", "high", "low", until="2024-10")
    trades, i = [], 0
    while i < len(first) - 1:
        above, below, reach = first[i] * (1 + take / 100), first[i] * (1 - give_up / 100), 1000
        while not len(over := np.flatnonzero((high[i:i + reach] >= above) | (low[i:i + reach] <= below))) and i + reach < len(first):
            reach *= 10
        if not len(over):                                         # the file ends before the trade does
            break
        i += over[0]
        trades.append((-give_up if low[i] <= below else take) - costs)
        i += 1
    return np.array(trades)


def main():
    shares = prices.share_rows("open", "high", "low", "close").values()
    ends, trades = zip(*(follow(rows) for rows in shares))
    trades = [t for some in trades for t in some]
    ends, hold = np.array(ends), np.array([rows[-1][4] / rows[0][1] for rows in shares])
    print(f"{len(trades):,} trades, right in {100 * np.mean([right for right, _ in trades]):.1f} of 100. A trade lasts {np.median([d for _, d in trades]):.0f} days in the middle case, {max(d for _, d in trades)} at the most")
    print(f"1,000 dollars become, in the middle company: with the rule {1000 * np.median(ends):,.0f}, when you just hold the share {1000 * np.median(hold):,.0f}")
    print(f"the rule was better in {(ends > hold).sum()} of {len(ends)} companies. It lost money in {(ends < 1).sum()}, holding lost money in {(hold < 1).sum()}")
    own = bitcoin()
    print(f"Bitcoin: {len(own):,} trades, right in {100 * (own > 0).mean():.1f} of 100, after costs {own.mean():+.4f} in 100 on average. With 1,000 dollars in every trade that is {10 * own.sum():+,.0f} dollars")


if __name__ == "__main__":
    main()
