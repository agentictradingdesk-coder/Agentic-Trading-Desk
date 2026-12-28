#!/usr/bin/env python3
"""How the crew used its tools, read from session records: what failed, what was repeated, what flooded the screen.

usage: python3 tools/tool_audit.py <record file or folder> [...]      (folders are searched for *.jsonl records)
       python3 tools/tool_audit.py work                                 every study's kept records
why: book chapter 8
Anthropic's advice for tools agents use: count tool calls, errors and tokens from the transcripts, and read where agents
get stuck. Per tool (a project program counts by its path, tools/check_report.py; any other shell command by its first
word; Claude Code's own tools by name) it prints:
  calls      how many times it was called
  failed     calls whose result was an error (a non-zero exit, a refusal, a tool error)
  refused    of those, calls the session refused (a permission nobody could give)
  again      calls repeated with exactly the same input right after a failed one (the agent tried the same thing twice)
  big        results longer than 10,000 characters (Claude Code warns at about that size; it fills the agent's view)
  chars      the average length of a result
Then the failure messages themselves, most frequent first: the text an agent had to understand to go on.
It reads records only; it never runs anything.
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
import collections
import glob
import json
import os
import re
import sys

TOOLS = os.path.dirname(_TOOLFILE)
sys.path.insert(0, TOOLS)
from session_record import read_record, REFUSED  # noqa: E402

BIG = 10_000


def tool_key(call):
    name = call.get("name", "?")
    if name != "Bash":
        return name
    cmd = " ".join(str(call.get("input", {}).get("command", "")).split())
    m = re.search(r"((?:tools|released)/[\w./-]+\.(?:py|sh))", cmd)
    if m:
        return m.group(1)
    first = re.split(r"[\s;|&]", cmd.lstrip("( "), maxsplit=1)[0]
    return "shell: " + (os.path.basename(first) or "?")


def first_lines(text, n=2):
    t = text.strip().strip('"')
    t = t.replace("\\n", "\n")
    lines = [l.strip() for l in t.splitlines() if l.strip()]
    keep = [l for l in lines if re.search(r"(FAIL|ERROR|Error|error|usage|denied|not found|No such|refused|exit code|Traceback)", l)]
    return " | ".join((keep or lines)[:n])[:180]


def records(paths):
    for p in paths:
        if os.path.isdir(p):
            yield from sorted(glob.glob(os.path.join(p, "**", "*.jsonl"), recursive=True))
        elif p.endswith(".jsonl"):
            yield p


def audit(paths):
    stats = collections.defaultdict(lambda: collections.Counter())
    sizes = collections.defaultdict(list)
    messages = collections.Counter()
    n_rec = 0
    for rec in records(paths):
        n_rec += 1
        calls, results = read_record(rec)
        res = {tid: (err, text) for tid, err, text in results}
        prev = {}
        for tid, call in calls.items():
            k = tool_key(call)
            inp = json.dumps(call.get("input", {}), sort_keys=True)
            err, text = res.get(tid, (False, ""))
            s = stats[k]
            s["calls"] += 1
            sizes[k].append(len(text))
            if len(text) > BIG:
                s["big"] += 1
            if prev.get(k) == (inp, True):
                s["again"] += 1
            if err:
                s["failed"] += 1
                if REFUSED.search(text[:400]):
                    s["refused"] += 1
                messages[(k, first_lines(text))] += 1
            prev[k] = (inp, bool(err))
    return n_rec, stats, sizes, messages


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    n_rec, stats, sizes, messages = audit(sys.argv[1:])
    if not n_rec:
        sys.exit("no records found (night runs keep them in work/<study>/records/ or ops/records/)")
    total = sum(s["calls"] for s in stats.values())
    print(f"{n_rec} record(s), {total} tool calls\n")
    print(f"{'tool':34} {'calls':>6} {'failed':>6} {'refused':>7} {'again':>6} {'big':>4} {'chars':>7}")
    order = sorted(stats, key=lambda k: (-(stats[k]["failed"] + stats[k]["again"] + stats[k]["big"]), -stats[k]["calls"], k))
    for k in order:
        s = stats[k]
        avg = sum(sizes[k]) / len(sizes[k]) if sizes[k] else 0
        print(f"{k[:34]:34} {s['calls']:>6} {s['failed']:>6} {s['refused']:>7} {s['again']:>6} {s['big']:>4} {avg:>7.0f}")
    if messages:
        print("\nfailure messages, most frequent first:")
        for (k, msg), c in messages.most_common(15):
            print(f"  {c:>3}  {k}: {msg}")


if __name__ == "__main__":
    main()
