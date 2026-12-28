#!/usr/bin/env python3
"""Blind the tables before an agent studies them: real names and dates replaced, so a model cannot remember the answer.

usage: python3 tools/blind.py <tables folder> <out folder> --key <file outside the project>     blind
       python3 tools/blind.py --back <file with subject and when columns> <out file> --key <key file>     map results back
why: book chapter 38
Language models were trained on the internet, and the internet remembers what prices did. Given only a name and a date,
models have called the direction of past events better before their training cutoff than after it, and hiding company
names changed what they said. A study an agent runs on real tables can lean on that memory without anyone seeing it. So
the owner blinds the tables first: every subject is renamed S1, S2, ... in an order drawn at random, and every date moves by
a secret whole number of weeks (weekdays and hours stay true), and every subject's prices are rescaled to start at 100. The key goes outside the project, where no agent can read
it: a key inside the project, inside the data store (whose tables every agent may read) or inside the folders blinded from
or into is refused. --back maps a results file the same way back: every name column (coin, shop, subject) to the real
name, every date or time to the real one, and a price or low to the real price. Every csv in the folder is blinded; any
column named in team.toml [question] subjects' field (or coin, shop, subject) is renamed, and any value that looks like a
date or a time is moved.
Before this date a key in the data store or in the blinded folder was accepted,
and --back mapped only columns named subject and when.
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
import json
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(_TOOLFILE))
import team  # noqa: E402

LAB = os.path.realpath(team.ROOT)
NAME_COLS = {"coin", "shop", "subject"}
DATE = re.compile(r"(\d{4}-\d{2}-\d{2})(T\d{2}:\d{2}:\d{2})?")


def shift_value(v, days):
    def one(m):
        d = dt.date.fromisoformat(m.group(1)) + dt.timedelta(days=days)
        return d.isoformat() + (m.group(2) or "")
    return DATE.sub(one, v)


def inside(path, folder):
    p, f = os.path.realpath(os.path.abspath(path)), os.path.realpath(os.path.abspath(folder))
    return p == f or p.startswith(f + os.sep)


def blind(src, dst, key):
    if inside(key, LAB):
        sys.exit("REFUSED: the key must be outside the project, where no agent can read it")
    for folder, what in ((os.path.join(LAB, "data"), "the data store, whose tables every agent may read"),
                         (src, "the folder being blinded"), (dst, "the blinded folder agents will study")):
        if inside(key, folder):
            sys.exit(f"REFUSED: the key is inside {what}; it must be where no agent can read it")
    subjects = list(team.load(LAB)["question"]["subjects"])
    rng = random.SystemRandom()
    order = subjects[:]
    rng.shuffle(order)
    names = {s: f"S{i + 1}" for i, s in enumerate(order)}
    days = 7 * rng.randint(200, 600)
    os.makedirs(dst, exist_ok=True)
    groups = {}            # (prefix, shifted month) -> (head, rows): files are rewritten by the month their rows move to
    scale = {}             # a price level gives a coin away as surely as its name: every subject's prices start at 100
    for f in sorted(glob.glob(os.path.join(src, "*.csv"))):
        with open(f, newline="") as fh:
            for r in csv.DictReader(fh):
                if "price" in r and r.get("coin", r.get("subject")) not in scale:
                    scale[r.get("coin", r.get("subject"))] = 100.0 / float(r["price"])
    for f in sorted(glob.glob(os.path.join(src, "*.csv"))):
        prefix = re.sub(r"_\d{4}-\d{2}\.csv$", "", os.path.basename(f))
        with open(f, newline="") as fh:
            rows = list(csv.reader(fh))
        head = rows[0]
        for r in rows[1:]:
            subj = next((v for h, v in zip(head, r) if h in NAME_COLS), None)
            new = [names.get(v, v) if h in NAME_COLS else (f"{float(v) * scale.get(subj, 1.0):.6f}" if h in ("price", "low") else shift_value(v, days))
                   for h, v in zip(head, r)]
            month = next((v[:7] for v in new if DATE.fullmatch(v)), "0000-00")
            groups.setdefault((prefix, month), (head, []))[1].append(new)
    for (prefix, month), (head, rows) in sorted(groups.items()):
        with open(os.path.join(dst, f"{prefix}_{month}.csv"), "w", newline="") as fo:
            w = csv.writer(fo, lineterminator="\n")
            w.writerow(head)
            w.writerows(rows)
    os.makedirs(os.path.dirname(os.path.abspath(key)), exist_ok=True)
    with open(key, "w") as fh:
        json.dump({"names": names, "days": days, "price_scale": scale}, fh)
    print(f"blinded {src} into {dst}; the key is in {key}")


def back(path, out, key):
    with open(key) as fh:
        k = json.load(fh)
    real = {v: s for s, v in k["names"].items()}
    scale = k.get("price_scale", {})
    with open(path, newline="") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        sys.exit("nothing to map back")
    with open(out, "w", newline="") as fo:
        w = csv.DictWriter(fo, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        for r in rows:
            subj = real.get(next((v for h, v in r.items() if h in NAME_COLS), None))
            r = {h: (real.get(v, v) if h in NAME_COLS else
                     f"{float(v) / scale[subj]:.6f}" if h in ("price", "low") and subj in scale and v not in ("", None) else
                     shift_value(v, -k["days"])) for h, v in r.items()}
            w.writerow(r)
    print(f"mapped back to {out}")


def main():
    a = sys.argv[1:]
    if "--key" not in a:
        sys.exit(__doc__)
    key = a[a.index("--key") + 1]
    if a[0] == "--back":
        back(a[1], a[2], key)
    else:
        blind(a[0], a[1], key)


if __name__ == "__main__":
    main()
