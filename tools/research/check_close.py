#!/usr/bin/env python3
"""Check a study's close (its after-action review): four parts, and every lesson tied to the evidence it came from.

usage: python3 tools/check_close.py work/<study>
why: book chapter 12
The four parts are the army's after-action review: what we set out to do, what happened, why, and what we keep or
change. Each lesson is one line:
    - keep|change|stop: <the lesson> | evidence: <a file in the study or the project> | from: <N> tries|runs|studies
A lesson must point to the file it came from, because lessons without their source mislead agents (evidence-linked
memory, arXiv 2611.14320); and it must say how many results it rests on, because a lesson from one outcome can carry
luck into the next decision (arXiv 2610.33029). Prints PASS/FAIL lines (and NOTE lines for lessons from one outcome).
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
import sys
sys.path.insert(0, os.path.dirname(_TOOLFILE))
import lines as checklines  # noqa: E402  (failures always printed, passes only with --all: book chapter 4)

PARTS = ["what we set out to do", "what happened", "why", "lessons"]
LESSON = re.compile(r"- (keep|change|stop): (.+?) \| evidence: (\S+) \| from: (\d+) (try|tries|run|runs|study|studies)")
PLACEHOLDER = re.compile(r"<[^<>\n]+>")
fails = []


def check(ok, what):
    checklines.line(ok, what)
    if not ok:
        fails.append(what)


def parts(txt):
    out, order, cur = {}, [], None
    for line in txt.split("\n"):
        m = re.match(r"^## (.+?)\s*$", line)
        if m:
            cur = m.group(1).strip().lower()
            order.append(cur)
            out.setdefault(cur, [])
        elif cur:
            out[cur].append(line)
    return out, order


def lessons_of(study):
    """The lessons of a study's CLOSE.md as (kind, text, evidence, n, unit); used by tools/lessons.py."""
    s, _ = parts(open(os.path.join(study, "CLOSE.md")).read())
    out = []
    for l in s.get("lessons", []):
        m = LESSON.fullmatch(l.strip())
        if m:
            out.append((m.group(1), m.group(2).strip(), m.group(3), int(m.group(4)), m.group(5)))
    return out


def main():
    if sys.argv[1:2] in (["-h"], ["--help"]):
        print(__doc__)
        return
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    study = os.path.realpath(sys.argv[1])
    lab = os.path.dirname(os.path.dirname(_TOOLFILE))
    name = os.path.basename(study)
    p = os.path.join(study, "CLOSE.md")
    check(os.path.isfile(p), f"{name} has a CLOSE.md")
    if not os.path.isfile(p):
        return finish()
    txt = open(p).read()
    check(txt.split("\n", 1)[0] == f"# {name}: close", f"the first line is '# {name}: close'")
    ph = PLACEHOLDER.findall(txt)
    check(not ph, "no placeholder left" + (f" (found: {', '.join(ph[:2])})" if ph else ""))
    s, order = parts(txt)
    check(order == PARTS, "the four parts, in order: " + ", ".join(PARTS) + ("" if order == PARTS else f" (found: {', '.join(order)})"))
    for part in PARTS[:3]:
        body = " ".join(l.strip() for l in s.get(part, []) if l.strip())
        check(len(body.split()) >= 8, f"'{part}' is written (at least a sentence)")
    happened = " ".join(s.get("what happened", []))
    files = [f for f in re.findall(r"[\w./-]+\.(?:csv|md|json|txt|py)\b", happened)]
    check(any(os.path.isfile(os.path.join(study, f)) or os.path.isfile(os.path.join(lab, f)) for f in files),
          "'what happened' names at least one file that exists")
    lines = [l.strip() for l in s.get("lessons", []) if l.strip()]
    check(bool(lines), "there is at least one lesson")
    for i, l in enumerate(lines, 1):
        m = LESSON.fullmatch(l)
        if not m:
            check(False, f"lesson {i} is '- keep|change|stop: <lesson> | evidence: <file> | from: <N> tries' ({l[:50]})")
            continue
        ev = m.group(3)
        found = os.path.isfile(os.path.join(study, ev)) or os.path.isfile(os.path.join(lab, ev))
        check(found, f"lesson {i}: its evidence {ev} exists")
        if int(m.group(4)) <= 1:
            print(f"NOTE  lesson {i} rests on {m.group(4)} {m.group(5)}: it may carry luck; Archie files it as provisional")
    return finish()


def finish():
    checklines.passed_note()
    print(f"\n{len(fails)} FAIL" if fails else "\nall PASS")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
