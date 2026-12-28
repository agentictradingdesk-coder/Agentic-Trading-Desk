#!/usr/bin/env python3
"""The step keeper's hooks, V2 (in the team's folder; a member's tool is the one on its desk, testlab/.desk/<member>). Claude Code runs this by itself: before every action of an agent (pre), when a
prompt arrives (prompt) and when the agent wants to end its turn (stop). The agent cannot switch it off.
usage (from the settings file of an agent type): hook.py <builder|tester> <pre|prompt|stop>
pre:  exit 0 = the action goes on; exit 2 = refused, and the text on stderr is given to the agent. Any error here refuses
(fail closed). Every action is written to <tool home>/.keeper/hook_log.jsonl, allowed or not."""
import datetime
import json
import os
import re
import sys
import tomllib

KDIR = os.path.dirname(os.path.abspath(__file__))
TL = os.path.dirname(KDIR)
LAB = os.path.dirname(TL)
K = "testlab/k"                                           # as the members call it (the team's folder is their working folder)
KCALL = r"(?:testlab/k|" + re.escape(os.path.join(TL, "k")) + r")"
PYENV = "${HOME_DIR}/dev/AI_Trading_Team/testlab/.venv/bin/python"
WHERE = "${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAB3/LAB1/tools/where_v2/where_v2.py"
SAFE = r"[^;|&`$<>\n\\]*"
FREE = ("status", "page", "times", "libs", "base", "test", "show", "tools", "take", "gate", "board")
MINE = ("set", "row", "check", "blocked", "sendback", "dispute", "keep", "waituntil")   # waituntil: 8 Dec 2026 TESTLAB, a timed wait
TAIL = r"(?: 2>&1)?(?: \| (?:tail|head) -n? ?\d+)?"         # the end of an output may be cut; nothing else may follow


def team(who):
    """What every member does outside its tool: its stamp, its record, its answers through the inbox, its notebook and
    its own folder in ops/ (the team's own hooks and sandbox hold those as for any member)."""
    return (rf"date -u(?: ['\"]?\+[%\w:-]+['\"]?)?|python3 tools/inbox\.py send {who} \w+ {SAFE}"
            rf"|python3 tools/session_record\.py members --since [\dT:Z-]+")


def role(who, s=None):
    """The role a member plays on this tool: the tool's crew names it (a seat such as strategy can be its builder);
    else the member's name without its number (builder2 does the builder's steps)."""
    for r, w in ((s or {}).get("crew") or {}).items():
        if w == who:
            return r
    return re.sub(r"\d+$", "", who)


SEATS = ("strategy", "strategy_builder", "strategy_tester")      # seats outside the crew: only what they do in the tool's home is held (the owner, 7 Dec 2026, 14:40Z)


def own(who, rel):
    return rel.startswith((f"ops/{who}/", f".claude/agent-memory/{who}/", f".claude/agent-memory/{role(who)}/"))


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def state(h):
    p = os.path.join(h, ".keeper", "state.json")
    if not os.path.exists(p):
        return {"pos": 0, "locks": {}, "blocked": None}
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def step(s):
    with open(os.path.join(KDIR, s.get("flow", "flow.toml")), "rb") as fh:
        f = tomllib.load(fh)["step"]
    return f[s["pos"]] if s["pos"] < len(f) else None


def touches(d, h):
    """A seat's action touches the tool when it writes in its home, or its command names the home, the test lab or the keeper."""
    i = d.get("tool_input", {})
    if d.get("tool_name") in ("Write", "Edit", "NotebookEdit"):
        p = os.path.realpath(i.get("file_path") or i.get("notebook_path") or "")
        return p.startswith(os.path.realpath(TL) + os.sep)
    if d.get("tool_name") == "Bash":
        c = i.get("command", "")
        return "testlab" in c or TL in c or (h is not None and os.path.basename(h) in c and "tools" in c)
    return False


GUARDED = (os.path.join(TL, "keeper"), os.path.join(TL, "k"), os.path.join(TL, "QUEUE.toml"), os.path.join(TL, "asks"),
           os.path.join(TL, "owner_yes"), os.path.join(TL, "rulings"))
WRITERS = r"(>|\btee\b|\bsed\b[^|;]*\s-i|\bcp\b|\bmv\b|\brm\b|\bln\b|\bchmod\b|\btouch\b|\btruncate\b|\bdd\b|\bpython3?\b|\bperl\b|\bopen\b)"


