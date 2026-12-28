#!/usr/bin/env python3
"""The folders outside the project a member may read, and the sandbox that keeps them read-only.

usage: python3 tools/read_reach.py <member> <out.json>
    prints the member's folders (team.toml [read_reach]), one a line, and writes <out.json>: a settings file whose sandbox
    refuses writes into each of them and reads of the owner's secrets and of the sealed folders (team.toml [sealed], every
    member, by the sandbox and a deny rule), and, for a member in [live_ps] members, runs
    "python3 tools/live_ps.py" (read-only) outside it. A member with no entry gets nothing (no file).
why: the owner, 6 Dec 2026 (Scribe takes over the live services, Baker the nightly build: they read where those services
     write and never write there); card tools/cards/read_reach.md. Run by tools/start_agent.sh only.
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

LAB = os.path.dirname(os.path.dirname(_TOOLFILE))
sys.path.insert(0, os.path.join(LAB, "tools"))
import team  # noqa: E402

SECRETS = [".ssh", ".aws", "Library/Keychains", ".claude", ".claude-b", ".codex", ".config/gh", ".gnupg", ".netrc",
           "Library/Messages", "Library/Mail", "Pictures/Photos Library.photoslibrary"]
LIVE_PS = "python3 tools/live_ps.py"


def sealed_folders(conf):
    """team.toml [sealed] folders: absolute, each also by its real path; never read by any member."""
    out = []
    for p in conf.get("sealed", {}).get("folders", []):
        if not os.path.isabs(p):
            raise ValueError(f"[sealed] {p!r} is not an absolute path")
        out.append(p)
        r = os.path.realpath(p)
        if r != p and r not in out:
            out.append(r)
    return out


def folders(member, conf):
    """The member's folders that exist, each linked one also by its real path; refuses a relative path or one that holds or sits in the project."""
    lab = os.path.realpath(LAB)
    out = []
    for p in conf.get("read_reach", {}).get(member, []):
        if not os.path.isabs(p):
            raise ValueError(f"[read_reach] {member}: {p!r} is not an absolute path")
        if not os.path.isdir(p):
            print(f"read_reach: {p} is not a folder here, left out", file=sys.stderr)
            continue
        r = os.path.realpath(p)
        if (lab + os.sep).startswith(r.rstrip(os.sep) + os.sep) or (r + os.sep).startswith(lab + os.sep):
            raise ValueError(f"[read_reach] {member}: {p} holds the project or is inside it; the sandbox cannot keep it "
                             "read-only without the project: name narrower folders")
        out.append(p)
        if r != p and r not in out:
            out.append(r)   # the sandbox checks the real path: a folder given only by a link is refused (card R6)
            print(f"read_reach: {p} is a link: the member must read it as {r} (a read through the link stays refused)",
                  file=sys.stderr)
    return out


def main(argv):
    if len(argv) != 2 or argv[0].startswith("-"):
        print(__doc__)
        return 2
    member, out = argv
    if member == "tidy":
        print("read_reach: Tidy's reach and locks come from tools/tidy_drive.py sandbox", file=sys.stderr)
        return 2
    try:
        team_conf = team.load(LAB)
        dirs = folders(member, team_conf)
    except ValueError as e:
        print(f"read_reach: REFUSED: {e}", file=sys.stderr)
        return 2
    sealed = sealed_folders(team_conf)
    if not dirs and not sealed:
        return 0
    home = os.path.expanduser("~")
    conf = {"sandbox": {"filesystem": {"denyRead": [os.path.join(home, x) for x in SECRETS] + sealed}}}
    if dirs:
        conf["sandbox"]["filesystem"]["denyWrite"] = dirs
    if sealed:
        # 10 Dec 2026: the sealed folders (team.toml [sealed]) are refused to every member, by the sandbox (the shell) and by
        # a deny rule (Read, Grep, Glob): the answer key of a blind test must never reach the agent tested or its reviewer
        conf["permissions"] = {"deny": [f"Read(/{p}/**)" for p in sealed]}
    if member in team_conf.get("live_ps", {}).get("members", []):
        # the sandbox hides every other program: this one exact, read-only command runs outside it (card live_ps R6)
        conf["sandbox"]["excludedCommands"] = [LIVE_PS]
        conf.setdefault("permissions", {})["allow"] = [f"Bash({LIVE_PS})"]
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(conf, fh, indent=1)
    for d in dirs:
        print(d)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
