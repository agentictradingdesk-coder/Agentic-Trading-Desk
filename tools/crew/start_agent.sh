#!/bin/zsh
# The one door an agent starts through. It gives the agent a clean environment (none of the owner's variables, so no
# tokens or passwords reach it or the programs it runs), adds the data tables as the one folder outside the project
# the agent may read, and, for an unattended run, answers every permission prompt "no": a night run never waits for
# an answer and never widens its own limits. It also starts the agent with only the team's own settings and the outside
# tool servers team.toml names for that agent (tools/mcp_config.py): the owner's own connectors, plugins and user
# settings follow the owner into every session they start, the crew's included, unless the start line shuts them out.
# Doc never starts on a study whose question fails tools/check_question.py (the owner's call of 3 Dec 2026).
# why: book chapter 22
#      book chapter 22 (servers, plugins, settings)
#
# usage: tools/start_agent.sh <agent> [<study or task>] [--night] [--prompt <text> | --prompt-file <file>] [--max-turns <n>]
#   tools/start_agent.sh doc late-deliveries            the owner watches; any prompt comes to the owner
#   tools/start_agent.sh doc late-deliveries --night    unattended: printed output, every prompt refused
#   tools/start_agent.sh nitpick late-deliveries --prompt-file prompts/start_nitpick_question.md
# The start message is prompts/start_<agent>.md unless another is given; "<study>" in it becomes the study's name, and
# "<task>" (the start messages tools/team_design.py writes) the task's: tools/start_agent.sh <role> <task folder in work/>.
set -eu

LAB=${0:A:h:h}; [[ ${LAB:t} == tools ]] && LAB=${LAB:h}   # the real file sits in tools/<folder>/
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

# The tables are the only folder outside the project an agent may read. The project's own settings cannot open it
# once reads outside the working directories are blocked, so it is added here, on the command line.
TABLES=$(cd "$LAB/data/tables" 2>/dev/null && pwd -P) || { print -u2 "start_agent: data/tables not found"; exit 2; }

# The tools a role may not use (team.toml [crew.forbidden_tools]) are refused by Claude Code itself on the start line: a
# role file's own tools: list is not enforced on a session started with --agent (found 6 Dec 2026: Tidy used Edit).
extra=()
forb=$(python3 -c 'import sys; sys.path.insert(0, sys.argv[1]); import team; print(",".join(team.load(sys.argv[2]).get("crew", {}).get("forbidden_tools", {}).get(sys.argv[3], [])))' "$LAB/tools" "$LAB" "$agent") || { print -u2 "start_agent: team.toml [crew.forbidden_tools] could not be read"; exit 2; }
[[ -z $forb ]] || extra+=(--disallowed-tools "$forb")

# Tidy looks after the whole drives (the owner, 6 Dec 2026): it gets team.toml [tidy_drive] reach as working folders,
# and a sandbox that refuses writes into the never paths and reads of the owner's secrets at the operating system's
# level (tools/tidy_drive.py sandbox). Its hook holds the rest: no remove, move or write outside the project except
# through tools/tidy_drive.py (.claude/hooks/guard_bash.py, tidy_refusal). No other agent gets any of this.
if [[ $agent == tidy ]]; then
  sb=$(mktemp -t tidy_sandbox.XXXXXX) || { print -u2 "start_agent: no temp file for tidy's sandbox"; exit 2; }
  dirs=$(python3 "$LAB/tools/tidy_drive.py" sandbox "$sb") || { print -u2 "start_agent: tidy's reach could not be read (team.toml [tidy_drive])"; exit 2; }
  for d in ${(f)dirs}; do extra+=(--add-dir "$d"); done
  extra+=(--settings "$sb")
fi

