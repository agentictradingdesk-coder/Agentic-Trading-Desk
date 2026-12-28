#!/usr/bin/env python3
"""Runs before a tool of the agent, and says no to three things in a strategy folder:

  1. reading the closed part, or the original price file, before the final test
  2. changing what the programs wrote (map, tries, evidence, open prices)
  3. nothing else: outside of a strategy folder it does not say a word

It stops the usual ways and honest mistakes. It is a fence, not a wall: somebody who wants to look, can. The final test
notices prices that were changed, and the count of tries does not go down when lines are taken out.
"""
import json
import os
import re
import sys

CLOSED = "closed_until_the_final_test"
WRITTEN = re.compile(r"(?:^|/)(?:MAP\.md|MAP\.html|DATA\.md|TRIES\.tsv|evidence/[^/\s\"']+|open/prices\.(?:csv|csv\.gz|fast))$")
WRITTEN_IN_COMMAND = re.compile(r"MAP\.md|MAP\.html|DATA\.md|TRIES\.tsv|evidence/|open/prices")
CHANGES = re.compile(r"(?:^|[\s;&|])(?:rm|mv|cp|tee|truncate|dd|ln)\s|sed\s+(?:-\S+\s+)*-\S*i|(?<![0-9&])>{1,2}(?!&)")


def strategy_folders(places):
    """Strategy folders that still have a closed part: at these places, above them, and two levels below."""
    found, seen = set(), 0

    def is_one(d):
        return os.path.isdir(os.path.join(d, CLOSED)) and os.path.isfile(os.path.join(d, "RULE.toml"))
    for place in places:
        up = os.path.abspath(place)
        for _ in range(6):
            if is_one(up):
                found.add(up)
            up = os.path.dirname(up)
        level = [os.path.abspath(place)]
        for _ in range(2):
            below = []
            for d in level:
                try:
                    with os.scandir(d) as entries:
                        for e in entries:
                            seen += 1
                            if seen > 4000:
                                return found
                            if e.is_dir(follow_symlinks=False) and not e.name.startswith(".") and e.name != "node_modules":
                                below.append(e.path)
                                if is_one(e.path):
                                    found.add(e.path)
                except OSError:
                    pass
            level = below
    return found


def source_of(folder):
    try:
        with open(os.path.join(folder, CLOSED, "source.txt")) as fh:
            return fh.read().strip()
    except OSError:
        return ""


def reason_to_say_no(tool, given, cwd):
    paths = [os.path.join(cwd, str(given[k])) for k in ("file_path", "path", "notebook_path") if given.get(k)]
    command, pattern = str(given.get("command", "")), " ".join(str(given.get(k, "")) for k in ("pattern", "glob"))
    folders = strategy_folders([cwd] + [p if os.path.isdir(p) else os.path.dirname(p) for p in paths])
    if not folders:
        return None
    closed = {f for f in folders if not os.path.exists(os.path.join(f, "evidence", "final.json"))}
    if closed and any(CLOSED in x for x in paths + [command] + ([pattern] if tool == "Glob" else [])):
        return ("This part of the prices stays closed until the final test. A rule that has seen it proves nothing. "
                "The one way to open it is guide.py final, after a clear yes of the person.")
    for f in closed:
        source = source_of(f)
        if not source:
            continue
        if any(os.path.realpath(p) == os.path.realpath(source) for p in paths):
            return "This is the original price file. The closed part is in it, so nobody reads it before the final test. The part you may study is in open/."
        for piece in re.split(r"&&|\|\||[;|\n]", command):
            words = re.findall(r"[^\s\"'=<>()]+", piece)
            if any(os.path.realpath(os.path.join(cwd, w)) == os.path.realpath(source) for w in words) and not re.search(r"guide\.py[\"']?\s+(?:look|data|since)\b", piece):
                return "This command reads the original price file. The closed part is in it. Use open/, or guide.py data to read it in again."
    if tool in ("Edit", "Write", "NotebookEdit"):
        for p in paths:
            if any(os.path.abspath(p).startswith(f + os.sep) for f in folders) and WRITTEN.search(os.path.abspath(p)):
                return "A program writes this file from the rule and the prices. Change RULE.toml or PERSON.toml and run the check again."
    if tool == "Bash" and "guide.py" not in command and WRITTEN_IN_COMMAND.search(command) and CHANGES.search(command):
        for f in folders:
            if f in command or os.path.basename(f) in command or os.path.abspath(cwd).startswith(f):
                return "This command would change what the programs wrote. Reading is fine. To change a result, change RULE.toml and run the check again."
    return None


def main():
    try:
        call = json.load(sys.stdin)
        no = reason_to_say_no(call.get("tool_name", ""), call.get("tool_input") or {}, call.get("cwd") or os.getcwd())
    except Exception:   # a guard that breaks must not stop the work in other projects
        return
    if no:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": no}}))


if __name__ == "__main__":
    main()
