#!/usr/bin/env python3
"""Check a results CSV has the shape Tally's recount reads. Prints PASS/FAIL lines; exit 1 on any FAIL.

usage: python3 tools/check_results.py work/<study>/results/run_NNN.csv
why: book chapter 4 (S3).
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
import sys
sys.path.insert(0, os.path.dirname(_TOOLFILE))
import lines as checklines  # noqa: E402  (failures always printed, passes only with --all: book chapter 4)

sys.path.insert(0, os.path.dirname(_TOOLFILE))
import team  # noqa: E402

CFG = team.load()
SUBJ = CFG["results"]["subject_column"]
COLUMNS = ["study", SUBJ, "month", "measure", "value", "unit", "n_events", "source"]
SUBJECTS = set(CFG["question"]["subjects"]) | {"ALL"}
UNITS = set(CFG["question"]["units"])


def main():
    if sys.argv[1:2] in (["-h"], ["--help"]):
        print(__doc__)
        return
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    path = sys.argv[1]
    lab = os.path.dirname(os.path.dirname(_TOOLFILE))
    fails = []

    def check(ok, what):
        checklines.line(ok, what)
        if not ok:
            fails.append(what)

    check(re.search(r"results/run_\d{3}\.csv$", path) is not None, "file is named results/run_NNN.csv")
    with open(path, newline="") as fh:
        rows = list(csv.reader(fh))
    check(bool(rows) and rows[0] == COLUMNS, f"columns are exactly {','.join(COLUMNS)}")
    if not rows or rows[0] != COLUMNS:
        checklines.passed_note()
        print(f"\n{len(fails)} FAIL")
        sys.exit(1)
    body = rows[1:]
    check(bool(body), f"the file has rows ({len(body)})")
    for i, r in enumerate(body, start=2):
        if len(r) != len(COLUMNS):
            check(False, f"line {i}: {len(r)} cells, expected {len(COLUMNS)}")
            continue
        d = dict(zip(COLUMNS, r))
        check(d[SUBJ] in SUBJECTS, f"line {i}: {SUBJ} '{d[SUBJ]}' is one of {sorted(SUBJECTS)}")
        check(re.fullmatch(r"\d{4}-\d{2}|ALL", d["month"]) is not None, f"line {i}: month '{d['month']}' is YYYY-MM or ALL")
        check(d["unit"] in UNITS, f"line {i}: unit '{d['unit']}' is one of {sorted(UNITS)}")
        ok_n = re.fullmatch(r"\d+", d["n_events"]) is not None
        check(ok_n, f"line {i}: n_events '{d['n_events']}' is a whole number")
        if ok_n:
            if d["value"] == "":
                check(d["n_events"] == "0", f"line {i}: an empty value has n_events 0 (unknown, not zero)")
            else:
                check(re.fullmatch(r"-?\d+(\.\d+)?", d["value"]) is not None, f"line {i}: value '{d['value']}' is a number")
        check(bool(d["source"]) and os.path.exists(os.path.join(lab, d["source"])), f"line {i}: source '{d['source']}' exists")
    cmd = re.sub(r"\.csv$", ".cmd", path)
    check(os.path.isfile(cmd), "the command that made the file is saved next to it (.cmd)")
    checklines.passed_note()
    print(f"\n{len(fails)} FAIL" if fails else "\nall PASS")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