# A member that keeps a running service (Scribe the live services, Baker the nightly build; the owner, 6 Dec 2026) reads
# where that service writes and never writes there: team.toml [read_reach] names the folders, and tools/read_reach.py
# gives a sandbox that refuses writes into each of them at the operating system's level. A member with no entry gets nothing.
if [[ $agent != tidy ]]; then
  rr=$(mktemp -t read_reach.XXXXXX) || { print -u2 "start_agent: no temp file for $agent's read folders"; exit 2; }
  dirs=$(python3 "$LAB/tools/read_reach.py" "$agent" "$rr") || { print -u2 "start_agent: $agent's read folders were refused (team.toml [read_reach])"; exit 2; }
  if [[ -s $rr ]]; then
    for d in ${(f)dirs}; do extra+=(--add-dir "$d"); done
    extra+=(--settings "$rr")
  fi
fi

# The test lab's builder and tester are held by the step keeper (the owner, 7 Dec 2026, 13:20Z and 13:22Z): its hooks
# (testlab/keeper/settings_<agent>.json) go in the same settings file, and the keeper knows the member by KEEPER_WHO.
keeper=()
if [[ $agent == (builder|builder[2-9]|tester|tester[2-9]) ]]; then
  had=0; [[ -s $rr ]] && had=1
  python3 -c 'import json, os, sys; k = json.load(open(sys.argv[1])); s = json.load(open(sys.argv[2])) if os.path.getsize(sys.argv[2]) else {}; s["hooks"] = k["hooks"]; json.dump(s, open(sys.argv[2], "w"), indent=1)' \
    "$LAB/testlab/keeper/settings_$agent.json" "$rr" 2>/dev/null || { print -u2 "start_agent: the step keeper's settings for $agent could not be written"; exit 2; }
  (( had )) || extra+=(--settings "$rr")   # a member with read folders already passes this file
  keeper=(KEEPER_WHO="$agent")
fi

# The owner's free API credit (the owner, 6 Dec 2026, 16:00:11Z; tools/cards/api_credit.md R5): a night run goes on the
# key while the key is in the Keychain and this month's spending on it is under the stop line. Claude Code then gets the
# key from the tool's helper (apiKeyHelper), so it never sits in a file or in a variable the member's shell can print.
# On "login", or when the check fails, the run starts on the owner's login as before.
credit=$(python3 "$LAB/tools/api_credit.py" use 2>/dev/null) || credit="login the credit check failed"
if (( night )) && [[ ${credit%% *} == key ]]; then
  ks=${rr:-} new=0
  [[ $agent == tidy ]] && ks=$sb
  if [[ -z $ks || ! -s $ks ]]; then
    ks=$(mktemp -t api_credit.XXXXXX) || ks=""
    new=1
  fi
  if [[ -n $ks ]] && python3 "$LAB/tools/api_credit.py" settings "$ks"; then
    (( new )) && extra+=(--settings "$ks")
    print -u2 "start_agent: this run goes on the owner's API credit (${credit#key })"
  else
    print -u2 "start_agent: the API credit settings could not be written: this run goes on the owner's login"
  fi
fi

