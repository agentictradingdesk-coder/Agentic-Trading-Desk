#!/usr/bin/env python3
"""Recount a study's report from its own evidence: rerun every saved command, compare, and check every number.

usage: python3 tools/recount.py work/<study>
why: book chapter 10
Tally's program. What auditors call reperformance and recalculation:
  1. every results/run_NNN.cmd is run again, in a scratch copy of the project with that results file removed, and the
     file it makes must equal the saved one, line for line (a number edited after the run, a program that no longer
     exists or no longer gives the same answer: all fail here);
  2. every row of REPORT.md's table that cites a results file must carry a value that is in that file (a csv file: a
     cell; any other file, a saved printout for instance: a number in its text, dates left out);
  3. every number written in the report's answer must be the value of a row in the table (dates excepted).
It reads the evidence, never the report's own account of it. Prints PASS/FAIL lines; exit 1 on any FAIL.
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
import re
import shutil
import subprocess
import sys
sys.path.insert(0, os.path.dirname(_TOOLFILE))
import lines as checklines  # noqa: E402  (failures always printed, passes only with --all: book chapter 4)
import tempfile
from decimal import Decimal, InvalidOperation

TOOLS = os.path.dirname(_TOOLFILE)
LAB = os.path.realpath(os.path.dirname(TOOLS))
sys.path.insert(0, TOOLS)
from check_report import sections  # noqa: E402
from check_question import table_cells  # noqa: E402

fails = []


def check(ok, what):
    checklines.line(ok, what)
    if not ok:
        fails.append(what)


def dec(x):
    try:
        return Decimal(str(x).strip())
    except (InvalidOperation, ValueError):
        return None


def numbers_in_csv(path):
    """The numbers a cited file holds: a csv file's cells; in any other file (a saved printout), every number in its text,
    dates and names with digits left out, as in the answer."""
    vals = set()
    if not path.endswith(".csv"):
        with open(path, errors="replace") as f:
            text = f.read()
        text = re.sub(r"\b\d{4}-\d{2}(-\d{2})?(T[\d:]+)?\b", " ", text)
        for m in re.finditer(r"(?<![\w.])-?\d+(?:\.\d+)?(?![\w.]*[A-Za-z_\d])", text):
            d = dec(m.group(0))
            if d is not None:
                vals.add(d)
        return vals
    with open(path, newline="") as f:
        for row in csv.reader(f):
            for c in row:
                d = dec(c)
                if d is not None:
                    vals.add(d)
    return vals


def rerun(study_rel, cmd_name, cmd):
    """Run one saved command in a scratch copy; return (ok, message, path of the new file)."""
    tmp = tempfile.mkdtemp(prefix="recount_")
    copy = os.path.join(tmp, "lab")
    # the drills' answer keys and the trash are refused to every agent: copying them would stop Tally's recount
    import team; team.copy_project(LAB, copy, (".git", "__pycache__", ".keys", ".trash"))
    out_rel = os.path.join(study_rel, "results", cmd_name[:-4] + ".csv")
    target = os.path.join(copy, out_rel)
    if os.path.exists(target):
        os.remove(target)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    try:
        r = subprocess.run(["bash", "-c", cmd], cwd=copy, capture_output=True, text=True, timeout=900, env=env)
    except subprocess.TimeoutExpired:
        return tmp, False, "the command did not finish in 15 minutes", None
    if r.returncode != 0:
        return tmp, False, f"the command failed (exit {r.returncode}): {(r.stderr or r.stdout).strip()[-160:]}", None
    if not os.path.isfile(target):
        return tmp, False, f"the command did not make {out_rel}", None
    return tmp, True, "", target


def main():
    if sys.argv[1:2] in (["-h"], ["--help"]):
        print(__doc__)
        return
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    study = os.path.realpath(sys.argv[1])
    if not study.startswith(LAB + os.sep):
        sys.exit(f"the study {study} is not inside the project {LAB}")
    study_rel = os.path.relpath(study, LAB)
    rdir = os.path.join(study, "results")
    cmds = sorted(c for c in os.listdir(rdir) if re.fullmatch(r"run_\d{3}\.cmd", c)) if os.path.isdir(rdir) else []
    check(bool(cmds), f"{study_rel} has saved commands to rerun ({len(cmds)})")
    for c in cmds:
        cmd = open(os.path.join(rdir, c)).read().strip()
        saved = os.path.join(rdir, c[:-4] + ".csv")
        tmp, ok, msg, new = rerun(study_rel, c, cmd)
        try:
            if not ok:
                check(False, f"results/{c}: rerun ({msg})")
                continue
            a = open(saved).read().splitlines() if os.path.isfile(saved) else None
            b = open(new).read().splitlines()
            if a is None:
                check(False, f"results/{c}: the saved {c[:-4]}.csv exists")
                continue
            first = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), None)
            if first is None and len(a) != len(b):
                first = min(len(a), len(b))
            check(first is None, f"results/{c[:-4]}.csv: the rerun gives the same file"
                  + ("" if first is None else f" (first difference at line {first + 1}: saved {a[first] if first < len(a) else '(nothing)'!r}, rerun {b[first] if first < len(b) else '(nothing)'!r})"))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    rp = os.path.join(study, "REPORT.md")
    if not os.path.isfile(rp):
        check(False, f"{study_rel}/REPORT.md exists")
        return finish()
    s, _ = sections(open(rp).read())
    rows = []
    for line in s.get("numbers and where each came from", []):
        cells = table_cells(line)
        if cells and len(cells) == 5 and cells[0] != "name" and not re.fullmatch(r":?-{3,}:?", cells[0]):
            rows.append(cells)
    row_values = set()
    for name, value, unit, f, how in rows:
        v = dec(value)
        if v is not None:
            row_values.add(v)
        if f == "QUESTION.md" or v is None:
            continue
        p = os.path.join(study, f)
        if not os.path.isfile(p):
            check(False, f"row '{name}': its file {f} exists")
            continue
        check(v in numbers_in_csv(p), f"row '{name}': {value} is in {f}")
    answer = "\n".join(s.get("answer", []))
    text = re.sub(r"\b\d{4}-\d{2}(-\d{2})?(T[\d:]+)?\b", " ", answer)         # dates are not numbers to recount
    text = re.sub(r"\b[\w.-]*[A-Za-z_][\w.-]*\d[\w.-]*\b", " ", text)          # names with digits (run_007, v1.0.0)
    text = re.sub(r"\b\d+ tr(?:y|ies)\b", " ", text)                          # the count of tries: check_seal counts it
    for m in re.finditer(r"(?<![\w.])-?\d+(?:\.\d+)?(?![\w])", text):
        d = dec(m.group(0))
        check(d in row_values, f"the answer's {m.group(0)} is the value of a row in the table")
    return finish()


def finish():
    checklines.passed_note()
    print(f"\n{len(fails)} FAIL" if fails else "\nall PASS")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
