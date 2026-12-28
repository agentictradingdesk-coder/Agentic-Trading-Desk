#!/usr/bin/env python3
"""Read a study's session records (kept by tools/keep_record.py) and count what the record shows, run by run.

usage: python3 tools/session_record.py work/<study>                    the counts for each record of the study
       python3 tools/session_record.py work/<study> --refusals        ... and each refused call: tool, input, reason
       python3 tools/session_record.py work/<study> --log <arm>        ... and add one line per record to docs/LEARNING.csv
       python3 tools/session_record.py summary                         docs/LEARNING.csv by arm, and by week
       python3 tools/session_record.py members --since <YYYY-MM-DDTHH:MMZ> every member's runs since then, across studies:
                                                                       each refused call, and each kind tried again
                                                                       in another run (Maestro's morning check)
why: book chapter 11
What it counts, from the record and never from the agent's report:
  tool_calls     every tool the agent called
  refused        calls the session refused (permission denied, needs an approval nobody could give, blocked by the
                 project's guard), each call once
                 however many refusal results the record holds for it (counted by tool_use_id)
  brief_read     1 if the agent ran tools/lessons.py brief and the call was answered (a refused brief is not a read), else 0
  table_reads    shell commands that read (or tried to read) data/tables and are not a saved try (results/*.cmd):
                 each is listed, for a person to judge (a format check, a test, or an uncounted try)
  tries          the study's saved commands
A lesson has been learned when the behaviour it names changes, so the counts are the evidence, not the lessons.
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
import csv
import datetime
import glob
import json
import os
import re
import sys

TOOLS = os.path.dirname(_TOOLFILE)
LAB = os.path.dirname(TOOLS)
LOG = os.path.join(LAB, "docs", "LEARNING.csv")
FIELDS = ["date", "study", "record", "arm", "tool_calls", "refused", "brief_read", "table_reads", "tries"]
REFUSED = re.compile(r"(permission|requires approval|was denied|has been denied|not allowed|refused|"
                     r"BLOCKED by the project's guard)", re.I)   # the last: a hook's block (card R6, found 6 Dec 2026)


def read_record(path):
    calls, results = {}, []
    with open(path) as fh:
        lines = fh.readlines()
    for line in lines:
        try:
            j = json.loads(line)
        except ValueError:
            continue
        c = j.get("message", {}).get("content") if isinstance(j.get("message"), dict) else None
        if not isinstance(c, list):
            continue
        for x in c:
            if not isinstance(x, dict):
                continue
            if x.get("type") == "tool_use":
                calls[x.get("id")] = x
            elif x.get("type") == "tool_result":
                cc = x.get("content")
                text = cc if isinstance(cc, str) else json.dumps(cc)
                results.append((x.get("tool_use_id"), bool(x.get("is_error")), text))
    return calls, results


def counts(path, saved):
    calls, results = read_record(path)
    refused_ids = {tid for tid, err, text in results if err and REFUSED.search(text[:400])}
    answered = {tid for tid, err, text in results if not err}
    cmds = [x.get("input", {}).get("command", "") for x in calls.values() if x.get("name") == "Bash"]
    brief = int(any(i in answered and i not in refused_ids for i, x in calls.items() if x.get("name") == "Bash"
                    and "tools/lessons.py brief" in x.get("input", {}).get("command", "")))
    reads = [c for c in cmds if "data/tables" in c and c.strip() not in saved
             and not re.fullmatch(r"\s*ls\b[^;&|]*", c.strip())]
    return {"tool_calls": len(calls), "refused": len(refused_ids), "brief_read": brief, "table_reads": len(reads)}, reads


def refusals(path):
    """Each refused call of a record, in order: (tool, start of its input, first line of the reason) (card R7)."""
    calls, results = read_record(path)
    out, seen = [], set()
    for tid, err, text in results:
        if err and tid not in seen and REFUSED.search(text[:400]):
            seen.add(tid)
            x = calls.get(tid, {})
            inp = x.get("input", {})
            what = inp.get("command") or inp.get("file_path") or json.dumps(inp)
            m = re.search(r"BLOCKED by the project's guard: (.*)", text)
            if m:
                why = m.group(1).replace("\\n", " ").split("\n")[0]
            else:   # the line that names the refusal (a tool's own REFUSED line, not "Exit code 1"; card R7)
                lines = text.replace("\\n", "\n").split("\n")
                why = next((l for l in lines[:20] if REFUSED.search(l)), lines[0])
            out.append((x.get("name", "?"), " ".join(str(what).split())[:120], why.strip()[:200]))
    return out


APPROVAL = re.compile(r"requires approval|no approval surface", re.I)
SINCE = re.compile(r"(\d{4})-(\d\d)-(\d\d)T(\d\d):(\d\d)(?::(\d\d))?Z")
STAMP = re.compile(r"(\d{8}T\d{6}Z)_([A-Za-z0-9-]+)_(.+)\.jsonl")


def kind(member, why):
    """What rule a refused call met, the same words for the same rule in every run (card R8)."""
    if APPROVAL.search(why):
        return "an approval nobody can give in a night run"
    why = why.replace(" Write in your report what you needed instead.", "")
    return re.sub(r"\b" + re.escape(member) + r"\b", "<member>", why).strip()[:160]


def members(since):
    """Every member's runs whose record started at or after since, across work/*/records (card R8, R9)."""
    m = SINCE.fullmatch(since or "")
    if not m:
        print(f"session_record: REFUSED: --since must be a UTC time YYYY-MM-DDTHH:MM[:SS]Z, got {since!r}", file=sys.stderr)
        return 2
    cut = "%s%s%sT%s%s%sZ" % (m.group(1), m.group(2), m.group(3), m.group(4), m.group(5), m.group(6) or "00")
    runs, also = {}, {}
    for r in sorted(glob.glob(os.path.join(LAB, "work", "*", "records", "*.jsonl")),
                    key=lambda r: (os.path.basename(r), r)):   # earliest copy of a session first
        sm = STAMP.fullmatch(os.path.basename(r))
        if not sm or sm.group(1) < cut:
            continue
        study = os.path.basename(os.path.dirname(os.path.dirname(r)))
        session = (sm.group(2), sm.group(3))
        if session in also:   # one session kept in two task folders (6 Dec 2026, 09:08Z): one run, counted once (card R8)
            also[session].append(study)
            continue
        also[session] = []
        runs.setdefault(sm.group(2), []).append((sm.group(1), study, r, also[session]))
    n = sum(len(v) for v in runs.values())
    print(f"members since {since}: {n} runs of {len(runs)} members (records in work/*/records/ started at or after it). "
          "A member with no run here is unknown, never fine.")
    for member in sorted(runs):
        rows, seen_in = [], {}
        for stamp, study, r, kept_also in sorted(runs[member]):
            c, _ = counts(r, set())
            refs = refusals(r)
            rows.append((stamp, study + (f" (also kept in {', '.join(kept_also)})" if kept_also else ""), c, refs))
            for _tool, _what, why in refs:
                seen_in.setdefault(kind(member, why), []).append(r)
        calls = sum(c["tool_calls"] for _s, _t, c, _r in rows)
        refused = sum(c["refused"] for _s, _t, c, _r in rows)
        print(f"\n{member}: {len(rows)} runs, {calls} calls, {refused} refused")
        for stamp, study, c, refs in rows:
            print(f"  run {stamp} {study}: {c['tool_calls']} calls, {c['refused']} refused")
            for tool, what, why in refs:
                print(f"    refused {tool}: {what}  <- {kind(member, why) if APPROVAL.search(why) else why}")
        for k in sorted(seen_in, key=lambda k: (-len(set(seen_in[k])), k)):
            if len(set(seen_in[k])) >= 2:   # the counts printed, never added up by hand (m5: 17 written for 16)
                print(f"  tried again in {len(set(seen_in[k]))} runs ({len(seen_in[k])} refusals): {k}")
    return 0


