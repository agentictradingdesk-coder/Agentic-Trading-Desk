#!/usr/bin/env python3
"""When to stop a decision rule: a line written before the first live trade, from what the paper months promised.

usage: python3 tools/stop_rule.py --save-line <promise trades.csv> <line file> [--false 0.10] [--horizon N] [--paths 2000]
                                                                     before the first live trade: the line, kept
       python3 tools/stop_rule.py --line <line file> <live trades.csv>  the saved line applied to the live trades
       python3 tools/stop_rule.py <promise trades.csv> <live trades.csv> [...]   a check after the fact (says so)
why: book chapter 47
A rule that worked on paper stops working one day, and a bad month looks the same at first as the end of an edge. With
independent, normal results a strategy takes about three times as long to climb back from its worst loss as it took to
fall there, about four times under water in all (Bailey and Lopez de Prado), so the line for stopping is written
before the first live trade, never during a fall. This program keeps a running sum of how far each live trade falls
short of halfway between the promise and nothing (the cumulative sum of Page's continuous inspection):
S = max(0, S + promise/2 - result), in risk units (net / worst known loss, as tools/size.py counts them). The line h is
set from the promise alone: the promise's own trades, resampled by day with their edge kept, are run through the same sum
for as many trades as the horizon (default: as many as the promise holds), each run first shifted by how far the truth
may sit from the promise's own average (the promise's days resampled: a promise is a measurement, not the truth), and h
is the line such that a rule as good as its promise is stopped in at most --false of those runs (default 10 in 100: a target; the rate in the runs it was built
from is printed beside it). The promise is read and the line set before the live file is opened; the two must be
different files, every live trade later than every promise trade, and the promise must make money (its net percent
summed over its trades). Prints the line, then STOP with the trade and the hour its crossing result is known (an hour
after its entry: the live sum takes results in the order they are known, and results known at the same hour lowest
first, whatever their order in the file), or KEEP. The trades files need when, net_pct
and worst_known_pct.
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
import datetime
import hashlib
import json
import math
import os
import random
import statistics
import sys

sys.path.insert(0, __import__("os").path.dirname(_TOOLFILE))
import size  # noqa: E402

LAB = os.path.realpath(os.path.dirname(os.path.dirname(_TOOLFILE)))


SYSTEM_LINKS = {"/var", "/tmp", "/etc"}      # links the operating system itself keeps at the top (macOS: to /private/...)


def linked_part(path):
    """The first part of the path that is a link, other than the system's own top-level links, or None. A saved line is reached through real folders only, when it is saved and when it is applied."""
    p = os.path.abspath(path)
    parts = p.split(os.sep)[1:]
    cur = os.sep
    for i, part in enumerate(parts):
        nxt = os.path.join(cur, part)
        if os.path.islink(nxt) and nxt not in SYSTEM_LINKS:
            return nxt
        cur = os.path.realpath(nxt)
    return None


def lines_log(line_file):
    """Where saved lines are logged: the project's docs/STOP_LINES.md for a line inside the project, else beside the line."""
    real = os.path.realpath(line_file)
    return os.path.join(LAB, "docs", "STOP_LINES.md") if real.startswith(LAB + os.sep) else os.path.join(os.path.dirname(real), "STOP_LINES.md")


def csv_column(path, name):
    with open(path, newline="") as fh:
        return [r[name] for r in csv.DictReader(fh)]


def cusum(rs, k):
    s, peak = 0.0, 0.0
    out = []
    for r in rs:
        s = max(0.0, s + k - r)
        out.append(s)
    return out


