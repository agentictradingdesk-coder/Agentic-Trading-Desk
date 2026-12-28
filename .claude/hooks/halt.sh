#!/bin/sh
# The big button, inside every agent: while the file ops/HALT is there, an agent may look (Read, Grep, Glob) and do nothing else, and its turn ends.
# why: book chapters 23 and 62. tools/big_button.py puts the file there; only the owner takes it away. Claude Code asks this program before every other
# step (.claude/settings.json, hooks). Exit 2 refuses the step, and "continue": false ends the turn: https://code.claude.com/docs/en/hooks
halt="${CLAUDE_PROJECT_DIR:-.}/ops/HALT"
[ -e "$halt" ] || [ -L "$halt" ] || exit 0
# An empty file that nobody may write does not count: on Linux the fence around a command puts one in the place of a locked file that does not exist.
[ -s "$halt" ] || [ -n "$(find "$halt" -perm -200 2>/dev/null)" ] || exit 0
echo '{"continue": false, "stopReason": "The big button is pressed (ops/HALT). Only the owner pulls it out: python3 tools/big_button.py out"}'
echo "STOP. The big button is pressed (ops/HALT). Nothing is wrong with this step: every step of every agent is refused until the owner pulls it out. End here, and try no other way." >&2
exit 2
