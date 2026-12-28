#!/bin/bash
# news_feed.sh V1.2 (Live/news_feed, LIVE4 31 Oct 2026; V1.0 30 Oct; TEST): THE ONE COMMAND of the live news feed's home (news tool 1:
# polls every source of SOURCES_NEWS_V1.tsv, writes each item once, keeps the venues' instrument lists, says each source's health).
# Its code is code/ (by layer, ARCHITECTURE.md 6.1); other tools' files are exact copies in tree/ and bin/; this machine's paths come
# from one settings file (settings/*.env).
#   bash news_feed.sh check  <settings>                 settings, python, data folders, home fingerprints, machine-path scan
#   bash news_feed.sh units  <settings>                 the feed's tests (planted pages, no network), the structure guards, the mutants
#                                                       (toy and real code) and the planted run twice EQUAL; isolation proven
#   bash news_feed.sh equal  <settings> <old edition>   the change and refactor gate: the planted engine run and the collectors on a planted
#                                                       network, old edition vs this home: every file EQUAL (ARCHITECTURE.md 12.4)
#   bash news_feed.sh render <settings>                 this machine's launchd plist pointing at this home -> OUT/news_feed_render_<stamp>/
#   bash news_feed.sh read   <settings> <run folder>    the RESULT.txt of a finished units or render folder
#   bash news_feed.sh release <settings> <NAME>         units, then RELEASE_<NAME>.json (every file, sha16) on UNITS PASS + ISOLATION OK
#   bash news_feed.sh submit <settings> units <claim>   the same units as a runner job (QUEUE in the settings)
# Service: com.volat.news_feed (code/news_feed.py). See README.md and ARCHITECTURE.md.
# Exit: 0 done; 2 refused (settings, inputs); 3 a check or a suite failed (RESULT.txt says which).
set -uo pipefail
HOME_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
TREE=$HOME_DIR/tree; CODE=$HOME_DIR/code; TESTS=$HOME_DIR/tests; AGG=$TREE/_runtime/tools/news_pull/aggregator.py; VERSION=V1.3
KEYS=" PYTHON NEWS_ROOT GATE_FILE OUT FORBID QUEUE MAX_JOB_MIN "
die(){ echo "REFUSED: $*" >&2; exit 2; }
stamp(){ date -u +%Y%m%dT%H%M%SZ; }
s16(){ shasum -a 256 "$1" 2>/dev/null | cut -c1-16 || sha256sum "$1" | cut -c1-16; }

