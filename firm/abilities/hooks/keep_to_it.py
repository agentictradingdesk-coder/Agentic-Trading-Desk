#!/usr/bin/env python3
"""Runs before a tool of the agent, and says no to four things:

  1. saying yes, again or no in the place of a person
  2. changing what the keeper wrote: the log of a work, and the note that an ability was tried
  3. writing a file of a work that the open step does not have to leave
  4. looking at files that are not for the eyes of the open step

It stops shortcuts and honest mistakes. It is a fence, not a wall: the keeper looks at every file again anyway.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KEEPERS = ("_log.jsonl", "_log.end", "READY.json")
CHANGES = re.compile(r"(?:^|[\s;&|(])(?:rm|mv|cp|tee|truncate|dd|ln|install|rsync)\s|sed\s+(?:-\S+\s+)*-\S*i|(?<![0-9&])>{1,2}(?!&)|\bopen\(|write")
AS_A_PERSON = re.compile(r"ability\.py[\"']?\s+(?:yes|again|no)\b|\.person\(")


def work_of(path):
    """(the work that this path belongs to, the name of the file in it), or (None, "")"""
    folder, file = (path, "") if os.path.isdir(path) else os.path.split(path)
    if not os.path.isfile(os.path.join(folder, KEEPERS[0])):
        return None, ""
    from keeper.work import Work
    try:
        return Work(folder), file
    except Exception:                                                          # a broken log: the keeper says so itself
        return None, ""


def reason_to_say_no(tool, given, cwd):
    paths = [os.path.normpath(os.path.join(cwd, str(given[k]))) for k in ("file_path", "path", "notebook_path") if given.get(k)]
    command = str(given.get("command", ""))
    if AS_A_PERSON.search(command):
        return "Only a person says yes, again or no, in a terminal of their own. Show them what there is to decide, and wait."
    writes = tool in ("Edit", "Write", "NotebookEdit") or (tool == "Bash" and CHANGES.search(command))
    if writes and (any(os.path.basename(p) in KEEPERS for p in paths) or any(k in command for k in KEEPERS)):
        return "Only the keeper writes this file. If a step is wrong, do the step again and call: ability.py done."
    if tool == "Bash":
        paths = [os.path.normpath(os.path.join(cwd, w)) for w in re.findall(r"[^\s\"'=<>();|&]+", command) if "/" in w or "." in w or "*" in w]
        if "ability.py" in command:
            return None
    for p in paths:
        work, file = work_of(os.path.dirname(p) if "*" in p else p)
        if not work or work.state != "open" or not work.step:
            continue
        may = work.to_see()
        if tool in ("Edit", "Write", "NotebookEdit") and file and file not in work.step.leaves:
            return f"The open step ({work.step.name}) leaves {' and '.join(work.step.leaves) or 'nothing'}, not {file}. What was right stays as it is."
        if work.step.sees and (("*" in p or not file) and tool != "Glob" and "ls " not in command + " " or file and file not in may and os.path.exists(p)):
            return f"The open step ({work.step.name}) may look at {' and '.join(may)}, and at nothing else. Whoever has seen more cannot do it."
    return None


def main():
    try:
        call = json.load(sys.stdin)
        no = reason_to_say_no(call.get("tool_name", ""), call.get("tool_input") or {}, call.get("cwd") or os.getcwd())
    except Exception:                                                          # a guard that breaks must not stop the work in other projects
        return
    if no:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": no}}))


if __name__ == "__main__":
    main()
