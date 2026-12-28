#!/usr/bin/env python3
"""The program of check-prices.

  python3 prices.py look  prices.csv [--jump 6 --same 5 --history 60 --days 1]     writes strange.csv and summary.csv
  python3 prices.py clean prices.csv strange.csv reasons.csv                        writes clean_prices.csv and note.md

Strange is measured by each name's own past. A move of 5 percent is a normal day for one share and an earthquake for another.
"""
import argparse
import csv
import sys
from statistics import median

NAMES = {"date": ("date", "day", "time"), "name": ("name", "ticker", "symbol", "isin", "coin"), "close": ("close", "price", "last", "adj close"),
         "open": ("open",), "high": ("high",), "low": ("low",), "volume": ("volume", "vol", "turnover"), "split": ("split", "splits", "stock splits", "split factor")}
ROUND = (2, 3, 4, 5, 10, 20, 100)                                            # a split, a point in the wrong place, or pence instead of pounds


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        head = fh.readline()
        cut = max(",;\t|", key=head.count)
        fh.seek(0)
        rows = list(csv.DictReader(fh, delimiter=cut))
        low = {c.strip().lower(): c for c in next(csv.reader([head.strip()], delimiter=cut))}
    col = {k: next((low[n] for n in names if n in low), None) for k, names in NAMES.items()}
    miss = [k for k in ("date", "name", "close") if not col[k]]
    if miss:
        sys.exit(f"The file has no column for {', '.join(miss)}. It has: {', '.join(low)}")
    return rows, col


def number(text):
    try:
        return float((text or "").replace(",", ""))
    except ValueError:
        return None


def look(a):
    rows, col = read(a.prices)
    get = lambda r, k: number(r[col[k]]) if col[k] else None                   # noqa: E731
    all_days = sorted({r[col["date"]][:10] for r in rows})
    if not all_days:
        sys.exit("The file has no rows.")
    days = set(all_days if a.days == 0 else all_days[-a.days:])
    by_name, strange = {}, []
    for r in rows:
        by_name.setdefault(r[col["name"]], []).append(r)
    for name, mine in sorted(by_name.items()):
        mine.sort(key=lambda r: r[col["date"]])
        there = {}
        for r in mine:
            there.setdefault(r[col["date"]], []).append(r)
        for d in sorted(days):
            k = all_days.index(d)
            if d not in {x[:10] for x in there} and k and any(x[:10] == all_days[k - 1] for x in there):
                strange.append((d, name, "missing", "no price", f"last price on {all_days[k - 1]}"))
        last, moves, run = None, [], 1
        for d, same in there.items():
            r, new = same[0], d[:10] in days
            if len(same) > 1 and new:
                strange.append((d, name, "there twice", " and ".join(x[col["close"]] for x in same), "one row for each day"))
            c, h, lo, o, v = (get(r, k) for k in ("close", "high", "low", "open", "volume"))
            if c is None or c <= 0:
                if new:
                    strange.append((d, name, "not a price", r[col["close"]] or "empty", f"about {last:g}" if last else "a number above 0"))
                continue
            if new and h is not None and lo is not None and (h < lo or not lo * 0.9999 <= c <= h * 1.0001):
                strange.append((d, name, "outside of its day", f"close {c:g}", f"low {lo:g} to high {h:g}"))
            past = [abs(m) for m in moves[-a.history:]]
            if last:
                last /= get(r, "split") or 1                                    # two new ones for an old one: half the price is no fall
                move = c / last - 1
                usual = median(past) if len(past) >= 20 else None
                if new and usual is not None and abs(move) > a.jump * max(usual, 0.0005):
                    hint = next((w for n in ROUND for x, w in ((c / last / n, f", about {n} times the price before"), (c / last * n, f", about 1/{n} of the price before")) if abs(x - 1) < 0.04), "")
                    strange.append((d, name, "a jump", f"{move * 100:+.1f}%{hint}", f"{usual * 100:.1f}% a day"))
                moves.append(move)
                run = run + 1 if c == last else 1
                if new and run == a.same or (new and run > a.same and d[:10] == max(days)):
                    strange.append((d, name, "does not move", f"{c:g} on {run} days in a row", f"{usual * 100:.1f}% a day" if usual else "it moves"))
            if new and v == 0 and any((get(x, "volume") or 0) > 0 for x in mine):
                strange.append((d, name, "nobody traded", "volume 0", f"{median([get(x, 'volume') or 0 for x in mine]):,.0f}"))
            last = c
    write("strange.csv", ("nr", "date", "name", "what", "seen", "usual"), [(n, *s) for n, s in enumerate(sorted(strange), 1)])
    write("summary.csv", ("what", "value"), [("names", len(by_name)), ("rows", len(rows)), ("first day", all_days[0]), ("last day", all_days[-1]),
                                             ("days looked at", len(days)), ("strange", len(strange))])
    print(f"{len(by_name)} names, {len(strange)} strange things on {len(days)} day{'s' * (len(days) > 1)}")


def clean(a):
    rows, col = read(a.prices)
    with open(a.strange, encoding="utf-8", newline="") as fh:
        strange = {r["nr"]: r for r in csv.DictReader(fh)}
    with open(a.reasons, encoding="utf-8-sig", newline="") as fh:
        reasons = {r["nr"].strip(): r for r in csv.DictReader(fh)}
    out = {(s["date"], s["name"]) for nr, s in strange.items() if reasons[nr]["use"].strip().lower() == "no" and s["what"] not in ("missing", "there twice")}
    once, keep = set(), []
    for r in rows:
        key = (r[col["date"]], r[col["name"]])
        if key not in out and key not in once:
            keep.append(r)
        once.add(key)
    write("clean_prices.csv", list(rows[0]), [list(r.values()) for r in keep])
    last = max(r[col["date"]] for r in rows)[:10]
    lines = [f"# The prices of {last}", "", f"{len(rows)} rows came in, {len(keep)} can be used."]
    for title, use in (("Strange, and real", "yes"), ("Left out, or missing", "no")):
        mine = [(s, reasons[nr]) for nr, s in strange.items() if reasons[nr]["use"].strip().lower() == use]
        if mine:
            lines += ["", f"## {title}", ""] + [f"- **{s['name']}**, {s['what']} ({s['seen']}): {r['why'].strip()}" + (f" [source]({r['source'].strip()})" if (r.get("source") or "").strip() else "") for s, r in mine]
    with open("note.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print(lines[2])


def write(path, head, rows):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sub = p.add_subparsers(required=True)
q = sub.add_parser("look")
q.add_argument("prices")
q.add_argument("--jump", type=float, default=6)
q.add_argument("--same", type=int, default=5)
q.add_argument("--history", type=int, default=60)
q.add_argument("--days", type=int, default=1)
q.set_defaults(do=look)
q = sub.add_parser("clean")
q.add_argument("prices")
q.add_argument("strange")
q.add_argument("reasons")
q.set_defaults(do=clean)
a = p.parse_args()
a.do(a)
