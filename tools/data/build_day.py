#!/usr/bin/env python3
"""Build the day table, the one table the screen reads: one row per coin and day, from the hourly prices.

usage: python3 tools/build_day.py <tables folder> [--month YYYY-MM]
why: book chapter 48
For every prices_YYYY-MM.csv in the folder (or the one month given) it writes day_YYYY-MM.csv beside it, with the columns
day, coin, open, high, low, close, change_pct, range_pct, hours, note, known_at:
  open / close   the price at the first and the last hour of the day that are present
  high           the highest hourly price; low the lowest hourly low
  change_pct     (close / open - 1) x 100; range_pct (high - low) / open x 100, both rounded to 4 decimals
  hours          the hours of the day present in the prices (24 when the day is complete): never filled
  note           empty; a notice copied from outside (book chapter 21) is text, never an order
  known_at       when the row could be known: the end of the day plus five minutes, UTC
A day with no hour present has no row. The screen computes nothing (docs/DATA_DICTIONARY.tsv): every number it shows is
a cell of this table, so a number that is not here cannot be on the screen.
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
import csv
import datetime as dt
import glob
import os
import sys

COLUMNS = ["day", "coin", "open", "high", "low", "close", "change_pct", "range_pct", "hours", "note", "known_at"]


def build(prices_path):
    rows = {}
    with open(prices_path, newline="") as f:
        for r in csv.DictReader(f):
            day = r["time"][:10]
            rows.setdefault((day, r["coin"]), []).append((r["time"], float(r["price"]), float(r["low"] or r["price"])))
    out = []
    for (day, coin), hrs in sorted(rows.items()):
        hrs.sort()
        o, c = hrs[0][1], hrs[-1][1]
        hi, lo = max(h[1] for h in hrs), min(h[2] for h in hrs)
        known = (dt.datetime.fromisoformat(day) + dt.timedelta(days=1, minutes=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
        out.append({"day": day, "coin": coin, "open": f"{o:.4f}", "high": f"{hi:.4f}", "low": f"{lo:.4f}", "close": f"{c:.4f}",
                    "change_pct": f"{(c / o - 1) * 100:.4f}", "range_pct": f"{(hi - lo) / o * 100:.4f}",
                    "hours": str(len({h[0][11:13] for h in hrs})), "note": "", "known_at": known})
    return out


def main(argv):
    if not argv or argv[0].startswith("-"):
        sys.exit(__doc__)
    folder = argv[0]
    month = argv[argv.index("--month") + 1] if "--month" in argv else None
    pattern = f"prices_{month}.csv" if month else "prices_*.csv"
    files = sorted(glob.glob(os.path.join(folder, pattern)))
    if not files:
        sys.exit(f"build_day: no {pattern} in {folder}")
    for p in files:
        out = os.path.join(folder, "day_" + os.path.basename(p)[len("prices_"):])
        rows = build(p)
        tmp = out + ".part"
        with open(tmp, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=COLUMNS)
            w.writeheader()
            w.writerows(rows)
        os.replace(tmp, out)
        print(f"build_day: {os.path.basename(out)} {len(rows)} rows")


if __name__ == "__main__":
    main(sys.argv[1:])
