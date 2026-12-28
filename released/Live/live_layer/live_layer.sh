#!/bin/bash
# live_layer.sh V1.0 (Live/live_layer, LIVE4 30 Oct 2026; V1.2 31 Oct: the live layer's own code in code/, by layer; TEST, NOT REVIEWED): THE ONE COMMAND of the live layer's home. Every script the
# live layer runs (the shadow, its engine, alarms, seal, feed follower, indicators, flow, bands, the producers it loads by file, lab3,
# c22, the PRICE rule) is a copy inside this home (tree/, bin/); this machine's paths come from one settings file (settings/*.env).
# .
#   bash live_layer.sh check  <settings>                 settings, python, data folders, home fingerprints, machine-path scan
#   bash live_layer.sh units  <settings>                 every test suite of the live layer, from this home, isolation proven
#   bash live_layer.sh equal  <settings> <old edition>   the change gate: the planted scenario through the old edition and this home,
#                                                        EQUAL, the cross-edition WARM both ways, verbatim (V1.2, tests/ll)
#   bash live_layer.sh render <settings>                 this machine's shadow settings json and its launchd plist, pointing at this
#                                                        home, written to OUT/live_layer_render_<stamp>/ (nothing installed or started)
#   bash live_layer.sh read   <settings> <run folder>    the RESULT.txt of a finished units or render folder
#   bash live_layer.sh release <settings> <NAME>         units, then RELEASE_<NAME>.json (every file, sha16) on UNITS PASS + ISOLATION OK
#   bash live_layer.sh submit <settings> units <claim>   the same units as a runner job (QUEUE in the settings)
# Service: com.volat.livelayer_shadow (code/livelayer_v1_shadow_v21.py --settings <rendered json>; V1.1: tree/team/LIVELAYER/code/). See README.md.
# Exit: 0 done; 2 refused (settings, inputs); 3 a check or a suite failed (RESULT.txt says which).
set -uo pipefail
HOME_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
TREE=$HOME_DIR/tree; T=$TREE/team; LL=$T/LIVELAYER; VA=$TREE/testbed/value_audit/code/L0_y52f11/value_audit/code; VERSION=V1.6.4
CODE=$HOME_DIR/code; TL=$HOME_DIR/tests/ll                     # V1.2: the live layer's own code (by layer) and its proofs
KEYS=" PYTHON FEED_ROOT EXPORT_DIR OUT_ROOT STATE_DIR SPILL_DIR BANDS_CACHE LOG_DIR OUTSIDE_ROOTS LIVE_ROOTS OWN_ROOTS SEED_DAYS TEST_FIXTURES RENDER_DIR OUT FORBID QUEUE MAX_JOB_MIN "   # V1.4: no ROSTER_CSV, A1_ROSTER_DIR (release tables), LAB_DAYS, PCT_ROOT, PCTX_ROOT, LAB3_ROOT (OUTSIDE)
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

