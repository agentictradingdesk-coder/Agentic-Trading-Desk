#!/usr/bin/env python3
"""The program of what-orders-cost. The bill of the broker is the smallest part: the price runs away while you buy, and what you did not get costs too.

  python3 orders.py measure orders.csv [prices.csv]                 the cost of every order. Writes costs.csv, and strange.csv with the notes of the oddest ones
  python3 orders.py notes   strange.csv answers.csv                 was every note answered, and does each no have its words from the note?
  python3 orders.py same    answers.csv second.csv                  do two readers say the same?
  python3 orders.py big     orders.csv answers.csv 0.6 [prices.csv] writes price_list.csv, how_big.csv and facts.csv. 0.6: what one trade earns in the test, in percent

orders.csv: nr, date, name, side, wanted, got, decided, paid, after, volume, move, market, fee, note
decided = the price when you wanted it, paid = the average you got, after = the price when the order was over, volume = all that was traded in this name that day,
move = its usual move in a day, in percent, market = what the whole market did while the order ran, in percent, fee = the bill, in percent.
Your orders do not say after, volume and move? They are taken from prices.csv: date, name, close, volume. No market? Then what the market did counts as your cost too.
"""
import bisect
import csv
import re
import sys
from math import sqrt

PAST = 60                                                                    # days before an order that say what is a usual move
ODD = 24                                                                     # so many of the oddest orders are looked at, dear ones and cheap ones
SIZES = [0.25, 0.5, 1, 1.5, 2, 3, 4, 6, 8, 12, 16, 24]


