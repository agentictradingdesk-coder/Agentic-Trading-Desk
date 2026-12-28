#!/usr/bin/env python3
"""What the owner is asked, and what the crew decides itself. Only what stands in team.toml [inbox] owner_is_asked_about goes to the owner as a question;
here that is MONEY, LIVE TRADING and SAFETY. Everything else an agent decides, does, and says what it did.

usage: python3 tools/owner_ask_check.py text <file|->    OK, or REFUSED with the reason and the question it has found; exit 0 or 2
       python3 tools/owner_ask_check.py hook             for a hook before an agent posts to the owner: reads the call on stdin; exit 2 stops it
       python3 tools/owner_ask_check.py audit [--send]   what the open sessions on this computer asked the owner since the last time (only the new part of
                                                         each record); with --send, each one that asked gets one message (the flow guard, once an hour)
why: book chapters 21 and 63. 10 December 2026, rule 1 of our crew: a desk that asks its owner twenty times a day does not run without him.
A plain notice always goes through, and so does a question that is marked: "MONEY: may I buy ...?". Data at risk, a hole in a lock or harm to somebody is
SAFETY, so this program never stops a warning. The mail (tools/inbox.py) asks it for every message to the owner. Each question is one line of
ops/owner_asks/OWNER_ASKS.tsv. A project whose list is empty has no such rule, and everything may be asked.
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
import subprocess
import sys

TOOLS = os.path.dirname(_TOOLFILE)
LAB = os.path.dirname(TOOLS)
sys.path.insert(0, TOOLS)
import team  # noqa: E402

LOG = os.environ.get("OWNER_ASKS_LOG") or os.path.join(LAB, "ops", "owner_asks", "OWNER_ASKS.tsv")   # tests set it
ASKED_ABOUT = ("MONEY", "LIVE TRADING", "SAFETY")      # when team.toml says nothing. SAFETY: data at risk, security or harm always reaches the owner
ASK = re.compile(
    r"\b(may i|shall i|should i|can i|could i|do i|shall we|should we|do you want|would you like|want me to|"
    r"do you agree|is (that|this) ok|ok(ay)? to|which (one|line|group|way|did you|do you)|what did you mean|"
    r"is (this|that) (what|the|right|it|how)|does (this|that) (match|read|look)|are (these|this)\b.{0,60}\bright|"
    r"or should|your (yes|go|ok|okay|word|call|decision|pick|check|view)|anything (you'd|missing)|"
    r"(is )?(anything|something) missing|is that it|do you (see|think|mean|agree|want|need|prefer))\b", re.I)
NEED = re.compile(
    r"\b(i need your (yes|go|ok|word|decision)|waits? (for|on) (your|you|the owner)|waiting (for|on) (your|you)|"
    r"needs? your (yes|go|ok|word|decision|check)|until you say|once you say|with your (yes|go)|you decide|"
    r"for you to decide|why it is yours|for the owner to decide)\b", re.I)
SHORT = re.compile(r"^\W*(go|ok|okay|agreed|right|yes or no|shall i|may i)\W*\?\W*$", re.I)
QSTART = re.compile(r"^\W*(may|shall|should|can|could|do|does|would|will|is|are|which|what|want|anything)\b", re.I)
WHO = re.compile(r"\b(you|your|i|we|me|tidy|baker|scribe|archie|maestro|sleuth|the (lab|crew|desk))\b", re.I)
NOT = re.compile(r"\b(nothing|no one|nobody|never|not|no longer|only money|instead of|don't|doesn't|didn't|won't|isn't|aren't)(?!\w)", re.I)   # 10 Dec: "refuse straight away instead of waiting for you" is not an ask
REPORTED = re.compile(r"\b(told|asked|taught|made|had)\s+(it|them|him|her|us|me|the \w+|\w+)\s+to\s+wait\b", re.I)  # a report of an old note ("told it to wait for your go"), not an ask


def asked_about():
    """The words that open the door to the owner (team.toml [inbox] owner_is_asked_about); an empty list: everything may be asked"""
    return tuple(team.load(LAB).get("inbox", {}).get("owner_is_asked_about", ASKED_ABOUT))


def marked(text):
    """Is this question marked with one of the words, as in "MONEY: may I buy it?"?"""
    return any(re.search(rf"\b{re.escape(w)}:", text or "") for w in asked_about())


def why():
    words = asked_about()
    return (f"this asks the owner for a decision, and here only {', '.join(words)} go to the owner. Decide it yourself, do it and say what you did, or ask the "
            "one who owns it (AGENTS.md says who decides what). If it really is one of these, write the word and a colon before the question, for example "
            f"{words[0]}: ... Data at risk, a security problem or harm always goes through.")


def question(text):
    """The first sentence that asks the owner for a decision, or None."""
    for s in re.split(r"(?<=[.?!])\s+|\n+", text or ""):
        tail = s.rsplit(":", 1)[-1]          # "One question: may these three go?"
        q = "?" in s and (ASK.search(s) or SHORT.search(s) or any(QSTART.search(x) and (WHO.search(x) or re.match(
            r"\W*(may|shall|should)\b", x, re.I)) for x in (s, tail)))
        if q or (NEED.search(s) and not NOT.search(s) and not REPORTED.search(s)):
            return " ".join(s.split())[:200]
    return None


def refusal(text):
    """None when this text may go to the owner, and otherwise the reason why not"""
    q = question(text)
    if q is None or not asked_about() or marked(text):
        return None
    return f"{why()} The question found: {q}"


def log(source, who, tool, verdict, q):
    try:
        os.makedirs(os.path.dirname(LOG), exist_ok=True)
        new = not os.path.exists(LOG)
        with open(LOG, "a", encoding="utf-8") as fh:
            if new:
                fh.write("utc\tsource\twho\ttool\tverdict\tquestion\n")
            t = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            fh.write("\t".join(" ".join(str(x).split()) for x in (t, source, who, tool, verdict, q)) + "\n")
    except OSError:
        pass


def hook_text(tool, inp):
    if tool.endswith("request_decision"):
        return json.dumps(inp, ensure_ascii=False) + "\nwhich do you want?"     # a decision card always asks
    return str(inp.get("text") or "")


POSTS = ("post_message", "request_decision")          # how a session writes to the owner: a message, or a card with a choice
PROJECTS = os.path.expanduser("~/.claude/projects")
STATE = os.path.join(LAB, "ops", "owner_asks", "audit_state.json")
SEAT_INBOX = {"STRATEGY": "strategy", "SCRIBE": "scribe", "TIDY": "tidy", "BAKER": "baker", "TESTLAB": "testlab",
              "LAYERS": "layers", "LIVE4": "live4", "ARCHIE": "archie", "MAESTRO": "maestro"}
FIRST_TAIL = 30 * 1024 * 1024          # a transcript seen for the first time: only its last 30 MB


def audit(send=False, projects=PROJECTS, state_path=STATE):
    """What the open sessions posted to the owner since the last audit: {seat: [(utc, question), ...]} of the refused ones."""
    try:
        with open(state_path, encoding="utf-8") as fh:
            st = json.load(fh)
    except (OSError, ValueError):
        st = {}
    offs, seats = st.setdefault("offsets", {}), st.setdefault("seats", {})
    found = {}
    now = datetime.datetime.now(datetime.timezone.utc).timestamp()
    for f in glob.glob(os.path.join(projects, "*", "*.jsonl")):
        try:
            size, mt = os.path.getsize(f), os.path.getmtime(f)
        except OSError:
            continue
        if f not in offs and now - mt > 2 * 3600:
            offs[f] = size                  # an old transcript: nothing new to read
            continue
        start = offs.get(f, max(0, size - FIRST_TAIL))
        if start > size:
            start = 0                       # rewritten
        if start == size:
            continue
        with open(f, "rb") as fh:
            fh.seek(start)
            chunk = fh.read(size - start)
        offs[f] = size
        cnt = seats.setdefault(f, {})
        for m in re.findall(rb"SEATS/([A-Z0-9_]+)/RESUME_", chunk):
            k = m.decode(); cnt[k] = cnt.get(k, 0) + 1
        for line in chunk.split(b"\n"):
            if b'"tool_use"' not in line or not any(p.encode() in line for p in POSTS):
                continue
            try:
                r = json.loads(line)
            except ValueError:
                continue
            for c in (r.get("message") or {}).get("content") or []:
                if not isinstance(c, dict) or c.get("type") != "tool_use":
                    continue
                n = c.get("name", "")
                if not n.endswith(POSTS):
                    continue
                text = hook_text(n, c.get("input") or {})
                q = question(text)
                if q is None or refusal(text) is None:
                    continue
                seat = max(cnt, key=cnt.get) if cnt else "UNKNOWN"
                found.setdefault(seat, []).append((str(r.get("timestamp", ""))[:16], q))
                log("audit", f"{seat} {os.path.basename(f)[:8]}", n.split("__")[-1], "refused", q)
    os.makedirs(os.path.dirname(state_path), exist_ok=True)
    tmp = state_path + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(st, fh)
    os.replace(tmp, state_path)
    if send:
        for seat, qs in found.items():
            body = (f"# Rule 1: you asked the owner {len(qs)} question(s) that are not {', '.join(asked_about())}\n\n"
                    + "\n".join(f"- {t}Z: {q}" for t, q in qs[:20])
                    + "\n\nDecide these yourself (do it, say what you did) or ask the seat that owns each one; what no seat"
                      " owns goes to labowner. Check every post first: python3 tools/owner_ask_check.py text - "
                      "(AGENTS.md Rule 1). Every one is in ops/owner_asks/OWNER_ASKS.tsv.\n")
            p = os.path.join(os.path.dirname(state_path), f"AUDIT_{seat}.md")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(body)
            subprocess.run([sys.executable, os.path.join(LAB, "tools", "inbox.py"), "send", "testlab",
                            SEAT_INBOX.get(seat, "labowner"), f"rule 1: {len(qs)} question(s) to the owner", "--file", p],
                           capture_output=True, text=True, timeout=60)
    return found


def main(a):
    if a == ["hook"]:
        try:
            d = json.load(sys.stdin)
        except ValueError:
            return 0
        tool, inp = d.get("tool_name", ""), d.get("tool_input") or {}
        text = hook_text(tool, inp)
        q = question(text)
        if q is None:
            return 0
        who = f"{d.get('cwd', '')} {str(d.get('session_id', ''))[:8]}"
        no = refusal(text)
        log("thread", who, tool.split("__")[-1], "refused" if no else "asked", q)
        if no:
            print(f"REFUSED by {os.path.abspath(__file__)}: {no}", file=sys.stderr)
        return 2 if no else 0
    if a[:1] == ["audit"]:
        found = audit(send="--send" in a)
        for seat, qs in sorted(found.items()):
            print(f"{seat}\t{len(qs)}\t{qs[0][1][:120]}")
        return 0
    if len(a) == 2 and a[0] == "text":
        if a[1] == "-":
            text = sys.stdin.read()
        else:
            with open(a[1], encoding="utf-8") as fh:
                text = fh.read()
        r = refusal(text)
        print("OK" if r is None else f"REFUSED: {r}")
        return 0 if r is None else 2
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
