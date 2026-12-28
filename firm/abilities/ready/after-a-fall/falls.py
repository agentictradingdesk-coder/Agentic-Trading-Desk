#!/usr/bin/env python3
"""The program of after-a-fall. It finds every big fall, keeps what came next to itself until the reasons are written down, and then says what each reason was worth.

  python3 falls.py find  prices.csv news.csv names.csv 10           every fall of 10 percent or more against the others. Writes falls.csv, with what was known that evening
  python3 falls.py fits  falls.csv reasons.csv                      does each reason stand in the news of that day? Did the whole industry really fall?
  python3 falls.py same  reasons.csv second.csv                     do two readers say the same?
  python3 falls.py after prices.csv falls.csv reasons.csv 10 0.3    what came in the next 10 days, for each reason. Writes what_next.csv, path.csv and facts.csv. 0.3: buying and selling costs so much, in percent

prices.csv: date, name, close. names.csv: name, industry. news.csv: date, name, text. For news about a whole industry, name is the industry.
"""
import csv
import re
import sys
from collections import defaultdict
from math import sqrt

WHY = ("own numbers", "other own news", "whole industry", "nothing known")
SURE = 2.5                                                                   # there are four reasons and two directions, so by luck one of them looks good soon. Hence not 2
OPEN, LEARN = 3, 2 / 3                                                       # what is this far away from its usual price in one day is a wrong price and no fall; the last third of the days is only looked at once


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


