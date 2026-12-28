#!/bin/bash
# roster.sh (Daily_Build / roster V1.0, LAYERS 30 Oct 2026): THE WEEK'S TWO ROSTERS of Monday M, made by LAYERS' roster_week_v3 exactly as
# the nightly's weekly roster job runs it: (1) the build roster ROSTER_<M>.csv in BUILD_DIR (rosters_y4: rule V2 + the owner's drops, from
# the week before and LIVE4's weekly live lists), (2) the year root's roster ROSTER_<M>.csv in YEAR_DIR (the week before's rows, less the
# owner's drops in force on M). Each file is written once; a file there is ALREADY. Runs only from this home: every script it calls is a copy
# inside it (tree/); this machine's paths come from one settings file. Stage 2 of the nightly's switch to the installs
# (team/LAYERS/notes/stage2_v1/PLAN_STAGE2_V1.md); the owner's release law (30 Oct): services run only from current.
#   bash roster.sh check <settings>                  settings, the python, the three roster folders, OUT, fingerprints, machine-path scan
#   bash roster.sh units <settings>                  the home kit's tests, the two roster selftests, this entry's own tests, from this home
#   bash roster.sh run   <settings> <M> [publish]    the two rosters of Monday M. Default: into a new run folder (OUT/roster_<M>_<stamp>_<pid>,
#                                                    the week before copied into its build/ and year/); publish: straight into BUILD_DIR
#                                                    and YEAR_DIR, as the nightly does. LIVE_DIR is only read.
#   bash roster.sh same  <settings> <run folder>     the run's two files against BUILD_DIR and YEAR_DIR, byte for byte
# Exit: 0 done (RUN <M> PASS); 4 WAIT (LIVE4's live list of M not there yet); 3 a step or a check failed; 2 refused before any output.
set -uo pipefail
HOME_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
VERSION=V1.0; TOOL=roster
TR=$HOME_DIR/tree; RS=$TR/team/LAYERS/scripts/roster_v3; DROPS=$RS/OWNER_DROPS_V1.tsv
KEYS=" PYTHON BUILD_DIR YEAR_DIR LIVE_DIR OUT FORBID QUIET "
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
  PY=$S_PYTHON
}
need(){ local k v; for k in "$@"; do v=S_$k; [ -n "${!v}" ] || die "settings: $k is empty"; done; }
env_setup(){ unset PYTHONPATH PYTHONHOME PYTHONSTARTUP; export PYTHONDONTWRITEBYTECODE=1; }
iso_on(){   # every Python process logs each file it opens under FORBID outside this home and its named inputs (bin/isolation/sitecustomize.py)
  ISOLOG=$1; : > "$ISOLOG"
  if [ -n "$S_FORBID" ]; then
    export PYTHONPATH="$HOME_DIR/bin/isolation" CTXG_ISOLATE=1 CTXG_FORBID="$S_FORBID" CTXG_ISOLATION_LOG="$ISOLOG"
    export CTXG_ALLOW="$HOME_DIR:$SETTINGS:$S_BUILD_DIR:$S_YEAR_DIR:$S_LIVE_DIR:$S_OUT"   # LIVE4's live lists may sit under the dev tree: data, not code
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
ledger(){ printf '%s\t%s\t%s\t%s\t%s\n' "$(date -u +%FT%TZ)" "$CMD" "$1" "$O" "$2" >> "$S_OUT/ROSTER_LEDGER_V1.tsv"; }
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
  trap 'rc=$?; if [ $rc = 0 ]; then ledger RESULT "$(tail -n 1 "$O/RESULT.txt" 2>/dev/null)"; elif [ $rc = 4 ]; then ledger WAIT "$(tail -n 1 "$O/RESULT.txt" 2>/dev/null)"; else ledger FAILED "exit $rc"; fi' EXIT
  { echo "$TOOL $VERSION | command $CMD | utc $(date -u +%FT%TZ) | home $HOME_DIR"
    echo "settings $SETTINGS $(s16 "$SETTINGS") | VENDOR.tsv $(s16 "$HOME_DIR/VENDOR.tsv") | roster.sh $(s16 "$HOME_DIR/roster.sh") | roster_week_v3 $(s16 "$RS/roster_week_v3.py") | OWNER_DROPS_V1 $(s16 "$DROPS")"
    echo "python $PY | $("$PY" -c 'import sys; print(sys.version.split()[0])' 2>&1)"; } > "$O/INPUTS.txt"
}
is_monday(){ "$PY" -c "import datetime,sys; sys.exit(0 if datetime.datetime.strptime(sys.argv[1],'%Y%m%d').weekday() == 0 else 1)" "$1" 2>/dev/null; }
prev_monday(){ "$PY" -c "import datetime,sys; print((datetime.datetime.strptime(sys.argv[1],'%Y%m%d')-datetime.timedelta(days=7)).strftime('%Y%m%d'))" "$1"; }

