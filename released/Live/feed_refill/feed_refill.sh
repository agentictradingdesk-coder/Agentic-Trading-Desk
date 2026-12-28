#!/bin/bash
# feed_refill.sh V1.2 (Live/feed_refill, LIVE4 30 Oct 2026; V1.2 31 Oct: the code by layer in code/; TEST): THE ONE COMMAND of the next-day gap refill's home: the
# recorder's trade and aggTrade holes of one UTC day (its marks file) are filled from Binance's published daily files (data.binance.vision)
# into REFILL_OUT, with a report. Its own code is code/ (ARCHITECTURE.md); the recorder's signed library and gate are copies in tree/.
#   bash feed_refill.sh check  <settings>                 settings, python, data folders, home fingerprints, machine-path scan
#   bash feed_refill.sh units  <settings>                 tests, guards, mutants, the planted run twice equal (no network), isolation proven
#   bash feed_refill.sh equal  <settings> <old edition>   the change gate: one scenario through the old edition's code and this home's, EQUAL
#   bash feed_refill.sh refill <settings> <YYYYMMDD>      the day's trade then aggTrade refill (network: data.binance.vision), logs in OUT
#   bash feed_refill.sh read   <settings> <run folder>    the RESULT.txt of a finished folder
#   bash feed_refill.sh release <settings> <NAME>                                   units, then RELEASE_<NAME>.json (every file, sha16) on UNITS PASS + ISOLATION OK
#   bash feed_refill.sh submit <settings> units <claim> | refill <YYYYMMDD> <claim> the same as a runner job (QUEUE in the settings)
# Run it after Binance publishes the day (from about 08:00Z the next day); rc 3 of a runner = files not published yet: run again later.
# Exit: 0 done; 2 refused (settings, inputs); 3 a check, a suite or a runner failed (RESULT.txt says which).
set -uo pipefail
HOME_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
TREE=$HOME_DIR/tree; VR=$HOME_DIR/code; TESTS=$HOME_DIR/tests; VERSION=V1.3
KEYS=" PYTHON FEED_ROOT GATE_FILE CACHE_TRADES CACHE_AGG REFILL_OUT OUT FORBID QUEUE MAX_JOB_MIN "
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
  unset PYTHONPATH PYTHONHOME PYTHONSTARTUP
  export PYTHONDONTWRITEBYTECODE=1 PY="$S_PYTHON" TMPDIR="$O/tmp" FEED_GATE_FILE="$S_GATE_FILE"; mkdir -p "$TMPDIR"
}
iso_on(){      # every Python process logs each file it opens under FORBID outside this home (bin/isolation/sitecustomize.py)
  ISOLOG=$1; : > "$ISOLOG"
  if [ -n "$S_FORBID" ]; then
    export PYTHONPATH="$HOME_DIR/bin/isolation" CTXG_ISOLATE=1 CTXG_FORBID="$S_FORBID" CTXG_ISOLATION_LOG="$ISOLOG" CTXG_ALLOW="$HOME_DIR:$O:$S_FEED_ROOT:$S_GATE_FILE"
  fi             # V1.2: the settings' data (the marks under FEED_ROOT, the gate file) is allowed: data, never code (V1.1 named them FAILED)
}
iso_result(){
  if [ -z "$S_FORBID" ]; then echo "ISOLATION NOT CHECKED (FORBID is empty in the settings)"; return 0; fi
  if [ -s "$ISOLOG" ]; then
    echo "ISOLATION FAILED: $(cut -f4 "$ISOLOG" | sort -u | wc -l | tr -d ' ') files opened under $S_FORBID outside this home, first: $(cut -f4 "$ISOLOG" | sort -u | head -n 5 | tr '\n' ' ')"; return 3
  fi
  echo "ISOLATION OK: no Python process opened a file under $S_FORBID outside this home"; return 0
}
ledger(){ printf '%s\t%s\t%s\t%s\t%s\n' "$(date -u +%FT%TZ)" "$CMD" "$1" "$O" "$2" >> "$S_OUT/FEED_REFILL_HOME_LEDGER_V1.tsv"; }
say(){ echo "$*" | tee -a "$O/RESULT.txt"; }

