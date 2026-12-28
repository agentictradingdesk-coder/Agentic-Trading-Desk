#!/usr/bin/env python3
"""The owner's decisions, read from where each one is already recorded, by week: what you decided, and what waits for you.

usage: python3 tools/decisions.py [--now YYYY-MM-DDTHH:MM:SSZ]    every recorded decision, newest week first, then what waits
why: book chapter 25
Nothing is written twice: each decision lives in the file the crew's tools already keep, and this program only reads.
  question ready     work/*/QUESTION.md "Status: ready (owner, date)"
  answer given       work/*/QUESTION.md "Answers to agents' questions" (dated lines)
  seal               work/*/SEAL.json (sealed_at)
  final test         docs/FINAL_TESTS.md (one line per opening)
  release            released/RELEASES.md (one line per version)
  lesson adopted / retired   lessons/LESSONS.md (dated notes)
  trial decided      docs/trials/*.md (the Decision line)
Waiting for you: studies BLOCKED in NOW, trials without a decision, lessons flagged "review due", and alerts that have
stood open a day (ops/alerts/WAITING.tsv, written once a day by tools/watch.py; book chapter 54): the newest day's
lines only, so a standing alert is asked once a day, never hourly, and only an alert still open in the alert ledger
(ops/alerts/ALERTS.csv) at the page's time: one cleared since its line was written is not waiting for anyone. --now
makes the page as it stood at that time (the ledger's rows written by then; the waiting lines dated up to that day,
since a line carries its day only); default the clock.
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
import glob
import json
import os
import re
import subprocess
import sys

LAB = os.path.dirname(os.path.dirname(_TOOLFILE))


def text(p):
    with open(p) as fh:
        return fh.read()


def standing_alerts(lab, now=None):
    """[(key, open since, level, detail)] of the newest day's lines in ops/alerts/WAITING.tsv (dated up to `now`'s day) whose
    alert is still open in ops/alerts/ALERTS.csv at `now` (its last row by then is an open)."""
    wt = os.path.join(lab, "ops", "alerts", "WAITING.tsv")
    if not os.path.isfile(wt):
        return []
    day = now.strftime("%Y-%m-%d") if now else "9999"
    lines = [ln.rstrip("\n").split("\t") for ln in text(wt).splitlines(keepends=True) if ln.count("\t") >= 4]
    lines = [ln for ln in lines if ln[0] <= day]
    newest = max((ln[0] for ln in lines), default=None)
    stamp = now.strftime("%Y-%m-%dT%H:%M:%SZ") if now else "9999"
    still = set()
    lp = os.path.join(lab, "ops", "alerts", "ALERTS.csv")
    if os.path.isfile(lp):
        with open(lp, newline="") as fh:
            for r in csv.DictReader(fh):
                if r["utc"] > stamp:
                    continue
                if r["state"] == "open":
                    still.add(r["key"])
                else:
                    still.discard(r["key"])
    return [(ln[1], ln[2], ln[3], ln[4]) for ln in lines if ln[0] == newest and ln[1] in still]


def week(d):
    return datetime.date.fromisoformat(d).strftime("%G-W%V")


def collect(now=None):
    out, waiting = [], []
    for q in sorted(glob.glob(os.path.join(LAB, "work", "*", "QUESTION.md"))):
        st = os.path.basename(os.path.dirname(q))
        if st.startswith("_"):
            continue
        t = text(q)
        m = re.search(r"^Status: ready \(owner, (\d{4}-\d{2}-\d{2})\)", t, re.M)
        if m:
            out.append((m.group(1), "question ready", st, ""))
        for d, a in re.findall(r"^- (\d{4}-\d{2}-\d{2}): (.+)$", t.split("## Answers to agents' questions")[-1], re.M):
            out.append((d, "answer given", st, a[:70]))
        sp = os.path.join(os.path.dirname(q), "SEAL.json")
        if os.path.isfile(sp):
            s = json.loads(text(sp))
            out.append((s["sealed_at"][:10], "seal", st, f"pass if {s['success'].get('measure', s['success'].get('column', ''))} for {s['success']['row']} is {s['success']['pass if']}"))
        pr = os.path.join(os.path.dirname(q), "PROGRESS.md")
        if os.path.isfile(pr):
            head = text(pr).split("## CHECKLIST")[0]
            b = re.search(r"BLOCKED[^\n]*", head)
            if b:
                waiting.append(("blocked", st, b.group(0)[:90]))
    ft = os.path.join(LAB, "docs", "FINAL_TESTS.md")
    if os.path.isfile(ft):
        for l in text(ft).splitlines():
            c = [x.strip() for x in l.strip("|").split("|")]
            if len(c) == 8 and re.fullmatch(r"\d{4}-\d{2}-\d{2} \d\d:\d\d", c[0]):
                out.append((c[0][:10], "final test", c[1], f"{c[2]}: {c[3]} = {c[6]}, {c[7]}"))
    rl = os.path.join(LAB, "released", "RELEASES.md")
    if os.path.isfile(rl):
        for l in text(rl).splitlines():
            c = [x.strip() for x in l.strip().strip("|").split("|")]
            if len(c) >= 3 and re.fullmatch(r"\d+\.\d+\.\d+", c[1]) and re.match(r"\d{4}-\d{2}-\d{2}", c[2]):
                out.append((c[2][:10], "release", c[0], c[1]))
    reg = os.path.join(LAB, "lessons", "LESSONS.md")
    if os.path.isfile(reg):
        for l in text(reg).splitlines():
            m = re.match(r"- (L-\d{3}) \| [\d-]+ \| ([\w.-]+) \| \w+ \| (adopted|retired) \((\d{4}-\d{2}-\d{2}): ([^)]*)\)", l)
            if m:
                out.append((m.group(4), "lesson " + m.group(3), m.group(1), m.group(5)[:70]))
        r = subprocess.run([sys.executable, os.path.join(LAB, "tools", "lessons.py"), "check"], capture_output=True, text=True)
        for l in r.stdout.splitlines():
            if "review due" in l:
                waiting.append(("review due", l.split()[1].rstrip(":"), l[6:90]))
    for tp in sorted(glob.glob(os.path.join(LAB, "docs", "trials", "*.md"))):
        name = os.path.basename(tp)[:-3]
        if name.startswith("_"):
            continue
        dec = text(tp).split("## Decision")[-1].strip()
        m = re.match(r"(adopt|refuse|repeat):", dec)
        if m:
            d = subprocess.run(["git", "log", "-1", "--format=%cs", "--", tp], cwd=LAB, capture_output=True, text=True).stdout.strip() or datetime.date.today().isoformat()
            out.append((d, "trial " + m.group(1), name, dec[len(m.group(0)):].strip()[:70]))
        else:
            waiting.append(("trial", name, "no decision yet"))
    for key, since, level, detail in standing_alerts(LAB, now):
        waiting.append(("standing alert", key, f"open since {since} ({level}): {detail[:70]}"))
    cw = os.path.join(LAB, "docs", "CHARTER_WAITING.tsv")     # book chapter 61: drafts outside the charter
    if os.path.isfile(cw):
        with open(cw) as fh:
            for ln in fh:
                c = ln.rstrip("\n").split("\t")
                if len(c) >= 4 and c[0] != "utc":
                    waiting.append(("question outside the charter", c[1], f"since {c[0][:10]}, {c[2]}: {c[3][:70]}"))
    return sorted(out, reverse=True), waiting


def main():
    a = sys.argv[1:]
    if a and (a[0] != "--now" or len(a) != 2):
        sys.exit(__doc__)
    now = datetime.datetime.strptime(a[1], "%Y-%m-%dT%H:%M:%SZ") if a else None
    out, waiting = collect(now)
    cur = None
    for d, kind, what, detail in out:
        if week(d) != cur:
            cur = week(d)
            print(f"\n{cur}")
        print(f"  {d}  {kind:<16} {what:<22} {detail}")
    print(f"\n{len(out)} decisions recorded.")
    print("\nWaiting for you:" if waiting else "\nNothing waits for you.")
    for kind, what, detail in waiting:
        print(f"  {kind:<12} {what:<22} {detail}")


if __name__ == "__main__":
    main()