cmd_check(){
  need PYTHON BUILD_DIR YEAR_DIR LIVE_DIR OUT; local bad=0 k v
  [ -x "$PY" ] && echo "PYTHON $("$PY" -c 'import sys; print(sys.version.split()[0])' 2>&1)" || { echo "PYTHON NOT USABLE: $PY"; bad=1; }
  for k in BUILD_DIR YEAR_DIR LIVE_DIR; do v=S_$k; [ -d "${!v}" ] && echo "$k ok ${!v}" || { echo "$k MISSING ${!v}"; bad=1; }; done
  case "$S_OUT/" in "$HOME_DIR"/*) echo "OUT INSIDE THIS HOME: refused"; bad=1 ;; esac
  mkdir -p "$S_OUT" 2>/dev/null && [ -w "$S_OUT" ] && echo "OUT ok $S_OUT" || { echo "OUT NOT WRITABLE $S_OUT"; bad=1; }
  [ -z "$S_FORBID" ] && echo "FORBID empty: runs will not prove isolation" || echo "FORBID $S_FORBID"
  env_setup
  "$PY" -B "$HOME_DIR/bin/home_v1.py" check | tail -n 2 || bad=1
  "$PY" -B "$HOME_DIR/bin/path_scan_v1.py" | tail -n 1 || bad=1
  [ $bad = 0 ] && echo "CHECK OK" || { echo "CHECK FAILED"; return 3; }
}

cmd_units(){
  local u rc=0 r
  O=$S_OUT/roster_units_$(stamp)_$$
  start_run "$O"; u=$O/units; mkdir -p "$u"
  say "UNITS $TOOL $VERSION from $HOME_DIR"
  "$PY" -B "$HOME_DIR/bin/home_v1.py" check > "$u/home.log" 2>&1; r=$?; say "home fingerprints rc $r | $(tail -n 1 "$u/home.log")"; [ $r = 0 ] || rc=3
  "$PY" -B "$HOME_DIR/bin/path_scan_v1.py" > "$u/paths.log" 2>&1; r=$?; say "machine-path scan rc $r | $(tail -n 1 "$u/paths.log")"; [ $r = 0 ] || rc=3
  "$PY" -B "$HOME_DIR/tests/test_home_kit_v1.py" "$u/t_kit" > "$u/t_kit.log" 2>&1; r=$?; say "home kit tests rc $r | $(tail -n 1 "$u/t_kit.log")"; [ $r = 0 ] || rc=3
  ( cd "$u" && TMPDIR="$u" "$PY" -B "$RS/roster_rule_v3.py" --selftest ) > "$u/t_rule.log" 2>&1; r=$?; say "roster_rule_v3 selftest rc $r | $(tail -n 1 "$u/t_rule.log")"; [ $r = 0 ] || rc=3
  ( cd "$u" && TMPDIR="$u" "$PY" -B "$RS/roster_week_v3.py" --selftest ) > "$u/t_week.log" 2>&1; r=$?; say "roster_week_v3 selftest rc $r | $(tail -n 1 "$u/t_week.log")"; [ $r = 0 ] || rc=3
  "$PY" -B "$HOME_DIR/tests/test_roster_tool_v1.py" "$u/t_tool" > "$u/t_tool.log" 2>&1; r=$?; say "roster tool tests rc $r | $(tail -n 1 "$u/t_tool.log")"; [ $r = 0 ] || rc=3
  iso_result | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || rc=3
  say "UNITS $([ $rc = 0 ] && echo PASS || echo FAIL) | $O"
  return $rc
}

cmd_run(){   # run <M> [publish]
  local M=$1 mode=${2:-test} P b y rr r v
  [[ "$M" =~ ^20[0-9]{6}$ ]] || die "M $M: a Monday YYYYMMDD"
  [ "$mode" = test ] || [ "$mode" = publish ] || die "mode: publish or nothing"
  need PYTHON BUILD_DIR YEAR_DIR LIVE_DIR OUT
  [ -x "$PY" ] || die "PYTHON is not executable: $PY"
  is_monday "$M" || die "M $M is not a Monday"
  for v in BUILD_DIR YEAR_DIR LIVE_DIR; do r=S_$v; [ -d "${!r}" ] || die "inputs: $v missing: ${!r}"; done
  P=$(prev_monday "$M")
  O=$S_OUT/roster_${M}_$(stamp)_$$
  start_run "$O"
  if [ "$mode" = publish ]; then b=$S_BUILD_DIR; y=$S_YEAR_DIR
  else
    b=$O/build; y=$O/year; mkdir -p "$b" "$y" || die "cannot make the run's build/ and year/"
    for v in "$S_BUILD_DIR:$b" "$S_YEAR_DIR:$y"; do [ -f "${v%%:*}/ROSTER_$P.csv" ] && cp -p "${v%%:*}/ROSTER_$P.csv" "${v#*:}/"; done
  fi
  printf 'monday\t%s\nmode\t%s\nbuild\t%s\nyear\t%s\nlive\t%s\n' "$M" "$mode" "$b" "$y" "$S_LIVE_DIR" > "$O/RUN_ARGS.tsv"
  echo "monday $M | mode $mode | build $b | year $y | live $S_LIVE_DIR (read only) | the week before $P: build $(s16 "$b/ROSTER_$P.csv" 2>/dev/null) year $(s16 "$y/ROSTER_$P.csv" 2>/dev/null)" >> "$O/INPUTS.txt"
  say "ROSTERS of $M | mode $mode | build $b | year $y"
  "$PY" -B "$RS/roster_week_v3.py" --monday "$M" --build-dir "$b" --live-dir "$S_LIVE_DIR" --year-dir "$y" --owner-drops "$DROPS@$(s16 "$DROPS")" > "$O/1_week.log" 2>&1; rr=$?
  while IFS= read -r v; do say "  $v"; done < "$O/1_week.log"
  iso_result | tee -a "$O/RESULT.txt"; r=${PIPESTATUS[0]}
  case $rr in 0) v=PASS ;; 3) v=WAIT ;; *) v=FAIL ;; esac
  [ $r = 0 ] || v=FAIL
  say "RUN $M $v rc $rr | $O"
  case $v in PASS) return 0 ;; WAIT) return 4 ;; *) return 3 ;; esac
}

cmd_same(){   # same <run folder>
  local run=$1 M b y bad=0 n=0 f
  [ -f "$run/RUN_ARGS.tsv" ] || die "no RUN_ARGS.tsv in $run"
  M=$(awk -F'\t' '$1=="monday"{print $2}' "$run/RUN_ARGS.tsv"); b=$(awk -F'\t' '$1=="build"{print $2}' "$run/RUN_ARGS.tsv"); y=$(awk -F'\t' '$1=="year"{print $2}' "$run/RUN_ARGS.tsv")
  [ "$b" = "$S_BUILD_DIR" ] && die "the run published into BUILD_DIR: nothing to compare"
  for f in "$b/ROSTER_$M.csv:$S_BUILD_DIR/ROSTER_$M.csv" "$y/ROSTER_$M.csv:$S_YEAR_DIR/ROSTER_$M.csv"; do
    n=$((n+1))
    if [ ! -f "${f%%:*}" ] || [ ! -f "${f#*:}" ]; then echo "MISSING ${f%%:*} or ${f#*:}"; bad=$((bad+1))
    elif cmp -s "${f%%:*}" "${f#*:}"; then echo "SAME $(s16 "${f#*:}") ${f#*:}"
    else echo "NOT SAME ${f%%:*} $(s16 "${f%%:*}") vs ${f#*:} $(s16 "${f#*:}")"; bad=$((bad+1)); fi
  done
  echo "$([ $bad = 0 ] && echo SAME || echo DIFFERS): the two rosters of $M rebuilt in $run against $S_BUILD_DIR and $S_YEAR_DIR ($((n-bad)) of $n byte for byte)"
  [ $bad = 0 ] || return 3
}

CMD=${1:-}; [ $# -ge 2 ] || { sed -n 2,14p "$0"; exit 2; }
load_settings "$2"; shift 2
case "$CMD" in
  check) cmd_check ;;
  units) cmd_units ;;
  run) [ $# -ge 1 ] && [ $# -le 2 ] || die "run <settings> <M> [publish]"; cmd_run "$@" ;;
  same) [ $# = 1 ] || die "same <settings> <run folder>"; cmd_same "$1" ;;
  *) sed -n 2,14p "$0"; exit 2 ;;
esac