env_setup(){   # every Python step: no byte code, one thread; code folders = this home; data = the settings; nothing pointing into another tree
  unset PYTHONPATH PYTHONHOME PYTHONSTARTUP LIVELAYER_ENGINE LIVELAYER_ALARMS LIVELAYER_FEED LIVELAYER_CARDS FEED_CODE
  export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 PY="$S_PYTHON"
  export LIVELAYER_C22="$T/BED/scripts/cusum/frozen_c22_7e2a11d33f0ed7f4" LIVELAYER_SCOUT_ALARMS="$T/RESEARCH/tools/alarms" \
         LIVELAYER_LAB3="$T/LAB3/code" LIVELAYER_FEED_CODE="$T/FEED/code" LIVELAYER_E_PX2="$T/PRICES/code/e_px2" \
         LIVELAYER_PX3S="$T/PRICES/code/e_px2" LIVELAYER_A1PROD="$TREE/testbed/value_audit/code" LIVELAYER_NAUTILUS="$VA/prod_NAUTILUS_v4.py" \
         LIVELAYER_PRICE_MAKER="$T/LAYERS/scripts/price_v1/make_price_past_v1.py" METRICS_V1="$T/LAB3/METRICS_V1.tsv"
  export LIVELAYER_FEED_ROOT="$S_FEED_ROOT" LIVELAYER_REAL_ROOT="$S_OUT_ROOT"
  unset LIVELAYER_LAB_DAYS LAB3_PCT_ROOT LAB3_PCTX_ROOT LAB3_ROOT        # V1.4: the research stores are never an input (ll_l1_inputs)
}
iso_on(){      # every Python process logs each file it opens under FORBID outside this home (bin/isolation/sitecustomize.py)
  ISOLOG=$1; : > "$ISOLOG"
  if [ -n "$S_FORBID" ]; then
    export PYTHONPATH="$HOME_DIR/bin/isolation" CTXG_ISOLATE=1 CTXG_FORBID="$S_FORBID" CTXG_ISOLATION_LOG="$ISOLOG" CTXG_ALLOW="$HOME_DIR:$O"
  fi
}
iso_result(){
  if [ -z "$S_FORBID" ]; then echo "ISOLATION NOT CHECKED (FORBID is empty in the settings)"; return 0; fi
  if [ -s "$ISOLOG" ]; then
    echo "ISOLATION FAILED: $(cut -f4 "$ISOLOG" | sort -u | wc -l | tr -d ' ') files opened under $S_FORBID outside this home, first: $(cut -f4 "$ISOLOG" | sort -u | head -n 5 | tr '\n' ' ')"; return 3
  fi
  echo "ISOLATION OK: no Python process opened a file under $S_FORBID outside this home"; return 0
}
ledger(){ printf '%s\t%s\t%s\t%s\t%s\n' "$(date -u +%FT%TZ)" "$CMD" "$1" "$O" "$2" >> "$S_OUT/LIVE_LAYER_HOME_LEDGER_V1.tsv"; }
say(){ echo "$*" | tee -a "$O/RESULT.txt"; }

start_run(){   # $1 = the run folder's kind; sets O, the ledger line, the inputs record
  need PYTHON OUT
  [ -x "$PY" ] || die "PYTHON is not executable: $PY"
  outside "$S_OUT" OUT
  mkdir -p "$S_OUT" || die "OUT not writable: $S_OUT"
  O=$S_OUT/live_layer_$1_$(stamp); mkdir "$O" || die "run folder exists: $O"
  env_setup; iso_on "$O/ISOLATION.log"
  ledger START "live_layer $VERSION $1"
  trap 'rc=$?; if [ $rc = 0 ]; then ledger RESULT "$(tail -n 1 "$O/RESULT.txt" 2>/dev/null)"; else ledger FAILED "exit $rc"; fi' EXIT
  {
    echo "live_layer $VERSION | command $CMD | utc $(date -u +%FT%TZ) | home $HOME_DIR"
    echo "settings $SETTINGS $(s16 "$SETTINGS") | VENDOR.tsv $(s16 "$HOME_DIR/VENDOR.tsv") | live_layer.sh $(s16 "$HOME_DIR/live_layer.sh")"
    echo "python $PY | $("$PY" -c 'import sys; print(sys.version.split()[0])' 2>&1)"
  } > "$O/INPUTS.txt"
}

