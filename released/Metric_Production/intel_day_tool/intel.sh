#!/bin/bash
# intel.sh (intel_day_tool V1.0, QUANT 30 Oct 2026; TEST, NOT REVIEWED): THE DAILY INTELLIGENCE REPORT (intel_day_v3 R24) of one closed
# UTC day, from the lab days (+ the Hyperliquid live days, the news store). Runs only from this home: every script it calls is a copy in
# tree/ or bin/; this machine's paths come from one settings file (research-tool-design H1-H21).
#   bash intel.sh check <settings>                               settings, fingerprints (VENDOR.tsv, RELEASE json), machine-path scan
#   bash intel.sh units <settings>                               home kit tests, this home's tests, the tool's tests and planted bugs
#   bash intel.sh run   <settings> <YYYYMMDD> [rebuild] [<out dir>]   the report of the day into INTEL_OUT (or <out dir>, new)
#   bash intel.sh read  <settings> <run folder>                  the run's RESULT and the report's status and verdict
# Exit: 0 done; 2 refused before any output; 3 a step or a check failed.
set -uo pipefail
HOME_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
TOOL=intel_day_tool; VERSION=V1.0
I=$HOME_DIR/tree/team/RESEARCH/tools/intel_dashboard
KEYS=" PYTHON LAB_DAYS INTEL_OUT NEWS_ROOT LIVE_HL OUT FORBID "
die(){ echo "REFUSED: $*" >&2; exit 2; }
stamp(){ date -u +%Y%m%dT%H%M%SZ; }
load_settings(){
  local f=$1 line k
  [ -f "$f" ] || die "settings file not found: $f"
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
env_setup(){
  unset PYTHONPATH PYTHONHOME PYTHONSTARTUP INTEL_HOME LAB3_CODE LAB3_PCT_CODE LAB3_PCT_ROOT LAB3_PCTX_ROOT
  export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
  export INTEL_F="$HOME_DIR/tree" INTEL_LAB_DAYS="$S_LAB_DAYS" INTEL_OUT="$S_INTEL_OUT" INTEL_NEWS_ROOT="$S_NEWS_ROOT" INTEL_LIVE_HL="$S_LIVE_HL"
}
iso_on(){
  ISOLOG=$1; : > "$ISOLOG"
  if [ -n "$S_FORBID" ]; then
    export PYTHONPATH="$HOME_DIR/bin/isolation" CTXG_ISOLATE=1 CTXG_FORBID="$S_FORBID" CTXG_ISOLATION_LOG="$ISOLOG" CTXG_ALLOW="$HOME_DIR:$S_LAB_DAYS:$S_LIVE_HL:$S_NEWS_ROOT:$S_INTEL_OUT:$S_OUT"   # data inputs may sit under the dev tree (the news store does): data, not code
  fi
}
iso_result(){   # 0 OK, 1 FAILED, 4 not checked (a run without FORBID can never count as a proof)
  if [ -z "$S_FORBID" ]; then echo "ISOLATION NOT CHECKED (FORBID is empty in the settings)"; return 4; fi
  if [ -s "$ISOLOG" ]; then echo "ISOLATION FAILED: $(cut -f4 "$ISOLOG" | sort -u | wc -l | tr -d ' ') files opened under $S_FORBID outside this home, first: $(cut -f4 "$ISOLOG" | sort -u | head -n 5 | tr '\n' ' ')"; return 1; fi
  echo "ISOLATION OK: no Python process opened a file under $S_FORBID outside this home"; return 0
}
ledger(){ mkdir -p "$S_OUT"; printf '%s\t%s\t%s\t%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$TOOL $VERSION" "$1" "$2" >> "$S_OUT/INTEL_TOOL_LEDGER_V1.tsv"; }
newrun(){ RUN="$S_OUT/intel_$1_$(stamp)"; [ -e "$RUN" ] && die "run folder exists: $RUN (same second)"; mkdir -p "$RUN" || die "cannot make $RUN"; }
cmd=${1:-}; [ $# -ge 2 ] || die "usage: bash intel.sh check|units|run|read <settings> ..."
load_settings "$2"
case "$cmd" in
  check)
    need PYTHON
    rc=0
    "$PY" -B "$HOME_DIR/bin/home_v1.py" --home "$HOME_DIR" check || rc=3
    (cd "$HOME_DIR" && "$PY" -B bin/path_scan_v1.py) || rc=3
    for k in LAB_DAYS LIVE_HL NEWS_ROOT; do v=S_$k; [ -d "${!v}" ] || { echo "INPUT MISSING: $k ${!v}"; rc=3; }; done
    [ $rc = 0 ] && echo "CHECK OK" || echo "CHECK FAILED"; exit $rc ;;
  units)
    need PYTHON OUT; env_setup; newrun units; iso_on "$RUN/ISOLATION.log"; export TMPDIR="$RUN"; cd "$RUN" || die "cd $RUN"; rc=0
    "$PY" -B "$HOME_DIR/tests/test_home_kit_v1.py" "$RUN/home_kit" > "$RUN/home_kit.txt" 2>&1 || rc=3; echo "HOME KIT: $(tail -1 "$RUN/home_kit.txt")"
    "$PY" -B "$HOME_DIR/tests/test_intel_day_tool_v1.py" > "$RUN/tool.txt" 2>&1 || rc=3; echo "TOOL: $(tail -1 "$RUN/tool.txt")"
    "$PY" -B "$I/tests/test_intel_day_v3.py" > "$RUN/tests.txt" 2>&1 || rc=3; echo "INTEL TESTS: $(tail -1 "$RUN/tests.txt")"
    "$PY" -B "$I/tests/mutants_intel_day_v3.py" > "$RUN/mutants.txt" 2>&1 || rc=3; echo "MUTANTS: $(tail -1 "$RUN/mutants.txt")"
    iso_result; ir=$?; [ $ir = 1 ] && rc=3
    echo "UNITS $([ $rc = 0 ] && echo PASS || echo FAIL) $RUN" | tee "$RUN/RESULT.txt"; ledger units "$([ $rc = 0 ] && echo PASS || echo FAIL) $RUN"; exit $rc ;;
  run)
    need PYTHON OUT LAB_DAYS INTEL_OUT NEWS_ROOT LIVE_HL
    D=${3:-}; [[ "$D" =~ ^20[0-9]{6}$ ]] || die "day must be YYYYMMDD"
    RB=""; OD=""
    for x in "${@:4}"; do case "$x" in rebuild) RB="--rebuild" ;; *) OD="$x" ;; esac; done
    [ -n "$OD" ] && [ -e "$OD" ] && die "out dir exists: $OD"
    for k in LAB_DAYS LIVE_HL NEWS_ROOT; do v=S_$k; [ -d "${!v}" ] || die "input missing: $k ${!v}"; done
    env_setup; newrun "$D"; iso_on "$RUN/ISOLATION.log"; export TMPDIR="$RUN"; cd "$RUN" || die "cd $RUN"; ledger START "$D $RUN"
    "$PY" -B "$HOME_DIR/bin/render_settings_v1.py" "$I/settings/intel_day_v3.json" "$RUN/settings_run.json" > "$RUN/render.txt" 2>&1 || { cat "$RUN/render.txt"; ledger FAILED "$D render"; exit 2; }
    "$PY" -B "$I/intel_day_v3.py" run --day "$D" --settings "$RUN/settings_run.json" $RB ${OD:+--out-dir "$OD"} > "$RUN/run.json" 2> "$RUN/run_err.txt"; rc=$?
    iso_result > "$RUN/ISOLATION.txt"; ir=$?; cat "$RUN/ISOLATION.txt"
    [ $rc = 0 ] && [ $ir != 1 ] && r=PASS || r=FAIL
    echo "RUN $D $r rc $rc $RUN" | tee "$RUN/RESULT.txt"; ledger RESULT "$D $r rc $rc $RUN"
    [ $r = PASS ] && exit 0 || exit 3 ;;
  read)
    R=${3:-}; [ -d "$R" ] || die "run folder not found: $R"
    cat "$R/RESULT.txt" "$R/ISOLATION.txt" 2>/dev/null
    [ -f "$R/run.json" ] && "$S_PYTHON" -B -c "import json,sys;r=json.load(open(sys.argv[1]));print('STATUS', r.get('status'), r.get('intel_sha16'))" "$R/run.json"
    exit 0 ;;
  *) die "unknown command $cmd" ;;
esac
