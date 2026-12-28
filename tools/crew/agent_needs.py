#!/usr/bin/env python3
"""The fifteen questions every agent has, and where this project answers each of them.

usage: python3 tools/agent_needs.py           the page: the question, where the answer lies, what carries it into the room
       python3 tools/agent_needs.py check     exit 1 when a question has no answer, or its answer is not where the page says
why: book chapters 14 and 16. Every one of these questions gets an answer: if you do not give it, the agent will, and it will not tell
you. Seven of them help it to think correctly tonight, six help it not to begin from nothing tomorrow, and it needs a way to look and
somebody who answers. The page is docs/AGENT_NEEDS.tsv. The owner fills it in: "in somebody's head" is the most common
answer, and an agent cannot read there. <job> stands for every job's folder.
Four ways into the room: "on the table" (there from the start), "with the answer" (a program shows it beside its result), "by name"
(the start message or the index says where), "at the door" (a program stops the agent and shows it).
"""
import os as _os, sys as _sys
_REAL = _os.path.abspath(__file__)
if _os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = _os.path.normpath(_os.path.join(_os.path.dirname(_REAL), _os.readlink(_REAL)))
# tools/<name>, wherever this file sits: its own folder under tools/ (crew, disk, ...) or tools/ itself
_TOOLFILE = (_os.path.join(_os.path.dirname(_os.path.dirname(_REAL)), _os.path.basename(_REAL))
             if _os.path.basename(_os.path.dirname(_REAL)) in ('crew', 'disk', 'data', 'research', 'models', 'trading', 'screens', 'building') else _REAL)
import os
import sys

LAB = os.path.dirname(os.path.dirname(_TOOLFILE))
PAGE = os.path.join(LAB, "docs", "AGENT_NEEDS.tsv")
COLUMNS = ["n", "for", "question", "answer", "where", "arrives", "kept_by"]
WAYS = ("on the table", "with the answer", "by name", "at the door")
PARTS = {"think": "To think correctly tonight", "further": "To get further tomorrow"}


def page():
    """(the rows as dicts, what is wrong with the page itself)"""
    with open(PAGE, encoding="utf-8") as f:
        lines = [x.rstrip("\n").split("\t") for x in f if x.strip() and not x.startswith("#")]
    if lines[0] != COLUMNS:
        return [], [f"the first line of docs/AGENT_NEEDS.tsv must be: {' '.join(COLUMNS)}"]
    wrong = [f"line {i}: {len(x)} columns, not {len(COLUMNS)}" for i, x in enumerate(lines[1:], 1) if len(x) != len(COLUMNS)]
    return [dict(zip(COLUMNS, x)) for x in lines[1:] if len(x) == len(COLUMNS)], wrong


def there(path):
    return os.path.exists(os.path.join(LAB, path.replace("work/<job>/", "work/_template/")))


def problems(rows):
    out = []
    if [r["n"] for r in rows] != [str(i) for i in range(1, 16)]:
        out.append("the page has the questions 1 to 15, each once, in this order")
    for r in rows:
        ways = [w.strip() for w in r["arrives"].split(",") if w.strip()]
        if not r["answer"].strip() or not r["where"].strip():
            out.append(f'{r["n"]}. "{r["question"]}" has no answer here. The agent will think of one')
            continue
        out += [f'{r["n"]}. "{r["question"]}": {p} is not there' for p in r["where"].split() if not there(p)]
        if not ways or [w for w in ways if w not in WAYS]:
            out.append(f'{r["n"]}. "{r["question"]}": say what carries the answer into the room: {", ".join(WAYS)}')
        if not r["kept_by"].strip():
            out.append(f'{r["n"]}. "{r["question"]}": nobody keeps the answer true')
    return out


def main(a):
    if a not in ([], ["check"]):
        print(__doc__)
        return 2
    rows, wrong = page()
    wrong += problems(rows)
    if not a:
        part = None
        for r in rows:
            if r["for"] != part:
                part = r["for"]
                print(f"\n{PARTS.get(part, part)}")
            print(f"{r['n']:>3}. {r['question']}\n       {r['answer'] or 'NO ANSWER'}\n       {r['where'] or '-'}  ({r['arrives'] or '-'}; kept by {r['kept_by'] or 'nobody'})")
        print()
    for x in wrong:
        print("FAIL  " + x)
    print(f"{len(wrong)} FAIL" if wrong else "all PASS: every question has an answer, and it is where the page says")
    return 1 if wrong and a else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