if [[ -z $prompt ]]; then
  f=${pfile:-prompts/start_$agent.md}
  [[ $f == /* ]] || f=$LAB/$f
  [[ -f $f ]] || { print -u2 "start_agent: no start message $f"; exit 2; }
  prompt=$(<$f)
fi
[[ -z $study ]] || { prompt=${prompt//"<study>"/$study}; prompt=${prompt//"<task>"/$study}; }

# Disk stop (the owner's yes of 23 Dec 2026 21:50Z: new scratch work stops at 150 GB free). tools/space_watch.py writes
# ops/tidy/receipts/STOP_SCRATCH.txt at or under the line in docs/SPACE.toml and removes it above the second one. No start is refused (live services, the
# recorder, the nightly build and keeper steps must never wait); every member is told to start no new scratch or walk job.
if [[ -f $LAB/ops/tidy/receipts/STOP_SCRATCH.txt ]]; then
  prompt="DISK STOP: a drive has no room left (ops/tidy/receipts/STOP_SCRATCH.txt says which). Start NO new scratch or walk job: nothing new in a scratch folder, a playground or a folder of runs, no big walk, copy or download. Finish what is running, clear your own scratch, then do the rest of the task. Live services, the recorder, the nightly build and keeper steps go on as usual.

$prompt"
fi

# Doc starts a study only on a question that passes tools/check_question.py, so a draft never reaches the desk by
# mistake (the owner's call of 3 Dec 2026 on the review of book Part 5, L-10.4). A task folder (TASK.md) has no question.
if [[ $agent == doc && -n $study && ! -f $LAB/work/$study/TASK.md ]]; then
  qc=$(python3 "$LAB/tools/check_question.py" "$LAB/work/$study" 2>&1) || {
    fails=(${(M)${(f)qc}:#FAIL*}); (( ${#fails} )) || fails=("$qc")
    print -u2 "start_agent: the question of $study does not pass tools/check_question.py, so Doc does not start:"
    print -u2 -l -- $fails
    exit 2
  }
fi

# What must never happen in this house, a few lines, comes with every job (docs/SHEET.toml; tools/sheet.py; book chapter 26).
if [[ -f $LAB/docs/SHEET.toml && -f $LAB/tools/sheet.py ]]; then
  never=$(python3 "$LAB/tools/sheet.py" back) && [[ -n $never ]] && prompt+=$'\n\n'$never
fi

CLAUDE=$(command -v claude || true)
[[ -n $CLAUDE ]] || CLAUDE=$HOME/.local/bin/claude
[[ -x $CLAUDE ]] || { print -u2 "start_agent: claude not found"; exit 2; }

cd "$LAB"
# The outside tool servers this agent may use, and nothing else: --strict-mcp-config ignores every other list of servers
# (the owner's claude.ai connectors, plugins' servers, the project's .mcp.json read directly), and --setting-sources
# project,local leaves out the owner's user settings and the plugins that come with them (book chapter 22).
mcp=$(python3 "$LAB/tools/mcp_config.py" "$agent" 2>>"$LAB/ops/flags/MCP_START.log") || mcp='{"mcpServers":{}}'
# a server that cannot start is flagged and the agent starts without it: it never stops the run
[[ $mcp == '{"mcpServers":{}}' ]] && python3 -c 'import sys; sys.path.insert(0, sys.argv[1]); import team, json; c = team.load(sys.argv[2]).get("connectors", {}); sys.exit(0 if any(sys.argv[3] in (v.get("roles") or []) for v in c.values() if isinstance(v, dict)) else 1)' "$LAB/tools" "$LAB" "$agent" 2>/dev/null && print "$(date -u +%FT%TZ)\t$agent\tstart\toutside servers could not start; the agent runs without them (see ops/flags/MCP_START.log)" >> "$LAB/ops/flags/SERENA.tsv"
# The effort every agent runs at, from team.toml [models] (book chapter 56); the exact model is in the role file.
effort=$(python3 -c 'import sys; sys.path.insert(0, sys.argv[1]); import team; print(team.load(sys.argv[2]).get("models", {}).get("effort", ""))' "$LAB/tools" "$LAB" 2>/dev/null) || effort=""
[[ $effort == (low|medium|high|xhigh|max) ]] || { print -u2 "start_agent: team.toml [models] effort is missing or not a level (low, medium, high, xhigh, max)"; exit 2; }
# The rules every agent reads (AGENTS.md, imported by CLAUDE.md) arrive by themselves only in a folder the owner has
# trusted; in any other folder, a fresh copy for instance, they are passed here, so no agent starts without them
# (tools/session_rules.py; book chapter 3). The spend of one unattended run is capped from team.toml [usage] (chapter 3).
rules=()
[[ $(python3 "$LAB/tools/session_rules.py" "$LAB") == loaded ]] || rules=(--append-system-prompt-file "$LAB/AGENTS.md")
budget=$(python3 -c 'import sys; sys.path.insert(0, sys.argv[1]); import team; v = float(team.load(sys.argv[2]).get("usage", {}).get("max_budget_usd", 0)); print(v if v > 0 else "")' "$LAB/tools" "$LAB" 2>/dev/null) || budget=""
[[ -n $budget ]] || { print -u2 "start_agent: team.toml [usage] max_budget_usd is missing or not a positive number"; exit 2; }
# A clean environment: only these variables reach the agent and every program it runs.
me=${USER:-$(id -un)}      # not every clock and not every container sets USER
clean=(env -i HOME="$HOME" USER="$me" LOGNAME="${LOGNAME:-$me}" LANG="${LANG:-en_US.UTF-8}" TERM="${TERM:-dumb}"
       ${CLAUDE_CONFIG_DIR:+CLAUDE_CONFIG_DIR="$CLAUDE_CONFIG_DIR"}   # the login the crew runs under, when the owner names one
       $keeper                                                       # the step keeper's member (builder, tester), else nothing
       PATH="${CLAUDE:h}:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin")
# The test lab runs below the daily build, whose workers run at nice 20 (Baker's case 8 Dec 2026,
# ops/incidents/2026-12-08_slow_build_20261207.md: l0 5-11x slower beside lab checks at nice 0).
[[ $agent == builder* || $agent == tester* || $agent == labowner ]] && clean=(nice -n 20 $clean)
if (( night )); then
  # A night run keeps its record: the session's transcript is copied into the study (work/<study>/records/), where
  # Tally and tools/session_record.py can read it (book chapter 12). The run's own exit status is passed on.
  # One run per member at a time (6 Dec 2026: two runs of one member mixed their records): the member's lock, given
  # back when this script ends (tools/run_lock.py; card tools/cards/run_lock.md). A second start is refused (exit 3).
  python3 "$LAB/tools/run_lock.py" take "$agent" "${study:--}" $$ || exit $?
  trap 'python3 "$LAB/tools/run_lock.py" release "$agent" '$$' >/dev/null 2>&1' EXIT
  # Is the AI away, used up or not answering? Then nobody is started, and nobody has failed: exit 75 means "not now" (tools/ai_away.py; book
  # chapters 3 and 24). A fault in that program never keeps the crew from working.
  if [[ -f $LAB/tools/ai_away.py ]]; then
    python3 "$LAB/tools/ai_away.py" may "$agent" >&2 || { r=$?; (( r != 75 )) || exit 75; print -u2 "start_agent: tools/ai_away.py ended with exit $r; going on without it"; }
  fi
  # 8 Dec 2026 02:45Z (TESTLAB): runs started in the same second hung for hours on their first API call (0.2 s CPU, no
  # transcript; one run alone starts in 3 s). Starts are spaced: each takes the start lock and holds it 10 s.
  lockf -k "$LAB/ops/run_locks/.start_spacing" sleep 3 || true
  mark=$(date +%s); rc=0
  # 8 Dec 2026 03:00Z (TESTLAB): with ten or more crew runs at once, all but one or two sat for hours in the API's retry
  # wait (0.1 s CPU, no socket, no transcript). Builders and testers now run in three API slots (lockf, held for the
  # whole run); slot 3 is kept for STRATEGY's tools' crew (builder3-5, tester3-4), who try it first. Others wait.
  if [[ $agent == (builder|tester)* ]]; then
    # 8 Dec 2026 12:30Z (TESTLAB, today): 26 tools moving and 17 builders and testers
    # waited behind 3 slots, each held while its run waits on a 20-minute check; no "no answer" stop since 07:33Z
    # (ops/watchdog.tsv), so 5 slots; slot 3 stays STRATEGY's first. Back to 3 if no-answer stops come back.
    # 8 Dec 2026 14:36Z (TESTLAB):
    # 8 slots, so the builder and the tester of 7 tools can run at once; heavy checks no longer run inside a member's run
    # (keeper 14:33Z). Back to 5 if no-answer stops come back (ops/watchdog.tsv).
    # 10 Dec 2026 15:0xZ (TESTLAB): the owner wants 5 builders and 5 testers busy all the time: 10 slots (no no-answer stop
    # in ops/watchdog.tsv since 8 Dec 07:33Z). Back to 8 if no-answer stops come back.
    slots=(1 2 4 5 6 7 8 9 10); [[ $agent == (builder3|builder4|builder5|tester3|tester4) ]] && slots=(3 1 2 4 5 6 7 8 9 10)
    # 8 Dec 2026 06:35Z, while he sleeps. tools/run_watchdog.py stops a run that has
    # done no work 10 minutes after start (no answer from the AI service), logs it in ops/watchdog.tsv, and the run is
    # started again here, up to 3 times. No one waits for the owner for this.
    rc=75 tries=0
    while (( rc == 75 || (rc == 124 && tries < 3) )); do
      (( rc == 124 )) && { tries=$((tries + 1)); print -u2 "start_agent: $agent got no answer from the AI service; started again ($tries of 3)"; sleep 30; }
      for i in $slots; do
        rc=0
        lockf -t 0 "$LAB/ops/run_locks/.api_slot_$i" python3 "$LAB/tools/run_watchdog.py" "$agent" 600 -- $clean "$CLAUDE" $extra --mcp-config "$mcp" --strict-mcp-config --setting-sources project,local --effort "$effort" $rules --agent "$agent" --add-dir "$TABLES" -p "$prompt" \
          --permission-mode acceptEdits --permission-prompts none --max-turns "$turns" --max-budget-usd "$budget" < /dev/null || rc=$?
        (( rc == 75 )) || break
      done
      (( rc == 75 )) && sleep 20
    done
    (( rc == 124 )) && print -u2 "start_agent: $agent got no answer from the AI service 3 times; its mail stays for the next tick"
  else
    # 8 Dec 2026 09:28Z (TESTLAB, Tidy's procedures): every other member gets the same guard. Tidy's 00:10Z
    # run sat 6 h 22 min before its first answer from the AI service and every later round waited behind it (its record
    # starts at 06:31:45Z). A run that does no work 10 minutes after start is stopped and started again, up to 3 times.
    rc=124 tries=0
    while (( rc == 124 && tries < 3 )); do
      (( tries > 0 )) && { print -u2 "start_agent: $agent got no answer from the AI service; started again ($tries of 3)"; sleep 30; }
      tries=$((tries + 1)); rc=0
      python3 "$LAB/tools/run_watchdog.py" "$agent" 600 -- $clean "$CLAUDE" $extra --mcp-config "$mcp" --strict-mcp-config --setting-sources project,local --effort "$effort" $rules --agent "$agent" --add-dir "$TABLES" -p "$prompt" \
        --permission-mode acceptEdits --permission-prompts none --max-turns "$turns" --max-budget-usd "$budget" < /dev/null || rc=$?
    done
    (( rc == 124 )) && print -u2 "start_agent: $agent got no answer from the AI service 3 times; its mail stays for the next tick"
  fi
  python3 "$LAB/tools/keep_record.py" "$LAB" "$agent" "$study" "$mark" >&2 || print -u2 "start_agent: the record was not kept"
  # Every agent cleans up after itself (the owner, 7 Dec 2026 16:47Z): what the run left in its scratch is recorded and
  # the member is told to delete it (tools/scratch_check.py).
  python3 "$LAB/tools/scratch_check.py" "$LAB" "$agent" "${study:--}" "$mark" >&2 || true
  # A run stopped by its spend cap ends with a non-zero exit and prints nothing (book chapter 3): say so here.
  (( rc == 0 )) || print -u2 "start_agent: the run ended with exit $rc. If it reached its spend cap ($budget dollars, team.toml [usage]), it stopped without a word: python3 tools/context_report.py on its record shows how far it got."
  exit $rc
else
  exec $clean "$CLAUDE" $extra --mcp-config "$mcp" --strict-mcp-config --setting-sources project,local --effort "$effort" $rules --agent "$agent" --add-dir "$TABLES" "$prompt"
fi
