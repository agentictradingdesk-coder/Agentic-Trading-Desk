#!/usr/bin/env python3
"""A made-up store for the screen's tests and drills: the market world's tables, their day table, and a live record.

usage: python3 tools/screen_world.py <store> [--seed N] [--live-at ISO] [--empty-cell]
why: book chapter 49 (Part 7): every step starts
with planted data whose answer is known.
Writes <store>/tables/ (tools/make_world.py, nothing to find, then tools/build_day.py) and <store>/live/: a feed record
for the day of --live-at (default: now) in which, at --live-at, every reading of every coin is on time except four
planted cases: ZEC funding never arrived (NOT_YET), SOL volume is 30 s old (LATE), HYPE price ended with a BREAK mark,
and ETH price has one gap of 125 s in the record (gaps_<day>.csv). The same seed and time always make the same bytes.
--empty-cell also empties one stored cell, SOL's range_pct on 2026-05-14 (a golden route of the Day tab): the hole every
new column must survive, found (book chapter 48) when a change passed the gate on a store with no empty cell.
"""
import os as _os, sys as _sys
_REAL = _os.path.abspath(__file__)
if _os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = _os.path.normpath(_os.path.join(_os.path.dirname(_REAL), _os.readlink(_REAL)))
# tools/<name>, wherever this file sits: its own folder under tools/ (crew, disk, ...) or tools/ itself
_TOOLFILE = (_os.path.join(_os.path.dirname(_os.path.dirname(_REAL)), _os.path.basename(_REAL))
             if _os.path.basename(_os.path.dirname(_REAL)) in ('crew', 'disk', 'data', 'research', 'models', 'trading', 'screens', 'building') else _REAL)
if __name__ == "__main__" and _os.path.dirname(_TOOLFILE) not in _sys.path:
    _sys.path.insert(0, _os.path.dirname(_TOOLFILE))   # sibling tools are imported from tools/
import argparse
import csv
import datetime as dt
import os
import random
import subprocess
import sys

TOOLS = os.path.dirname(_TOOLFILE)
CADENCE = {"price": 2, "volume_usd": 5, "funding_bp": 15}
COINS = ["BTC", "ETH", "SOL", "HYPE", "ZEC"]


def stamp(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def live_record(store, at, seed):
    rnd = random.Random(seed)
    day = at.strftime("%Y-%m-%d")
    os.makedirs(os.path.join(store, "live"), exist_ok=True)
    rows = []
    for coin in COINS:
        base = {"BTC": 900.0, "ETH": 300.0, "SOL": 60.0, "HYPE": 25.0, "ZEC": 40.0}[coin]
        for reading, cad in CADENCE.items():
            if (coin, reading) == ("ZEC", "funding_bp"):
                continue
            newest = at - dt.timedelta(seconds=30 if (coin, reading) == ("SOL", "volume_usd") else 1)
            for k in range(5, -1, -1):
                t = newest - dt.timedelta(seconds=k * cad)
                v = {"price": base * (1 + rnd.gauss(0, 0.001)), "volume_usd": rnd.uniform(2e5, 9e5),
                     "funding_bp": rnd.gauss(0.5, 0.3)}[reading]
                mark = "BREAK" if (coin, reading) == ("HYPE", "price") and k == 0 else ""
                rows.append({"known_at": stamp(t), "coin": coin, "reading": reading, "value": f"{v:.4f}", "mark": mark})
    rows.sort(key=lambda r: (r["known_at"], r["coin"], r["reading"]))
    with open(os.path.join(store, "live", f"feed_{day}.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["known_at", "coin", "reading", "value", "mark"])
        w.writeheader()
        w.writerows(rows)
    g_from = at - dt.timedelta(seconds=400)
    with open(os.path.join(store, "live", f"gaps_{day}.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["coin", "reading", "gap_from", "gap_to", "seconds", "known_at"])
        w.writeheader()
        w.writerow({"coin": "ETH", "reading": "price", "gap_from": stamp(g_from), "gap_to": stamp(g_from + dt.timedelta(seconds=125)),
                    "seconds": "125", "known_at": stamp(g_from + dt.timedelta(seconds=126))})


def empty_cell(path, day, coin, column):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    hit = [r for r in rows if r["day"] == day and r["coin"] == coin]
    if len(hit) != 1:
        sys.exit(f"screen_world: no single row {coin} {day} in {path} to empty")
    hit[0][column] = ""
    with open(path + ".part", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    os.replace(path + ".part", path)


def main():
    ap = argparse.ArgumentParser(usage=__doc__)
    ap.add_argument("store")
    ap.add_argument("--seed", type=int, default=5)
    ap.add_argument("--live-at")
    ap.add_argument("--empty-cell", action="store_true")
    a = ap.parse_args()
    at = dt.datetime.fromisoformat(a.live_at.replace("Z", "+00:00")) if a.live_at else dt.datetime.now(dt.timezone.utc)
    at = at.replace(microsecond=0)
    key = os.path.join(os.path.dirname(os.path.abspath(a.store)), os.path.basename(os.path.abspath(a.store)) + "_world_key.json")
    r = subprocess.run([sys.executable, os.path.join(TOOLS, "make_world.py"), a.store, "--seed", str(a.seed), "--effect", "0", "--key", key],
                       capture_output=True, text=True)
    if r.returncode:
        sys.exit("screen_world: the world was not made: " + r.stderr[-300:])
    r = subprocess.run([sys.executable, os.path.join(TOOLS, "build_day.py"), os.path.join(a.store, "tables")], capture_output=True, text=True)
    if r.returncode:
        sys.exit("screen_world: the day table was not built: " + r.stderr[-300:])
    live_record(a.store, at, a.seed)
    if a.empty_cell:
        empty_cell(os.path.join(a.store, "tables", "day_2026-05.csv"), "2026-05-14", "SOL", "range_pct")
    print(f"screen_world: {a.store} (seed {a.seed}, live at {stamp(at)})")


if __name__ == "__main__":
    main()
