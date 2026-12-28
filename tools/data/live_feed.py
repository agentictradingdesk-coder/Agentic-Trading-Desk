#!/usr/bin/env python3
"""A made-up live feed for the screen's drills: each coin's readings written at their own cadence, as they would arrive.

usage: python3 tools/live_feed.py --lab <lab> --data <data folder> [--control <json file>] [--seed N] [--seconds S]
                                  [--sim-start <UTC time>]
why: book chapter 49
Appends to <data>/live/feed_<day>.csv (known_at, coin, reading, value, mark) one row per reading each time its cadence
comes round (team.toml [screen.freshness] cadence_s), with known_at the second it is written. Every coin of team.toml
[question] subjects, every reading of the freshness list. Made-up values (a small random walk, each step at least one
unit of what the screen shows, so a value shown points to its row); no market data.
--control names a JSON file read four times a second: {"paused": ["*"]} pauses everything, {"paused": ["SOL volume_usd"]}
one reading. A reading that comes back after more than its max_age_s without a row, whether paused, stopped or
restarted (the newest row of each reading is read from the day's file at start), writes one row to
<data>/live/gaps_<day>.csv: coin, reading, gap_from, gap_to, seconds, known_at. A gap is recorded, never filled: no row is
ever written for a second that has passed. --seconds stops after S seconds (default: never).
--sim-start runs on a simulated clock for tests: time starts at the given UTC second and moves a quarter of a second per
step without waiting, so the rows and gaps written are the same on any machine, however slow (--seconds then counts
simulated seconds).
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
import json
import os
import random
import sys
import time
import tomllib

GAP_COLS = ["coin", "reading", "gap_from", "gap_to", "seconds", "known_at"]
FEED_COLS = ["known_at", "coin", "reading", "value", "mark"]
BASE = {"price": 100.0, "volume_usd": 2_000_000.0, "funding_bp": 1.0}


def stamp(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def parse(s):
    return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)


def append(path, cols, row):
    new = not os.path.isfile(path)
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        if new:
            w.writeheader()
        w.writerow(row)
        f.flush()
        os.fsync(f.fileno())


def last_rows(path):
    """the newest row of each reading in the day's file: {(coin, reading): (known_at, value)}"""
    out = {}
    if os.path.isfile(path):
        with open(path, newline="") as f:
            for r in csv.DictReader(f):
                out[(r["coin"], r["reading"])] = (r["known_at"], float(r["value"]))
    return out


def paused(control):
    if not control or not os.path.isfile(control):
        return set()
    try:
        with open(control) as f:
            return set(json.load(f).get("paused", []))
    except (OSError, ValueError):
        return set()


def main():
    ap = argparse.ArgumentParser(usage=__doc__)
    ap.add_argument("--lab", required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--control")
    ap.add_argument("--seed", type=int, default=5)
    ap.add_argument("--seconds", type=float)
    ap.add_argument("--sim-start", help="a simulated clock from this UTC second, a quarter of a second a step, no waiting")
    a = ap.parse_args()
    sim = parse(a.sim_start) if a.sim_start else None
    with open(os.path.join(a.lab, "team.toml"), "rb") as f:
        t = tomllib.load(f)
    coins, fresh = t["question"]["subjects"], t["screen"]["freshness"]
    live = os.path.join(a.data, "live")
    os.makedirs(live, exist_ok=True)
    rnd = random.Random(a.seed)
    value = {(c, r): BASE[r] * (1 + 0.1 * i) for i, c in enumerate(coins) for r in fresh}
    start, elapsed = time.time(), 0.0
    last = {}
    day_seen = None
    while a.seconds is None or (elapsed if sim else time.time() - start) < a.seconds:
        now = (sim + dt.timedelta(seconds=elapsed) if sim else dt.datetime.now(dt.timezone.utc)).replace(microsecond=0)
        day = now.strftime("%Y-%m-%d")
        feed, gaps = os.path.join(live, f"feed_{day}.csv"), os.path.join(live, f"gaps_{day}.csv")
        if day != day_seen:
            for k, (t, v) in last_rows(feed).items():
                last[k] = parse(t)
                if k in value:
                    value[k] = v          # a restart goes on from the last value written, so a value never repeats
            day_seen = day
        stop = paused(a.control)
        for c in coins:
            for r, f_ in fresh.items():
                k = (c, r)
                if "*" in stop or f"{c} {r}" in stop:
                    continue
                prev = last.get(k)
                if prev is not None and (now - prev).total_seconds() < f_["cadence_s"]:
                    continue
                if prev is not None and (now - prev).total_seconds() > f_["max_age_s"]:
                    append(gaps, GAP_COLS, {"coin": c, "reading": r, "gap_from": stamp(prev), "gap_to": stamp(now),
                                            "seconds": int((now - prev).total_seconds()), "known_at": stamp(now)})
                step = max(abs(rnd.gauss(0, 0.001)), 0.0002) * BASE[r] * rnd.choice((-1, 1))
                step = step if r != "funding_bp" else rnd.choice((-1, 1)) * (0.01 + abs(rnd.gauss(0, 0.02)))
                value[k] = value[k] + step if value[k] + step >= 0.01 else value[k] + abs(step)   # never below 0.01, never standing still
                append(feed, FEED_COLS, {"known_at": stamp(now), "coin": c, "reading": r,
                                         "value": f"{value[k]:.4f}", "mark": ""})
                last[k] = now
        if sim:
            elapsed += 0.25
        else:
            time.sleep(0.25)
    return 0


if __name__ == "__main__":
    sys.exit(main())
