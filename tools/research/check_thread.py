#!/usr/bin/env python3
"""Check a study's THREAD.md, where Doc and Nitpick talk, and list the findings still open.

usage: python3 tools/check_thread.py work/<study>
why: book chapter 10 (the pair)
Under "## Messages", every line is one message: "- T<NNN> <who> <what>: <text>", numbered from T001 with no gap, where
<who> is doc or nitpick and <what> is one of: open (Nitpick only), answers T<NNN>, closes T<NNN> (Nitpick only),
keeps T<NNN> (Nitpick only). An answer, a close or a keep names an earlier finding that Nitpick opened. In a git
repository, the thread as last committed must be the start of the thread now: nobody edits or removes an earlier line.
A finding is open until Nitpick closes it; it is "waiting on Doc" when Doc has not answered since it was opened or kept.
Prints PASS/FAIL lines and the open findings; exit 1 when a line is malformed or a finding is open.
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

LINE = re.compile(r"- T(\d{3}) (doc|nitpick) (open|answers T\d{3}|closes T\d{3}|keeps T\d{3}): (.+)")


def messages(text):
    if "## Messages" not in text:
        return None, ["the thread has no '## Messages' section"]
    body = [l.rstrip() for l in text.split("## Messages", 1)[1].splitlines() if l.strip()]
    return body, []


def state(body):
    """(problems, findings) with findings = {number: {'open': bool, 'waiting_on_doc': bool, 'text': str}}."""
    problems, findings, n = [], {}, 0
    for line in body:
        m = LINE.fullmatch(line.strip())
        if not m:
            problems.append(f"not a message line: {line.strip()[:80]}")
            continue
        num, who, what, text = int(m.group(1)), m.group(2), m.group(3), m.group(4)
        if num != n + 1:
            problems.append(f"T{num:03d} follows T{n:03d}: the numbers count up by one")
        n = num
        if what == "open":
            if who != "nitpick":
                problems.append(f"T{num:03d}: only Nitpick opens a finding")
            findings[num] = {"open": True, "waiting_on_doc": True, "text": text}
            continue
        verb, ref = what.split()
        r = int(ref[1:])
        if r not in findings:
            problems.append(f"T{num:03d} {verb} {ref}, which is not a finding")
            continue
        if verb == "answers":
            if who != "doc":
                problems.append(f"T{num:03d}: only Doc answers a finding")
            findings[r]["waiting_on_doc"] = False
        elif who != "nitpick":
            problems.append(f"T{num:03d}: only Nitpick {verb} a finding")
        elif verb == "closes":
            findings[r]["open"] = False
        else:                      # kept: open again, and Doc owes an answer
            findings[r]["open"] = True
            findings[r]["waiting_on_doc"] = True
    return problems, findings


def committed(path):
    d = os.path.dirname(os.path.abspath(path))
    r = subprocess.run(["git", "-C", d, "show", f"HEAD:./{os.path.basename(path)}"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def main():
    if sys.argv[1:2] in (["-h"], ["--help"]):
        print(__doc__)
        return
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    path = os.path.join(sys.argv[1], "THREAD.md")
    if not os.path.isfile(path):
        sys.exit(f"no {path}")
    with open(path) as fh:
        text = fh.read()
    body, problems = messages(text)
    findings = {}
    if body is not None:
        more, findings = state(body)
        problems += more
        old = committed(path)
        if old is not None:
            old_body, _ = messages(old)
            if old_body and body[:len(old_body)] != old_body:
                problems.append("an earlier line was edited or removed since the last commit")
    for p in problems:
        print("FAIL  " + p)
    openf = {k: v for k, v in findings.items() if v["open"]}
    for k, v in sorted(openf.items()):
        print(f"OPEN  T{k:03d}{' (waiting on Doc)' if v['waiting_on_doc'] else ' (waiting on Nitpick)'}: {v['text'][:120]}")
    print(f"{len(findings)} findings, {len(openf)} open" + ("" if not problems else f"; {len(problems)} FAIL"))
    sys.exit(1 if problems or openf else 0)


if __name__ == "__main__":
    main()