def middle(xs):
    s, n = sorted(xs), len(xs)
    return (s[n // 2] + s[(n - 1) // 2]) / 2


def load(prices):
    """(the days, {name: {number of the day: close}}, [what the one in the middle did that day])"""
    close = defaultdict(dict)
    for r in rows(prices):
        close[r["name"]][r["date"]] = float(r["close"])
    days = sorted({d for c in close.values() for d in c})
    at = {d: t for t, d in enumerate(days)}
    close = {n: {at[d]: p for d, p in c.items()} for n, c in close.items()}
    usual = [0.0] + [middle([c[t] / c[t - 1] - 1 for c in close.values() if t in c and t - 1 in c] or [0.0]) for t in range(1, len(days))]
    return days, close, usual


def find(prices, news, names, fall):
    days, close, usual = load(prices)
    industry, fall, told = {r["name"]: r["industry"] for r in rows(names)}, float(fall.replace("%", "")), defaultdict(list)
    for r in rows(news):
        told[r["name"], r["date"]].append(r["text"])
    out = []
    for t in range(1, len(days)):
        move = {n: (c[t] / c[t - 1] - 1 - usual[t]) * 100 for n, c in close.items() if t in c and t - 1 in c}
        for n, m in sorted(move.items()):
            if m > -fall or close[n][t] * OPEN < close[n][t - 1]:
                continue
            peers = [x for k, x in move.items() if k != n and industry.get(k) == industry.get(n)]
            texts = [x for d in (days[t - 1], days[t]) for who in (n, industry.get(n, "")) for x in told[who, d]]
            out.append((days[t], n, industry.get(n, ""), f"{m:.1f}", f"{middle(peers):.1f}" if peers else "", " | ".join(texts)))
    if len(out) < 10:
        sys.exit(f"Only {len(out)} falls of {fall:g} percent. Take a smaller fall, more names or more years.")
    write("falls.csv", ("nr", "date", "name", "industry", "fell", "others in it", "news"), [(k, *r) for k, r in enumerate(out, 1)])
    print(f"{len(out)} falls on {len({r[0] for r in out})} days")


def flat(text):
    return re.sub(r"\s+", " ", text.replace("“", '"').replace("”", '"').replace("’", "'")).strip().lower()


def fits(falls, reasons):
    fell, bad = {r["nr"]: r for r in rows(falls)}, []
    for r in rows(reasons):
        f = fell.get(r["nr"])
        if f is None:
            bad.append(f"{r['nr']} is not in {falls}")
        elif r["why"] == "nothing known":
            continue
        elif not r["quote"] or flat(r["quote"]) not in flat(f["news"]):
            bad.append(f"{r['nr']} ({f['name']}): the news of that day do not say {r['quote']!r}" if r["quote"] else f"{r['nr']} ({f['name']}): {r['why']} needs its words from the news. Without them it is: nothing known")
        elif r["why"] == "whole industry" and (not f["others in it"] or float(f["others in it"]) > float(f["fell"]) / 3):
            bad.append(f"{r['nr']} ({f['name']}): it was not the whole industry. {f['name']} fell {f['fell']}%, and the others in {f['industry']} {f['others in it']}%")
    if bad:
        sys.exit("\n".join(bad))


def same(first, second):
    one, two = ({r["nr"]: r["why"] for r in rows(f)} for f in (first, second))
    bad = [f"fall {nr}: {one[nr]} or {two.get(nr, 'no answer')}?" for nr in one if two.get(nr) != one[nr]]
    if bad:
        sys.exit("\n".join(bad))


def mean(by_day):
    """the average and how sure it is. Ten names that fell on one day are one thing that happened, not ten"""
    xs = [sum(v) / len(v) for v in by_day.values()]
    n = len(xs)
    m = sum(xs) / n if n else 0.0
    return m, sqrt(sum((x - m) ** 2 for x in xs) / (n - 1) / n) if n > 2 else float("inf"), n


def after(prices, falls, reasons, later, cost):
    days, close, usual = load(prices)
    at, why, later, cost = {d: t for t, d in enumerate(days)}, {r["nr"]: r["why"] for r in rows(reasons)}, int(later), float(cost.replace("%", ""))
    got, open_, gone = defaultdict(list), 0, 0                               # {(why, day of the fall): [what each of them did in the days after, against the others]}
    for f in rows(falls):
        t, c = at[f["date"]], close[f["name"]]
        if t + later >= len(days):
            open_ += 1                                                       # it is too new, nobody knows yet
            continue
        path, last, others = [], c[t], 1.0
        for k in range(1, later + 1):
            last, others = c.get(t + k, last), others * (1 + usual[t + k])
            path.append((last / c[t] / others - 1) * 100)
        lost = max(c) < t + later                                            # it is not traded any more: bought by somebody, or worth nothing. The prices do not say which
        gone += lost
        got[why[f["nr"]], t].append(path + [-100.0 if lost else path[-1]])   # the last one: what if it was worth nothing?
    ends = sorted({t for _, t in got})
    if len(ends) < 6:
        sys.exit("There are too few days with a fall to say anything.")
    cut = ends[int(len(ends) * LEARN)]
    steep = sum(t in c and c[t] * OPEN < c[t - 1] for c in close.values() for t in list(c) if t - 1 in c)
    out, paths, facts = [], [], [("falls", sum(len(v) for v in got.values())), ("too new to know", open_), ("fell by more than two thirds in a day and does not count, because a split looks the same", steep),
                                 ("not traded any more soon afterwards, counted with the last price", gone), ("the last third begins on", days[cut])]
    if all(max(c) == len(days) - 1 for c in close.values()):
        facts.append(("careful", "no name ever disappears from your prices. Are those missing that went bankrupt? Then every fall looks better than it was"))
    for w in (*WHY, "all together"):
        mine = {t: v for (r, t), v in got.items() if r == w} if w != "all together" else {t: [p for (r, u), v in got.items() if u == t for p in v] for t in ends}
        (a, sa, na), (b, sb, nb), (a0, sa0, _), (b0, sb0, _) = (mean({t: [p[end] for p in v] for t, v in mine.items() if (t < cut) == first}) for end in (-2, -1) for first in (True, False))
        up, down = a - SURE * sa > cost and b - 1.65 * sb > 0 and b > cost, a + SURE * sa < 0 and b + 1.65 * sb < 0
        up &= a0 - SURE * sa0 > cost and b0 - 1.65 * sb0 > 0 and b0 > cost   # it has to be true as well if everything that disappeared was worth nothing
        says = "comes back" if up else "falls on" if down else "nobody can tell"
        n, back = sum(len(v) for v in mine.values()), sum(p[-2] > cost for v in mine.values() for p in v)
        whole = [mean({t: [p[k] for p in v] for t, v in mine.items()}) for k in range(later)]      # the table shows all of the days. What it says about them has to hold in both parts
        paths.append((w, *(f"{m:.2f}" for m, _, _ in whole)))
        out.append((w, n, f"{100 * back / n:.0f}" if n else "", f"{whole[-1][0]:.2f}", f"{2 * whole[-1][1]:.2f}", f"{b:.2f}" if nb else "", f"{2 * sb:.2f}" if nb > 2 else "", says))
    write("what_next.csv", ("why", "falls", "came back, percent of them", "next days, percent", "up or down", "last third, percent", "up or down there", "so it"), out)
    write("path.csv", ("why", *range(1, later + 1)), paths)
    write("facts.csv", ("what", "value"), facts + [(f"{w}: {k}", v) for w, n, back, a, sa, b, sb, says in out for k, v in (("falls", n), ("next days, percent", a), ("up or down", sa), ("last third, percent", b), ("so it", says))])


RUN = {"find": (find, 4), "fits": (fits, 2), "same": (same, 2), "after": (after, 5)}
if len(sys.argv) < 2 or sys.argv[1] not in RUN or len(sys.argv) != RUN[sys.argv[1]][1] + 2:
    sys.exit(__doc__)
try:
    RUN[sys.argv[1]][0](*sys.argv[2:])
except KeyError as e:
    sys.exit(f"The column {e} is missing. See: python3 falls.py")
except ValueError as e:
    sys.exit(f"There is something that is not a number: {e}")
