#!/bin/zsh
# The one door an agent starts through. It gives the agent a clean environment (none of the owner's variables, so no
# tokens or passwords reach it or the programs it runs), adds the data tables as the one folder the agent may read besides
# the project, and, for an unattended run, answers every permission prompt "no": a night run never waits for an answer and
# never widens its own limits. It starts the agent with only the project's own settings and the outside tool servers
# team.toml names for that agent (tools/mcp_config.py): the owner's own connectors, plugins and user settings stay with
# the owner. Doc never starts on a study whose question fails tools/check_question.py.
# why: book chapters 2, 13, 16 and 22
#
# usage: tools/start_agent.sh <agent> [<study or task>] [--night] [--prompt <text> | --prompt-file <file>] [--max-turns <n>]
#   tools/start_agent.sh doc late-deliveries            the owner watches; any prompt comes to the owner
#   tools/start_agent.sh doc late-deliveries --night    unattended: printed output, every prompt refused
#   tools/start_agent.sh nitpick late-deliveries --prompt-file prompts/start_nitpick_question.md
# The start message is prompts/start_<agent>.md unless another is given; "<study>" in it becomes the study's name, and
# "<task>" the task's. Needs zsh (macOS has it; Linux: apt install zsh) and Claude Code.
set -eu

LAB=${0:A:h:h}
agent="" study="" night=0 prompt="" pfile="" turns=40
while (( $# )); do
  case $1 in
    --night) night=1 ;;
    --prompt) shift; prompt=$1 ;;
    --prompt-file) shift; pfile=$1 ;;
    --max-turns) shift; turns=$1 ;;
    -*) print -u2 "start_agent: unknown option $1"; exit 2 ;;
    *) if [[ -z $agent ]]; then agent=$1; elif [[ -z $study ]]; then study=$1; else print -u2 "start_agent: too many arguments"; exit 2; fi ;;
  esac
  shift
done
[[ -n $agent ]] || { print -u2 "usage: tools/start_agent.sh <agent> [<study>] [--night] [--prompt <text> | --prompt-file <file>] [--max-turns <n>]"; exit 2; }
[[ -f $LAB/.claude/agents/$agent.md ]] || { print -u2 "start_agent: no role file .claude/agents/$agent.md"; exit 2; }
[[ ! -e $LAB/ops/HALT ]] || { print -u2 "start_agent: ops/HALT is there: nothing starts until the owner removes it"; exit 2; }

[[ -z $study || -d $LAB/work/$study ]] || { print -u2 "start_agent: there is no folder work/$study"; exit 2; }

# The tables are added here, on the command line: the project's own settings cannot open a folder once reads outside the
# working folders are blocked. A project with no tables adds nothing more than its own folder.
TABLES=$(cd "$LAB/data/tables" 2>/dev/null && pwd -P) || TABLES=$LAB

# The tools a role may not use (team.toml [crew.forbidden_tools]) are refused by Claude Code itself on the start line: a
# role file's own tools: list is not enforced on a session started with --agent.
extra=()
forb=$(python3 -c 'import sys; sys.path.insert(0, sys.argv[1]); import team; print(",".join(team.load(sys.argv[2]).get("crew", {}).get("forbidden_tools", {}).get(sys.argv[3], [])))' "$LAB/tools" "$LAB" "$agent") || { print -u2 "start_agent: team.toml cannot be read"; exit 2; }
[[ -z $forb ]] || extra+=(--disallowed-tools "$forb")

# Folders outside the project that this member may read and never write (team.toml [read_reach]; tools/read_reach.py gives
# a sandbox that refuses writes there at the operating system's level). A member with no entry gets nothing.
if [[ $agent != tidy ]]; then
  rr=$(mktemp "${TMPDIR:-/tmp}/read_reach.XXXXXX") || { print -u2 "start_agent: no temp file for $agent's read folders"; exit 2; }
  dirs=$(python3 "$LAB/tools/read_reach.py" "$agent" "$rr") || { print -u2 "start_agent: $agent's read folders were refused (team.toml [read_reach])"; exit 2; }
  if [[ -s $rr ]]; then
    for d in ${(f)dirs}; do extra+=(--add-dir "$d"); done
    extra+=(--settings "$rr")
  fi
