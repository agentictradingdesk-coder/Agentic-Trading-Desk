#!/usr/bin/env python3
"""window_share: of the events in each subject and month, the share followed by a follow-up within a window.

usage: python3 window_share.py --events EVENTS.csv --follow FOLLOW.csv --window 30 --unit days \
           --data-start 2025-09-01T00:00:00 --data-end 2026-05-31T23:59:59 [--out OUT.csv]
EVENTS.csv and FOLLOW.csv: columns subject,time (time in ISO 8601, UTC, to the second).
The rules are docs/CONVENTIONS.md, written once in code:
  - "within w after t" runs from just after t to t + w, t + w included (item 2): a follow-up at exactly t does not count;
  - an event belongs to the month in which it happens (item 4);
  - an event whose window would reach past --data-end, or that happens before --data-start, is not counted, and the
    output says how many were left out this way (item 5).
Output (CSV): subject,month,n_events,n_followed,share_pct,n_left_out_at_edge. A month with no counted event has an
empty share_pct ("unknown"), never 0.
"""
import argparse
import bisect
import csv
import sys
from datetime import datetime, timedelta

UNITS = {"seconds": 1, "minutes": 60, "hours": 3600, "days": 86400}


def parse_time(s):
    return datetime.fromisoformat(s.strip().replace("Z", ""))


def read(path):
    rows = []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            rows.append((r["subject"].strip(), parse_time(r["time"])))
    return rows


def window_share(events, follow, window, data_start, data_end):
    """events, follow: lists of (subject, datetime). window: timedelta. Returns {(subject, month): [n, followed, left_out]}."""
    by_subject = {}
    for s, t in follow:
        by_subject.setdefault(s, []).append(t)
    for times in by_subject.values():
        times.sort()
    out = {}
    for s, t in events:
        key = (s, t.strftime("%Y-%m"))
        cell = out.setdefault(key, [0, 0, 0])
        if t < data_start or t + window > data_end:
            cell[2] += 1
            continue
        cell[0] += 1
        times = by_subject.get(s, [])
        i = bisect.bisect_right(times, t)          # the first follow-up strictly after t
        if i < len(times) and times[i] <= t + window:
            cell[1] += 1
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--events", required=True)
    p.add_argument("--follow", required=True)
    p.add_argument("--window", required=True, type=float)
    p.add_argument("--unit", required=True, choices=sorted(UNITS))
    p.add_argument("--data-start", required=True)
    p.add_argument("--data-end", required=True)
    p.add_argument("--out")
    a = p.parse_args(argv)
    window = timedelta(seconds=a.window * UNITS[a.unit])
    res = window_share(read(a.events), read(a.follow), window, parse_time(a.data_start), parse_time(a.data_end))
    f = open(a.out, "w", newline="") if a.out else sys.stdout
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["subject", "month", "n_events", "n_followed", "share_pct", "n_left_out_at_edge"])
    for (s, m), (n, k, left) in sorted(res.items()):
        w.writerow([s, m, n, k, f"{100.0 * k / n:.1f}" if n else "", left])
    if a.out:
        f.close()


if __name__ == "__main__":
    main()