def rows(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        head = fh.readline()
        fh.seek(0)
        return [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(fh, delimiter=max(",;\t|", key=head.count))]


def write(path, head, lines):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(head)
        w.writerows(lines)


def number(text, what):
    try:
        return float(text.replace(",", "").replace("%", ""))
    except ValueError:
        sys.exit(f"{what} is {text!r}, not a number")


class Order:
    def __init__(self, r):
        self.nr, self.note = r["nr"], r.get("note", "")
        full = r["got"] == r["wanted"]                                       # then nobody needs to know where the price went afterwards
        v = {k: number(r[k], f"order {self.nr}: {k}") for k in ("wanted", "got", "decided", "volume", "move", "fee")}
        v["market"] = number(r.get("market") or "0", f"order {self.nr}: market")
        v["after"] = v["decided"] if full and not r["after"] else number(r["after"], f"order {self.nr}: after")
        if r["side"].lower() not in ("buy", "sell") or not (0 <= v["got"] <= v["wanted"] and v["wanted"] > 0 and v["decided"] > 0 and v["volume"] > 0 and v["move"] > 0):
            sys.exit(f"order {self.nr} cannot be: side is buy or sell, got is not more than wanted, and decided, volume and move are above 0")
        sign, self.move, self.fee, self.done = 1 if r["side"].lower() == "buy" else -1, v["move"], v["fee"], v["got"] / v["wanted"]
        paid = number(r["paid"], f"order {self.nr}: paid") if v["got"] else v["decided"]
        self.slip = sign * ((paid / v["decided"] - 1) * 100 - v["market"]) if v["got"] else None                   # what the market did anyway is not your cost
        self.missed = sign * ((v["after"] / v["decided"] - 1) * 100 - v["market"]) * (1 - self.done)               # what you did not get went on without you
        self.size = v["got"] / v["volume"]
        self.x = self.move * sqrt(self.size)                                 # the price gives way with the square root of the size: https://arxiv.org/abs/2411.13965
        self.whole = (self.slip or 0) * self.done + self.missed + self.fee * self.done


def fit(orders):
    """slip = a + b x move x square root of (size / volume). An order in a wild name says less, so it counts less. (a, b, how sure of a, how sure of b, the usual miss)"""
    got = [(o.x / o.move, 1 / o.move, o.slip / o.move) for o in orders if o.slip is not None]
    n, sx, sxx, sy, sxy, s1 = len(got), sum(u * x for x, u, _ in got), sum(x * x for x, _, _ in got), sum(u * y for _, u, y in got), sum(x * y for x, _, y in got), sum(u * u for _, u, _ in got)
    if n < 100:
        sys.exit(f"{n} orders were filled. Below 100 nobody can tell the cost from luck.")
    d = s1 * sxx - sx * sx
    a, b = (sxx * sy - sx * sxy) / d, (s1 * sxy - sx * sy) / d
    miss = sum((y - a * u - b * x) ** 2 for x, u, y in got) / (n - 2)
    return a, b, sqrt(miss * sxx / d), sqrt(miss * s1 / d), sqrt(miss)


def calm_fit(orders):
    """the same, without what is far out. Only to find what is far out"""
    keep = orders
    for _ in range(6):
        a, b, _, _, _ = fit(keep)
        off = {o.nr: abs(o.slip - a - b * o.x) / o.move for o in orders if o.slip is not None}
        usual = sorted(off.values())[len(off) // 2] * 1.4826
        keep = [o for o in orders if o.slip is not None and off[o.nr] < 4 * usual]
    return a, b, off, usual


def from_prices(orders, path, miss):
    """after, volume and move of each order, from the prices of its name. The usual move is taken from the days before, never from that day or later"""
    past = {}
    for r in rows(path):
        past.setdefault(r["name"], []).append((r["date"], number(r["close"], f"{r['name']} on {r['date']}: close"), number(r["volume"] or "0", f"{r['name']} on {r['date']}: volume")))
    for p in past.values():
        p.sort()
    for r in orders:
        p = past.get(r["name"], [])
        k = bisect.bisect_left(p, (r["date"],))
        if k == len(p) or p[k][0] != r["date"]:
            sys.exit(f"order {r['nr']}: prices.csv has no {r['name']} on {r['date']}")
        if "move" in miss and k < PAST // 2:
            sys.exit(f"order {r['nr']}: prices.csv has only {k} days of {r['name']} before {r['date']}. Let it begin three months before the first order")
        steps = sorted(abs(b / a - 1) for (_, a, _), (_, b, _) in zip(p[max(0, k - PAST - 1):k], p[max(0, k - PAST - 1) + 1:k]))
        own = {"after": p[k][1], "volume": p[k][2], "move": 148.26 * (steps[len(steps) // 2] + steps[(len(steps) - 1) // 2]) / 2 if steps else 0}
        r.update({m: str(own[m]) for m in miss})


def all_orders(path, prices=None):
    table = rows(path)
    miss = [c for c in ("after", "volume", "move") if table and c not in table[0]]
    if miss and not prices:
        sys.exit(f"Your orders do not say: {', '.join(miss)}. Give a table of prices too, with date, name, close, volume: prices=prices.csv")
    if miss:
        from_prices(table, prices, miss)
    orders = [Order(r) for r in table]
    twice = {o.nr for o in orders if sum(p.nr == o.nr for p in orders) > 1} if len({o.nr for o in orders}) < len(orders) else ()
    if twice:
        sys.exit(f"Two orders have the number {sorted(twice)[0]}")
    return orders


def measure(path, prices=None):
    orders = all_orders(path, prices)
    a, b, off, usual = calm_fit(orders)
    write("costs.csv", ("nr", "paid more than decided, percent", "missed, percent", "bill, percent", "all, percent", "usual for this size, percent", "times the usual miss"),
          [(o.nr, "" if o.slip is None else f"{o.slip:.3f}", f"{o.missed:.3f}", f"{o.fee * o.done:.3f}", f"{o.whole:.3f}", f"{a + b * o.x:.3f}", f"{off.get(o.nr, 0) / usual:.1f}") for o in orders])
    odd = sorted((o for o in orders if o.slip is not None), key=lambda o: -off[o.nr])[:ODD]
    write("strange.csv", ("nr", "note"), sorted((o.nr, o.note) for o in odd))                                       # not a word on whether it was dear or cheap


def flat(text):
    return re.sub(r"\s+", " ", text.replace("“", '"').replace("”", '"').replace("’", "'")).strip().lower()


def notes(strange, answers):
    note, bad = {r["nr"]: r["note"] for r in rows(strange)}, []
    for r in rows(answers):
        if r["nr"] not in note:
            bad.append(f"{r['nr']} is not in {strange}")
        elif r["keep"].lower() == "no" and (not r["quote"] or flat(r["quote"]) not in flat(note[r["nr"]])):
            bad.append(f"{r['nr']}: its note does not say {r['quote']!r}. Without words from the note an order stays in" if r["quote"] else f"{r['nr']}: a no needs its words from the note. Without them an order stays in")
    if bad:
        sys.exit("\n".join(bad))


def same(first, second):
    one, two = ({r["nr"]: r["keep"].lower() for r in rows(f)} for f in (first, second))
    bad = [f"order {nr}: keep it, {one[nr]} or {two.get(nr, 'no answer')}?" for nr in one if two.get(nr) != one[nr]]
    if bad:
        sys.exit("\n".join(bad))


def big(path, answers, earns, prices=None):
    orders, earns = all_orders(path, prices), number(earns, "what one trade earns")
    out = {r["nr"] for r in rows(answers) if r["keep"].lower() == "no"}
    keep = [o for o in orders if o.nr not in out]
    a, b, sure_a, sure_b, _ = fit(keep)
    raw = fit(orders)
    filled = [o for o in keep if o.slip is not None]
    middle = lambda xs: sorted(xs)[len(xs) // 2]                             # noqa: E731
    move, size, fee = middle([o.move for o in filled]), middle([o.size for o in filled]), sum(o.fee for o in filled) / len(filled)
    missed = sum(o.missed for o in keep) / len(keep)
    one = lambda k: a + b * move * sqrt(k * size) + fee + missed             # noqa: E731  one order, k times as big as today
    write("price_list.csv", ("percent of the day's volume", "cost of one order, percent"), [(f"{p:g}", f"{a + b * move * sqrt(p / 100) + fee + missed:.3f}") for p in (0.1, 0.25, 0.5, 1, 2, 5, 10)])
    write("how_big.csv", ("times today's size", "in and out, percent", "left of one trade, percent", "made in all, today = 100"),
          [(f"{k:g}", f"{2 * one(k):.3f}", f"{earns - 2 * one(k):.3f}", f"{100 * k * (earns - 2 * one(k)) / abs(earns - 2 * one(1)):.0f}") for k in SIZES])
    room = earns - 2 * (a + fee + missed)
    best, end = (((2 / 3 if x else 1) * room / (2 * b * move)) ** 2 / size if room > 0 and b > 0 else 0 for x in (1, 0))
    write("facts.csv", ("what", "value"), [
        ("orders", len(orders)), ("left out", len(out)), ("not filled, or only in part", sum(o.done < 1 for o in keep)), ("usual size, percent of the day's volume", f"{size * 100:.2f}"), ("usual move in a day, percent", f"{move:.2f}"),
        ("the bill, percent", f"{fee:.3f}"), ("the price ran away while we bought, percent", f"{a + b * move * sqrt(size):.3f}"), ("what we did not get went on without us, percent", f"{missed:.3f}"),
        ("one order, all in all, percent", f"{one(1):.3f}"), ("how sure, percent up or down", f"{2 * sqrt(sure_a ** 2 + (sure_b * move * sqrt(size)) ** 2):.3f}"), ("a", f"{a:.4f}"), ("b", f"{b:.3f}"), ("b, how sure", f"{2 * sure_b:.3f}"),
        ("the same with the odd ones left in, percent", f"{raw[0] + raw[1] * move * sqrt(size) + fee + missed:.3f}"),
        ("one trade earns in the test, percent", f"{earns:g}"), ("left of it, in and out, percent", f"{earns - 2 * one(1):.3f}"), ("the best size, times today", f"{best:.1f}"), ("nothing is left from here on, times today", f"{end:.1f}")])


RUN = {"measure": (measure, 1, 2), "notes": (notes, 2, 2), "same": (same, 2, 2), "big": (big, 3, 4)}
if len(sys.argv) < 2 or sys.argv[1] not in RUN or not RUN[sys.argv[1]][1] <= len(sys.argv) - 2 <= RUN[sys.argv[1]][2]:
    sys.exit(__doc__)
try:
    RUN[sys.argv[1]][0](*sys.argv[2:])
except KeyError as e:
    sys.exit(f"The column {e} is missing. See: python3 orders.py")
