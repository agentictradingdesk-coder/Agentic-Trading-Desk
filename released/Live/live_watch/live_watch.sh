#!/bin/bash
# live_watch.sh V1.1.3 (Live/live_watch, LIVE4 lane WATCH, 6-7 Nov 2026; V1.1 = review R1 fixes, V1.1.1 = R2 asks + stale values, V1.1.2 = R3 asks, V1.1.3 = deny-list keys and own outputs are not outside reads; TEST, paper research only): THE ONE COMMAND of the live watch, a small
# READ-ONLY check that every live service, running or not, is independent (its launchd arguments, working directory, log paths and
# plist environment; when running its command line, process environment and open files; and the settings files its arguments name:
# each path judged as written and as real, inside its own release folder, a live store or the system) and fresh (each tool's newest
# output, stale rows outside the band codes, the recorder's newest sealed hour, the live layer's band table day), and that no service
# restarted since the last run. A file opened and closed between two runs is not seen (the sandbox smoke of each release proves that).
#   bash live_watch.sh check  <settings>                     settings, commands (launchctl ps lsof), code fingerprints
#   bash live_watch.sh units  <settings>                     unit tests, mutants, the agent-file guard (no launchctl, no lsof: planted outputs)
#   bash live_watch.sh run    <settings>                     one watch run: OUT/latest/, OUT/HISTORY_<YYYYMM>.tsv, OUT/changes/ (when the
#                                                            non-GREEN set changed), STATE. A replay: run <settings> --from-dir <RAW.txt>
#                                                            --out <dir> --state <file> (never the live OUT and STATE)
#   bash live_watch.sh fast   <settings>                     V1.2: the once-a-minute lag check (code/lw_fast_v1.py): OUT/FAST_<D>.tsv,
#                                                            ALERT / RECOVERED lines to OUT/ALERTS.tsv and the BOARD file
#   bash live_watch.sh read   <settings> <run folder>        the REPORT.txt of a run
#   bash live_watch.sh submit <settings> run <claim>         the same run as a runner job (QUEUE/IN/<claim>_judge_LIVE4_live_watch_run.job.sh)
#   bash live_watch.sh release <settings> <NAME>             units first; on UNITS PASS RELEASE_<NAME>.json (bin/lw_release_v1.py: the kit,
#                                                            the tool's files only); never installs
# Exit: check, units, read, submit, release: 0 done, 2 refused, 3 failed. run: 0 GREEN, 1 AMBER, 2 RED (or refused: the line says REFUSED),
# 3 the watch failed. Nothing it runs changes a service, launchd or a release folder.
set -uo pipefail
HOME_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
CODE=$HOME_DIR/code; TESTS=$HOME_DIR/tests; VERSION=V1.2.5
KEYS=" PYTHON OUT STATE FAST BOARD NOTIFY RESTART_AFTER QUEUE SERVICES LIVE_AREA RELEASE_ROOT RELEASE_RE OWN_SETTINGS_DIRS ALLOW_LIVE ALLOW_SYSTEM TEMP_ROOTS FIRMLINK NAMED_ROOTS ENV_NOTE WATCH_PREFIX DAEMON_DIR FRESH STALE STALE_WINDOW_S BAND_CODES BAND_LOG BAND_RE BAND_DUE_H BAND_STATUS_MAX_S CMD_TIMEOUT_S RUN_BUDGET_S DENY_KEYS OWN_OUTPUTS "
die(){ echo "REFUSED: $*" >&2; exit 2; }
stamp(){ date -u +%Y%m%dT%H%M%SZ; }
s16(){ shasum -a 256 "$1" 2>/dev/null | cut -c1-16 || sha256sum "$1" | cut -c1-16; }

load_settings(){   # KEY=VALUE lines only: no shell expansion, no commands; unknown keys refused (the same rule as code/lw_l1_settings.py)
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
  [ -n "$PY" ] && [ -x "$PY" ] || die "PYTHON is not executable: $PY"
  unset PYTHONPATH PYTHONHOME PYTHONSTARTUP; export PYTHONDONTWRITEBYTECODE=1
}

cmd_check(){
  local bad=0 c f
  "$PY" -B -c "import sys; sys.path.insert(0, sys.argv[1]); import lw_l1_settings as L; s = L.load(sys.argv[2]); print('SETTINGS OK %d services, %d freshness sources, %d stale sources' % (len(s.services), len(s.fresh), len(s.stale)))" "$CODE" "$SETTINGS" || bad=1
  for c in launchctl ps lsof; do command -v $c >/dev/null 2>&1 && echo "COMMAND $c $(command -v $c)" || { echo "COMMAND $c MISSING"; bad=1; }; done
  for f in "$CODE"/lw_l*.py live_watch.sh; do [ -f "$f" ] || f=$HOME_DIR/$f; echo "CODE $(basename "$f") $(s16 "$f")"; done
  [ -d "$S_LIVE_AREA" ] && echo "LIVE_AREA ok $S_LIVE_AREA" || { echo "LIVE_AREA MISSING $S_LIVE_AREA"; bad=1; }
  [ $bad = 0 ] && echo "CHECK OK" || { echo "CHECK FAILED"; exit 3; }
}

