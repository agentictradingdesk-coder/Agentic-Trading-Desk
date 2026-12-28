#!/usr/bin/env python3
"""Take one piece of the starter kit into a project that exists already, without touching anything that is there.

usage: python3 import_piece.py list                                  the pieces in groups, one line each
       python3 import_piece.py show <piece>                          its files, its settings, and what you have to fit
       python3 import_piece.py <piece> [<piece> ...] --into <folder>            what would happen (nothing is written)
       python3 import_piece.py <piece> [<piece> ...] --into <folder> --write    copy it, then run each piece's own check
       python3 import_piece.py update --into <folder> [--write]      newer files of the kit, for the pieces taken before
       python3 import_piece.py page [--write]                        kit/docs/PROGRAMS.md: every program of the kit, one line each
why: book chapters 9 and 19: general programs, one settings page, and nothing about a project inside a program.
A file that is already there and is not the same is never changed: it is listed as IN THE WAY, and you join the two by hand.
team.toml: a missing page is written whole, a missing section is added at its end, a section that is there stays as it is.
What was copied is written down in <folder>/.starter_kit.json, so that update can tell a file you changed (left alone and
listed) from one you did not (replaced by the newer one).
exit 0 done, 2 a wrong command, 3 something is in the way, 4 a check did not pass
"""
import ast
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
try:
    import tomllib
except ModuleNotFoundError:
    sys.exit("This needs Python 3.11 or newer, and this is " + sys.version.split()[0]
             + ". On a Mac: brew install python, open a new window, and try again.")

HERE = os.path.dirname(os.path.realpath(__file__))
KIT = os.path.join(HERE, "kit")
RECORD = ".starter_kit.json"


def pieces():
    with open(os.path.join(HERE, "pieces.toml"), "rb") as fh:
        return {p["name"]: p for p in tomllib.load(fh)["piece"]}


def first_words(rel):
    """What a program says it does: the first sentence of its own first lines."""
    source = text(os.path.join(KIT, rel))
    if rel.endswith(".py"):
        said = (ast.get_docstring(ast.parse(source)) or "").split("\n\n")[0]
    else:
        said = " ".join(x.lstrip("# ") for x in source.splitlines()[1:6] if x.startswith("#"))
    said = re.sub(r"^[a-z_]+\.py: ", "", " ".join(said.split()))
    said = re.split(r"(?<=[a-z0-9)])\.(?= [A-Z]|$)|\.? usage: ", said)[0]
    return re.sub(r" \((card|book|lab owner)[^)]*\)", "", said).rstrip(".")


def programs_page():
    """docs/PROGRAMS.md of a new project: every program in groups, one line each."""
    with open(os.path.join(HERE, "pieces.toml"), "rb") as fh:
        page = tomllib.load(fh)
    out, seen = ["# The programs of this project", "", "Every program, in groups, one line each: what it says itself in its first lines. Start any of them with no words after",
                 "its name to read how it is used. Only Python is needed. Which chapter of the book tells why is behind each group.", ""], set()
    for p in [dict(page["whole"], name="the whole project")] + page["piece"]:
        rows = [f for f in files_of(p) if f.startswith("tools/") and f.endswith((".py", ".sh")) and f not in seen]
        if rows:
            seen |= set(rows)
            out += [f"## {p['name'][0].upper()}{p['name'][1:]}: {p['what']}", "", f"Book: {p['chapters']}", ""]
            out += [f"- `{f}`: {first_words(f)}" for f in rows] + [""]
    return "\n".join(out).rstrip("\n") + "\n"


def page(write):
    where = os.path.join(KIT, "docs", "PROGRAMS.md")
    new = programs_page()
    if write:
        put(where, new)
        print(f"wrote {where}")
        return 0
    same = text(where) == new
    print("PASS  the page is what the programs say" if same else "FAIL  the page is old: python3 import_piece.py page --write")
    return 0 if same else 4


def with_needs(names, known):
    """The pieces asked for and every piece they need, each once, the needed ones first."""
    out = []

    def add(name):
        for need in known[name]["needs"]:
            add(need)
        if name not in out:
            out.append(name)
    for name in names:
        add(name)
    return out