cmd_check(){
  need PYTHON FEED_ROOT OUT; local bad=0 k v
  [ -x "$PY" ] && echo "PYTHON $("$PY" -c 'import sys, numpy, pyarrow; print(sys.version.split()[0], "numpy", numpy.__version__, "pyarrow", pyarrow.__version__)' 2>&1)" || { echo "PYTHON NOT USABLE: $PY"; bad=1; }
  for k in FEED_ROOT OUT_ROOT STATE_DIR SPILL_DIR BANDS_CACHE LOG_DIR; do
    v=S_$k; if [ -z "${!v}" ]; then echo "$k EMPTY"; bad=1; elif [ -d "${!v}" ]; then echo "$k ok ${!v}"; else echo "$k MISSING ${!v}"; bad=1; fi
  done
  for f in "$HOME_DIR"/settings/data/coin_roster/ROSTER_*.csv "$HOME_DIR"/history/PCT24_SEED_*.arrow; do [ -f "$f" ] && echo "RELEASE ok ${f#$HOME_DIR/} $(s16 "$f")" || { echo "RELEASE MISSING $f"; bad=1; }; done   # V1.4
  [ -n "$S_OUTSIDE_ROOTS" ] && echo "OUTSIDE_ROOTS $S_OUTSIDE_ROOTS" || { echo "OUTSIDE_ROOTS EMPTY (V1.4: the start's guard needs them)"; bad=1; }
  [ -n "${S_LIVE_ROOTS:-}" ] && [ -n "${S_OWN_ROOTS:-}" ] && echo "LIVE_ROOTS $S_LIVE_ROOTS; OWN_ROOTS $S_OWN_ROOTS" || { echo "LIVE_ROOTS or OWN_ROOTS EMPTY (V1.4.1: the allow lists of a strict start)"; bad=1; }
  ls "$S_STATE_DIR"/shadow_ckpt_* > /dev/null 2>&1 && echo "CHECKPOINT newest $(ls -t "$S_STATE_DIR"/shadow_ckpt_* | head -n 1 | xargs basename)" || echo "CHECKPOINT none in STATE_DIR (a first start is COLD)"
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
  # V1.4.1 (LIVE4 judge 23:4xZ): the G1 fixture is a TEST store (TEST_FIXTURES/g1), never in the release; its manifest is; units refuses
  # cleanly, before any suite, when the store is missing or is not its manifest
  need TEST_FIXTURES
  "$PY" -B "$HOME_DIR/bin/g1_fixture_v1.py" check "$S_TEST_FIXTURES/g1" "$HOME_DIR/tests/ll/G1_FIXTURE_MANIFEST.tsv" >&2 \
    || die "TEST_FIXTURES/g1 is missing or not tests/ll/G1_FIXTURE_MANIFEST.tsv (copy it once: bin/g1_fixture_v1.py copy <research lab_days> $HOME_DIR 20261104 $S_TEST_FIXTURES/g1)"
  start_run units; U=$O/units; mkdir -p "$U"; SUITES_RC=0
  say "UNITS live_layer $VERSION from $HOME_DIR"
  suite home_fingerprints "$HOME_DIR" "$PY" -B bin/home_v1.py check
  suite machine_path_scan "$HOME_DIR" "$PY" -B bin/path_scan_v1.py
  suite home_own_tests "$HOME_DIR" "$PY" -B tests/test_live_layer_home_v1.py "$U/t_home"
  suite home_kit "$HOME_DIR" "$PY" -B tests/test_home_kit_v1.py "$U/t_kit"
  # V1.2: code/ (ARCHITECTURE.md 12): the register, the copies' check, the guards, the modules' tests, the gaps, the moved test, the mutants,
  # the gate's teeth, the planted scenario twice (byte-equal); the scenario's fixed folder is inside this run folder
  export LL_EQ_BASE="$O/eq"
  suite tests/test_register_v1 "$HOME_DIR" "$PY" -B tests/test_register_v1.py
  suite tests/ll/copies_v1 "$TL" "$PY" -B copies_v1.py --check
  for t in test_structure_v1 test_ll_modules_v1 test_ll_l4_export test_gaps_v1 test_livelayer_v1_feed_v5 test_v14_independent_v1 test_v141_r1_v1 run_mutants_v1; do suite "tests/ll/$t" "$TL" "$PY" -B "$t.py"; done   # V1.4: + test_v14_independent_v1
  suite tests/ll/test_relief_v162 "$TL" "$PY" -B test_relief_v162.py   # V1.6.2: freed memory handed back once a minute
  suite tests/ll/test_mediumzone_v163 "$TL" "$PY" -B test_mediumzone_v163.py   # V1.6.3: MallocMediumZone=0
  suite tests/ll/test_latestore_v164 "$TL" "$PY" -B test_latestore_v164.py   # V1.6.4: LATE rows in LateStore (columns), not dicts
  suite tests/ll/test_v15_live_set "$TL" "$PY" -B test_v15_live_set.py   # V1.5: the live set with A02N refuses every gap
  suite tests/ll/test_a02n_v5 "$TL" "$PY" -B test_a02n_v5.py 20261124   # V1.5: A02N on real live inputs (lab_days_live, OWN)
  suite tests/ll/gate_teeth "$TL" "$PY" -B equality_gate_v1.py --teeth
  suite planted_run_1 "$TL" "$PY" -B equality_scenario_v1.py "$HOME_DIR" "$O/twice_1"
  suite planted_run_2 "$TL" "$PY" -B equality_scenario_v1.py "$HOME_DIR" "$O/twice_2"
  suite planted_run_twice_equal "$TL" "$PY" -B equality_gate_v1.py "$O/twice_1" "$O/twice_2"
  local d t a yday
  yday=$("$PY" -c 'import datetime as d; print((d.datetime.now(d.timezone.utc) - d.timedelta(days=1)).strftime("%Y%m%d"))')
  [ -d "$S_FEED_ROOT/sealed/day=$yday" ] || yday=$(date -u +%Y%m%d)   # V1.3: a sealed day leaves the SSD when archived (J20265702): today's sealed hours then
  for d in code flow indicators book; do
    for t in $(cd "$LL/$d" && ls test_*.py 2>/dev/null); do
      case "$t" in
        test_livelayer_v1_a1_v3_vs_producer.py) a="$TREE/testbed/value_audit/code" ;;   # the A1 producer's folder (it imports prod_A1_v3 from there)
        test_livelayer_v1_shadow_v16.py) continue ;;                  # the paper branch (shadow v16 + paper): not installed; left out below
        test_livelayer_v1_band_v1.py)                                  # V1.4.1 (REVIEW_V1_4_R1 A7): G1-G3 on a research day copied once into tests/ll/fixtures
          suite "$d/${t%.py}" "$LL/$d" env LIVELAYER_LAB_DAYS="$S_TEST_FIXTURES/g1" "$PY" -B "$t" 20261104; continue ;;
        test_livelayer_v1_engine_v16_flow.py)                          # V1.4: it reads the research BUILT lab_days (OUTSIDE)
          say "left out (V1.4): $d/$t reads the research BUILT lab_days, an OUTSIDE input since V1.4 (bands: tests/ll/test_v14_independent_v1.py B1-B9, test_v141_r1_v1 C1-C4, test_gaps_v1 G5, the scenario)"; continue ;;
        test_live_book_v1.py)                                          # the real-day book test: V1.6: the newest sealed day of FEED_ROOT that holds a
          a=$(ls -d "$S_FEED_ROOT"/sealed/day=*/depthSnapshot 2>/dev/null | while read -r x; do [ -n "$(ls "$x" 2>/dev/null)" ] && basename "$(dirname "$x")"; done | sed 's/^day=//' | sort | tail -n 1)
          [ -n "$a" ] || a="$yday" ;;                                  # depth snapshot (DSK moves older hours off the SSD; 26 Nov kept 15-23Z, no snapshot)
        *) a="" ;;
      esac
      suite "$d/${t%.py}" "$LL/$d" "$PY" -B "$t" $a
    done
  done
  # TEST2's suite (V1.5: on the V1.4.2 pair engine_v16 + alarms_v4, the two-setting contract it was written for; V1.5's A02N addition: test_a02n_v5, test_v15_live_set; V1.2: the code/ files), as BUILD2 ran it (run_all_v2's list, here one by one)
  suite "tests/oracle_v2" "$LL/tests" "$PY" -B test_oracle_v2.py "$LIVELAYER_SCOUT_ALARMS" "$LIVELAYER_C22"
  for t in $(cd "$LL/tests" && ls test_LT*.py | grep -v -e LT20_ -e LT20b_); do
    suite "tests/${t%.py}" "$LL/tests" env LIVELAYER_ENGINE="$CODE/livelayer_v1_engine_v16.py" LIVELAYER_ALARMS="$CODE/livelayer_v1_alarms_v4.py" "$PY" -B "$t"
  done
  say "left out: tests/test_LT20_live_kill_a.py and test_LT20b_shadow_kill_a.py (they test the A/B split wip: feed_v6, shadow_v19, ABSPLIT_WORK;"
  say "          not the running layer); code/test_livelayer_v1_shadow_v16.py (the paper-trading branch, 'a separate, not-installed branch'"
  say "          per shadow_v18's docstring; its S19 needs the paper modules, which this home does not carry)"
  say "(V1.2) the code/ ... suites above run the tree/ files of V1.1 (the older editions' tests and kits read them there); the running"
  say "          code is code/: tests/ll, the planted scenario and TEST2's L-T suites (LIVELAYER_ENGINE, LIVELAYER_ALARMS = code/)"
  iso_result | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || SUITES_RC=3
  say "UNITS $([ $SUITES_RC = 0 ] && echo PASS || echo FAIL) | $O"
  return $SUITES_RC
}

