#!/bin/bash
# feed_day.sh (Daily_Build / feed_day V1.0, LAYERS 31 Oct 2026): OUR RECORDER'S SEALED DAY AS SELLER-SHAPED DAY FILES (the feed union), made
# exactly as the nightly's feed day step (team/LAYERS/jobs/daily_v10/FEEDDAY_V3.job.sh e52baf4f) makes them: the units first, the history
# links of D-1..D-3 from the Seller union, the 4 book groups (feedbook_v1), the HL pack (feedpack_hl_v1), aggTrades (feedagg_v2), the
# metrics (feedmetrics_v1), then the union (feedunion_v2: trades, book_ticker, liquidations, derivative_ticker, the book's csv, HL) and its
# receipt UNION_<D>_<D>.tsv written last. Runs only from this home: every script it calls is a copy inside it (tree/); the readers come from
# this home's copy of the layer-0 home code; this machine's paths come from one settings file. Stage 2 of the nightly's switch to the
# installs (team/LAYERS/notes/stage2_v1/PLAN_STAGE2_V1.md); a rule of the owner: every tool runs from the release folder alone.
#   bash feed_day.sh check <settings>                         settings, the python and its packages, the folders, fingerprints, path scan
#   bash feed_day.sh units <settings>                         the home kit's tests, every tool's tests and selftests, this entry's tests
#   bash feed_day.sh run   <settings> <D> [test|publish] [COINS]
#   bash feed_day.sh partday <settings> <D> <HH> <PART_ROOT> [COINS]   (V1.1, opt-in) THE PART DAY: D's sealed hours 00..HH-1 only (rows
#        received before D + HH h) into PART_ROOT (a new folder, never FU): receipt PART_UNION_<D>_H<HH>.tsv and PART_DAY_<D>.json (day,
#        cut hour, hours used, cut UTC), never UNION_<D>_<D>.tsv; D-1..D-3 linked from FU's feed days, else from TU. The nightly never calls it.
#        Its own scratch (the union's hour chunks, the work folder) is removed after success; kept after a failure up to PART_KEEP_GB (env, 5).
#        test (default): the day into the run folder's own union root (OUT/feed_day_<D>_<stamp>_<pid>/fu, work/ beside it);
#        publish: into FU, its work folder in WORK, as the nightly does. COINS (BTC,ETH form): a test slice; the nightly never passes it.
# Exit: 0 done (the receipt there; or already there: nothing done); 2 refused (arguments, settings); 6 inputs not there (the week's build
#       roster, 24 sealed hours of D); 4 units red (nothing made); 5 a tool failed; 3 isolation failed or a default root was used.
set -uo pipefail
HOME_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
VERSION=V1.1; TOOL=feed_day; UPTO=; PART_ROOT=
TR=$HOME_DIR/tree; T=$TR/team/LAYERS/tools; HC=$TR/testbed/value_audit/code/L0_y52f11/value_audit/code; AR=$TR/team/PRODUCERS/code/readers
KEYS=" PYTHON FEED FU TU WORK ROSTERS TMP OUT FORBID QUIET "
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
env_setup(){   # the copies' defaults that name a dev tree are never reached: each comes from this home or the run folder
  unset PYTHONPATH PYTHONHOME PYTHONSTARTUP; export PYTHONDONTWRITEBYTECODE=1
  [ -n "$S_TMP" ] && export TMPDIR="$S_TMP"
  export L0_HOME_CODE="$HC" CONV2_READER_DIR="$TR/team/FEED/release_v17_3_1_not_in_this_home" VOLAT_FOR="$TR" VOLAT_REPO_FOR="$TR"
  export VOLAT_STORE="$O/unused_default_store" VOLAT_PACKS="$O/unused_default_packs"   # no reader may fall back on a default root (checked at the end)
}
iso_on(){   # every Python process logs each file it opens under FORBID outside this home and its named data (bin/isolation/sitecustomize.py)
  ISOLOG=$1; : > "$ISOLOG"
  if [ -n "$S_FORBID" ]; then
    export PYTHONPATH="$HOME_DIR/bin/isolation" CTXG_ISOLATE=1 CTXG_FORBID="$S_FORBID" CTXG_ISOLATION_LOG="$ISOLOG"
    export CTXG_ALLOW="$HOME_DIR:$SETTINGS:$S_FEED:$S_FU:$S_TU:$S_WORK:$S_ROSTERS:$S_TMP:$S_OUT"   # the recorder's root sits under the dev tree: data, not code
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
ledger(){ printf '%s\t%s\t%s\t%s\t%s\n' "$(date -u +%FT%TZ)" "$CMD" "$1" "$O" "$2" >> "$S_OUT/FEED_DAY_LEDGER_V1.tsv"; }
say(){ echo "$*" | tee -a "$O/RESULT.txt"; }
says(){ local l; while IFS= read -r l; do say "$l"; done; }
start_run(){   # $1 = the run folder (new)
  need PYTHON OUT
  [ -x "$PY" ] || die "PYTHON is not executable: $PY"
  case "$S_OUT/" in "$HOME_DIR"/*) die "OUT must be outside this home" ;; esac
  mkdir -p "$S_OUT" || die "OUT not writable: $S_OUT"
  quiet && die "inside the quiet window $S_QUIET UTC"
  O=$1; [ -e "$O" ] && die "run folder exists: $O"; mkdir -p "$O" || die "cannot make $O"
  env_setup; iso_on "$O/ISOLATION.log"
  ledger START "$TOOL $VERSION"
  trap 'rc=$?; case $rc in 0) ledger RESULT "$(tail -n 1 "$O/RESULT.txt" 2>/dev/null)" ;; 6) ledger REFUSED_INPUTS "$(tail -n 1 "$O/RESULT.txt" 2>/dev/null)" ;; *) ledger FAILED "exit $rc" ;; esac' EXIT
  { echo "$TOOL $VERSION | command $CMD | utc $(date -u +%FT%TZ) | home $HOME_DIR"
    echo "settings $SETTINGS $(s16 "$SETTINGS") | VENDOR.tsv $(s16 "$HOME_DIR/VENDOR.tsv") | feed_day.sh $(s16 "$HOME_DIR/feed_day.sh")"
    for f in feedunion_v1/feedunion_v2.py feedbook_v1/feedbook_v1.py feedpack_v1/feedpack_hl_v1.py feedpack_v1/feedpack_derivative_ticker_v1.py feedagg_v1/feedagg_v2.py feedmetrics_v1/feedmetrics_v1.py converter_v2_1/converter_v2_1.py; do printf '%s %s | ' "$(basename "$f" .py)" "$(s16 "$T/$f")"; done; echo
    echo "python $PY | $("$PY" -c 'import sys; print(sys.version.split()[0])' 2>&1)"; } > "$O/INPUTS.txt"
}
day_shift(){ "$PY" -c "import datetime as t,sys; print((t.datetime.strptime(sys.argv[1],'%Y%m%d')+t.timedelta(days=int(sys.argv[2]))).strftime('%Y%m%d'))" "$1" "$2"; }
monday_of(){ "$PY" -c "import datetime as t,sys; d=t.datetime.strptime(sys.argv[1],'%Y%m%d'); print((d-t.timedelta(days=d.weekday())).strftime('%Y%m%d'))" "$1"; }

cmd_check(){
  need PYTHON FEED FU TU WORK ROSTERS TMP OUT; local bad=0 k v
  [ -x "$PY" ] && echo "PYTHON $("$PY" -c 'import sys, numpy, pandas, pyarrow; print(sys.version.split()[0], "numpy", numpy.__version__, "pandas", pandas.__version__, "pyarrow", pyarrow.__version__)' 2>&1)" || { echo "PYTHON NOT USABLE: $PY"; bad=1; }
  "$PY" -c 'import numpy, pandas, pyarrow' 2>/dev/null || { echo "PYTHON PACKAGES MISSING (numpy, pandas, pyarrow)"; bad=1; }
  for k in FEED FU TU ROSTERS; do v=S_$k; [ -d "${!v}" ] && echo "$k ok ${!v}" || { echo "$k MISSING ${!v}"; bad=1; }; done
  [ -d "$S_FEED/sealed" ] && echo "FEED sealed ok ($(ls "$S_FEED/sealed" | grep -c '^day=') days)" || { echo "FEED HAS NO sealed/ $S_FEED"; bad=1; }
  for k in WORK TMP OUT; do v=S_$k
    case "${!v}/" in "$HOME_DIR"/*) echo "$k INSIDE THIS HOME: refused"; bad=1; continue ;; esac
    mkdir -p "${!v}" 2>/dev/null && [ -w "${!v}" ] && echo "$k ok ${!v}" || { echo "$k NOT WRITABLE ${!v}"; bad=1; }; done
  case "$S_FU/" in "$HOME_DIR"/*) echo "FU INSIDE THIS HOME: refused"; bad=1 ;; esac
  [ -z "$S_FORBID" ] && echo "FORBID empty: runs will not prove isolation" || echo "FORBID $S_FORBID"
  unset PYTHONPATH PYTHONHOME PYTHONSTARTUP; export PYTHONDONTWRITEBYTECODE=1
  "$PY" -B "$HOME_DIR/bin/home_v1.py" check | tail -n 2 || bad=1
  "$PY" -B "$HOME_DIR/bin/path_scan_v1.py" | tail -n 1 || bad=1
  [ $bad = 0 ] && echo "CHECK OK" || { echo "CHECK FAILED"; return 3; }
}

cmd_units(){
  local u rc=0 r
  O=$S_OUT/feed_day_units_$(stamp)_$$
  start_run "$O"; u=$O/units; mkdir -p "$u"; export TMPDIR="$u"
  say "UNITS $TOOL $VERSION from $HOME_DIR"
  "$PY" -B "$HOME_DIR/bin/home_v1.py" check > "$u/home.log" 2>&1; r=$?; say "home fingerprints rc $r | $(tail -n 1 "$u/home.log")"; [ $r = 0 ] || rc=3
  "$PY" -B "$HOME_DIR/bin/path_scan_v1.py" > "$u/paths.log" 2>&1; r=$?; say "machine-path scan rc $r | $(tail -n 1 "$u/paths.log")"; [ $r = 0 ] || rc=3
  "$PY" -B "$HOME_DIR/tests/test_home_kit_v1.py" "$u/t_kit" > "$u/t_kit.log" 2>&1; r=$?; say "home kit tests rc $r | $(tail -n 1 "$u/t_kit.log")"; [ $r = 0 ] || rc=3
  ( cd "$T/feedunion_v1" && "$PY" -B test_feedunion_v2.py ) > "$u/t_union.log" 2>&1; r=$?; say "feedunion_v2 tests rc $r | $(tail -n 1 "$u/t_union.log")"; [ $r = 0 ] || rc=3
  ( cd "$T/feedpack_v1" && "$PY" -B test_feedpack_hl_v1.py ) > "$u/t_hl.log" 2>&1; r=$?; say "feedpack_hl_v1 tests rc $r | $(tail -n 1 "$u/t_hl.log")"; [ $r = 0 ] || rc=3
  ( cd "$T/feedpack_v1" && FP_TEST_TMP="$u" "$PY" -B test_feedpack_derivative_ticker_v1.py ) > "$u/t_dt.log" 2>&1; r=$?; say "feedpack_derivative_ticker_v1 tests rc $r | $(tail -n 1 "$u/t_dt.log")"; [ $r = 0 ] || rc=3
  ( cd "$T/feedbook_v1" && "$PY" -B test_feedbook_v1.py ) > "$u/t_book.log" 2>&1; r=$?; say "feedbook_v1 tests rc $r | $(tail -n 1 "$u/t_book.log")"; [ $r = 0 ] || rc=3
  ( cd "$T/feedagg_v1" && AGG_READER_DIR="$AR" "$PY" -B feedagg_v2.py --selftest ) > "$u/t_agg.log" 2>&1; r=$?; say "feedagg_v2 selftest (with the agg reader) rc $r | $(tail -n 1 "$u/t_agg.log")"; [ $r = 0 ] || rc=3
  ( cd "$T/feedmetrics_v1" && "$PY" -B feedmetrics_v1.py --selftest ) > "$u/t_met.log" 2>&1; r=$?; say "feedmetrics_v1 selftest rc $r | $(tail -n 1 "$u/t_met.log")"; [ $r = 0 ] || rc=3
  "$PY" -B "$HOME_DIR/tests/test_feed_day_tool_v1.py" "$u/t_tool" > "$u/t_tool.log" 2>&1; r=$?; say "feed_day tool tests rc $r | $(tail -n 1 "$u/t_tool.log")"; [ $r = 0 ] || rc=3
  "$PY" -B "$HOME_DIR/tests/test_feed_day_partday_v1.py" "$u/t_part" > "$u/t_part.log" 2>&1; r=$?; say "feed_day partday tests rc $r | $(tail -n 1 "$u/t_part.log")"; [ $r = 0 ] || rc=3
  if [ -e "$O/unused_default_store" ] || [ -e "$O/unused_default_packs" ]; then say "DEFAULT ROOT USED: a reader fell back on a default root"; rc=3; fi
  iso_result | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || rc=3
  say "UNITS $([ $rc = 0 ] && echo PASS || echo FAIL) | $O"
  return $rc
}

cmd_run(){   # run <D> [test|publish] [COINS]
  local D=$1 mode=${2:-test} coins=${3:-} P MON ROS n fu W k C d dd_ pats pt f b nl ua um hr mr ur r BOOKS="" AC=""
  [[ "$D" =~ ^20[0-9]{6}$ ]] || die "D $D: YYYYMMDD"
  case "$mode" in test|publish) ;; part) [ -n "$UPTO" ] || die "mode part: only through partday" ;; *) die "mode $mode: test or publish" ;; esac
  [ -z "$coins" ] || [[ "$coins" =~ ^[A-Z0-9]+(,[A-Z0-9]+)*$ ]] || die "COINS $coins: the BTC,ETH form"
  need PYTHON FEED FU TU WORK ROSTERS TMP OUT
  [ -x "$PY" ] || die "PYTHON is not executable: $PY"
  case "$S_FU/" in "$HOME_DIR"/*) die "FU must be outside this home" ;; esac
  case "$S_WORK/" in "$HOME_DIR"/*) die "WORK must be outside this home" ;; esac
  P=$(day_shift "$D" -1); MON=$(monday_of "$D"); ROS=$S_ROSTERS/ROSTER_$MON.csv
  start_run "$S_OUT/feed_day_${D}_${UPTO:+H${UPTO}_}$(stamp)_$$"
  if [ "$mode" = publish ]; then fu=$S_FU; W=$S_WORK/feedday_${D}_$(stamp)_$$; elif [ "$mode" = part ]; then fu=$PART_ROOT; W=$O/work; else fu=$O/fu; W=$O/work; fi
  echo "day $D (D-1 $P, the week's Monday $MON) | mode $mode | coins ${coins:-all} | feed $S_FEED | fu $fu | tu $S_TU | work $W | roster $ROS $(s16 "$ROS" 2>/dev/null)" >> "$O/INPUTS.txt"
  say "FEED DAY $D | mode $mode | coins ${coins:-all} | fu $fu | work $W"
  if [ -f "$fu/UNION_${D}_$D.tsv" ]; then say "RUN $D DONE: the feed day $D is already in $fu (its receipt): nothing done"; return 0; fi
  [ -f "$ROS" ] || { say "REFUSED: no roster $ROS"; return 6; }
  if [ -n "$UPTO" ]; then   # part day: every hour 00..HH-1 sealed
    n=0; for k in $(seq 0 $((10#$UPTO - 1))); do [ -f "$S_FEED/sealed/day=$D/SEALED_$D$(printf %02d $k).ok" ] && n=$((n+1)); done
    [ "$n" = $((10#$UPTO)) ] || { say "REFUSED: the feed has $n of the $((10#$UPTO)) sealed hours 00..$(printf %02d $((10#$UPTO - 1))) of $D the part day needs"; return 6; }
  else
  n=$(ls "$S_FEED/sealed/day=$D/" 2>/dev/null | grep -c "^SEALED_$D[0-2][0-9]\.ok$"); [ "$n" = 24 ] || { say "REFUSED: the feed has $n of 24 sealed hours of $D"; return 6; }
  fi
  [ -f "$S_FEED/sealed/day=$P/SEALED_${P}23.ok" ] || say "NOTE: $P hour 23 is not sealed: the rows of $P received in $D are not added"
  mkdir -p "$W" "$fu/binance-futures" "$fu/hyperliquid" || { say "FAILED: the folders $W, $fu"; return 5; }
  # the units first (the nightly's five)
  ( cd "$T/feedunion_v1" && "$PY" -B test_feedunion_v2.py ) > "$O/units_union.txt" 2>&1 || { say "UNITS RED: feedunion_v2: $(tail -n 1 "$O/units_union.txt")"; return 4; }
  ( cd "$T/feedpack_v1" && "$PY" -B test_feedpack_hl_v1.py ) > "$O/units_hl.txt" 2>&1 || { say "UNITS RED: feedpack_hl_v1: $(tail -n 1 "$O/units_hl.txt")"; return 4; }
  ( cd "$T/feedbook_v1" && "$PY" -B test_feedbook_v1.py ) > "$O/units_book.txt" 2>&1 || { say "UNITS RED: feedbook_v1: $(tail -n 1 "$O/units_book.txt")"; return 4; }
  ( cd "$T/feedagg_v1" && AGG_READER_DIR="$AR" "$PY" -B feedagg_v2.py --selftest ) > "$O/units_agg.txt" 2>&1; ua=$?
  ( cd "$T/feedmetrics_v1" && "$PY" -B feedmetrics_v1.py --selftest ) > "$O/units_met.txt" 2>&1; um=$?
  say "UNITS union $(tail -n 1 "$O/units_union.txt" | cut -c1-80), hl $(tail -n 1 "$O/units_hl.txt" | cut -c1-80), book $(tail -n 1 "$O/units_book.txt" | cut -c1-60), agg $(tail -n 1 "$O/units_agg.txt"), metrics $(tail -n 1 "$O/units_met.txt")"
  # the history: D-1..D-3's files from the Seller union, unless a feed day is there
  for k in 1 2 3; do
    d=$(day_shift "$D" -$k); dd_=${d:0:4}-${d:4:2}-${d:6:2}
    if [ -f "$fu/UNION_${d}_$d.tsv" ]; then say "HISTORY $d: a feed day in $fu"; continue; fi
    pats="liquidations_*_$dd_.csv.gz"; [ $k = 1 ] && pats="$pats trades_*_$dd_.csv.gz"; nl=0
    HR=$S_TU; [ -n "$UPTO" ] && [ -f "$S_FU/UNION_${d}_$d.tsv" ] && HR=$S_FU   # part day: D-1..D-3 from FU's feed days first
    for pt in $pats; do for f in "$HR"/binance-futures/$pt; do [ -e "$f" ] || continue; b=$(basename "$f"); [ -e "$fu/binance-futures/$b" ] || { ln -s "$(readlink "$f" || echo "$f")" "$fu/binance-futures/$b" && nl=$((nl+1)); }; done; done
    if [ "$HR" = "$S_TU" ]; then say "HISTORY $d: $nl files linked from the Seller union"; else say "HISTORY $d: $nl files linked from the feed day in FU"; fi
  done
  # the coins our feed recorded in D (the test slice keeps their order)
  "$PY" -B -c "import sys; sys.path.insert(0, sys.argv[1]); import feedunion_v2 as U; print('\n'.join(s[:-4] for s in U.coins_of(sys.argv[2], sys.argv[3])))" "$T/feedunion_v1" "$S_FEED" "$D" > "$W/coins_all.txt" || { say "FAILED: the coins of $D"; return 5; }
  if [ -n "$coins" ]; then echo "$coins" | tr ',' '\n' | awk 'NR==FNR{w[$1]=1; next} ($1 in w)' - "$W/coins_all.txt" > "$W/coins.txt"; else cp "$W/coins_all.txt" "$W/coins.txt"; fi
  say "COINS $(wc -l < "$W/coins.txt" | tr -d ' ') ($(wc -l < "$W/coins_all.txt" | tr -d ' ') recorded)"
  for k in 0 1 2 3; do
    C=$(awk -v k=$k 'NR % 4 == k' "$W/coins.txt" | paste -sd, -)
    [ -n "$C" ] || continue      # a slice of fewer than 4 coins: an empty group is not run (an empty --coins would mean every coin)
    BOOKS="$BOOKS${BOOKS:+,}$W/book$k"
    ( nice -n 10 "$PY" -B "$T/feedbook_v1/feedbook_v1.py" "$D" --feed "$S_FEED" --out "$W/book$k" --home-code "$HC" --coins "$C" ${UPTO:+--upto $((10#$UPTO))} > "$O/book$k.log" 2>&1; echo "BOOK$k rc $?" >> "$O/book$k.log" ) &
  done
  mkdir -p "$fu/aggtrades_um" || { say "FAILED: no $fu/aggtrades_um (FLOWX's first aggTrades root must be a folder)"; return 5; }
  [ -n "$coins" ] && AC=$(echo "$coins" | tr ',' '\n' | sed 's/$/USDT/' | paste -sd, -)
  if [ $ua = 0 ]; then ( nice -n 10 "$PY" -B "$T/feedagg_v1/feedagg_v2.py" "$D" --feed "$S_FEED" --out "$fu/aggtrades_um" ${AC:+--coins "$AC"} ${UPTO:+--upto $((10#$UPTO))} > "$O/agg.log" 2>&1; echo "AGG rc $?" >> "$O/agg.log" ) &
  else echo "AGG rc units" > "$O/agg.log"; fi
  nice -n 10 "$PY" -B "$T/feedpack_v1/feedpack_hl_v1.py" "$D" --feed "$S_FEED" --out "$W/hl" --home-code "$HC" ${coins:+--coins "$coins"} ${UPTO:+--upto $((10#$UPTO))} > "$O/hl.log" 2>&1; hr=$?
  wait
  for k in 0 1 2 3; do [ -f "$O/book$k.log" ] && say "$(tail -n 1 "$O/book$k.log")"; done; say "HL rc $hr: $(tail -n 1 "$O/hl.log" | cut -c1-240)"
  if grep -q 'rc [1-9]' "$O"/book?.log 2>/dev/null; then say "FAILED: a book group failed ($(grep -l 'rc [1-9]' "$O"/book?.log | tr '\n' ' '))"; return 5; fi
  [ $hr = 0 ] || { say "FAILED: feedpack_hl_v1 rc $hr"; return 5; }
  grep -h 'FEEDAGG\|REFUSED\|AGG rc' "$O/agg.log" | cut -c1-300 | says
  grep -q '^AGG rc 0$' "$O/agg.log" || say "NOTE AGGTRADES NOT MADE ($(tail -n 1 "$O/agg.log"); units $(tail -n 1 "$O/units_agg.txt")): X1.FLOWX S01..S10 of $D will read NO_FILE; the feed day goes on"
  if [ $um = 0 ]; then nice -n 10 "$PY" -B "$T/feedmetrics_v1/feedmetrics_v1.py" "$D" --feed "$S_FEED" --out "$fu/feed_metrics" ${UPTO:+--upto $((10#$UPTO))} > "$O/met.log" 2>&1; mr=$?; else mr=units; fi
  grep -h 'FEEDMETRICS\|REFUSED' "$O/met.log" 2>/dev/null | cut -c1-300 | says
  [ "$mr" = 0 ] || say "NOTE TOPLONGSHORT NOT MADE (rc $mr; units $(tail -n 1 "$O/units_met.txt")): intel reads none for $D; the feed day goes on"
  nice -n 10 "$PY" -B "$T/feedunion_v1/feedunion_v2.py" "$D" --feed "$S_FEED" --out "$fu" --workers 4 --book "$BOOKS" --hl "$W/hl" --derivative --home-code "$HC" --roster "$ROS" ${coins:+--coins "$coins"} ${UPTO:+--upto $((10#$UPTO))} > "$O/union.log" 2>&1; ur=$?
  grep -E 'CHUNKS|FEEDUNION|NOTE|REFUSED|Error' "$O/union.log" | cut -c1-300 | says
  [ $ur = 0 ] || { say "FAILED: feedunion_v2 rc $ur (union.log)"; return 5; }
  if [ -n "$UPTO" ]; then
    [ -f "$fu/PART_UNION_${D}_H$UPTO.tsv" ] || { say "FAILED: no receipt $fu/PART_UNION_${D}_H$UPTO.tsv"; return 5; }
    [ -e "$fu/UNION_${D}_$D.tsv" ] && { say "FAILED: a whole-day receipt UNION_${D}_$D.tsv in the part root"; return 5; }
  else
  [ -f "$fu/UNION_${D}_$D.tsv" ] || { say "FAILED: no receipt $fu/UNION_${D}_$D.tsv"; return 5; }
  fi
  dd_=${D:0:4}-${D:4:2}-${D:6:2}; say "DAY FILES $(ls "$fu/binance-futures" | grep -c "_$dd_.csv.gz"), Hyperliquid $(ls "$fu/hyperliquid" | grep -c "_$dd_.csv.gz")"
  if [ -e "$O/unused_default_store" ] || [ -e "$O/unused_default_packs" ]; then say "DEFAULT ROOT USED: a reader fell back on a default root"; return 3; fi
  iso_result | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || return 3
  if [ -n "$UPTO" ]; then
    "$PY" -B -c 'import json,sys,datetime as t; D,H,fu,O,v,sh=sys.argv[1:7]; h=int(H); c=t.datetime.strptime(D,"%Y%m%d")+t.timedelta(hours=h)
json.dump(dict(day=D, part_day=True, cut_hour=h, hours_used="00-%02d" % (h-1), n_hours=h, cut_utc=c.strftime("%Y-%m-%dT%H:%M:%SZ"), rows="received before cut_utc",
receipt="PART_UNION_%s_H%02d.tsv" % (D,h), made_utc=t.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"), tool="feed_day "+v, feed_day_sh16=sh, run=O),
open(fu+"/PART_DAY_%s.json" % D,"x"), indent=1, sort_keys=True)' "$D" "$UPTO" "$fu" "$O" "$VERSION" "$(s16 "$HOME_DIR/feed_day.sh")" || { say "FAILED: PART_DAY_$D.json"; return 5; }
    say "PARTDAY $D H$UPTO DONE | the part day $D (hours 00..$(printf %02d $((10#$UPTO - 1))), cut $("$PY" -c 'import json,sys; print(json.load(open(sys.argv[1]))["cut_utc"])' "$fu/PART_DAY_$D.json")) in $fu: receipt PART_UNION_${D}_H$UPTO.tsv, PART_DAY_$D.json | $O"
    return 0
  fi
  say "RUN $D DONE | the feed day $D in $fu: receipt UNION_${D}_$D.tsv | $O"
  return 0
}

nightly_value(){   # the nightly's own value of a settings key (this home's settings/SETTINGS_MAC_MINI.env), resolved; empty when none
  local v; v=$(grep -E "^$1=" "$HOME_DIR/settings/SETTINGS_MAC_MINI.env" 2>/dev/null | head -n 1 | cut -d= -f2-); [ -n "$v" ] && { (cd "$v" 2>/dev/null && pwd -P) || echo "$v"; }
}
cmd_partday(){   # partday <D> <HH> <PART_ROOT> [COINS]
  local D=$1 H=$2 R=$3 coins=${4:-} now cut rp fur nfu
  [[ "$D" =~ ^20[0-9]{6}$ ]] || die "D $D: YYYYMMDD"
  [[ "$H" =~ ^[0-9]{2}$ ]] && [ $((10#$H)) -ge 1 ] && [ $((10#$H)) -le 23 ] || die "HH $H: 01..23 (the hours 00..HH-1 are used; 24 is the whole day: run)"
  [[ "$R" = /* ]] || die "PART_ROOT $R: an absolute path"
  [ -e "$R" ] && die "PART_ROOT $R exists: a part day goes into a new folder"
  [ -d "$(dirname "$R")" ] || die "PART_ROOT's parent $(dirname "$R") is not a folder"
  rp=$(cd "$(dirname "$R")" && pwd -P)/$(basename "$R")
  need FU; fur=$(cd "$S_FU" 2>/dev/null && pwd -P || echo "$S_FU"); nfu=$(nightly_value FU)
  for x in "$fur" "$nfu"; do [ -n "$x" ] || continue; case "$rp/" in "$x"/*) die "PART_ROOT $R is inside the feed union $x: a part day never goes into FU" ;; esac; done
  case "$rp/" in "$HOME_DIR"/*) die "PART_ROOT must be outside this home" ;; esac
  now=$(date -u +%s); cut=$("$S_PYTHON" -c 'import calendar,sys,time; print(calendar.timegm(time.strptime(sys.argv[1],"%Y%m%d")) + 3600*int(sys.argv[2]))' "$D" "$H") || die "cut time"
  [ "$cut" -le "$now" ] || die "the cut $D ${H}:00Z is in the future"
  UPTO=$H; PART_ROOT=$rp
  mkdir "$PART_ROOT" || die "cannot make $PART_ROOT"
  cmd_run "$D" part "$coins"; local rc=$? kb
  # its own scratch: after a successful part day the union's hour chunks (PART_ROOT/chunks) and the run's work folder go (the day files,
  # receipts and RESULT stay); after a failure they stay for diagnosis unless over PART_KEEP_GB (default 5) GB, then they go too (said)
  if [ $rc = 0 ]; then rm -rf "${PART_ROOT:?}/chunks" "${O:?}/work"; echo "PARTDAY CLEANED: chunks and work folder removed (the part day's files stay)" | tee -a "$O/RESULT.txt"
  else kb=$(du -sk "${PART_ROOT:?}/chunks" "${O:?}/work" 2>/dev/null | awk '{s+=$1} END{print s+0}')
    if [ "$kb" -gt $(( ${PART_KEEP_GB:-5} * 1048576 )) ]; then rm -rf "${PART_ROOT:?}/chunks" "${O:?}/work"; echo "PARTDAY FAILED (rc $rc): chunks and work ($((kb / 1048576)) GB) over PART_KEEP_GB ${PART_KEEP_GB:-5}: removed" | tee -a "$O/RESULT.txt"
    else echo "PARTDAY FAILED (rc $rc): chunks and work ($((kb / 1024)) MB) kept for diagnosis in $PART_ROOT and $O" | tee -a "$O/RESULT.txt"; fi
  fi
  return $rc
}

CMD=${1:-}; [ $# -ge 2 ] || { sed -n 2,23p "$0"; exit 2; }
load_settings "$2"; shift 2
case "$CMD" in
  check) cmd_check ;;
  units) cmd_units ;;
  run) [ $# -ge 1 ] && [ $# -le 3 ] || die "run <settings> <D> [test|publish] [COINS]"; cmd_run "$@" ;;
  partday) [ $# -ge 3 ] && [ $# -le 4 ] || die "partday <settings> <D> <HH> <PART_ROOT> [COINS]"; cmd_partday "$@" ;;
  *) sed -n 2,23p "$0"; exit 2 ;;
esac
