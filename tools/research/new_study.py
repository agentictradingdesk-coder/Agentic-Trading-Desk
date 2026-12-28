#!/usr/bin/env python3
"""Create a new study folder from work/_template (the owner runs this, because QUESTION.md holds the owner's words).

usage: python3 tools/new_study.py <study-name>
why: book chapter 5.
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
import datetime, os, shutil, sys

lab = os.path.dirname(os.path.dirname(_TOOLFILE))
import re
name = sys.argv[1] if len(sys.argv) == 2 else sys.exit("usage: new_study.py <study-name>")
if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", name):
    sys.exit("usage: new_study.py <study-name>   (lowercase letters, digits, - and _; for example first-question)")
dst = os.path.join(lab, "work", name)
if os.path.exists(dst):
    sys.exit(f"exists already: {dst}")
shutil.copytree(os.path.join(lab, "work", "_template"), dst)
now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")
p = os.path.join(dst, "PROGRESS.md")
s = open(p).read().replace("<study>", name).replace("<YYYY-MM-DD HH:MM> <agent>: study created.", f"{now} owner: study created.")
open(p, "w").write(s)
for f in ["REPORT.md", "QUESTION.md", "CLOSE.md", "PROPOSAL.md", "THREAD.md"]:
    r = os.path.join(dst, f)
    txt = open(r).read()                     # read first: opening for writing empties the file
    open(r, "w").write(txt.replace("<study>", name))
print(f"created {dst}: now write QUESTION.md in your own words, then run: python3 tools/check_question.py work/{name}")
