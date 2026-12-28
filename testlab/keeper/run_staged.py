#!/usr/bin/env python3
"""Run a test on a copy, with the staged file in place (lab owner, TESTLAB seat, 9 Dec 2026; testlab/PROCEDURE_CHANGE_V1.md).

  python3 testlab/keeper/run_staged.py <live file, from the team folder> [--with <path> ...] -- <test command ...>

Copies the live file's folder (its first two levels, as tools/proc or docs/procedures) to a fresh folder COPY/<same path>,
puts $STAGED (set by lab_install.py: the staged file, or the live one for the "fails before" run) over the file there, and
runs the command from the team folder with every {COPY} replaced by COPY. --with copies more (a file or a folder the code reads
from the team folder, e.g. team.toml). Exit: the command's. The copy is removed after."""
import os
import shutil
import subprocess
import sys
import tempfile

TEAM = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main(a):
    extra = []
    while len(a) > 2 and a[1] == "--with":
        extra.append(a[2])
        a = [a[0]] + a[3:]
    if len(a) < 3 or a[1] != "--" or not os.environ.get("STAGED"):
        print(__doc__)
        return 2
    rel = os.path.relpath(os.path.abspath(os.path.join(TEAM, a[0])), TEAM)
    top = os.path.join(*rel.split(os.sep)[:2]) if rel.count(os.sep) >= 2 else os.path.dirname(rel)
    T = tempfile.mkdtemp(prefix="staged_")
    try:
        shutil.copytree(os.path.join(TEAM, top), os.path.join(T, top), ignore=shutil.ignore_patterns("__pycache__", "*.pre_*"))
        for x in extra:
            src, dst = os.path.join(TEAM, x), os.path.join(T, x)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            (shutil.copytree if os.path.isdir(src) else shutil.copy2)(src, dst)
        shutil.copy2(os.environ["STAGED"], os.path.join(T, rel))
        cmd = [x.replace("{COPY}", T) for x in a[2:]]
        return subprocess.run(cmd, cwd=TEAM).returncode
    finally:
        shutil.rmtree(T, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
