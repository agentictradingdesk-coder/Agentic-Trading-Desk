#!/usr/bin/env python3
"""One home for every program: tools/<folder>/<name>, and one link to it, tools/<name>, so every document can say tools/<name>.

usage: python3 tools/building/pointers.py check    PASS or FAIL lines, exit 1 on any FAIL
       python3 tools/building/pointers.py fix      add the links that are missing (it never replaces a real file)
       python3 tools/building/pointers.py names    the programs our own documents name that are not in this copy
why: book chapter 7
  P1 every program in a folder below has its link in tools/
  P2 every link in tools/ leads to a file that exists
  P3 no program is a real file in both places: one of the two is an old copy, and nobody knows which one runs
  P4 no name is used in two folders, because a link can lead to one of them only
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
TOOLS = os.path.join(ROOT, "tools")
FOLDERS = ("crew", "disk", "data", "research", "models", "trading", "screens", "building")
DOCS = ("*.md", "*.toml", "docs/*.md", "docs/*.toml", "docs/*.tsv", "docs/*/*.md", "tools/*/*.py", "tools/*/*.sh", "tools/cards/*.md",
        "prompts/*.md", "ops/*.toml", ".claude/*/*.md", ".claude/*/*/*.md", ".claude/hooks/*.py")
NAMED = re.compile(r"(?<![\w/~.-])(tools/[\w/-]+\.(?:py|sh))\b")


def programs():
    """{name: [folders that hold it]} for every program and word list in the folders."""
    out = {}
    for d in FOLDERS:
        for p in sorted(p for kind in ("*.py", "*.sh", "*.txt") for p in glob.glob(os.path.join(TOOLS, d, kind))):     # .txt: word lists
            if not os.path.islink(p):
                out.setdefault(os.path.basename(p), []).append(d)
    return out


def look():
    """(fail lines, links to add) as the folder stands now."""
    fails, add = [], []
    for name, dirs in sorted(programs().items()):
        top = os.path.join(TOOLS, name)
        if len(dirs) > 1:
            fails.append(f"P4 {name} is in {' and '.join('tools/' + d for d in dirs)}")
        elif os.path.islink(top):
            continue
        elif os.path.exists(top):
            same = open_same(top, os.path.join(TOOLS, dirs[0], name))
            fails.append(f"P3 tools/{name} and tools/{dirs[0]}/{name} are both real files, {'the same' if same else 'and they differ'}")
        else:
            add.append((name, dirs[0]))
            fails.append(f"P1 tools/{name} is missing: it should lead to {dirs[0]}/{name}")
    for p in sorted(glob.glob(os.path.join(TOOLS, "*"))):
        if os.path.islink(p) and not os.path.exists(p):
            fails.append(f"P2 tools/{os.path.basename(p)} leads nowhere ({os.readlink(p)})")
    return fails, add


def open_same(a, b):
    with open(a, "rb") as x, open(b, "rb") as y:
        return x.read() == y.read()


def names():
    """{program named in a document: the documents that name it} for the programs that are not here."""
    out = {}
    for pat in DOCS:
        for p in glob.glob(os.path.join(ROOT, pat)):
            with open(p, encoding="utf-8", errors="replace") as h:
                text = h.read()
            for n in set(NAMED.findall(text)):
                if not os.path.exists(os.path.join(ROOT, n)):
                    out.setdefault(n, set()).add(os.path.relpath(p, ROOT))
    return out


def main():
    a = sys.argv[1:]
    if a == ["names"]:
        miss = names()
        for n in sorted(miss):
            print(f"{n}: named in {len(miss[n])}, for example {sorted(miss[n])[0]}")
        print(f"{len(miss)} programs are named and not here")
        return 1 if miss else 0
    if a not in (["check"], ["fix"]):
        print(__doc__)
        return 0 if a in ([], ["-h"], ["--help"]) else 2
    if a == ["fix"]:
        for name, d in look()[1]:
            os.symlink(os.path.join(d, name), os.path.join(TOOLS, name))
            print(f"added tools/{name} -> {d}/{name}")
    fails, _ = look()
    for x in fails:
        print("FAIL", x)
    if not fails:
        print(f"PASS {len(programs())} programs, each with one home and one link")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
