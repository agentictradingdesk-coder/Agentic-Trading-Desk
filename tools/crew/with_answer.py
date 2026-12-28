#!/usr/bin/env python3
"""What belongs to a program comes with its answer: a rule or a lesson, shown in the second in which it is needed.

usage: python3 tools/with_answer.py place <program> "<what to say>" "<why: a lesson's number, a file, a date>"    the owner
       python3 tools/with_answer.py take-off <program> <line number>                                              the owner
       python3 tools/with_answer.py show [<program>]      what hangs where
       python3 tools/with_answer.py noes [<days>]         the same "no" three times or more: what should have come earlier?
       python3 tools/with_answer.py hook                  Claude Code calls this after every command, and after every file an agent has read
why: book chapter 16. A rule read in the evening lies under twenty pages by midnight. The one that belongs to a program is hung on the
program: docs/WITH_ANSWER.tsv, one line each. When an agent has run that program, the line stands beside the result, and nobody
has to remember it. Never more than three on one program and never more than 40 words, or it is a second rulebook that nobody reads.
In the same way the card of a source comes beside the first number that an agent takes out of its files (docs/ORIGIN.toml, tools/origin.py).
"noes" reads ops/GUARD_LOG.tsv, what the door refused. Every no is a question: why did this not come earlier?
"""
import os as _os, sys as _sys
_REAL = _os.path.abspath(__file__)
if _os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = _os.path.normpath(_os.path.join(_os.path.dirname(_REAL), _os.readlink(_REAL)))
# tools/<name>, wherever this file sits: its own folder under tools/ (crew, disk, ...) or tools/ itself
_TOOLFILE = (_os.path.join(_os.path.dirname(_os.path.dirname(_REAL)), _os.path.basename(_REAL))
             if _os.path.basename(_os.path.dirname(_REAL)) in ('crew', 'disk', 'data', 'research', 'models', 'trading', 'screens', 'building') else _REAL)
import collections
import datetime
import json
import os
import re
import sys

LAB = os.path.dirname(os.path.dirname(_TOOLFILE))
TABLE = os.path.join(LAB, "docs", "WITH_ANSWER.tsv")
NOES = os.path.join(LAB, "ops", "GUARD_LOG.tsv")
HEAD = "program\tsays\twhy\tsince"
MOST, WORDS = 3, 40


def table(path):
    """The rows of a tab-separated file as lists, without its first line; [] when it is not there."""
    if not os.path.isfile(path):
        return []
    with open(path, encoding="utf-8", errors="replace") as f:
        return [x.rstrip("\n").split("\t") for x in f if x.strip()]


def hanging():
    return [r for r in table(TABLE)[1:] if len(r) == 4]


def save(rows):
    with open(TABLE + ".new", "w", encoding="utf-8") as f:
        f.write("\n".join([HEAD] + ["\t".join(r) for r in rows]) + "\n")
    os.replace(TABLE + ".new", TABLE)


def on(program):
    return [r for r in hanging() if r[0] == program]


def place(program, says, why):
    if not re.fullmatch(r"[\w.-]+\.(py|sh)", program):
        return "name the program by its file name, for example count_cases.py"
    if len(says.split()) > WORDS or not why.strip():
        return f"at most {WORDS} words ({len(says.split())} now), and a reason: a line without one cannot be taken off again"
    if len(on(program)) >= MOST:
        return f"{program} has {MOST} lines already. Take one off first: more than that is not read"
    clean = [" ".join(x.split()) for x in (program, says, why, datetime.date.today().isoformat())]
    save(hanging() + [clean])
    return None


def take_off(program, n):
    rows = on(program)
    if not n.isdigit() or not 1 <= int(n) <= len(rows):
        return f"{program} has no line {n}"
    out = hanging()
    out.remove(rows[int(n) - 1])
    save(out)
    return None


def show(program=None):
    if program is None and not hanging():
        print("nothing hangs on any program yet")
    for name in sorted({r[0] for r in hanging()} if program is None else {program}):
        print(name)
        for i, r in enumerate(on(name), 1):
            print(f"  {i}. {r[1]}  [{r[2]}, since {r[3]}]")
        if not on(name):
            print("  nothing hangs on it")


def noes(days):
    """What the door refused, by member and by reason, when it was the same three times or more."""
    since = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=days)).strftime("%Y-%m-%d")
    seen = collections.Counter()
    for r in table(NOES):
        if len(r) >= 5 and r[0] >= since and r[1] != "owner":
            what = re.sub(r"work/[^/ ]+/", "work/<job>/", r[4]).split(": ")[0].split(" Write in your report")[0]
            seen[(r[1], what)] += 1
    often = [(n, who, what) for (who, what), n in seen.most_common() if n >= 3]
    for n, who, what in often:
        print(f"{n} times  {who}: {what}")
    print("For each line: what would have had to come with which answer, so that this no was not necessary? Hang it there "
          "(place), or say it in the start message." if often else f"No refusal came three times in the last {days} days.")


def cards(call):
    """Where the numbers come from that this call has opened: once for each source. Nothing when this project has no such page."""
    sys.path.insert(0, os.path.dirname(_TOOLFILE))
    try:
        import origin  # noqa: PLC0415
    except ImportError:
        return []
    return origin.travels(call)


def hook():
    """After a call: the lines of every program it ran, and the cards of the files it opened, beside the result. Anything unexpected adds nothing."""
    try:
        call = json.load(sys.stdin)
    except ValueError:
        return
    command = str((call.get("tool_input") or {}).get("command") or "")
    names = dict.fromkeys(os.path.basename(x) for x in re.findall(r"[\w./-]+\.(?:py|sh)\b", command))
    lines = [f"- {r[1]}" for name in names for r in on(name)][:MOST]
    from_where = cards(call)
    text = ["This belongs to what you just ran (docs/WITH_ANSWER.tsv, hung there by the owner):", *lines] if lines else []
    text += ["Where these numbers come from (docs/ORIGIN.toml, written by the owner):", *from_where] if from_where else []
    if text:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": "\n".join(text)}}))


def main(a):
    problem = None
    if a[:1] == ["place"] and len(a) == 4:
        problem = place(*a[1:])
    elif a[:1] == ["take-off"] and len(a) == 3:
        problem = take_off(*a[1:])
    elif a[:1] == ["show"] and len(a) < 3:
        show(*a[1:])
    elif a[:1] == ["noes"] and len(a) < 3 and all(x.isdigit() for x in a[1:]):
        noes(int(a[1]) if a[1:] else 7)
    elif a == ["hook"]:
        hook()
    else:
        print(__doc__)
        return 2
    if problem:
        print(f"with_answer: {problem}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