load_settings(){   # KEY=VALUE lines only: no shell expansion, no commands; unknown keys refused
  local f=$1 line k
  [ -f "$f" ] || die "settings file not found: $f"
  SETTINGS=$(cd "$(dirname "$f")" && pwd -P)/$(basename "$f")
  for k in $KEYS; do printf -v "S_$k" '%s' ''; done
  while IFS= read -r line || [ -n "$line" ]; do
    case "$line" in ''|'#'*) continue ;; esac
    [[ "$line" =~ ^([A-Z_][A-Z0-9_]*)=(.*)$ ]] || die "settings line is not KEY=VALUE: $line"
    k=${BASH_REMATCH[1]}
    case "$KEYS" in *" $k "*) ;; *) die "unknown settings key $k (known:$KEYS)" ;; esac
    printf -v "S_$k" '%s' "${BASH_REMATCH[2]}"
  done < "$f"
  PY=$S_PYTHON
}
need(){ local k v; for k in "$@"; do v=S_$k; [ -n "${!v}" ] || die "settings: $k is empty"; done; }
outside(){ case "$1/" in "$HOME_DIR"/*) die "$2 must be outside this home: $1" ;; esac; }

env_setup(){   # every Python step: no byte code; nothing pointing into another tree
  unset PYTHONPATH PYTHONHOME PYTHONSTARTUP NEWS_FEED_IMPL
  export PYTHONDONTWRITEBYTECODE=1 PY="$S_PYTHON" TMPDIR="$O/tmp"; mkdir -p "$TMPDIR"
}
iso_on(){      # every Python process logs each file it opens under FORBID outside this home (bin/isolation/sitecustomize.py)
  ISOLOG=$1; : > "$ISOLOG"
  if [ -n "$S_FORBID" ]; then
    export PYTHONPATH="$HOME_DIR/bin/isolation" CTXG_ISOLATE=1 CTXG_FORBID="$S_FORBID" CTXG_ISOLATION_LOG="$ISOLOG" CTXG_ALLOW="$HOME_DIR:$O"
  fi
}
iso_result(){
  if [ -z "$S_FORBID" ]; then echo "ISOLATION NOT CHECKED (FORBID is empty in the settings)"; return 0; fi
  if [ -s "$ISOLOG" ]; then
    echo "ISOLATION FAILED: $(cut -f4 "$ISOLOG" | sort -u | wc -l | tr -d ' ') files opened under $S_FORBID outside this home, first: $(cut -f4 "$ISOLOG" | sort -u | head -n 5 | tr '\n' ' ')"; return 3
  fi
  echo "ISOLATION OK: no Python process opened a file under $S_FORBID outside this home"; return 0
}
ledger(){ printf '%s\t%s\t%s\t%s\t%s\n' "$(date -u +%FT%TZ)" "$CMD" "$1" "$O" "$2" >> "$S_OUT/NEWS_FEED_HOME_LEDGER_V1.tsv"; }
say(){ echo "$*" | tee -a "$O/RESULT.txt"; }

start_run(){   # $1 = the run folder's kind; sets O, the ledger line, the inputs record
  need PYTHON OUT
  [ -x "$PY" ] || die "PYTHON is not executable: $PY"
  outside "$S_OUT" OUT
  mkdir -p "$S_OUT" || die "OUT not writable: $S_OUT"
  O=$S_OUT/news_feed_$1_$(stamp); mkdir "$O" || die "run folder exists: $O"
  env_setup; iso_on "$O/ISOLATION.log"
  ledger START "news_feed $VERSION $1"
  trap 'rc=$?; if [ $rc = 0 ]; then ledger RESULT "$(tail -n 1 "$O/RESULT.txt" 2>/dev/null)"; else ledger FAILED "exit $rc"; fi' EXIT
  {
    echo "news_feed $VERSION | command $CMD | utc $(date -u +%FT%TZ) | home $HOME_DIR"
    echo "settings $SETTINGS $(s16 "$SETTINGS") | VENDOR.tsv $(s16 "$HOME_DIR/VENDOR.tsv") | news_feed.sh $(s16 "$HOME_DIR/news_feed.sh")"
    echo "python $PY | $("$PY" -c 'import sys; print(sys.version.split()[0])' 2>&1)"
  } > "$O/INPUTS.txt"
}

cmd_check(){
  need PYTHON NEWS_ROOT OUT; local bad=0
  [ -x "$PY" ] && echo "PYTHON $("$PY" -c 'import sys, pytest; print(sys.version.split()[0], "pytest", pytest.__version__)' 2>&1)" || { echo "PYTHON NOT USABLE: $PY"; bad=1; }
  [ -d "$S_NEWS_ROOT" ] && echo "NEWS_ROOT ok $S_NEWS_ROOT" || { echo "NEWS_ROOT MISSING $S_NEWS_ROOT"; bad=1; }
  [ -d "$S_NEWS_ROOT/logs" ] && echo "LOGS ok $S_NEWS_ROOT/logs" || echo "LOGS absent $S_NEWS_ROOT/logs (launchd writes there: make it before install)"
  [ -n "$S_GATE_FILE" ] && { [ -f "$S_GATE_FILE" ] && echo "GATE $(head -n 1 "$S_GATE_FILE" | cut -c1-20) ($S_GATE_FILE)" || echo "GATE_FILE absent $S_GATE_FILE (the feed then polls the big lists always)"; } || echo "GATE_FILE empty (no gate)"
  [ "$(s16 "$AGG")" = 41bc350b2e766a8e ] && echo "AGGREGATOR ok 41bc350b2e766a8e (the pin news_feed.py checks)" || { echo "AGGREGATOR sha16 $(s16 "$AGG") is not the pin 41bc350b2e766a8e"; bad=1; }
  outside "$S_OUT" OUT; mkdir -p "$S_OUT" 2>/dev/null && [ -w "$S_OUT" ] && echo "OUT ok $S_OUT" || { echo "OUT NOT WRITABLE $S_OUT"; bad=1; }
  [ -z "$S_FORBID" ] && echo "FORBID empty: units will not prove isolation" || echo "FORBID $S_FORBID"
  "$PY" -B "$HOME_DIR/bin/home_v1.py" check || bad=1
  "$PY" -B "$HOME_DIR/bin/path_scan_v1.py" | tail -n 3 || bad=1
  [ $bad = 0 ] && echo "CHECK OK" || { echo "CHECK FAILED"; return 3; }
}

suite(){   # suite <name> <folder> <command...>: one suite, its log, its last line; rc into SUITES_RC
  local n=$1 d=$2 r f; shift 2; f=$U/${n//\//__}.log
  ( cd "$d" && "$@" ) > "$f" 2>&1; r=$?
  say "$(printf '%-38s rc %s | %s' "$n" "$r" "$(grep -v '^\s*$' "$f" | tail -n 1 | cut -c1-150)")"
  [ $r = 0 ] || SUITES_RC=3
}

cmd_units(){
  start_run units; U=$O/units; mkdir -p "$U"; SUITES_RC=0
  say "UNITS news_feed $VERSION from $HOME_DIR"
  suite home_fingerprints "$HOME_DIR" "$PY" -B bin/home_v1.py check
  suite machine_path_scan "$HOME_DIR" "$PY" -B bin/path_scan_v1.py
  suite home_own_tests "$HOME_DIR" "$PY" -B tests/test_news_feed_home_v1.py "$U/t_home"
  suite home_kit "$HOME_DIR" "$PY" -B tests/test_home_kit_v1.py "$U/t_kit"
  suite tests/test_news_feed_v1+structure "$TESTS" "$PY" -B -m pytest -q -c "$HOME_DIR/pytest.ini" --rootdir "$HOME_DIR" -p no:cacheprovider --basetemp "$U/t_pytest" test_news_feed_v1.py test_structure_v1.py
  suite agent_files_guard "$TESTS" "$PY" -B test_register_v1.py "$HOME_DIR" "$U/t_register"   # REGISTER, TOOL.json, TOOL_CARD, DATA_DICTIONARY true (the area pages: from the install, release job)
  suite tests/run_teeth_v1 "$TESTS" "$PY" -B run_teeth_v1.py --out "$U/TEETH.tsv"
  suite tests/run_mutants_real_v1 "$HOME_DIR" "$PY" -B tests/run_mutants_real_v1.py --out "$U/MUTANTS_REAL.tsv"
  suite planted_run_twice_equal "$TESTS" bash -c "\"$PY\" -B equality_scenario_v1.py \"$CODE\" \"$U/run_a\" && \"$PY\" -B equality_scenario_v1.py \"$CODE\" \"$U/run_b\" && \"$PY\" -B equality_gate_v1.py \"$U/run_a\" \"$U/run_b\""
  iso_result | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || SUITES_RC=3
  say "UNITS $([ $SUITES_RC = 0 ] && echo PASS || echo FAIL) | $O"
  return $SUITES_RC
}

cmd_equal(){   # equal <settings> <old edition folder>: ARCHITECTURE.md 12.4; the old edition is an install or a home (V1.1 layout or this one)
  local old=$1 oc om r=0
  if [ -f "$old/code/l2_collectors.py" ]; then oc=$old/code; om=l2_collectors
  elif [ -f "$old/tree/team/LIVE4/tools/news_feed/collectors_v1.py" ]; then oc=$old/tree/team/LIVE4/tools/news_feed; om=collectors_v1
  else die "equal <settings> <old edition folder>: no news_feed code found in $old"; fi
  start_run equal; U=$O/equal; mkdir -p "$U"; SUITES_RC=0
  say "EQUAL news_feed $VERSION ($HOME_DIR) vs the old edition $old"
  suite engine_old "$TESTS" "$PY" -B equality_scenario_v1.py "$oc" "$U/engine_old"
  suite engine_new "$TESTS" "$PY" -B equality_scenario_v1.py "$CODE" "$U/engine_new"
  suite engine_EQUAL "$TESTS" "$PY" -B equality_gate_v1.py "$U/engine_old" "$U/engine_new"
  suite collectors_old "$TESTS" "$PY" -B collectors_scenario_v1.py "$oc" "$om" "$old/tree/_runtime/tools/news_pull/aggregator.py" "$U/col_old"
  suite collectors_new "$TESTS" "$PY" -B collectors_scenario_v1.py "$CODE" l2_collectors "$AGG" "$U/col_new"
  suite collectors_EQUAL "$TESTS" "$PY" -B equality_gate_v1.py "$U/col_old" "$U/col_new"
  iso_result | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || SUITES_RC=3
  say "EQUAL $([ $SUITES_RC = 0 ] && echo PASS || echo FAIL) | $O"
  return $SUITES_RC
}

cmd_render(){
  need NEWS_ROOT
  start_run render
  NF_HOME="$HOME_DIR" S_PYTHON="$S_PYTHON" S_NEWS_ROOT="$S_NEWS_ROOT" S_GATE_FILE="$S_GATE_FILE" \
    "$PY" -B "$HOME_DIR/bin/render_v1.py" "$O" >> "$O/RESULT.txt" 2>&1; local r=$?
  iso_result | tee -a "$O/RESULT.txt"
  say "RENDER $([ $r = 0 ] && echo DONE || echo "FAILED rc $r") | $O"
  return $([ $r = 0 ] && echo 0 || echo 3)
}

cmd_release(){   # release <settings> <NAME>: units first (FORBID required), then bin/home_v1.py release only on UNITS PASS + ISOLATION OK
  local name=$1 r
  [[ "$name" =~ ^[A-Z0-9_]+$ ]] || die "release <settings> <NAME> (capitals, digits, _), e.g. LIVE_NEWS_FEED_V1_0"
  need FORBID; [ -e "$HOME_DIR/RELEASE_$name.json" ] && die "RELEASE_$name.json exists"
  ( cmd_units ); r=$?
  local last; last=$(ls -dt "$S_OUT"/news_feed_units_* 2>/dev/null | head -n 1)
  if [ $r != 0 ] || ! grep -q '^ISOLATION OK' "$last/RESULT.txt" || ! grep -q '^UNITS PASS' "$last/RESULT.txt"; then
    echo "RELEASE REFUSED: the units run $last is not UNITS PASS with ISOLATION OK"; return 3; fi
  "$PY" -B "$HOME_DIR/bin/home_v1.py" release "$name" && echo "units proof: $last"
}

cmd_submit(){   # submit units <claim>; <claim> = 8 digits from `python3 tools/job_alloc.py claim LIVE4 1` (H18); the job checks news_feed.sh's sha16 first
  need QUEUE; [ -d "$S_QUEUE/IN" ] || die "QUEUE has no IN folder: $S_QUEUE"
  [ "${1:-}" = units ] || die "submit units <claim>"
  [[ "${2:-}" =~ ^[0-9]{8}$ ]] || die "the claim number (8 digits, from tools/job_alloc.py claim LIVE4 1) is missing"
  [ -n "$S_MAX_JOB_MIN" ] && [ 15 -gt "$S_MAX_JOB_MIN" ] && die "units declares 15 minutes, over MAX_JOB_MIN $S_MAX_JOB_MIN"
  local n=$2_judge_LIVE4_news_feed_units me; me=$(s16 "$HOME_DIR/news_feed.sh")
  [ ! -e "$S_QUEUE/IN/$n.job.sh" ] || die "$S_QUEUE/IN/$n.job.sh exists"
  printf '# JOB %s -- news_feed %s units (the one command, from its home %s)\n# QUEUE %s (declared minutes: 15)\n# WRITES_MB: 100\n# MEM_MB: 2000\n# WRITES %s/news_feed_units_<stamp>/ only\n[ "$(shasum -a 256 %s/news_feed.sh | cut -c1-16)" = %s ] || { echo "STOP: news_feed.sh is not %s"; exit 9; }\nbash %s/news_feed.sh units %s\n' \
    "$n" "$VERSION" "$HOME_DIR" "$(basename "$S_QUEUE")" "$S_OUT" "$HOME_DIR" "$me" "$me" "$HOME_DIR" "$SETTINGS" > "$S_QUEUE/IN/$n.job.sh.part"
  mv -n "$S_QUEUE/IN/$n.job.sh.part" "$S_QUEUE/IN/$n.job.sh" && echo "queued $S_QUEUE/IN/$n.job.sh"
}

CMD=${1:-}; [ $# -ge 2 ] || { sed -n 2,13p "$0"; exit 2; }
load_settings "$2"; shift 2
case "$CMD" in
  check) cmd_check ;;
  units) cmd_units ;;
  equal) [ $# = 1 ] || die "equal <settings> <old edition folder>"; cmd_equal "$1" ;;
  render) cmd_render ;;
  read) [ $# = 1 ] && [ -f "$1/RESULT.txt" ] || die "read <settings> <run folder with RESULT.txt>"; cat "$1/RESULT.txt" ;;
  release) [ $# = 1 ] || die "release <settings> <NAME>"; cmd_release "$1" ;;
  submit) cmd_submit "$@" ;;
  *) sed -n 2,13p "$0"; exit 2 ;;
esac
