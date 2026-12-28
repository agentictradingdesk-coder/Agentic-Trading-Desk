#!/usr/bin/env python3
"""Release a tool: copy a tested, committed candidate into released/<name>/<version>/, which never changes again.

usage: python3 tools/release.py <name> <version> <source folder>      the owner runs this; agents cannot write released/
       python3 tools/release.py window_share 1.0.0 work/_candidates/window_share
why: book chapter 8
Refuses, and writes nothing, when: the version is not X.Y.Z or not above the last released one (a released version is
never changed; a fix is a new version); the source has uncommitted changes (the release records the commit it came
from); CARD.md lacks a section (What it does, Inputs, Outputs, Limits, Tests, Owner); there is no test file; or a test
fails. The tests run twice: on a copy of the source, and again on the released copy itself. Every file's SHA-256 goes
into MANIFEST.json, the files are made read-only, and released/RELEASES.md gets one line. tools/check_released.py checks
all of it afterwards.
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
import datetime
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile

LAB = os.path.realpath(os.path.dirname(os.path.dirname(_TOOLFILE)))
CARD_SECTIONS = ["What it does", "Inputs", "Outputs", "Limits", "Tests", "Owner"]
SKIP = {"__pycache__", ".DS_Store"}


def vkey(v):
    return tuple(int(x) for x in v.split("."))


def refuse(msg):
    sys.exit(f"NOT RELEASED: {msg}")


def run_tests(folder):
    tmp = tempfile.mkdtemp(prefix="release_test_")
    try:
        work = os.path.join(tmp, "t")
        shutil.copytree(folder, work, ignore=shutil.ignore_patterns(*SKIP))
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        r = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", work], capture_output=True, text=True, env=env)
        tail = [l for l in r.stderr.strip().splitlines() if l.startswith("Ran ") or l in ("OK",) or l.startswith("FAILED")]
        return r.returncode == 0, " ".join(tail) or r.stderr.strip()[-200:]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def files_of(folder):
    out = []
    for root, dirs, files in os.walk(folder):
        dirs[:] = [d for d in dirs if d not in SKIP]
        for f in files:
            if f not in SKIP:
                out.append(os.path.relpath(os.path.join(root, f), folder))
    return sorted(out)


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    name, version, src = sys.argv[1], sys.argv[2], sys.argv[3]
    if not re.fullmatch(r"[a-z][a-z0-9_]*", name):
        refuse(f"the name {name!r} is lowercase letters, digits and _ only")
    if not re.fullmatch(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)", version):
        refuse(f"the version {version!r} is written X.Y.Z (major.minor.patch)")
    src = os.path.realpath(os.path.join(LAB, src) if not os.path.isabs(src) else src)
    if not src.startswith(os.path.realpath(LAB) + os.sep) or not os.path.isdir(src):
        refuse(f"the source {src} is a folder inside the project")
    home = os.path.join(LAB, "released", name)
    dest = os.path.join(home, version)
    old = sorted((d for d in (os.listdir(home) if os.path.isdir(home) else []) if re.fullmatch(r"\d+\.\d+\.\d+", d)), key=vkey)
    if version in old:
        refuse(f"{name} {version} is already released, and a released version never changes: release a new version")
    if old and vkey(version) <= vkey(old[-1]):
        refuse(f"{version} is not above the last released version, {old[-1]}")
    # the source is committed, so the release can say exactly what it contains
    rel = os.path.relpath(src, LAB)
    g = lambda *a: subprocess.run(["git", *a], cwd=LAB, capture_output=True, text=True)
    if g("rev-parse", "--is-inside-work-tree").returncode:
        refuse("the project is not a git repository, so the release could not record what it contains")
    if g("status", "--porcelain", "--", rel).stdout.strip():
        refuse(f"{rel} has changes that are not committed: commit them first")
    if not g("ls-files", "--", rel).stdout.strip():
        refuse(f"{rel} is not in git: commit it first")
    commit = g("log", "-1", "--format=%H", "--", rel).stdout.strip()
    # the card and the tests
    card = os.path.join(src, "CARD.md")
    if not os.path.isfile(card):
        refuse("the source has no CARD.md")
    ct = open(card).read()
    for sec in CARD_SECTIONS:
        m = re.search(r"^## " + re.escape(sec) + r"\b[^\n]*\n(.*?)(?=^## |\Z)", ct, re.M | re.S)
        if not m or not m.group(1).strip():
            refuse(f"CARD.md has no section '## {sec}' with text under it")
    files = files_of(src)
    if not any(re.fullmatch(r"(.*/)?test_[^/]*\.py", f) for f in files):
        refuse("the source has no test file (test_*.py)")
    ok, summary = run_tests(src)
    if not ok:
        refuse(f"the tests fail in the source: {summary}")
    # copy, then test what was actually released
    os.makedirs(home, exist_ok=True)
    shutil.copytree(src, dest, ignore=shutil.ignore_patterns(*SKIP))
    ok2, summary2 = run_tests(dest)
    if not ok2:
        shutil.rmtree(dest)
        refuse(f"the tests fail in the released copy: {summary2}")
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    manifest = {"name": name, "version": version, "released_utc": now, "released_by": "owner", "from": rel,
                "commit": commit, "tests": summary2, "files": {f: sha256(os.path.join(dest, f)) for f in files_of(dest)}}
    json.dump(manifest, open(os.path.join(dest, "MANIFEST.json"), "w"), indent=2)
    for root, dirs, fs in os.walk(dest):
        for f in fs:
            p = os.path.join(root, f)
            os.chmod(p, os.stat(p).st_mode & ~(stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH))
    log = os.path.join(LAB, "released", "RELEASES.md")
    if not os.path.isfile(log):
        open(log, "w").write("# Releases\n\nOne line per release, never edited. tools/check_released.py checks every line.\n\n"
                             "| tool | version | released (UTC) | from | commit | tests |\n|---|---|---|---|---|---|\n")
    open(log, "a").write(f"| {name} | {version} | {now} | {rel} | {commit[:12]} | {summary2} |\n")
    print(f"released {name} {version} into released/{name}/{version}/ ({len(manifest['files'])} files, {summary2}).\n"
          f"Studies name it exactly: python3 released/{name}/{version}/<program> ...")


if __name__ == "__main__":
    main()
