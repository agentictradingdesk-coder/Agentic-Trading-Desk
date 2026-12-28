#!/usr/bin/env python3
"""The program of check-the-trades.

  python3 trades.py count   trades.csv prices.csv --tries 20 [--cost 0.2]      writes each_trade.csv and facts.csv
  python3 trades.py verdict facts.csv [--luck 5 --enough 30]                   writes verdict.csv

Nothing is believed. Each price has to have been there on its day, and each decision has to be older than its trade. What the trades brought is
compared with what the same names brought on any other day, held just as long. And luck is counted: what if each stretch of time had been good or bad by the
toss of a coin, and somebody had tried so many rules?
"""
import argparse
import csv
import datetime
import itertools
import math
import sys
from statistics import mean, median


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


def moment(text):
    t = datetime.datetime.fromisoformat(text.replace("Z", "+00:00"))
    return t.replace(tzinfo=None)


def cannot_be(t, day_in, day_out):
    """what is impossible about this trade, or nothing"""
    if t["side"] not in ("long", "short"):
        return f"side is {t['side']!r}, not long or short"
    if not day_in or not day_out:
        return f"there is no price of {t['name']} on {t['in'][:10] if not day_in else t['out'][:10]}"
    if moment(t["out"]) < moment(t["in"]) or t["in"][:10] == t["out"][:10] and len(t["in"]) == 10:
        return f"it ends on {t['out']} and begins on {t['in']}"
    if moment(t["known"]) >= moment(t["in"]):
        return f"it was decided on {t['known']} and bought on {t['in']}: that is too late to know it"
    for what, day in (("price_in", day_in), ("price_out", day_out)):
        p = float(t[what])
        low, high = (float(day[k]) if day.get(k) else None for k in ("low", "high"))
        if low is not None and high is not None:
            if not low * 0.9999 <= p <= high * 1.0001:
                return f"{what} is {p:g}, and on {day['date'][:10]} it was between {low:g} and {high:g}"
        elif not any(day.get(k) and abs(p / float(day[k]) - 1) < 0.0005 for k in ("open", "close")):
            return f"{what} is {p:g}, and on {day['date'][:10]} it closed at {day['close']}"
    return ""


def by_luck(sums):
    """how often would so much come together if each stretch of time were good or bad by the toss of a coin?"""
    total, n = sum(sums), len(sums)
    if n <= 14:                                                                # few: every way the coins can fall
        ways = [sum(s if c else -s for s, c in zip(sums, w)) for w in itertools.product((0, 1), repeat=n)]
        return sum(w >= total - 1e-12 for w in ways) / len(ways)
    return 0.5 * math.erfc(total / math.sqrt(2 * sum(s * s for s in sums)))    # many: the same as a formula


