#!/usr/bin/env python3
"""The program of keeps-its-promise.

  python3 promise.py compare trades.csv promise.csv prices.csv [--cost 0.2 --look 10 --off 0.5]      writes facts.csv and looks.csv
  python3 promise.py verdict facts.csv looked.csv [--enough 20 --rare 10]                             writes verdict.csv

A strategy that made nothing for two months may have had bad luck, or there may have been nothing in it. So the test itself is asked: how often was it this bad
in so short a time? It is put together again five thousand times from its own weeks, always just as long as the time that is judged.

A good or bad market says nothing about a strategy that is good at choosing names. So each trade is compared twice: with all names on any day, and with all names on the
same days. Which of the two counts is decided by the test alone: the one in which the strategy was clearer.
"""
import argparse
import csv
import datetime
import functools
import math
import random
import sys
from statistics import mean, median

AGAIN = 5000
GOOD_AT = {1: "choosing days", 2: "choosing names"}
BETTER = {1: "one trade after costs, better than all names on any day", 2: "one trade after costs, better than all names on the same days"}


def rows(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        head = fh.readline()
        fh.seek(0)
        return [{k.strip().lower(): (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(fh, delimiter=max(",;\t|", key=head.count))]


def write(path, head, lines):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(head)
        w.writerows(lines)


def trades_in(path, prices, cost, off=0):
    """[(the row, what it brought after costs)], after making sure that every price was there on its day. off: these trades are real ones. They may lie a little outside,
    on another exchange or in another second, and there may be no price of that day to compare with, because it was wrong and left out"""
    out, bad, all_ = [], [], rows(path)
    all_days = {d for p in prices.values() for d in p}
    if not all_:
        sys.exit(f"There are no trades in {path}.")
    miss = [c for c in ("name", "side", "known", "in", "out", "price_in", "price_out") if c not in all_[0]]
    if miss:
        sys.exit(f"{path} has no column {', '.join(miss)}. It has: {', '.join(all_[0])}")
    for k, t in enumerate(all_, 1):
        for day, price in ((t["in"][:10], float(t["price_in"])), (t["out"][:10], float(t["price_out"]))):
            p = prices.get(t["name"], {}).get(day)
            if not p and off and day in all_days and t["name"] in prices:
                continue
            low, high = (float(p.get(x) or p["close"]) for x in ("low", "high")) if p else (0, 0)
            if not p or p.get("low") and not low * (1 - (off or 0.01) / 100) <= price <= high * (1 + (off or 0.01) / 100):
                bad.append(f"trade {k}, {t['name']}: " + (f"{price:g} on {day}, and it was between {low:g} and {high:g}" if p else f"there is no price on {day}"))
        if not t["known"][:19] < t["in"][:19]:
            bad.append(f"trade {k}, {t['name']}: decided on {t['known']} and begun on {t['in']}")
        out.append((t, (1 if t["side"] == "long" else -1) * (float(t["price_out"]) / float(t["price_in"]) - 1) * 100 - float(t.get("cost") or cost)))
    if bad:
        sys.exit(f"These trades in {path} cannot have happened:\n" + "\n".join(bad[:5]) + (f"\nand {len(bad) - 5} more" if len(bad) > 5 else ""))
    return out


def everybody(prices, days):
    """what all names together were worth, at the opening and at the close of each day. They begin with 1"""
    out, now = {}, 1.0
    for before, d in zip([None] + days, days):
        both = [(float(p[before]["close"]), p[d]) for p in prices.values() if before in p and d in p]
        opening = now * mean([float(r.get("open") or r["close"]) / was for was, r in both] or [1.0])
        now *= mean([float(r["close"]) / was for was, r in both] or [1.0])
        out[d] = opening, now
    return out


def compare(a):
    prices = {}
    for r in rows(a.prices):
        prices.setdefault(r["name"], {})[r["date"][:10]] = r
    days = sorted({d for p in prices.values() for d in p})
    at, all_ = {d: k for k, d in enumerate(days)}, everybody(prices, days)
    live, test = trades_in(a.trades, prices, a.cost, a.off), trades_in(a.promise, prices, a.cost)

    def worth(name, day, price):
        """all names together, at the moment of this trade: the opening or the close, whichever its price is closer to"""
        r = prices[name].get(day)
        if not r:
            return all_[day][0]
        return all_[day][abs(price - float(r["close"])) < abs(price - float(r.get("open") or r["close"]))] if r.get("open") else all_[day][1]

    def better(t, got):
        """[better than all names on any day, better than all names on the same days], after costs"""
        sign, n = (1 if t["side"] == "long" else -1), max(at[t["out"][:10]] - at[t["in"][:10]], 1)
        begun, ended = worth(t["name"], t["in"][:10], float(t["price_in"])), worth(t["name"], t["out"][:10], float(t["price_out"]))
        return got - sign * usual(n), got - sign * (ended / begun - 1) * 100

    past = [all_[d][1] for d in days if d <= max(t["out"][:10] for t, _ in test)]

    @functools.lru_cache(None)
    def usual(n):
        """what all names together brought in so many days, on any day up to the end of the test"""
        return 100 * mean(y / x - 1 for x, y in zip(past, past[n:])) if len(past) > n else 0.0

    def span(ts):
        return at[max(t["out"][:10] for t, _ in ts)] - at[min(t["known"][:10] for t, _ in ts)]

    def held(t):
        return at[t["out"][:10]] - at[t["in"][:10]]
    week = max([5] + [held(t) for t, _ in test])
    first = at[min(t["known"][:10] for t, _ in test)]

    def by_week(values):
        weeks = [[] for _ in range(math.ceil((span(test) + 1) / week))]
        for (t, _), v in zip(test, values):
            weeks[min((at[t["in"][:10]] - first) // week, len(weeks) - 1)].append(v)
        return weeks

    def clear(weeks):
        sums = [sum(w) for w in weeks if w]
        return sum(sums) / (math.sqrt(sum(s * s for s in sums)) or 1)
    got = [([x for _, x in ts], *zip(*(better(t, x) for t, x in ts))) for ts in (test, live)]
    by = 2 if clear(by_week(got[0][2])) > clear(by_week(got[0][1])) else 1
    weeks, now = by_week(got[0][by]), mean(got[1][by])
    long, r, seen = max(1, round(span(live) / week)), random.Random(1), []
    while len(seen) < AGAIN:                                                     # the test once more, as short as the time that is judged
        some = [x for w in r.choices(weeks, k=long) for x in w]
        seen.append(mean(some) if some else 0.0)
    bad = 100 * sum(x <= now for x in seen) / AGAIN
    facts = [("trades", *(len(ts) for ts in (test, live))), ("first day", *(min(t["in"] for t, _ in ts)[:10] for ts in (test, live))), ("last day", *(max(t["out"] for t, _ in ts)[:10] for ts in (test, live))),
             ("trades in 20 days", *(f"{20 * len(ts) / max(span(ts), 1):.1f}" for ts in (test, live))), ("days held, in the middle", *(f"{median(held(t) for t, _ in ts):g}" for ts in (test, live))),
             ("one trade after costs", *(f"{mean(x[0]):+.2f}%" for x in got)), (BETTER[1], *(f"{mean(x[1]):+.2f}%" for x in got)), (BETTER[2], *(f"{mean(x[2]):+.2f}%" for x in got)),
             ("trades that won", *(f"{100 * mean(v > 0 for v in x[0]):.0f}%" for x in got)), ("best trade", *(f"{max(x[0]):+.1f}%" for x in got)), ("worst trade", *(f"{min(x[0]):+.1f}%" for x in got)),
             ("what the test was good at", GOOD_AT[by], ""), ("so bad or worse in the test", "", f"{bad:.1f}%")]
    write("facts.csv", ("what", "in_the_test", "now"), facts)
    order = sorted(live, key=lambda x: x[1])
    pick = order[:a.look // 3] + order[-(a.look // 3):] if len(live) > a.look else order
    rest = [x for x in live if not any(x is y for y in pick)]
    pick += r.sample(rest, min(a.look - len(pick), len(rest)))
    write("looks.csv", ("nr", "name", "side", "decided", "weekday", "move_that_day", "usual_move", "times_usual", "days_down_in_a_row", "days_up_in_a_row", "volume_times_usual", "highest_of_days", "lowest_of_days",
                        "begun", "ended", "days_held", "brought"),
          [(n, *look(t, prices[t["name"]], held(t)), f"{got:+.2f}%") for n, (t, got) in enumerate(sorted(pick, key=lambda x: (x[0]["known"], x[0]["name"])), 1)])
    print(f"{now:+.2f}% for each trade now, {mean(got[0][by]):+.2f}% in the test")


def look(t, prices, held):
    """what the market did on the evening when this trade was decided"""
    known = t["known"][:10]
    days = [d for d in sorted(prices) if d <= known]
    close = [float(prices[d]["close"]) for d in days]
    moves = [100 * (y / x - 1) for x, y in zip(close, close[1:])]
    usual = median(abs(m) for m in moves[-61:-1]) if len(moves) > 1 else 0.0

    def in_a_row(sign):
        return next((k for k, m in enumerate(reversed(moves)) if m * sign <= 0), len(moves))

    def extreme(better):
        return next((k for k in range(1, len(close)) if better(close[-1 - k], close[-1])), len(close)) if close else 0
    vol = [float(prices[d].get("volume") or 0) for d in days[-21:]]
    times = f"{vol[-1] / median(vol[:-1]):.1f}" if len(vol) > 5 and median(vol[:-1]) else ""
    return (t["name"], t["side"], known, datetime.date.fromisoformat(known).strftime("%A"), f"{moves[-1]:+.1f}%" if moves else "", f"{usual:.1f}%", f"{abs(moves[-1]) / usual:.1f}" if moves and usual else "",
            in_a_row(-1), in_a_row(1), times, extreme(lambda x, now: x > now), extreme(lambda x, now: x < now), t["in"][:10], t["out"][:10], held)


def verdict(a):
    f, looked = {r["what"]: r for r in rows(a.facts)}, rows(a.looked)
    get = lambda k, side="now": float(f[k][side].rstrip("%"))                       # noqa: E731
    said = [r["follows"].lower() for r in looked]
    often, was = get("trades in 20 days"), get("trades in 20 days", "in_the_test")
    wrong = [r["nr"] for r in looked if r["follows"].lower() == "no"]
    what = BETTER[1 if f["what the test was good at"]["in_the_test"] == GOOD_AT[1] else 2]
    than = what.split(",")[1]
    asks = [("Are there enough trades?", get("trades") >= a.enough, f"{f['trades']['now']} trades, and it takes {a.enough}"),
            ("Is something left after costs?", get(what) > 0, f"{f[what]['now']} for each trade,{than}"),
            ("Is it what the test promised?", get("so bad or worse in the test") >= a.rare,
             f"the test promised {f[what]['in_the_test']} for each trade,{than}. In so short a time it was this bad or worse {f['so bad or worse in the test']['now']} of the time, and {a.rare:g}% is the limit"),
            ("Does it trade as often as in the test?", was / 2 <= often <= was * 2, f"{often:g} trades in 20 days, and {was:g} in the test"),
            ("Does it do what its rule says?", not wrong and said.count("yes") * 2 >= len(said), f"{said.count('yes')} of the {len(said)} trades that were looked at follow the rule" + (f", number {', '.join(wrong)} does not" if wrong else ""))]
    good = all(x[1] for x in asks)
    write("verdict.csv", ("question", "answer", "why"), [(q, "yes" if ok else "no", why) for q, ok, why in asks]
          + [("verdict", "yes" if good else "no", "all five are a yes" if good else f"{sum(not x[1] for x in asks)} of five are a no")])


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sub = p.add_subparsers(required=True)
q = sub.add_parser("compare")
for name in ("trades", "promise", "prices"):
    q.add_argument(name)
q.add_argument("--cost", type=float, default=0.2)
q.add_argument("--look", type=int, default=10)
q.add_argument("--off", type=float, default=0.5)
q.set_defaults(do=compare)
q = sub.add_parser("verdict")
q.add_argument("facts")
q.add_argument("looked")
q.add_argument("--enough", type=int, default=20)
q.add_argument("--rare", type=float, default=10)
q.set_defaults(do=verdict)
a = p.parse_args()
a.do(a)
