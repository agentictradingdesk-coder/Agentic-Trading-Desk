#!/usr/bin/env python3
"""Runs before a tool of an agent that has a terminal, and says no to three things:

  1. signing, refusing or making a key in the place of a person
  2. writing where only the desk writes: the record, the prices it took, the orders, the texts of the ideas, the work of the abilities
  3. looking at the keys of the people

It stops shortcuts and honest mistakes. It is a fence, not a wall: without the passphrase there is no signature anyway, and the desk notices every change.
"""
import json
import os
import re
import sys

ONLY_THE_DESK = {"record": "The record is written by the desk.", os.path.join("data", "prices.csv"): "The desk takes its prices itself. New ones go into data/in/.", os.path.join("data", "last.csv"): "The desk writes this.",
                 os.path.join("data", "made"): "The desk writes this.", "orders": "Orders go through the desk, and what was traded comes from your broker, through a program of your own.",
                 "ideas": "An idea is written down with the tool idea. A changed text sends it back to the beginning.", "runs": "The files of a work are written with the tool write, one step after the other."}
CHANGES = re.compile(r"(?:^|[\s;&|(])(?:rm|mv|cp|tee|truncate|dd|ln|install|rsync|touch)\s|sed\s+(?:-\S+\s+)*-\S*i|(?<![0-9&])>{1,2}(?!&)|\bopen\(|write")
AS_A_PERSON = re.compile(r"desk\.py[\"']?\s+(?:--desk\s+\S+\s+)?(?:sign|refuse|again|key|drill|down)\b")
BY_THE_BACK_DOOR = re.compile(r"\.(?:sign|refuse|new_key|again)\(|DESK_SECRET|record\.write\(")


def place(path):
    """(the folder of the desk to which this path belongs, the rest of the path), or (None, "")"""
    folder, rest = path, ""
    while True:
        if os.path.isfile(os.path.join(folder, "DESK.toml")):
            return folder, rest
        up, name = os.path.split(folder)
        if up == folder:
            return None, ""
        folder, rest = up, os.path.join(name, rest) if rest else name


def reason_to_say_no(tool, given, cwd):
    command = str(given.get("command", ""))
    paths = [os.path.normpath(os.path.join(cwd, os.path.expanduser(str(given[k])))) for k in ("file_path", "path", "notebook_path") if given.get(k)]
    if tool == "Bash":
        paths = [os.path.normpath(os.path.join(cwd, os.path.expanduser(w))) for w in re.findall(r"[^\s\"'=<>();|&]+", command) if "/" in w or "." in w or w in ONLY_THE_DESK]
        if AS_A_PERSON.search(command):
            return "Only a person can do this, in a terminal of their own: they sign it with their name. Show them the question and what speaks for and against it, and give them the line to type."
        if "desk" in command.lower() and BY_THE_BACK_DOOR.search(command):
            return "Nobody signs for a person, and nobody writes the record by hand. Show them the question, and wait."
    keys = os.path.realpath(os.path.expanduser(os.environ.get("DESK_KEYS") or "~/.desk_keys"))
    if any(os.path.realpath(p) == keys or os.path.realpath(p).startswith(keys + os.sep) for p in paths):
        return "These are the keys with which people sign. They are not for an agent, also not to look at."
    if tool in ("Edit", "Write", "NotebookEdit") or tool == "Bash" and CHANGES.search(command) and "desk.py" not in command:
        for p in paths:
            _, rest = place(p)
            for what, why in ONLY_THE_DESK.items() if rest else ():
                if (rest == what or rest.startswith(what + os.sep)) and not rest.startswith(os.path.join("data", "in")):
                    return f"{why} Nothing was changed."
    return None


def main():
    try:
        call = json.load(sys.stdin)
        no = reason_to_say_no(call.get("tool_name", ""), call.get("tool_input") or {}, call.get("cwd") or os.getcwd())
    except Exception:                                                          # noqa: BLE001  a guard that breaks must not stop the work in other projects
        return
    if no:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": no}}))


if __name__ == "__main__":
    main()