def count(a):
    trades, prices, bad = rows(a.trades), {}, []
    for r in rows(a.prices):
        prices.setdefault(r["name"], {})[r["date"][:10]] = r
    if not trades:
        sys.exit("There are no trades in the file.")
    miss = [c for c in ("name", "side", "known", "in", "out", "price_in", "price_out") if c not in trades[0]]
    if miss:
        sys.exit(f"The trades have no column {', '.join(miss)}. They have: {', '.join(trades[0])}")
    for k, t in enumerate(trades, 1):
        p = prices.get(t["name"], {})
        why = cannot_be(t, p.get(t["in"][:10]), p.get(t["out"][:10]))
        if why:
            bad.append(f"trade {k}, {t['name']}: {why}")
    if bad:
        sys.exit("These trades cannot have happened:\n" + "\n".join(bad[:5]) + (f"\nand {len(bad) - 5} more" if len(bad) > 5 else ""))
    days = {n: sorted(p) for n, p in prices.items()}
    place = {n: {d: k for k, d in enumerate(ds)} for n, ds in days.items()}
    usual, out = {}, []
    for k, t in enumerate(trades, 1):
        name, sign = t["name"], 1 if t["side"] == "long" else -1
        i, o = place[name][t["in"][:10]], place[name][t["out"][:10]]
        held = max(o - i, 1)
        if (name, held) not in usual:                                          # the same name, held just as long, from any day
            c = [float(prices[name][d]["close"]) for d in days[name]]
            usual[name, held] = mean((c[x + held] / c[x] - 1) * 100 for x in range(len(c) - held)) if len(c) > held else 0.0
        got = sign * (float(t["price_out"]) / float(t["price_in"]) - 1) * 100
        cost = float(t.get("cost") or a.cost)
        out.append((k, name, t["side"], t["in"], t["out"], held, got, got - cost, got - cost - sign * usual[name, held]))
    write("each_trade.csv", ("nr", "name", "side", "in", "out", "days", "brought", "after_costs", "better_than_any_day"), [(*o[:6], *(f"{x:+.2f}" for x in o[6:])) for o in out])
    all_days = sorted({d for ds in days.values() for d in ds})
    at, block = {d: k for k, d in enumerate(all_days)}, max(5, math.ceil(max(o[5] for o in out)))
    sums = {}
    for o in out:                                                              # trades that run at the same time are one piece of luck, not many
        sums[at[o[3][:10]] // block] = sums.get(at[o[3][:10]] // block, 0) + o[8]
    one = by_luck(list(sums.values()))
    net, extra = [o[7] for o in out], [o[8] for o in out]
    order = sorted(range(len(out)), key=lambda k: out[k][3])
    half = len(out) // 2
    without = sorted(net)[:-5] or [0.0]
    facts = [("trades", len(out)), ("names", len({o[1] for o in out})), ("first day", min(o[3] for o in out)[:10]), ("last day", max(o[4] for o in out)[:10]),
             ("days held, in the middle", f"{median(o[5] for o in out):g}"), ("one trade brought", f"{mean(o[6] for o in out):+.2f}%"), ("costs of one trade", f"{mean(o[6] - o[7] for o in out):.2f}%"),
             ("one trade after costs", f"{mean(net):+.2f}%"), ("better than the same names on any day", f"{mean(extra):+.2f}%"), ("trades that won", f"{100 * mean(n > 0 for n in net):.0f}%"),
             ("best trade", f"{max(net):+.1f}%"), ("worst trade", f"{min(net):+.1f}%"), ("one trade without the five best", f"{mean(without):+.2f}%"),
             ("one trade in the first half", f"{mean(net[k] for k in order[:half] or order):+.2f}%"), ("one trade in the second half", f"{mean(net[k] for k in order[half:]):+.2f}%"),
             ("stretches of time with trades", len(sums)), ("rules that were tried", a.tries), ("luck with one try", f"{100 * one:.2f}%"), ("luck with all tries", f"{100 * (1 - (1 - one) ** a.tries):.1f}%")]
    write("facts.csv", ("what", "value"), facts)
    print(f"{len(out)} trades, {mean(net):+.2f}% each after costs")


def verdict(a):
    f = {r["what"]: r["value"] for r in rows(a.facts)}
    get = lambda k: float(f[k].rstrip("%"))                                    # noqa: E731
    asks = [("Are there enough trades?", get("trades") >= a.enough, f"{f['trades']} trades, and it takes {a.enough}"),
            ("Is something left after costs?", get("one trade after costs") > 0, f"{f['one trade after costs']} for each trade"),
            ("Is it better than the same names on any day?", get("better than the same names on any day") > 0, f["better than the same names on any day"]),
            ("Is it more than luck?", get("luck with all tries") <= a.luck, f"after {f['rules that were tried']} tries luck looks this good {f['luck with all tries']} of the time, and {a.luck:g}% is the limit"),
            ("Is it still there without the five best trades?", get("one trade without the five best") > 0, f["one trade without the five best"]),
            ("Is it there in both halves of the time?", min(get("one trade in the first half"), get("one trade in the second half")) > 0,
             f"{f['one trade in the first half']}, then {f['one trade in the second half']}")]
    good = all(x[1] for x in asks)
    write("verdict.csv", ("question", "answer", "why"), [(q, "yes" if ok else "no", why) for q, ok, why in asks]
          + [("verdict", "yes" if good else "no", "all six are a yes" if good else f"{sum(not x[1] for x in asks)} of six are a no")])


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sub = p.add_subparsers(required=True)
q = sub.add_parser("count")
q.add_argument("trades")
q.add_argument("prices")
q.add_argument("--tries", type=int, required=True)
q.add_argument("--cost", type=float, default=0.2)
q.set_defaults(do=count)
q = sub.add_parser("verdict")
q.add_argument("facts")
q.add_argument("--luck", type=float, default=5)
q.add_argument("--enough", type=int, default=30)
q.set_defaults(do=verdict)
a = p.parse_args()
a.do(a)
