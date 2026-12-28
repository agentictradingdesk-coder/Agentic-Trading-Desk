#!/usr/bin/env python3
"""Which readings can be built from the data you hold, and why not the rest.

usage: python3 can_build.py <NEEDS.tsv> <day files> <day YYYYMMDD> [--out <file.tsv>]
why: book chapter 33
Reads the list of needs (one line per program that makes readings: what it reads, which other program must have run first, how many days
before the day it looks back) and the day files, with their receipt: UNION_<day>_<day>.tsv for a whole day, PART_DAY_<day>.json for a part.
Says for every program CAN BUILD, or NOT YET with every reason, or UNKNOWN when nobody has written down what it needs. Never a guess.
A program that needs another one first is NOT YET as long as that one is.
"""
import csv
import datetime as dt
import json
import os
import re
import sys

KINDS = {"trades": "binance-futures/trades_", "liquidations": "binance-futures/liquidations_", "book_ticker": "binance-futures/book_ticker_",
         "quotes": "binance-futures/quotes_", "book_snapshot_25": "binance-futures/book_snapshot_25_",
         "derivative_ticker": "binance-futures/derivative_ticker_", "hyperliquid derivative_ticker": "hyperliquid/derivative_ticker_"}


def names(folder):
    return sorted(os.listdir(folder)) if os.path.isdir(folder) else []


def held(root):
    """({day: the kinds of files that are there}, {day: 'whole' or 'only a part of it, ...'})"""
    kinds, days = {}, {}
    for kind, start in KINDS.items():
        folder, first = os.path.split(start)
        for name in names(os.path.join(root, folder)):
            m = re.fullmatch(re.escape(first) + r".+_(\d{4})-(\d\d)-(\d\d)\.csv\.gz", name)
            if m:
                kinds.setdefault("".join(m.groups()), set()).add(kind)
    for name in names(root):
        whole, part = re.fullmatch(r"UNION_(\d{8})_\1\.tsv", name), re.fullmatch(r"PART_DAY_(\d{8})\.json", name)
        if whole:
            days[whole.group(1)] = "whole"
        elif part and part.group(1) not in days:
            with open(os.path.join(root, name)) as f:
                days[part.group(1)] = "only there until %02d:00" % json.load(f)["cut_hour"]
    return kinds, days


def words(cell):
    return [x.strip() for x in (cell or "").split(",") if x.strip() not in ("", "-")]


def judge(rows, root, day):
    """[(row, status, [reasons])], in the order of the list: a program stands after the ones it needs"""
    kinds, days = held(root)
    have, state = kinds.get(day, set()), days.get(day, "not there")
    first, before = dt.datetime.strptime(day, "%Y%m%d"), 0
    while days.get((first - dt.timedelta(days=before + 1)).strftime("%Y%m%d")) == "whole":
        before += 1
    out, status = [], {}
    for r in rows:
        if r["reads"] == "?":
            out.append((r, "UNKNOWN", ["nobody has written down what it needs"]))
            status[r["producer"]] = "UNKNOWN"
            continue
        why = []
        if r["needs_whole_day"] == "yes" and state != "whole":
            why.append(f"needs the whole day; {day} is {state}")
        for kind in words(r["reads"]):
            if kind not in KINDS:
                why.append(f"needs {kind}, which nobody records")
            elif kind not in have:
                why.append(f"needs {kind}, which is not in the day files of {day}")
        why += [f"needs {p} first" for p in words(r["needs_first"]) if status.get(p) != "CAN BUILD"]
        if int(r["days_before"]) > before:
            why.append(f"needs {r['days_before']} day{'s' if int(r['days_before']) > 1 else ''} before it; {before} there")
        status[r["producer"]] = "NOT YET" if why else "CAN BUILD"
        out.append((r, status[r["producer"]], why))
    return out, state, have, before


def main(argv):
    out = argv[argv.index("--out") + 1] if "--out" in argv else None
    argv = argv[:argv.index("--out")] if "--out" in argv else argv
    if len(argv) != 3:
        sys.exit(__doc__)
    with open(argv[0], newline="") as f:
        rows = list(csv.DictReader((line for line in f if not line.startswith("#")), delimiter="\t"))
    judged, state, have, before = judge(rows, argv[1], argv[2])
    print(f"{argv[2]} is {state}; kinds of files: {', '.join(sorted(have)) or 'none'}; whole days before it: {before}")
    for r, status, why in judged:
        print(f"  {status:<9}  {r['producer']:<14} {r['readings']:>3} readings  {'; '.join(why)}".rstrip())
    total = {s: [r for r, x, _ in judged if x == s] for s in ("CAN BUILD", "NOT YET", "UNKNOWN")}
    print("; ".join(f"{s}: {len(rs)} programs, {sum(int(r['readings']) for r in rs)} readings" for s, rs in total.items()))
    if out:
        with open(out, "w", newline="") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(["producer", "readings", "status", "why"])
            w.writerows([r["producer"], r["readings"], status, "; ".join(why) or "-"] for r, status, why in judged)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
