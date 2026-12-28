#!/usr/bin/env python3
"""Run every command of a page and compare what comes out with what the page says comes out.

usage: python3 tools/run_page.py docs/TRY_IT.md [--keep]
why: book chapter 54 (a page that nobody runs goes wrong without a sound)
A page holds blocks of commands (```sh) and, after a block, what to expect (```text). This program copies the project into a
new folder, so nothing here is touched, runs the blocks in order as one person would (a "cd" lasts until the next one), and
looks for each expected line in the output, in order. "…" in an expected line stands for anything. A block marked
"sh shown-only" is not run. Every command must end with 0, unless the text after it holds the word FAIL or RED; in a block marked
"sh says-no" the last command must end with something else, because the program refuses it.
Exit 0 when the page is true, 1 when it is not, 2 when the page cannot be read. --keep leaves the folder and prints it.
"""
import os as _os, sys as _sys
_REAL = _os.path.abspath(__file__)
if _os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = _os.path.normpath(_os.path.join(_os.path.dirname(_REAL), _os.readlink(_REAL)))
import os
import re
import shutil
import subprocess
import sys
import tempfile

DESK = os.path.dirname(os.path.dirname(os.path.dirname(_REAL)))
BLOCK = re.compile(r"^```(\w+)([^\n]*)\n(.*?)^```\s*$", re.M | re.S)
MINUTES = 5


def blocks(text):
    """[(the commands, the lines to expect, whether it must say no)] in the page's order."""
    out = []
    for kind, more, body in BLOCK.findall(text):
        if kind == "sh" and "shown-only" not in more:
            out.append((body.strip(), [], "says-no" in more))
        elif kind == "text" and out:
            out[-1][1].extend(x for x in body.splitlines() if x.strip())
    return out


def missing(expected, output):
    """The first expected line the output does not hold after the one before it, or None."""
    lines, at = output.splitlines(), 0
    for want in expected:
        parts = [re.escape(p.strip()) for p in want.split("…") if p.strip()]
        found = next((i for i in range(at, len(lines)) if re.search(".*".join(parts), lines[i])), None)
        if found is None:
            return want
        at = found + 1
    return None


def main():
    args = [a for a in sys.argv[1:] if a != "--keep"]
    if len(args) != 1 or args[0].startswith("-"):
        print(__doc__.split("\n\n")[1], file=sys.stderr)
        return 2
    try:
        with open(args[0], encoding="utf-8") as fh:
            todo = blocks(fh.read())
    except OSError as e:
        print(f"run_page: {e}", file=sys.stderr)
        return 2
    if not todo:
        print("run_page: the page has no commands to run", file=sys.stderr)
        return 2
    top = os.path.realpath(tempfile.mkdtemp(prefix="run_page_"))
    here, wrong = os.path.join(top, "project"), 0
    shutil.copytree(DESK, here, symlinks=True, ignore=shutil.ignore_patterns(".git", "__pycache__"))
    before, where = here, os.path.join(top, "where")
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    try:
        for commands, expected, says_no in todo:
            first = commands.splitlines()[0]
            script = f'cd "{here}" && OLDPWD="{before}" && set -e\n{commands}\nprintf "%s\\n%s\\n" "$PWD" "$OLDPWD" > "{where}"\n'
            script = script.replace('\nprintf "', '\ncode=$?\nprintf "', 1) + "exit $code\n"
            fails_ok = says_no or any(re.search(r"\b(FAIL|RED|BREACHED)\b", x) for x in expected)
            script = script.replace("set -e\n", "\n") if fails_ok else script
            r = subprocess.run(["bash", "-c", script], capture_output=True, text=True, env=env, timeout=MINUTES * 60, check=False)
            gone = missing(expected, r.stdout + r.stderr)
            ok = gone is None and (r.returncode == 0 or fails_ok) and not (says_no and r.returncode == 0)
            wrong += not ok
            print(f"{'PASS' if ok else 'FAIL'}  {first}" + (f" (and {len(commands.splitlines()) - 1} more)" if "\n" in commands else ""))
            if not ok:
                print(f"      {'the page expects: ' + gone if gone else 'it ended with ' + str(r.returncode)}")
                print("      " + (r.stdout + r.stderr)[-600:].replace("\n", "\n      "))
            if os.path.isfile(where):
                with open(where) as fh:
                    here, before = fh.read().splitlines()[:2]
    finally:
        if "--keep" in sys.argv:
            print(f"kept: {top}")
        else:
            shutil.rmtree(top, ignore_errors=True)
    print("the page is true" if not wrong else f"{wrong} of {len(todo)} blocks do not do what the page says")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
