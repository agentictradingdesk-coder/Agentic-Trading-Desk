"""Tester2's own recount of the V1_2_6 fill rule, written from ARCHITECTURE 6.3 and rulings 1 and 3, never from src/.

A FAST line: "<time>\t<level> fast <name>: <why> <path>". share = N / M of the first "cells N of M" (M > 0), else none.
usual = median share of the file's own lines with now - W h <= t < now (fixed 1.0 under MIN lines or a median of 0);
normal low = the non-zero shares of the same window sorted, element floor(n * pct / 100), 1.0 under MIN of them or usual 0;
AMBER: share / usual < amber and share < low; RED: this share and the line before's share (the newest earlier line in the
window, whatever it holds) both under red of this usual.
"""
import bisect
import calendar
import re
import statistics
import time

CELLS = re.compile(r"cells (\d+) of (\d+)")
RANK = {"GREEN": 0, "AMBER": 1, "RED": 2}
WORD = {0: "GREEN", 1: "AMBER", 2: "RED"}
DEFAULTS = {"amber": 0.90, "red": 0.50, "hours": 24, "min_lines": 30, "low_pct": 1.0}


def to_epoch(text):
    """Epoch seconds of a YYYY-MM-DDTHH:MM:SSZ text."""
    return calendar.timegm(time.strptime(text, "%Y-%m-%dT%H:%M:%SZ"))


def parse(line):
    """(t, level, name, rest, n, m) of one stored line; rest is field 2 after the level word; n, m None without cells."""
    stamp, field = line.rstrip("\n").split("\t", 1)
    level, rest = field.split(None, 1)
    name = rest.split(" ", 1)[1].split(":", 1)[0]
    hit = CELLS.search(field)
    n, m = (int(hit.group(1)), int(hit.group(2))) if hit else (None, None)
    return to_epoch(stamp), level, name, rest, n, m


def share_of(n, m):
    """N / M, or None without a count or with M = 0."""
    if n is None or not m:
        return None
    return n / m


def load(paths):
    """Parsed lines of the files in order; a missing file gives nothing."""
    out = []
    for p in paths:
        try:
            with open(p) as fh:
                out.extend(parse(ln) for ln in fh if ln.strip())
        except FileNotFoundError:
            continue
    return out


def index_by_name(lines):
    """name -> (times, shares) sorted by time (stable)."""
    by = {}
    for t, _lev, name, _rest, n, m in sorted(lines, key=lambda r: r[0]):
        times, shares = by.setdefault(name, ([], []))
        times.append(t)
        shares.append(share_of(n, m))
    return by


def judge(by, name, t, n, m, cfg=None):
    """(fill word, usual, fixed_reason) for a line of name at time t; fill word GREEN when it has no share."""
    c = dict(DEFAULTS, **(cfg or {}))
    times, shares = by.get(name, ([], []))
    lo = bisect.bisect_left(times, t - c["hours"] * 3600)
    hi = bisect.bisect_left(times, t)
    win = [s for s in shares[lo:hi] if s is not None]
    fixed = None
    if len(win) < c["min_lines"]:
        usual, fixed = 1.0, "lines"
    else:
        usual = statistics.median(win)
        if usual == 0:
            usual, fixed = 1.0, "zero"
    nz = sorted(s for s in win if s > 0)
    low = 1.0 if (len(nz) < c["min_lines"] or fixed == "zero") else nz[int(len(nz) * c["low_pct"] // 100)]
    share = share_of(n, m)
    if share is None:
        return "GREEN", usual, fixed
    prev = shares[hi - 1] if hi > lo else None
    if prev is not None and share / usual < c["red"] and prev / usual < c["red"]:
        return "RED", usual, fixed
    if share / usual < c["amber"] and share < low:
        return "AMBER", usual, fixed
    return "GREEN", usual, fixed


def replay(day_lines, history_lines, cfg=None):
    """[(t, name, stored level, expected level, usual)] for each line of day_lines; history_lines holds both days."""
    by = index_by_name(history_lines)
    out = []
    for t, lev, name, _rest, n, m in day_lines:
        fill, usual, _fixed = judge(by, name, t, n, m, cfg)
        out.append((t, name, lev, WORD[max(RANK[lev], RANK[fill])], usual))
    return out
