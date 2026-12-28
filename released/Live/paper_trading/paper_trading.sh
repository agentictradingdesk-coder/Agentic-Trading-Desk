#!/bin/bash
# paper_trading.sh V1.0 (Live/paper_trading, stage S1, a LIVE4 helper, 1 Nov 2026; TEST, NOT REVIEWED): THE ONE COMMAND of the paper
# trading home, for any live metric we have. Paper only: nothing is ever sent to an exchange.
#   bash paper_trading.sh check   <settings>                              settings, python, OUT, LAB_DAYS, METRICS.tsv, home fingerprints,
#                                                                          machine-path scan
#   bash paper_trading.sh units   <settings>                              every suite of this home on planted data, isolation proven
#   bash paper_trading.sh replay  <settings> <day folder> <strategies>    one sealed lab_days day (<root>/day=<D>) through the engine:
#                                                                          OUT/paper_trading_replay_<stamp>/ (decisions, fills, trades,
#                                                                          now.json) and the strategy track (TRACK_DIR, else the
#                                                                          run's track/: trades_closed.tsv, trades_open.tsv,
#                                                                          strategy_summary.tsv); the metrics: this home's METRICS.tsv
#   bash paper_trading.sh cases   <settings>                              V2_0: the reference decision file "enter every signal" from
#                                                                          the case homes (CASES_DIR, CASE_LIST; window first): DECISIONS.parquet, UNIT_REF.parquet
#   bash paper_trading.sh referee <settings> <decisions> [unit ref]        V2_0: the referee over the research days (SCOPE.md): ADMITTED,
#                                                                          REFUSED, TRADES, SUMMARY, MANIFEST
#   bash paper_trading.sh release <settings> <NAME>                       units (FORBID required) and, only on UNITS PASS + ISOLATION OK,
#                                                                          RELEASE_<NAME>.json (bin/home_v1.py release)
# This machine's paths come from one settings file (settings/SETTINGS_EXAMPLE.env names every key). README: TOOL_CARD.md.
# Exit: 0 done; 2 refused (settings, inputs, a strategy or metric refused); 3 a check or a suite failed (RESULT.txt says which).
set -uo pipefail
HOME_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
VERSION=V2.0
KEYS=" PYTHON NT_PYTHON OUT FORBID LAB_DAYS TRACK_DIR KNOWN_LAG_US RESEARCH_DAYS RESEARCH_SEAL_DAY WINDOW_FIRST WINDOW_LAST DELAY_S FILL_CODE FILL_SHA256 HOLE_S TARGETS_U STOP_U WINDOWS_MIN COSTS CASES_DIR CASE_LIST "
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
lag_ok(){ need KNOWN_LAG_US; [[ "$S_KNOWN_LAG_US" =~ ^[0-9]+$ ]] || die "KNOWN_LAG_US must be whole microseconds >= 0: $S_KNOWN_LAG_US"; }
need(){ local k v; for k in "$@"; do v=S_$k; [ -n "${!v}" ] || die "settings: $k is empty"; done; }
outside(){ case "$1" in /*) ;; *) die "$2 must be an absolute path: $1" ;; esac; case "$1/" in "$HOME_DIR"/*) die "$2 must be outside this home: $1" ;; esac; }

env_setup(){   # every Python step: no byte code, nothing pointing into another tree
  unset PYTHONPATH PYTHONHOME PYTHONSTARTUP PT_CODE
  export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$O/tmp"; mkdir -p "$O/tmp"
}
iso_on(){      # every Python process logs each file it opens under FORBID outside the allowed roots (bin/isolation/sitecustomize.py)
  ISOLOG=$1; : > "$ISOLOG"
  if [ -n "$S_FORBID" ]; then
    export PYTHONPATH="$HOME_DIR/bin/isolation" CTXG_ISOLATE=1 CTXG_FORBID="$S_FORBID" CTXG_ISOLATION_LOG="$ISOLOG" CTXG_ALLOW="$HOME_DIR:$O${2:+:$2}"
  fi
}
iso_result(){
  if [ -z "$S_FORBID" ]; then echo "ISOLATION NOT CHECKED (FORBID is empty in the settings)"; return 0; fi
  if [ -s "$ISOLOG" ]; then
    echo "ISOLATION FAILED: $(cut -f4 "$ISOLOG" | sort -u | wc -l | tr -d ' ') files opened under $S_FORBID outside this home, first: $(cut -f4 "$ISOLOG" | sort -u | head -n 5 | tr '\n' ' ')"; return 3
  fi
  echo "ISOLATION OK: no Python process opened a file under $S_FORBID outside this home"; return 0
}
ledger(){ printf '%s\t%s\t%s\t%s\t%s\n' "$(date -u +%FT%TZ)" "$CMD" "$1" "$O" "$2" >> "$S_OUT/PAPER_TRADING_HOME_LEDGER_V1.tsv"; }
say(){ echo "$*" | tee -a "$O/RESULT.txt"; }

start_run(){   # $1 = the run folder's kind, $2 = an extra allowed root (the replay's day folder); sets O and the ledger line
  need PYTHON OUT
  [ -x "$PY" ] || die "PYTHON is not executable: $PY"
  outside "$S_OUT" OUT
  mkdir -p "$S_OUT" || die "OUT not writable: $S_OUT"
  O=$S_OUT/paper_trading_$1_$(stamp); mkdir "$O" || die "run folder exists: $O"
  env_setup; iso_on "$O/ISOLATION.log" "${2:-}"
  ledger START "paper_trading $VERSION $1"
  trap 'rc=$?; if [ $rc = 0 ]; then ledger RESULT "$(tail -n 1 "$O/RESULT.txt" 2>/dev/null)"; else ledger FAILED "exit $rc"; fi' EXIT
  {
    echo "paper_trading $VERSION | command $CMD | utc $(date -u +%FT%TZ) | home $HOME_DIR"
    echo "settings $SETTINGS $(s16 "$SETTINGS") | METRICS.tsv $(s16 "$HOME_DIR/METRICS.tsv") | VENDOR.tsv $(s16 "$HOME_DIR/VENDOR.tsv") | paper_trading.sh $(s16 "$HOME_DIR/paper_trading.sh")"
    echo "python $PY | $("$PY" -c 'import sys; print(sys.version.split()[0])' 2>&1)"
  } > "$O/INPUTS.txt"
}

cmd_check(){
  need PYTHON OUT; local bad=0 pv
  if [ -x "$PY" ] && pv=$("$PY" -c 'import sys, numpy, pyarrow, pytest; print(sys.version.split()[0], "numpy", numpy.__version__, "pyarrow", pyarrow.__version__, "pytest", pytest.__version__)' 2>&1); then
    echo "PYTHON $pv"; else echo "PYTHON NOT USABLE: $PY ($pv)"; bad=1; fi
  outside "$S_OUT" OUT; mkdir -p "$S_OUT" 2>/dev/null && [ -w "$S_OUT" ] && echo "OUT ok $S_OUT" || { echo "OUT NOT WRITABLE $S_OUT"; bad=1; }
  if [ -z "$S_LAB_DAYS" ]; then echo "LAB_DAYS empty (replay takes any day folder; check then names no newest day)"
  elif [ -d "$S_LAB_DAYS" ]; then echo "LAB_DAYS ok $S_LAB_DAYS newest $(ls -d "$S_LAB_DAYS"/day=* 2>/dev/null | tail -n 1 | xargs -r basename)"
  else echo "LAB_DAYS MISSING $S_LAB_DAYS"; bad=1; fi
  [ -z "$S_FORBID" ] && echo "FORBID empty: units will not prove isolation" || echo "FORBID $S_FORBID"
  lag_ok; echo "KNOWN_LAG_US $S_KNOWN_LAG_US (a PRICE bin is known at te + this, in replay and live)"
  ( cd "$HOME_DIR/code" && "$PY" -B -c 'import sys, pt_l0_metrics as M; r = M.load_registry(sys.argv[1]); print("METRICS.tsv ok: %d rows" % len(r))' "$HOME_DIR/METRICS.tsv" ) || bad=1
  "$PY" -B "$HOME_DIR/bin/home_v1.py" check || bad=1
  "$PY" -B "$HOME_DIR/bin/path_scan_v1.py" | tail -n 1 || bad=1
  [ $bad = 0 ] && echo "CHECK OK" || { echo "CHECK FAILED"; return 3; }
}

suite(){   # suite <name> <folder> <command...>: one suite, its log, its last line; a log showing no test ran FAILS
  local n=$1 d=$2 r; shift 2
  ( cd "$d" && "$@" ) > "$U/$n.log" 2>&1; r=$?
  if [ $r = 0 ] && { [ ! -s "$U/$n.log" ] || grep -qE 'Ran 0 tests|no tests ran|collected 0 items' "$U/$n.log"; }; then
    echo "NO TEST RAN (empty log or 0 tests): counted as a failure" >> "$U/$n.log"; r=4; fi
  say "$(printf '%-26s rc %s | %s' "$n" "$r" "$(grep -v '^\s*$' "$U/$n.log" | tail -n 1 | cut -c1-150)")"
  [ $r = 0 ] || SUITES_RC=3
}

cmd_units(){
  lag_ok; start_run units; U=$O/units; mkdir -p "$U"; SUITES_RC=0; local T=$HOME_DIR/tests
  say "UNITS paper_trading $VERSION from $HOME_DIR"
  suite home_fingerprints "$HOME_DIR" "$PY" -B bin/home_v1.py check
  suite home_kit "$HOME_DIR" "$PY" -B tests/test_home_kit_v1.py "$U/t_kit"
  suite paths "$HOME_DIR" "$PY" -B tests/test_paths_v1.py "$U/t_paths"
  suite planted_path "$T" "$PY" -B test_planted_path_v1.py
  suite null_and_lookahead "$T" "$PY" -B test_null_lookahead_v1.py
  suite registry_roundtrip "$T" "$PY" -B test_registry_roundtrip_v1.py
  suite strategy_track "$T" "$PY" -B test_track_v1.py
  suite rule_a "$T" "$PY" -B test_rule_a_v1.py
  suite nautilus "$HOME_DIR/nt" bash tests/run_units_v1.sh "$S_NT_PYTHON"
  suite mutants "$T" "$PY" -B run_mutants_v1.py "$U/t_mutants"
  suite structure "$T" "$PY" -B -m pytest -q -c "$HOME_DIR/pytest.ini" --rootdir "$HOME_DIR" -p no:cacheprovider -p no:benchmark test_structure_v1.py
  suite referee_plants "$T" "$PY" -B test_referee_plants_v2.py
  suite referee_hand "$T" "$PY" -B test_referee_hand_v2.py
  suite referee_null "$T" "$PY" -B test_referee_null_v2.py
  suite cases_adapter "$T" "$PY" -B test_cases_adapter_v2.py
  suite tables "$T" "$PY" -B test_tables_v2.py
  suite referee_fill "$T" "$PY" -B test_referee_fill_v2.py
  suite referee_rpv2a "$T" "$PY" -B test_referee_rpv2a_v2.py
  suite mutants_v2 "$T" "$PY" -B run_mutants_v2.py "$U/t_mutants_v2"
  suite agent_files_guard "$T" "$PY" -B test_register_v1.py "$HOME_DIR" "$U/t_register"
  # the command end to end: a planted day written by the live layer's own lab3 writers, replayed twice, every output byte-identical
  suite planted_day "$T" "$PY" -B make_planted_day_v1.py "$O/planted"
  local D=$O/planted/day=20261025 i
  for i in 1 2; do
    suite "replay_$i" "$HOME_DIR/code" "$PY" -B pt_l5_engine.py replay --metrics "$O/planted/METRICS.tsv" --day "$D" --strategies "$O/planted/STRATEGIES.tsv" --out "$O/replay_$i" --known-lag-us "$S_KNOWN_LAG_US"
  done
  suite replay_twice_equal "$O" diff -rs replay_1 replay_2
  iso_result | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || SUITES_RC=3
  [ -z "$S_FORBID" ] && say "NOTE: FORBID is empty, so this run proves no isolation and cannot back a release"
  say "UNITS $([ $SUITES_RC = 0 ] && echo PASS || echo FAIL) | $O"
  return $SUITES_RC
}

cmd_replay(){   # replay <day folder> <strategies>: the engine on one sealed day; the metrics: this home's METRICS.tsv
  local day strat r
  lag_ok
  [ -d "$1" ] && [ -f "$1/PRICE/index.json" ] || die "replay: $1 is not a sealed lab_days day folder (no PRICE/index.json)"
  [ -f "$2" ] || die "replay: strategies file not found: $2"
  day=$(cd "$1" && pwd -P); strat=$(cd "$(dirname "$2")" && pwd -P)/$(basename "$2")
  local track=${S_TRACK_DIR:-}
  [ -n "$track" ] && { outside "$track" TRACK_DIR; mkdir -p "$track" || die "TRACK_DIR not writable: $track"; }
  start_run replay "$day:$strat${track:+:$track}"
  [ -n "$track" ] || track=$O/track
  cp "$strat" "$O/STRATEGIES.tsv"; cp "$HOME_DIR/METRICS.tsv" "$O/METRICS.tsv"
  echo "day $day | strategies $strat $(s16 "$strat") | track $track | KNOWN_LAG_US $S_KNOWN_LAG_US" >> "$O/INPUTS.txt"
  ( cd "$HOME_DIR/code" && "$PY" -B pt_l5_engine.py replay --metrics "$O/METRICS.tsv" --day "$day" --strategies "$O/STRATEGIES.tsv" --out "$O/ledger" --track "$track" --known-lag-us "$S_KNOWN_LAG_US" ) 2>&1 | tee -a "$O/RESULT.txt"
  r=${PIPESTATUS[0]}
  iso_result | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || r=3
  return "$r"
}

cmd_cases(){    # V2_0: the reference decision file from the case homes
  need CASES_DIR CASE_LIST WINDOW_FIRST WINDOW_LAST RESEARCH_SEAL_DAY
  start_run cases "$S_CASES_DIR:$S_CASE_LIST"
  ( cd "$HOME_DIR/code" && "$PY" -B pt_l1_cases_v2.py --cases "$S_CASES_DIR" --list "$S_CASE_LIST" --window "$S_WINDOW_FIRST" "$S_WINDOW_LAST" --seal-day "$S_RESEARCH_SEAL_DAY" --out-decisions "$O/DECISIONS.parquet" --out-units "$O/UNIT_REF.parquet" ) 2>&1 | tee -a "$O/RESULT.txt"
  local r=${PIPESTATUS[0]}; iso_result | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || r=3; return "$r"
}

cmd_referee(){  # V2_0: referee <decisions> [unit ref]
  lag_ok; need RESEARCH_DAYS RESEARCH_SEAL_DAY WINDOW_FIRST WINDOW_LAST DELAY_S FILL_CODE FILL_SHA256 HOLE_S TARGETS_U STOP_U WINDOWS_MIN COSTS
  [ -f "$1" ] || die "referee: decisions file not found: $1"
  local dec ur="" r; dec=$(cd "$(dirname "$1")" && pwd -P)/$(basename "$1")
  [ -n "${2:-}" ] && { [ -f "$2" ] || die "referee: unit ref not found: $2"; ur=$(cd "$(dirname "$2")" && pwd -P)/$(basename "$2"); }
  start_run referee "$dec${ur:+:$ur}:$S_RESEARCH_DAYS:$S_COSTS"
  export PYTHONPATH="${PYTHONPATH:+$PYTHONPATH:}$HOME_DIR/tree/team/LAB3/code:$HOME_DIR/tree/tools/costs"
  ( cd "$HOME_DIR/code" && "$PY" -B pt_l5_referee_v2.py referee --decisions "$dec" ${ur:+--unit-ref "$ur"} --research-days "$S_RESEARCH_DAYS" --window "$S_WINDOW_FIRST" "$S_WINDOW_LAST" --seal-day "$S_RESEARCH_SEAL_DAY" --delay-s "$S_DELAY_S" --fill-code "$S_FILL_CODE" --fill-sha256 "$S_FILL_SHA256" --lag-us "$S_KNOWN_LAG_US" --hole-s "$S_HOLE_S" --targets "$S_TARGETS_U" --stop-u "$S_STOP_U" --windows-min "$S_WINDOWS_MIN" --costs "$S_COSTS" --out "$O/referee" ) 2>&1 | tee -a "$O/RESULT.txt"
  r=${PIPESTATUS[0]}; iso_result | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || r=3; return "$r"
}

cmd_release(){   # release <NAME>: units first (FORBID required), then bin/home_v1.py release only on UNITS PASS + ISOLATION OK
  local name=$1 r last
  [[ "$name" =~ ^[A-Z0-9_]+$ ]] || die "release <settings> <NAME> (capitals, digits, _), e.g. LIVE_PAPER_TRADING_V1_0"
  need FORBID; [ -e "$HOME_DIR/RELEASE_$name.json" ] && die "RELEASE_$name.json exists"
  ( cmd_units ); r=$?
  last=$(ls -dt "$S_OUT"/paper_trading_units_* 2>/dev/null | head -n 1)
  if [ $r != 0 ] || ! grep -q '^ISOLATION OK' "$last/RESULT.txt" || ! grep -q '^UNITS PASS' "$last/RESULT.txt"; then
    echo "RELEASE REFUSED: the units run $last is not UNITS PASS with ISOLATION OK"; return 3; fi
  "$PY" -B "$HOME_DIR/bin/home_v1.py" release "$name" && echo "units proof: $last"
}

CMD=${1:-}; [ $# -ge 2 ] || { sed -n 2,20p "$0"; exit 2; }
load_settings "$2"; shift 2
case "$CMD" in
  check) cmd_check ;;
  units) cmd_units ;;
  replay) [ $# = 2 ] || die "replay <settings> <day folder> <strategies>"; cmd_replay "$1" "$2" ;;
  cases) [ $# = 0 ] || die "cases <settings>"; cmd_cases ;;
  referee) { [ $# = 1 ] || [ $# = 2 ]; } || die "referee <settings> <decisions> [unit ref]"; cmd_referee "$1" "${2:-}" ;;
  release) [ $# = 1 ] || die "release <settings> <NAME>"; cmd_release "$1" ;;
  *) sed -n 2,16p "$0"; exit 2 ;;
esac
