#!/usr/bin/env python3
"""Find readings that are too good to be true: a column that tells the next hour too well was probably made from it.

usage: python3 tools/check_readings.py [--tables <folder>] [--line L]
why: book chapter 38
A lab like this one learned it the hard way: a result that "predicts direction" must first beat a planted look-ahead, so
suspect a fault before an edge. A leak in the data, a column stamped with one time but made from a later one, passes
every check on a program and every statistical correction for luck, because it is in the working months and the
held-back months alike. What gives it away is its size. For every yes/no reading of the readings tables (market) this
program measures, over every hour of the working months, how much more often the price is higher one hour later when the
reading says yes than when it says no, in percentage points, and sets it beside a planted look-ahead: a column made from
the next hour with a 30 percent error. "One hour later" is the price stamped exactly one hour later: an hour whose next
hour is missing from the table is skipped, never paired with a later row, and the skipped hours are counted. Any reading
whose gap is more than the line either way (default 5 points, far beyond any honest reading's) is flagged: find out when
that column is really known (book chapter 32) before anything uses it. Exit 1 when a reading is flagged.
2026-12-03 (review of book Part 5, L-5.3): before this date an hour was paired with the next stored row, however far away,
and the line was described as "above" though it was applied either way.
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
import glob
import os
import random
import sys

sys.path.insert(0, os.path.dirname(_TOOLFILE))
import measures  # noqa: E402
import team  # noqa: E402

LAB = os.path.realpath(team.ROOT)


def rows_of(folder, prefix):
    out = []
    for f in sorted(glob.glob(os.path.join(folder, prefix + "_*.csv"))):
        with open(f, newline="") as fh:
            out += list(csv.DictReader(fh))
    return out


LINE = 5.0      # points, either way


def gaps(folder, before=None):
    """{reading: (gap in points, hours compared)} for every yes/no reading and the planted look-ahead; with before (a time
    like 2027-02-01T00:00:00), only the hours whose next hour is earlier than it: what was known by then."""
    return gaps_and_skips(folder, before)[0]


def gaps_and_skips(folder, before=None):
    """(gaps, hours skipped because the price exactly one hour later is not in the table). With before, the rows from it
    on are left out before any is read, and a blank price is unknown, as tools/measures.py reads it (review of the money
    count round 2, finding 3: a later blank price stopped an earlier month's walk)."""
    prices = {}
    for r in rows_of(folder, "prices"):
        v = measures.number(r["price"])
        if v is not None and (before is None or r["time"] < before):
            prices.setdefault(r["coin"], {})[r["time"]] = v
    up, skipped = {}, 0
    for c, ps in prices.items():
        last = max(ps)
        for t in sorted(ps):          # the same order as before, so the planted look-ahead draws the same
            p, nxt = ps[t], ps.get(measures.hour_after(t))
            if nxt is None:
                skipped += t != last          # the last hour of the table has no next hour to miss
                continue
            if before is not None and measures.hour_after(t) >= before:      # its next hour was not yet known
                continue
            up[(t, c)] = nxt > p
    reads = rows_of(folder, "readings")
    names = [k for k in (reads[0] if reads else {}) if k not in ("time", "coin")]
    rng = random.Random(7)
    planted = {k: ("yes" if (v if rng.random() < 0.7 else not v) else "no") for k, v in up.items()}
    out = {}
    for n in names + ["(planted look-ahead)"]:
        yes, no = [], []
        for r in reads:
            k = (r["time"], r["coin"])
            if k not in up:
                continue
            v = planted[k] if n == "(planted look-ahead)" else r.get(n)
            if v not in ("yes", "no"):
                continue
            (yes if v == "yes" else no).append(up[k])
        if yes and no:
            out[n] = (100 * sum(yes) / len(yes) - 100 * sum(no) / len(no), len(yes) + len(no))
    return out, skipped


def main():
    a = sys.argv[1:]
    if measures.world_kind(LAB) != "market":
        print("only market readings are checked (yes/no columns against the next hour)")
        return
    folder = a[a.index("--tables") + 1] if "--tables" in a else os.path.join(os.path.realpath(os.path.join(LAB, "data")), "tables")
    line = float(a[a.index("--line") + 1]) if "--line" in a else LINE
    res, skipped = gaps_and_skips(folder)
    flagged = []
    print(f"{'reading':22} {'hours':>8} {'gap, points':>12}  (higher an hour later when yes, minus when no)")
    for n, (g, cnt) in sorted(res.items(), key=lambda x: -abs(x[1][0])):
        mark = ""
        if n != "(planted look-ahead)" and abs(g) > line:
            mark, _ = "  FLAG: too good to be true; check when this column is really known", flagged.append(n)
        print(f"{n:22} {cnt:8d} {g:12.2f}{mark}")
    print(f"{skipped} hour(s) skipped: no price exactly one hour later in the table")
    print(f"{len(flagged)} reading(s) flagged at more than {line} points either way" + (f": {', '.join(flagged)}" if flagged else ""))
    sys.exit(1 if flagged else 0)


if __name__ == "__main__":
    main()
