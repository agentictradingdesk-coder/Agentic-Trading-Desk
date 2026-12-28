#!/bin/bash
# x1_chains.sh (Metric_Production / x1_chains V1.0, LAYERS 30 Oct 2026): THE ADD-ON (X1) PRODUCERS of a built day: BOOKX, COST, VOLX (chain
# COMBO3), POSX (chain POSX1), FLOWX, LIQX, RETX: part X1.<G> of each, written by addon_day_v3 (LAYERS) with the producers' own files
# (EDGE1, PB3, PB5: copied exactly), the PRODUCERS readers and lab3, each chain carrying its state day to day in WORK/X1_<chain>.
# Runs only from this home (tree/: exact copies; LAYERS' chains_v10 and addon_day_v3 take every machine value from the settings,
# PATCHES_V1.json). ; 13:49 Berlin: one tool, a producer
# subfolder each (producers/<G>).
#   bash x1_chains.sh check  <settings>                       settings, fingerprints, machine-path scan, the pythons
#   bash x1_chains.sh units  <settings>                       the home kit's tests, addon_day_v3's and flowx_accept's own tests (its fixture:
#                                                             WORK's real 12 Mar RAWCHECK, read only), same_parts, the jobs it files (dry)
#   bash x1_chains.sh run    <settings> <D> [chains]          the chains of day D here, without the runner, with the commands its jobs run
#                                                             (chains: COMBO3,LIQX,RETX,POSX1,FLOWX; PAR a-stage parts at once)
#   bash x1_chains.sh file   <settings> <chains_v10 args..>   the nightly way: the tool's chains_v10 (plan, launch, file_a, file_b) files the
#                                                             runner jobs; every job sources this home's x1_env.sh and runs this home's code
#   bash x1_chains.sh same   <settings> <D> <reference lab_days>   X1.* of D in LAB_DAYS against the reference, file by file -> BASELINE.tsv
#   bash x1_chains.sh submit <settings> <claim> <D> [chains]  the run as one runner job (QUEUE: the settings' RUNNER and the first POOL lane)
#   bash x1_chains.sh partday <settings> <D> <HH> [chains]  (opt-in) run on a PART DAY: D may be today; LAB_DAYS, WORK (the chains' carry:
#                                                             give it a copy of D-1's), RECEIPTS, R6, PACKS must not be the nightly's
#                                                             (settings/SETTINGS_MAC_MINI.env); day=D a real folder holding PART_DAY.json
#                                                             {day: D, cut_hour: HH}; TARDIS should be the part day's feed root. Never the nightly.
# Exit: 0 done; 2 refused before any output; 3 a step or a check failed.
set -uo pipefail
HOME_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
VERSION=V1.0; TOOL=x1_chains; PARTH=; PARTJ=; PART_KEYS="LAB_DAYS WORK RECEIPTS R6 PACKS"
die(){ echo "REFUSED: $*" >&2; exit 2; }
stamp(){ date -u +%Y%m%dT%H%M%SZ; }
s16(){ shasum -a 256 "$1" 2>/dev/null | cut -c1-16 || sha256sum "$1" | cut -c1-16; }
load(){ X1T_ISOLOG=${1:-/dev/null}; . "$HOME_DIR/bin/x1_env.sh" "$SETF"; [ "$X1E_OK" = 1 ] || die "settings refused: $SETF"; PAR=${S_PAR:-3}; [[ "$PAR" =~ ^[1-9]$ ]] || die "PAR must be 1..9"; }
iso_result(){
  if [ -z "$S_FORBID" ]; then echo "ISOLATION NOT CHECKED (FORBID is empty in the settings)"; return 0; fi
  if [ -s "$X1T_ISOLOG" ]; then echo "ISOLATION FAILED: $(cut -f4 "$X1T_ISOLOG" | sort -u | wc -l | tr -d ' ') files opened under $S_FORBID outside this home and its inputs, first: $(cut -f4 "$X1T_ISOLOG" | sort -u | head -n 5 | tr '\n' ' ')"; return 3; fi
  echo "ISOLATION OK: no Python step opened a file under $S_FORBID outside this home and its named inputs"; return 0
}
quiet(){
  [ -n "$S_QUIET" ] || return 1
  local h a b; h=$((10#$(date -u +%H%M))); a=$((10#${S_QUIET%-*})); b=$((10#${S_QUIET#*-}))
  if [ $a -gt $b ]; then [ $h -ge $a ] || [ $h -lt $b ]; else [ $h -ge $a ] && [ $h -lt $b ]; fi
}
say(){ echo "$*" | tee -a "$O/RESULT.txt"; }
ledger(){ printf '%s\t%s\t%s\t%s\t%s\n' "$(date -u +%FT%TZ)" "$CMD" "$1" "$O" "$2" >> "$S_OUT/X1_LEDGER_V1.tsv"; }
start_run(){   # $1 = the run folder (new)
  load /dev/null
  [ -n "$S_OUT" ] || die "settings: OUT is empty"; case "$S_OUT/" in "$HOME_DIR"/*) die "OUT must be outside this home" ;; esac
  mkdir -p "$S_OUT" || die "OUT not writable: $S_OUT"; quiet && die "inside the quiet window $S_QUIET UTC"
  O=$1; [ -e "$O" ] && die "run folder exists: $O"; mkdir -p "$O" || die "cannot make $O"
  load "$O/ISOLATION.log"; : > "$O/ISOLATION.log"
  ledger START "$TOOL $VERSION"
  trap 'rc=$?; if [ $rc = 0 ]; then ledger RESULT "$(tail -n 1 "$O/RESULT.txt" 2>/dev/null)"; else ledger FAILED "exit $rc"; fi' EXIT
  { echo "$TOOL $VERSION | command $CMD | utc $(date -u +%FT%TZ) | home $HOME_DIR"
    echo "settings $X1T_SETTINGS $(s16 "$X1T_SETTINGS") | VENDOR.tsv $(s16 "$HOME_DIR/VENDOR.tsv") | x1_chains.sh $(s16 "$HOME_DIR/x1_chains.sh") | par $PAR"
    echo "python $PY | $("$PY" -c 'import sys, numpy, pyarrow; print(sys.version.split()[0], "numpy", numpy.__version__, "pyarrow", pyarrow.__version__)' 2>&1) | main $PYM"; } > "$O/INPUTS.txt"
}
nightly_value(){   # V_PART: the nightly's own value of a settings key (this home's settings/SETTINGS_MAC_MINI.env), resolved; empty when none
  local v; v=$(grep -E "^$1=" "$HOME_DIR/settings/SETTINGS_MAC_MINI.env" 2>/dev/null | head -n 1 | cut -d= -f2-); [ -n "$v" ] && { (cd "$v" 2>/dev/null && pwd -P) || echo "$v"; }
}
part_check(){   # V_PART: $1 = D, $2 = HH. The part day's own roots (PART_KEYS) never the nightly's; LAB_DAYS/day=D a real folder marked PART_DAY.json of D and HH
  local D=$1 H=$2 k v n m cut dd
  [[ "$D" =~ ^20[0-9]{6}$ ]] && [ "$D" -ge 20260720 ] && [ "$D" -le "$(date -u +%Y%m%d)" ] || die "day $D: 20260720 .. today (UTC) in part-day mode"
  [[ "$H" =~ ^[0-9]{2}$ ]] && [ $((10#$H)) -ge 1 ] && [ $((10#$H)) -le 23 ] || die "HH $H: 01..23 (the hours 00..HH-1 of D)"
  cut=$("$PY" -c 'import calendar,sys,time; print(calendar.timegm(time.strptime(sys.argv[1],"%Y%m%d")) + 3600*int(sys.argv[2]))' "$D" "$H") || die "cut time"
  [ "$cut" -le "$(date -u +%s)" ] || die "the cut $D ${H}:00Z is in the future"
  for k in $PART_KEYS; do v=S_$k; [ -n "${!v}" ] || continue
    n=$( (cd "${!v}" 2>/dev/null && pwd -P) || echo "${!v}"); m=$(nightly_value $k)
    [ -n "$m" ] && [ "$n" = "$m" ] && die "part-day mode: $k is the nightly's own root ($m): give the part day its own"; done
  dd=$S_LAB_DAYS/day=$D
  [ -d "$dd" ] || die "no day=$D in LAB_DAYS $S_LAB_DAYS"
  [ -L "$dd" ] && die "day=$D in LAB_DAYS is a link ($(readlink "$dd")): a part day is a real folder of its own"
  m=$(nightly_value LAB_DAYS); [ -n "$m" ] && case "$(cd "$dd" && pwd -P)/" in "$m"/*) die "day=$D resolves into the nightly's LAB_DAYS $m" ;; esac
  [ -f "$dd/PART_DAY.json" ] || die "day=$D has no PART_DAY.json: part-day mode writes only into a day marked as a part day (a built day never is)"
  "$PY" -c 'import json,sys; j=json.load(open(sys.argv[1])); sys.exit(0 if str(j.get("day"))==sys.argv[2] and int(j.get("cut_hour",-1))==int(sys.argv[3]) else 1)' "$dd/PART_DAY.json" "$D" "$H" \
    || die "day=$D/PART_DAY.json does not say day $D, cut_hour $((10#$H))"
  PARTH=$H; PARTJ="PART DAY $D: cut ${H}:00Z (hours 00..$(printf %02d $((10#$H - 1))) of D), PART_DAY.json $(s16 "$dd/PART_DAY.json")"
}
day_ok(){ local y; y=$(date -u -v-1d +%Y%m%d 2>/dev/null || date -u -d yesterday +%Y%m%d); [[ "$1" =~ ^20[0-9]{6}$ ]] && [ "$1" -ge 20260720 ] && [ "$1" -le "$y" ]; }

cmd_check(){
  load /dev/null; local bad=0 k v
  [ -x "$PY" ] && echo "PYTHON $("$PY" -c 'import sys, numpy, pyarrow; print(sys.version.split()[0], "numpy", numpy.__version__, "pyarrow", pyarrow.__version__)' 2>&1)" || { echo "PYTHON NOT USABLE: $PY"; bad=1; }
  [ -x "$PYM" ] && echo "PYTHON_MAIN $("$PYM" -c 'import sys; print(sys.version.split()[0])')" || { echo "PYTHON_MAIN NOT USABLE: $PYM"; bad=1; }
  for k in LAB_DAYS WORK RUNNER TARDIS TARDIS_UNION R6 ROSTERS; do v=S_$k; [ -d "${!v}" ] && echo "$k ok ${!v}" || { echo "$k MISSING ${!v}"; bad=1; }; done
  for k in RECEIPTS OUT PACKS; do v=S_$k; mkdir -p "${!v}" 2>/dev/null && [ -w "${!v}" ] && echo "$k ok ${!v}" || { echo "$k NOT WRITABLE ${!v}"; bad=1; }; done
  echo "POOL $S_POOL | FORBID ${S_FORBID:-EMPTY: runs will not prove isolation}"
  unset PYTHONPATH CTXG_ISOLATE
  "$PY" -B "$HOME_DIR/bin/home_v1.py" check | tail -n 2 || bad=1
  "$PY" -B "$HOME_DIR/bin/path_scan_v1.py" | tail -n 1 || bad=1
  [ $bad = 0 ] && echo "CHECK OK" || { echo "CHECK FAILED"; return 3; }
}

cmd_units(){
  local u rc=0 r
  load /dev/null; start_run "$S_OUT/x1_units_$(stamp)"; u=$O/units; mkdir -p "$u"
  say "UNITS $TOOL $VERSION from $HOME_DIR"
  "$PY" -B "$HOME_DIR/bin/home_v1.py" check > "$u/home.log" 2>&1; r=$?; say "home fingerprints rc $r | $(tail -n 1 "$u/home.log")"; [ $r = 0 ] || rc=3
  "$PY" -B "$HOME_DIR/bin/path_scan_v1.py" > "$u/paths.log" 2>&1; r=$?; say "machine-path scan rc $r | $(tail -n 1 "$u/paths.log")"; [ $r = 0 ] || rc=3
  "$PY" -B "$HOME_DIR/tests/test_home_kit_v1.py" "$u/t_kit" > "$u/t_kit.log" 2>&1; r=$?; say "home kit tests rc $r | $(tail -n 1 "$u/t_kit.log")"; [ $r = 0 ] || rc=3
  ( cd "$X1T_TREE/team/LAYERS/scripts/producers_v6" && "$PY" -B test_addon_day_v3.py ) > "$u/t_addon_day.log" 2>&1; r=$?; say "addon_day_v3 tests rc $r | $(tail -n 1 "$u/t_addon_day.log")"; [ $r = 0 ] || rc=3
  fx="$S_WORK/X1_FLOWX/_failed/20260312/FLOWX/RAWCHECK_X1_20260312_FLOWX.tsv"   # the test's fixture: the REAL refused 12 Mar RAWCHECK, read only
  if ! { [ -f "$fx" ] && [ "$(s16 "$fx")" = 1e1216172bd0dc47 ]; }; then   # V1.0.6: the refused file left with the 17 Nov _failed cleanup;
    fx="$HOME_DIR/tests/fixtures/RAWCHECK_X1_20260312_FLOWX_day.tsv"        # the same day's RAWCHECK from WORK/X1_FLOWX/day=20260312, kept in this home
    [ "$(s16 "$fx" 2>/dev/null)" = 08233484ac90a944 ] || fx=/nonexistent
  fi
  if [ -f "$fx" ]; then
    ( cd "$X1T_TREE/team/LAYERS/scripts/flowx_v1" && "$PY" -B test_flowx_accept_v1.py "$fx" ) > "$u/t_flowx.log" 2>&1; r=$?; say "flowx_accept tests rc $r | $(tail -n 1 "$u/t_flowx.log")"; [ $r = 0 ] || rc=3
  else
    say "flowx_accept tests NOT RUN: neither the real 12 Mar RAWCHECK (sha16 1e1216172bd0dc47, WORK/X1_FLOWX/_failed/20260312/FLOWX) nor tests/fixtures/RAWCHECK_X1_20260312_FLOWX_day.tsv (08233484ac90a944)"; rc=3
  fi
  "$PY" -B "$HOME_DIR/bin/same_parts_v1.py" --selftest > "$u/t_same.log" 2>&1; r=$?; say "same_parts tests rc $r | $(tail -n 1 "$u/t_same.log")"; [ $r = 0 ] || rc=3
  "$PY" -B "$HOME_DIR/tests/test_x1_partday_v1.py" "$u/t_part" > "$u/t_part.log" 2>&1; r=$?; say "partday tests rc $r | $(tail -n 1 "$u/t_part.log")"; [ $r = 0 ] || rc=3
  "$PYM" -B "$HOME_DIR/bin/dryfile_check_v1.py" "$u/runner" > "$u/t_dryfile.log" 2>&1; r=$?; say "the jobs it files (dry) rc $r | $(tail -n 1 "$u/t_dryfile.log")"; [ $r = 0 ] || rc=3
  say "left out: test_chains_v10.py (its C4 compares the dev copy with chains_v8 line by line and must disagree with this home's documented path patches; its other checks are in dryfile_check_v1)"
  iso_result | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || rc=3
  say "UNITS $([ $rc = 0 ] && echo PASS || echo FAIL) | $O"
  return $rc
}

cmd_run(){   # run <D> [chains]
  local D=$1 chains=${2:-COMBO3,LIQX,RETX,POSX1,FLOWX} rr
  [ -n "$PARTH" ] || day_ok "$D" || die "day $D: 20260720 .. the day before today (UTC)"
  load /dev/null; [ -d "$S_LAB_DAYS/day=$D" ] || die "no day=$D in LAB_DAYS $S_LAB_DAYS"
  start_run "$S_OUT/x1_${D}_${PARTH:+H${PARTH}_}$(stamp)"
  echo "day $D | chains $chains | LAB_DAYS $S_LAB_DAYS | WORK $S_WORK | TARDIS $S_TARDIS" >> "$O/INPUTS.txt"
  [ -z "$PARTH" ] || { echo "$PARTJ" >> "$O/INPUTS.txt"; say "$PARTJ"; }
  say "X1 $D | chains $chains | par $PAR"
  "$PYM" -B "$HOME_DIR/bin/x1_run_v1.py" "$D" "$chains" "$O" "$PAR" "$S_TARDIS" > "$O/run.log" 2>&1; rr=$?
  iso_result | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || rr=3
  say "RUN $([ $rr = 0 ] && echo DONE || echo FAILED) | $O"
  return $rr
}

cmd_file(){   # file <chains_v10 args..>: the nightly way (runner jobs)
  load /dev/null; unset PYTHONPATH CTXG_ISOLATE
  exec "$PYM" -B "$X1T_TREE/team/LAYERS/scripts/producers_v6/chains_v10.py" "$@"
}

cmd_same(){   # same <D> <reference lab_days>
  local D=$1 ref=$2 r
  [ -d "$ref/day=$D" ] || die "no day=$D in the reference $ref"
  load /dev/null; start_run "$S_OUT/x1_same_${D}_$(stamp)"
  "$PY" -B "$HOME_DIR/bin/same_parts_v1.py" "$S_LAB_DAYS/day=$D" "$ref/day=$D" 'X1.BOOKX,X1.COST,X1.VOLX,X1.POSX,X1.FLOWX,X1.LIQX,X1.RETX' "$O/BASELINE.tsv" > "$O/same.log" 2>&1; r=$?
  say "$(tail -n 1 "$O/same.log")"; say "SAME $([ $r = 0 ] && echo PASS || echo FAIL) | $O/BASELINE.tsv"
  return $r
}

cmd_submit(){   # submit <claim> <D> [chains]
  load /dev/null; local claim=$1 D=$2 chains=${3:-COMBO3,LIQX,RETX,POSX1,FLOWX} lane n mins=55
  [[ "$claim" =~ ^[0-9]{6,12}$ ]] || die "submit <settings> <claim> <D> [chains]: claim the job number first (tools/job_alloc.py claim <lane>)"
  day_ok "$D" || die "day $D: 20260720 .. the day before today (UTC)"
  lane=${S_POOL%%,*}; [ -d "$S_RUNNER/$lane/IN" ] || die "no lane $S_RUNNER/$lane/IN"
  [ -n "$S_MAX_JOB_MIN" ] && [ "$mins" -gt "$S_MAX_JOB_MIN" ] && die "this job would declare $mins minutes, over MAX_JOB_MIN $S_MAX_JOB_MIN"
  n=${claim}_judge_x1_chains_run_$D; [ -e "$S_RUNNER/$lane/IN/$n.job.sh" ] && die "job exists"
  printf '# JOB %s -- x1_chains %s run %s %s (from its home %s)\n# QUEUE %s (declared minutes: %d)\n# WRITES_MB: 3000\n# MEM_MB: %d\n# CORES: %d\nset -u\nbash %q run %q %q %q\n' \
    "$n" "$VERSION" "$D" "$chains" "$HOME_DIR" "$lane" "$mins" "$((15000 * PAR))" "$PAR" "$HOME_DIR/x1_chains.sh" "$X1T_SETTINGS" "$D" "$chains" > "$S_RUNNER/$lane/.$n.tmp"
  mv -n "$S_RUNNER/$lane/.$n.tmp" "$S_RUNNER/$lane/IN/$n.job.sh" && echo "queued $S_RUNNER/$lane/IN/$n.job.sh"
}

CMD=${1:-}; [ $# -ge 2 ] || { sed -n 2,21p "$0"; exit 2; }
SETF=$2; shift 2
case "$CMD" in
  check) cmd_check ;;
  units) cmd_units ;;
  run) [ $# -ge 1 ] && [ $# -le 2 ] || die "run <settings> <D> [chains]"; cmd_run "$@" ;;
  file) [ $# -ge 1 ] || die "file <settings> <chains_v10 args..>"; cmd_file "$@" ;;
  same) [ $# = 2 ] || die "same <settings> <D> <reference lab_days>"; cmd_same "$@" ;;
  submit) [ $# -ge 2 ] && [ $# -le 3 ] || die "submit <settings> <claim> <D> [chains]"; cmd_submit "$@" ;;
  partday) [ $# -ge 2 ] && [ $# -le 3 ] || die "partday <settings> <D> <HH> [chains]"; load /dev/null; part_check "$1" "$2"; cmd_run "$1" "${3:-COMBO3,LIQX,RETX,POSX1,FLOWX}" ;;
  *) sed -n 2,21p "$0"; exit 2 ;;
esac
