#!/usr/bin/env python3
"""The chat's lock: the PreToolUse hook Claude Code runs before every tool call of a chat turn. Refuses unless allowed.

usage (as Claude Code's hook): python3 -B tools/chat_hook.py <policy.json>   (stdin: the hook's JSON; stdout: the decision)
       python3 tools/chat_hook.py --check <policy.json> <tool> <input JSON>   (one decision, printed, for a person or a test)
why: book chapter 50; OWASP LLM06
     (least privilege, complete mediation); the pattern of a real chat's hook, with one hole closed (a search of a whole
     data folder could read the days after the window).
The policy (a JSON file the owner writes; tools/chat.py writes the lab's): own_dir (the chat's desk: the only place it may
write), data_roots (folders it may read), month_from and month_to (YYYY-MM: the window; the held-back months after
team.toml working_last are outside it), read_cmds (the only commands Bash may run).
Rules: Read, Glob and Grep only inside the desk or a data root, never a file or folder name carrying a month outside the
window, never a name that looks like a secret; Glob and Grep on a folder (and a read command naming a folder) only when
every file and folder under it passes the same rules as a direct read (its real path inside the desk or a data root, no
name like a secret, no month outside the window); Write and Edit only inside the desk; Bash only one read command with no
shell metacharacters, its options only from that command's short list (OPTIONS), every other argument checked as a path,
and a listing with no folder (ls, ls -l) checked as a listing of the desk it runs in; every other tool refused. Any error
refuses. 2026-12-04 (Skeptic's review of the level C tools): before, a bare ls was allowed whatever the desk held.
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
import re
import shlex
import sys

MONTH = re.compile(r"(?<!\d)(20\d{2})[-_]?(0[1-9]|1[0-2])(?:[-_]?(?:0[1-9]|[12]\d|3[01]))?(?!\d)")
SECRET = re.compile(r"(^\.env|credential|secret|token|passw|\.pem$|\.key$|id_rsa|\.netrc|keychain|^settings.*\.json$|^\.claude$)", re.I)
META = set(";&|><$`\\(){}\n\r*?[]~!")
# the options each read command may take (book chapter 50, round 2): a dash argument not on its command's list is refused,
# so no option can name a file of its own (wc --files0-from=F). "N" stands for a count: -N, -nN, -n N (head, tail).
# A command of [chat] read_cmds with no list here takes no option.
OPTIONS = {"ls": set("1alhtrSR"), "wc": set("lwcm"), "cat": set("n"), "head": "count", "tail": "count"}
COUNT = re.compile(r"^-(\d+|[nc]\d+)$")


def _real(p, pol):
    p = os.path.expanduser(p) if p.startswith("~") else p
    if not os.path.isabs(p):
        p = os.path.join(pol["own_dir"], p)
    return os.path.realpath(p)


def _inside(p, root):
    root = os.path.realpath(root)
    return p == root or p.startswith(root.rstrip("/") + "/")


def months_in(text):
    return [f"{a}-{b}" for a, b in MONTH.findall(text)]


def _outside_window(text, pol):
    bad = [m for m in months_in(text) if not (pol["month_from"] <= m <= pol["month_to"])]
    return f"month outside the window {bad[0]} (the window is {pol['month_from']} to {pol['month_to']})" if bad else ""


def path_ok(p, pol, write=False):
    """'' when allowed, else the reason"""
    if not p or "\x00" in p:
        return "no path, or NUL in the path"
    real = _real(p, pol)
    if any(SECRET.search(part) for part in real.split("/")):
        return "a name like a secret or a settings file"
    if _inside(real, pol["own_dir"]):
        return _outside_window(real[len(os.path.realpath(pol["own_dir"])):], pol)
    if write:
        return "writes only go to the chat's desk folder"
    for r in pol["data_roots"]:
        if _inside(real, r):
            return _outside_window(real[len(os.path.realpath(r)):], pol)
    return "outside the allowed folders"


def folder_ok(p, pol):
    """a search of a folder reads every file under it: refuse when any file or folder under it fails a direct read's
    rules (path_ok: its real path inside the desk or a data root, no name like a secret, no month outside the window)"""
    real = _real(p, pol)
    if not os.path.isdir(real):
        return ""
    # every entry must be seen: a folder that cannot be listed is refused, not skipped, and a link to a folder is followed
    # (once) and its entries checked too (round 3 of the book's review: os.walk skips what it cannot list and does not
    # enter linked folders)
    errors, seen = [], set()
    for dp, ds, fs in os.walk(real, onerror=errors.append, followlinks=True):
        if os.path.realpath(dp) in seen:
            ds[:] = []
            continue
        seen.add(os.path.realpath(dp))
        for name in ds + fs:
            why = path_ok(os.path.join(dp, name), pol)
            if why:
                return f"the folder holds {os.path.join(os.path.relpath(dp, real), name)}: {why}"
    if errors:
        e = errors[0]
        return f"the folder cannot be read whole ({os.path.relpath(getattr(e, 'filename', '') or real, real)}: {e.strerror or e})"
    return ""


def option_ok(cmd, args, i):
    """(reason or '', how many arguments the option takes up) for the dash argument args[i] of a read command"""
    a, allowed = args[i], OPTIONS.get(cmd)
    if allowed == "count":
        if COUNT.match(a):
            return "", 1
        if a in ("-n", "-c") and i + 1 < len(args) and args[i + 1].lstrip("+").isdigit():
            return "", 2
    elif allowed and len(a) > 1 and not a.startswith("--") and set(a[1:]) <= allowed:
        return "", 1
    have = {"count": "-N, -n N, -c N"}.get(allowed) if isinstance(allowed, str) else (" ".join("-" + c for c in sorted(allowed)) if allowed else "none")
    return f"option {a!r} not allowed for {cmd} (only {have})", 1


def _bash(cmd, pol):
    if any(c in META for c in cmd):
        return "shell metacharacter"
    try:
        argv = shlex.split(cmd)
    except ValueError:
        return "unparsable command"
    if not argv:
        return "empty command"
    if argv[0] not in pol["read_cmds"]:
        return f"command {argv[0]!r} not allowed (only {', '.join(sorted(pol['read_cmds']))})"
    args, i, paths = argv[1:], 0, 0
    while i < len(args):
        a = args[i]
        if a.startswith("-"):
            why, used = option_ok(argv[0], args, i)
        else:
            # a path's months are read below its allowed folder only: a date in the folder's own name is not a month of data
            why, used = path_ok(a, pol) or folder_ok(a, pol), 1
            paths += 1
        if why:
            return f"{a}: {why}" if not why.startswith("option") else why
        i += used
    if argv[0] == "ls" and not paths:
        # a listing with no folder lists the folder the chat runs in, its desk: judged as a listing of the desk (Skeptic's
        # review of 3-4 Dec 2026: a bare ls showed a name the explicit listing refused)
        why = path_ok(pol["own_dir"], pol) or folder_ok(pol["own_dir"], pol)
        if why:
            return f"ls with no folder lists the desk ({pol['own_dir']}): {why}"
    return ""


def decide(tool, inp, pol):
    """(allow, reason)"""
    if tool == "Read":
        why = path_ok(inp.get("file_path", ""), pol)
    elif tool in ("Write", "Edit"):
        why = path_ok(inp.get("file_path", ""), pol, write=True)
    elif tool in ("Glob", "Grep"):
        where = inp.get("path") or pol["own_dir"]
        why = path_ok(where, pol) or folder_ok(where, pol)
        pat = (inp.get("pattern", "") if tool == "Glob" else inp.get("glob", "")) or ""
        if not why and pat:
            if ".." in pat.split("/") or os.path.isabs(pat) or pat.startswith("~"):
                why = "a pattern that leaves the folder"
            else:
                why = _outside_window(pat, pol)
    elif tool == "Bash":
        why = _bash(inp.get("command", ""), pol)
    else:
        why = f"tool {tool!r} not allowed"
    return (not why, why or "ok")


def answer(ok, why):
    return json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "allow" if ok else "deny",
                                              "permissionDecisionReason": why}})


def main(argv):
    if len(argv) == 5 and argv[1] == "--check":
        try:
            pol = json.load(open(argv[2]))
            ok, why = decide(argv[3], json.loads(argv[4]), pol)
        except Exception as e:  # any error refuses
            ok, why = False, f"guard error: {type(e).__name__}"
        print(answer(ok, why))
        return 0
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        with open(argv[1]) as f:
            pol = json.load(f)
        ev = json.load(sys.stdin)
        ok, why = decide(ev.get("tool_name", ""), ev.get("tool_input") or {}, pol)
    except Exception as e:  # any error refuses
        ok, why = False, f"guard error: {type(e).__name__}"
    print(answer(ok, why))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