def study_report(study_dir, arm=None, show_refusals=False):
    study_dir = os.path.realpath(study_dir)
    saved = set()
    for f in glob.glob(os.path.join(study_dir, "results", "run_*.cmd")):
        with open(f) as fh:
            saved.add(fh.read().strip())
    recs = sorted(glob.glob(os.path.join(study_dir, "records", "*.jsonl")))
    if not recs:
        sys.exit(f"no records in {os.path.relpath(study_dir, LAB)}/records (night runs keep them; see tools/keep_record.py)")
    rows = []
    for r in recs:
        c, reads = counts(r, saved)
        row = {"date": os.path.basename(r)[:8], "study": os.path.basename(study_dir), "record": os.path.basename(r),
               "arm": arm or "", **c, "tries": len(saved)}
        rows.append(row)
        print(f"{os.path.basename(r)}: tool calls {c['tool_calls']}, refused {c['refused']}, brief read {c['brief_read']}, "
              f"reads of data/tables outside a saved try {c['table_reads']}, tries {len(saved)}")
        for cmd in reads:
            print("    to judge: " + " ".join(cmd.split())[:160])
        if show_refusals:
            for tool, what, why in refusals(r):
                print(f"    refused {tool}: {what}  <- {why}")
    if arm is not None:
        new = not os.path.isfile(LOG)
        have = set()
        if not new:
            with open(LOG) as fh:
                have = {(x["study"], x["record"]) for x in csv.DictReader(fh)}
        with open(LOG, "a", newline="") as f:
            w = csv.DictWriter(f, FIELDS, lineterminator="\n")
            if new:
                w.writeheader()
            for row in rows:
                if (row["study"], row["record"]) not in have:
                    w.writerow(row)
        print(f"logged to {os.path.relpath(LOG, LAB)} (arm {arm})")


def summary():
    if not os.path.isfile(LOG):
        sys.exit("no docs/LEARNING.csv yet")
    with open(LOG) as fh:
        rows = list(csv.DictReader(fh))
    def show(key, label):
        groups = {}
        for r in rows:
            groups.setdefault(key(r), []).append(r)
        print(f"\nby {label}:")
        print(f"  {label:<12} runs  refused  brief_read  table_reads  tries")
        for k in sorted(groups):
            g = groups[k]
            m = lambda f: sum(float(x[f]) for x in g) / len(g)
            print(f"  {k:<12} {len(g):>4}  {m('refused'):>7.1f}  {m('brief_read'):>10.1f}  {m('table_reads'):>11.1f}  {m('tries'):>5.1f}")
    show(lambda r: r["arm"] or "-", "arm")
    show(lambda r: datetime.date(int(r["date"][:4]), int(r["date"][4:6]), int(r["date"][6:8])).strftime("%G-W%V"), "week")
    print("\nA handful of runs per arm cannot tell a change from noise: read the runs, and repeat before deciding (chapter 9).")


def main():
    if sys.argv[1:2] in (["-h"], ["--help"]):
        print(__doc__)
        return
    a = sys.argv[1:]
    if a == ["summary"]:
        summary()
    elif a and a[0] == "members":
        sys.exit(members(a[2] if len(a) == 3 and a[1] == "--since" else None))
    elif len(a) == 1:
        study_report(a[0])
    elif len(a) == 2 and a[1] == "--refusals":
        study_report(a[0], show_refusals=True)
    elif len(a) == 3 and a[1] == "--log":
        study_report(a[0], a[2])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
