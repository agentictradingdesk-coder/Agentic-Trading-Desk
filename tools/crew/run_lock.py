#!/usr/bin/env python3
"""One run per member at a time: the member's lock, taken before a night run and given back at its end.

usage: python3 tools/run_lock.py take <member> <task> <pid>     exit 0 taken; 3 a live run holds it; 2 a bad name
       python3 tools/run_lock.py release <member> <pid>         gives it back only for the run that holds it
    The lock is the folder ops/run_locks/<member>.lock (pid, task, since). mkdir makes it, so of two starts at the same
    moment one wins. A lock whose pid is gone is taken over.
why: 6 Dec 2026, two runs of one member at 09:08Z mixed their records; card tools/cards/run_lock.md. Run by
     tools/start_agent.sh only.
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
import os
import re
import shutil
import sys

LAB = os.path.dirname(os.path.dirname(_TOOLFILE))
NAME = re.compile(r"[A-Za-z0-9_-]+")


def _lock(member):
    if not NAME.fullmatch(member or ""):
        raise ValueError(f"{member!r} is not a member name (letters, digits, - or _)")
    return os.path.join(LAB, "ops", "run_locks", member + ".lock")


def _read(lock, name):
    try:
        with open(os.path.join(lock, name), encoding="utf-8") as fh:
            return fh.read().strip()
    except OSError:
        return ""


def _alive(pid):
    """True while a process with this pid exists (a check: signal 0 sends nothing)."""
    try:
        os.kill(int(pid), 0)
    except (ValueError, ProcessLookupError):
        return False
    except PermissionError:
        return True
    return True


def take(member, task, pid):
    lock = _lock(member)
    os.makedirs(os.path.dirname(lock), exist_ok=True)
    for _ in range(2):
        try:
            os.mkdir(lock)
        except FileExistsError:
            held = _read(lock, "pid")
            if not held:
                try:
                    young = (datetime.datetime.now().timestamp() - os.path.getmtime(lock)) < 60
                except OSError:
                    young = True
                if young:                     # another start is writing it right now: it won
                    print(f"run_lock: {member} is being started by another run; one run per member at a time")
                    return 3
                held = "none"                 # a start that died before writing its pid: taken over below
            if held != "none" and _alive(held):
                print(f"run_lock: {member} is already running: task {_read(lock, 'task')}, since {_read(lock, 'since')}, "
                      f"pid {held}. One run per member at a time, or their records mix.")
                return 3
            print(f"run_lock: {member}'s lock was held by pid {held} (task {_read(lock, 'task')}), no longer alive: taken over",
                  file=sys.stderr)
            shutil.rmtree(lock, ignore_errors=True)
            continue
        since = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        for name, value in (("task", task), ("since", since), ("pid", str(pid))):   # pid last: it marks the lock whole
            with open(os.path.join(lock, name), "w", encoding="utf-8") as fh:
                fh.write(value + "\n")
        return 0
    print(f"run_lock: {member}'s lock could not be taken", file=sys.stderr)
    return 3


def release(member, pid):
    lock = _lock(member)
    if os.path.isdir(lock) and _read(lock, "pid") == str(pid):
        shutil.rmtree(lock, ignore_errors=True)
    return 0


def main(argv):
    try:
        if len(argv) == 4 and argv[0] == "take":
            return take(argv[1], argv[2], int(argv[3]))
        if len(argv) == 3 and argv[0] == "release":
            return release(argv[1], int(argv[2]))
    except ValueError as e:
        print(f"run_lock: REFUSED: {e}", file=sys.stderr)
        return 2
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
