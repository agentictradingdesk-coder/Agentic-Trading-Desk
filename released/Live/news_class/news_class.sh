#!/bin/bash
# news_class.sh V1.6 (Scribe 9 Dec 2026: coin events in the calendar; V1.5 Scribe 8 Dec 2026: calendar rebuilt each UTC day; Live/news_class, LIVE4 30 Oct 2026; V1.2 31 Oct: the code by layer in code/; V1.4 6 Nov: the service's roster a release table, a home-relative ROSTER_DIR; TEST_ROSTER_DIR the copied tests' history rosters; TEST): THE ONE COMMAND of the news classifier's home (news tool 2:
# follows the news feed's items, classes each one by RULES_NEWS_V2 and the coin table, keeps the macro calendar, writes now.json).
# Its own code is code/ (ARCHITECTURE.md); other tools' files are copies in tree/ and bin/; this machine's paths come from settings/*.env.
#   bash news_class.sh check  <settings>                 settings, python, data folders, home fingerprints, machine-path scan
#   bash news_class.sh units  <settings>                 tests, guards, mutants, the planted run twice equal (no network), isolation proven
#   bash news_class.sh equal  <settings> <old edition>   the change gate: one scenario through the old edition's code and this home's, EQUAL
#   bash news_class.sh render <settings>                 this machine's launchd plist pointing at this home -> OUT/news_class_render_<stamp>/
#   bash news_class.sh read   <settings> <run folder>    the RESULT.txt of a finished units or render folder
#   bash news_class.sh release <settings> <NAME>         units, then RELEASE_<NAME>.json (every file, sha16) on UNITS PASS + ISOLATION OK
#   bash news_class.sh submit <settings> units <claim>   the same units as a runner job (QUEUE in the settings)
# Service: com.volat.news_class (code/news_class_run_v1.py --mode COLD --calendar V4). See README.md and ARCHITECTURE.md.
# Exit: 0 done; 2 refused (settings, inputs); 3 a check or a suite failed (RESULT.txt says which).
set -uo pipefail
HOME_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
TREE=$HOME_DIR/tree; NC=$HOME_DIR/code; TESTS=$HOME_DIR/tests; NR=$TREE/team/LAYERS/tools/news_reader_v3; VERSION=V1.6
KEYS=" PYTHON NEWS_ROOT CLASS_ROOT ROSTER_DIR TEST_ROSTER_DIR FOR_ROOT OUT FORBID QUEUE MAX_JOB_MIN "
HOME_REL_KEYS=" ROSTER_DIR TEST_ROSTER_DIR "   # V1.4: a value without a leading / names a folder of this home (settings/data/roster, tests/fixtures/roster), made absolute here; ".." refused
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
  for k in $HOME_REL_KEYS; do local v=S_$k; case "${!v}" in ''|/*) ;; *..*) die "$k must stay inside this home (no ..): ${!v}" ;; *) printf -v "S_$k" '%s' "$HOME_DIR/${!v}" ;; esac; done
  PY=$S_PYTHON
}
need(){ local k v; for k in "$@"; do v=S_$k; [ -n "${!v}" ] || die "settings: $k is empty"; done; }
outside(){ case "$1/" in "$HOME_DIR"/*) die "$2 must be outside this home: $1" ;; esac; }

env_setup(){   # every Python step: no byte code; nothing pointing into another tree
  unset PYTHONPATH PYTHONHOME PYTHONSTARTUP NEWS_FEED_IMPL NEWS_CLASS_IMPL
  export PYTHONDONTWRITEBYTECODE=1 PY="$S_PYTHON" TMPDIR="$O/tmp"; mkdir -p "$TMPDIR"
  export NEWS_ROSTER_DIR="$S_TEST_ROSTER_DIR" NEWS_A4="$S_CLASS_ROOT/inputs/BINANCE_CMS_HISTORY_V1.tsv"   # the copied tests' real-data inputs (PATCHES_V1)
}
iso_on(){      # every Python process logs each file it opens under FORBID outside this home (bin/isolation/sitecustomize.py)
  ISOLOG=$1; : > "$ISOLOG"
  if [ -n "$S_FORBID" ]; then
    export PYTHONPATH="$HOME_DIR/bin/isolation" CTXG_ISOLATE=1 CTXG_FORBID="$S_FORBID" CTXG_ISOLATION_LOG="$ISOLOG" CTXG_ALLOW="$HOME_DIR:$O:$S_NEWS_ROOT:$S_CLASS_ROOT:$S_ROSTER_DIR:$S_TEST_ROSTER_DIR:$S_FOR_ROOT"
  fi             # allowed: this home, the run folder and the settings' data folders (data, never code; H7 'the settings' files')
}
iso_result(){
  if [ -z "$S_FORBID" ]; then echo "ISOLATION NOT CHECKED (FORBID is empty in the settings)"; return 0; fi
  if [ -s "$ISOLOG" ]; then
    echo "ISOLATION FAILED: $(cut -f4 "$ISOLOG" | sort -u | wc -l | tr -d ' ') files opened under $S_FORBID outside this home, first: $(cut -f4 "$ISOLOG" | sort -u | head -n 5 | tr '\n' ' ')"; return 3
  fi
  echo "ISOLATION OK: no Python process opened a file under $S_FORBID outside this home"; return 0
}
ledger(){ printf '%s\t%s\t%s\t%s\t%s\n' "$(date -u +%FT%TZ)" "$CMD" "$1" "$O" "$2" >> "$S_OUT/NEWS_CLASS_HOME_LEDGER_V1.tsv"; }
say(){ echo "$*" | tee -a "$O/RESULT.txt"; }

start_run(){   # $1 = the run folder's kind; sets O, the ledger line, the inputs record
  need PYTHON OUT
  [ -x "$PY" ] || die "PYTHON is not executable: $PY"
  outside "$S_OUT" OUT
  mkdir -p "$S_OUT" || die "OUT not writable: $S_OUT"
  O=$S_OUT/news_class_$1_$(stamp); mkdir "$O" || die "run folder exists: $O"
  env_setup; iso_on "$O/ISOLATION.log"
  ledger START "news_class $VERSION $1"
  trap 'rc=$?; if [ $rc = 0 ]; then ledger RESULT "$(tail -n 1 "$O/RESULT.txt" 2>/dev/null)"; else ledger FAILED "exit $rc"; fi' EXIT
  {
    echo "news_class $VERSION | command $CMD | utc $(date -u +%FT%TZ) | home $HOME_DIR"
    echo "settings $SETTINGS $(s16 "$SETTINGS") | VENDOR.tsv $(s16 "$HOME_DIR/VENDOR.tsv") | news_class.sh $(s16 "$HOME_DIR/news_class.sh")"
    echo "python $PY | $("$PY" -c 'import sys; print(sys.version.split()[0])' 2>&1)"
  } > "$O/INPUTS.txt"
}

cmd_check(){
  need PYTHON NEWS_ROOT CLASS_ROOT ROSTER_DIR FOR_ROOT OUT; local bad=0 k v
  [ -x "$PY" ] && echo "PYTHON $("$PY" -c 'import sys, numpy, pytest; print(sys.version.split()[0], "numpy", numpy.__version__, "pytest", pytest.__version__)' 2>&1)" || { echo "PYTHON NOT USABLE: $PY"; bad=1; }
  for k in NEWS_ROOT CLASS_ROOT ROSTER_DIR TEST_ROSTER_DIR FOR_ROOT; do v=S_$k; [ -d "${!v}" ] && echo "$k ok ${!v}" || { echo "$k MISSING ${!v}"; bad=1; }; done
  [ -d "$S_CLASS_ROOT/logs" ] && echo "LOGS ok $S_CLASS_ROOT/logs" || echo "LOGS absent $S_CLASS_ROOT/logs (launchd writes there: make it before install)"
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

teeth_real(){  # TEST1's run_teeth_real_v1: control green, every mutant KILLED or EQUIVALENT (V1.1: drop_no_title planted again, no exception left)
  local f=$U/tests__run_teeth_real_v1.log k other
  ( cd "$TESTS" && "$PY" -B run_teeth_real_v1.py ) > "$f" 2>&1
  k=$(grep -c '^TEETH KILLED ' "$f"); other=$(grep '^TEETH ' "$f" | grep -vcE '^TEETH (KILLED|EQUIVALENT) ')
  if grep -q '^CONTROL PASS' "$f" && [ "$other" = 0 ] && [ "$k" -ge 36 ]; then
    say "$(printf '%-38s rc 0 | %s' tests/run_teeth_real_v1 "CONTROL PASS; $k mutants KILLED, $(grep -c '^TEETH EQUIVALENT ' "$f") EQUIVALENT")"
  else
    say "$(printf '%-38s rc 1 | %s' tests/run_teeth_real_v1 "control not green or a mutant survived ($k killed, $other other): $f")"; SUITES_RC=3
  fi
}

cmd_units(){
  need NEWS_ROOT CLASS_ROOT TEST_ROSTER_DIR FOR_ROOT      # the copied tests read the history rosters (TEST_ROSTER_DIR, V1.4) and the CMS history from the settings' folders
  start_run units; U=$O/units; mkdir -p "$U"; SUITES_RC=0
  say "UNITS news_class $VERSION from $HOME_DIR"
  suite home_fingerprints "$HOME_DIR" "$PY" -B bin/home_v1.py check
  suite machine_path_scan "$HOME_DIR" "$PY" -B bin/path_scan_v1.py
  suite home_own_tests "$HOME_DIR" "$PY" -B tests/test_news_class_home_v1.py "$U/t_home"
  suite home_kit "$HOME_DIR" "$PY" -B tests/test_home_kit_v1.py "$U/t_kit"
  suite tests/test_news_class_v1 "$TESTS" "$PY" -B -m pytest -q -c "$HOME_DIR/pytest.ini" --rootdir "$HOME_DIR" -p no:cacheprovider --basetemp "$U/t_pytest" -m "not stored" test_news_class_v1.py
  suite tests/test_structure_v1 "$TESTS" "$PY" -B -m pytest -q -c "$HOME_DIR/pytest.ini" --rootdir "$HOME_DIR" -p no:cacheprovider --basetemp "$U/t_structure" test_structure_v1.py
  suite agent_files_guard "$TESTS" "$PY" -B test_register_v1.py "$HOME_DIR" "$U/t_register"   # REGISTER, TOOL.json, TOOL_CARD, DATA_DICTIONARY true (the area pages: from the install, release job)
  teeth_real
  local t
  for t in test_adapter_a4_v1 test_fast_path_v1 test_gold_draw_v1 test_rules_review_c_v1; do suite "tests/$t" "$TESTS" "$PY" -B "$t.py"; done
  suite news_reader_v3/test_prod_reader_news_v3 "$NR" "$PY" -B test_prod_reader_news_v3.py
  suite tests/test_calendar_refresh_v1 "$TESTS" "$PY" -B test_calendar_refresh_v1.py "$NC"   # V1.5: the calendar built again at each day change
  suite tests/test_coin_events_v1 "$TESTS" "$PY" -B -m pytest -q test_coin_events_v1.py   # V1.6: coin events dated by the exchange
  scenario_inputs "$O/feed_sealed" && {
    suite planted_run_1 "$TESTS" "$PY" -B equality_scenario_v1.py "$NC" "$O/twice_1" $SCN
    suite planted_run_2 "$TESTS" "$PY" -B equality_scenario_v1.py "$NC" "$O/twice_2" $SCN
    suite planted_run_twice_equal "$TESTS" "$PY" -B equality_gate_v1.py "$O/twice_1" "$O/twice_2" "$NC" "$NC"; }
  say "left out: the tests marked 'stored' in test_news_class_v1.py (TEST1's own marker: 'reads stored data, a data check, not a code"
  say "          check'): they read the year GDELT pulls, the gold packs and a macro calendar on WDBLACK scratch folders by Mac path"
  say "          tests/run_teeth_v1.py (TEST1's teeth on the TOY reference, last receipt 23 Oct 09:04): the toy predates the D08 tests T68-T70"
  say "          (added 23 Oct 14:43), so its control fails them; TEST1's run_teeth_real_v1 (the same mutants on a copy of the real code) runs"
  say "          (V1.2) its 37 patches name the files their lines now live in (code/ by layer); the same results as V1.1 (J20264541)"
  iso_result | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || SUITES_RC=3
  say "UNITS $([ $SUITES_RC = 0 ] && echo PASS || echo FAIL) | $O"
  return $SUITES_RC
}

FEED_DAYS="20261027 20261028 20261029 20261030"   # the four real feed days of the change gate's scenario (sealed, kept)
scenario_inputs(){   # $1 = a folder for the feed days; sets SCN (the scenario's inputs after CODE OUT); 1 = a day missing (said)
  local d; mkdir -p "$1"
  for d in $FEED_DAYS; do
    [ -f "$S_NEWS_ROOT/sealed/day=$d/items.csv" ] || { say "REFUSED: the scenario needs the feed day $d ($S_NEWS_ROOT/sealed/day=$d/items.csv)"; SUITES_RC=3; return 1; }
    mkdir -p "$1/day=$d"; cp "$S_NEWS_ROOT/sealed/day=$d/items.csv" "$1/day=$d/items.csv"
  done
  SCN="$1 $S_TEST_ROSTER_DIR $S_FOR_ROOT $S_CLASS_ROOT/inputs/BINANCE_CMS_HISTORY_V1.tsv $TESTS/fixtures"
}

cmd_equal(){   # equal <settings> <old edition folder>: the same scenario through the old edition's code and this home's code/
  local old=$1 oc
  need NEWS_ROOT CLASS_ROOT TEST_ROSTER_DIR FOR_ROOT
  if [ -f "$old/code/nc_l0_base.py" ]; then oc=$old/code; elif [ -f "$old/tree/team/RESEARCH/tools/news_class/news_class.py" ]; then oc=$old/tree/team/RESEARCH/tools/news_class
  else die "no news_class code in $old (want code/ of V1.2 or later, or tree/team/RESEARCH/tools/news_class/ of V1.0-V1.1)"; fi
  start_run equal; U=$O/units; mkdir -p "$U"; SUITES_RC=0
  say "EQUAL news_class $VERSION ($HOME_DIR) vs $oc"
  scenario_inputs "$O/feed_sealed" || { say "EQUAL FAIL | $O"; return 3; }
  suite scenario_old "$TESTS" "$PY" -B equality_scenario_v1.py "$oc" "$O/old" $SCN
  suite scenario_new "$TESTS" "$PY" -B equality_scenario_v1.py "$NC" "$O/new" $SCN
  suite EQUAL "$TESTS" "$PY" -B equality_gate_v1.py "$O/old" "$O/new" "$oc" "$NC"
  [ -f "$oc/news_class.py" ] && [ ! -f "$oc/nc_l0_base.py" ] && suite verbatim "$TESTS" "$PY" -B verbatim_v1.py "$oc" "$NC"
  iso_result | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || SUITES_RC=3
  say "EQUAL $([ $SUITES_RC = 0 ] && echo PASS || echo FAIL) | $O"
  return $SUITES_RC
}

cmd_render(){
  need NEWS_ROOT CLASS_ROOT ROSTER_DIR FOR_ROOT
  start_run render
  NC_HOME="$HOME_DIR" S_PYTHON="$S_PYTHON" S_NEWS_ROOT="$S_NEWS_ROOT" S_CLASS_ROOT="$S_CLASS_ROOT" S_ROSTER_DIR="$S_ROSTER_DIR" S_FOR_ROOT="$S_FOR_ROOT" \
    "$PY" -B "$HOME_DIR/bin/render_v1.py" "$O" >> "$O/RESULT.txt" 2>&1; local r=$?
  iso_result | tee -a "$O/RESULT.txt"
  say "RENDER $([ $r = 0 ] && echo DONE || echo "FAILED rc $r") | $O"
  return $([ $r = 0 ] && echo 0 || echo 3)
}

cmd_release(){   # release <settings> <NAME>: units first (FORBID required), then bin/home_v1.py release only on UNITS PASS + ISOLATION OK
  local name=$1 r
  [[ "$name" =~ ^[A-Z0-9_]+$ ]] || die "release <settings> <NAME> (capitals, digits, _), e.g. LIVE_NEWS_CLASS_V1_0"
  need FORBID; [ -e "$HOME_DIR/RELEASE_$name.json" ] && die "RELEASE_$name.json exists"
  ( cmd_units ); r=$?
  local last; last=$(ls -dt "$S_OUT"/news_class_units_* 2>/dev/null | head -n 1)
  if [ $r != 0 ] || ! grep -q '^ISOLATION OK' "$last/RESULT.txt" || ! grep -q '^UNITS PASS' "$last/RESULT.txt"; then
    echo "RELEASE REFUSED: the units run $last is not UNITS PASS with ISOLATION OK"; return 3; fi
  "$PY" -B "$HOME_DIR/bin/home_v1.py" release "$name" && echo "units proof: $last"
}

cmd_submit(){   # submit units <claim>; <claim> = 8 digits from `python3 tools/job_alloc.py claim LIVE4 1` (H18); the job checks news_class.sh's sha16 first
  need QUEUE; [ -d "$S_QUEUE/IN" ] || die "QUEUE has no IN folder: $S_QUEUE"
  [ "${1:-}" = units ] || die "submit units <claim>"
  [[ "${2:-}" =~ ^[0-9]{8}$ ]] || die "the claim number (8 digits, from tools/job_alloc.py claim LIVE4 1) is missing"
  [ -n "$S_MAX_JOB_MIN" ] && [ 15 -gt "$S_MAX_JOB_MIN" ] && die "units declares 15 minutes, over MAX_JOB_MIN $S_MAX_JOB_MIN"
  local n=$2_judge_LIVE4_news_class_units me; me=$(s16 "$HOME_DIR/news_class.sh")
  [ ! -e "$S_QUEUE/IN/$n.job.sh" ] || die "$S_QUEUE/IN/$n.job.sh exists"
  printf '# JOB %s -- news_class %s units (the one command, from its home %s)\n# QUEUE %s (declared minutes: 15)\n# WRITES_MB: 300\n# MEM_MB: 2000\n# WRITES %s/news_class_units_<stamp>/ only\n[ "$(shasum -a 256 %s/news_class.sh | cut -c1-16)" = %s ] || { echo "STOP: news_class.sh is not %s"; exit 9; }\nbash %s/news_class.sh units %s\n' \
    "$n" "$VERSION" "$HOME_DIR" "$(basename "$S_QUEUE")" "$S_OUT" "$HOME_DIR" "$me" "$me" "$HOME_DIR" "$SETTINGS" > "$S_QUEUE/IN/$n.job.sh.part"
  mv -n "$S_QUEUE/IN/$n.job.sh.part" "$S_QUEUE/IN/$n.job.sh" && echo "queued $S_QUEUE/IN/$n.job.sh"
}

CMD=${1:-}; [ $# -ge 2 ] || { sed -n 2,14p "$0"; exit 2; }
load_settings "$2"; shift 2
case "$CMD" in
  check) cmd_check ;;
  units) cmd_units ;;
  equal) [ $# = 1 ] || die "equal <settings> <old edition folder>"; cmd_equal "$1" ;;
  render) cmd_render ;;
  read) [ $# = 1 ] && [ -f "$1/RESULT.txt" ] || die "read <settings> <run folder with RESULT.txt>"; cat "$1/RESULT.txt" ;;
  release) [ $# = 1 ] || die "release <settings> <NAME>"; cmd_release "$1" ;;
  submit) cmd_submit "$@" ;;
  *) sed -n 2,14p "$0"; exit 2 ;;
esac
