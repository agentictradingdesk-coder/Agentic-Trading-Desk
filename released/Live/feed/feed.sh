#!/bin/bash
# feed.sh V1.9 (Live/feed, LIVE4 30 Oct 2026; V1.9 6 Nov: the roster a release table (a home-relative ROSTER_DIR), no JOURNAL_HEALTH; V1.3 31 Oct: the gatekeeper's code by layer in code/; V1.4 31 Oct: the health's too; V1.5: the
# availability lane's too; V1.6: FEED-HL's, the Hyperliquid recorder; V1.7: FEED-A's, the Binance recorder, and the stream registry; TEST):
# THE ONE COMMAND of the market-data feed's home. The gatekeeper's and the health's code is the home's own (code/, ARCHITECTURE.md); the
# other services' scripts are copies inside this home (tree/, bin/), refactored one service an edition; this machine's paths come from one
# settings file (settings/*.env).
# .
#   bash feed.sh check  <settings>                  settings, python, data folders, home fingerprints, machine-path scan
#   bash feed.sh units  <settings>                  every test suite of the feed code, from this home, isolation proven (+ the gatekeeper's,
#                                                   the health's, the lane's and FEED-HL's guards, mutants and planted scenarios twice equal)
#   bash feed.sh equal  <settings> <old edition>    the change gates: the gatekeeper's and the health's scenario (planted + the recorders'
#                                                   health of 27-30 Oct, 3 hours of 30 Oct's RECV parts) and the lane's (planted + one real
#                                                   hour, its new side files EXACT) through the old edition's code and this home's code/,
#                                                   EQUAL byte for byte (health: but its code identity; the lane's real hour: but written_utc);
#                                                   FEED-HL's replay (V1.6: planted websocket frames through each side's entry; but the
#                                                   process id and memory, checked) and its teeth (planted behaviour changes caught);
#                                                   FEED-A's replay (V1.7: a scripted Binance websocket, planted REST answers, one planted
#                                                   clock, the hourly seal child; but the process id and memory, checked) and its teeth
#   bash feed.sh render <settings>                  this machine's recorder settings json and the 5 launchd plists (every key as
#                                                   installed), pointing at this home, into RENDER_DIR/<stamp>/ (nothing installed)
#   bash feed.sh read   <settings> <run folder>     the RESULT.txt of a finished units or render folder
#   bash feed.sh release <settings> <NAME>          units (FORBID required) and, only on UNITS PASS + ISOLATION OK, RELEASE_<NAME>.json
#   bash feed.sh submit <settings> units <claim>    the same units as a runner job (QUEUE in the settings)
# Services (what render writes the plists for, the stream registry's SERVICE_ROWS): FEED-A recorder (Binance futures,
# code/feed_v17_2_main.py: this home's code/, V1.7), FEED-HL (Hyperliquid,
# code/feed_v17_hl_main.py: this home's code/, V1.6),
# health (code/feed_v17_1_health_main.py: this home's code/, V1.4), gatekeeper (code/feed_gatekeeper_v4.py: this home's code/),
# availability lane (code/feed_v17_3_avail.py: this home's code/, V1.5). README.md.
# Exit: 0 done; 2 refused (settings, inputs); 3 a check or a suite failed (RESULT.txt says which).
set -uo pipefail
HOME_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
TREE=$HOME_DIR/tree; FD=$TREE/team/FEED; GK=$HOME_DIR/tests/gatekeeper; HC=$HOME_DIR/tests/health; AV=$HOME_DIR/tests/avail; HLT=$HOME_DIR/tests/hl; FAT=$HOME_DIR/tests/fa; VERSION=V1.10.6
KEYS=" PYTHON FEED_ROOT ROSTER_DIR HEALTH_OUT GATE_DIR AVAIL_OUT AVAIL_TMP AVAIL_LOGS DISKS LZ4_BIN RENDER_DIR OUT FORBID QUEUE MAX_JOB_MIN "
HOME_REL_KEYS=" ROSTER_DIR "   # V1.9: a value without a leading / names a folder of this home (the release tables in settings/data), made absolute here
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
  for k in $HOME_REL_KEYS; do local v=S_$k; case "${!v}" in ''|/*) ;; *) printf -v "S_$k" '%s' "$HOME_DIR/${!v}" ;; esac; done
  PY=$S_PYTHON
}
need(){ local k v; for k in "$@"; do v=S_$k; [ -n "${!v}" ] || die "settings: $k is empty"; done; }
outside(){ case "$1" in /*) ;; *) die "$2 must be an absolute path: $1" ;; esac; case "$1/" in "$HOME_DIR"/*) die "$2 must be outside this home: $1" ;; esac; }

env_setup(){   # every Python step: no byte code, the settings' values, nothing pointing into another tree (agent review note 6)
  unset PYTHONPATH PYTHONHOME PYTHONSTARTUP FEED_RELEASE_V17 LIVELAYER_FEED_CODE FEED_SIGNED_CODE GATE_V4 BUILD_ADAPTER FEED_CODE FEED_TEST_CODE FEED_ROOT
  export PYTHONDONTWRITEBYTECODE=1 PY="$S_PYTHON" TMPDIR="$O/tmp"; mkdir -p "$O/tmp"
  export FEED_V2_HEALTH="$S_FEED_ROOT/health" FEED_DISKS="$S_DISKS" FEED_TEST_SCRATCH="$O/tmp" LABCORE_GATE="$S_GATE_DIR/BACKFILL_GATE.txt"
  if [ -n "$S_LZ4_BIN" ]; then export LZ4_BIN="$S_LZ4_BIN"; else unset LZ4_BIN; fi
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
ledger(){ printf '%s\t%s\t%s\t%s\t%s\n' "$(date -u +%FT%TZ)" "$CMD" "$1" "$O" "$2" >> "$S_OUT/FEED_HOME_LEDGER_V1.tsv"; }
say(){ echo "$*" | tee -a "$O/RESULT.txt"; }

start_run(){   # $1 = the run folder's kind; sets O, the ledger line, the inputs record
  need PYTHON OUT
  [ -x "$PY" ] || die "PYTHON is not executable: $PY"
  outside "$S_OUT" OUT
  mkdir -p "$S_OUT" || die "OUT not writable: $S_OUT"
  O=$S_OUT/feed_$1_$(stamp); mkdir "$O" || die "run folder exists: $O"
  env_setup; iso_on "$O/ISOLATION.log"
  ledger START "feed $VERSION $1"
  trap 'rc=$?; if [ $rc = 0 ]; then ledger RESULT "$(tail -n 1 "$O/RESULT.txt" 2>/dev/null)"; else ledger FAILED "exit $rc"; fi' EXIT
  {
    echo "feed $VERSION | command $CMD | utc $(date -u +%FT%TZ) | home $HOME_DIR"
    echo "settings $SETTINGS $(s16 "$SETTINGS") | VENDOR.tsv $(s16 "$HOME_DIR/VENDOR.tsv") | feed.sh $(s16 "$HOME_DIR/feed.sh")"
    echo "python $PY | $("$PY" -c 'import sys; print(sys.version.split()[0])' 2>&1)"
  } > "$O/INPUTS.txt"
}

cmd_check(){
  need PYTHON FEED_ROOT ROSTER_DIR OUT; local bad=0 k v
  local pv; if [ -x "$PY" ] && pv=$("$PY" -c 'import sys, numpy, pyarrow, pytest; print(sys.version.split()[0], "numpy", numpy.__version__, "pyarrow", pyarrow.__version__, "pytest", pytest.__version__)' 2>&1); then
    echo "PYTHON $pv"; else echo "PYTHON NOT USABLE: $PY ($pv)"; bad=1; fi
  for k in FEED_ROOT ROSTER_DIR HEALTH_OUT GATE_DIR AVAIL_OUT AVAIL_TMP AVAIL_LOGS; do
    v=S_$k; if [ -z "${!v}" ]; then echo "$k EMPTY"; bad=1; elif [ -d "${!v}" ]; then echo "$k ok ${!v}"; else echo "$k MISSING ${!v}"; bad=1; fi
  done
  # V1.9: no JOURNAL_HEALTH (the gatekeeper takes no --health-dir: the old recorder's journal is not read)
  local rf; rf=$(cd "$S_ROSTER_DIR" 2>/dev/null && ls ROSTER_[0-9]*.csv 2>/dev/null | awk -v t="ROSTER_$(date -u +%Y%m%d).csv" '$0 <= t' | tail -n 1)   # V1.9 R1 A7c: the list in force today (the recorder's rule), not the newest by name
  [ -n "$rf" ] && echo "ROSTER in force today $rf" || { echo "ROSTER_DIR holds no ROSTER_<date>.csv dated today or before"; bad=1; }
  [ -f "$S_GATE_DIR/RECORDER_HEALTH.txt" ] && echo "RECORDER_HEALTH $(head -n 1 "$S_GATE_DIR/RECORDER_HEALTH.txt" | cut -c1-20)"   # V1.10.1: the real reading
  [ -f "$S_GATE_DIR/RECORDER_STATE.txt" ] && echo "RECORDER_STATE $(head -n 1 "$S_GATE_DIR/RECORDER_STATE.txt" | cut -c1-20)" || echo "RECORDER_STATE not written yet ($S_GATE_DIR): the gatekeeper writes it"
  if [ -z "$S_DISKS" ]; then echo "DISKS EMPTY (name=path,... or NONE: health refuses to start without it)"; bad=1
  elif [ "$S_DISKS" = NONE ]; then echo "DISKS NONE (health watches no disk)"
  else for kv in ${S_DISKS//,/ }; do [ -d "${kv#*=}" ] && echo "DISK ok $kv" || echo "DISK MISSING $kv (health reports it as missing)"; done; fi
  outside "$S_OUT" OUT; mkdir -p "$S_OUT" 2>/dev/null && [ -w "$S_OUT" ] && echo "OUT ok $S_OUT" || { echo "OUT NOT WRITABLE $S_OUT"; bad=1; }
  [ -n "$S_RENDER_DIR" ] && outside "$S_RENDER_DIR" RENDER_DIR && echo "RENDER_DIR $S_RENDER_DIR (the installed recorder reads its settings json from here: the machine's own disk, never cleaned)" || echo "RENDER_DIR empty: render refused"
  if [ -n "$S_LZ4_BIN" ]; then [ -x "$S_LZ4_BIN" ] && echo "LZ4_BIN ok $S_LZ4_BIN" || { echo "LZ4_BIN NOT EXECUTABLE $S_LZ4_BIN"; bad=1; }; else echo "LZ4_BIN empty (the node lane's default /opt/homebrew/bin/lz4: $([ -x /opt/homebrew/bin/lz4 ] && echo present || echo ABSENT))"; fi
  [ -z "$S_FORBID" ] && echo "FORBID empty: units will not prove isolation" || echo "FORBID $S_FORBID"
  "$PY" -B "$HOME_DIR/bin/home_v1.py" check || bad=1
  "$PY" -B "$HOME_DIR/bin/path_scan_v1.py" | tail -n 3 || bad=1
  [ $bad = 0 ] && echo "CHECK OK" || { echo "CHECK FAILED"; return 3; }
}

suite(){   # suite <name> <folder> <command...>: one suite, its log, its last line; rc into SUITES_RC. A log showing no test ran FAILS
  local n=$1 d=$2 r; shift 2      # (agent review blocker 1: a pytest-only file run by python ran 0 tests and counted as a pass)
  ( cd "$d" && "$@" ) > "$U/$n.log" 2>&1; r=$?
  if [ $r = 0 ] && { [ ! -s "$U/$n.log" ] || grep -qE 'Ran 0 tests|no tests ran|collected 0 items' "$U/$n.log"; }; then
    echo "NO TEST RAN (empty log or 0 tests): counted as a failure" >> "$U/$n.log"; r=4; fi
  say "$(printf '%-26s rc %s | %s' "$n" "$r" "$(grep -v '^\s*$' "$U/$n.log" | tail -n 1 | cut -c1-150)")"
  [ $r = 0 ] || SUITES_RC=3
}

cmd_units(){
  need DISKS; start_run units; U=$O/units; mkdir -p "$U"; SUITES_RC=0
  say "UNITS feed $VERSION from $HOME_DIR"
  suite home_fingerprints "$HOME_DIR" "$PY" -B bin/home_v1.py check
  suite machine_path_scan "$HOME_DIR" "$PY" -B bin/path_scan_v1.py
  suite home_own_tests "$HOME_DIR" "$PY" -B tests/test_feed_home_v1.py "$U/t_home"
  suite home_kit "$HOME_DIR" "$PY" -B tests/test_home_kit_v1.py "$U/t_kit"
  local t   # the release suite V1_7_6 (tests_v17/run_all_v17_6.sh's list, run here one by one without -I so the isolation hook loads)
  for t in test_v16_coinlist test_v16_final test_v16_recvp99 test_v16_nodecheck test_v16_ratios test_v16_pollers \
           test_v16_recvhook test_v16_phone test_v16_nodelane test_v16_refill test_v16_restrefill test_v16_cadence \
           test_v16_read test_v16_contract_adapter test_v17_2_refill; do   # V1.4: the 4 health tests moved to tests/health; V1.5: test_v17_3_avail to tests/avail; V1.5.1: test_v17_3_1_read too (its fixture is test_v17_3_avail)
    suite "$t" "$FD/tests_v17" "$PY" -B "$t.py"
  done
  for t in $(cd "$FD/tests" && ls test_feed_v2_*.py 2>/dev/null | grep -v absplit); do   # V1.6: test_feed_hl_v1 moved to tests/hl
    suite "${t%.py}" "$FD/tests" "$PY" -B "$t"
  done
  # the gatekeeper (V1.3: code/, ARCHITECTURE.md 12): V3's tests, the ticks, TEST2's load gate (gate_iface_v4 loads code/), the guards
  suite gk_test_feed_gatekeeper "$GK" "$PY" -B test_feed_gatekeeper.py
  suite gk_test_ticks_v1 "$GK" "$PY" -B test_ticks_v1.py
  suite gk_test_gate_v4 "$GK/gate_v4_test2" "$PY" -B -m pytest -q -c "$HOME_DIR/pytest.ini" --rootdir "$HOME_DIR" -p no:cacheprovider --basetemp "$U/t_gate_v4" test_gate_v4.py
  suite test_structure_v1 "$HOME_DIR/tests" "$PY" -B -m pytest -q -c "$HOME_DIR/pytest.ini" --rootdir "$HOME_DIR" -p no:cacheprovider test_structure_v1.py
  suite agent_files_guard "$HOME_DIR/tests" "$PY" -B test_register_v1.py "$HOME_DIR" "$U/t_register"   # V1.5.2: REGISTER, TOOL.json, DATA_DICTIONARY true (the area pages: from the install, release job)
  suite gk_run_mutants_gate_v1 "$GK" "$PY" -B run_mutants_gate_v1.py
  suite gk_planted_run_1 "$GK" "$PY" -B equality_scenario_v1.py "$HOME_DIR/code" "$O/gk_twice_1"
  suite gk_planted_run_2 "$GK" "$PY" -B equality_scenario_v1.py "$HOME_DIR/code" "$O/gk_twice_2"
  suite gk_planted_run_twice_equal "$GK" "$PY" -B equality_gate_v1.py "$O/gk_twice_1" "$O/gk_twice_2"
  # the health (V1.4: code/, ARCHITECTURE.md 12): the 4 moved tests, the gap tests, the mutants, the planted scenario twice equal
  for t in test_v16_health test_v16_health_proc test_v17_1_health_kline test_v17_1_2_health_hl_limits test_health_gaps_v1; do
    suite "hc_$t" "$HC" "$PY" -B "$t.py"
  done
  suite hc_run_mutants_health_v1 "$HC" "$PY" -B run_mutants_health_v1.py
  suite hc_planted_run_1 "$HC" "$PY" -B equality_scenario_v1.py "$HOME_DIR/code" "$O/hc_twice_1"
  suite hc_planted_run_2 "$HC" "$PY" -B equality_scenario_v1.py "$HOME_DIR/code" "$O/hc_twice_2"
  suite hc_planted_run_twice_equal "$HC" "$PY" -B equality_gate_v1.py "$O/hc_twice_1" "$O/hc_twice_2" "$HOME_DIR/code" "$HOME_DIR/code"
  # the availability lane (V1.5: code/, ARCHITECTURE.md 12): the moved test, the gap tests, the mutants, the gate's teeth, the planted scenario twice equal
  for t in test_v17_3_avail test_avail_gaps_v1 test_v17_3_1_read; do
    suite "av_$t" "$AV" "$PY" -B "$t.py"
  done
  suite av_run_mutants_avail_v1 "$AV" "$PY" -B run_mutants_avail_v1.py
  suite av_budget_v1 "$AV" "$PY" -B test_avail_budget_v1.py "$HOME_DIR/code" --mutants   # V1.10.2: a run is bounded (hours, seconds)
  suite av_keycounts_v1 "$AV" "$PY" -B test_keycounts_v1.py "$HOME_DIR"   # V1.10.4: key counts on arrow columns, not two Python sets
  suite av_streamparts_v1 "$AV" "$PY" -B test_streamparts_v1.py "$HOME_DIR"   # V1.10.6: live parts read one batch at a time, system pool
  suite av_gate_teeth "$AV" "$PY" -B equality_gate_v1.py --teeth
  suite av_planted_run_1 "$AV" "$PY" -B equality_scenario_v1.py "$HOME_DIR/code" "$O/av_twice_1"
  suite av_planted_run_2 "$AV" "$PY" -B equality_scenario_v1.py "$HOME_DIR/code" "$O/av_twice_2"
  suite av_planted_run_twice_equal "$AV" "$PY" -B equality_gate_v1.py "$O/av_twice_1" "$O/av_twice_2"
  # FEED-HL, the Hyperliquid recorder (V1.6: code/, docs/DESIGN_feed_V1_6_hl.md): the moved test, the gap tests, the mutants, the gate's teeth,
  # the replay (planted websocket frames and info answers through the entry) twice equal
  for t in test_feed_hl_v1 test_hl_gaps_v1; do
    suite "hl_$t" "$HLT" "$PY" -B "$t.py"
  done
  suite hl_run_mutants_hl_v1 "$HLT" "$PY" -B run_mutants_hl_v1.py
  suite hl_gate_teeth "$HLT" "$PY" -B equality_gate_v1.py --teeth
  suite hl_planted_run_1 "$HLT" "$PY" -B equality_scenario_v1.py "$HOME_DIR/code" "$O/hl_twice_1"
  suite hl_planted_run_2 "$HLT" "$PY" -B equality_scenario_v1.py "$HOME_DIR/code" "$O/hl_twice_2"
  suite hl_planted_run_twice_equal "$HLT" "$PY" -B equality_gate_v1.py "$O/hl_twice_1" "$O/hl_twice_2"
  # FEED-A, the Binance recorder (V1.7: code/fa_*, docs/DESIGN_feed_V1_7_fa.md): the stream registry against every copy (guard S10), the
  # moved suites run on code/fa_*, the gap tests, the mutants, the gate's teeth, the replay (scripted websocket, planted REST, the seal child) twice equal
  for t in test_registry_v1 test_fa_moved_v1 test_fa_gaps_v1; do
    suite "fa_$t" "$FAT" "$PY" -B "$t.py"
  done
  suite fa_run_mutants_fa_v1 "$FAT" "$PY" -B run_mutants_fa_v1.py
  suite fa_gate_teeth "$FAT" "$PY" -B equality_gate_v1.py --teeth
  suite fa_planted_run_1 "$FAT" "$PY" -B equality_scenario_v1.py "$HOME_DIR/code" "$O/fa_twice_1"
  suite fa_planted_run_2 "$FAT" "$PY" -B equality_scenario_v1.py "$HOME_DIR/code" "$O/fa_twice_2"
  suite fa_planted_run_twice_equal "$FAT" "$PY" -B equality_gate_v1.py "$O/fa_twice_1" "$O/fa_twice_2"
  suite anchor_units "$TREE/team/LIVE4/wip/ANCHOR_FIX_20261029" "$PY" -B test_feed_v17_2_anchor.py
  suite anchor_wiring "$TREE/team/LIVE4/wip/ANCHOR_FIX_20261029" env FEED_RELEASE_V17="$FD/release_v17_2" "$PY" -B test_feed_v17_2_wiring.py "$TREE/team/LIVE4/wip/ANCHOR_FIX_20261029"
  say "left out: FEED/tests/test_T*.py (the T1-T27 harness: real processes killed, soaks, 429 storms; minutes to hours each; run in the"
  say "          dev tree before each recorder release, receipts TESTS_V1_7_3_*_RESULT.txt); test_feed_v2_absplit*.py (they test a wip A/B"
  say "          split build named by FEED_CODE, not the released code; absplit_proc also needs the websockets package, not used by the feed)"
  say "          test_v16_read: its 2 real-hour checks skip (their own skipUnless FEED_ROOT; units unset FEED_ROOT: they read recorded hours, data not code)"
  iso_result | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || SUITES_RC=3
  [ -z "$S_FORBID" ] && say "NOTE: FORBID is empty, so this run proves no isolation and cannot back a release"
  say "UNITS $([ $SUITES_RC = 0 ] && echo PASS || echo FAIL) | $O"
  return $SUITES_RC
}

HEALTH_DAYS="2026-10-27 2026-10-28 2026-10-29 2026-10-30"   # the recorders' health of sealed days: both scenarios' real part (fixed)
RECV_HOURS="2026103010 2026103011 2026103012"                 # V1.4: 3 hours of the recorder's RECV epochs and parts (the health's RECV_P99)
AV_REAL="forceOrder,markPrice,openInterest"                   # V1.5: the availability lane's real hour: its 3 small streams (the code is stream-generic)
cmd_equal(){   # equal <settings> <old edition folder>: the gatekeeper's and the health's scenario, old edition's code vs this home's code/
  local old=$1 oc hc ac lc fac d h n H HH hm hp st x
  need FEED_ROOT
  if [ -f "$old/code/gk_l0_base.py" ]; then oc=$old/code; elif [ -f "$old/tree/team/FEED/code/feed_gatekeeper_v4.py" ]; then oc=$old/tree/team/FEED/code
  else die "no gatekeeper in $old (want code/ of V1.3 or later, or tree/team/FEED/code/ of V1.0-V1.2)"; fi
  if [ -f "$old/code/hc_l0_base.py" ]; then hc=$old/code; elif [ -f "$old/tree/team/FEED/release_v17_1_1/feed_v17_1_health_main.py" ]; then hc=$old/tree/team/FEED/release_v17_1_1
  else die "no health in $old (want code/ of V1.4 or later, or tree/team/FEED/release_v17_1_1/ of V1.0-V1.3)"; fi
  if [ -f "$old/code/av_l0_base.py" ]; then ac=$old/code; elif [ -f "$old/tree/team/FEED/release_v17_3_2/feed_v17_3_avail.py" ]; then ac=$old/tree/team/FEED/release_v17_3_2
  else die "no availability lane in $old (want code/ of V1.5 or later, or tree/team/FEED/release_v17_3_2/ of V1.0-V1.4)"; fi
  if [ -f "$old/code/hl_l0_base.py" ]; then lc=$old/code
  elif [ -f "$old/tree/team/FEED/release_v17_1/feed_v17_hl_main.py" ] && [ -f "$old/tree/team/FEED/code/feed_hl_v1.py" ]; then lc=$old/tree/team/FEED/release_v17_1
  else die "no FEED-HL in $old (want code/ of V1.6 or later, or tree/team/FEED/release_v17_1/ with ../code/feed_hl_v1.py of V1.0-V1.5)"; fi
  if [ -f "$old/code/fa_l0_base.py" ]; then fac=$old/code
  elif [ -f "$old/tree/team/FEED/release_v17_2/feed_v17_2_main.py" ]; then fac=$old/tree/team/FEED/release_v17_2
  else die "no FEED-A in $old (want code/ of V1.7 or later, or tree/team/FEED/release_v17_2/feed_v17_2_main.py of V1.0-V1.6)"; fi
  start_run equal; U=$O/units; mkdir -p "$U" "$O/health" "$O/recv"; SUITES_RC=0
  say "EQUAL feed $VERSION gatekeeper ($HOME_DIR/code) vs $oc; health ($HOME_DIR/code) vs $hc; availability lane ($HOME_DIR/code) vs $ac; FEED-HL ($HOME_DIR/code) vs $lc; FEED-A ($HOME_DIR/code) vs $fac"
  for d in $HEALTH_DAYS; do      # copied in by the shell: the Python steps read only this run folder (isolation)
    for n in health hl_health; do
      [ -f "$S_FEED_ROOT/health/${n}_$d.jsonl" ] || { say "REFUSED: the scenarios need $S_FEED_ROOT/health/${n}_$d.jsonl"; say "EQUAL FAIL | $O"; return 3; }
      cp "$S_FEED_ROOT/health/${n}_$d.jsonl" "$O/health/"
    done
  done
  for h in $RECV_HOURS; do
    ls "$S_FEED_ROOT/health/RECV_HIST_$h."*.bin > /dev/null 2>&1 || { say "REFUSED: the health scenario needs $S_FEED_ROOT/health/RECV_HIST_$h.*.bin"; say "EQUAL FAIL | $O"; return 3; }
    cp "$S_FEED_ROOT/health/RECV_EPOCH_$h."*.start "$S_FEED_ROOT/health/RECV_HIST_$h."*.bin "$O/recv/"
  done
  suite scenario_old "$GK" "$PY" -B equality_scenario_v1.py "$oc" "$O/old" "$O/health"
  suite scenario_new "$GK" "$PY" -B equality_scenario_v1.py "$HOME_DIR/code" "$O/new" "$O/health"
  suite EQUAL "$GK" "$PY" -B equality_gate_v1.py "$O/old" "$O/new" $(grep -q RECORDER_HEALTH "$oc/gk_l0_base.py" 2>/dev/null || echo --declared-v1_10_1)   # V1.10.1: the declared RECORDER_HEALTH change mapped back
  [ -f "$oc/feed_gatekeeper_v4.py" ] && [ ! -f "$oc/gk_l0_base.py" ] && suite verbatim "$GK" "$PY" -B verbatim_v1.py "$oc" "$HOME_DIR/code"
  suite hc_scenario_old "$HC" "$PY" -B equality_scenario_v1.py "$hc" "$O/hc_old" "$O/health" "$O/recv"
  suite hc_scenario_new "$HC" "$PY" -B equality_scenario_v1.py "$HOME_DIR/code" "$O/hc_new" "$O/health" "$O/recv"
  suite hc_EQUAL "$HC" "$PY" -B equality_gate_v1.py "$O/hc_old" "$O/hc_new" "$hc" "$HOME_DIR/code"
  [ ! -f "$hc/hc_l0_base.py" ] && suite hc_verbatim "$HC" "$PY" -B verbatim_v1.py "$hc" "$HOME_DIR/code"
  # the availability lane (V1.5): the planted scenario old vs new, verbatim; then ONE REAL HOUR: the newest sealed hour but one (its
  # H+1 is sealed too), its 3 small streams (AV_REAL), live parts of H-1, H, H+1, the sealed files and MANIFESTs copied in by the
  # shell; the old and the new lane on the copy, outputs EQUAL but written_utc (gate --real), logs the same, and the new side files
  # EXACT by an independent recomputation (check_avail_exact_v1.py: the first declaration per key from the raw parts)
  suite av_scenario_old "$AV" env FEED_AVAIL_MAX_HOURS=99 FEED_AVAIL_MAX_S=99999 "$PY" -B equality_scenario_v1.py "$ac" "$O/av_old"   # V1.10.4: the old edition (V1.10.3) has the budget too; both sides unbounded
  suite av_scenario_new "$AV" env FEED_AVAIL_MAX_HOURS=99 FEED_AVAIL_MAX_S=99999 "$PY" -B equality_scenario_v1.py "$HOME_DIR/code" "$O/av_new"   # V1.10.2: the budget not binding, so the scenario equals the old lane; the budget itself: test_avail_budget_v1
  suite av_EQUAL "$AV" "$PY" -B equality_gate_v1.py "$O/av_old" "$O/av_new"
  [ ! -f "$ac/av_l0_base.py" ] && suite av_verbatim "$AV" "$PY" -B verbatim_v1.py "$ac" "$HOME_DIR/code"
  # FEED-HL (V1.6): the replay old vs new (the old side is the OLD INSTALL's own entry and feed_hl_v1), verbatim, and the replay's teeth
  # (planted behaviour changes on copies of code/: the gate must say NOT EQUAL for each, EQUAL for the unpatched copy twice)
  suite hl_scenario_old "$HLT" "$PY" -B equality_scenario_v1.py "$lc" "$O/hl_old"
  suite hl_scenario_new "$HLT" "$PY" -B equality_scenario_v1.py "$HOME_DIR/code" "$O/hl_new"
  suite hl_EQUAL "$HLT" "$PY" -B equality_gate_v1.py "$O/hl_old" "$O/hl_new"
  [ ! -f "$lc/hl_l0_base.py" ] && suite hl_verbatim "$HLT" "$PY" -B verbatim_v1.py "$lc" "$HOME_DIR/code"
  suite hl_replay_teeth "$HLT" "$PY" -B run_mutants_hl_v1.py --scenario
  # FEED-A (V1.7): the replay old vs new (the old side is the OLD INSTALL's own release_v17_2 entry and its twin files), verbatim, and the
  # replay's teeth (planted behaviour changes on copies of code/: NOT EQUAL for each, EQUAL for the unpatched copy twice)
  suite fa_scenario_old "$FAT" "$PY" -B equality_scenario_v1.py "$fac" "$O/fa_old"
  suite fa_scenario_new "$FAT" "$PY" -B equality_scenario_v1.py "$HOME_DIR/code" "$O/fa_new"
  suite fa_EQUAL "$FAT" "$PY" -B equality_gate_v1.py "$O/fa_old" "$O/fa_new"
  [ ! -f "$fac/fa_l0_base.py" ] && suite fa_verbatim "$FAT" "$PY" -B verbatim_v1.py "$fac" "$HOME_DIR/code"
  suite fa_replay_teeth "$FAT" "$PY" -B run_mutants_fa_v1.py --scenario
  H=$(ls "$S_FEED_ROOT"/sealed/day=*/SEALED_*.ok 2>/dev/null | sed 's/.*SEALED_\([0-9]*\)\.ok$/\1/' | sort | tail -n 2 | head -n 1)
  [[ "$H" =~ ^[0-9]{10}$ ]] || { say "REFUSED: no sealed hour in $S_FEED_ROOT/sealed"; say "EQUAL FAIL | $O"; return 3; }
  read -r hm hp <<< "$("$PY" -B -c 'import calendar, sys, time; t = calendar.timegm(time.strptime(sys.argv[1], "%Y%m%d%H")); print(time.strftime("%Y%m%d%H", time.gmtime(t - 3600)), time.strftime("%Y%m%d%H", time.gmtime(t + 3600)))' "$H")"
  HH=${H:8:2}; say "availability real hour $H (live parts $hm $H $hp; streams $AV_REAL)"
  for st in ${AV_REAL//,/ }; do
    ls "$S_FEED_ROOT/live/hour=$H/$st.r"*.arrow > /dev/null 2>&1 || { say "REFUSED: no live part of $st in hour $H (the proof would be vacuous: NO_LIVE_PARTS)"; say "EQUAL FAIL | $O"; return 3; }
    for h in $hm $H $hp; do
      mkdir -p "$O/av_root/live/hour=$h"; cp "$S_FEED_ROOT/live/hour=$h/$st."* "$O/av_root/live/hour=$h/" 2>/dev/null || true
    done
    for d in ${hm:0:8} ${H:0:8}; do
      mkdir -p "$O/av_root/sealed/day=$d/$st"
      for x in "$S_FEED_ROOT/sealed/day=$d/$st/hour=$HH."*parquet "$S_FEED_ROOT/sealed/day=$d/$st/"*".late_by_$H.parquet"; do [ -f "$x" ] && cp "$x" "$O/av_root/sealed/day=$d/$st/"; done
    done
  done
  for d in ${hm:0:8} ${H:0:8}; do cp "$S_FEED_ROOT/sealed/day=$d/MANIFEST.tsv" "$O/av_root/sealed/day=$d/" 2>/dev/null || true; done
  suite av_real_old "$AV" "$PY" -B "$ac/feed_v17_3_avail.py" --root "$O/av_root" --out "$O/av_real_old" --hours "$H" --streams "$AV_REAL" --code-sha16 EQUAL_REAL
  suite av_real_new "$AV" "$PY" -B "$HOME_DIR/code/feed_v17_3_avail.py" --root "$O/av_root" --out "$O/av_real_new" --hours "$H" --streams "$AV_REAL" --code-sha16 EQUAL_REAL
  suite av_real_EQUAL "$AV" "$PY" -B equality_gate_v1.py "$O/av_real_old" "$O/av_real_new" --real
  suite av_real_logs_same "$AV" diff -s "$U/av_real_old.log" "$U/av_real_new.log"
  for st in ${AV_REAL//,/ }; do
    suite "av_real_exact_$st" "$FD/release_v17_3_2" "$PY" -B check_avail_exact_v1.py "$O/av_root" "$O/av_real_new" "$st" "$H"
  done
  iso_result | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || SUITES_RC=3
  say "EQUAL $([ $SUITES_RC = 0 ] && echo PASS || echo FAIL) | $O"
  return $SUITES_RC
}

cmd_render(){   # RENDER_DIR/<stamp>: a stable folder the installed services read for as long as they run (never OUT: agent review blocker 5)
  need FEED_ROOT ROSTER_DIR HEALTH_OUT GATE_DIR AVAIL_OUT AVAIL_TMP AVAIL_LOGS DISKS RENDER_DIR
  outside "$S_RENDER_DIR" RENDER_DIR
  case "$S_RENDER_DIR/" in "$S_OUT"/*|"$S_AVAIL_TMP"/*) die "RENDER_DIR must not be under OUT or AVAIL_TMP (scratch): $S_RENDER_DIR" ;; esac
  start_run render
  local RD=$S_RENDER_DIR/$(stamp); mkdir -p "$S_RENDER_DIR" && mkdir "$RD" || die "render folder not made: $RD"
  FEED_HOME="$HOME_DIR" S_PYTHON="$S_PYTHON" S_FEED_ROOT="$S_FEED_ROOT" S_ROSTER_DIR="$S_ROSTER_DIR" S_HEALTH_OUT="$S_HEALTH_OUT" \
    S_GATE_DIR="$S_GATE_DIR" S_AVAIL_OUT="$S_AVAIL_OUT" S_AVAIL_TMP="$S_AVAIL_TMP" \
    S_AVAIL_LOGS="$S_AVAIL_LOGS" S_DISKS="$S_DISKS" "$PY" -B "$HOME_DIR/bin/render_v1.py" "$RD" >> "$O/RESULT.txt" 2>&1; local r=$?
  iso_result | tee -a "$O/RESULT.txt"
  say "RENDER $([ $r = 0 ] && echo DONE || echo "FAILED rc $r") | files in $RD | log $O"
  return $([ $r = 0 ] && echo 0 || echo 3)
}

cmd_release(){   # release <settings> <NAME>: units first (FORBID required), then bin/home_v1.py release only on UNITS PASS + ISOLATION OK
  local name=$1 r
  [[ "$name" =~ ^[A-Z0-9_]+$ ]] || die "release <settings> <NAME> (capitals, digits, _), e.g. LIVE_FEED_V1_0"
  need FORBID; [ -e "$HOME_DIR/RELEASE_$name.json" ] && die "RELEASE_$name.json exists"
  ( cmd_units ); r=$?
  local last; last=$(ls -dt "$S_OUT"/feed_units_* 2>/dev/null | head -n 1)
  if [ $r != 0 ] || ! grep -q '^ISOLATION OK' "$last/RESULT.txt" || ! grep -q '^UNITS PASS' "$last/RESULT.txt"; then
    echo "RELEASE REFUSED: the units run $last is not UNITS PASS with ISOLATION OK"; return 3; fi
  "$PY" -B "$HOME_DIR/bin/home_v1.py" release "$name" && echo "units proof: $last"
}

cmd_submit(){   # submit units <claim>; <claim> = 8 digits from `python3 tools/job_alloc.py claim LIVE4 1` (H18); the job checks feed.sh's sha16 first
  need QUEUE; [ -d "$S_QUEUE/IN" ] || die "QUEUE has no IN folder: $S_QUEUE"
  [ "${1:-}" = units ] || die "submit units <claim>"
  [[ "${2:-}" =~ ^[0-9]{8}$ ]] || die "the claim number (8 digits, from tools/job_alloc.py claim LIVE4 1) is missing"
  [ -n "$S_MAX_JOB_MIN" ] && [ 20 -gt "$S_MAX_JOB_MIN" ] && die "units declares 20 minutes, over MAX_JOB_MIN $S_MAX_JOB_MIN"
  local n=$2_judge_LIVE4_feed_units me; me=$(s16 "$HOME_DIR/feed.sh")
  [ ! -e "$S_QUEUE/IN/$n.job.sh" ] || die "$S_QUEUE/IN/$n.job.sh exists"
  printf '# JOB %s -- feed %s units (the one command, from its home %s)\n# QUEUE %s (declared minutes: 20)\n# WRITES_MB: 200\n# MEM_MB: 2000\n# WRITES %s/feed_units_<stamp>/ only\n[ "$(shasum -a 256 %s/feed.sh | cut -c1-16)" = %s ] || { echo "STOP: feed.sh is not %s"; exit 9; }\nbash %s/feed.sh units %s\n' \
    "$n" "$VERSION" "$HOME_DIR" "$(basename "$S_QUEUE")" "$S_OUT" "$HOME_DIR" "$me" "$me" "$HOME_DIR" "$SETTINGS" > "$S_QUEUE/IN/$n.job.sh.part"
  mv -n "$S_QUEUE/IN/$n.job.sh.part" "$S_QUEUE/IN/$n.job.sh" && echo "queued $S_QUEUE/IN/$n.job.sh"
}

CMD=${1:-}; [ $# -ge 2 ] || { sed -n 2,27p "$0"; exit 2; }
load_settings "$2"; shift 2
case "$CMD" in
  check) cmd_check ;;
  units) cmd_units ;;
  equal) [ $# = 1 ] || die "equal <settings> <old edition folder>"; cmd_equal "$1" ;;
  render) cmd_render ;;
  read) [ $# = 1 ] && [ -f "$1/RESULT.txt" ] || die "read <settings> <run folder with RESULT.txt>"; cat "$1/RESULT.txt" ;;
  release) [ $# = 1 ] || die "release <settings> <NAME>"; cmd_release "$1" ;;
  submit) cmd_submit "$@" ;;
  *) sed -n 2,27p "$0"; exit 2 ;;
esac
