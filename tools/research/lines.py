"""How every check prints its result lines: a failure always, a pass only when asked (--all).

why: book chapter 4
An agent reads every line a check prints, and a hundred PASS lines bury the one FAIL that matters. So a check prints its
FAIL lines, then how many checks passed, then its last line ("all PASS" or "N FAIL"), which never changes. Add --all to
any check to see every PASS line as well.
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
import sys

ALL = "--all" in sys.argv
if ALL:
    sys.argv.remove("--all")
counts = {"pass": 0, "fail": 0}


def line(ok, what):
    counts["pass" if ok else "fail"] += 1
    if not ok or ALL:
        print(("PASS  " if ok else "FAIL  ") + what)


def passed_note():
    if counts["pass"] and not ALL:
        print(f"({counts['pass']} other checks passed; add --all to list them)")