start_run(){   # $1 = the run folder's kind; sets O, the ledger line, the inputs record
  need PYTHON OUT
  [ -x "$PY" ] || die "PYTHON is not executable: $PY"
  outside "$S_OUT" OUT
  mkdir -p "$S_OUT" || die "OUT not writable: $S_OUT"
  O=$S_OUT/feed_refill_$1_$(stamp); mkdir "$O" || die "run folder exists: $O"
  env_setup; iso_on "$O/ISOLATION.log"
  ledger START "feed_refill $VERSION $1"
  trap 'rc=$?; if [ $rc = 0 ]; then ledger RESULT "$(tail -n 1 "$O/RESULT.txt" 2>/dev/null)"; else ledger FAILED "exit $rc"; fi' EXIT
  {
    echo "feed_refill $VERSION | command $CMD | utc $(date -u +%FT%TZ) | home $HOME_DIR"
    echo "settings $SETTINGS $(s16 "$SETTINGS") | VENDOR.tsv $(s16 "$HOME_DIR/VENDOR.tsv") | feed_refill.sh $(s16 "$HOME_DIR/feed_refill.sh")"
    echo "python $PY | $("$PY" -c 'import sys; print(sys.version.split()[0])' 2>&1)"
  } > "$O/INPUTS.txt"
}

cmd_check(){
  need PYTHON FEED_ROOT GATE_FILE CACHE_TRADES CACHE_AGG REFILL_OUT OUT; local bad=0 k v
  [ -f "$S_GATE_FILE" ] && echo "GATE $(head -n 1 "$S_GATE_FILE" | cut -c1-20) ($S_GATE_FILE: the refill waits while it reads PAUSE)" || { echo "GATE_FILE MISSING $S_GATE_FILE (the refill would wait forever)"; bad=1; }
  [ -x "$PY" ] && echo "PYTHON $("$PY" -c 'import sys, pyarrow; print(sys.version.split()[0], "pyarrow", pyarrow.__version__)' 2>&1)" || { echo "PYTHON NOT USABLE: $PY"; bad=1; }
  for k in FEED_ROOT CACHE_TRADES CACHE_AGG REFILL_OUT; do v=S_$k; [ -d "${!v}" ] && echo "$k ok ${!v}" || { echo "$k MISSING ${!v}"; bad=1; }; done
  [ -d "$S_FEED_ROOT/marks" ] && echo "MARKS newest $(ls "$S_FEED_ROOT/marks" | grep -E '^marks_[0-9-]+\.tsv$' | tail -n 1)" || { echo "MARKS MISSING $S_FEED_ROOT/marks"; bad=1; }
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
  say "UNITS feed_refill $VERSION from $HOME_DIR"
  suite home_fingerprints "$HOME_DIR" "$PY" -B bin/home_v1.py check
  suite machine_path_scan "$HOME_DIR" "$PY" -B bin/path_scan_v1.py
  suite home_own_tests "$HOME_DIR" "$PY" -B tests/test_feed_refill_home_v1.py "$U/t_home"
  suite home_kit "$HOME_DIR" "$PY" -B tests/test_home_kit_v1.py "$U/t_kit"
  local t
  for t in test_run_vision_refill_v1 test_run_vision_aggrefill_v1; do suite "tests/$t" "$TESTS" "$PY" -B "$t.py"; done
  suite tests/test_structure_v1 "$TESTS" "$PY" -B -m pytest -q -p no:cacheprovider test_structure_v1.py
  suite agent_files_guard "$TESTS" "$PY" -B test_register_v1.py "$HOME_DIR" "$U/t_register"   # REGISTER, TOOL.json, TOOL_CARD, DATA_DICTIONARY true (the area pages: from the install, release job)
  suite tests/run_mutants_real_v1 "$TESTS" "$PY" -B run_mutants_real_v1.py
  scenario_marks "$O/marks" && {
    suite planted_run_1 "$TESTS" "$PY" -B equality_scenario_v1.py "$VR" "$O/twice_1" "$O/marks"
    suite planted_run_2 "$TESTS" "$PY" -B equality_scenario_v1.py "$VR" "$O/twice_2" "$O/marks"
    suite planted_run_twice_equal "$TESTS" "$PY" -B equality_gate_v1.py "$O/twice_1" "$O/twice_2" "$VR" "$VR"; }
  iso_result | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || SUITES_RC=3
  say "UNITS $([ $SUITES_RC = 0 ] && echo PASS || echo FAIL) | $O"
  return $SUITES_RC
}

