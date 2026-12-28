#!/bin/bash
# lab.sh (Metric_Production / lab V1.0, LAYERS 30 Oct 2026): THE LAB PRODUCER TOOL. Writes parts LAB (the 47 lab readings) and LABTOP (the 4
# split top-coin codes) of one lab day from that day's BASE parts, the day before's BASE parts and the day's PCT part, with LAB3's maker
# (team/LABVALUES labmaker_day_v6) and TREE's computation (tv2 derived_v2), exactly as the nightly LAB sweep runs them. Runs only from this
# home: every script it calls is a copy inside it (tree/); this machine's paths come from one settings file.
# .
#   bash lab.sh check <settings>                    settings, fingerprints (VENDOR.tsv, RELEASE json), machine-path scan, inputs readable
#   bash lab.sh units <settings>                    the home kit's tests and LAB3's own suite (LABVALUES tests), from this home
#   bash lab.sh run   <settings> <DAY> [publish]    LAB and LABTOP of DAY. Default: into a new run folder (OUT/lab_<DAY>_<stamp>/days,
#                                                   the inputs linked read-only from LAB_DAYS). publish: straight into LAB_DAYS, as the
#                                                   nightly does (the writer refuses a part that exists).
#   bash lab.sh same  <settings> <run folder>       the run's LAB and LABTOP against LAB_DAYS: every file by sha16 (index.json by its keys,
#                                                   built_utc left out) and every cell (LAB3's cmp_lab_parts_v1); BASELINE.tsv in the run folder
# Exit: 0 done; 2 refused before any output; 3 a step or a check failed.
set -uo pipefail
HOME_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
VERSION=V1.0; TOOL=lab
TR=$HOME_DIR/tree; LV=$TR/team/LABVALUES/code; L3=$TR/team/LAB3/code; TV2=$TR/team/LAB3/LAB3/receipts/proof618_tv2s
REG=$TR/testbed/value_audit/registers; ROSTER=$TR/team/BED/seats/EDGE1/receipts/q_13302/root_year52__ROSTER_20260112.csv
EPATH=$TR/testbed/value_audit/code:$TR/team/BED/seats/EDGE1/proposals/fifths_census:$TR/team/BED/seats/EDGE1/proposals/pct
GUARD=$TR/team/BED/seats/TREE/scripts/meaning/guard_rss_v2.py; READY=$TR/team/LAYERS/jobs/lab_v1/base_ready_v1.sh
KEYS=" PYTHON LAB_DAYS OUT FORBID QUIET RSS_MB "
die(){ echo "REFUSED: $*" >&2; exit 2; }
stamp(){ date -u +%Y%m%dT%H%M%SZ; }
s16(){ shasum -a 256 "$1" 2>/dev/null | cut -c1-16 || sha256sum "$1" | cut -c1-16; }
load_settings(){   # KEY=VALUE lines only: read as text, no expansion, unknown keys refused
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
  PY=$S_PYTHON; RSS=${S_RSS_MB:-2500}
  [[ "$RSS" =~ ^[0-9]+$ ]] || die "RSS_MB must be a whole number of MB"
}
need(){ local k v; for k in "$@"; do v=S_$k; [ -n "${!v}" ] || die "settings: $k is empty"; done; }
env_setup(){   # every Python step: no byte code, one thread, nothing pointing into another tree
  unset PYTHONPATH PYTHONHOME PYTHONSTARTUP LAB3_METRICS LAB_WD LAB_ROOT LAB_TEAM FIFTHS_NONE FIFTHS_NO FIFTHS_NONEVAL
  export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 POLARS_MAX_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
}
iso_on(){   # every Python process logs each file it opens under FORBID outside this home and the inputs (bin/isolation/sitecustomize.py)
  ISOLOG=$1; : > "$ISOLOG"
  if [ -n "$S_FORBID" ]; then
    export PYTHONPATH="$HOME_DIR/bin/isolation" CTXG_ISOLATE=1 CTXG_FORBID="$S_FORBID" CTXG_ISOLATION_LOG="$ISOLOG"
    export CTXG_ALLOW="$HOME_DIR:$SETTINGS:$S_LAB_DAYS:$S_OUT"
  fi
}
iso_result(){
  if [ -z "$S_FORBID" ]; then echo "ISOLATION NOT CHECKED (FORBID is empty in the settings)"; return 0; fi
  if [ -s "$ISOLOG" ]; then echo "ISOLATION FAILED: $(cut -f4 "$ISOLOG" | sort -u | wc -l | tr -d ' ') files opened under $S_FORBID outside this home, first: $(cut -f4 "$ISOLOG" | sort -u | head -n 5 | tr '\n' ' ')"; return 3; fi
  echo "ISOLATION OK: no Python step opened a file under $S_FORBID outside this home and its named inputs"; return 0
}
quiet(){   # QUIET=HHMM-HHMM (UTC): no run starts inside it
  [ -n "$S_QUIET" ] || return 1
  local h a b; h=$((10#$(date -u +%H%M))); a=$((10#${S_QUIET%-*})); b=$((10#${S_QUIET#*-}))
  if [ $a -gt $b ]; then [ $h -ge $a ] || [ $h -lt $b ]; else [ $h -ge $a ] && [ $h -lt $b ]; fi
}
ledger(){ printf '%s\t%s\t%s\t%s\t%s\n' "$(date -u +%FT%TZ)" "$CMD" "$1" "$O" "$2" >> "$S_OUT/LAB_LEDGER_V1.tsv"; }
say(){ echo "$*" | tee -a "$O/RESULT.txt"; }
start_run(){   # $1 = the run folder (new)
  need PYTHON OUT
  [ -x "$PY" ] || die "PYTHON is not executable: $PY"
  case "$S_OUT/" in "$HOME_DIR"/*) die "OUT must be outside this home" ;; esac
  mkdir -p "$S_OUT" || die "OUT not writable: $S_OUT"
  quiet && die "inside the quiet window $S_QUIET UTC"
  O=$1; [ -e "$O" ] && die "run folder exists: $O"; mkdir -p "$O" || die "cannot make $O"
  env_setup; iso_on "$O/ISOLATION.log"
  ledger START "$TOOL $VERSION"
  trap 'rc=$?; if [ $rc = 0 ]; then ledger RESULT "$(tail -n 1 "$O/RESULT.txt" 2>/dev/null)"; else ledger FAILED "exit $rc"; fi' EXIT
  { echo "$TOOL $VERSION | command $CMD | utc $(date -u +%FT%TZ) | home $HOME_DIR"
    echo "settings $SETTINGS $(s16 "$SETTINGS") | VENDOR.tsv $(s16 "$HOME_DIR/VENDOR.tsv") | lab.sh $(s16 "$HOME_DIR/lab.sh") | labmaker_day_v6 $(s16 "$LV/labmaker_day_v6.py")"
    echo "python $PY | $("$PY" -c 'import sys, numpy, polars, pyarrow; print(sys.version.split()[0], "numpy", numpy.__version__, "polars", polars.__version__, "pyarrow", pyarrow.__version__)' 2>&1)"; } > "$O/INPUTS.txt"
}
prev_day(){ "$PY" -c "import datetime,sys; print((datetime.datetime.strptime(sys.argv[1],'%Y%m%d')-datetime.timedelta(days=1)).strftime('%Y%m%d'))" "$1"; }

cmd_check(){
  need PYTHON LAB_DAYS OUT; local bad=0
  [ -x "$PY" ] && echo "PYTHON $("$PY" -c 'import sys, numpy, polars, pyarrow; print(sys.version.split()[0], "numpy", numpy.__version__, "polars", polars.__version__, "pyarrow", pyarrow.__version__)' 2>&1)" || { echo "PYTHON NOT USABLE: $PY"; bad=1; }
  [ -d "$S_LAB_DAYS" ] && echo "LAB_DAYS ok $S_LAB_DAYS" || { echo "LAB_DAYS MISSING $S_LAB_DAYS"; bad=1; }
  mkdir -p "$S_OUT" 2>/dev/null && [ -w "$S_OUT" ] && echo "OUT ok $S_OUT" || { echo "OUT NOT WRITABLE $S_OUT"; bad=1; }
  [ -z "$S_FORBID" ] && echo "FORBID empty: runs will not prove isolation" || echo "FORBID $S_FORBID"
  echo "RSS_MB $RSS"
  env_setup
  "$PY" -B "$HOME_DIR/bin/home_v1.py" check | tail -n 2 || bad=1
  "$PY" -B "$HOME_DIR/bin/path_scan_v1.py" | tail -n 1 || bad=1
  [ $bad = 0 ] && echo "CHECK OK" || { echo "CHECK FAILED"; return 3; }
}

cmd_units(){
  local u rc=0 r
  start_run "$S_OUT/lab_units_$(stamp)"; u=$O/units; mkdir -p "$u"
  say "UNITS $TOOL $VERSION from $HOME_DIR"
  "$PY" -B "$HOME_DIR/bin/home_v1.py" check > "$u/home.log" 2>&1; r=$?; say "home fingerprints rc $r | $(tail -n 1 "$u/home.log")"; [ $r = 0 ] || rc=3
  "$PY" -B "$HOME_DIR/bin/path_scan_v1.py" > "$u/paths.log" 2>&1; r=$?; say "machine-path scan rc $r | $(tail -n 1 "$u/paths.log")"; [ $r = 0 ] || rc=3
  "$PY" -B "$HOME_DIR/tests/test_home_kit_v1.py" "$u/t_kit" > "$u/t_kit.log" 2>&1; r=$?; say "home kit tests rc $r | $(tail -n 1 "$u/t_kit.log")"; [ $r = 0 ] || rc=3
  "$PY" -B "$HOME_DIR/tests/test_compare_parts_v1.py" "$u/t_cmp_own" > "$u/t_cmp_own.log" 2>&1; r=$?; say "compare_parts tests rc $r | $(tail -n 1 "$u/t_cmp_own.log")"; [ $r = 0 ] || rc=3
  local T=$TR/team/LABVALUES/tests
  mkdir -p "$u/t_inputs" "$u/t_read" "$u/t_write" "$u/t_cmp"          # LAB3's tests make their temp folders inside these
  "$PY" -B "$T/test_labmaker_inputs_v6.py" "$LV" "$L3" "$u/t_inputs" > "$u/t_inputs.log" 2>&1; r=$?; say "LABVALUES inputs_v6 rc $r | $(tail -n 1 "$u/t_inputs.log")"; [ $r = 0 ] || rc=3
  PYTHONPATH="${PYTHONPATH:+$PYTHONPATH:}$EPATH" "$PY" -B "$T/test_labmaker_pct_v2.py" "$LV" > "$u/t_pct.log" 2>&1; r=$?; say "LABVALUES pct_v2 rc $r | $(tail -n 1 "$u/t_pct.log")"; [ $r = 0 ] || rc=3
  "$PY" -B "$T/test_labmaker_read_v1.py" "$LV" "$L3" "$TV2" "$u/t_read" > "$u/t_read.log" 2>&1; r=$?; say "LABVALUES read_v1 rc $r | $(tail -n 1 "$u/t_read.log")"; [ $r = 0 ] || rc=3
  "$PY" -B "$T/test_labmaker_write_v2.py" "$LV" "$L3" "$u/t_write" > "$u/t_write.log" 2>&1; r=$?; say "LABVALUES write_v2 rc $r | $(tail -n 1 "$u/t_write.log")"; [ $r = 0 ] || rc=3
  "$PY" -B "$T/test_cmp_lab_parts_v1.py" "$L3" "$LV" "$u/t_cmp" > "$u/t_cmp.log" 2>&1; r=$?; say "LABVALUES cmp_lab_parts rc $r | $(tail -n 1 "$u/t_cmp.log")"; [ $r = 0 ] || rc=3
  iso_result | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || rc=3
  say "UNITS $([ $rc = 0 ] && echo PASS || echo FAIL) | $O"
  return $rc
}

cmd_run(){   # run <DAY> [publish]
  local D=$1 mode=${2:-test} P root rr x
  [[ "$D" =~ ^20[0-9]{6}$ ]] || die "DAY $D: YYYYMMDD"
  [ "$mode" = test ] || [ "$mode" = publish ] || die "mode: publish or nothing"
  need LAB_DAYS; [ -d "$S_LAB_DAYS" ] || die "LAB_DAYS missing: $S_LAB_DAYS"
  . "$READY"; P=$(prev_day "$D")
  base_ready "$S_LAB_DAYS" "$P" || die "inputs: day=$P has no whole BASE in $S_LAB_DAYS"
  base_ready "$S_LAB_DAYS" "$D" || die "inputs: day=$D has no whole BASE in $S_LAB_DAYS"
  [ -f "$S_LAB_DAYS/day=$D/PCT/index.json" ] || die "inputs: day=$D/PCT has no index.json in $S_LAB_DAYS"
  if [ "$mode" = publish ]; then
    [ -e "$S_LAB_DAYS/day=$D/LAB" ] && die "LAB of $D exists in $S_LAB_DAYS (a built part is never written again)"
  fi
  start_run "$S_OUT/lab_${D}_$(stamp)"
  if [ "$mode" = publish ]; then root=$S_LAB_DAYS; else
    # the run's days mirror LAB_DAYS read-only: every other day linked whole (PCT of D names its inputs back to D-30, the reader checks
    # each), day D a real folder holding links to its parts (asides, LAB and LABTOP left out): LAB and LABTOP are written there only
    root=$O/days; mkdir -p "$root/day=$D" || die "cannot make the run's days"
    [ -f "$S_LAB_DAYS/FORMAT.json" ] && ln -s "$S_LAB_DAYS/FORMAT.json" "$root/FORMAT.json"
    for x in "$S_LAB_DAYS"/day=*; do [ "$(basename "$x")" = "day=$D" ] && continue; ln -s "$x" "$root/$(basename "$x")"; done
    for x in "$S_LAB_DAYS/day=$D"/*; do case "$(basename "$x")" in *.aside*|LAB|LABTOP) continue ;; esac; ln -s "$x" "$root/day=$D/$(basename "$x")"; done
  fi
  echo "day $D (inputs day=$P BASE, day=$D BASE and PCT, and the days PCT names) | mode $mode | root $root" >> "$O/INPUTS.txt"
  printf 'day\t%s\nmode\t%s\nroot\t%s\n' "$D" "$mode" "$root" > "$O/RUN_ARGS.tsv"
  say "LAB of $D | mode $mode | root $root"
  "$PY" -B "$GUARD" "$RSS" -- "$PY" -B "$LV/labmaker_day_v6.py" --in-root "$root" --out-root "$root" --same-root --day "$D" --tv2 "$TV2" \
      --lab3 "$L3" --lab "$L3/lab" --reg "$REG" --roster "$ROSTER" --pct part --epath "$EPATH" > "$O/1_make.log" 2>&1; rr=$?
  say "labmaker_day_v6 rc $rr | $(grep -E 'PEAK_MB|REFUSED|Error' "$O/1_make.log" | tail -n 2 | tr '\n' ' ' | cut -c1-240)"
  [ -f "$root/day=$D/LAB/index.json" ] && [ -f "$root/day=$D/LABTOP/index.json" ] || { [ $rr = 0 ] && rr=3; say "LAB or LABTOP not written"; }
  iso_result | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || rr=3
  say "RUN $([ $rr = 0 ] && echo DONE || echo FAILED) | $root/day=$D/LAB, LABTOP | $O"
  return $rr
}

cmd_same(){   # same <run folder>
  local run=$1 D root rc=0 r p
  [ -f "$run/RUN_ARGS.tsv" ] || die "no RUN_ARGS.tsv in $run"
  D=$(awk -F'\t' '$1=="day"{print $2}' "$run/RUN_ARGS.tsv"); root=$(awk -F'\t' '$1=="root"{print $2}' "$run/RUN_ARGS.tsv")
  [ "$root" = "$S_LAB_DAYS" ] && die "the run published into LAB_DAYS: nothing to compare"
  [ -e "$run/BASELINE.tsv" ] && die "$run/BASELINE.tsv exists"
  env_setup
  "$PY" -B "$HOME_DIR/bin/compare_parts_v1.py" "$S_LAB_DAYS/day=$D" "$root/day=$D" LAB,LABTOP "$run/BASELINE.tsv" > "$run/SAME_files.log" 2>&1; r=$?
  echo "files (sha16; index.json by keys, built_utc left out) rc $r | $(tail -n 1 "$run/SAME_files.log")"; [ $r = 0 ] || rc=3
  for p in LAB LABTOP; do
    "$PY" -B "$LV/cmp_lab_parts_v1.py" "$L3" "$S_LAB_DAYS" "$root" "$D" "$p" > "$run/SAME_cells_$p.log" 2>&1; r=$?
    echo "cells $p (LAB3 cmp_lab_parts_v1) rc $r | $(tail -n 1 "$run/SAME_cells_$p.log")"; [ $r = 0 ] || rc=3
  done
  echo "$([ $rc = 0 ] && echo SAME || echo DIFFERS): LAB and LABTOP of $D rebuilt in $root against $S_LAB_DAYS | BASELINE $run/BASELINE.tsv"
  return $rc
}

CMD=${1:-}; [ $# -ge 2 ] || { sed -n 2,18p "$0"; exit 2; }
load_settings "$2"; shift 2
case "$CMD" in
  check) cmd_check ;;
  units) cmd_units ;;
  run) [ $# -ge 1 ] && [ $# -le 2 ] || die "run <settings> <DAY> [publish]"; cmd_run "$@" ;;
  same) [ $# = 1 ] || die "same <settings> <run folder>"; cmd_same "$1" ;;
  *) sed -n 2,18p "$0"; exit 2 ;;
esac
