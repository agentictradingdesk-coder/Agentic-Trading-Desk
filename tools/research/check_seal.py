#!/usr/bin/env python3
"""Check that a sealed study kept its seal: the question unchanged, the seal before every try, every try counted.

usage: python3 tools/check_seal.py work/<study>
why: book chapter 5
  1. SEAL.json is there and every sealed section of QUESTION.md has the fingerprint it had when sealed;
  2. the seal was committed before any try: no results/run_NNN file was committed before SEAL.json, and none exists
     while SEAL.json is still uncommitted;
  3. TRIES.md lists every try (every results/run_NNN.cmd, and every one git has ever seen saved there: a try is never
     deleted) exactly once, as "- run_NNN: what changed: what it gave", and lists nothing that is not a try;
  4. once REPORT.md is written (no template placeholders left in its answer), its answer says how many tries there were ("1 try" or "N tries"), and the number is right.
Prints PASS/FAIL lines; exit 1 on any FAIL.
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
import json
import os
import re
import subprocess
import sys
sys.path.insert(0, os.path.dirname(_TOOLFILE))
import lines as checklines  # noqa: E402  (failures always printed, passes only with --all: book chapter 4)

TOOLS = os.path.dirname(_TOOLFILE)
sys.path.insert(0, TOOLS)
from seal import fingerprints  # noqa: E402
from check_report import sections as report_sections  # noqa: E402

fails = []


def check(ok, what):
    checklines.line(ok, what)
    if not ok:
        fails.append(what)


def git(study, *a):
    return subprocess.run(["git", *a], cwd=study, capture_output=True, text=True)


def first_commit_time(study, rel):
    r = git(study, "log", "--diff-filter=A", "--format=%ct", "--", rel)
    times = [int(x) for x in r.stdout.split()] if r.returncode == 0 else []
    return min(times) if times else None


def main():
    if sys.argv[1:2] in (["-h"], ["--help"]):
        print(__doc__)
        return
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    study = os.path.realpath(sys.argv[1])
    name = os.path.basename(study)
    seal_p = os.path.join(study, "SEAL.json")
    check(os.path.isfile(seal_p), f"{name} is sealed (SEAL.json)")
    if not os.path.isfile(seal_p):
        return finish()
    seal = json.load(open(seal_p))
    now = fingerprints(open(os.path.join(study, "QUESTION.md")).read())
    for sec, fp in seal["fingerprints"].items():
        check(now.get(sec) == fp, f"section '{sec}' is as sealed" + ("" if now.get(sec) == fp else " (it changed after the seal)"))
    for sec in now:
        if sec not in seal["fingerprints"]:
            check(False, f"section '{sec}' was added after the seal")

    rdir = os.path.join(study, "results")
    cmds = sorted(f for f in os.listdir(rdir) if re.fullmatch(r"run_\d{3}\.cmd", f)) if os.path.isdir(rdir) else []
    runs = [c[:-4] for c in cmds]
    in_git = git(study, "rev-parse", "--is-inside-work-tree").returncode == 0
    if in_git:
        t_seal = first_commit_time(study, "SEAL.json")
        if t_seal is None:
            check(not runs, "the seal is committed before any try" + (f" (SEAL.json is not committed, and {len(runs)} tries exist)" if runs else ""))
        else:
            early = [f for f in sorted(os.listdir(rdir)) if re.match(r"run_\d{3}\.", f)
                     and (first_commit_time(study, os.path.join("results", f)) or t_seal) < t_seal] if os.path.isdir(rdir) else []
            check(not early, "no try was committed before the seal" + (f" (before it: {', '.join(early[:3])})" if early else ""))
        # every try ever saved counts, from git's history: one deleted from the folder, TRIES.md and the report is still a try
        r = git(study, "log", "--diff-filter=A", "--name-only", "--format=", "--", "results")
        ever = sorted({os.path.basename(x)[:-4] for x in r.stdout.split() if re.fullmatch(r"run_\d{3}\.cmd", os.path.basename(x))})
        gone = [x for x in ever if x not in runs]
        check(not gone, "every try ever saved is still in results/ (a try is never deleted)" + (f" (gone, though git saw it: {', '.join(gone)})" if gone else ""))
        runs = sorted(set(runs) | set(ever))
    else:
        check(False, "the study is in a git repository, so the order of seal and tries can be checked")

    tp = os.path.join(study, "TRIES.md")
    listed = []
    if os.path.isfile(tp):
        for l in open(tp).read().splitlines():
            m = re.match(r"- (run_\d{3}): \S", l.strip())
            if m:
                listed.append(m.group(1))
    check(os.path.isfile(tp) or not runs, "TRIES.md exists" if runs else "no tries yet")
    for r in runs:
        n = listed.count(r)
        check(n == 1, f"{r} is listed in TRIES.md once" + ("" if n == 1 else f" (found {n})"))
    for r in sorted(set(listed) - set(runs)):
        check(False, f"TRIES.md lists {r}, which has no saved command")

    rp = os.path.join(study, "REPORT.md")
    if os.path.isfile(rp):
        s, _ = report_sections(open(rp).read())
        answer = " ".join(s.get("answer", []))
        if re.search(r"<[^<>\n]+>", answer):                    # the template's placeholders: no report written yet
            check(True, "REPORT.md is still the template; the count of tries is checked once it is written")
            return finish()
        said = [int(m.group(1)) for m in re.finditer(r"\b(\d+) tr(?:y|ies)\b", answer)]
        right = bool(said) and all(x == len(runs) for x in said)   # said once or more, and never another number
        check(right, f"the report's answer gives the number of tries, {len(runs)}"
              + ("" if right else f" (it says {said or 'nothing'})"))
    return finish()


def finish():
    checklines.passed_note()
    print(f"\n{len(fails)} FAIL" if fails else "\nall PASS")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
