#!/bin/bash
# live_inputs.sh (Live/live_inputs, LIVE4 2 Nov 2026; V0_13 6 Nov 2026: 24/7 with the day roll in place, independent of any backtest; V0_14: WARM starts in seconds on the shared kit, design B; TEST):
# the classification inputs and context readings, live, each minute and 5 s tick. RUN_MIN 0 = forever (the services); > 0 = minutes (smokes).
#   bash live_inputs.sh check <settings>   settings keys and folders
#   bash live_inputs.sh units <settings>   the tests in tests/
#   bash live_inputs.sh run   <settings>   the main process, in the foreground
#   bash live_inputs.sh coin  <settings>   the coin readings, a second process
#   bash live_inputs.sh ctxm  <settings>   the 857 market context names (CTXPROD family_at), a fourth process
#   bash live_inputs.sh flush <settings>   FDAOIV and FLUSH14 readings, a third process, sends nothing
#   bash live_inputs.sh keep  <settings>   day folders of OUT and COIN_OUT older than 2 days move to ARCHIVE
#   bash live_inputs.sh seal  <settings> <YYYYMMDD>   this tool's own rows of a day into OWN_DAYS/day=<D>/ARRAYS.npz (main does it at 00:02Z)
#   bash live_inputs.sh startcheck <settings> <receipt>   START OK when the first 3 ticks printed, no error, each under 1 s (exit 0; 1 failed; 2 not yet)
set -uo pipefail
ulimit -n "$(sysctl -n kern.maxfilesperproc 2>/dev/null || echo 10240)" 2>/dev/null || ulimit -n 10240 2>/dev/null   # memory maps hold a file each: launchd starts a service with 256 open files (coin, ctxm: Errno 24 at 14:42Z)
HOME_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
KEYS="PYTHON LAYER0_CODE FEED_CODE CONVERTER FEED_ROOT STATE_DIR ROSTER_TSV OUT WAIT_S RUN_MIN FEEDPACK LIVE_LAYER_CODE FEEDBOOK COST_CODE ADDON_CODE LAB3 SEED_DAYS SEED_LAST OWN_DAYS RETX_CODE CTX_CODE LAYER_EXPORT LAYER_DAYS COIN_STORE COIN_STORE_LAST COIN_OUT ARCHIVE ALARM_LAB3 ALARM_BAND ALARM_ASOF FLUSH_OUT CTXM_OUT MM_DIR"
cmd=${1:-}; f=${2:-}; [ -f "$f" ] || { echo "REFUSED: settings file not found: $f" >&2; exit 2; }
get(){ grep -m1 "^$1=" "$f" | cut -d= -f2-; }
# V0_14: the WARM settings (optional keys; defaults 60 s slot, 120 s WARM limit, 7,200 s after a planned stop): ll_warm_v1
export ARROW_DEFAULT_MEMORY_POOL=system   # V0_14_13: pyarrow on the system malloc (its default mimalloc pool held 654 MB in main, never handed back)
export MallocMediumZone=0   # V0_14_12: no macOS medium malloc zone, so memory a runner frees goes back to the system (not held as "reclaimable", counted as used)
export LL_TEXT="$(get TEXT)"; [ -n "$LL_TEXT" ] || LL_TEXT=1   # V0_14_2: TEXT=0 writes the typed binary only (ll_store_v2)
case "$cmd" in run) LL_RSS_CAP_GB="$(get RSS_CAP_MAIN_GB)";; coin) LL_RSS_CAP_GB="$(get RSS_CAP_COIN_GB)";; ctxm) LL_RSS_CAP_GB="$(get RSS_CAP_CTXM_GB)";; flush) LL_RSS_CAP_GB="$(get RSS_CAP_FLUSH_GB)";; *) LL_RSS_CAP_GB=0;; esac; export LL_RSS_CAP_GB   # V0_14_9: the memory cap per process (0 or empty = off)
export LL_SLOT_S="$(get SLOT_S)" LL_MAX_GAP_S="$(get MAX_GAP_S)" LL_PLANNED_GAP_S="$(get PLANNED_GAP_S)" LL_DEPTH_S="$(get DEPTH_S)"
for k in $KEYS; do [ -n "$(get $k)" ] || { echo "REFUSED: $k missing" >&2; exit 2; }; done
case "$cmd" in
check) for k in LAYER0_CODE FEED_CODE CONVERTER FEED_ROOT FEEDPACK LIVE_LAYER_CODE FEEDBOOK COST_CODE ADDON_CODE LAB3 SEED_DAYS RETX_CODE CTX_CODE COIN_STORE LAYER_DAYS ALARM_LAB3 ALARM_BAND ALARM_ASOF; do [ -d "$(get $k)" ] || { echo "MISSING $k $(get $k)"; exit 3; }; done; [ -f "$(get ROSTER_TSV)" ] || { echo "MISSING ROSTER_TSV $(get ROSTER_TSV)"; exit 3; }; echo CHECK OK;;
units) "$(get PYTHON)" -B "$HOME_DIR/tests/test_live_inputs_v1.py" "$(get FEEDBOOK)" "$(get LAYER0_CODE)" "$HOME_DIR/code" && "$(get PYTHON)" -B "$HOME_DIR/tests/test_keep_v1.py" "$HOME_DIR/code" && "$(get PYTHON)" -B "$HOME_DIR/tests/start_check_v1.py" --self && "$(get PYTHON)" -B "$HOME_DIR/tests/test_mm_v1.py" "$HOME_DIR/code" "$(get ARCHIVE)/test_mm_scratch" && "$(get PYTHON)" -B "$HOME_DIR/tests/test_depth_trim_v1.py" "$HOME_DIR/code" && "$(get PYTHON)" -B "$HOME_DIR/tests/test_trades_window_v1.py" && "$(get PYTHON)" -B "$HOME_DIR/tests/test_c4_rebase_v1.py" "$HOME_DIR/code" "$(get LAYER0_CODE)" && "$(get PYTHON)" -B "$HOME_DIR/tests/test_c4_align_v1.py" "$HOME_DIR/code" "$(get LAYER0_CODE)" && "$(get PYTHON)" -B "$HOME_DIR/tests/test_roll_v1.py" "$HOME_DIR" "$f" && "$(get PYTHON)" -B "$HOME_DIR/tests/test_t4_live_inputs_roll.py" "$HOME_DIR" && "$(get PYTHON)" -B "$HOME_DIR/tests/test_warm_v0_14.py" "$HOME_DIR" "$(get LAYER0_CODE)" && "$(get PYTHON)" -B "$HOME_DIR/tests/test_selffill_store_v1.py" "$HOME_DIR/code" --mutants && "$(get PYTHON)" -B "$HOME_DIR/tests/test_store_v2.py" "$HOME_DIR/code" --mutants && "$(get PYTHON)" -B "$HOME_DIR/tests/test_retention_v1.py" "$HOME_DIR/code" --mutants && "$(get PYTHON)" -B "$HOME_DIR/tests/test_rsscap_v1.py" "$HOME_DIR/code" --mutants && "$(get PYTHON)" -B "$HOME_DIR/tests/test_relief_v1.py" "$HOME_DIR/code" --mutants && "$(get PYTHON)" -B "$HOME_DIR/tests/test_mediumzone_v1.py" "$HOME_DIR" && "$(get PYTHON)" -B "$HOME_DIR/tests/test_arrowpool_v1.py" "$HOME_DIR" && "$(get PYTHON)" -B "$HOME_DIR/tests/test_ownmm_v1.py" "$HOME_DIR";;
startcheck) exec "$(get PYTHON)" -B "$HOME_DIR/tests/start_check_v1.py" "${3:?receipt}";;
run) LL_MM_DIR="$(get MM_DIR)" exec "$(get PYTHON)" -W ignore -B "$HOME_DIR/code/ll_inputs_run_v5.py" "$(get LAYER0_CODE)" "$(get FEED_CODE)" "$(get CONVERTER)" "$HOME_DIR/code" "$(get FEED_ROOT)" "$(get STATE_DIR)" "$(get ROSTER_TSV)" "$(get OUT)" "$(get WAIT_S)" "$(get RUN_MIN)" "$(get FEEDPACK)" "$(get LIVE_LAYER_CODE)" "$(get FEEDBOOK)" "$(get COST_CODE)" "$(get ADDON_CODE)" "$(get LAB3)" "$(get SEED_DAYS)" "$(get RETX_CODE)" "$(get CTX_CODE)" "$(get LAYER_EXPORT)" "$(get OWN_DAYS)" "$(get SEED_LAST)";;
coin) LL_MM_DIR="$(get MM_DIR)" exec "$(get PYTHON)" -W ignore -B "$HOME_DIR/code/ll_coin_run_v6.py" "$HOME_DIR/code" "$(get CTX_CODE)" "$(get LAB3)" "$(get SEED_DAYS)" "$(get OUT)" "$(get LAYER_EXPORT)" "$(get ROSTER_TSV)" "$(get COIN_STORE)" "$(get COIN_STORE_LAST)" "$(get COIN_OUT)" 8 "$(get RUN_MIN)" "$(get OWN_DAYS)" "$(get SEED_LAST)" "$(get STATE_DIR)";;
keep) exec "$(get PYTHON)" -B "$HOME_DIR/code/ll_keep_v1.py" "$(get ARCHIVE)" "$(get OUT)" "$(get COIN_OUT)";;
seal) exec "$(get PYTHON)" -B "$HOME_DIR/code/ll_ownday_v2.py" seal "$(get OWN_DAYS)" "${3:?day YYYYMMDD}" "$(get ROSTER_TSV)" "$(get OUT)" "$(get LAYER_EXPORT)";;
flush) exec "$(get PYTHON)" -W ignore -B "$HOME_DIR/code/ll_flush_run_v4.py" "$HOME_DIR/code" "$(get ALARM_LAB3)" "$(get ALARM_BAND)" "$(get ALARM_ASOF)" "$(get SEED_DAYS)" "$(get OUT)" "$(get LAYER_EXPORT)" "$(get ROSTER_TSV)" "$(get FLUSH_OUT)" 7 "$(get RUN_MIN)" "$(get OWN_DAYS)" "$(get SEED_LAST)" "$(get STATE_DIR)" "$(get LAYER_DAYS)";;
ctxm) LL_MM_DIR="$(get MM_DIR)" exec "$(get PYTHON)" -W ignore -B "$HOME_DIR/code/ll_ctxm_run_v6.py" "$HOME_DIR/code" "$(get CTX_CODE)" "$(get LAB3)" "$(get SEED_DAYS)" "$(get OUT)" "$(get LAYER_EXPORT)" "$(get ROSTER_TSV)" none 0 "$(get CTXM_OUT)" 9 "$(get RUN_MIN)" "$(get OWN_DAYS)" "$(get SEED_LAST)" "$(get STATE_DIR)";;
*) echo "REFUSED: check, units, startcheck, run, coin, ctxm, flush, keep or seal" >&2; exit 2;;
esac
