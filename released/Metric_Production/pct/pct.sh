#!/bin/bash
# pct.sh (Metric_Production / pct, LAYERS 31 Oct 2026; the version: the RELEASE json's name; Y3 out: the engine's fires and Y3 dropped):
# THE PERCENT TABLES AND BANDS of one built day: producers PCT (part PCT: tables PCT24 of the 32 B groups' readings and PCTX of the six ruled X1 parts) and BAND (parts BAND.BASE.<G> and BAND.X1.<G>). The same
# code and arguments as the nightly PCT stage and write (file_pct_v6 jobs): pct_day_v3 (V1.1: pct_day_v2 + --prods) / pct_maker_v2 (team/LAYERS/scripts/pct_v2),
# band_maker and pct_inputs (team/PCTMAKER), lab3, the B rules of prod_FIFTHS_v11, EDGE2's levels code, each under TREE's RSS guard.
# Runs only from this home: every script it calls is a copy inside it (tree/); this machine's paths come from one settings file.
# (a: 13:49 Berlin).
#   bash pct.sh check  <settings>                        settings, fingerprints, machine-path scan, the python
#   bash pct.sh units  <settings>                        the home kit's and the PCT code's own tests (on pct_day_v3, the night's code), from this home
#   bash pct.sh run    <settings> <D> [stage|write|both]  stage: PCT24 rows of the 32 B groups of D into PCT_STAGE/<D> (PAR at once);
#                                                        write: PCT and every BAND of D into LAB_DAYS/day=<D> (the six ruled X1 parts and the
#                                                        stage must be there); both (default): stage then write
#   bash pct.sh same   <settings> <D> <reference lab_days>  PCT and BAND.* of D in LAB_DAYS against the reference, file by file (data files
#                                                        by sha16, index.json by every key but built_utc and code_sha16; an input entry
#                                                        naming a part of D rebuilt here follows that part's new index) -> BASELINE.tsv
#   bash pct.sh submit <settings> <claim> <D>           the run as a runner job (QUEUE), named by its allocator claim number
#   bash pct.sh partday <settings> <D> <HH> [stage|write|both]   (opt-in) run on a PART DAY: D may be today; LAB_DAYS and PCT_STAGE
#                                                        must not be the nightly's (settings/SETTINGS_MAC_MINI.env), day=D a real folder
#                                                        holding PART_DAY.json {day: D, cut_hour: HH}. The nightly never calls it.
# Exit: 0 done; 2 refused before any output; 3 a step or a check failed.
set -uo pipefail
HOME_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
VERSION=; TOOL=pct; RELN=PCT; PARTH=; PARTJ=; PART_KEYS="LAB_DAYS PCT_STAGE"   # VERSION is set by release_of from the RELEASE json's name, never typed here
KEYS=" PYTHON LAB_DAYS PCT_STAGE OUT TMP FORBID READ_ROOTS QUIET PAR MEM_MB PCT24_ROOT PCTX_ROOT LAB3_ROOT L0B_ROOT QUEUE MAX_JOB_MIN "
EXPECT=BOOKX,COST,LIQX,POSX,RETX,VOLX
BGROUPS="D1 C1 A6 D4 COIN_C3 COIN_C2 C2 C4 C5 A1 A2 C3 C6 C7 B1 COIN_C1B COIN_C1 D3 E1 C8 C9 C10 C11 C12 A4 A5 A7 B2 B3 D2 E2 E3"   # file_pct_v6: the heaviest first; V1.1: Y3 out
PRODS=$(echo $BGROUPS | tr ' ' ,)   # V1.1: pct_day_v3 --prods: PCT24 of these groups only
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
  PY=$S_PYTHON; PAR=${S_PAR:-6}; MEM=${S_MEM_MB:-16000}
  [[ "$PAR" =~ ^[1-9]$ ]] || die "PAR must be 1..9"; [[ "$MEM" =~ ^[0-9]{3,6}$ ]] || die "MEM_MB must be a number"
}
release_of(){   # the one version source (register G1; the same text in every LAYERS home, RELN set beside TOOL): the one
  # RELEASE_<RELN>_V<x>_<y>.json at this home's top (the kit keeps one there), whose "name" is <RELN>_V<x>_<y>, is version V<x>.<y>
  local f n=0 r=
  for f in "$HOME_DIR"/RELEASE_${RELN}_V*.json; do [ -f "$f" ] && { n=$((n+1)); r=$f; }; done
  [ $n = 1 ] || die "$n RELEASE_${RELN}_V<x>_<y>.json files at the top of $HOME_DIR: exactly one names this edition's version"
  [[ "$(basename "$r")" =~ ^RELEASE_${RELN}_V([0-9]+)_([0-9]+)\.json$ ]] || die "not a RELEASE_${RELN}_V<x>_<y>.json name: $r"
  grep -q "\"name\": \"${RELN}_V${BASH_REMATCH[1]}_${BASH_REMATCH[2]}\"" "$r" || die "$(basename "$r"): its \"name\" is not ${RELN}_V${BASH_REMATCH[1]}_${BASH_REMATCH[2]}"
  VERSION=V${BASH_REMATCH[1]}.${BASH_REMATCH[2]}; RELEASE=$(basename "$r"); RELEASE_S16=$(s16 "$r")
}
need(){ local k v; for k in "$@"; do v=S_$k; [ -n "${!v}" ] || die "settings: $k is empty"; done; }
env_setup(){   # the nightly job's environment, with this home's copies and the settings' paths; nothing that points into another tree
  unset PYTHONPATH PYTHONHOME PYTHONSTARTUP LAB3_DIR FIFTHS_NONE FIFTHS_NO FIFTHS_NONEVAL
  T=$HOME_DIR/tree/team; H=$T/PCTMAKER/code; V=$T/LAYERS/scripts/pct_v2; GUARD=$T/BED/seats/TREE/scripts/meaning/guard_rss_v2.py
  export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 POLARS_MAX_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PCT_HOME=$H
  export LAB3_PCT_ROOT="$S_PCT24_ROOT" LAB3_PCTX_ROOT="$S_PCTX_ROOT" LAB3_ROOT="$S_LAB3_ROOT" PCTT_L0B_ROOTS="$S_L0B_ROOT"
  [ -n "$S_TMP" ] && { mkdir -p "$S_TMP" && export TMPDIR="$S_TMP"; }
  CODEPATH=$T/LAB3/code:$T/BED/seats/EDGE1/proposals/pctx:$T/BED/seats/EDGE1/proposals/pct:$T/LAB3/code/lab:$HOME_DIR/tree/testbed/value_audit/code
  export PYTHONPATH=$CODEPATH
}
iso_on(){   # every Python process logs each file it opens under FORBID outside this home and the named inputs (bin/isolation)
  ISOLOG=$1; : > "$ISOLOG"
  if [ -n "$S_FORBID" ]; then
    export PYTHONPATH="$HOME_DIR/bin/isolation:$CODEPATH" CTXG_ISOLATE=1 CTXG_FORBID="$S_FORBID" CTXG_ISOLATION_LOG="$ISOLOG"
    export CTXG_ALLOW="$HOME_DIR:$SETTINGS:$S_LAB_DAYS:$S_PCT_STAGE:$S_OUT:${S_TMP:-}:${S_READ_ROOTS:-}:$S_PCT24_ROOT:$S_PCTX_ROOT:$S_LAB3_ROOT:$S_L0B_ROOT"
  fi
}
iso_result(){
  if [ -z "$S_FORBID" ]; then echo "ISOLATION NOT CHECKED (FORBID is empty in the settings)"; return 0; fi
  if [ -s "$ISOLOG" ]; then echo "ISOLATION FAILED: $(cut -f4 "$ISOLOG" | sort -u | wc -l | tr -d ' ') files opened under $S_FORBID outside this home and its inputs, first: $(cut -f4 "$ISOLOG" | sort -u | head -n 5 | tr '\n' ' ')"; return 3; fi
  echo "ISOLATION OK: no Python step opened a file under $S_FORBID outside this home and its named inputs"; return 0
}
quiet(){
  [ -n "$S_QUIET" ] || return 1
  local h a b; h=$((10#$(date -u +%H%M))); a=$((10#${S_QUIET%-*})); b=$((10#${S_QUIET#*-}))
  if [ $a -gt $b ]; then [ $h -ge $a ] || [ $h -lt $b ]; else [ $h -ge $a ] && [ $h -lt $b ]; fi
}
ledger(){ printf '%s\t%s\t%s\t%s\t%s\n' "$(date -u +%FT%TZ)" "$CMD" "$1" "$O" "$2" >> "$S_OUT/PCT_LEDGER_V1.tsv"; }
say(){ echo "$*" | tee -a "$O/RESULT.txt"; }
start_run(){
  need PYTHON OUT
  [ -x "$PY" ] || die "PYTHON is not executable: $PY"
  case "$S_OUT/" in "$HOME_DIR"/*) die "OUT must be outside this home" ;; esac
  mkdir -p "$S_OUT" || die "OUT not writable: $S_OUT"
  quiet && die "inside the quiet window $S_QUIET UTC"
  O=$1; mkdir "$O" 2>/dev/null || die "run folder exists or cannot be made: $O"   # a plain mkdir: fails when it is there (never shared)
  env_setup; iso_on "$O/ISOLATION.log"
  ledger START "$TOOL $VERSION $RELEASE $RELEASE_S16"
  trap 'rc=$?; if [ $rc = 0 ]; then ledger RESULT "$(tail -n 1 "$O/RESULT.txt" 2>/dev/null)"; else ledger FAILED "exit $rc"; fi' EXIT
  { echo "$TOOL $VERSION ($RELEASE $RELEASE_S16) | command $CMD | utc $(date -u +%FT%TZ) | home $HOME_DIR"
    echo "settings $SETTINGS $(s16 "$SETTINGS") | VENDOR.tsv $(s16 "$HOME_DIR/VENDOR.tsv") | pct.sh $(s16 "$HOME_DIR/pct.sh") | par $PAR | mem $MEM MB"
    echo "python $PY | $("$PY" -c 'import sys, numpy, polars, pyarrow; print(sys.version.split()[0], "numpy", numpy.__version__, "polars", polars.__version__, "pyarrow", pyarrow.__version__)' 2>&1)"; } > "$O/INPUTS.txt"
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
day_ok(){   # file_pct_v6's window: 20260720 .. the day before today (UTC)
  local y; y=$(date -u -v-1d +%Y%m%d 2>/dev/null || date -u -d yesterday +%Y%m%d)
  [[ "$1" =~ ^20[0-9]{6}$ ]] && [ "$1" -ge 20260720 ] && [ "$1" -le "$y" ]
}

cmd_check(){
  need PYTHON OUT LAB_DAYS PCT_STAGE; local bad=0 k v
  echo "VERSION $VERSION from $RELEASE $RELEASE_S16"
  [ -x "$PY" ] && echo "PYTHON $("$PY" -c 'import sys, numpy, polars, pyarrow; print(sys.version.split()[0], "numpy", numpy.__version__, "polars", polars.__version__, "pyarrow", pyarrow.__version__)' 2>&1)" || { echo "PYTHON NOT USABLE: $PY"; bad=1; }
  for k in LAB_DAYS PCT_STAGE; do v=S_$k; [ -d "${!v}" ] && echo "$k ok ${!v}" || { echo "$k MISSING ${!v}"; bad=1; }; done
  mkdir -p "$S_OUT" 2>/dev/null && [ -w "$S_OUT" ] && echo "OUT ok $S_OUT" || { echo "OUT NOT WRITABLE $S_OUT"; bad=1; }
  [ -z "$S_FORBID" ] && echo "FORBID empty: runs will not prove isolation" || echo "FORBID $S_FORBID"
  env_setup
  "$PY" -B "$HOME_DIR/bin/home_v1.py" check | tail -n 2 || bad=1
  "$PY" -B "$HOME_DIR/bin/path_scan_v1.py" | tail -n 1 || bad=1
  [ $bad = 0 ] && echo "CHECK OK" || { echo "CHECK FAILED"; return 3; }
}

cmd_units(){
  local u rc=0 r
  start_run "$S_OUT/pct_units_$(stamp)_$$"; u=$O/units; mkdir -p "$u"
  say "UNITS $TOOL $VERSION ($RELEASE $RELEASE_S16) from $HOME_DIR"
  "$PY" -B "$HOME_DIR/bin/home_v1.py" check > "$u/home.log" 2>&1; r=$?; say "home fingerprints rc $r | $(tail -n 1 "$u/home.log")"; [ $r = 0 ] || rc=3
  "$PY" -B "$HOME_DIR/bin/path_scan_v1.py" > "$u/paths.log" 2>&1; r=$?; say "machine-path scan rc $r | $(tail -n 1 "$u/paths.log")"; [ $r = 0 ] || rc=3
  "$PY" -B "$HOME_DIR/tests/test_home_kit_v1.py" "$u/t_kit" > "$u/t_kit.log" 2>&1; r=$?; say "home kit tests rc $r | $(tail -n 1 "$u/t_kit.log")"; [ $r = 0 ] || rc=3
  # P1: the units test the code the night runs (pct_day_v3: bin/stage_one.sh, the write below); pct_day_v2 stays as the copies' reference
  ( cd "$V" && PYTHONPATH="$PYTHONPATH:$T/PCTMAKER/tests" "$PY" -B "$HOME_DIR/tests/test_pct_split_v3.py" ) > "$u/t_split.log" 2>&1; r=$?; say "split-day tests on pct_day_v3 rc $r | $(tail -n 1 "$u/t_split.log")"; [ $r = 0 ] || rc=3
  ( cd "$V" && "$PY" -B "$V/test_pct_day_v3.py" ) > "$u/t_v3.log" 2>&1; r=$?; say "pct_day_v3 tests rc $r | $(tail -n 1 "$u/t_v3.log")"; [ $r = 0 ] || rc=3
  "$PY" -B "$HOME_DIR/tests/test_pct_entry_v1.py" "$u/t_entry" > "$u/t_entry.log" 2>&1; r=$?; say "entry tests rc $r | $(tail -n 1 "$u/t_entry.log")"; [ $r = 0 ] || rc=3
  "$PY" -B "$HOME_DIR/tests/test_pct_partday_v1.py" "$u/t_part" > "$u/t_part.log" 2>&1; r=$?; say "partday tests rc $r | $(tail -n 1 "$u/t_part.log")"; [ $r = 0 ] || rc=3
  "$PY" -B "$HOME_DIR/bin/same_parts_v1.py" --selftest > "$u/t_same.log" 2>&1; r=$?; say "same_parts tests rc $r | $(tail -n 1 "$u/t_same.log")"; [ $r = 0 ] || rc=3
  iso_result | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || rc=3
  say "UNITS $([ $rc = 0 ] && echo PASS || echo FAIL) | $O"
  return $rc
}

cmd_run(){   # run <D> [stage|write|both]
  local D=$1 mode=${2:-both} rc=0 r miss g P
  [ -n "$PARTH" ] || day_ok "$D" || die "day $D: 20260720 .. the day before today (UTC)"
  case "$mode" in stage|write|both) ;; *) die "mode $mode: stage, write or both" ;; esac
  need LAB_DAYS PCT_STAGE; [ -d "$S_LAB_DAYS/day=$D" ] || die "no day=$D in LAB_DAYS $S_LAB_DAYS"
  start_run "$S_OUT/pct_${D}_${PARTH:+H${PARTH}_}${mode}_$(stamp)_$$"
  echo "day $D | mode $mode | LAB_DAYS $S_LAB_DAYS | PCT_STAGE $S_PCT_STAGE" >> "$O/INPUTS.txt"
  [ -z "$PARTH" ] || { echo "$PARTJ" >> "$O/INPUTS.txt"; say "$PARTJ"; }
  say "PCT $D $mode | par $PAR | mem $MEM MB"
  cd "$T/LAB3/code" || { say "no $T/LAB3/code"; return 3; }
  if [ "$mode" != write ]; then
    export PY GUARD MEM V T LD="$S_LAB_DAYS" ST="$S_PCT_STAGE" D O PRODS
    printf '%s\n' $BGROUPS | xargs -P "$PAR" -n 1 /bin/bash "$HOME_DIR/bin/stage_one.sh"
    for g in $BGROUPS; do grep -q "^STAGE $g rc 0$" "$O/stage_$g.log" || { rc=3; say "STAGE $g FAILED: $(tail -n 1 "$O/stage_$g.log" | cut -c1-200)"; }; done
    say "STAGE $D: $(grep -l '^STAGE .* rc 0$' "$O"/stage_*.log 2>/dev/null | wc -l | tr -d ' ') of $(echo $BGROUPS | wc -w | tr -d ' ') groups rc 0"
  fi
  if [ $rc = 0 ] && [ "$mode" != stage ]; then
    miss=""; for g in ${EXPECT//,/ }; do [ -f "$S_LAB_DAYS/day=$D/X1.$g/index.json" ] || miss="$miss X1.$g"; done
    for P in $BGROUPS; do [ -f "$S_PCT_STAGE/$D/PCT24.$P.arrow" ] || miss="$miss stage:$P"; done
    if [ -n "$miss" ]; then say "DAY $D NOT READY:$miss"; rc=4; else
      "$PY" "$GUARD" "$MEM" -- "$PY" -B "$V/pct_day_v3.py" --pct24 --prods="$PRODS" --windows=14,30 --stage="$S_PCT_STAGE" --expect=$EXPECT "$S_LAB_DAYS" "$T/LAB/code/lab" "$D" > "$O/write.log" 2>&1; r=$?
      [ $r = 0 ] || rc=3
      say "WRITE $D rc $r | $(grep -E '^DAY ' "$O/write.log" | tail -n 1 | cut -c1-200)"
      say "DAY $D PCT $([ -f "$S_LAB_DAYS/day=$D/PCT/index.json" ] && echo built || echo MISSING), BAND.X1 $(ls -d "$S_LAB_DAYS/day=$D"/BAND.X1.* 2>/dev/null | grep -vc aside_), BAND.BASE $(ls -d "$S_LAB_DAYS/day=$D"/BAND.BASE.* 2>/dev/null | grep -vc aside_)"
    fi
  fi
  iso_result | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || rc=3
  say "RUN $([ $rc = 0 ] && echo DONE || echo FAILED) | $O"
  return $rc
}

cmd_same(){   # same <D> <reference lab_days>
  local D=$1 ref=$2
  [ -d "$ref/day=$D" ] || die "no day=$D in the reference $ref"; need LAB_DAYS OUT
  start_run "$S_OUT/pct_same_${D}_$(stamp)_$$"
  "$PY" -B "$HOME_DIR/bin/same_parts_v1.py" "$S_LAB_DAYS/day=$D" "$ref/day=$D" 'PCT,BAND.*' "$O/BASELINE.tsv" > "$O/same.log" 2>&1; local r=$?
  say "$(tail -n 1 "$O/same.log")"
  say "SAME $([ $r = 0 ] && echo PASS || echo FAIL) | $O/BASELINE.tsv"
  return $r
}

cmd_submit(){   # submit <claim> <D>: a runner job that runs this home's run (both) for D
  need QUEUE; [ -d "$S_QUEUE/IN" ] || die "QUEUE has no IN folder: $S_QUEUE"
  local claim=$1 D=$2 n mins=30
  [[ "$claim" =~ ^[0-9]{6,12}$ ]] || die "submit <settings> <claim> <D>: claim the job number first (tools/job_alloc.py claim <lane>)"
  day_ok "$D" || die "day $D: 20260720 .. the day before today (UTC)"
  [ -n "$S_MAX_JOB_MIN" ] && [ "$mins" -gt "$S_MAX_JOB_MIN" ] && die "this job would declare $mins minutes, over MAX_JOB_MIN $S_MAX_JOB_MIN"
  n=${claim}_judge_pct_run_$D; [ -e "$S_QUEUE/IN/$n.job.sh" ] && die "job exists: $S_QUEUE/IN/$n.job.sh"
  printf '# JOB %s -- pct %s run %s both (from its home %s)\n# QUEUE %s (declared minutes: %d)\n# WRITES_MB: 600\n# MEM_MB: %d\n# CORES: %d\nset -u\nbash %q run %q %q both\n' \
    "$n" "$VERSION" "$D" "$HOME_DIR" "$(basename "$S_QUEUE")" "$mins" "$((MEM + MEM / 2))" "$PAR" "$HOME_DIR/pct.sh" "$SETTINGS" "$D" > "$S_QUEUE/.$n.tmp"
  mv -n "$S_QUEUE/.$n.tmp" "$S_QUEUE/IN/$n.job.sh" && echo "queued $S_QUEUE/IN/$n.job.sh"
}

CMD=${1:-}; [ $# -ge 2 ] || { sed -n 2,20p "$0"; exit 2; }
load_settings "$2"; shift 2; release_of
case "$CMD" in
  check) cmd_check ;;
  units) cmd_units ;;
  run) [ $# -ge 1 ] && [ $# -le 2 ] || die "run <settings> <D> [stage|write|both]"; cmd_run "$@" ;;
  same) [ $# = 2 ] || die "same <settings> <D> <reference lab_days>"; cmd_same "$@" ;;
  submit) [ $# = 2 ] || die "submit <settings> <claim> <D>"; cmd_submit "$@" ;;
  partday) [ $# -ge 2 ] && [ $# -le 3 ] || die "partday <settings> <D> <HH> [stage|write|both]"; need LAB_DAYS PCT_STAGE; part_check "$1" "$2"; cmd_run "$1" "${3:-both}" ;;
  *) sed -n 2,20p "$0"; exit 2 ;;
esac