cmd_equal(){   # equal <settings> <old edition folder>: the change gate (ARCHITECTURE.md 12.4), every run in this run folder
  local old=$1
  [ -f "$old/code/livelayer_v1_shadow_v18.py" ] || [ -f "$old/tree/team/LIVELAYER/code/livelayer_v1_shadow_v18.py" ] \
    || die "no live layer edition in $old (want code/livelayer_v1_shadow_v18.py of V1.2 on, or tree/team/LIVELAYER/code/ of V1.0-V1.1)"
  start_run equal; U=$O/units; mkdir -p "$U"; SUITES_RC=0; export LL_EQ_BASE="$O/eq"
  say "EQUAL live_layer $VERSION ($HOME_DIR) vs $old"
  suite scenario_old "$TL" "$PY" -B equality_scenario_v1.py "$old" "$O/old"
  suite scenario_new "$TL" "$PY" -B equality_scenario_v1.py "$HOME_DIR" "$O/new"
  suite EQUAL "$TL" "$PY" -B equality_gate_v1.py "$O/old" "$O/new"
  suite cross_new_from_old_slot "$TL" "$PY" -B equality_scenario_v1.py "$HOME_DIR" "$O/x_new_from_old" --warm-from "$O/old"
  suite cross_old_from_new_slot "$TL" "$PY" -B equality_scenario_v1.py "$old" "$O/x_old_from_new" --warm-from "$O/new"
  suite EQUAL_cross_install "$TL" "$PY" -B equality_gate_v1.py "$O/new" "$O/x_new_from_old" --cross
  suite EQUAL_cross_way_back "$TL" "$PY" -B equality_gate_v1.py "$O/old" "$O/x_old_from_new" --cross
  suite gate_teeth_code "$TL" "$PY" -B equality_gate_v1.py --teeth-code "$HOME_DIR" "$O/new"
  if [ -f "$old/tree/team/LIVELAYER/code/livelayer_v1_price.py" ] && [ ! -f "$old/code/ll_l0_base.py" ]; then
    suite verbatim "$TL" "$PY" -B verbatim_v1.py "$old" "$HOME_DIR"; fi
  iso_result | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || SUITES_RC=3
  say "EQUAL $([ $SUITES_RC = 0 ] && echo PASS || echo FAIL) | $O"
  return $SUITES_RC
}

