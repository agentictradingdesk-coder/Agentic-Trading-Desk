#!/usr/bin/env python3
"""The live helper: reads the feed's record and writes the snapshot the Live tab prints, once a second.

usage: python3 screen/live_helper.py --lab <lab> --data <data folder> --state <state folder> [--once]
why: ~/volat_lab/ONE_PLACE/plans/PLAN_BOOK_PART5_WHAT_PEOPLE_SEE_PRO_PRACTICE_20261203.md (Part 5, chapter 3)
Reads <data>/live/feed_YYYY-MM-DD.csv (known_at, coin, reading, value, mark), keeps the newest row of each coin and
reading, and writes <state>/snapshot.csv (one row per coin: each reading's value, its known_at and its mark) and
<state>/helper.json (its pid and when it wrote). It copies; it fills nothing and averages nothing. When it stops, the
snapshot stops changing, and the screen says so (the health line) instead of showing old numbers as fresh.
"""
import argparse
import csv
import datetime as dt
import glob
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from readers import READINGS  # noqa: E402


def newest(data):
    files = sorted(glob.glob(os.path.join(data, "live", "feed_*.csv")))[-2:]
    latest = {}
    for p in files:
        with open(p, newline="") as f:
            for r in csv.DictReader(f):
                k = (r["coin"], r["reading"])
                if k not in latest or r["known_at"] >= latest[k]["known_at"]:
                    latest[k] = r
    return latest


def write(state, latest):
    coins = sorted({c for c, _ in latest})
    cols = ["coin"] + [x for rd in READINGS for x in (rd, rd + "_known_at", rd + "_mark")]
    tmp = os.path.join(state, "snapshot.csv.part")
    with open(tmp, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for c in coins:
            row = {"coin": c}
            for rd in READINGS:
                r = latest.get((c, rd))
                if r:
                    row.update({rd: r["value"], rd + "_known_at": r["known_at"], rd + "_mark": r.get("mark", "")})
            w.writerow(row)
    os.replace(tmp, os.path.join(state, "snapshot.csv"))
    tmpj = os.path.join(state, "helper.json.part")
    with open(tmpj, "w") as f:
        json.dump({"pid": os.getpid(), "written_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}, f)
    os.replace(tmpj, os.path.join(state, "helper.json"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lab", required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--state", required=True)
    ap.add_argument("--once", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.state, exist_ok=True)
    while True:
        write(a.state, newest(a.data))
        if a.once:
            break
        time.sleep(1)


if __name__ == "__main__":
    main()
