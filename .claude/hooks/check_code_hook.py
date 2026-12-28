#!/usr/bin/env python3
"""After every edit of a .py file inside the project, run the project's code checks on it (tools/check_code.py).

why: book chapter 8
Runs as a Claude Code PostToolUse hook (.claude/settings.json) for Edit and Write. The edit has already happened; exit 2
shows the failures to the agent that made it, so it fixes them in the same session. Any other file, or a file outside the
project, passes untouched. The check takes well under a second: it reads the code, it does not run it.
"""
import json
import os
import subprocess
import sys


def main():
    data = json.load(sys.stdin)
    tin = data.get("tool_input") or {}
    path = tin.get("file_path") or ""
    cwd = data.get("cwd") or os.getcwd()
    lab = os.path.realpath(os.environ.get("CLAUDE_PROJECT_DIR") or cwd)
    full = os.path.realpath(path if os.path.isabs(path) else os.path.join(cwd, path))
    if not full.endswith(".py") or not full.startswith(lab + os.sep) or not os.path.isfile(full):
        sys.exit(0)
    r = subprocess.run([sys.executable, os.path.join(lab, "tools", "check_code.py"), full], capture_output=True, text=True)
    if r.returncode:
        sys.stderr.write("The project's code checks failed on " + os.path.relpath(full, lab) + ". Fix these before you run it:\n"
                         + r.stdout)
        sys.exit(2)
    sys.exit(0)


if __name__ == "__main__":
    main()