def line(promise, false=0.10, horizon=None, paths=2000, seed=1, humble=True, details=None):
    """(h, k): the alarm line and the reference, from the promise's trades only. humble (the default since the first
    test, chapter 5): the promise's own average is uncertain, so each run first draws how far the truth may sit from it
    (the promise's days resampled) and shifts the run by that much; without it, a rule as good as the truth behind its
    promise was stopped in 11 of 40 test markets over 18 live months, 8 with it (book review rerun, review_20261203/
    stop_v1_strict.csv, stop_v2_first_strict.csv)."""
    rs = [r for _, r in promise]
    k = statistics.fmean(rs) / 2
    by_day = {}
    for when, r in promise:
        by_day.setdefault(when[:10], []).append(r)
    days = list(by_day.values())
    n = horizon or len(rs)
    rng = random.Random(seed)
    peaks, shifts = [], []
    mean = statistics.fmean(rs)
    for _ in range(paths):
        shift = 0.0
        if humble:
            boot = [r for _ in days for r in rng.choice(days)]
            shift = statistics.fmean(boot) - mean
        shifts.append(shift)
        seq = []
        while len(seq) < n:
            seq += rng.choice(days)
        peaks.append(max(cusum([r - shift for r in seq[:n]], k)))
    peaks.sort()
    h = peaks[min(len(peaks) - 1, int((1 - false) * len(peaks)))]
    if details is not None:      # what the line was built from: the shifts used, and how often the runs really crossed it
        details["shifts"] = shifts
        details["crossed"] = sum(1 for p in peaks if p > h) / len(peaks)
    return h, k


def watch(live, h, k):
    """(index, when) of the first live trade whose sum crosses h, or None."""
    s = 0.0
    for i, (when, r) in enumerate(live):
        s = max(0.0, s + k - r)
        if s > h:
            return i, when
    return None


def instant(text):
    """A moment from 'YYYY-MM-DDTHH:MM:SS' with or without 'Z' or '+00:00' (no zone = UTC), comparable whatever the form."""
    t = datetime.datetime.fromisoformat(text.strip().replace("Z", "+00:00"))
    return t if t.tzinfo else t.replace(tzinfo=datetime.timezone.utc)


def make_line(promise_path, false, horizon, paths):
    """The line from ONE snapshot of the promise file: its bytes are read once, and the trades, the money check and the
    fingerprint all come from that copy (a file changed while it is read cannot give a line and another's fingerprint)."""
    import tempfile
    with open(promise_path, "rb") as fh:
        raw = fh.read()
    fd, snap = tempfile.mkstemp(suffix=".csv")
    with os.fdopen(fd, "wb") as fh:
        fh.write(raw)
    try:
        return _make_line(snap, raw, false, horizon, paths)
    finally:
        os.remove(snap)


