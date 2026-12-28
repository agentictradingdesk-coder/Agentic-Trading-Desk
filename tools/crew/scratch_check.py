#!/usr/bin/env python3
"""Did a member's run leave scratch behind?.

usage: python3 tools/scratch_check.py <lab> <member> <study> <mark>     after a night run (tools/start_agent.sh runs it)
       python3 tools/scratch_check.py --test                           the planted test (a left file is flagged, a clean run is not)

A run's in-between files go in its own scratch folders, and the run deletes them before it ends: work/<study>/scratch/ and,
for a test-lab member, testlab/tools/*/scratch/. Every file in them changed since <mark> (the run's start, epoch seconds)
is a file the run left behind. Each one is written to ops/<member>/LEFT_SCRATCH.tsv, and the member gets one inbox message
naming them, so its next run deletes them (they are its own; AGENTS.md lets a member delete what its program made).
Exit 0 clean, 1 something was left.
"""
import glob
import os
import re
import subprocess
import sys
import tempfile
import time


def roots(lab, member, study):
    out = []
    if study and study != "-":
        out.append(os.path.join(lab, "work", study, "scratch"))
    if re.sub(r"\d+$", "", member) in ("builder", "tester"):
        out += glob.glob(os.path.join(lab, "testlab", "tools", "*", "scratch"))
    return [r for r in out if os.path.isdir(r)]


def left(lab, member, study, mark):
    found = []
    for r in roots(lab, member, study):
        for d, _, names in os.walk(r):
            if os.sep + "scratch" + os.sep + "v1_" in d + os.sep:   # 16:38Z: the keeper's own V1 judge runs, not a member's
                continue
            for n in names:
                if n.startswith("v1_") and os.path.basename(d) == "scratch":   # 12 Dec: the V1 judge's own reason files
                    continue
                p = os.path.join(d, n)
                try:
                    if os.lstat(p).st_mtime >= mark:
                        found.append(p)
                except OSError:
                    continue
    return sorted(found)


def report(lab, member, study, mark):
    found = left(lab, member, study, mark)
    if not found:
        return 0
    stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    d = os.path.join(lab, "ops", member)
    os.makedirs(d, exist_ok=True)
    led = os.path.join(d, "LEFT_SCRATCH.tsv")
    new = not os.path.exists(led)
    with open(led, "a", encoding="utf-8") as fh:
        if new:
            fh.write("at\tstudy\tpath\n")
        for p in found:
            fh.write(f"{stamp}\t{study}\t{os.path.relpath(p, lab)}\n")
    body = os.path.join(d, f"left_scratch_{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}.md")
    with open(body, "w", encoding="utf-8") as fh:
        fh.write(f"Your run ({study}) ended and left {len(found)} file(s) in its scratch. Every agent cleans up after itself "
                 "(the owner, 7 Dec 2026). They are yours: delete them now, then go on with your work.\n"
                 + "\n".join("- " + os.path.relpath(p, lab) for p in found[:50]) + "\n")
    inbox = os.path.join(lab, "tools", "inbox.py")
    if os.path.exists(inbox):
        subprocess.run([sys.executable, inbox, "send", "keeper", member, "clean your scratch", "--file", body],
                       capture_output=True, text=True, cwd=lab)
    print(f"scratch_check: {member} left {len(found)} file(s); {os.path.relpath(led, lab)}")
    return 1


def selftest():
    with tempfile.TemporaryDirectory() as lab:
        os.makedirs(os.path.join(lab, "work", "run1", "scratch"))
        mark = time.time() - 1
        if left(lab, "doc", "run1", mark):
            print("FAIL: an empty scratch was flagged"); return 1
        p = os.path.join(lab, "work", "run1", "scratch", "tmp.parquet")
        open(p, "w").write("x")
        if left(lab, "doc", "run1", mark) != [p]:
            print("FAIL: a left file was not flagged"); return 1
        old = os.path.join(lab, "work", "run1", "scratch", "old.txt")
        open(old, "w").write("x")
        os.utime(old, (mark - 100, mark - 100))
        if old in left(lab, "doc", "run1", mark):
            print("FAIL: a file from before the run was flagged"); return 1
        if report(lab, "doc", "run1", mark) != 1 or not os.path.exists(os.path.join(lab, "ops", "doc", "LEFT_SCRATCH.tsv")):
            print("FAIL: the report did not record the left file"); return 1
        os.remove(p)
        if left(lab, "doc", "run1", mark):
            print("FAIL: a cleaned scratch was still flagged"); return 1
        os.makedirs(os.path.join(lab, "testlab", "tools", "t1", "scratch", "v1_first_out"))
        for q in ("v1_first_reasons.txt", os.path.join("v1_first_out", "rows.parquet")):
            open(os.path.join(lab, "testlab", "tools", "t1", "scratch", q), "w").write("x")
        if left(lab, "tester1", "run1", mark):
            print("FAIL: the keeper's V1 judge files (scratch/v1_*) were flagged"); return 1
    print("scratch_check --test: 6 of 6 pass (empty clean, left file flagged, older file ignored, recorded, cleaned is clean, V1 judge files skipped)")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--test"]:
        sys.exit(selftest())
    if len(a) != 4:
        print(__doc__); sys.exit(2)
    sys.exit(report(a[0], a[1], a[2], float(a[3])))
