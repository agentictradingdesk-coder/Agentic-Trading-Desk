#!/bin/sh
# Start the gold judge (book chapter 11) in OpenAI's Codex, under limits like Skeptic's (tools/run_skeptic.sh).
# usage: tools/run_gold.sh <read folder>                          (tools/gold.py read calls it, from the owner's job)
#        tools/run_gold.sh --sandbox-cmd '<shell command>' <read folder>   one command under the same limits (tests)
# The judge is a model of another maker than the crew's, so it does not share the crew's blind spots, and it is never
# one of the crew. The owner's own Codex settings are NOT loaded (--ignore-user-config).
# Limits (Codex permission profile "gold"): read the minimal system paths, Homebrew's programs and the world key
# (<owner folder>/keys); read and write only the read folder (<owner folder>/gold/<read>: CLAIMS.tsv in, JUDGE.tsv out);
# nothing of the lab; no network; never asks for approval, so a refused command stays refused.
# Tests: tools/tests/run_tests.py SC6 (the lock, with no model).
# why: book chapter 18
set -eu
LAB=$(cd "$(dirname "$0")/.." && pwd); case "$LAB" in */tools) LAB=${LAB%/tools};; esac   # started by its real path in tools/<folder>/
if [ "${1:-}" = "--sandbox-cmd" ]; then CMD=$2; READ=$3; else CMD=""; READ=${1:?usage: tools/run_gold.sh <read folder>}; fi
READ=$(cd "$READ" && pwd -P)
KEYS=$(cd "$READ/../../keys" && pwd -P)
FS="permissions.gold.filesystem={\":minimal\"=\"read\",\"/opt/homebrew\"=\"read\",\"/opt/homebrew/var\"=\"deny\",\"$KEYS\"=\"read\",\":workspace_roots\"={\".\"=\"write\"}}"
NET='permissions.gold.network.enabled=false'
if [ -n "$CMD" ]; then
  exec codex sandbox -C "$READ" -c "$FS" -c "$NET" -P gold -- /bin/sh -c "$CMD"
fi
prompt=$(sed -e "s#<key file>#$KEYS/key.json#" "$LAB/prompts/start_gold.md")
exec codex exec --ignore-user-config --skip-git-repo-check -C "$READ" \
  -c 'approval_policy="never"' -c 'default_permissions="gold"' -c "$FS" -c "$NET" \
  -c 'model_reasoning_effort="medium"' \
  "$prompt" < /dev/null   # stdin closed: codex exec otherwise waits for more input when not run from a terminal