fi

if [[ -z $prompt ]]; then
  f=${pfile:-prompts/start_$agent.md}
  [[ $f == /* ]] || f=$LAB/$f
  [[ -f $f ]] || { print -u2 "start_agent: no start message $f"; exit 2; }
  prompt=$(<$f)
fi
[[ -z $study ]] || { prompt=${prompt//"<study>"/$study}; prompt=${prompt//"<task>"/$study}; }

# A drive has no room left: tools/space_watch.py has put this file down (docs/SPACE.toml; book chapters 24 and 30). Work goes on, but nobody begins
# anything big. The program takes the file away again by itself.
if [[ -f $LAB/ops/space/STOP_SCRATCH.txt ]]; then
  prompt="THE DISK IS NEARLY FULL (ops/space/STOP_SCRATCH.txt says which drive). Begin nothing that writes much: no new scratch folder, no big run, no copy, no download. Clear what you have left in your own scratch folder, then do the rest of the task.

$prompt"
fi

# Doc starts a study only on a question that passes tools/check_question.py. A task folder (TASK.md) has no question.
if [[ $agent == doc && -n $study && ! -f $LAB/work/$study/TASK.md ]]; then
  qc=$(python3 "$LAB/tools/check_question.py" "$LAB/work/$study" 2>&1) || {
    fails=(${(M)${(f)qc}:#FAIL*}); (( ${#fails} )) || fails=("$qc")
    print -u2 "start_agent: the question of $study does not pass tools/check_question.py, so Doc does not start:"
    print -u2 -l -- $fails
    exit 2
  }
fi

# Where are we, and are we getting closer? A member who carries a job over several runs starts only after a program has looked:
# the last result comes out again, and the number of what is still missing has moved (tools/job_state.py; book chapters 17 and 18). What
# it saw stands at the end of the start message. With the owner at the keyboard a no is shown, and the owner decides.
carries=0
if [[ -n $study ]]; then
  python3 -c 'import sys; sys.path.insert(0, sys.argv[1]); import team; sys.exit(0 if sys.argv[3] in team.load(sys.argv[2]).get("state", {}).get("members", []) else 1)' "$LAB/tools" "$LAB" "$agent" && carries=1
fi
if (( carries )); then
  where=$(python3 "$LAB/tools/job_state.py" open "work/$study") || { (( night == 0 )) || exit 4; where=""; }
  [[ -z $where ]] || prompt+=$'\n\n'$where
fi

# What must never happen in this house, a few lines, comes with every job (docs/SHEET.toml; tools/sheet.py; book chapter 26).
if [[ -f $LAB/docs/SHEET.toml && -f $LAB/tools/sheet.py ]]; then
  never=$(python3 "$LAB/tools/sheet.py" back) && [[ -n $never ]] && prompt+=$'\n\n'$never
fi

CLAUDE=$(command -v claude || true)
[[ -n $CLAUDE ]] || CLAUDE=$HOME/.local/bin/claude
[[ -x $CLAUDE ]] || { print -u2 "start_agent: claude not found"; exit 2; }

cd "$LAB"
# The outside tool servers this agent may use, and nothing else: --strict-mcp-config ignores every other list of servers,
# and --setting-sources project,local leaves out the owner's user settings and the plugins that come with them.
mcp=$(python3 "$LAB/tools/mcp_config.py" "$agent") || mcp='{"mcpServers":{}}'
# The effort every agent runs at, from team.toml [models]; the exact model is in the role file.
effort=$(python3 -c 'import sys; sys.path.insert(0, sys.argv[1]); import team; print(team.load(sys.argv[2]).get("models", {}).get("effort", ""))' "$LAB/tools" "$LAB" 2>/dev/null) || effort=""
[[ $effort == (low|medium|high|xhigh|max) ]] || { print -u2 "start_agent: team.toml [models] effort is missing or not a level (low, medium, high, xhigh, max)"; exit 2; }
# The rules every agent reads (AGENTS.md, imported by CLAUDE.md) arrive by themselves only in a folder the owner has
# trusted; in any other folder they are passed here, so no agent starts without them (tools/session_rules.py). The spend of
# one unattended run is capped from team.toml [usage].
rules=()
[[ $(python3 "$LAB/tools/session_rules.py" "$LAB") == loaded ]] || rules=(--append-system-prompt-file "$LAB/AGENTS.md")
budget=$(python3 -c 'import sys; sys.path.insert(0, sys.argv[1]); import team; v = float(team.load(sys.argv[2]).get("usage", {}).get("max_budget_usd", 0)); print(v if v > 0 else "")' "$LAB/tools" "$LAB" 2>/dev/null) || budget=""
[[ -n $budget ]] || { print -u2 "start_agent: team.toml [usage] max_budget_usd is missing or not a positive number"; exit 2; }
# A clean environment: only these variables reach the agent and every program it runs.
me=${USER:-$(id -un)}
clean=(env -i HOME="$HOME" USER="$me" LOGNAME="${LOGNAME:-$me}" LANG="${LANG:-en_US.UTF-8}" TERM="${TERM:-dumb}"
       ${CLAUDE_CONFIG_DIR:+CLAUDE_CONFIG_DIR="$CLAUDE_CONFIG_DIR"}   # the login the crew runs under, when the owner names one
       PATH="${CLAUDE:h}:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin")
if (( night )); then
  # One run per member at a time, or their records mix: the member's lock, given back when this script ends. A second
  # start is refused (exit 3).
  python3 "$LAB/tools/run_lock.py" take "$agent" "${study:--}" $$ || exit $?
  trap 'python3 "$LAB/tools/run_lock.py" release "$agent" '$$' >/dev/null 2>&1' EXIT
  # Is the AI away, used up or not answering? Then nobody is started, and nobody has failed: exit 75 means "not now" (tools/ai_away.py; book
  # chapters 3 and 24). A fault in that program never keeps the crew from working.
  if [[ -f $LAB/tools/ai_away.py ]]; then
    python3 "$LAB/tools/ai_away.py" may "$agent" >&2 || { r=$?; (( r != 75 )) || exit 75; print -u2 "start_agent: tools/ai_away.py ended with exit $r; going on without it"; }
  fi
  # A run that gets no answer from the AI service sits still for hours: the watchdog stops it after 10 minutes without
  # work (exit 124) and it is started again, up to 3 times.
  clean=(python3 "$LAB/tools/run_watchdog.py" "$agent" 600 -- $clean)
  mark=$(date +%s) rc=124 tries=0
  while (( rc == 124 && tries < 3 )); do
    (( tries == 0 )) || { print -u2 "start_agent: $agent got no answer from the AI service; started again ($tries of 3)"; sleep 30; }
    tries=$((tries + 1)) rc=0
    $clean "$CLAUDE" $extra --mcp-config "$mcp" --strict-mcp-config --setting-sources project,local --effort "$effort" $rules --agent "$agent" --add-dir "$TABLES" -p "$prompt" \
      --permission-mode acceptEdits --permission-prompts none --max-turns "$turns" --max-budget-usd "$budget" < /dev/null || rc=$?
  done
  # The run keeps its record (work/<study>/records/), where Tally and tools/session_record.py read it, and is told to
  # delete what it left in its scratch. The run's own exit status is passed on.
  python3 "$LAB/tools/keep_record.py" "$LAB" "$agent" "$study" "$mark" >&2 || print -u2 "start_agent: the record was not kept"
  python3 "$LAB/tools/scratch_check.py" "$LAB" "$agent" "${study:--}" "$mark" >&2 || true
  (( carries == 0 )) || python3 "$LAB/tools/job_state.py" count "work/$study" >&2 || print -u2 "start_agent: the yardstick was not counted"
  (( rc == 0 )) || print -u2 "start_agent: the run ended with exit $rc. If it reached its spend cap ($budget dollars, team.toml [usage]), it stopped without a word: python3 tools/context_report.py on its record shows how far it got."
  exit $rc
else
  exec $clean "$CLAUDE" $extra --mcp-config "$mcp" --strict-mcp-config --setting-sources project,local --effort "$effort" $rules --agent "$agent" --add-dir "$TABLES" "$prompt"
fi
