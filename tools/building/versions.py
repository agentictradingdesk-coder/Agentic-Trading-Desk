#!/usr/bin/env python3
"""Which model and which Claude Code version each recorded session ran on, and whether that is what the team checked.

usage: python3 tools/versions.py [work | <record file or folder> ...]      (default: work and ops/records)
why: book chapter 56
One line per record: its time, the agent, the model(s) it answered with and the Claude Code version that ran it. Then a
FLAG for every record whose model is not the one its role file names, or whose Claude Code version is not
[models] claude_code_checked in team.toml: the crew ran on something nobody has run the canaries on (tools/canary.py).
What cannot be compared is flagged too, never passed over: a record with no model or no Claude Code version, a record
whose agent has no role file naming a model, and a team.toml with no claude_code_checked.
It reads records only. Exit 1 if anything is flagged.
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
import glob
import json
import os
import re
import sys

TOOLS = os.path.dirname(_TOOLFILE)
LAB = os.path.dirname(TOOLS)
sys.path.insert(0, TOOLS)


def role_models(lab=LAB):
    out = {}
    for p in glob.glob(os.path.join(lab, ".claude", "agents", "*.md")):
        m = re.search(r"(?m)^model:\s*(\S+)", open(p).read())
        if m:
            out[os.path.basename(p)[:-3]] = m.group(1)
    return out


def checked_version(lab=LAB):
    try:
        import team
        return str(team.load(lab).get("models", {}).get("claude_code_checked", ""))
    except Exception:
        return ""


def read(rec):
    models, versions = set(), set()
    for line in open(rec):
        try:
            j = json.loads(line)
        except ValueError:
            continue
        if j.get("version"):
            versions.add(str(j["version"]))
        m = j.get("message")
        if isinstance(m, dict) and j.get("type") == "assistant" and m.get("model") and not str(m["model"]).startswith("<"):
            models.add(m["model"])
    return models, versions


def main():
    paths = sys.argv[1:] or [p for p in (os.path.join(LAB, "work"), os.path.join(LAB, "ops", "records")) if os.path.isdir(p)]
    if paths and paths[0] in ("-h", "--help"):
        sys.exit(__doc__)
    recs = []
    for p in paths:
        if not os.path.exists(p):
            sys.exit(f"there is no {p}")
        recs += sorted(glob.glob(os.path.join(p, "**", "*.jsonl"), recursive=True)) if os.path.isdir(p) else [p]
    if not recs:
        sys.exit("no records found (night runs keep them in work/<study>/records/ or ops/records/)")
    roles, checked = role_models(), checked_version()
    flags = 0
    if not checked:
        print("FLAG  team.toml [models] has no claude_code_checked: no record's Claude Code version can be compared")
        flags += 1
    for r in recs:
        name = os.path.basename(r)
        m = re.match(r"(\d{8}T\d{6}Z)_([a-z][a-z0-9_]*)_[^_]+\.jsonl$", name)     # <UTC time>_<agent>_<session>.jsonl
        when, agent = (m.group(1), m.group(2)) if m else ("?", "?")
        models, versions = read(r)
        print(f"{when}  {agent:8} {'+'.join(sorted(models)) or '?':24} Claude Code {'+'.join(sorted(versions)) or '?'}")
        want = roles.get(agent)
        if not want:
            print(f"FLAG  {name}: the agent {agent} has no role file naming a model (model: ...): its model cannot be compared")
            flags += 1
        elif not models:
            print(f"FLAG  {name}: the record names no model: it cannot be compared with {want}")
            flags += 1
        elif models != {want}:
            print(f"FLAG  {name}: {agent} answered with {'+'.join(sorted(models))}, its role file names {want}")
            flags += 1
        if not versions:
            print(f"FLAG  {name}: the record names no Claude Code version: it cannot be compared with {checked or 'the checked one'}")
            flags += 1
        elif checked and versions != {checked}:
            print(f"FLAG  {name}: Claude Code {'+'.join(sorted(versions))}, the canaries last passed on {checked}: "
                  f"run python3 tools/canary.py, then update claude_code_checked in team.toml")
            flags += 1
    print(f"\n{len(recs)} record(s), {flags} flag(s)" if flags else f"\n{len(recs)} record(s): every model and version is the one checked")
    sys.exit(1 if flags else 0)


if __name__ == "__main__":
    main()