MARKS_DAYS="2026-10-27 2026-10-28 2026-10-29 2026-10-30"   # the recorder's sealed marks files of the change gate's scenario (kept)
scenario_marks(){   # $1 = a folder for the marks files; 1 = a file missing (said)
  local d; mkdir -p "$1"
  for d in $MARKS_DAYS; do
    [ -f "$S_FEED_ROOT/marks/marks_$d.tsv" ] || { say "REFUSED: the scenario needs $S_FEED_ROOT/marks/marks_$d.tsv"; SUITES_RC=3; return 1; }
    cp "$S_FEED_ROOT/marks/marks_$d.tsv" "$1/"
  done
}

cmd_equal(){   # equal <settings> <old edition folder>: the same scenario through the old edition's code and this home's code/
  local old=$1 oc
  need FEED_ROOT
  if [ -f "$old/code/fr_l0_base.py" ]; then oc=$old/code; elif [ -f "$old/tree/team/FEED/vision_refill_v1/run_vision_refill_v1.py" ]; then oc=$old/tree/team/FEED/vision_refill_v1
  else die "no feed_refill code in $old (want code/ of V1.2 or later, or tree/team/FEED/vision_refill_v1/ of V1.0-V1.1)"; fi
  start_run equal; U=$O/units; mkdir -p "$U"; SUITES_RC=0
  say "EQUAL feed_refill $VERSION ($HOME_DIR) vs $oc"
  scenario_marks "$O/marks" || { say "EQUAL FAIL | $O"; return 3; }
  suite scenario_old "$TESTS" "$PY" -B equality_scenario_v1.py "$oc" "$O/old" "$O/marks"
  suite scenario_new "$TESTS" "$PY" -B equality_scenario_v1.py "$VR" "$O/new" "$O/marks"
  suite EQUAL "$TESTS" "$PY" -B equality_gate_v1.py "$O/old" "$O/new" "$oc" "$VR"
  [ -f "$oc/run_vision_refill_v1.py" ] && [ ! -f "$oc/fr_l0_base.py" ] && suite verbatim "$TESTS" "$PY" -B verbatim_v1.py "$oc" "$VR"
  iso_result | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || SUITES_RC=3
  say "EQUAL $([ $SUITES_RC = 0 ] && echo PASS || echo FAIL) | $O"
  return $SUITES_RC
}

cmd_refill(){   # the day's trade refill, then its aggTrade refill, exactly as the 28 and 29 Oct jobs ran them (J20263848, J20264301)
  local D=$1 day m ra rb k v
  [[ "$D" =~ ^20[0-9]{6}$ ]] || die "refill <settings> <YYYYMMDD>"
  day="${D:0:4}-${D:4:2}-${D:6:2}"; m="$S_FEED_ROOT/marks/marks_$day.tsv"
  [ -f "$m" ] || die "no marks file $m"
  for k in CACHE_TRADES CACHE_AGG REFILL_OUT; do v=S_$k; [ -d "${!v}" ] || die "$k missing: ${!v}"; done
  [ -f "$S_GATE_FILE" ] || die "GATE_FILE missing: $S_GATE_FILE"
  start_run "refill_$D"
  echo "marks $m $(s16 "$m") | trades runner $(s16 "$VR/run_vision_refill_v1.py") | agg runner $(s16 "$VR/run_vision_aggrefill_v1.py")" >> "$O/INPUTS.txt"
  say "REFILL $D from $m into $S_REFILL_OUT"
  "$PY" -B "$VR/run_vision_refill_v1.py" --marks "$m" --day "$D" --cache "$S_CACHE_TRADES" --out "$S_REFILL_OUT" > "$O/trade.log" 2>&1; ra=$?
  say "trade rc $ra | $(tail -n 1 "$O/trade.log" | cut -c1-200)"
  "$PY" -B "$VR/run_vision_aggrefill_v1.py" --marks "$m" --day "$D" --cache "$S_CACHE_AGG" --out "$S_REFILL_OUT" > "$O/agg.log" 2>&1; rb=$?
  say "aggTrade rc $rb | $(tail -n 1 "$O/agg.log" | cut -c1-200)"
  if [ $ra = 3 ] || [ $rb = 3 ]; then say "rc 3 = Binance has not published every file of $D yet: run again later"; fi
  iso_result | tee -a "$O/RESULT.txt"
  say "REFILL $D $([ $ra = 0 ] && [ $rb = 0 ] && echo DONE || echo "NOT DONE (trade rc $ra, aggTrade rc $rb)") | $O"
  if [ $ra = 0 ] && [ $rb = 0 ]; then return 0; else return 3; fi
}