def _make_line(promise_path, raw, false, horizon, paths):
    promise = size.load(promise_path)
    nums = [float(r) for r in csv_column(promise_path, "net_pct")] + [r for _, r in promise]
    if not promise or not all(math.isfinite(x) for x in nums):
        sys.exit("REFUSED: the promise holds a result that is not a number, or no trades: there is no line to write")
    money = sum(float(r) for r in csv_column(promise_path, "net_pct"))
    if money <= 0:
        sys.exit(f"REFUSED: the promise itself does not make money ({money:+.3f} percent of a trade over its trades): there is nothing to keep")
    det = {}
    h, k = line(promise, false, horizon, paths, details=det)
    print(f"promise: {len(promise)} trades, {money:+.3f}% of a trade in all, {2 * k:+.3f} R a trade; the line: the running "
          f"shortfall above {h:.2f} R (target: a rule as good as its promise crosses it in {100 * false:.0f} of 100 runs of "
          f"{horizon or len(promise)} trades; in the runs it was built from: {100 * det['crossed']:.1f} of 100)")
    fp = hashlib.sha256(raw).hexdigest()[:16]
    return {"h": h, "k": k, "false": false, "horizon": horizon or len(promise), "paths": paths, "promise": fp,
            "promise_last": max((w for w, _ in promise), key=instant) if promise else "",
            "written": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")}


def apply(rec, live_path, saved, published=None):
    # opened only now, after the line exists; in time order, and results known at the same hour lowest first (the order
    # tools/lifecycle.py's sorted trades use), so the rows' order in the file never decides STOP or KEEP (review of the
    # money count round 2, finding 8)
    live = sorted(size.load(live_path), key=lambda x: (instant(x[0]), x[1]))
    if not all(math.isfinite(r) for _, r in live):
        sys.exit("REFUSED: a live trade's result is not a number: the line cannot judge it")
    if live and min(instant(w) for w, _ in live) <= instant(rec["promise_last"]):
        sys.exit("REFUSED: a live trade is not later than every promise trade: the promise must be fixed before the live trades")
    cut = max([instant(rec["written"])] + ([instant(published)] if published else []))      # the later of written and published
    if saved and live and min(instant(w) for w, _ in live) <= cut:
        sys.exit(f"REFUSED: a live trade ({min(w for w, _ in live)}) is not later than the line, saved at {published or rec['written']}: "
                 "a saved line judges only the trades after it was published")
    known = [(instant(w) + datetime.timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%S") for w, _ in live]   # exit = entry + 1 hour
    hit = watch([(t, r) for t, (_, r) in zip(known, live)], rec["h"], rec["k"])
    when = f"the line saved at {rec['written']}" if saved else "a line computed now (a check after the fact, not a line written before the first trade)"
    if hit:
        print(f"STOP at live trade {hit[0] + 1} (entered {live[hit[0]][0]}, its result known at {hit[1]}): the shortfall has passed {when}")
        sys.exit(1)
    print(f"KEEP: {len(live)} live trades, the shortfall never passed {when}")


def main():
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    false = float(a[a.index("--false") + 1]) if "--false" in a else 0.10
    horizon = int(a[a.index("--horizon") + 1]) if "--horizon" in a else None
    paths = int(a[a.index("--paths") + 1]) if "--paths" in a else 2000
    for path_ in ([a[2]] if a[0] == "--save-line" and len(a) > 2 else [a[1]] if a[0] == "--line" and len(a) > 1 else []):
        if ".." in path_.replace(os.sep, "/").split("/"):
            sys.exit("REFUSED: a line's path may not go through '..': a saved line is named by its path as written")
        link = linked_part(path_)
        if link:
            sys.exit(f"REFUSED: the line's path goes through a link ({link}): a saved line is reached by real folders only")
    if a[0] == "--save-line":                 # before the first live trade: the line and its settings, kept
        rec = make_line(a[1], false, horizon, paths)
        try:
            fd = os.open(a[2], os.O_CREAT | os.O_EXCL | os.O_WRONLY)     # created only if absent: never rewritten
        except FileExistsError:
            sys.exit(f"REFUSED: {a[2]} exists: a saved line is never rewritten")
        text = json.dumps(rec, indent=1)
        with os.fdopen(fd, "w") as fh:
            fh.write(text)
        log = lines_log(a[2])      # the saved line's fingerprint, kept outside the line file
        os.makedirs(os.path.dirname(log), exist_ok=True)
        with open(log, "a") as fh:
            published = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")   # after the file exists, to the microsecond
            fh.write(f"| {published} | {hashlib.sha256(text.encode()).hexdigest()} | {os.path.realpath(a[2])} | {os.path.abspath(a[2])} |\n")
        print(f"saved: {a[2]}")
        return
    if a[0] == "--line":                      # the saved line applied to the live trades, if it is the line that was saved
        if os.path.islink(a[1]):
            sys.exit("REFUSED: this line file is a link, not a line that was saved: a saved line is the file written by --save-line")
        text = open(a[1]).read()
        sha = hashlib.sha256(text.encode()).hexdigest()
        log = lines_log(a[1])
        asked, real = os.path.abspath(a[1]), os.path.realpath(a[1])
        rows = [[x.strip() for x in l.strip().strip("|").split(" | ")] for l in open(log)] if os.path.isfile(log) else []
        mine = [r for r in rows if len(r) == 4 and r[3] == asked]     # the row saved under the path asked for, as written
        if not mine or mine[-1][1] != sha or mine[-1][2] != real:     # its digest, and the same file (no link on the way)
            sys.exit("REFUSED: this line file is not a line that was saved (its fingerprint is not in the saved-lines log, STOP_LINES.md): "
                     "an edited line cannot judge live trades")
        rec = json.loads(text)
        apply(rec, a[2], True, published=mine[-1][0])
        return
    if os.path.realpath(a[0]) == os.path.realpath(a[1]):
        sys.exit("REFUSED: the promise and the live trades are the same file")
    apply(make_line(a[0], false, horizon, paths), a[1], False)


if __name__ == "__main__":
    main()