cmd_units(){
  local O rc=0
  O=$S_OUT/live_watch_units_$(stamp); mkdir -p "$O/work" "$O/mutants" "$O/guard" || die "OUT not writable: $S_OUT"
  LW_WORK=$O/work "$PY" -B -W ignore "$TESTS/test_lw_v1.py" > "$O/UNITS.txt" 2>&1 || rc=3
  echo "UNIT TESTS $(tail -n 1 "$O/UNITS.txt") ($(grep -E '^Ran ' "$O/UNITS.txt"))"
  "$PY" -B "$TESTS/test_lw_fast_v2.py" > "$O/FAST.txt" 2>&1 || rc=3            # V1.2
  "$PY" -B "$TESTS/test_lw_fast_v3.py" >> "$O/FAST.txt" 2>&1 || rc=3           # V1.2.4: the binary sidecars
  echo "$(tail -n 1 "$O/FAST.txt")"
  "$PY" -B "$TESTS/run_mutants_v1.py" "$O/mutants" > "$O/MUTANTS.txt" 2>&1 || rc=3
  echo "$(tail -n 1 "$O/MUTANTS.txt")"
  "$PY" -B "$TESTS/test_register_lw_v1.py" "$HOME_DIR" "$O/guard" > "$O/GUARD.txt" 2>&1 || rc=3
  echo "$(tail -n 1 "$O/GUARD.txt")"
  [ $rc = 0 ] && echo "UNITS PASS ($O)" || { echo "UNITS FAILED ($O)"; exit 3; }
}

cmd_run(){
  mkdir -p "$S_OUT" || die "OUT not writable: $S_OUT"
  "$PY" -B "$CODE/lw_l5_main.py" --settings "$SETTINGS" "$@"
}

cmd_fast(){   # V1.2: one fast check (every minute by its LaunchAgent com.volat.live_watch_fast)
  mkdir -p "$S_OUT" || die "OUT not writable: $S_OUT"
  "$PY" -B "$CODE/lw_fast_v3.py" "$SETTINGS"            # V1.2.4: text or the typed binary's sidecars
}

cmd_read(){
  [ -f "$1/REPORT.txt" ] || die "no REPORT.txt in $1"
  cat "$1/REPORT.txt"
}

cmd_release(){   # release <settings> <NAME>: units first, then bin/lw_release_v1.py only on UNITS PASS (it never installs)
  local name=${1:-} r last
  [[ "$name" =~ ^[A-Z0-9_]+$ ]] || die "release <settings> <NAME> (capitals, digits, _), e.g. LIVE_LIVE_WATCH_V1_1"
  [ -e "$HOME_DIR/RELEASE_$name.json" ] && die "RELEASE_$name.json exists"
  ( cmd_units ); r=$?
  last=$(ls -dt "$S_OUT"/live_watch_units_* 2>/dev/null | head -n 1)
  [ $r = 0 ] || { echo "RELEASE REFUSED: the units run $last is not UNITS PASS"; exit 3; }
  "$PY" -B "$HOME_DIR/bin/lw_release_v1.py" "$name" || exit 3
  echo "units proof: $last"
}

cmd_submit(){   # submit <settings> run <claim>: the job text, then cp to <claim>.tmp and mv -n into QUEUE/IN (never overwrites)
  [ "${1:-}" = run ] || die "submit: only 'run' is submitted"
  [[ "${2:-}" =~ ^[0-9]{8}$ ]] || die "submit: claim must be 8 digits"
  [ -d "$S_QUEUE/IN" ] || die "QUEUE/IN missing: $S_QUEUE/IN"
  local J=$2 T
  T=$S_OUT/job_${J}_live_watch_run.job.sh; mkdir -p "$S_OUT" || die "OUT not writable: $S_OUT"
  {
    echo "# JOB ${J}_judge_LIVE4_live_watch_run -- live_watch $VERSION: one read-only run (launchctl, ps, lsof, file tails). No service touched."
    echo "# QUEUE $(basename "$S_QUEUE") (declared minutes: 2)"
    echo "# WRITES_MB: 5"; echo "# MEM_MB: 200"; echo "# CORES: 1"
    echo "# WRITES $S_OUT/latest/, $S_OUT/HISTORY_<YYYYMM>.tsv, $S_OUT/changes/, $S_STATE"
    echo "bash $HOME_DIR/live_watch.sh run $SETTINGS; rc=\$?; echo \"job $J live_watch rc \$rc\"; exit 0"
  } > "$T"
  cp "$T" "$S_QUEUE/$J.tmp" && mv -n "$S_QUEUE/$J.tmp" "$S_QUEUE/IN/${J}_judge_LIVE4_live_watch_run.job.sh" || die "could not file the job"
  echo "SUBMITTED $S_QUEUE/IN/${J}_judge_LIVE4_live_watch_run.job.sh"
}

CMD=${1:-}; [ $# -ge 2 ] || die "usage: bash live_watch.sh check|units|run|read|submit|release <settings> ..."
load_settings "$2"; shift 2
case "$CMD" in
  check) cmd_check ;;
  units) cmd_units ;;
  run) cmd_run "$@" ;;
  fast) cmd_fast ;;
  read) cmd_read "$@" ;;
  submit) cmd_submit "$@" ;;
  release) cmd_release "$@" ;;
  *) die "unknown subcommand $CMD" ;;
esac