cmd_release(){   # release <settings> <NAME>: units first (FORBID required), then bin/home_v1.py release only on UNITS PASS + ISOLATION OK
  local name=$1 r
  [[ "$name" =~ ^[A-Z0-9_]+$ ]] || die "release <settings> <NAME> (capitals, digits, _), e.g. LIVE_FEED_REFILL_V1_0"
  need FORBID; [ -e "$HOME_DIR/RELEASE_$name.json" ] && die "RELEASE_$name.json exists"
  ( cmd_units ); r=$?
  local last; last=$(ls -dt "$S_OUT"/feed_refill_units_* 2>/dev/null | head -n 1)
  if [ $r != 0 ] || ! grep -q '^ISOLATION OK' "$last/RESULT.txt" || ! grep -q '^UNITS PASS' "$last/RESULT.txt"; then
    echo "RELEASE REFUSED: the units run $last is not UNITS PASS with ISOLATION OK"; return 3; fi
  "$PY" -B "$HOME_DIR/bin/home_v1.py" release "$name" && echo "units proof: $last"
}

cmd_submit(){   # submit units <claim> | refill <YYYYMMDD> <claim>; <claim> = 8 digits from `python3 tools/job_alloc.py claim LIVE4 1` (H18)
  need QUEUE; [ -d "$S_QUEUE/IN" ] || die "QUEUE has no IN folder: $S_QUEUE"
  local what=${1:-} D='' c n mins=10 mb=50 me
  case "$what" in units) c=${2:-} ;; refill) D=${2:-}; c=${3:-}; [[ "$D" =~ ^20[0-9]{6}$ ]] || die "submit refill <YYYYMMDD> <claim>"; mins=45; mb=3000 ;; *) die "submit units <claim> | refill <YYYYMMDD> <claim>" ;; esac
  [[ "$c" =~ ^[0-9]{8}$ ]] || die "the claim number (8 digits, from tools/job_alloc.py claim LIVE4 1) is missing"
  [ -n "$S_MAX_JOB_MIN" ] && [ "$mins" -gt "$S_MAX_JOB_MIN" ] && die "this job declares $mins minutes, over MAX_JOB_MIN $S_MAX_JOB_MIN"
  n=${c}_judge_LIVE4_feed_refill_$what${D:+_$D}; me=$(s16 "$HOME_DIR/feed_refill.sh")
  [ ! -e "$S_QUEUE/IN/$n.job.sh" ] || die "$S_QUEUE/IN/$n.job.sh exists"
  printf '# JOB %s -- feed_refill %s %s %s (the one command, from its home %s)\n# QUEUE %s (declared minutes: %d)\n# WRITES_MB: %d\n# MEM_MB: 3000\n# WRITES %s and %s only\n[ "$(shasum -a 256 %s/feed_refill.sh | cut -c1-16)" = %s ] || { echo "STOP: feed_refill.sh is not %s"; exit 9; }\nbash %s/feed_refill.sh %s %s %s\n' \
    "$n" "$VERSION" "$what" "$D" "$HOME_DIR" "$(basename "$S_QUEUE")" "$mins" "$mb" "$S_OUT" "$S_REFILL_OUT" "$HOME_DIR" "$me" "$me" "$HOME_DIR" "$what" "$SETTINGS" "$D" > "$S_QUEUE/IN/$n.job.sh.part"
  mv -n "$S_QUEUE/IN/$n.job.sh.part" "$S_QUEUE/IN/$n.job.sh" && echo "queued $S_QUEUE/IN/$n.job.sh"
}

CMD=${1:-}; [ $# -ge 2 ] || { sed -n 2,13p "$0"; exit 2; }
load_settings "$2"; shift 2
case "$CMD" in
  check) cmd_check ;;
  units) cmd_units ;;
  equal) [ $# = 1 ] || die "equal <settings> <old edition folder>"; cmd_equal "$1" ;;
  refill) [ $# = 1 ] || die "refill <settings> <YYYYMMDD>"; cmd_refill "$1" ;;
  read) [ $# = 1 ] && [ -f "$1/RESULT.txt" ] || die "read <settings> <run folder with RESULT.txt>"; cat "$1/RESULT.txt" ;;
  release) [ $# = 1 ] || die "release <settings> <NAME>"; cmd_release "$1" ;;
  submit) cmd_submit "$@" ;;
  *) sed -n 2,13p "$0"; exit 2 ;;
esac
