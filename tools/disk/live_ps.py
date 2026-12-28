#!/usr/bin/env python3
"""The live programs team.toml [live_ps] names: which run, since when, with how much memory, on which edition.

usage: python3 tools/live_ps.py                 (exactly this: a member's sandbox runs this one command outside it)
       python3 tools/live_ps.py --from <file>   (tests: the process table from a file, same columns as ps below)
    prints one line a process: name, pid, parent, start (UTC), seconds running, memory MB, edition; and
    "<name> NOT RUNNING" for a program no process matches, or "<name> IDLE: ..." when [live_ps] on_demand names it
    (another program starts it on an ask; 08 Dec 2026, card R2b). Never prints a command line whole; changes nothing.
why: the owner, 6 Dec 2026 (Scribe keeps the live services; its sandbox shows no other program, test S1);
     card tools/cards/live_ps.md.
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
import os
import re
import subprocess
import sys
import time

LAB = os.path.dirname(os.path.dirname(_TOOLFILE))
sys.path.insert(0, os.path.join(LAB, "tools"))
import team  # noqa: E402

PS = ["ps", "-axo", "pid=,ppid=,lstart=,rss=,command="]
EDITION = re.compile(r"\b(LIVE_[A-Z0-9_]+_V[0-9][0-9_]*)\b")
ROW = re.compile(r"^\s*(\d+)\s+(\d+)\s+(\w{3}\s+\w{3}\s+\d+\s+[\d:]{8}\s+\d{4})\s+(\d+)\s+(.*)$")


def programs(conf):
    """The owner's patterns, compiled; refuses none or a bad one."""
    progs = conf.get("live_ps", {}).get("programs", {})
    if not progs:
        raise ValueError("team.toml has no [live_ps] programs")
    out = {}
    for name, pat in progs.items():
        try:
            out[name] = re.compile(pat)
        except re.error as e:
            raise ValueError(f"[live_ps] {name}: {pat!r} is not a valid pattern ({e})") from e
    return out


def rows(text):
    """(pid, ppid, start epoch, rss KB, command) for each line of the process table."""
    for line in text.splitlines():
        m = ROW.match(line)
        if m:
            start = time.mktime(time.strptime(" ".join(m.group(3).split()), "%a %b %d %H:%M:%S %Y"))
            yield int(m.group(1)), int(m.group(2)), start, int(m.group(4)), m.group(5)


def main(argv):
    if argv and (argv[0] != "--from" or len(argv) != 2):
        print(__doc__)
        return 2
    try:
        progs = programs(team.load(LAB))
    except ValueError as e:
        print(f"live_ps: REFUSED: {e}", file=sys.stderr)
        return 2
    if argv:
        with open(argv[1], encoding="utf-8") as fh:
            text = fh.read()
    else:
        text = subprocess.run(PS, capture_output=True, text=True, check=False).stdout
    now = time.time()
    found = {n: [] for n in progs}
    for pid, ppid, start, rss, cmd in rows(text):
        for name, pat in progs.items():
            if pat.search(cmd):
                ed = EDITION.search(cmd)
                found[name].append((pid, ppid, start, rss, ed.group(1) if ed else "-"))
    od = set(team.load(LAB).get("live_ps", {}).get("on_demand", []))   # 08 Dec 2026 17:24Z TESTLAB: started on an ask, idle otherwise
    for name in sorted(found):
        if not found[name]:
            print(f"{name} IDLE: started when needed (an ask or a timer) and stops by itself (normal)" if name in od
                  else f"{name} NOT RUNNING")
        for pid, ppid, start, rss, ed in sorted(found[name]):
            print(f"{name} pid {pid} parent {ppid} started {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(start))} "
                  f"running {int(now - start)} s memory {rss // 1024} MB edition {ed}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
