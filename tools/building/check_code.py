#!/usr/bin/env python3
"""Check a Python program against the project's coding rules (docs/CODING.md, C1-C5). Prints FAIL lines; exit 1 on any.

usage: python3 tools/check_code.py <file.py> [<file.py> ...] [--all]
why: book chapter 8
Each rule is one a program can check, read from the code itself (Python's own parser), never from what the code says about
itself. A hook runs this after every edit of a .py file (.claude/hooks/check_code_hook.py), so the agent that wrote the code
reads the failure at once. Rules a parser cannot check are not here: how much memory a run takes is tools/run_budget.py's.
  C1 it compiles
  C2 every open() is inside a with-statement, so the file is closed even when the program fails
  C3 no bare "except:" and no "except Exception: pass": an error is never swallowed
  C4 no "while True" without a break: every loop has a way out
  C5 every read of a table names its columns (usecols= or columns=): a program reads what it needs, not everything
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
import ast
import os
import sys

sys.path.insert(0, os.path.dirname(_TOOLFILE))
import lines as checklines  # noqa: E402

READERS = {"read_csv": ("usecols",), "read_parquet": ("columns",), "read_table": ("usecols", "columns"), "read_feather": ("columns",)}        # two libraries have a read_table


def problems(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        src = f.read()
    try:
        tree = ast.parse(src, filename=path)
    except SyntaxError as e:
        return [("C1", e.lineno or 0, f"does not compile: {e.msg}")]
    out = []
    own = {node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)}      # a read_table() of its own is not the library's
    in_with = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.With, ast.AsyncWith)):
            for item in node.items:
                for sub in ast.walk(item.context_expr):
                    in_with.add(id(sub))
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            f = node.func
            name = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else ""
            if name == "open" and id(node) not in in_with:
                out.append(("C2", node.lineno, "open() outside a with-statement: the file may stay open"))
            if name in READERS and not (isinstance(f, ast.Name) and name in own):
                kw = {k.arg for k in node.keywords}
                if not kw.intersection(READERS[name]):
                    out.append(("C5", node.lineno, f"{name}() without {'= or '.join(READERS[name])}=: it reads every column"))
        if isinstance(node, ast.ExceptHandler):
            if node.type is None:
                out.append(("C3", node.lineno, "a bare 'except:' catches every error, even a stop"))
            elif (isinstance(node.type, ast.Name) and node.type.id in ("Exception", "BaseException")
                  and len(node.body) == 1 and isinstance(node.body[0], ast.Pass)):
                out.append(("C3", node.lineno, f"'except {node.type.id}: pass' swallows every error"))
        if isinstance(node, ast.While) and isinstance(node.test, ast.Constant) and node.test.value is True:
            breaks = [n for n in ast.walk(node) if isinstance(n, (ast.Break, ast.Return, ast.Raise))]
            if not breaks:
                out.append(("C4", node.lineno, "'while True' with no break, return or raise: the loop has no way out"))
    return out


def main():
    files = [a for a in sys.argv[1:] if a.endswith(".py")]
    if not files:
        sys.exit(__doc__)
    bad = 0
    for p in files:
        found = problems(p)
        for rule in ("C1", "C2", "C3", "C4", "C5"):
            hits = [x for x in found if x[0] == rule]
            for _, ln, msg in hits:
                checklines.line(False, f"{p}:{ln} {rule} {msg} (docs/CODING.md)")
            if not hits:
                checklines.line(True, f"{p} {rule}")
        bad += len(found)
    checklines.passed_note()
    print("all PASS" if not bad else f"{bad} FAIL")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
