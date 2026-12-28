"""The alert ledger shared by the watcher (tools/watch.py) and the dead man's switch (tools/deadman.py).

why: book chapter 54
<ops>/alerts/ALERTS.csv, one row when an alert opens and one when it clears, never a row while it stays open: an alert
that says the same thing every hour is the alarm fatigue the chapter is about (the real lab's watch: RED in every
hourly run for four weeks). A page is also written to <ops>/alerts/PAGES.log (in a real lab, the line that reaches the
owner's phone). An alert open longer than [watch] standing_after_hours goes once a day to <ops>/alerts/WAITING.tsv, which
tools/decisions.py lists under "Waiting for you": accept it, fix it, or retire the rule. Never hourly.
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
import os

COLS = ["utc", "by", "alert", "key", "level", "state", "detail"]


def ledger_path(ops):
    return os.path.join(ops, "alerts", "ALERTS.csv")


def rows(ops):
    p = ledger_path(ops)
    if not os.path.isfile(p):
        return []
    with open(p, newline="") as fh:
        return list(csv.DictReader(fh))


def open_now(ops):
    """{key: the row that opened it} for every alert open now (its last row is an open)."""
    out = {}
    for r in rows(ops):
        if r["state"] == "open":
            out[r["key"]] = r
        else:
            out.pop(r["key"], None)
    return out


def _write(ops, row):
    p = ledger_path(ops)
    new = not os.path.isfile(p)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "a", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS, lineterminator="\n")
        if new:
            w.writeheader()
        w.writerow(row)


def apply(ops, by, now_s, found):
    """found = {key: (alert id, level, detail)}: what this checker sees now. Opens what is new, clears what is gone (only
    its own keys); returns (opened keys, cleared keys)."""
    mine = {k: r for k, r in open_now(ops).items() if r["by"] == by}
    opened, cleared = [], []
    for k, (aid, level, detail) in sorted(found.items()):
        if k in mine and not (level == "page" and mine[k]["level"] != "page"):
            continue                 # already open; only an escalation to a page is written again
        _write(ops, {"utc": now_s, "by": by, "alert": aid, "key": k, "level": level, "state": "open", "detail": detail})
        opened.append(k)
        if level == "page":
            with open(os.path.join(ops, "alerts", "PAGES.log"), "a") as fh:
                fh.write(f"{now_s}\t{aid}\t{k}\t{detail}\n")
    for k, r in sorted(mine.items()):
        if k not in found:
            _write(ops, {"utc": now_s, "by": by, "alert": r["alert"], "key": k, "level": r["level"], "state": "clear", "detail": ""})
            cleared.append(k)
    return opened, cleared


def standing(ops, now, hours, parse):
    """Alerts open for `hours` or more go to WAITING.tsv once a day (date, key, opened, level, detail); returns the lines
    added now."""
    p = os.path.join(ops, "alerts", "WAITING.tsv")
    today = now.strftime("%Y-%m-%d")
    have = set()
    if os.path.isfile(p):
        with open(p) as fh:
            have = {tuple(line.split("\t")[:2]) for line in fh}
    added = []
    for k, r in sorted(open_now(ops).items()):
        if (now - parse(r["utc"])).total_seconds() >= hours * 3600 and (today, k) not in have:
            added.append(f"{today}\t{k}\t{r['utc']}\t{r['level']}\taccept, fix or retire the rule: {r['detail']}\n")
    if added:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "a") as fh:
            fh.writelines(added)
    return added
