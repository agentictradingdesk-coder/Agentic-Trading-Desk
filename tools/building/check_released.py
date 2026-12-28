#!/usr/bin/env python3
"""Check that no released tool has changed, that none has been removed, and that every study names an exact version.

usage: python3 tools/check_released.py [project folder]
why: book chapter 8
For every released/<tool>/<version>/: its MANIFEST.json lists every file with its SHA-256, and every file still matches;
no file was added. Every line of released/RELEASES.md has its folder, and every folder its line (a released version is
never removed). Every command a study saved (work/<study>/results/run_NNN.cmd) that runs a released tool names one exact
version that exists, never "latest" or a tool without a version, and a program that is a file of that version's manifest;
and no saved command runs a released tool's program by another route: a file named after a released tool (<tool>.py,
<tool>.sh) outside released/, or a copy of a released program (the same SHA-256), such as its candidate folder.
A tool that was released in another project and only copied in has no manifest of this one. Name it in released/KEPT.txt, one
line each: "<folder>/<folder> -> <its release>". Git keeps it; here it is only counted, and looked for.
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
import hashlib
import json
import os
import re
import sys
sys.path.insert(0, os.path.dirname(_TOOLFILE))
import lines as checklines  # noqa: E402  (failures always printed, passes only with --all: book chapter 4)

lab = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(_TOOLFILE)))
rel = os.path.join(lab, "released")
SKIP = {"__pycache__", ".DS_Store"}
fails = []


def check(ok, what):
    checklines.line(ok, what)
    if not ok:
        fails.append(what)


def copied_in():
    """What released/KEPT.txt names: (folder, folder) of every tool that was released somewhere else."""
    path = os.path.join(rel, "KEPT.txt")
    if not os.path.isfile(path):
        return set()
    with open(path, encoding="utf-8") as fh:
        named = [line.split(" -> ")[0].strip() for line in fh if " -> " in line and not line.startswith("#")]
    return {tuple(x.split("/")) for x in named if x.count("/") == 1}


copies = copied_in()
for tool, v in sorted(copies):
    check(os.path.isdir(os.path.join(rel, tool, v)), f"{tool} {v}: named in KEPT.txt and still there")
folders = []
manifests = {}                      # (tool, version) -> the files its manifest lists
if os.path.isdir(rel):
    for tool in sorted(os.listdir(rel)):
        tdir = os.path.join(rel, tool)
        if not os.path.isdir(tdir):
            continue
        for v in sorted(os.listdir(tdir)):
            if os.path.isdir(os.path.join(tdir, v)) and ((tool, v) not in copies or os.path.exists(os.path.join(tdir, v, "MANIFEST.json"))):
                folders.append((tool, v))
for tool, v in folders:
    d = os.path.join(rel, tool, v)
    mp = os.path.join(d, "MANIFEST.json")
    try:
        m = json.load(open(mp))
    except Exception as e:
        check(False, f"{tool} {v}: MANIFEST.json can be read ({e})")
        continue
    check(m.get("name") == tool and m.get("version") == v, f"{tool} {v}: the manifest names this tool and version")
    listed = m.get("files", {})
    manifests[(tool, v)] = listed
    present = set()
    for root, dirs, fs in os.walk(d):
        dirs[:] = [x for x in dirs if x not in SKIP]
        for f in fs:
            if f not in SKIP and f != "MANIFEST.json":
                present.add(os.path.relpath(os.path.join(root, f), d))
    for f, h in sorted(listed.items()):
        p = os.path.join(d, f)
        same = os.path.isfile(p) and hashlib.sha256(open(p, "rb").read()).hexdigest() == h
        check(same, f"{tool} {v}: {f} is unchanged since its release")
    extra = sorted(present - set(listed))
    check(not extra, f"{tool} {v}: no file added after the release" + (f" (found {', '.join(extra)})" if extra else ""))

log = os.path.join(rel, "RELEASES.md")
lines = []
if os.path.isfile(log):
    for l in open(log):
        m = re.match(r"^\| ([a-z][a-z0-9_]*) \| (\d+\.\d+\.\d+) \|", l)
        if m:
            lines.append((m.group(1), m.group(2)))
check(not folders or os.path.isfile(log), "released/RELEASES.md exists")
for tv in lines:
    check(tv in folders, f"{tv[0]} {tv[1]}: listed in RELEASES.md and still there (a released version is never removed)")
for tv in folders:
    check(tv in lines, f"{tv[0]} {tv[1]}: has its line in RELEASES.md")

# studies name an exact, existing version, a program of it, and reach a released tool no other way
named_after = {f"{t}{ext}": t for t, _ in folders for ext in (".py", ".sh")}
programs = {h: t for (t, _), listed in manifests.items() for f, h in listed.items() if f.endswith((".py", ".sh"))}
for study in sorted(os.listdir(os.path.join(lab, "work"))) if os.path.isdir(os.path.join(lab, "work")) else []:
    rd = os.path.join(lab, "work", study, "results")
    if not os.path.isdir(rd):
        continue
    for c in sorted(x for x in os.listdir(rd) if x.endswith(".cmd")):
        cmd = open(os.path.join(rd, c)).read()
        for m in re.finditer(r"released/([^/\s'\"]+)(?:/([^/\s'\"]+))?(?:/([^\s'\";|&)]+))?", cmd):
            tool, v, prog = m.group(1), m.group(2) or "", (m.group(3) or "").rstrip("/")
            exact = re.fullmatch(r"\d+\.\d+\.\d+", v) is not None and (tool, v) in folders
            check(exact, f"work/{study}/results/{c}: names an exact released version of {tool} ({v or 'no version'})")
            if exact and prog:
                listed = manifests.get((tool, v), {})
                check(prog in listed or any(f.startswith(prog + "/") for f in listed),
                      f"work/{study}/results/{c}: runs released/{tool}/{v}/{prog}, a file of that version's manifest")
        for m in re.finditer(r"(?<![\w./-])([\w./~-]+\.(?:py|sh))\b", cmd):
            path = m.group(1)
            if re.search(r"(^|/)released/[^/]+/\d+\.\d+\.\d+/", path):      # the released program itself (checked above)
                continue
            full = os.path.join(lab, os.path.expanduser(path))
            same = programs.get(hashlib.sha256(open(full, "rb").read()).hexdigest()) if os.path.isfile(full) else None
            tool = named_after.get(os.path.basename(path)) or same
            check(tool is None, f"work/{study}/results/{c}: runs {path}, a released tool's program ({tool}) outside released/: "
                                f"name released/{tool}/<version>/ instead")

checklines.passed_note()
if copies:
    print(f"INFO  {len(copies)} folders were copied in and not released here (released/KEPT.txt): git keeps them, they have no manifest")
print(f"\n{len(fails)} FAIL" if fails else "\nall PASS")
sys.exit(1 if fails else 0)