def guarded(d):
    """What no held agent may change, whatever its step (the owner, 7 Dec 2026, 14:40Z): the keeper and its step lists, the
    queue and the asks, any Claude settings file, and every tool's receipts and keeper state."""
    i = d.get("tool_input", {})
    def hit(p):
        p = os.path.realpath(os.path.expanduser(p))
        return (p.startswith(GUARDED) or re.search(r"/\.claude(-b)?/settings[^/]*\.json$", p) is not None
                or re.search(r"/testlab/tools/[^/]+/(receipts|\.keeper)(/|$)", p) is not None)
    if d.get("tool_name") in ("Write", "Edit", "NotebookEdit") and hit(i.get("file_path") or i.get("notebook_path") or ""):
        return "REFUSED. The keeper, its step lists, the settings files, the receipts and the keeper's state are never written by an agent."
    if d.get("tool_name") == "Bash":
        c = i.get("command", "")
        if re.match(KCALL + r"(?: @\w+)? ", c.strip()):
            return ""
        named = re.search(r"testlab/(keeper|k\b|QUEUE|asks|owner_yes)|" + re.escape(TL) + r"/(keeper|k\b|QUEUE|asks|owner_yes)|settings[^ /]*\.json|/receipts\b|/\.keeper\b", c)
        if named and re.search(WRITERS, c):
            return "REFUSED. A command that could change the keeper, its step lists, a settings file or the receipts is never run by an agent."
    return ""


