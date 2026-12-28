#!/usr/bin/env python3
"""How often must a trade win, so that it pays?

needs: bitcoin, coins, shares
takes: 2 s
came out: a Bitcoin trade from the last chapter's question wins in 54.8 of 100 cases. Without costs 49 would do. With costs it needs 59, so it loses
The sharp falls of chapter 42, bought one minute later, sold after a quarter of an hour. The companies: a fall of 5 in 100, bought the next morning, sold that evening.
Costs: 0.2 in 100 for buying and selling a coin, 0.1 for a share.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

COINS = (("BTC", "Bitcoin", "2017-08", "2023-12"), ("ETH", "Ether", "2017-09", "2025-08"), ("SOL", "Solana", "2020-09", "2025-08"), ("ZEC", "Zcash", "2019-04", "2025-08"))


def line(name, trade, costs):
    win, loss = trade[trade > 0].mean(), -trade[trade <= 0].mean()
    print(f"{name}, {len(trade):,} trades: wins {100 * (trade > 0).mean():.1f} of 100, a win is {win:.2f} in 100, a loss {loss:.2f}. It must win {100 * loss / (win + loss):.0f} of 100 without costs, {100 * (loss + costs) / (win + loss):.0f} with them. "
          f"On average {trade.mean():+.3f}, after costs {trade.mean() - costs:+.3f}. Losses of more than 3 in 100: {(trade < -3).sum()}, the worst {trade.min():.1f}")


def main():
    for short, name, since, until in COINS:
        minute, close = prices.minutes(short, "close", since=since, until=until)
        at = prices.sharp_falls(minute, close)
        line(name, 100 * (close[at + 16] / close[at + 1] - 1), 0.2)
    rows = prices.share_rows("open", "close").values()
    line("the companies", np.array([100 * (c[2] / c[1] - 1) for r in rows for a, b, c in zip(r, r[1:], r[2:]) if b[2] / a[2] - 1 <= -0.05]), 0.1)


if __name__ == "__main__":
    prices.need("coins")
    main()
