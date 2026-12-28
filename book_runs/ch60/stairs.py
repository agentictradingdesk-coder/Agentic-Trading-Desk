#!/usr/bin/env python3
"""A rule is finished. Does it get all the money at once, or does it climb a staircase? The lives of 13 simple rules.

needs: bitcoin, coins, shares
takes: 3 s
came out: all 13 at the top from the first day earned 1,632 dollars, with the stairs it was 1,131. But the deepest hole on the way was 741 dollars without the stairs and 287 with them. Nine of the 13 were retired in the end
36 rules look back some days and follow what the price has done, or bet against it, for one day at a time. A rule is finished when it earned something in its first year, after costs of 0.1
in 100 for each side of every change. The steps: paper, small (a quarter of the size), full. Every quarter it is judged once: earned something, one step up. Lost something, one step
down, and from paper with a loss it is out for good. Dollars: with 100 dollars in each rule at the top. Written down before it was run.
"""
import collections
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

COSTS, STEPS, SIZE = 0.1, ("out", "paper", "small", "full"), np.array([0, 0, 0.25, 1])
OUT, PAPER, _, FULL = range(4)
YEAR, QUARTER = {"Bitcoin": 365, "Ether": 365, "shares": 252}, {"Bitcoin": 90, "Ether": 90, "shares": 63}


# ---------- the 36 rules: what each of them brings on every day, in 100, after costs ----------
def coin_rules(name, short):
    close = prices.daily(short)[1]
    change = np.r_[0, 100 * (close[1:] / close[:-1] - 1)]
    for back in (1, 3, 7, 14, 30, 60):
        moved = np.r_[np.zeros(back), close[back:] / close[:-back] - 1]
        side = np.r_[0, np.sign(moved)[:-1]]
        side[:61] = 0
        for way, sign in (("follow", 1), ("against", -1)):
            held = sign * side
            yield (name, back, way), (held * change - COSTS * abs(np.diff(np.r_[0, held])))[61:]


def share_rules():
    """Every evening the tenth of the companies that moved most (or least) is bought, equal parts, and measured against the average company."""
    lines = {name: dict(rows) for name, rows in prices.share_closes().items()}
    days = sorted({d for own in lines.values() for d in own})
    close = np.array([[lines[name].get(d, np.nan) for d in days] for name in sorted(lines)])
    change = np.full(close.shape, np.nan)
    change[:, 1:] = (close[:, 1:] / close[:, :-1] - 1) * 100
    for back in (1, 2, 5, 10, 21, 63):
        for way, sign in (("follow", -1), ("against", 1)):
            out, before = [], np.zeros(len(close))
            for t in range(64, len(days)):
                moved = close[:, t - 1] / close[:, t - 1 - back] - 1
                there = np.isfinite(moved) & np.isfinite(change[:, t])
                n, held = there.sum() // 10, np.zeros(len(close))
                held[np.argsort(np.where(there, sign * moved, np.inf))[:n]] = 1 / n
                out.append(held @ np.nan_to_num(change[:, t]) - np.nanmean(change[:, t]) - COSTS * abs(held - before).sum())
                before = held
            yield ("shares", back, way), np.array(out)


# ---------- the stairs ----------
def climb(days, quarter):
    """(the step on which every quarter was spent, and the one after the last of them)"""
    path = [PAPER]
    for i in range(0, len(days) - quarter + 1, quarter):
        path.append(min(FULL, path[-1] + 1) if days[i:i + quarter].sum() > 0 else path[-1] - 1)
        if path[-1] == OUT:
            break
    return path


def deepest(days):
    """The deepest hole on the way: how far the sum was ever below its highest point."""
    total = np.cumsum(days)
    return (np.maximum.accumulate(np.r_[0, total])[1:] - total).max()


def main():
    prices.need("coins")
    rules = dict([*coin_rules("Bitcoin", "BTC"), *coin_rules("Ether", "ETH"), *share_rules()])
    finished = [k for k in rules if rules[k][:YEAR[k[0]]].sum() > 0]
    print(f"{len(rules)} rules, {len(finished)} finished after their first year\n{'':<28}first year   later at the top   with the stairs   o out  p paper  s small  F full, one letter for a quarter")
    full, stairs, path = {}, {}, {}
    for k in finished:
        quarter, later = QUARTER[k[0]], rules[k][YEAR[k[0]]:]
        full[k], path[k] = later[:len(later) // quarter * quarter], climb(later, quarter)
        size = np.repeat(SIZE[path[k][:-1]], quarter)
        stairs[k] = full[k] * np.r_[size, np.zeros(len(full[k]) - len(size))]
        name = f"{k[0]}, {k[1]} days, {k[2]}"
        print(f"{name:<28}{rules[k][:YEAR[k[0]]].sum():+10.0f}{full[k].sum():+19.0f}{stairs[k].sum():+18.0f}   {''.join('opsF'[s] for s in path[k])}")

    def both(title, some, how=sum):
        print(f"{title:<56} all at the top from the first day {how(full[k].sum() for k in some):+,.0f}, with the stairs {how(stairs[k].sum() for k in some):+,.0f}")

    retired = [k for k in finished if path[k][-1] == OUT]
    both(f"the {len(retired)} that were retired:", retired)
    both(f"the {len(finished) - len(retired)} that are still there:", [k for k in finished if k not in retired])
    both("all together:", finished)
    coins = [k for k in finished if k[0] != "shares"]
    a, b = (sum(kind[k] for k in coins) for kind in (full, stairs))
    print(f"the {len(coins)} with coins, on the same days: the deepest hole {deepest(a):.0f} dollars at the top, {deepest(b):.0f} with the stairs. The deepest hole of a single rule {max(deepest(full[k]) for k in finished):.0f} and {max(deepest(stairs[k]) for k in finished):.0f}")
    top = collections.Counter(STEPS[max(path[k])] for k in finished)
    print("the highest step they ever reached: " + ", ".join(f"{s} {top[s]}" for s in STEPS[1:]))


if __name__ == "__main__":
    main()