def decide(who, d, h, s, st):
    """(allowed, why)"""
    tool, i = d.get("tool_name", ""), d.get("tool_input", {})
    if tool == "Bash":                                  # "@<name>" in a keeper command must be the member's own name
        m = re.match(KCALL + r" @(\w+)", i.get("command", "").strip())
        if m and m.group(1) != who:
            return False, f"REFUSED. You are {who}; a keeper command speaks only as yourself (@{who})."
        if m:
            i = dict(i, command=re.sub("^" + KCALL + r" @\w+", K, i["command"].strip(), count=1))
            d = dict(d, tool_input=i)
    bad = guarded(d)
    if bad:
        return False, bad
    if who in SEATS and not touches(d, h):
        return True, "a seat's own work outside the test lab"
    if tool == "Bash" and re.fullmatch(team(who), i.get("command", "").strip()):
        return True, "a member's own work (its stamp, its record, its answer through the inbox)"
    if tool in ("Write", "Edit") and own(who, os.path.relpath(os.path.realpath(i.get("file_path") or ""), os.path.realpath(LAB))):
        return True, "the member's own folder or notebook"
    if h is None:
        if tool == "Bash" and re.fullmatch(KCALL + r" (tools|take [a-z][a-z0-9_]*|status)" + TAIL, i.get("command", "").strip()):
            return True, "finding the tool whose step is yours"
        if tool in ("Read", "Grep", "Glob"):
            return True, "reading"
        return False, f"REFUSED. You have taken no tool. Run: {K} tools, then {K} take <the tool whose step is yours>"
    sid = st["id"] if st else "done"
    r = role(who, s)
    mine = bool(st) and st["who"] == r and (s.get("crew") or {}).get(st["who"], st["who"]) == who and not s.get("blocked") \
        and not s.get("review_pending")                # while the reviewer reads the step, nothing of it may change
    where = (f"step {sid} ({st['name']}), which is the {st['who'].upper()}'s" if st else "all steps ticked")
    if tool == "Bash":
        c = i.get("command", "").strip()
        if r == "tester" and sid == "R0" and re.search(r"\.keeper|testlab/asks|ASK_FULL", c):
            return False, "REFUSED. At the fresh reader's step the requester's answers stay hidden: work the examples out from ASK.md and the real files."
        if re.match(KCALL + " ", c) and re.search(r"[\[\]{}*?]", c):
            return False, ("REFUSED. No brackets, braces, * or ? in a keeper command: the shell reads them as file patterns and "
                           "the team's permissions then stop the run. Write optional parts in words, for example "
                           "'... --keys COL,COL, optional --tol COL=NUMBER'.")
        m = re.fullmatch(KCALL + r" (\w+)(?: " + SAFE + ")?", c)
        if not m:
            m = re.fullmatch(KCALL + r" (status|test|times|page|tools|show|libs|base)(?: [\w.:/-]+)?" + TAIL, c)
        if m and m.group(1) in FREE:
            return True, "a keeper command that only reads"
        if m and m.group(1) in MINE:
            if mine:
                return True, "a keeper command of the current step"
            return False, (f"REFUSED. The tool is on {where}. That step is not yours, so you cannot answer or tick it. "
                           f"Your part is done for now: end your turn.")
        if r == "builder" and sid == "B3" and re.fullmatch(r"python3 " + re.escape(WHERE) + r"( [\w .:\"'-]+)?", c):
            return True, "the lab's search (where_v2)"
        src = r"(?:(?:" + re.escape(h) + r"|testlab/tools/" + re.escape(os.path.basename(h)) + r")/)?(?:src|proof)/[\w/]+\.py"
        if r == "builder" and sid == "B7" and re.fullmatch(r"(?:" + re.escape(PYENV) + r"|testlab/\.venv/bin/python) (-B )?" + src + r"( [\w./=:,\"' -]*)?" + TAIL, c):
            return True, "the builder runs its own code"
        return False, (f"REFUSED. The tool is on {where}. Commands allowed now: {K} status (what to do), {K} check, "
                       f"{K} test, and the commands that step's text names, each alone (only '| tail -N' may follow). Start with: {K} status")
    if tool in ("Write", "Edit", "NotebookEdit"):
        p = os.path.realpath(i.get("file_path") or i.get("notebook_path") or "")
        rel = os.path.relpath(p, os.path.realpath(h))
        if rel.startswith(".."):
            return False, "REFUSED. Nothing outside the tool's home may be written."
        top = rel.split(os.sep)[0]
        if top in (".keeper", ".claude", "receipts") or rel in ("card.parquet", "STATUS.md"):
            return False, "REFUSED. The keeper's own files, the card and the receipts are written only by the keeper."
        if not mine:
            return False, f"REFUSED. The tool is on {where}. Nothing of yours may be written now. End your turn."
        if rel in s.get("locks", {}):
            return False, f"REFUSED. {rel} is locked. A locked test is never changed."
        if r == "builder":
            if top == "tests":
                return False, "REFUSED. The tests belong to the tester. The builder never writes them."
            ok = (rel == "SCOPE.md" and sid == "B1") or (rel == "ARCHITECTURE.md" and sid in ("B6", "B8")) or \
                 (rel == "decisions.toml" and sid in ("B1", "B2", "B3", "B4", "B5", "B6", "B7")) or \
                 (top == "src" and rel.endswith(".py") and sid == "B7")
            ok = ok or (top == "proof" and rel.endswith(".py") and sid == "B7")
            ok = ok or (rel == "answers.toml" and sid in ("B2", "B3", "B4", "B5"))
            return (True, f"the file of step {sid}") if ok else (
                False, f"REFUSED. The tool is on {where}. {rel} is not what this step writes. Run: {K} status")
        if r != "tester":
            return False, f"REFUSED. The tool is on {where}. Nothing of yours may be written now."
        if top == "src" or rel in ("SCOPE.md", "ARCHITECTURE.md"):
            return False, "REFUSED. The code and the documents belong to the builder. The tester never writes them."
        ok = (rel == "READ_BACK.md" and sid == "R0") or (rel == "answers.toml" and sid in ("T1", "J1", "T2", "T3", "V1")) or \
             (top in ("tests", "judge") and rel.endswith(".py") and rel != "tests/conftest.py" and sid == "T2") or \
             (top == "judge" and rel.endswith(".py") and sid == "V1") or \
             (top == "tests" and os.path.basename(rel).startswith("test_extra_") and rel.endswith(".py") and sid == "T3")
        return (True, f"a test file of step {sid}") if ok else (
            False, f"REFUSED. The tool is on {where}. {rel} is not what this step writes. Run: {K} status")
    if tool in ("Read", "Grep", "Glob"):
        p = i.get("file_path") or i.get("path") or ""
        if r == "tester" and sid == "R0" and p and re.search(r"/\.keeper(/|$)|/testlab/asks(/|$)", os.path.realpath(p)):
            return False, "REFUSED. At the fresh reader's step the requester's answers stay hidden: work the examples out from ASK.md and the real files."
        if r == "tester" and sid in ("T1", "J1", "T2") and p and os.path.relpath(os.path.realpath(p), os.path.realpath(h)).startswith("src"):
            return False, "REFUSED. The tests are written from the scope and the card, before the tester sees any code."
        return True, "reading"
    if tool in ("WebSearch", "WebFetch"):
        if r == "builder" and sid == "B3":
            return True, "the outside search of step B3"
        return False, f"REFUSED. The web is searched only in the look-up step (B3). The tool is on {where}."
    return False, f"REFUSED. The tool {tool} is not part of this work."


