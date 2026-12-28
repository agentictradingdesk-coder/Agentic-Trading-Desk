#!/usr/bin/env python3
"""Will Claude Code load this project's rules (CLAUDE.md, which imports AGENTS.md) by itself? Prints "loaded" or "append".

usage: python3 tools/session_rules.py [<project folder>]      (tools/start_agent.sh asks before every start)
why: book chapter 3
Claude Code loads a project's CLAUDE.md, and the rules it imports, only in a folder its owner has trusted (by opening
Claude Code there once and accepting). In a folder nobody trusted, such as a fresh copy, the agent starts without the
rules unless it opens them itself: in the lab's own records, 18 of 34 night sessions in copies never did. This reads
the owner's ~/.claude.json, never changes it, and answers:
  loaded   the folder is trusted: the rules arrive with the session; nothing to add
  append   it is not (or the file cannot be read): the start line passes AGENTS.md to the agent itself
Passing the rules adds instructions that limit the agent; it never adds a permission.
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
import json
import os
import sys


def state(project, home=None):
    home = home or os.path.expanduser("~")
    try:
        d = json.load(open(os.path.join(home, ".claude.json")))
        p = (d.get("projects") or {}).get(os.path.realpath(project)) or {}
        return "loaded" if p.get("hasTrustDialogAccepted") is True else "append"
    except Exception:
        return "append"


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    lab = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(_TOOLFILE))
    print(state(lab))
