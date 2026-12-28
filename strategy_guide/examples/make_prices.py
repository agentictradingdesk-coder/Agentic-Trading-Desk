#!/usr/bin/env python3
"""Makes prices of shares that do not exist, so that the right answer is known before anybody looks.

The shares move together with a made-up market, have wild and calm weeks, sudden jumps, and some of them disappear.
Hidden inside, or not: after a sharp fall with a lot of trading, the price comes back by about `effect` percent over
`hold` days, more when more was sold that day.

    python3 examples/make_prices.py prices.csv --seed 11 --effect 3       a hidden effect of 3 percent
    python3 examples/make_prices.py prices.csv --seed 11 --effect 0       nothing to find
"""
import argparse
import csv
import datetime as dt
import math
import random

FALL, BUSY = -7.0, 1.8   # the hidden event: a day with a fall of 7 percent or more and 1.8 times the usual trading


def make(path, seed, effect=0.0, hold=5, names=60, days=1000, start="2021-01-04", drift=8.0, die=0.15, only=None, volume=True, bars=True, splits=0,
         sell=False, market_only=False):
    """Writes the file and returns what is hidden in it: {"events": [(name, day)], "splits": [(name, day)], "ended": [names]}"""
    r = random.Random(seed)
    calendar, d = [], dt.date.fromisoformat(start)
    while len(calendar) < days:
        if d.weekday() < 5:
            calendar.append(d)
        d += dt.timedelta(days=1)
    market, wild = [], 0.0
    for _ in range(days):
        wild = 0.96 * wild + r.gauss(0, 0.16)
        size = 0.0085 * math.exp(wild)
        market.append((drift / 100 / 252 + size * fat(r), size))
    hidden = {"events": [], "splits": [], "ended": []}
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["date", "ticker"] + (["open", "high", "low"] if bars else []) + ["close"] + (["volume"] if volume else []))
        for k in range(names):
            name = "".join(r.choice("BCDFGHJKLMNPQRSTVWXZ") + r.choice("AEIOU") for _ in range(2)) + str(k)
            one_share(w, name, r, market, calendar, hidden, effect, hold, die, only, volume, bars, splits > k, sell, market_only)
    return hidden


def fat(r):
    """A move with fat ends: mostly small, now and then very large."""
    return max(-7.0, min(7.0, r.gauss(0, 1) / math.sqrt(r.gammavariate(2.25, 1 / 2.25)) * 0.745))


def one_share(w, name, r, market, calendar, hidden, effect, hold, die, only, volume, bars, split, sell, market_only):
    days = len(market)
    follows, own, wild = 0.5 + r.random(), 0.011 * math.exp(r.gauss(0, 0.45)), 0.0
    price, usual = math.exp(r.uniform(1.5, 5)), math.exp(r.uniform(11, 15))
    first = 0 if r.random() < 0.8 else r.randrange(days // 2)
    last = days if r.random() > die else r.randrange(first + 60, days) if first + 60 < days else days
    split_day = r.randrange(first + 40, max(first + 41, last - 40)) if split else None
    past, push = [], [0.0] * (days + hold + 2)
    if last < days:
        hidden["ended"].append(name)
    for t in range(first, last):
        wild = 0.93 * wild + r.gauss(0, 0.20)
        size = own * math.exp(wild)
        dying = -0.004 if last < days and t > last - 80 else 0.0
        moves, market_size = market[t]
        fair = -((follows * market_size) ** 2 + size ** 2) / 2   # without this, wild shares would rise on average, and that would be something to find
        total = follows * moves + size * fat(r) + fair + dying + push[t]
        night = 0.35 * total + r.gauss(0, 0.25 * size)
        if t == split_day:
            price /= 4
            hidden["splits"].append((name, calendar[t].isoformat()))
        o = price * math.exp(night)
        path, left = [o], total - night
        for step in range(8):
            now = path[-1] * math.exp(r.gauss(0, 0.33 * size))
            path.append(now)
        path = [p * math.exp((left - math.log(path[-1] / o)) * i / 8) for i, p in enumerate(path)]
        c = path[-1]
        v = usual * (4 if split_day is not None and t >= split_day else 1) * math.exp(r.gauss(0, 0.35)) * (1 + 0.55 * abs(total) / own)
        moved = 100 * (c / price - 1)
        if t != split_day and len(past) >= 20 and moved <= FALL and v >= BUSY * sum(past[-20:]) / 20 and t + 1 < last:
            hidden["events"].append((name, calendar[t].isoformat()))
            if only is None or only(t, days):
                back = effect * min(2.0, 0.35 * v * 20 / sum(past[-20:]))   # the more was sold that day, the more comes back
                for j in range(1, hold + 1):
                    push[t + j] += (-1 if sell else 1) * math.log(1 + back / 100) * 2 * (hold + 1 - j) / (hold * (hold + 1))
        price = c
        past.append(v)
        w.writerow([calendar[t].isoformat(), name] + ([f"{o:.4f}", f"{max(path):.4f}", f"{min(path):.4f}"] if bars else []) + [f"{c:.4f}"]
                   + ([int(v)] if volume else []))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--effect", type=float, default=0.0)
    p.add_argument("--hold", type=int, default=5)
    p.add_argument("--names", type=int, default=60)
    p.add_argument("--days", type=int, default=1000)
    a = p.parse_args()
    hidden = make(a.file, a.seed, a.effect, a.hold, a.names, a.days)
    print(f"{a.file}: {a.names} shares that do not exist, {a.days} days, {len(hidden['events'])} sharp falls, {len(hidden['ended'])} shares disappear")
