#!/bin/bash
# hl.sh (hl_live_day_tool V1.0, QUANT 30 Oct 2026; TEST, NOT REVIEWED): THE HYPERLIQUID LIVE EDITION of one UTC day: the X1.HL* parts
# (HLPX, HLLIQX, HLFLOWX, HLPOSM, HLPOSX) from the node files into the live store the intel report reads. Runs only from this home: every
# script it calls is a copy in tree/ or bin/; this machine's paths come from one settings file (research-tool-design H1-H21).
#   bash hl.sh check <settings>                 fingerprints, machine-path scan, inputs present, lz4 found
#   bash hl.sh units <settings>                 home kit tests, this home's tests, the tool's tests (real modules too) and planted bugs
#   bash hl.sh run   <settings> <YYYYMMDD>      the day's parts into LIVE_HL (exit 4 = WAIT: raw hours missing; nothing written)
#   bash hl.sh init  <settings>                 a new live store in LIVE_HL (FORMAT.json from LAB_DAYS)
#   bash hl.sh read  <settings> <run folder>
# Exit: 0 done; 2 refused before any output; 3 a step or a check failed; 4 wait (raw not complete).
set -uo pipefail
HOME_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
TOOL=hl_live_day_tool; VERSION=V1.0
I=$HOME_DIR/tree/team/RESEARCH/tools/hl_live_day
KEYS=" PYTHON LZ4 HL_RAW HL_COLS LIVE_HL HL_RUNS LAB_DAYS TEST_ROOTS BLOCKED_ROOTS GATE OUT FORBID "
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
  unset PYTHONPATH PYTHONHOME PYTHONSTARTUP HL_LIVE_TOOLS HL_LIVE_SKIP_REAL LAB3_CODE
  export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 HL_LZ4="$S_LZ4" CTXG_GATE="$S_GATE"
  local k; for k in HL_RAW HL_COLS LIVE_HL HL_RUNS LAB_DAYS TEST_ROOTS BLOCKED_ROOTS GATE; do v=S_$k; export "HLT_$k=${!v}"; done
}
render(){ "$PY" -B "$HOME_DIR/bin/render_settings_v1.py" "$I/settings/hl_live_day_v1.json" "$1" > "$RUN/render.txt" 2>&1 || { cat "$RUN/render.txt"; die "settings render refused"; }; export HL_LIVE_SETTINGS="$1"; }
iso_on(){
  ISOLOG=$1; : > "$ISOLOG"
  if [ -n "$S_FORBID" ]; then
    export PYTHONPATH="$HOME_DIR/bin/isolation" CTXG_ISOLATE=1 CTXG_FORBID="$S_FORBID" CTXG_ISOLATION_LOG="$ISOLOG"
    export CTXG_ALLOW="$HOME_DIR:$S_HL_RAW:$S_HL_COLS:$S_LIVE_HL:$S_HL_RUNS:$S_LAB_DAYS:$S_TEST_ROOTS:$S_GATE:$S_OUT"   # data and the gate file may sit under the dev tree: data, not code
  fi
}
iso_result(){   # 0 OK, 1 FAILED, 4 not checked (never a proof)
  if [ -z "$S_FORBID" ]; then echo "ISOLATION NOT CHECKED (FORBID is empty in the settings)"; return 4; fi
  if [ -s "$ISOLOG" ]; then echo "ISOLATION FAILED: $(cut -f4 "$ISOLOG" | sort -u | wc -l | tr -d ' ') files opened under $S_FORBID outside this home, first: $(cut -f4 "$ISOLOG" | sort -u | head -n 5 | tr '\n' ' ')"; return 1; fi
  echo "ISOLATION OK: no Python process opened a file under $S_FORBID outside this home"; return 0
}
ledger(){ mkdir -p "$S_OUT"; printf '%s\t%s\t%s\t%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$TOOL $VERSION" "$1" "$2" >> "$S_OUT/HL_TOOL_LEDGER_V1.tsv"; }
newrun(){ RUN="$S_OUT/hl_$1_$(stamp)"; [ -e "$RUN" ] && die "run folder exists: $RUN (same second)"; mkdir -p "$RUN" || die "cannot make $RUN"; }
cmd=${1:-}; [ $# -ge 2 ] || die "usage: bash hl.sh check|units|run|read <settings> ..."
load_settings "$2"
case "$cmd" in
  check)
    need PYTHON LZ4
    rc=0
    "$PY" -B "$HOME_DIR/bin/home_v1.py" --home "$HOME_DIR" check || rc=3
    (cd "$HOME_DIR" && "$PY" -B bin/path_scan_v1.py) || rc=3
    for k in HL_RAW LAB_DAYS LIVE_HL; do v=S_$k; [ -d "${!v}" ] || { echo "INPUT MISSING: $k ${!v}"; rc=3; }; done
    [ -x "$S_LZ4" ] || { echo "LZ4 MISSING: $S_LZ4"; rc=3; }
    [ $rc = 0 ] && echo "CHECK OK" || echo "CHECK FAILED"; exit $rc ;;
  units)
    need PYTHON OUT LZ4 HL_RAW HL_COLS LIVE_HL HL_RUNS LAB_DAYS TEST_ROOTS BLOCKED_ROOTS GATE
    env_setup; newrun units; render "$RUN/settings_run.json"; iso_on "$RUN/ISOLATION.log"; export TMPDIR="$RUN"; cd "$RUN" || die "cd $RUN"; rc=0
    "$PY" -B "$HOME_DIR/tests/test_home_kit_v1.py" "$RUN/home_kit" > "$RUN/home_kit.txt" 2>&1 || rc=3; echo "HOME KIT: $(tail -1 "$RUN/home_kit.txt")"
    "$PY" -B "$HOME_DIR/tests/test_hl_live_day_tool_v1.py" > "$RUN/tool.txt" 2>&1 || rc=3; echo "TOOL: $(tail -1 "$RUN/tool.txt")"
    "$PY" -B "$I/tests/test_hl_live_day_v1.py" > "$RUN/tests.txt" 2>&1 || rc=3; echo "HL TESTS: $(tail -1 "$RUN/tests.txt")"
    "$PY" -B "$I/tests/mutants_hl_live_day_v1.py" > "$RUN/mutants.txt" 2>&1 || rc=3; echo "MUTANTS: $(tail -1 "$RUN/mutants.txt")"
    iso_result; ir=$?; [ $ir = 1 ] && rc=3
    echo "UNITS $([ $rc = 0 ] && echo PASS || echo FAIL) $RUN" | tee "$RUN/RESULT.txt"; ledger units "$([ $rc = 0 ] && echo PASS || echo FAIL) $RUN"; exit $rc ;;
  run)
    need PYTHON OUT LZ4 HL_RAW HL_COLS LIVE_HL HL_RUNS LAB_DAYS TEST_ROOTS BLOCKED_ROOTS GATE
    D=${3:-}; [[ "$D" =~ ^20[0-9]{6}$ ]] || die "day must be YYYYMMDD"
    for k in HL_RAW LAB_DAYS LIVE_HL; do v=S_$k; [ -d "${!v}" ] || die "input missing: $k ${!v}"; done
    env_setup; newrun "$D"; render "$RUN/settings_run.json"; iso_on "$RUN/ISOLATION.log"; export TMPDIR="$RUN"; cd "$RUN" || die "cd $RUN"; ledger START "$D $RUN"
    "$PY" -B "$I/hl_live_day_v1.py" run --day "$D" --settings "$RUN/settings_run.json" > "$RUN/run.json" 2> "$RUN/run_err.txt"; rc=$?
    iso_result > "$RUN/ISOLATION.txt"; ir=$?; cat "$RUN/ISOLATION.txt"
    case $rc in 0) r=PASS ;; 4) r=WAIT ;; *) r=FAIL ;; esac; [ $ir = 1 ] && r=FAIL
    echo "RUN $D $r rc $rc $RUN" | tee "$RUN/RESULT.txt"; ledger RESULT "$D $r rc $rc $RUN"
    case $r in PASS) exit 0 ;; WAIT) exit 4 ;; *) exit 3 ;; esac ;;
  init)   # a new live store (FORMAT.json from LAB_DAYS) on a new machine or for a proof
    need PYTHON OUT LZ4 HL_RAW HL_COLS LIVE_HL HL_RUNS LAB_DAYS TEST_ROOTS BLOCKED_ROOTS GATE
    env_setup; newrun init; render "$RUN/settings_run.json"; iso_on "$RUN/ISOLATION.log"; cd "$RUN" || die "cd $RUN"
    "$PY" -B "$I/hl_live_day_v1.py" init --settings "$RUN/settings_run.json" > "$RUN/init.txt" 2>&1; rc=$?; cat "$RUN/init.txt"
    iso_result; echo "INIT rc $rc $RUN" | tee "$RUN/RESULT.txt"; [ $rc = 0 ] && exit 0 || exit 3 ;;
  read)
    R=${3:-}; [ -d "$R" ] || die "run folder not found: $R"
    cat "$R/RESULT.txt" "$R/ISOLATION.txt" 2>/dev/null; tail -5 "$R/run.json" 2>/dev/null; exit 0 ;;
  *) die "unknown command $cmd" ;;
esac
