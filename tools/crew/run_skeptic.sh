#!/bin/sh
# Start Skeptic, the project's outside reviewer, in OpenAI's Codex, with the project's own limits.
# usage: tools/run_skeptic.sh <subject> <file to review> [more files ...]
#        tools/run_skeptic.sh --sandbox-cmd '<shell command>'   (one command under the same limits, no model: for tests)
#        tools/run_skeptic.sh --prompt '<text>'                (a given prompt under the same limits: for tests)
# The owner's own Codex settings are NOT loaded (--ignore-user-config): on this Mac they run Codex without a sandbox.
# Limits (Codex permission profile "skeptic"): read the project, the minimal system paths and Homebrew's programs (Codex
# itself lives there); write only reviews/skeptic/;
# the held-back data denied at both paths; the owner's folder of secrets denied; no network; never asks for approval, so a refused command stays refused.
# Tests: tools/tests/skeptic_lock_tests.sh (run them again after every Codex update).
# why: book chapter 10 (the Codex lock)
set -eu
LAB=$(cd "$(dirname "$0")/.." && pwd); case "$LAB" in */tools) LAB=${LAB%/tools};; esac   # started by its real path in tools/<folder>/
STORE=$(cd "$LAB/data" && pwd -P)
# the owner's folder of secrets (the world keys, the gold reads; book chapter 22), denied by name wherever it is:
# the minimal system paths include the temporary folders, so a folder there would otherwise be readable
OWNDENY=""
for d in $(python3 -c 'import sys; sys.path.insert(0, sys.argv[1] + "/.claude/hooks"); import guard_paths; print(" ".join(guard_paths.secret_dirs(sys.argv[1])))' "$LAB" 2>/dev/null); do
  [ -d "$d" ] && OWNDENY="$OWNDENY,\"$(cd "$d" && pwd -P)\"=\"deny\""
done
FS="permissions.skeptic.filesystem={\":minimal\"=\"read\",\"/opt/homebrew\"=\"read\",\"/opt/homebrew/var\"=\"deny\",\"$STORE/hidden\"=\"deny\"$OWNDENY,\":workspace_roots\"={\".\"=\"read\",\"reviews/skeptic\"=\"write\",\"data/hidden\"=\"deny\"}}"
NET='permissions.skeptic.network.enabled=false'
if [ "${1:-}" = "--sandbox-cmd" ]; then
  exec codex sandbox -C "$LAB" -c "$FS" -c "$NET" -P skeptic -- /bin/sh -c "$2"
fi
[ ! -e "$LAB/ops/HALT" ] || { echo "run_skeptic: ops/HALT is there: nothing starts until the owner removes it" >&2; exit 2; }
if [ "${1:-}" = "--prompt" ]; then   # a given prompt under the same limits: for the lock tests only
  prompt=$2
else
  [ $# -ge 2 ] || { sed -n 3,4p "$0"; exit 2; }
  subject=$1; shift
  date=$(date -u +%Y-%m-%d)
  prompt=$(sed -e "s#<files to review>#$*#" -e "s#<date>_<subject>#${date}_${subject}#" "$LAB/prompts/start_skeptic.md")
fi
exec codex exec --ignore-user-config -C "$LAB" \
  -c 'approval_policy="never"' -c 'default_permissions="skeptic"' -c "$FS" -c "$NET" \
  -c 'model_reasoning_effort="high"' \
  "$prompt" < /dev/null   # stdin closed: codex exec otherwise waits for more input when not run from a terminal