def files_of(p):
    out = []
    for pattern in p["files"]:
        found = sorted(f for f in glob.glob(os.path.join(KIT, pattern), include_hidden=True) if os.path.isfile(f))
        if not found:
            raise FileNotFoundError(f"piece {p['name']}: the kit has no {pattern}")
        out += [os.path.relpath(f, KIT) for f in found]
    return out


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def text(path):
    if not os.path.isfile(path):
        return ""
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def put(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(content)


# ---------- the settings page ----------
def sections(page):
    """{top name: its text} of a settings page: every [name], [name.sub] and [[name.sub]] block with the comments above it."""
    out, name, held = {}, None, []
    for line in page.splitlines(keepends=True):
        head = re.match(r"^\[\[?([A-Za-z0-9_-]+)", line)
        if head:
            name = head.group(1)
            out[name] = out.get(name, "") + "".join(held) + line
            held = []
        elif line.startswith("#") or not line.strip():
            held.append(line)               # a comment belongs to the block below it
        elif name:
            out[name] += "".join(held) + line
            held = []
    return out


def settings_to_add(names, known, target):
    want = [s for n in names for s in known[n]["settings"]]
    page = text(os.path.join(target, "team.toml"))
    have = tomllib.loads(page) if page else {}
    kit = sections(text(os.path.join(KIT, "team.toml")))
    return {s: kit[s] for s in dict.fromkeys(want) if s not in have}


def ignore_to_add(names, known, target):
    have = {x.strip() for x in text(os.path.join(target, ".gitignore")).splitlines()}
    return [x for x in dict.fromkeys(x for n in names for x in known[n]["ignore"]) if x not in have]


# ---------- the copy ----------
def plan(names, known, target):
    """(files to copy, files that are the same already, files in the way), each a list of paths."""
    new, same, blocked = [], [], []
    for rel in dict.fromkeys(f for n in names for f in files_of(known[n])):
        there = os.path.join(target, rel)
        if not os.path.lexists(there):
            new.append(rel)
        elif os.path.isfile(there) and sha(there) == sha(os.path.join(KIT, rel)):
            same.append(rel)
        else:
            blocked.append(rel)
    return new, same, blocked


def copy(rel, target):
    there = os.path.join(target, rel)
    os.makedirs(os.path.dirname(there), exist_ok=True)
    shutil.copy2(os.path.join(KIT, rel), there)        # a link in the kit becomes the file itself


def record(target):
    p = os.path.join(target, RECORD)
    return json.loads(text(p)) if os.path.isfile(p) else {"pieces": [], "files": {}}


def write_record(target, names, copied):
    r = record(target)
    r["pieces"] = list(dict.fromkeys(r["pieces"] + names))
    r["files"].update({rel: sha(os.path.join(target, rel)) for rel in copied})
    put(os.path.join(target, RECORD), json.dumps(r, indent=1, sort_keys=True) + "\n")


def run_checks(names, known, target):
    bad = 0
    for n in (x for x in names if known[x]["check"]):
        command = [sys.executable if x == "{python}" else x for x in known[n]["check"]]
        try:
            r = subprocess.run(command, cwd=target, capture_output=True, text=True, timeout=120, stdin=subprocess.DEVNULL)
            words = (r.stdout + r.stderr).strip().splitlines()[-1:]
            ok = r.returncode in known[n].get("check_exit", [0]) and "Traceback (most recent call last)" not in r.stderr      # a crash ends with 1 too
        except (OSError, subprocess.TimeoutExpired) as e:
            ok, words = False, [str(e)]
        bad += not ok
        print(f"{'PASS' if ok else 'FAIL'}  {n}: {' '.join(known[n]['check'])}" + ("" if ok else f": {' '.join(words)[:300]}"))
    return bad


def take(asked, target, write):
    known = pieces()
    wrong = [n for n in asked if n not in known]
    if wrong or not asked:
        print(f"no piece named {', '.join(wrong) or '(none given)'}: one of {', '.join(known)}", file=sys.stderr)
        return 2
    if not os.path.isdir(target):
        print(f"{target} is not a folder", file=sys.stderr)
        return 2
    names = with_needs(asked, known)
    new, same, blocked = plan(names, known, target)
    add, ignore = settings_to_add(names, known, target), ignore_to_add(names, known, target)
    extra = [n for n in names if n not in asked]
    print(f"{', '.join(asked)}" + (f", with {', '.join(extra)} (needed)" if extra else "") + f" into {target}")
    print(f"  {len(new)} files to copy, {len(same)} there already and the same, {len(blocked)} in the way")
    for rel in blocked:
        print(f"  IN THE WAY  {rel}: yours stays; the kit's is {os.path.join(KIT, rel)}")
    if add:
        print("  team.toml: " + ("a new page" if not os.path.isfile(os.path.join(target, "team.toml")) else "added at its end") + f" with {', '.join(add)}")
    if ignore:
        print(f"  .gitignore: {len(ignore)} lines added")
    if write:
        for rel in new:
            copy(rel, target)
        page = text(os.path.join(target, "team.toml"))
        if add:
            title = "" if page else "# The one settings page of this project: every program in tools/ reads it (book chapter 9).\n\n"
            put(os.path.join(target, "team.toml"), title + (page.rstrip("\n") + "\n\n" if page else "") + "\n".join(x.strip("\n") + "\n" for x in add.values()))
        if ignore:
            old = text(os.path.join(target, ".gitignore"))
            put(os.path.join(target, ".gitignore"), (old.rstrip("\n") + "\n" if old else "") + "\n".join(ignore) + "\n")
        write_record(target, names, new + same)
    print("  yours to fit:" if any(known[n]["fit"] for n in names) else "  nothing to fit")
    for n in names:
        for f in known[n]["fit"]:
            print(f"    {n}: {f}")
    if not write:
        print("nothing was written: add --write to do it")
        return 3 if blocked else 0
    bad = run_checks(names, known, target)
    return 4 if bad else 3 if blocked else 0


def update(target, write):
    r = record(target)
    if not r["pieces"]:
        print(f"no piece was taken into {target} with this program ({RECORD})", file=sys.stderr)
        return 2
    known = pieces()
    newer, yours, gone = [], [], []
    for rel in dict.fromkeys(f for n in r["pieces"] for f in files_of(known[n])):
        there, now = os.path.join(target, rel), sha(os.path.join(KIT, rel))
        if not os.path.isfile(there):
            gone.append(rel)
        elif sha(there) == now:
            continue
        elif sha(there) == r["files"].get(rel):
            newer.append(rel)
        else:
            yours.append(rel)
    for rel in newer:
        print(("updated  " if write else "newer    ") + rel)
        if write:
            copy(rel, target)
    for rel in yours:
        print(f"YOURS    {rel}: you changed it, so it stays; the kit's is {os.path.join(KIT, rel)}")
    for rel in gone:
        print(f"MISSING  {rel}: take its piece again to get it back")
    if write:
        write_record(target, r["pieces"], newer)
    print(f"{len(newer)} newer, {len(yours)} changed by you, {len(gone)} missing" + ("" if write or not newer else "; nothing was written: add --write"))
    return 3 if yours or gone else 0


def show(name):
    known = pieces()
    if name not in known:
        print(f"no piece named {name}: one of {', '.join(known)}", file=sys.stderr)
        return 2
    p = known[name]
    print(f"{name}: {p['what']}\nbook chapters {p['chapters']}")
    print("needs: " + (", ".join(p["needs"]) or "nothing else") + "\nsettings in team.toml: " + (", ".join(p["settings"]) or "none"))
    print("files:\n  " + "\n  ".join(files_of(p)))
    print("yours to fit:\n  " + ("\n  ".join(p["fit"]) or "nothing"))
    return 0


def main(a):
    if a == ["list"]:
        known = pieces()
        with open(os.path.join(HERE, "pieces.toml"), "rb") as fh:
            groups = tomllib.load(fh)["groups"]
        for group, names in groups.items():
            print(f"{group}:")
            for n in names:
                print(f"  {n:10} {known[n]['what']} (book {known[n]['chapters']})")
        return 0
    if len(a) == 2 and a[0] == "show":
        return show(a[1])
    if a in (["page"], ["page", "--write"]):
        return page("--write" in a)
    write = "--write" in a
    a = [x for x in a if x != "--write"]
    if "--into" not in a or a.index("--into") + 2 != len(a) or not a[: a.index("--into")]:
        print(__doc__)
        return 2
    names, target = a[: a.index("--into")], os.path.realpath(os.path.expanduser(a[-1]))
    return update(target, write) if names == ["update"] else take(names, target, write)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
