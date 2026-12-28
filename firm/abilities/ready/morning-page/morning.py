#!/usr/bin/env python3
"""The program of morning-page.

  python3 morning.py count book.csv prices.csv [--top 3 --history 60]             writes facts.csv and moves.csv
  python3 morning.py fits  why.csv news.csv facts.csv                             is each reason about that name, and from before the end of the day?
  python3 morning.py page  page.md moves.csv facts.csv why.csv news.csv           writes morning.md: the text, the table, the sources
"""
import argparse
import csv
import sys
from statistics import median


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


def count(a):
    book = {r["name"]: float(r["weight"]) for r in rows(a.book)}
    close = {}
    for r in rows(a.prices):
        close.setdefault(r["name"], {})[r["date"]] = float(r["close"])
    days = sorted({d for c in close.values() for d in c})
    day, before = days[-1], days[-2]
    miss = [n for n in book if day not in close.get(n, {}) or before not in close[n]]
    if miss:
        sys.exit(f"No price of {day} and the day before for: {', '.join(miss)}")
    out, facts = [], [("day", "", day)]
    for name, weight in book.items():
        c = [close[name][d] for d in sorted(close[name])]
        moves = [(y / x - 1) * 100 for x, y in zip(c, c[1:])]
        now = moves[-1]
        usual = median(abs(m) for m in moves[-1 - a.history:-1])
        week = (c[-1] / c[-6] - 1) * 100 if len(c) > 5 else None
        brought = weight * now / (100 + now)                                    # the weight is of today, the money was made on yesterday's
        out.append((name, "up" if now > 0 else "down" if now < 0 else "flat", now, usual, brought))
        facts += [("percent of the book", name, f"{weight:g}%"), ("moved", name, f"{now:+.1f}%"), ("a usual day", name, f"{usual:.1f}%"),
                  ("times a usual day", name, f"{abs(now) / usual:.1f}" if usual else "-"), ("brought the book", name, f"{brought:+.2f}%")]
        facts += [("in five days", name, f"{week:+.1f}%")] if week is not None else []
    facts[1:1] = [("the whole book", "", f"{sum(o[4] for o in out):+.2f}%"), ("names that rose", "", sum(o[2] > 0 for o in out)), ("names that fell", "", sum(o[2] < 0 for o in out)),
                  ("names in the book", "", len(out))]
    write("facts.csv", ("what", "name", "value"), facts)
    big = sorted((o for o in out if o[1] != "flat"), key=lambda o: -abs(o[4]))[:a.top]
    odd = [o for o in out if o not in big and o[3] and abs(o[2]) > 4 * o[3]]    # small in the book, but not a usual day
    write("moves.csv", ("name", "direction", "percent", "usual", "brought"), [(n, d, f"{m:+.1f}%", f"{u:.1f}%", f"{b:+.2f}%") for n, d, m, u, b in big + odd])


def fits(a):
    news, day, bad = {r["nr"]: r for r in rows(a.news)}, next(r["value"] for r in rows(a.facts) if r["what"] == "day"), []
    book = {r["name"].lower() for r in rows(a.facts) if r["name"]}
    for r in rows(a.why):
        if r["nr"].lower() == "none":
            continue
        n = news[r["nr"]]
        if n["name"].lower() != r["name"].lower() and n["name"].lower() in book:
            bad.append(f"{r['name']}: news {r['nr']} is about {n['name']}")
        if n["date"][:10] > day:
            bad.append(f"{r['name']}: news {r['nr']} is from {n['date'][:10]}, after the move")
    print("\n".join(bad))
    sys.exit(1 if bad else 0)


def page(a):
    facts, news = rows(a.facts), {r["nr"]: r for r in rows(a.news)}
    day = next(r["value"] for r in facts if r["what"] == "day")
    with open(a.page, encoding="utf-8-sig") as fh:
        text = fh.read().strip()
    names = list(dict.fromkeys(r["name"] for r in facts if r["name"]))
    get = {(r["what"], r["name"]): r["value"] for r in facts}
    heads = ("percent of the book", "moved", "a usual day", "brought the book")
    lines = [f"# {day}", "", text, "", "| name | " + " | ".join(heads) + " |", "|---|" + "---:|" * len(heads)]
    lines += [f"| {n} | " + " | ".join(get[h, n] for h in heads) + " |" for n in names]
    lines += ["", "Where it stands:", ""]
    for r in rows(a.why):
        n = news.get(r["nr"])
        lines.append(f"- {r['name']}: " + (f"[{n['headline']}]({n['source']})" if n else "no news explains it"))
    with open("morning.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sub = p.add_subparsers(required=True)
for do, files in ((count, ("book", "prices")), (fits, ("why", "news", "facts")), (page, ("page", "moves", "facts", "why", "news"))):
    q = sub.add_parser(do.__name__)
    for f in files:
        q.add_argument(f)
    if do is count:
        q.add_argument("--top", type=int, default=3)
        q.add_argument("--history", type=int, default=60)
    q.set_defaults(do=do)
a = p.parse_args()
a.do(a)
