#!/usr/bin/env python3
"""Seal a study's plan before its first result: the ideas, the tries, which one is proposed and when to stop.

usage: python3 tools/plan.py work/<study>             seal PLAN.md (refused once any try has run)
       python3 tools/plan.py work/<study> --amend     record a changed PLAN.md after results, with how many were seen
       python3 tools/plan.py work/<study> --check     PASS/FAIL: is the plan sealed and unchanged since?
why: book chapter 5
In the desk's first eight paired studies the reviewer found the same fault seven times: no rule for which try to
propose, or when to stop, written before the first result (book chapter 5). When a reviewer keeps finding the
same fault, the fix belongs where the work starts. So the study writes PLAN.md from work/_template/PLAN.md (every idea
with its mechanism, its source, the sign and size expected, the readings by name and the result that kills it; the
tries, each tied to an idea; the rule for which try to propose; the rule for when to stop) and seals it here. The seal
(PLAN.json: the plan's fingerprint and the UTC time) is refused once any try has run: a plan written after a result is
not a plan. tools/walk_forward.py refuses a try while the plan is not sealed, when PLAN.md has changed since its last seal
or amendment, and when the try is beyond the tries the plan holds. A plan may change after results only by --amend,
which keeps every earlier version's fingerprint and records how many results had been seen; the report must say so.
In a git repository the seal only grows: every committed PLAN.json must still be the start of the current one, or the
plan fails as rewritten (review of book Part 5, L-9.1, 3 Dec 2026: before, a seal edited by hand to match a new PLAN.md
passed).
The seal is the owner's file (the owner's call of 3 Dec 2026 on the review of book Part 5, L-9.1): agents' file tools and
shell cannot write work/*/PLAN.json (.claude/settings.json, checked by tools/check_setup.py; the guard). The owner's hook
(.claude/hooks/plan_seal_hook.py) runs this program's seal, outside the sandbox, before an agent's command is exactly
"python3 tools/plan.py work/<study>" (or with --amend); the agent's command then finds the plan sealed and says so. Where
the seal cannot be written, nothing is written and the refusal says whose file it is. The seal is written whole (a
temporary file, then one rename), never through a link. Sealing an unchanged plan again, or amending an unchanged one,
changes nothing. Before this date an agent sealed its own plan, so the seal was in the agent's write area.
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
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile

FIELDS = ["mechanism", "source", "expect", "readings", "kill if"]
SECTIONS = ["## Ideas", "## Tries", "## Which try I propose", "## When I stop"]


def problems(text):
    out = []
    if re.search(r"<[a-z][^>]*>", text):
        out.append("a placeholder <...> is left")
    for s in SECTIONS:
        if text.count("\n" + s + "\n") != 1:
            out.append(f"the section '{s}' is not there once")
    ideas = re.findall(r"^### (I\d+): .+$", text, re.M)
    if not ideas:
        out.append("no idea (### I1: ...)")
    for i in ideas:
        block = re.search(rf"^### {i}: .+?(?=^### |^## |\Z)", text, re.M | re.S).group(0)
        for f in FIELDS:
            m = re.search(rf"^- {f}: (.+)$", block, re.M)
            if not m or len(m.group(1).split()) < 2:
                out.append(f"idea {i} has no '{f}' line of at least two words")
    tries = re.findall(r"^- T(\d+): .+\(idea (I\d+(?:, I\d+)*)\)\s*$", text, re.M)
    if not tries:
        out.append("no try (- T1: ... (idea I1))")
    for n, refs in tries:
        for r in refs.split(", "):
            if r not in ideas:
                out.append(f"T{n} names {r}, which is not an idea of the plan")
    if [int(n) for n, _ in tries] != list(range(1, len(tries) + 1)):
        out.append("the tries are not numbered T1, T2, ... in order")
    for s in SECTIONS[2:]:
        body = text.split(s, 1)[1].split("\n## ", 1)[0] if s in text else ""
        if len(body.split()) < 5:
            out.append(f"'{s[3:]}' is not written (at least five words)")
    return out, len(tries)


def runs(study):
    d = os.path.join(study, "results")
    return sorted(f for f in os.listdir(d) if re.fullmatch(r"run_\d{3}\.cmd", f)) if os.path.isdir(d) else []


def fingerprint(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def rewritten(study, versions):
    """The first commit whose PLAN.json is not the start of these versions, or None (not in git, or never committed)."""
    try:
        r = subprocess.run(["git", "-C", study, "log", "--format=%H", "--", "PLAN.json"], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if r.returncode != 0:
        return None
    for h in r.stdout.split():
        s = subprocess.run(["git", "-C", study, "show", f"{h}:./PLAN.json"], capture_output=True, text=True)
        if s.returncode != 0:      # the commit removed the file
            continue
        try:
            old = json.loads(s.stdout)["versions"]
        except (ValueError, KeyError, TypeError):      # not a seal plan.py wrote: nothing to hold the current one to
            continue
        if isinstance(old, list) and versions[:len(old)] != old:
            return h
    return None


def state(study):
    """(ok, why, planned tries) for the walk: sealed, unchanged since its last seal or amendment."""
    pj, pm = os.path.join(study, "PLAN.json"), os.path.join(study, "PLAN.md")
    if not os.path.isfile(pj) or not os.path.isfile(pm):
        return False, "the plan is not sealed: write PLAN.md (work/_template/PLAN.md) and run python3 tools/plan.py work/<study>", 0
    with open(pj) as fh:
        rec = json.load(fh)
    last = rec["versions"][-1]
    h = rewritten(study, rec["versions"])
    if h:
        return False, (f"PLAN.json was rewritten since it was committed: commit {h[:10]} holds a seal the current one does not "
                       "begin with. A seal only grows (--amend adds a version); restore the committed versions"), 0
    if fingerprint(pm) != last["sha256"]:
        return False, "PLAN.md has changed since it was sealed: record the change with python3 tools/plan.py work/<study> --amend", 0
    return True, "sealed", last["tries"]


class NotWritten(Exception):
    """The seal could not be written here (an agent's sandbox): it is the owner's file."""


def write_seal(pj, rec):
    """PLAN.json written whole: a temporary file beside it, then one rename. Never through a link."""
    if os.path.islink(pj):
        raise NotWritten(f"{pj} is a link: a seal is never written through one")
    try:
        fd, tmp = tempfile.mkstemp(prefix=".PLAN.", suffix=".tmp", dir=os.path.dirname(pj))
    except OSError as e:
        raise NotWritten(str(e))
    try:
        with os.fdopen(fd, "w") as fh:
            json.dump(rec, fh, indent=1)
            fh.write("\n")
        os.replace(tmp, pj)
    except OSError as e:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise NotWritten(str(e))


def seal(study, amend=False):
    """(exit code, message): seal PLAN.md, or record its amendment. PLAN.json is written only when something changes;
    NotWritten when it cannot be written here."""
    pm, pj = os.path.join(study, "PLAN.md"), os.path.join(study, "PLAN.json")
    if not os.path.isfile(pm):
        return 1, "REFUSED: no PLAN.md: copy work/_template/PLAN.md and fill it in"
    if os.path.islink(pj):
        return 1, "REFUSED: PLAN.json is a link: a seal is never read or written through one"
    with open(pm) as fh:
        probs, n = problems(fh.read())
    if probs:
        return 1, "REFUSED: the plan is not complete:\n  " + "\n  ".join(probs)
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    done = runs(study)
    fp = fingerprint(pm)
    rec = None
    if os.path.isfile(pj):
        with open(pj) as fh:
            rec = json.load(fh)
    if amend:
        if rec is None:
            return 1, "REFUSED: nothing to amend: the plan was never sealed"
        last = rec["versions"][-1]
        if last["sha256"] == fp:
            return 0, (f"the plan is unchanged since its last version ({last['time']}, {last['tries']} tries planned): "
                       "nothing to record")
        rec["versions"].append({"sha256": fp, "time": now, "tries": n, "results_seen": len(done)})
        msg = f"amendment {len(rec['versions']) - 1} recorded after {len(done)} result(s): the report must say what changed and why"
    else:
        if rec is not None:
            last = rec["versions"][-1]
            if last["sha256"] == fp:
                amended = len(rec["versions"]) - 1
                return 0, (f"the plan is sealed (at {rec['versions'][0]['time']}"
                           + (f", amended {amended} time(s)" if amended else "") + f"): {last['tries']} tries planned")
            return 1, "REFUSED: the plan is sealed already; a change is an amendment (--amend)"
        if done:
            return 1, (f"REFUSED: {len(done)} tr{'y has' if len(done) == 1 else 'ies have'} run already; a plan written after a "
                       "result is not a plan. Say so in the report; to change a sealed plan use --amend")
        rec = {"versions": [{"sha256": fp, "time": now, "tries": n, "results_seen": 0}]}
        msg = f"plan sealed at {now}: {n} tries planned"
    write_seal(pj, rec)
    return 0, msg


def main():
    if sys.argv[1:2] in (["-h"], ["--help"]):
        print(__doc__)
        return
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    study = os.path.realpath(a[0])
    if "--check" in a:
        ok, why, n = state(study)
        print(("PASS  " if ok else "FAIL  ") + why + (f" ({n} tries planned)" if ok else ""))
        sys.exit(0 if ok else 1)
    try:
        code, msg = seal(study, "--amend" in a)
    except NotWritten as e:
        rel = os.path.relpath(study, os.path.realpath(os.path.dirname(os.path.dirname(_TOOLFILE))))
        sys.exit(f"REFUSED: the seal ({rel}/PLAN.json) could not be written here ({e}). It is the owner's file: the owner's hook "
                 f".claude/hooks/plan_seal_hook.py writes it when you run exactly 'python3 tools/plan.py {rel}' (or with "
                 "--amend) from the project folder, as one command alone. Nothing was written.")
    if code:
        sys.exit(msg)
    print(msg)


if __name__ == "__main__":
    main()