cmd_render(){   # V1.1: into RENDER_DIR/<stamp>/, a stable folder the installed service reads its settings json from for as long as it runs
  need FEED_ROOT OUT_ROOT STATE_DIR SPILL_DIR BANDS_CACHE LOG_DIR OUTSIDE_ROOTS LIVE_ROOTS OWN_ROOTS SEED_DAYS RENDER_DIR OUT
  case "$S_RENDER_DIR" in /*) ;; *) die "RENDER_DIR must be an absolute path: $S_RENDER_DIR" ;; esac
  outside "$S_RENDER_DIR" RENDER_DIR
  case "$S_RENDER_DIR/" in "$S_OUT"/*) die "RENDER_DIR must not be under OUT (scratch run folders): $S_RENDER_DIR" ;; esac
  start_run render
  local RD=$S_RENDER_DIR/$(stamp); mkdir -p "$S_RENDER_DIR" && mkdir "$RD" || die "render folder not made: $RD"
  LL_HOME="$HOME_DIR" S_PYTHON="$S_PYTHON" S_FEED_ROOT="$S_FEED_ROOT" S_EXPORT_DIR="${S_EXPORT_DIR:-}" \
    S_OUT_ROOT="$S_OUT_ROOT" S_STATE_DIR="$S_STATE_DIR" S_SPILL_DIR="$S_SPILL_DIR" S_BANDS_CACHE="$S_BANDS_CACHE" \
    S_OUTSIDE_ROOTS="$S_OUTSIDE_ROOTS" S_LIVE_ROOTS="$S_LIVE_ROOTS" S_OWN_ROOTS="$S_OWN_ROOTS" S_SEED_DAYS="$S_SEED_DAYS" S_LOG_DIR="$S_LOG_DIR" \
    "$PY" -B "$HOME_DIR/bin/render_v1.py" "$RD" >> "$O/RESULT.txt" 2>&1; local r=$?
  iso_result | tee -a "$O/RESULT.txt"
  say "RENDER $([ $r = 0 ] && echo DONE || echo "FAILED rc $r") | files in $RD | log $O"
  return $([ $r = 0 ] && echo 0 || echo 3)
}

cmd_release(){   # release <settings> <NAME>: units first (FORBID required), then bin/home_v1.py release only on UNITS PASS + ISOLATION OK
  local name=$1 r
  [[ "$name" =~ ^[A-Z0-9_]+$ ]] || die "release <settings> <NAME> (capitals, digits, _), e.g. LIVE_LIVE_LAYER_V1_0"
  need FORBID; [ -e "$HOME_DIR/RELEASE_$name.json" ] && die "RELEASE_$name.json exists"
  ( cmd_units ); r=$?
  local last; last=$(ls -dt "$S_OUT"/live_layer_units_* 2>/dev/null | head -n 1)
  if [ $r != 0 ] || ! grep -q '^ISOLATION OK' "$last/RESULT.txt" || ! grep -q '^UNITS PASS' "$last/RESULT.txt"; then
    echo "RELEASE REFUSED: the units run $last is not UNITS PASS with ISOLATION OK"; return 3; fi
  "$PY" -B "$HOME_DIR/bin/home_v1.py" release "$name" && echo "units proof: $last"
}

cmd_submit(){   # submit units <claim>; <claim> = 8 digits from `python3 tools/job_alloc.py claim LIVE4 1` (H18); the job checks live_layer.sh's sha16 first
  need QUEUE; [ -d "$S_QUEUE/IN" ] || die "QUEUE has no IN folder: $S_QUEUE"
  [ "${1:-}" = units ] || die "submit units <claim>"
  [[ "${2:-}" =~ ^[0-9]{8}$ ]] || die "the claim number (8 digits, from tools/job_alloc.py claim LIVE4 1) is missing"
  [ -n "$S_MAX_JOB_MIN" ] && [ 30 -gt "$S_MAX_JOB_MIN" ] && die "units declares 30 minutes, over MAX_JOB_MIN $S_MAX_JOB_MIN"
  local n=$2_judge_LIVE4_live_layer_units me; me=$(s16 "$HOME_DIR/live_layer.sh")
  [ ! -e "$S_QUEUE/IN/$n.job.sh" ] || die "$S_QUEUE/IN/$n.job.sh exists"
  printf '# JOB %s -- live_layer %s units (the one command, from its home %s)\n# QUEUE %s (declared minutes: 30)\n# WRITES_MB: 300\n# MEM_MB: 4000\n# WRITES %s/live_layer_units_<stamp>/ only\n[ "$(shasum -a 256 %s/live_layer.sh | cut -c1-16)" = %s ] || { echo "STOP: live_layer.sh is not %s"; exit 9; }\nbash %s/live_layer.sh units %s\n' \
    "$n" "$VERSION" "$HOME_DIR" "$(basename "$S_QUEUE")" "$S_OUT" "$HOME_DIR" "$me" "$me" "$HOME_DIR" "$SETTINGS" > "$S_QUEUE/IN/$n.job.sh.part"
  mv -n "$S_QUEUE/IN/$n.job.sh.part" "$S_QUEUE/IN/$n.job.sh" && echo "queued $S_QUEUE/IN/$n.job.sh"
}

CMD=${1:-}; [ $# -ge 2 ] || { sed -n 2,17p "$0"; exit 2; }
load_settings "$2"; shift 2
case "$CMD" in
  check) cmd_check ;;
  units) cmd_units ;;
  equal) [ $# = 1 ] || die "equal <settings> <old edition folder>"; cmd_equal "$1" ;;
  render) cmd_render ;;
  read) [ $# = 1 ] && [ -f "$1/RESULT.txt" ] || die "read <settings> <run folder with RESULT.txt>"; cat "$1/RESULT.txt" ;;
  release) [ $# = 1 ] || die "release <settings> <NAME>"; cmd_release "$1" ;;
  submit) cmd_submit "$@" ;;
  *) sed -n 2,17p "$0"; exit 2 ;;
esac
