#!/usr/bin/env python3
"""Keep a night run's record: copy the session transcript Claude Code wrote into the study, where the crew can read it.

usage: python3 tools/keep_record.py <project> <agent> <study or ""> <start time, seconds since 1970>
       (tools/start_agent.sh calls it after every night run; the owner never needs to)
why: book chapter 52
Claude Code keeps each session's transcript in ~/.claude/projects/ (or $CLAUDE_CONFIG_DIR/projects/) <the project's path, with every character that is not
a letter, digit or '-' written as '-'>/<session>.jsonl, outside the project, where agents cannot read it. This copies the
transcripts written since the run started to work/<study>/records/ (or ops/records/ with no study), named
<UTC time>_<agent>_<session>.jsonl, read-only, but only those whose own first line names this agent (Claude Code writes
{"type": "agent-setting", "agentSetting": "<agent>"} first in a session started with --agent): another session in the same
folder at the same time, the owner's or another agent's, is never kept under this agent's name. Prints what it kept and
what it left; exits 1 when it found no transcript of this agent's run, so start_agent.sh says the record was not kept.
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
import glob
import json
import os
import re
import shutil
import sys


def transcripts_dir(project, home=None):
    """Where Claude Code wrote the run's transcripts: under the login folder the crew ran with (CLAUDE_CONFIG_DIR, which
    tools/start_agent.sh passes on), else ~/.claude."""
    conf = os.environ.get("CLAUDE_CONFIG_DIR") if home is None else None
    base = conf or os.path.join(home or os.path.expanduser("~"), ".claude")
    return os.path.join(base, "projects", re.sub(r"[^A-Za-z0-9-]", "-", os.path.realpath(project)))


def agent_of(path):
    """The agent a transcript's session was started as (its agent-setting line), or None when it names none."""
    try:
        with open(path) as f:
            for line in f:
                try:
                    j = json.loads(line)
                except ValueError:
                    continue
                if isinstance(j, dict) and j.get("type") == "agent-setting":
                    return j.get("agentSetting")
    except OSError:
        return None
    return None


def main(argv=None, home=None):
    a = argv if argv is not None else sys.argv[1:]
    if len(a) != 4:
        sys.exit(__doc__)
    project, agent, study, since = os.path.realpath(a[0]), a[1], a[2], float(a[3])
    src = transcripts_dir(project, home)
    dest = os.path.join(project, "work", study, "records") if study else os.path.join(project, "ops", "records")
    if study and not os.path.isdir(os.path.join(project, "work", study)):
        sys.exit(f"keep_record: no study work/{study}")
    files = [f for f in glob.glob(os.path.join(src, "*.jsonl")) if os.path.getmtime(f) >= since - 1]
    if not files:
        print(f"keep_record: no transcript written since the run started (looked in {src})")
        return 1
    mine = []
    for f in files:
        who = agent_of(f)
        if who == agent:
            mine.append(f)
        else:
            print(f"keep_record: left {os.path.basename(f)}: " + (f"a session of {who}" if who else "a session that names no agent")
                  + f", not {agent}'s")
    if not mine:
        print(f"keep_record: no transcript of {agent}'s run since it started (looked in {src})")
        return 1
    os.makedirs(dest, exist_ok=True)
    kept = os.listdir(dest)
    for f in sorted(mine, key=os.path.getmtime):
        if any(k.endswith("_" + os.path.basename(f)) for k in kept):
            continue   # kept by an earlier run that ended less than a second before this one started
        when = datetime.datetime.fromtimestamp(os.path.getmtime(f), datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        out = os.path.join(dest, f"{when}_{agent}_{os.path.basename(f)}")
        shutil.copyfile(f, out)
        os.chmod(out, 0o444)
        print(f"keep_record: kept {os.path.relpath(out, project)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
