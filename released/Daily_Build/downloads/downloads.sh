#!/bin/bash
# downloads.sh (Daily_Build / downloads V1.0.2, LAYERS 31 Oct 2026): THE DAY'S DOWNLOADS of the nightly build, its three steps, each exactly
# as its nightly job runs it (team/LAYERS/notes/build_day_v1/20261029/jobs: dlinv, pull_g_m, pull_f):
#   (1) inventory: which raw files day D needs that are not on the drives (LAYERS' inv_dl_v1: read only, exact paths, nothing downloaded),
#       its units first; out/: MANIFEST_T.csv, NEED_D.tsv, NEED_G.tsv, NEED_M.tsv, NEED_F.tsv, NEED_N.tsv, SUMMARY.tsv.
#   (2) pull_gm: the Binance aggTrades and metrics the inventory's NEED_G and NEED_M name (LAYERS' vision_fetch_v1, data.binance.vision),
#       its units first, the feed gate first (gate_wait_v1: no sleep loop), 1,500 KB/s a transfer (the home's curlrc).
#   (3) pull_f: the trades fill's Binance files the inventory's NEED_F names (JUDGE's extcheck_fetch_v1: klines, trades zips and their
#       CHECKSUM), the feed gate first, the F_OUT floor, the E5 window end (23:40-00:15 UTC: the rest to refile); then the BTC DVOL of D
#       (JUDGE's dvol_pull, Deribit) when DVOL_ROOT is set.
# Runs only from this home: every script it calls is a copy inside it (tree/); this machine's paths come from one settings file. The
# chain's own waits (a pull starts when its inventory's RESULT.txt ends 'RUN <D> OK') stay in the chain's job texts. Stage 2 of the
# nightly's switch to the installs (team/LAYERS/notes/stage2_v1/PLAN_STAGE2_V1.md); a rule of the owner: every tool runs from the release folder alone.
#   bash downloads.sh check     <settings>                                  settings, stores, gate, curl, fingerprints, path scan
#   bash downloads.sh units     <settings>                                  the kit's, inv_dl's, vision_fetch's and this entry's tests
#   bash downloads.sh inventory <settings> <D> [<name>]                     the inventory of D into the run folder OUT/<name> (refused if it
#                                                                           exists; default name inventory_<D>_<stamp>_<pid>)
#   bash downloads.sh pull_gm   <settings> <D> <inventory run folder> [<run folder>]   aggTrades and metrics of D
#   bash downloads.sh pull_f    <settings> <D> <inventory run folder> [<run folder>]   the trades fill's files of D, then its DVOL
# Exit, as the nightly jobs: inventory 0 done, 1 its units failed (nothing read), 2 a bad input, 3 a store not mounted;
#   pull_gm 0 every file placed, skipped or MISSING, 1 its units failed (nothing fetched), 3 a folder missing or a fetch left a mismatch,
#   an EMPTY target or an error, 4 the feed gate not RUN within GATE_WAIT_S, 7 stopped by the fetch streak;
#   pull_f 0 done (or nothing to fetch, or ended at the E5 window), 3 a transfer failed or a drive missing, 4 the gate, 5 under F_FLOOR_GB;
#   2 refused before any output. The inventory's RESULT.txt ends with one fixed line, 'RUN <D> OK' or 'RUN <D> FAILED rc <n>' (the
#   chain gates the pulls on 'RUN <D> OK'); a pull's RESULT.txt ends 'RUN <D> rc <r> | ...'.
set -uo pipefail
HOME_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
VERSION=V1.0.2; TOOL=downloads
TR=$HOME_DIR/tree; DL=$TR/team/LAYERS/scripts/dl_v1; RW=$TR/team/LAYERS/scripts/raw_v1; AT=$TR/team/ARCH/tools
GW=$TR/team/LAYERS/scripts/gate_v1/gate_wait_v1.py; C=$TR/testbed/value_audit/code; PK=$TR/judge1_20260906/work/seller_lane_pack_20260930
REGY=$TR/testbed/value_audit/registers/ROSTER_YEAR_V1.tsv; KNG=$TR/team/LAYERS/scripts/year_v1/KNOWN_NEWS_GAPS_V1.tsv
DET=$TR/team/SRC/samples/run_V2; CURLH=$HOME_DIR/curlrc
SWITCH=20261006   # the live rosters from the week of 6 Oct (the owner 20 Oct 08:44 Berlin; the nightly's --switch)
DVOLC=BTC,ETH     # the inventory's DVOL currencies (the nightly's --dvol)
KEYS=" PYTHON SELLER LIVE_ROSTERS NEWS_MANIFEST AGG METRICS EXTCHECK AGG_OUT METRICS_OUT F_OUT F_FLOOR_GB DVOL_ROOT STOPS GATE_WAIT_S TMP OUT FORBID QUIET "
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
int(){ [[ "$1" =~ ^[0-9]+$ ]]; }
env_setup(){ unset PYTHONPATH PYTHONHOME PYTHONSTARTUP; export PYTHONDONTWRITEBYTECODE=1; }
iso_on(){   # every Python process logs each file it opens under FORBID outside this home and its named data (bin/isolation/sitecustomize.py)
  ISOLOG=$1; : > "$ISOLOG"
  if [ -n "$S_FORBID" ]; then
    export PYTHONPATH="$HOME_DIR/bin/isolation" CTXG_ISOLATE=1 CTXG_FORBID="$S_FORBID" CTXG_ISOLATION_LOG="$ISOLOG"
    # LIVE4's weekly live rosters and the owner's gate folder may sit under the dev tree: data, not code
    export CTXG_ALLOW="$HOME_DIR:$SETTINGS:$S_SELLER:$S_LIVE_ROSTERS:$S_NEWS_MANIFEST:$S_AGG:$S_METRICS:${S_EXTCHECK//,/:}:$S_AGG_OUT:$S_METRICS_OUT:$S_F_OUT:$S_DVOL_ROOT:$S_STOPS:$S_TMP:$S_OUT${2:+:$2}"
  fi
}
iso_result(){
  if [ -z "$S_FORBID" ]; then echo "ISOLATION NOT CHECKED (FORBID is empty in the settings)"; return 0; fi
  if [ -s "$ISOLOG" ]; then echo "ISOLATION FAILED: $(cut -f4 "$ISOLOG" | sort -u | wc -l | tr -d ' ') files opened under $S_FORBID outside this home, first: $(cut -f4 "$ISOLOG" | sort -u | head -n 5 | tr '\n' ' ')"; return 3; fi
  echo "ISOLATION OK: no Python step opened a file under $S_FORBID outside this home and its named data"; return 0
}
quiet(){   # QUIET=HHMM-HHMM (UTC): no run starts inside it (empty: none)
  [ -n "$S_QUIET" ] || return 1
  local h a b; h=$((10#$(date -u +%H%M))); a=$((10#${S_QUIET%-*})); b=$((10#${S_QUIET#*-}))
  if [ $a -gt $b ]; then [ $h -ge $a ] || [ $h -lt $b ]; else [ $h -ge $a ] && [ $h -lt $b ]; fi
}
ledger(){ printf '%s\t%s\t%s\t%s\t%s\n' "$(date -u +%FT%TZ)" "$CMD" "$1" "$O" "$2" >> "$S_OUT/DOWNLOADS_LEDGER_V1.tsv"; }
say(){ echo "$*" | tee -a "$O/RESULT.txt"; }
start_run(){   # $1 = the run folder (new), $2 = more data the run reads (colon list)
  need PYTHON OUT TMP
  [ -x "$PY" ] || die "PYTHON is not executable: $PY"
  case "$S_OUT/" in "$HOME_DIR"/*) die "OUT must be outside this home" ;; esac
  case "$1/" in "$HOME_DIR"/*) die "the run folder must be outside this home" ;; esac
  mkdir -p "$S_OUT" || die "OUT not writable: $S_OUT"
  mkdir -p "$S_TMP" || die "TMP not writable: $S_TMP"
  quiet && die "inside the quiet window $S_QUIET UTC"
  O=$1; [ -e "$O" ] && die "run folder exists: $O"; mkdir -p "$O" || die "cannot make $O"
  export TMPDIR="$S_TMP"
  env_setup; iso_on "$O/ISOLATION.log" "${2:-}"
  ledger START "$TOOL $VERSION"
  trap 'rc=$?; if [ $rc = 0 ]; then ledger RESULT "$(tail -n 1 "$O/RESULT.txt" 2>/dev/null)"; else ledger FAILED "exit $rc: $(tail -n 1 "$O/RESULT.txt" 2>/dev/null)"; fi' EXIT
  { echo "$TOOL $VERSION | command $CMD | utc $(date -u +%FT%TZ) | home $HOME_DIR"
    echo "settings $SETTINGS $(s16 "$SETTINGS") | VENDOR.tsv $(s16 "$HOME_DIR/VENDOR.tsv") | downloads.sh $(s16 "$HOME_DIR/downloads.sh") | curlrc $(s16 "$CURLH/.curlrc")"
    echo "python $PY | $("$PY" -c 'import sys; print(sys.version.split()[0])' 2>&1)"; } > "$O/INPUTS.txt"
}
iso_end(){   # $1 = the step's rc -> the run's rc (an isolation failure makes a 0 into 3)
  local r=$1 i
  iso_result | tee -a "$O/RESULT.txt"; i=${PIPESTATUS[0]}
  [ "$i" = 0 ] || [ "$r" != 0 ] || r=3
  RRC=$r
}
inv_end(){   # <rc> <what>: the inventory's two last lines: what happened, then the fixed end line the chain greps
  say "INVENTORY $D rc $1 | $2 | $O"
  if [ "$1" = 0 ]; then say "RUN $D OK"; else say "RUN $D FAILED rc $1"; fi
}
inv_ok(){   # <D> <inventory run folder> <need files...>: that inventory of D ended 'RUN <D> OK' and holds the need lists
  local D=$1 I=$2 f; shift 2
  [ -d "$I" ] || die "no inventory run folder $I"
  [ "$(tail -n 1 "$I/RESULT.txt" 2>/dev/null)" = "RUN $D OK" ] || die "the inventory $I has not ended 'RUN $D OK' (its last line: $(tail -n 1 "$I/RESULT.txt" 2>/dev/null | cut -c1-120))"
  for f in "$@"; do [ -f "$I/out/$f" ] || die "no $f in $I/out"; done
}
gate_wait(){   # the feed gate first (gate_wait_v1: blocks on file events, no sleep loop); rc 0 RUN, else not
  "$PY" -B "$GW" run "$S_STOPS/BACKFILL_GATE.txt" "$S_GATE_WAIT_S" > "$O/gate.log" 2>&1
}

cmd_check(){
  need PYTHON SELLER LIVE_ROSTERS NEWS_MANIFEST AGG METRICS EXTCHECK AGG_OUT METRICS_OUT F_OUT F_FLOOR_GB STOPS GATE_WAIT_S TMP OUT
  local bad=0 d r
  [ -x "$PY" ] && echo "PYTHON $("$PY" -c 'import sys; print(sys.version.split()[0])' 2>&1)" || { echo "PYTHON NOT USABLE: $PY"; bad=1; }
  [ -d "$S_SELLER/binance-futures" ] && echo "SELLER ok $S_SELLER (binance-futures there; never listed)" || { echo "SELLER NOT MOUNTED $S_SELLER"; bad=1; }
  [ -f "$S_NEWS_MANIFEST" ] && echo "NEWS_MANIFEST ok $S_NEWS_MANIFEST" || { echo "NEWS_MANIFEST MISSING $S_NEWS_MANIFEST"; bad=1; }
  for d in LIVE_ROSTERS AGG METRICS AGG_OUT METRICS_OUT; do r=S_$d; [ -d "${!r}" ] && echo "$d ok ${!r}" || { echo "$d MISSING ${!r}"; bad=1; }; done
  for r in ${S_EXTCHECK//,/ }; do [ -d "$r" ] && echo "EXTCHECK root ok $r" || echo "EXTCHECK root absent $r (its files count as missing)"; done
  [ -d "$(dirname "$S_F_OUT")" ] && echo "F_OUT drive ok $(dirname "$S_F_OUT") (F_OUT $S_F_OUT)" || { echo "F_OUT DRIVE MISSING $(dirname "$S_F_OUT")"; bad=1; }
  if [ -z "$S_DVOL_ROOT" ]; then echo "DVOL_ROOT empty: pull_f runs no DVOL pull"; elif [ -d "$S_DVOL_ROOT" ]; then echo "DVOL_ROOT ok $S_DVOL_ROOT"; else echo "DVOL_ROOT MISSING $S_DVOL_ROOT"; bad=1; fi
  int "$S_F_FLOOR_GB" && int "$S_GATE_WAIT_S" && echo "F_FLOOR_GB $S_F_FLOOR_GB, GATE_WAIT_S $S_GATE_WAIT_S" || { echo "F_FLOOR_GB or GATE_WAIT_S is not a whole number"; bad=1; }
  [ -f "$S_STOPS/BACKFILL_GATE.txt" ] && echo "GATE ok $S_STOPS/BACKFILL_GATE.txt reads $(head -n 1 "$S_STOPS/BACKFILL_GATE.txt")$([ -f "$S_STOPS/RECORDER_STATE.txt" ] && echo "; RECORDER_STATE.txt beside it reads $(head -n 1 "$S_STOPS/RECORDER_STATE.txt") (that one decides)")" || { echo "GATE MISSING $S_STOPS/BACKFILL_GATE.txt"; bad=1; }
  command -v curl > /dev/null && echo "CURL ok $(command -v curl)" || { echo "CURL MISSING"; bad=1; }
  [ -f "$CURLH/.curlrc" ] && echo "CURLRC ok $CURLH/.curlrc $(s16 "$CURLH/.curlrc"): $(grep -v '^#' "$CURLH/.curlrc" | tr '\n' ' ' | cut -c1-80)" || { echo "CURLRC MISSING $CURLH/.curlrc"; bad=1; }
  [ -x /usr/bin/time ] && echo "TIME ok /usr/bin/time" || { echo "TIME MISSING /usr/bin/time"; bad=1; }
  case "$S_OUT/" in "$HOME_DIR"/*) echo "OUT INSIDE THIS HOME: refused"; bad=1 ;; esac
  mkdir -p "$S_OUT" 2>/dev/null && [ -w "$S_OUT" ] && echo "OUT ok $S_OUT" || { echo "OUT NOT WRITABLE $S_OUT"; bad=1; }
  mkdir -p "$S_TMP" 2>/dev/null && [ -w "$S_TMP" ] && echo "TMP ok $S_TMP" || { echo "TMP NOT WRITABLE $S_TMP"; bad=1; }
  [ -z "$S_FORBID" ] && echo "FORBID empty: runs will not prove isolation" || echo "FORBID $S_FORBID"
  env_setup
  "$PY" -B "$HOME_DIR/bin/home_v1.py" check | tail -n 2 || bad=1
  "$PY" -B "$HOME_DIR/bin/path_scan_v1.py" | tail -n 1 || bad=1
  [ $bad = 0 ] && echo "CHECK OK" || { echo "CHECK FAILED"; return 3; }
}

cmd_units(){
  local u rc=0 r
  O=$S_OUT/downloads_units_$(stamp)_$$
  start_run "$O"; u=$O/units; mkdir -p "$u/inv.src"
  say "UNITS $TOOL $VERSION from $HOME_DIR"
  "$PY" -B "$HOME_DIR/bin/home_v1.py" check > "$u/home.log" 2>&1; r=$?; say "home fingerprints rc $r | $(tail -n 1 "$u/home.log")"; [ $r = 0 ] || rc=3
  "$PY" -B "$HOME_DIR/bin/path_scan_v1.py" > "$u/paths.log" 2>&1; r=$?; say "machine-path scan rc $r | $(tail -n 1 "$u/paths.log")"; [ $r = 0 ] || rc=3
  "$PY" -B "$HOME_DIR/tests/test_home_kit_v1.py" "$u/t_kit" > "$u/t_kit.log" 2>&1; r=$?; say "home kit tests rc $r | $(tail -n 1 "$u/t_kit.log")"; [ $r = 0 ] || rc=3
  cp -p "$RW/raw_roll_year_v5.py" "$RW/STREAM_WINDOWS_V1.tsv" "$RW/BAD_RAW_V1.tsv" "$AT/year_manifests_v1.py" "$u/inv.src/"
  chmod u+w "$u/inv.src"/*   # V1.0.1: the install is read-only; inv_dl's units plant bad copies of these files (J20264719)
  "$PY" -B "$DL/test_inv_dl_v1.py" "$DL/inv_dl_v1.py" "$u/inv.src" "$u/inv" > "$u/t_inv.log" 2>&1; r=$?; say "inv_dl_v1 units rc $r | $(grep '^UNITS' "$u/t_inv.log" | tail -n 1)"; [ $r = 0 ] || rc=3
  "$PY" -B "$DL/test_vision_fetch_v1.py" "$DL/vision_fetch_v1.py" "$u/vf" > "$u/t_vf.log" 2>&1; r=$?; say "vision_fetch_v1 units rc $r | $(grep '^UNITS' "$u/t_vf.log" | tail -n 1)"; [ $r = 0 ] || rc=3
  "$PY" -B "$HOME_DIR/tests/test_downloads_tool_v1.py" "$u/t_tool" > "$u/t_tool.log" 2>&1; r=$?; say "downloads tool tests rc $r | $(tail -n 1 "$u/t_tool.log")"; [ $r = 0 ] || rc=3
  iso_result | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || rc=3
  say "UNITS $([ $rc = 0 ] && echo PASS || echo FAIL) | $O"
  return $rc
}

cmd_inventory(){   # inventory <D> [<name>]: the run folder is OUT/<name>
  local D=$1 N=${2:-} U NS f LG T0 r
  [[ "$D" =~ ^20[0-9]{6}$ ]] || die "D $D: YYYYMMDD"
  if [ -n "$N" ]; then [[ "$N" =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]] || die "name $N: letters, digits, dot, dash, underscore only (a folder name in OUT, no path)"; fi
  need PYTHON SELLER LIVE_ROSTERS NEWS_MANIFEST AGG METRICS EXTCHECK TMP OUT
  start_run "$S_OUT/${N:-inventory_${D}_$(stamp)_$$}"
  say "INVENTORY of $D (read only; nothing downloaded) | switch $SWITCH | dvol $DVOLC"
  # units first: planted files only, in units/ (kept), as the nightly's job
  U=$O/units; mkdir "$U.src" || { inv_end 2 "units src exists"; return 2; }
  cp -p "$RW/raw_roll_year_v5.py" "$RW/STREAM_WINDOWS_V1.tsv" "$RW/BAD_RAW_V1.tsv" "$AT/year_manifests_v1.py" "$U.src/"
  chmod u+w "$U.src"/*   # V1.0.1: the install is read-only; the units plant bad copies of these files (J20264719)
  "$PY" -B "$DL/test_inv_dl_v1.py" "$DL/inv_dl_v1.py" "$U.src" "$U" > "$O/units.log" 2>&1; r=$?
  say "UNITS rc $r: $(grep '^UNITS' "$O/units.log" | tail -n 1)"
  if [ $r != 0 ]; then iso_end 1; inv_end 1 "the units failed: nothing read"; return 1; fi
  if [ ! -d "$S_SELLER/binance-futures" ]; then iso_end 3; inv_end 3 "the Seller store is not mounted ($S_SELLER)"; return 3; fi
  if [ ! -f "$S_NEWS_MANIFEST" ]; then iso_end 3; inv_end 3 "no year news manifest $S_NEWS_MANIFEST"; return 3; fi
  say "DF $(df -k "$S_SELLER" "$S_TMP" | awk 'NR>1{printf "%s %d GiB free; ", $NF, $4/1048576}')"
  NS=""; for f in "$S_SELLER/_nosuch_pull.txt" "$S_SELLER/_nosuch.txt" "$S_SELLER/_nosuch_20260913.txt"; do [ -f "$f" ] && NS="$NS${NS:+,}$f" && say "nosuch file $f $(s16 "$f")"; done
  LG=$S_SELLER/_receipts/LEDGER_SELLER_PULL.csv
  say "ledger $LG $(s16 "$LG"); news manifest $(s16 "$S_NEWS_MANIFEST")"
  T0=$(date +%s)
  /usr/bin/time -l "$PY" -B "$DL/inv_dl_v1.py" --a "$D" --b "$D" --switch "$SWITCH" \
    --raw-roll "$RW/raw_roll_year_v5.py" --year-manifests "$AT/year_manifests_v1.py" \
    --year-roster "$REGY" --live-rosters "$S_LIVE_ROSTERS" \
    --seller "$S_SELLER" --ledger "$LG" --details-dir "$DET" \
    --agg "$S_AGG" --metrics "$S_METRICS" --extcheck "$S_EXTCHECK" --dvol "$DVOLC" \
    --news-manifest "$S_NEWS_MANIFEST" --known-news "$KNG" --nosuch "$NS" --out "$O/out" > "$O/inv.log" 2>&1; r=$?
  say "INV rc $r in $(( $(date +%s) - T0 )) s; max RSS $(grep 'maximum resident set size' "$O/inv.log" | tail -n 1 | awk '{printf "%d MB", $1/1048576}')"
  for f in "$O"/out/*; do [ -f "$f" ] && say "OUT $(basename "$f") $(s16 "$f") $(wc -l < "$f" | tr -d ' ') lines"; done
  iso_end $r
  inv_end $RRC "$(grep -h '^INV \|^BAD ' "$O/inv.log" | tail -n 1 | cut -c1-330) | out $O/out SUMMARY $(s16 "$O/out/SUMMARY.tsv" 2>/dev/null)"
  return $RRC
}

cmd_pull_gm(){   # pull_gm <D> <inventory run folder> [<run folder>]
  local D=$1 I r g m R
  [[ "$D" =~ ^20[0-9]{6}$ ]] || die "D $D: YYYYMMDD"
  need PYTHON AGG_OUT METRICS_OUT STOPS GATE_WAIT_S TMP OUT
  int "$S_GATE_WAIT_S" || die "settings: GATE_WAIT_S is not a whole number"
  I=$(cd "$2" 2>/dev/null && pwd -P) || die "no inventory run folder $2"
  inv_ok "$D" "$I" NEED_G.tsv NEED_M.tsv
  start_run "${3:-$S_OUT/pull_gm_${D}_$(stamp)_$$}" "$I"
  say "PULL aggTrades + metrics of $D | the inventory $I"
  if [ ! -d "$S_AGG_OUT" ]; then iso_end 3; say "RUN $D rc 3 | no folder $S_AGG_OUT (not mounted?) | $O"; return 3; fi
  if [ ! -d "$S_METRICS_OUT" ]; then iso_end 3; say "RUN $D rc 3 | no folder $S_METRICS_OUT (not mounted?) | $O"; return 3; fi
  "$PY" -B "$DL/test_vision_fetch_v1.py" "$DL/vision_fetch_v1.py" "$O/units" > "$O/units.log" 2>&1; r=$?
  say "UNITS rc $r: $(grep '^UNITS' "$O/units.log" | tail -n 1)"
  if [ $r != 0 ]; then iso_end 1; say "RUN $D rc 1 | the units failed: nothing fetched | $O"; return 1; fi
  export CURL_HOME="$CURLH"
  if ! gate_wait; then iso_end 4; say "RUN $D rc 4 | the feed gate did not say RUN within $S_GATE_WAIT_S s: nothing pulled ($(tail -n 1 "$O/gate.log" | cut -c1-120)) | $O"; return 4; fi
  say "GATE $(tail -n 1 "$O/gate.log" | cut -c1-120)"
  "$PY" -B "$DL/vision_fetch_v1.py" --need "$I/out/NEED_G.tsv" --kind aggTrades --out "$S_AGG_OUT" --record "$O/REC_aggTrades.tsv" --days "$D:$D" > "$O/agg.log" 2>&1; g=$?
  say "aggTrades rc $g: $(grep '^VISION' "$O/agg.log" | tail -n 1)"
  "$PY" -B "$DL/vision_fetch_v1.py" --need "$I/out/NEED_M.tsv" --kind metrics --out "$S_METRICS_OUT" --record "$O/REC_metrics.tsv" --days "$D:$D" > "$O/metrics.log" 2>&1; m=$?
  say "metrics rc $m: $(grep '^VISION' "$O/metrics.log" | tail -n 1)"
  R=$g; [ $m -gt $R ] && R=$m
  iso_end $R
  say "RUN $D rc $RRC | $(grep -h '^VISION' "$O/agg.log" "$O/metrics.log" | tr '\n' ' ' | cut -c1-400) | $O"
  return $RRC
}

cmd_pull_f(){   # pull_f <D> <inventory run folder> [<run folder>]
  local D=$1 I NF DAYS N R=0 ND=0 DD HM G CO x OKN=0 ALL=0 FR DH
  [[ "$D" =~ ^20[0-9]{6}$ ]] || die "D $D: YYYYMMDD"
  need PYTHON F_OUT F_FLOOR_GB STOPS GATE_WAIT_S TMP OUT
  int "$S_GATE_WAIT_S" && int "$S_F_FLOOR_GB" || die "settings: GATE_WAIT_S or F_FLOOR_GB is not a whole number"
  I=$(cd "$2" 2>/dev/null && pwd -P) || die "no inventory run folder $2"
  inv_ok "$D" "$I" NEED_F.tsv
  NF=$I/out/NEED_F.tsv
  start_run "${3:-$S_OUT/pull_f_${D}_$(stamp)_$$}" "$I"
  say "PULL the trades fill's files of $D | the inventory $I | to $S_F_OUT"
  if [ ! -d "$(dirname "$S_F_OUT")" ]; then iso_end 3; say "RUN $D rc 3 | the drive of $S_F_OUT is not mounted | $O"; return 3; fi
  if ! mkdir -p "$S_F_OUT"; then iso_end 3; say "RUN $D rc 3 | cannot make $S_F_OUT | $O"; return 3; fi
  export CURL_HOME="$CURLH" EXTCHECK_ROOT="$S_F_OUT"
  DAYS=$(awk -F'\t' -v a="$D" -v b="$D" 'NR>1 && $2>=a && $2<=b {print $2}' "$NF" | sort -u)
  N=$(awk -F'\t' -v a="$D" -v b="$D" 'NR>1 && $2>=a && $2<=b' "$NF" | wc -l | tr -d ' ')
  if [ -z "$DAYS" ]; then iso_end 0; say "RUN $D rc $RRC | no coin-day of NEED_F in $D: nothing to fetch | $O"; return $RRC; fi
  say "START: FILL pull $D, $N coin-days of the inventory's NEED_F, to $S_F_OUT, 1,500 KB/s a transfer"
  if ! gate_wait; then iso_end 4; say "RUN $D rc 4 | the feed gate did not say RUN within $S_GATE_WAIT_S s ($(tail -n 1 "$O/gate.log" | cut -c1-120)) | $O"; return 4; fi
  say "GATE $(tail -n 1 "$O/gate.log" | cut -c1-120)"
  for DD in $DAYS; do
    HM=$(date -u +%H%M); if [ "$HM" -ge 2340 ] || [ "$HM" -lt 0015 ]; then iso_end 0; say "RUN $D rc $RRC | E5 window ($HM UTC) before $DD: days before it fetched ($ND), the rest to refile | $O"; return $RRC; fi
    G=$(df -k "$S_F_OUT" | tail -n 1 | awk '{print int($4/1048576)}'); if [ "$G" -lt "$S_F_FLOOR_GB" ]; then iso_end 5; say "RUN $D rc 5 | $S_F_OUT ${G} GiB free, under the $S_F_FLOOR_GB floor, before $DD | $O"; return 5; fi
    CO=$(awk -F'\t' -v d="$DD" 'NR>1 && $2==d {print $3}' "$NF" | sort -u | paste -sd, -)
    ( cd "$C" && "$PY" extcheck_fetch_v1.py "$DD" --what klines,trades_checksum,trades --coins "$CO" ) > "$O/fetch_$DD.log" 2>&1; x=$?
    say "fetch $DD rc $x ($(echo "$CO" | tr ',' '\n' | wc -l | tr -d ' ') coins): $(tail -n 1 "$O/fetch_$DD.log" | cut -c1-200)"; [ $x -gt $R ] && R=$x; ND=$((ND+1))
  done
  for DD in $DAYS; do
    for FR in "$S_F_OUT/$DD"/FETCH_*.tsv; do [ -f "$FR" ] || continue; OKN=$((OKN + $(awk -F'\t' 'NR>1 && ($3=="200" || $3=="EXISTS")' "$FR" | wc -l))); ALL=$((ALL + $(awk -F'\t' 'NR>1' "$FR" | wc -l))); done
  done
  if [ -n "$S_DVOL_ROOT" ]; then
    DH=${D:0:4}-${D:4:2}-${D:6:2}
    ( cd "$PK" && "$PY" -B dvol_pull.py --root "$S_DVOL_ROOT" --first "$DH" --last "$DH" ) > "$O/dvol.log" 2>&1; x=$?
    say "dvol rc $x: $(tail -n 1 "$O/dvol.log" | cut -c1-240)"; [ $x -gt $R ] && [ $x != 1 ] && R=$x
  else say "DVOL NOT RUN: DVOL_ROOT is empty in the settings"; fi
  iso_end $R
  say "RUN $D rc $RRC | $ND days, $OKN of $ALL transfers HTTP 200 or there; $S_F_OUT $(df -k "$S_F_OUT" | tail -n 1 | awk '{print int($4/1048576)}') GiB free | $O"
  return $RRC
}

CMD=${1:-}; [ $# -ge 2 ] || { sed -n 2,28p "$0"; exit 2; }
load_settings "$2"; shift 2
case "$CMD" in
  check) cmd_check ;;
  units) cmd_units ;;
  inventory) [ $# -ge 1 ] && [ $# -le 2 ] || die "inventory <settings> <D> [<name>]"; cmd_inventory "$@" ;;
  pull_gm) [ $# -ge 2 ] && [ $# -le 3 ] || die "pull_gm <settings> <D> <inventory run folder> [<run folder>]"; cmd_pull_gm "$@" ;;
  pull_f) [ $# -ge 2 ] && [ $# -le 3 ] || die "pull_f <settings> <D> <inventory run folder> [<run folder>]"; cmd_pull_f "$@" ;;
  *) sed -n 2,28p "$0"; exit 2 ;;
esac
