#!/usr/bin/env python3
"""You hold four coins and not one. Is the danger four times smaller?

needs: bitcoin, coins, shares
takes: 2 s
came out: four coins are worth 1.39 separate ones, five companies 2.34. On 17 of Bitcoin's 20 worst days all four coins lost 5 in 100 or more
Closing prices of every day: Bitcoin, Ether, Solana and Zcash from August 2020 to August 2025, 470 companies that have a price on every day from 2013 to 2018.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

COINS = {"BTC": "Bitcoin", "ETH": "Ether", "SOL": "Solana", "ZEC": "Zcash"}


def separate_ones(change):
    """(how much they go together on average, how many separate ones they are worth)"""
    n = change.shape[1]
    together = np.corrcoef(change.T)[np.triu_indices(n, 1)].mean()
    return together, n / (1 + (n - 1) * together)


def coins():
    lines = [dict(zip(*prices.daily(c, since="2020-08"))) for c in COINS]
    days = sorted(set.intersection(*map(set, lines)))
    price = np.array([[own[d] for own in lines] for d in days])
    change, names = 100 * (price[1:] / price[:-1] - 1), list(COINS.values())
    since_2024 = np.array([prices.as_text(d) >= "2024" for d in days[1:]])
    usual, now = abs(change).mean(axis=0), abs(change[since_2024]).mean(axis=0)
    print(f"{len(change):,} days, {prices.as_text(days[1])} to {prices.as_text(days[-1])}")
    print("the usual move of a day, in 100: " + ", ".join(f"{n} {a:.2f}, since 2024 {b:.2f}" for n, a, b in zip(names, usual, now)))
    print("the same fear: when Bitcoin gets 1,000 dollars, " + ", ".join(f"{n} gets {round(1000 * now[0] / m, -1):.0f}" for n, m in zip(names[1:], now[1:])))
    pairs = np.corrcoef(change.T)
    print("how much they go together, 1 is always: " + ", ".join(f"{names[a]} and {names[b]} {pairs[a, b]:.2f}" for a in range(4) for b in range(a + 1, 4)))
    print(f"four coins are worth {separate_ones(change)[1]:.2f} separate ones")
    worst = np.argsort(change[:, 0])[:20]
    print(f"on Bitcoin's 20 worst days: all four at least 5 in 100 lower on {(change[worst] <= -5).all(axis=1).sum()}, the others {change[worst][:, 1:].mean():.1f} on average. The three worst, in the same order: "
          + "; ".join(f"{prices.as_text(days[i + 1])} " + ", ".join(f"{c:.1f}" for c in change[i]) for i in worst[:3]))
    low = change <= -5
    print("a day with 5 in 100 or more down: " + ", ".join(f"{n} {100 * s:.1f} of 100" for n, s in zip(names, low.mean(axis=0)))
          + f". All four on the same day {100 * low.all(axis=1).mean():.2f}; if they were separate {100 * np.prod(low.mean(axis=0)):.4f}")


def companies():
    lines = {name: dict(rows) for name, rows in prices.share_closes().items()}
    days = sorted({d for own in lines.values() for d in own})
    price = np.array([[own[d] for own in lines.values() if len(own) == len(days)] for d in days])
    change = 100 * (price[1:] / price[:-1] - 1)
    print(f"{change.shape[1]} companies: the one in the middle moves by {np.median(abs(change).mean(axis=0)):.2f} in 100 on a usual day")
    dice = np.random.default_rng(1)
    together = np.mean([separate_ones(change[:, dice.choice(change.shape[1], 5, False)])[0] for _ in range(2000)])
    print(f"five companies drawn by lot go together by {together:.2f}. They are worth {5 / (1 + 4 * together):.2f} separate ones")
    fell, average = 100 * (change < 0).mean(axis=1), change.mean(axis=1)
    print(f"on a usual day {fell.mean():.0f} of 100 fall. On the worst days: " + "; ".join(f"{days[i + 1]} {fell[i]:.0f} of 100, {average[i]:.1f}" for i in np.argsort(average)[:5]))


if __name__ == "__main__":
    prices.need("coins")
    coins()
    companies()
