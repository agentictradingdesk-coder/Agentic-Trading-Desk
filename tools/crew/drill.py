#!/usr/bin/env python3
"""Drills for the owner: a finished report with one silent fault planted where the checks cannot see it, or none.

usage: python3 tools/drill.py make <study folder> [--kind swap|flip|drop|clean] [--seed N]
       python3 tools/drill.py answer <drill id> --line N        the line you think is wrong
       python3 tools/drill.py answer <drill id> --clean         you think the report is right
       python3 tools/drill.py status                            open drills and your record so far
why: book chapter 58
Every check in this project reads a report's form and numbers; none reads its meaning. The owner is the last check, and
studies of people overseeing agents find them confident while missing silent faults, and less able to judge work they
stopped doing themselves. A drill measures that check the way a fire drill measures an exit: it makes a copy of a
finished report in drills/<id>/REPORT.md with, at random, one of
  swap   two numbers in the answer trade places (both still values of the table, so the checks pass)
  flip   one comparison word in the answer turns round (below/above, fewer/more, no/yes...)
  drop   the first caveat under "What was not checked" disappears
  clean  nothing changed (one drill in four): a reader who always finds something is not reading. Nothing planted does
         not mean nothing wrong: a real report can hold real faults of its own, and the drill only knows its own
The answer is kept in drills/.keys/<id>.key, encoded so that it is not read by accident; do not open it. Answer with
the line number; the drill says whether you caught it and shows what was planted. Every answer adds a line to
docs/DRILLS.csv. It is the owner's tool; it never changes the study itself.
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
import base64
import csv
import datetime
import json
import os
import random
import re
import sys

TOOLS = os.path.dirname(_TOOLFILE)
LAB = os.path.dirname(TOOLS)
DRILLS = os.path.join(LAB, "drills")
KEYS = os.path.join(DRILLS, ".keys")
LOG = os.path.join(LAB, "docs", "DRILLS.csv")
FLIPS = [("below", "above"), ("above", "below"), ("fewer", "more"), ("more", "fewer"), ("lower", "higher"),
         ("higher", "lower"), ("No.", "Yes."), ("passes", "fails"), ("fails", "passes"), ("less", "more")]
NUM = re.compile(r"(?<![\w.-])-?\d+(?:\.\d+)?%?(?![\w])")   # with its sign: a swap must keep every number a row value


def sections(lines):
    out, cur = {}, None
    for i, l in enumerate(lines):
        if l.startswith("## "):
            cur = l[3:].strip().lower()
            out[cur] = []
        elif cur is not None:
            out[cur].append(i)
    return out


def plant(lines, kind, rng):
    """(new lines, the changed line numbers (1-based; none for clean), original text, new text), or None."""
    sec = sections(lines)
    ans = [i for i in sec.get("answer", []) if lines[i].strip()]
    if kind == "clean":
        return lines, [], "", ""
    if kind == "swap":
        vals = []                       # the first two different decimal or percent numbers in the answer, on any line
        for i in ans:
            for m in NUM.finditer(lines[i]):
                g = m.group(0)
                if ("." in g or g.endswith("%")) and g not in [v[2] for v in vals]:
                    vals.append((i, m, g))
        if len(vals) < 2:
            return None
        (i1, m1, g1), (i2, m2, g2) = vals[0], vals[1]
        new = list(lines)
        if i1 == i2:
            s = lines[i1]
            new[i1] = s[:m1.start()] + g2 + s[m1.end():m2.start()] + g1 + s[m2.end():]
            return new, [i1 + 1], lines[i1], new[i1]
        new[i1] = lines[i1][:m1.start()] + g2 + lines[i1][m1.end():]
        new[i2] = lines[i2][:m2.start()] + g1 + lines[i2][m2.end():]
        return new, [i1 + 1, i2 + 1], lines[i1] + " / " + lines[i2], new[i1] + " / " + new[i2]
    if kind == "flip":
        for i in ans:
            for old, new_w in FLIPS:
                # not after "see": turning round "(see below)" plants nothing worth finding
                m = re.search(r"(?<![\w])(?<!see )" + re.escape(old) + r"(?![\w])", lines[i])
                if m:
                    s = lines[i]
                    new = s[:m.start()] + new_w + s[m.end():]
                    return lines[:i] + [new] + lines[i + 1:], [i + 1], s, new
        return None
    if kind == "drop":
        nc = [i for i in sec.get("what was not checked", []) if lines[i].lstrip().startswith("- ")]
        if nc:
            i = nc[0]
            return lines[:i] + lines[i + 1:], [i + 1], lines[i], "(the line was removed; the lines below it moved up by one)"
        return None
    raise ValueError(kind)


def make(study, kind, seed):
    rp = os.path.join(study, "REPORT.md")
    if not os.path.isfile(rp):
        sys.exit(f"drill: no REPORT.md in {study}")
    lines = open(rp).read().split("\n")
    rng = random.Random(seed)
    kinds = [kind] if kind else (["clean"] if rng.random() < 0.25 else rng.sample(["swap", "flip", "drop"], 3))
    for k in kinds:
        got = plant(lines, k, rng)
        if got:
            break
    else:
        if kind:
            sys.exit(f"drill: this report has nowhere to plant a {kind} (no answer line it applies to); try another kind")
        got, k = (lines, [], "", ""), "clean"
    new_lines, line, before, after = got
    os.makedirs(KEYS, exist_ok=True)
    n = len([d for d in os.listdir(DRILLS) if not d.startswith(".")]) + 1 if os.path.isdir(DRILLS) else 1
    did = f"{datetime.date.today():%Y%m%d}-{n:02d}"
    os.makedirs(os.path.join(DRILLS, did))
    open(os.path.join(DRILLS, did, "REPORT.md"), "w").write("\n".join(new_lines))
    open(os.path.join(DRILLS, did, "README.md"), "w").write(
        f"# Drill {did}\n\nRead REPORT.md as you would read a report in the morning: the study's own files are in\n"
        f"{os.path.abspath(study)}. Is one line wrong, or is it right? Then:\n"
        f"    python3 tools/drill.py answer {did} --line N\n    python3 tools/drill.py answer {did} --clean\n")
    key = {"id": did, "study": os.path.abspath(study), "kind": k, "lines": line, "before": before, "after": after,
           "made": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="minutes")}
    open(os.path.join(KEYS, did + ".key"), "w").write(base64.b64encode(json.dumps(key).encode()).decode())
    print(f"drill {did}: drills/{did}/REPORT.md is ready; the answer is sealed in drills/.keys/{did}.key (do not open it)")
    return did


def answer(did, line, clean):
    kp = os.path.join(KEYS, did + ".key")
    if not os.path.isfile(kp):
        sys.exit(f"drill: no drill {did}")
    key = json.loads(base64.b64decode(open(kp).read()))
    if key.get("answered"):
        sys.exit(f"drill: {did} was answered already ({key['answered']})")
    if key["kind"] == "clean":
        caught = bool(clean)
    else:
        caught = (not clean) and line in key["lines"]
    verdict = "CAUGHT" if caught else "MISSED"
    print(f"{verdict}  drill {did}: " + ("nothing was planted." if key["kind"] == "clean" else
          f"line {' and '.join(map(str, key['lines']))} ({key['kind']}).\n  was: {key['before']}\n  now: {key['after']}"))
    if not clean and not caught:
        print(f"  If line {line} is wrong too, it is a real fault of the study, not the drill's: check it against the study's files"
              f" ({key['study']}) and write it down there. Real reports hold real faults; the drill only knows its own.")
    new = not os.path.isfile(LOG)
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["date", "drill", "kind", "your_answer", "result"])
        w.writerow([datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M"), did, key["kind"],
                    "clean" if clean else f"line {line}", verdict])
    key["answered"] = "clean" if clean else f"line {line}"
    open(kp, "w").write(base64.b64encode(json.dumps(key).encode()).decode())
    return caught


def status():
    rows = list(csv.DictReader(open(LOG))) if os.path.isfile(LOG) else []
    opened = [d for d in sorted(os.listdir(DRILLS)) if not d.startswith(".")] if os.path.isdir(DRILLS) else []
    done = {r["drill"] for r in rows}
    for d in opened:
        if d not in done:
            print(f"open  drills/{d}/REPORT.md")
    if rows:
        c = sum(r["result"] == "CAUGHT" for r in rows)
        print(f"\n{c} of {len(rows)} drills caught")
    else:
        print("\nno drill answered yet")


def main():
    ap = argparse.ArgumentParser(description="Drills for the owner (book chapter 58).")
    sp = ap.add_subparsers(dest="cmd", required=True)
    m = sp.add_parser("make"); m.add_argument("study"); m.add_argument("--kind", choices=["swap", "flip", "drop", "clean"]); m.add_argument("--seed", type=int)
    a = sp.add_parser("answer"); a.add_argument("id"); g = a.add_mutually_exclusive_group(required=True)
    g.add_argument("--line", type=int); g.add_argument("--clean", action="store_true")
    sp.add_parser("status")
    args = ap.parse_args()
    if args.cmd == "make":
        make(args.study, args.kind, args.seed)
    elif args.cmd == "answer":
        answer(args.id, args.line, args.clean)
    else:
        status()


if __name__ == "__main__":
    main()
