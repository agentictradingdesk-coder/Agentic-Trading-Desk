#!/usr/bin/env python3
"""Heartbeats: every scheduled job writes a beat when it starts and when it ends, with its exit code.

usage: python3 tools/heartbeat.py run <job> --ops <ops folder> [--now <utc>] -- <command ...>   run a job between two beats
       python3 tools/heartbeat.py show <job> --ops <ops folder>                                  the job's beats
why: book chapter 29
A job that never starts writes nothing, so nothing that reads its output can tell "nothing happened" from "it did not
run". The beat is the job's own proof that it ran; the dead man's switch (tools/deadman.py) alerts on a beat that is
missing, a start without an end, and an end with a non-zero exit. Beats go to <ops>/night/beats/<job>.tsv, one line each:
utc, event (start or end), exit code (end only), run id. A beat that cannot be written is never silent: the job still
runs (its work matters), the error is printed, and this program exits 75 so the scheduler's own record shows it too.
--now stamps beats with a given time (simulated nights in the tests); without it, the clock.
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
import datetime as dt
import os
import re
import subprocess
import sys

BEAT_FAILED = 75     # EX_TEMPFAIL: the job ran, its beat could not be written


def utc_now():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0, tzinfo=None)


def stamp(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


_STAMP = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})Z")


def parse(s):
    """A stamp as stamp() writes it. The common exact form is read without strptime (the watchers read every beat of
    every job each cycle; book chapter 63 runs 13 simulated weeks of them): the same datetime, or the same
    ValueError for an impossible date, as strptime with the format, which reads every other form."""
    m = _STAMP.fullmatch(s) if isinstance(s, str) else None
    if m:
        return dt.datetime(*map(int, m.groups()))
    return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ")


def beats_path(ops, job):
    return os.path.join(ops, "night", "beats", job + ".tsv")


def beat(ops, job, event, t, exit_code=None, run_id=""):
    """Append one beat; raises OSError when it cannot be written (the caller decides what that means)."""
    p = beats_path(ops, job)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "a") as fh:
        fh.write(f"{stamp(t)}\t{event}\t{'' if exit_code is None else exit_code}\t{run_id}\n")


def read(ops, job):
    """[(utc datetime, event, exit or None, run id)] in file order; unreadable lines are skipped and counted."""
    p = beats_path(ops, job)
    out = []
    if not os.path.isfile(p):
        return out
    with open(p) as fh:
        for line in fh:
            f = line.rstrip("\n").split("\t")
            if len(f) != 4 or f[1] not in ("start", "end"):
                continue
            try:
                out.append((parse(f[0]), f[1], int(f[2]) if f[2] else None, f[3]))
            except ValueError:
                continue
    return out


def run(ops, job, cmd, now=None):
    t0 = now or utc_now()
    rid = stamp(t0)
    lost = []
    try:
        beat(ops, job, "start", t0, run_id=rid)
    except OSError as e:
        lost.append(f"start: {e}")
    code = subprocess.run(cmd).returncode if cmd else 0
    t1 = now or utc_now()
    try:
        beat(ops, job, "end", t1, code, rid)
    except OSError as e:
        lost.append(f"end: {e}")
    if lost:
        print(f"BEAT NOT WRITTEN for {job} ({'; '.join(lost)}): the dead man's switch will report this job as silent",
              file=sys.stderr)
        return BEAT_FAILED if code == 0 else code
    return code


def main():
    a = sys.argv[1:]
    if len(a) < 2 or a[0] not in ("run", "show") or "--ops" not in a:
        sys.exit(__doc__)
    ops = a[a.index("--ops") + 1]
    job = a[1]
    if a[0] == "show":
        for t, ev, code, rid in read(ops, job):
            print(stamp(t), ev, "" if code is None else code, rid)
        return
    now = parse(a[a.index("--now") + 1]) if "--now" in a else None
    cmd = a[a.index("--") + 1:] if "--" in a else []
    sys.exit(run(ops, job, cmd, now))


if __name__ == "__main__":
    main()