def what(d):
    i = d.get("tool_input", {})
    return str(i.get("file_path") or i.get("command") or i.get("query") or i.get("url") or i.get("pattern") or i.get("path") or "")[:400]


def queued(h):
    """The tool waits in the scheduler's queue (testlab/keeper/scheduler.py, 8 Dec 2026 14:45Z): its member may stop."""
    kdir = os.path.join(TL, "keeper")
    if not os.path.exists(os.path.join(kdir, "schedule.toml")):
        return False
    try:
        with open(os.path.join(os.path.dirname(TL), "ops", "scheduler", "batch.json"), encoding="utf-8") as fh:
            return os.path.basename(h) not in json.load(fh).get("active", {})
    except (OSError, ValueError, AttributeError):
        return False


def waits_outside(h):
    """The step waits on the keeper's own runner outside the session (T3, B7's real tests, V1): the member may end its turn;
    the runner wakes it. 8 Dec 2026 14:36Z: tester2's stop was refused three times while k check said "WAIT ... end your turn"."""
    return any(os.path.exists(os.path.join(h, ".keeper", f)) for f in ("t3_run_request", "real_run_request", "v1_run_request"))


def main():
    who, mode = sys.argv[1], sys.argv[2]
    d = json.load(sys.stdin)
    h = os.environ.get("KEEPER_HOME")
    dk = os.path.join(TL, ".desk", who)
    if not h and os.path.exists(dk):
        with open(dk, encoding="utf-8") as fh:
            h = os.path.join(TL, "tools", fh.read().strip())
    if who in SEATS and mode in ("prompt", "stop"):        # a seat has other work: only its actions in the tool's home are held
        return 0
    if mode == "prompt":
        print(f"[step keeper] The test lab's tools are held by the step keeper. You are the {who.upper()}. Before anything else "
              f"run: {K} tools, then {K} take <the tool whose step is yours>, then {K} status")
        return 0
    if h is None:
        s, st = {"pos": 0, "locks": {}, "blocked": None}, None
        if mode == "stop":
            return 0
    else:
        s = state(h)
        st = step(s)
    sid = st["id"] if st else "done"
    if mode == "stop" and h:
        cp = os.path.join(h, ".keeper", f"stops_{who}.json")
        n = 0
        if os.path.exists(cp):
            with open(cp) as fh:
                n = json.load(fh).get(sid, 0)
        if st is not None and st["who"] == role(who, s) and (s.get("crew") or {}).get(st["who"], st["who"]) == who and not s.get("blocked") \
                and not s.get("review_pending") and n < 3 and not queued(h) and not waits_outside(h):   # while the reviewer reads, the member may stop
            os.makedirs(os.path.dirname(cp), exist_ok=True)
            with open(cp, "w") as fh:
                json.dump({sid: n + 1}, fh)
            print(f"REFUSED to stop. Step {sid} ({st['name']}) is open and it is yours. Go on: {K} status. "
                  f"If you truly cannot go on: {K} blocked \"<the reason>\"", file=sys.stderr)
            return 2
        return 0
    ok, why = decide(who, d, h, s, st)
    log = os.path.join(h, ".keeper") if h else os.path.join(TL, ".desk")
    os.makedirs(log, exist_ok=True)
    with open(os.path.join(log, "hook_log.jsonl"), "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"at": now(), "who": who, "step": sid, "tool": d.get("tool_name"),
                             "what": what(d), "allowed": ok, "why": why}) + "\n")
    if ok:
        return 0
    print(why, file=sys.stderr)
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except Exception as e:                                   # fail closed: an error in the hook refuses the action
        print(f"REFUSED. The keeper's hook failed ({type(e).__name__}: {e}). Say so in your hand-back.", file=sys.stderr)
        sys.exit(0 if len(sys.argv) > 2 and sys.argv[2] in ("prompt", "stop") else 2)
