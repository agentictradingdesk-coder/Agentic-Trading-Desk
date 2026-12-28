#!/usr/bin/env python3
"""What the desk knows: a register of findings made only from the referee's openings, each in force until a later
opening retires it, and a check that a report cites only findings in force.

usage: python3 tools/findings.py add work/<study>                    the owner, after the referee: the opening becomes a finding
       python3 tools/findings.py retire F00N --by work/<study> --why "<one line>"   a later opening contradicts it
       python3 tools/findings.py check work/<study>                  the study's REPORT.md and PLAN.md cite only findings in force
       python3 tools/findings.py check work/_drafts/<name>           a drafted question (DRAFT_QUESTION.md, WHY.md) likewise
       python3 tools/findings.py list                                every finding, its status and what replaced it
why: book chapter 42
A desk that keeps no memory tries the same idea twice; a desk that keeps the wrong memory spreads its errors. A research
system for trading agents found that one leaky success, kept as a precedent, was copied into later work. So the
register holds only what the referee decided on the held-back months (docs/FINAL_TESTS.md), never what a study said
about itself: a PASS becomes a finding in force ("this holds"), a FAIL a finding in force of the other kind ("tried, did
not hold"). Each keeps the kind of verdict it was: held-back months read (a PASS, or a FAIL by the bar or the chance
line), held-back months not read (a luck FAIL on the working months, with both its conditions: the corrected chance and
the uplift without the best days), or held-back months opened with no score (no cases, a count or a walk that failed,
a skill of nan): that opening is spent, not evidence, and says so: it tells nothing about whether the idea holds.
Nothing is deleted. A finding a later opening contradicts is retired, with the study that retired it and why, and stays
in the register as retired. Only a later opening retires: the finding's own study, and a study whose opening comes before
the finding's in docs/FINAL_TESTS.md, are refused (the owner's call of 3 Dec 2026 on the review of book Part 5, L-10.2). A report, a plan or a drafted question may name findings by their id (F001); check refuses
a name that is not in the register and a finding that is retired. A reason is one line: a line break would split the
register's row. The register is docs/FINDINGS.md, written only by this program, run by the owner: agents may not write the
register nor run add or retire (.claude/settings.json, checked by tools/check_setup.py; the owner's call of 3 Dec 2026,
L-10.4). check and list are for everyone.
2026-12-03 (review of book Part 5, L-10.1): before this date a FAIL with no score read like any other FAIL, "tried, did
not hold".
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
import datetime
import os
import re
import sys

sys.path.insert(0, os.path.dirname(_TOOLFILE))
import final_test  # noqa: E402
import team  # noqa: E402

LAB = os.path.realpath(team.ROOT)
REG = os.path.join(LAB, "docs", "FINDINGS.md")
HEAD = ("# Findings\n\nWhat the desk knows: one line per opening of the held-back months (docs/FINAL_TESTS.md), written by "
        "tools/findings.py only. A finding is in force until a later opening retires it; nothing is deleted.\n\n"
        "| id | date (UTC) | study | what was put to the referee | result | status | retired by | why |\n"
        "|---|---|---|---|---|---|---|---|\n")
ROW = re.compile(r"^\| (F\d{3}) \| (.*?) \| (.*?) \| (.*?) \| (PASS|FAIL) \| (in force|retired) \| (.*?) \| (.*?) \|$")


def read():
    if not os.path.isfile(REG):
        return []
    return [m.groups() for m in (ROW.match(l) for l in open(REG).read().splitlines()) if m]


def write(rows):
    with open(REG, "w") as fh:
        fh.write(HEAD + "".join("| " + " | ".join(r) + " |\n" for r in rows))


def openings(study):
    if not os.path.isfile(final_test.LEDGER):
        return []
    return [l for l in open(final_test.LEDGER).read().splitlines() if f"| {study} |" in l]


def verdict_kind(value):
    """What kind of verdict a book row is, from its value cell: whether the held-back months were read, and scored."""
    v = value.strip()
    if v.startswith("luck"):
        return "held-back months not read (luck)"
    try:
        x = float(v.split()[0])
    except (ValueError, IndexError):
        x = None
    if x is not None and x == x and abs(x) != float("inf"):
        return "held-back months read"
    return "held-back months opened, no score: the opening is spent, not evidence"


def add(study_dir):
    study = os.path.basename(os.path.realpath(study_dir))
    lines = openings(study)
    if not lines:
        sys.exit(f"REFUSED: {study} has no opening in docs/FINAL_TESTS.md: only the referee's verdicts become findings")
    rows = read()
    if any(r[2] == study for r in rows):
        sys.exit(f"REFUSED: {study} is in the register already")
    cells = [c.strip() for c in lines[-1].strip("|").split("|")]
    what = f"{cells[2]}: {cells[3]} {cells[4]}, bar {cells[5]}, value {cells[6]}; {verdict_kind(cells[6])}"
    fid = f"F{len(rows) + 1:03d}"
    rows.append((fid, cells[0], study, what.replace("|", "/"), cells[7], "in force", "", ""))
    write(rows)
    print(f"{fid}: {study}, {cells[7]}, in force")


def place(study):
    """Where the study's last opening stands in the book of openings (its line number), or None."""
    if not os.path.isfile(final_test.LEDGER):
        return None
    at = [i for i, l in enumerate(open(final_test.LEDGER).read().splitlines()) if f"| {study} |" in l]
    return at[-1] if at else None


