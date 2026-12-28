"""The project's own settings, read from team.toml at the project root.

Everything specific to one project lives in team.toml; the checks, the guard and the Skeptic runner read it here, so
that their code is the same in every project made from AI_Team_XX (tools/check_drift.py compares them).
why: book chapter 9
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
import os
import re
import sys
try:
    import tomllib
except ModuleNotFoundError:
    sys.exit("This needs Python 3.11 or newer, and this is " + sys.version.split()[0]
             + ". On a Mac: brew install python, open a new window, and try again.")

ROOT = os.path.dirname(os.path.dirname(_TOOLFILE))
REQUIRED = {
    "project": ["name", "goal"],
    "data": ["working_first", "working_last"],
    "question": ["subject_field", "subjects", "splits", "units", "soft_words_extra"],
    "results": ["subject_column"],
    "crew": ["writes", "forbidden_tools"],
}


def load(root=ROOT):
    """team.toml as a dict. Raises if the file is missing or a required key is absent: every check fails closed."""
    with open(os.path.join(root, "team.toml"), "rb") as f:
        t = tomllib.load(f)
    missing = [f"{sec}.{k}" for sec, keys in REQUIRED.items() for k in keys if k not in t.get(sec, {})]
    if missing:
        raise KeyError("team.toml is missing: " + ", ".join(missing))
    first, last = t["data"]["working_first"], t["data"]["working_last"]
    for m in (first, last):
        if not (isinstance(m, str) and re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", m)):
            raise ValueError(f"team.toml: {m!r} is not a real month (YYYY-MM)")
    if first > last:
        raise ValueError(f"team.toml: working_first {first} comes after working_last {last}")
    return t


def template(root=ROOT):
    """The folder a new project is made from: the empty project beside a lab (starter/kit/), else the project itself."""
    kit = os.path.join(root, "starter", "kit")
    return kit if os.path.isdir(kit) else root


def hold_back_line(root=ROOT):
    """The desk's hold-back line (book Parts 5 and 7), as YYYY-MM-DD: records dated on or after it are never read for a
    question about the past. team.toml [desk] hold_back_line when it is set, else the first day after working_last."""
    t = load(root)
    line = t.get("desk", {}).get("hold_back_line")
    if line is None:
        y, m = map(int, t["data"]["working_last"].split("-"))
        return f"{y + m // 12:04d}-{m % 12 + 1:02d}-01"
    if not (isinstance(line, str) and re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])-01", line)):
        raise ValueError(f"team.toml: [desk] hold_back_line {line!r} is not the first day of a month (YYYY-MM-01)")
    return line


def copy_project(src, dst, ignore_names=()):
    """Copy the project for a run in a scratch folder, without its data folder: the copy's data/ is a link to the project's
    data folder, so no data is copied (the data folder is inside the project and kept out of git)."""
    import shutil
    pat = shutil.ignore_patterns(*ignore_names)
    top = os.path.realpath(src)

    def ign(d, names):
        out = set(pat(d, names))
        if os.path.realpath(d) == top:
            out.add("data")
        return out
    shutil.copytree(src, dst, symlinks=True, ignore=ign)
    data = os.path.join(src, "data")
    if os.path.exists(data):
        os.symlink(os.path.realpath(data), os.path.join(dst, "data"))
