#!/usr/bin/env python3
"""The step keeper's one hook for every Claude session on the Mac (the owner's ~/.claude/settings.json; 7 Dec 2026, the
). It acts only when an action touches the test lab (testlab/ of the team's
folder: its tools, the keeper, its step lists) or a protected settings file; everything else passes at once, so DSK, the
bakery, LIVE4 and every other session are not held.

Inside a tool folder a session needs a role, and the role comes from the folder the session was STARTED in (its
transcript's project folder, which a session cannot change): ROLES below. The step keeper's hook (hook.py) then holds that
role to the tool's open step. A session with no role may read the test lab and run the keeper's read-only commands; any
other write or command there is refused. The crew's members (KEEPER_WHO set by tools/start_agent.sh) have their own hook.
exit 0 = go on; exit 2 = refused (the reason on stderr). Outside the test lab an error lets the action go (fail open);
inside it refuses (fail closed)."""
import datetime
import json
import os
import re
import sys

KDIR = os.path.dirname(os.path.abspath(__file__))
TL = os.path.dirname(KDIR)
HOME = os.path.expanduser("~")
ROLES = {os.path.join(HOME, "volat_lab", "roles", "STRATEGY_BUILDER"): "strategy_builder",
         os.path.join(HOME, "volat_lab", "roles", "STRATEGY_TESTER"): "strategy_tester"}
SETTINGS = [os.path.join(HOME, ".claude"), os.path.join(HOME, ".claude-b")] + [os.path.join(f, ".claude") for f in ROLES]


def slug(p):
    return re.sub(r"[^A-Za-z0-9]", "-", p)


def text(d):
    i = d.get("tool_input", {})
    return str(i.get("file_path") or i.get("notebook_path") or i.get("command") or i.get("path") or i.get("pattern") or "")


def settings_hit(d):
    i, t = d.get("tool_input", {}), text(d)
    if d.get("tool_name") in ("Write", "Edit", "NotebookEdit"):
        p = os.path.realpath(os.path.expanduser(i.get("file_path") or i.get("notebook_path") or ""))
        return any(p.startswith(s + os.sep) and re.search(r"settings[^/]*\.json$", p) for s in SETTINGS)
    if d.get("tool_name") == "Bash":
        return bool(re.search(r"settings[^ /]*\.json", t)) and any(s.replace(HOME, "~") in t or s in t for s in SETTINGS)
    return False


def in_lab(d):
    t = text(d)
    return TL in t or "testlab/" in t or t.startswith("testlab")


def role_of(d):
    proj = os.path.basename(os.path.dirname(d.get("transcript_path", "")))
    return next((r for f, r in ROLES.items() if proj == slug(f)), None)


def log(row):
    try:
        with open(os.path.join(TL, ".desk", "global_log.jsonl"), "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row) + "\n")
    except OSError:
        pass


def main():
    d = json.load(sys.stdin)
    if os.environ.get("KEEPER_WHO"):
        return 0
    lab, sett = in_lab(d), settings_hit(d)
    if not lab and not sett:
        return 0
    sys.path.insert(0, KDIR)
    import hook as H
    who = role_of(d)
    tool, at = d.get("tool_name", ""), datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if sett:
        ok, why = False, "REFUSED. The Claude settings files (the owner's and the role folders') are never written by an agent."
    elif H.guarded(d):
        ok, why = False, H.guarded(d)
    elif who is None:
        c = d.get("tool_input", {}).get("command", "").strip()
        ok = tool in ("Read", "Grep", "Glob") or bool(
            re.fullmatch(H.KCALL + r" (tools|status|page|times)(?: [\w.:/-]+)?" + H.TAIL, c))
        why = "reading" if ok else ("REFUSED. This session has no role in the test lab: it was not started in a role folder "
                                    f"({', '.join(ROLES)}). It may read, never write or run there.")
    else:
        m = re.search(re.escape(TL) + r"/tools/([a-z][a-z0-9_]{1,40})|testlab/tools/([a-z][a-z0-9_]{1,40})", text(d))
        h = os.path.join(TL, "tools", m.group(1) or m.group(2)) if m else None
        dk = os.path.join(TL, ".desk", who)
        if h is None and os.path.exists(dk):
            with open(dk, encoding="utf-8") as fh:
                h = os.path.join(TL, "tools", fh.read().strip())
        s = H.state(h) if h else {"pos": 0, "locks": {}, "blocked": None}
        st = H.step(s) if h else None
        ok, why = H.decide(who, d, h, s, st)
        if not ok and st:
            why = f"step {st['id']} ({st['name']}) is the open step; " + why
    log({"at": at, "role": who, "tool": tool, "what": text(d)[:300], "allowed": ok, "why": why[:200],
         "session": d.get("session_id"), "start": os.path.basename(os.path.dirname(d.get("transcript_path", "")))})
    if ok:
        return 0
    print(why, file=sys.stderr)
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except Exception as e:
        try:
            d_text = sys.stdin.read() if not sys.stdin.closed else ""
        except OSError:
            d_text = ""
        print(f"REFUSED. The keeper's guard failed ({type(e).__name__}: {e}).", file=sys.stderr)
        sys.exit(2 if (TL in d_text or "testlab" in d_text) else 0)
