#!/usr/bin/env python3
"""The owner's hook that seals a study's plan. Agents cannot write work/<study>/PLAN.json; this hook writes the seal,
outside the sandbox, just before an agent's shell command that is exactly "python3 tools/plan.py work/<study>" (or the
same with --amend).

why: the owner's call of 3 Dec 2026 on the review of book Part 5, L-9.1 (the trading lab's docs/OWNER_CALLS_P3_20261203.md):
keep the plan's seal outside the agents' write area. Before, an agent sealed its own plan, so the seal was in its reach.
Runs as a Claude Code PreToolUse hook on Bash (.claude/settings.json), before the command and outside the sandbox
(docs/KNOWN_RISKS.md W2: hooks are the owner's code). The seal is tools/plan.py's own (plan.seal): the plan's
fingerprint, the time and the tries; an amendment also counts the results already seen. It acts only on that exact
command, run from the project folder, on a real study folder of the project (work/<name>, not a link) whose PLAN.md and
PLAN.json are not links; for any other command it does nothing. It never blocks a command (exit 0): the agent's command
then runs in the sandbox and finds the plan sealed, or prints plan.py's own refusal (a plan not complete, a seal after
results) and writes nothing.
"""
import json
import os
import re
import sys

LAB = os.path.realpath(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
CMD = re.compile(r"python3 tools/(?:\w+/)?plan\.py (work/[A-Za-z0-9][A-Za-z0-9_.-]*)/?( --amend)?")


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return
    if data.get("tool_name") != "Bash":
        return
    m = CMD.fullmatch(((data.get("tool_input") or {}).get("command") or "").strip())
    if not m or os.path.realpath(data.get("cwd") or os.getcwd()) != LAB:
        return
    study = os.path.join(LAB, m.group(1))
    if (os.path.islink(study) or not os.path.isdir(study)
            or os.path.realpath(study) != os.path.join(LAB, "work", os.path.basename(m.group(1)))):
        return
    if any(os.path.islink(os.path.join(study, f)) for f in ("PLAN.md", "PLAN.json")):
        return
    sys.path.insert(0, os.path.join(LAB, "tools"))
    import plan
    try:
        plan.seal(study, amend=bool(m.group(2)))
    except Exception:          # plan.py itself, run next by the agent, says what is wrong
        pass


if __name__ == "__main__":
    main()
    sys.exit(0)
