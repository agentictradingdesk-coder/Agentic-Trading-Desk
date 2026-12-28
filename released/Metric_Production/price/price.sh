#!/bin/bash
# price.sh (Metric_Production / price V1.1, LAYERS 30 Oct 2026): THE PRICE PRODUCER TOOL. Writes part PRICE of one lab day (3-second price
# bins of every roster coin: px, hi, lo, buy, sell, n) from the Tardis-shaped trades files of the day and the day before (never the day
# after: the owner 22 Oct 11:40 Berlin), with LAYERS' make_price_past_v1 (= BED's make_price_tardis_v5 with that one change), BED's e_px2
# bins, the lab's guard and LAB2's lab3 writer, exactly as the nightly price step runs them. Runs only from this home: every script it calls
# is a copy inside it (tree/); this machine's paths come from one settings file.
# .
#   bash price.sh check <settings>                  settings, fingerprints (VENDOR.tsv, RELEASE json), machine-path scan, inputs readable
#   bash price.sh units <settings>                  the home kit's tests and the maker's own tests, from this home
#   bash price.sh run   <settings> <DAY> [publish]  PRICE of DAY. Default: into a new run folder (OUT/price_<DAY>_<stamp>/days).
#                                                   publish: straight into LAB_DAYS, as the nightly does (the maker refuses a PRICE that exists)
#   bash price.sh same  <settings> <run folder>     the run's PRICE against LAB_DAYS: every file by sha16 (index.json by its keys,
#                                                   built_utc left out); BASELINE.tsv in the run folder
# Exit: 0 done; 2 refused before any output; 3 a step or a check failed.
set -uo pipefail
HOME_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
VERSION=V1.1; TOOL=price
TR=$HOME_DIR/tree; MK=$TR/team/LAYERS/scripts/price_v1; X=$TR/team/PRICES/code/e_px2; L3=$TR/team/LAB3/code
GUARD=$TR/team/BED/seats/TREE/scripts/meaning/guard_rss_v2.py; RELIEF=$TR/team/BED/seats/EDGE2/scripts/relief_run_v1.py
KEYS=" PYTHON LAB_DAYS TARDIS_ROOT ROSTER_DIR LAB_WD STATE OUT FORBID QUIET RSS_MB RELIEF_GIB "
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
  PY=$S_PYTHON; RSS=${S_RSS_MB:-16000}; RG=${S_RELIEF_GIB:-3.6}
  [[ "$RSS" =~ ^[0-9]+$ ]] || die "RSS_MB must be a whole number of MB"
  [[ "$RG" =~ ^[0-9]+(\.[0-9]+)?$ ]] || die "RELIEF_GIB must be a number of GiB"
}
need(){ local k v; for k in "$@"; do v=S_$k; [ -n "${!v}" ] || die "settings: $k is empty"; done; }
env_setup(){   # $1 = the guard's state folder (the lab's reads book): never inside this home
  unset PYTHONPATH PYTHONHOME PYTHONSTARTUP LAB3_METRICS LAB_ROOT LAB_TEAM LAB_WD
  export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
  export LAB_WD="$S_LAB_WD"
  [ -n "${1:-}" ] && export LAB_TEAM="$1"
  return 0
}
iso_on(){   # every Python process logs each file it opens under FORBID outside this home and the inputs (bin/isolation/sitecustomize.py)
  ISOLOG=$1; : > "$ISOLOG"
  if [ -n "$S_FORBID" ]; then
    export PYTHONPATH="$HOME_DIR/bin/isolation" CTXG_ISOLATE=1 CTXG_FORBID="$S_FORBID" CTXG_ISOLATION_LOG="$ISOLOG"
    export CTXG_ALLOW="$HOME_DIR:$SETTINGS:$S_LAB_DAYS:$S_TARDIS_ROOT:$S_ROSTER_DIR:$S_STATE:$S_OUT"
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
ledger(){ printf '%s\t%s\t%s\t%s\t%s\n' "$(date -u +%FT%TZ)" "$CMD" "$1" "$O" "$2" >> "$S_OUT/PRICE_LEDGER_V1.tsv"; }
say(){ echo "$*" | tee -a "$O/RESULT.txt"; }
start_run(){   # $1 = the run folder (new), $2 = the guard's state folder
  need PYTHON OUT LAB_WD
  [ -x "$PY" ] || die "PYTHON is not executable: $PY"
  case "$S_OUT/" in "$HOME_DIR"/*) die "OUT must be outside this home" ;; esac
  mkdir -p "$S_OUT" || die "OUT not writable: $S_OUT"
  quiet && die "inside the quiet window $S_QUIET UTC"
  O=$1; [ -e "$O" ] && die "run folder exists: $O"; mkdir -p "$O" || die "cannot make $O"
  env_setup "${2:-}"; iso_on "$O/ISOLATION.log"
  ledger START "$TOOL $VERSION"
  trap 'rc=$?; if [ $rc = 0 ]; then ledger RESULT "$(tail -n 1 "$O/RESULT.txt" 2>/dev/null)"; else ledger FAILED "exit $rc"; fi' EXIT
  { echo "$TOOL $VERSION | command $CMD | utc $(date -u +%FT%TZ) | home $HOME_DIR"
    echo "settings $SETTINGS $(s16 "$SETTINGS") | VENDOR.tsv $(s16 "$HOME_DIR/VENDOR.tsv") | price.sh $(s16 "$HOME_DIR/price.sh") | make_price_past_v1 $(s16 "$MK/make_price_past_v1.py")"
    echo "python $PY | $("$PY" -c 'import sys, numpy; print(sys.version.split()[0], "numpy", numpy.__version__)' 2>&1) | LAB_WD $LAB_WD | LAB_TEAM ${LAB_TEAM:-none}"; } > "$O/INPUTS.txt"
}
monday(){ "$PY" -c "import datetime,sys; d=datetime.datetime.strptime(sys.argv[1],'%Y%m%d'); print((d-datetime.timedelta(days=d.weekday())).strftime('%Y%m%d'))" "$1"; }

cmd_check(){
  need PYTHON LAB_DAYS TARDIS_ROOT ROSTER_DIR LAB_WD STATE OUT; local bad=0 k v
  [ -x "$PY" ] && echo "PYTHON $("$PY" -c 'import sys, numpy; print(sys.version.split()[0], "numpy", numpy.__version__)' 2>&1)" || { echo "PYTHON NOT USABLE: $PY"; bad=1; }
  for k in LAB_DAYS ROSTER_DIR LAB_WD; do v=S_$k; [ -d "${!v}" ] && echo "$k ok ${!v}" || { echo "$k MISSING ${!v}"; bad=1; }; done
  [ -d "$S_TARDIS_ROOT/binance-futures" ] && echo "TARDIS_ROOT ok $S_TARDIS_ROOT" || { echo "TARDIS_ROOT has no binance-futures/: $S_TARDIS_ROOT"; bad=1; }
  for k in STATE OUT; do v=S_$k; case "${!v}/" in "$HOME_DIR"/*) echo "$k INSIDE THIS HOME: refused"; bad=1 ;; esac; mkdir -p "${!v}" 2>/dev/null && [ -w "${!v}" ] && echo "$k ok ${!v}" || { echo "$k NOT WRITABLE ${!v}"; bad=1; }; done
  [ -z "$S_FORBID" ] && echo "FORBID empty: runs will not prove isolation" || echo "FORBID $S_FORBID"
  echo "RSS_MB $RSS | RELIEF_GIB $RG"
  env_setup
  "$PY" -B "$HOME_DIR/bin/home_v1.py" check | tail -n 2 || bad=1
  "$PY" -B "$HOME_DIR/bin/path_scan_v1.py" | tail -n 1 || bad=1
  [ $bad = 0 ] && echo "CHECK OK" || { echo "CHECK FAILED"; return 3; }
}

cmd_units(){
  local u rc=0 r
  O=$S_OUT/price_units_$(stamp)
  start_run "$O" "$O/state/LAB"; u=$O/units; mkdir -p "$u" "$O/state/LAB/reads"
  say "UNITS $TOOL $VERSION from $HOME_DIR"
  "$PY" -B "$HOME_DIR/bin/home_v1.py" check > "$u/home.log" 2>&1; r=$?; say "home fingerprints rc $r | $(tail -n 1 "$u/home.log")"; [ $r = 0 ] || rc=3
  "$PY" -B "$HOME_DIR/bin/path_scan_v1.py" > "$u/paths.log" 2>&1; r=$?; say "machine-path scan rc $r | $(tail -n 1 "$u/paths.log")"; [ $r = 0 ] || rc=3
  "$PY" -B "$HOME_DIR/tests/test_home_kit_v1.py" "$u/t_kit" > "$u/t_kit.log" 2>&1; r=$?; say "home kit tests rc $r | $(tail -n 1 "$u/t_kit.log")"; [ $r = 0 ] || rc=3
  "$PY" -B "$HOME_DIR/tests/test_compare_parts_v1.py" "$u/t_cmp_own" > "$u/t_cmp_own.log" 2>&1; r=$?; say "compare_parts tests rc $r | $(tail -n 1 "$u/t_cmp_own.log")"; [ $r = 0 ] || rc=3
  mkdir -p "$u/t_maker"
  "$PY" -B "$MK/test_make_price_past_v1.py" "$MK" "$X" "$L3" "$L3" "$u/t_maker" > "$u/t_maker.log" 2>&1; r=$?; say "make_price_past_v1 tests rc $r | $(tail -n 1 "$u/t_maker.log")"; [ $r = 0 ] || rc=3
  iso_result | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || rc=3
  say "UNITS $([ $rc = 0 ] && echo PASS || echo FAIL) | $O"
  return $rc
}

cmd_run(){   # run <DAY> [publish]
  local D=$1 mode=${2:-test} root ros rr st
  [[ "$D" =~ ^20[0-9]{6}$ ]] || die "DAY $D: YYYYMMDD"
  [ "$mode" = test ] || [ "$mode" = publish ] || die "mode: publish or nothing"
  need LAB_DAYS TARDIS_ROOT ROSTER_DIR LAB_WD STATE
  [ -d "$S_TARDIS_ROOT/binance-futures" ] || die "inputs: $S_TARDIS_ROOT has no binance-futures/"
  ros=$S_ROSTER_DIR/ROSTER_$(monday "$D").csv; [ -f "$ros" ] || die "inputs: the roster of the week of $D is missing: $ros"
  compgen -G "$S_TARDIS_ROOT/binance-futures/trades_*_${D:0:4}-${D:4:2}-${D:6:2}.csv.gz" > /dev/null || die "inputs: no trades file of $D in $S_TARDIS_ROOT/binance-futures"
  case "$S_STATE/" in "$HOME_DIR"/*) die "STATE must be outside this home" ;; esac
  if [ "$mode" = publish ]; then
    [ -e "$S_LAB_DAYS/day=$D/PRICE" ] && die "PRICE of $D exists in $S_LAB_DAYS (the maker never writes a part again)"
    st=$S_STATE/LAB
  fi
  O=$S_OUT/price_${D}_$(stamp)
  [ "$mode" = publish ] || st=$O/state/LAB
  start_run "$O" "$st"
  mkdir -p "$st/reads" "$O/receipts" || die "cannot make the state and receipts folders"
  if [ "$mode" = publish ]; then root=$S_LAB_DAYS; else root=$O/days; mkdir -p "$root" || die "cannot make the run's days"; fi
  echo "day $D | mode $mode | root $root | tardis $S_TARDIS_ROOT | roster $ros $(s16 "$ros") | the guard's book $st/reads" >> "$O/INPUTS.txt"
  printf 'day\t%s\nmode\t%s\nroot\t%s\nroster\t%s\n' "$D" "$mode" "$root" "$ros" > "$O/RUN_ARGS.tsv"
  say "PRICE of $D | mode $mode | root $root | roster $(basename "$ros")"
  ( ulimit -n 4096; "$PY" -B "$GUARD" "$RSS" -- "$PY" -B -W ignore "$RELIEF" --lim "$RG" "$MK/make_price_past_v1.py" "$S_TARDIS_ROOT" "$root" "$O/receipts" "$ros" "$X" "$L3" "$L3" "$D" ) > "$O/1_make.log" 2>&1; rr=$?
  say "make_price_past_v1 rc $rr | $(grep -vE '^coin=' "$O/1_make.log" | grep -E 'PEAK_MB|COMPLETE|INCOMPLETE|REFUSED|STOP|Error' | tail -n 2 | tr '\n' ' ' | cut -c1-240)"
  [ -f "$root/day=$D/PRICE/index.json" ] || { [ $rr = 0 ] && rr=3; say "PRICE not written"; }
  iso_result | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || rr=3
  say "RUN $([ $rr = 0 ] && echo DONE || echo FAILED) | $root/day=$D/PRICE | $O"
  return $rr
}

cmd_same(){   # same <run folder>
  local run=$1 D root r
  [ -f "$run/RUN_ARGS.tsv" ] || die "no RUN_ARGS.tsv in $run"
  D=$(awk -F'\t' '$1=="day"{print $2}' "$run/RUN_ARGS.tsv"); root=$(awk -F'\t' '$1=="root"{print $2}' "$run/RUN_ARGS.tsv")
  [ "$root" = "$S_LAB_DAYS" ] && die "the run published into LAB_DAYS: nothing to compare"
  [ -e "$run/BASELINE.tsv" ] && die "$run/BASELINE.tsv exists"
  env_setup
  "$PY" -B "$HOME_DIR/bin/compare_parts_v1.py" "$S_LAB_DAYS/day=$D" "$root/day=$D" PRICE "$run/BASELINE.tsv" > "$run/SAME_files.log" 2>&1; r=$?
  echo "files (sha16; index.json by keys, built_utc left out) rc $r | $(tail -n 1 "$run/SAME_files.log")"
  echo "$([ $r = 0 ] && echo SAME || echo DIFFERS): PRICE of $D rebuilt in $root against $S_LAB_DAYS | BASELINE $run/BASELINE.tsv"
  [ $r = 0 ] || return 3
}

CMD=${1:-}; [ $# -ge 2 ] || { sed -n 2,17p "$0"; exit 2; }
load_settings "$2"; shift 2
case "$CMD" in
  check) cmd_check ;;
  units) cmd_units ;;
  run) [ $# -ge 1 ] && [ $# -le 2 ] || die "run <settings> <DAY> [publish]"; cmd_run "$@" ;;
  same) [ $# = 1 ] || die "same <settings> <run folder>"; cmd_same "$1" ;;
  *) sed -n 2,17p "$0"; exit 2 ;;
esac
