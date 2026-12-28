#!/usr/bin/env python3
"""The desk: Doc and Nitpick take turns on one study, from one question, until nothing is open.

usage: python3 tools/desk.py work/<study> [--turns N] [--max-turns T]
why: book chapter 10 (the pair)
The owner's command. The question is the only prompt; this program gives the turns. Doc works (prompts/start_doc_desk.md),
Nitpick reviews the way the work was done and writes findings in work/<study>/THREAD.md (prompts/start_nitpick_review.md),
Doc answers every finding by its number, Nitpick closes or keeps each one, and so on. It stops when a Nitpick turn ends
with no finding open (tools/check_thread.py) and PROPOSAL.md is filled, or after N turns each (default 4). Neither agent
judges whether the answer is good: that is the referee's (tools/referee.py), after the desk is done. Each turn is an
unattended night through tools/start_agent.sh, with its record kept. A Nitpick turn counts as a review only when its
kept record (work/<study>/records/) exists and shows no refused call: a review that could not write is no review, and the
desk never ends "done" on it (book Part 5 review, L-4.1). The desk keeps the thread's message lines after every turn in its
own memory, and stops when a turn edited or removed an earlier line, even one the agent committed; after each Nitpick turn
the owner's commit fixes the thread, and a failed commit stops the desk (L-4.3). Writes work/<study>/checks/desk_log.md,
one line per turn.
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
import os
import re
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(_TOOLFILE))
import check_thread  # noqa: E402
import session_record  # noqa: E402

LAB = os.path.realpath(os.path.dirname(os.path.dirname(_TOOLFILE)))
OWNER = ["-c", "user.name=owner", "-c", "user.email=owner@example.invalid", "-c", "commit.gpgsign=false"]


def opt(args, name, default, cast=int):
    return cast(args[args.index(name) + 1]) if name in args else default


def turn(agent, study, prompt, max_turns):
    t0 = time.time()
    r = subprocess.run(["zsh", os.path.join(LAB, "tools", "start_agent.sh"), agent, study, "--night", "--max-turns", str(max_turns),
                        "--prompt-file", prompt], cwd=LAB, capture_output=True, text=True, timeout=4 * 3600)
    return r.returncode, round(time.time() - t0), (r.stdout + "\n--- stderr ---\n" + r.stderr)


def thread_state(study_dir):
    r = subprocess.run([sys.executable, os.path.join(LAB, "tools", "check_thread.py"), study_dir], cwd=LAB, capture_output=True, text=True)
    m = re.search(r"(\d+) findings, (\d+) open", r.stdout)
    return (int(m.group(1)), int(m.group(2)), "FAIL" in r.stdout) if m else (0, 0, True)


def proposal_filled(study_dir):
    p = os.path.join(study_dir, "PROPOSAL.md")
    if not os.path.isfile(p):
        return False
    with open(p) as fh:
        return any(re.fullmatch(r"- claim: (yes|no)", l.strip()) for l in fh)


def thread_lines(study_dir):
    """The thread's message lines as they stand (check_thread's own reading); [] when there are none yet."""
    with open(os.path.join(study_dir, "THREAD.md")) as fh:
        body, _ = check_thread.messages(fh.read())
    return body or []


def records(study_dir, agent):
    return set(glob.glob(os.path.join(study_dir, "records", f"*_{agent}_*.jsonl")))


def review_refused(study_dir, before):
    """Why a Nitpick turn is no review, or None: no record kept of the turn, or a call the session refused."""
    new = sorted(records(study_dir, "nitpick") - before)
    if not new:
        return "no record kept of the turn"
    n = sum(session_record.counts(p, set())[0]["refused"] for p in new)
    return f"{n} refused call(s) in its record" if n else None


def owner_commit(message):
    """Commit everything as the owner; (ok, why). Nothing to commit is fine; a failed add or commit is not."""
    r = subprocess.run(["git", *OWNER, "add", "-A"], cwd=LAB, capture_output=True, text=True)
    if r.returncode != 0:
        return False, (r.stderr or r.stdout).strip()[-200:]
    if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=LAB, capture_output=True).returncode == 0:
        return True, ""
    r = subprocess.run(["git", *OWNER, "commit", "-q", "-m", message], cwd=LAB, capture_output=True, text=True)
    return r.returncode == 0, (r.stderr or r.stdout).strip()[-200:]


def log(study_dir, line):
    p = os.path.join(study_dir, "checks", "desk_log.md")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    new = not os.path.isfile(p)
    with open(p, "a") as fh:
        if new:
            fh.write("# Desk log\n\nOne line per turn (tools/desk.py): when, who, exit, seconds, findings and open after the turn.\n\n")
        fh.write(line + "\n")


def main():
    if sys.argv[1:2] in (["-h"], ["--help"]):
        print(__doc__)
        return
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    study_dir = os.path.realpath(a[0])
    if not study_dir.startswith(LAB + os.sep) or not os.path.isfile(os.path.join(study_dir, "THREAD.md")):
        sys.exit(f"REFUSED: {a[0]} is not a study of this project with a THREAD.md")
    study = os.path.basename(study_dir)
    turns, max_turns = opt(a, "--turns", 4), opt(a, "--max-turns", 100)
    outs = os.path.join(study_dir, "checks", "desk_out")
    os.makedirs(outs, exist_ok=True)
    kept = thread_lines(study_dir)           # the desk's own copy of the thread, out of the agents' reach
    for i in range(1, turns + 1):
        for agent, prompt in (("doc", "prompts/start_doc_desk.md"), ("nitpick", "prompts/start_nitpick_review.md")):
            before = records(study_dir, agent)
            rc, secs, out = turn(agent, study, prompt, max_turns)
            with open(os.path.join(outs, f"turn{i}_{agent}.txt"), "w") as fh:
                fh.write(out)
            now = thread_lines(study_dir)
            if now[:len(kept)] != kept:      # checked before any commit: an agent's own commit hides nothing from this
                log(study_dir, f"- stopped: an earlier line was edited or removed during {agent}'s turn {i} (thread FAIL)")
                print(f"stopped: an earlier line of the thread was edited or removed during {agent}'s turn {i}")
                sys.exit(1)
            kept = now
            refused = review_refused(study_dir, before) if agent == "nitpick" else None
            if agent == "nitpick":
                ok, why = owner_commit(f"desk: {study}, after Nitpick's turn {i}")
                if not ok:
                    log(study_dir, f"- stopped: the owner's commit failed after Nitpick's turn {i}: {why}")
                    print(f"stopped: the owner's commit failed after Nitpick's turn {i}: {why}")
                    sys.exit(1)
            n, k, bad = thread_state(study_dir)
            when = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")
            log(study_dir, f"- {when} turn {i} {agent}: exit {rc}, {secs} s, {n} findings, {k} open{', thread FAIL' if bad else ''}"
                + (f"; not a review: {refused}" if refused else ""))
            print(f"turn {i} {agent}: exit {rc}, {secs} s, {n} findings, {k} open" + (f"; not a review: {refused}" if refused else ""))
            if agent == "nitpick" and not refused and k == 0 and not bad and proposal_filled(study_dir):
                log(study_dir, f"- done after {i} turns: nothing open, PROPOSAL.md filled; the referee decides")
                print("done: nothing open and the proposal is written; the referee decides")
                return
    log(study_dir, f"- stopped after {turns} turns without agreement")
    print(f"stopped after {turns} turns: findings still open or no proposal")


if __name__ == "__main__":
    main()