def retire(fid, by, why):
    rows = read()
    by_study = os.path.basename(os.path.realpath(by))
    if not openings(by_study):
        sys.exit(f"REFUSED: {by_study} has no opening: only a referee's verdict can retire a finding")
    if not why.strip():
        sys.exit("REFUSED: say why in one line")
    if "\n" in why or "\r" in why:
        sys.exit("REFUSED: say why in one line: a line break would split the register's row, and the next write would lose it")
    target = next((r for r in rows if r[0] == fid), None)
    if target is None:
        sys.exit(f"REFUSED: no finding {fid}")
    if target[5] == "retired":
        sys.exit(f"REFUSED: {fid} is retired already")
    if by_study == target[2]:
        sys.exit(f"REFUSED: {fid} is {by_study}'s own finding: a study cannot retire its own; only a later study's opening can")
    mine, theirs = place(target[2]), place(by_study)
    if mine is None or theirs <= mine:
        sys.exit(f"REFUSED: {by_study} was opened before {target[2]}, whose opening made {fid} (docs/FINAL_TESTS.md): only a "
                 "later study's opening can retire a finding")
    out = [r[:5] + ("retired", by_study, why.replace("|", "/")) if r[0] == fid else r for r in rows]
    write(out)
    print(f"{fid} retired by {by_study}")


def check(study_dir):
    rows = {r[0]: r for r in read()}
    fails = []
    for name in ("REPORT.md", "PLAN.md", "DRAFT_QUESTION.md", "WHY.md"):
        p = os.path.join(study_dir, name)
        if not os.path.isfile(p):
            continue
        for fid in sorted(set(re.findall(r"\bF\d{3}\b", open(p).read()))):
            if fid not in rows:
                fails.append(f"{name} cites {fid}, which is not in docs/FINDINGS.md")
            elif rows[fid][5] == "retired":
                fails.append(f"{name} cites {fid}, retired by {rows[fid][6]}: {rows[fid][7]}")
    for f in fails:
        print("FAIL  " + f)
    print("PASS  every finding cited is in force" if not fails else f"{len(fails)} problem(s)")
    return not fails


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "add" and len(a) == 2:
        add(a[1])
    elif a[0] == "retire" and "--by" in a and "--why" in a:
        retire(a[1], a[a.index("--by") + 1], a[a.index("--why") + 1])
    elif a[0] == "check" and len(a) == 2:
        sys.exit(0 if check(os.path.realpath(a[1])) else 1)
    elif a[0] == "list":
        for r in read():
            print(" | ".join(r))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
