#!/bin/bash
# ui2.sh (UI2 V2.0, UI seat 30 Oct 2026; TEST, NOT REVIEWED): THE ONE ENTRY of UI2, the owner's UI (Dashboard, Day, Live, News). Runs only from
# this home: every script it runs is inside it (code/, static/, tree/, tree_old/, bin/); this machine's values come from ONE settings file,
# settings/ui2_settings.json (settings/ui2_settings_EXAMPLE.json documents it). <settings> = that file's path.
# ; 14:2x Berlin: the release serves the 4 menu tabs only.
#   bash ui2.sh check  <settings>                   settings, data folders, fingerprints, machine-path scan
#   bash ui2.sh units  <settings>                   the unit tests, from this home (planted files, seconds)
#   bash ui2.sh run    <settings> [port]            the server in the foreground on PORT (the live UI); isolation logged when FORBID is set
#   bash ui2.sh smoke  <settings> [port]            a second server on TEST_PORT from this home: every tab and API asked, ISOLATION, nothing
#                                                   written in the home; then stopped (the live one is never touched)
#   bash ui2.sh submit <settings> <claim> <check|units|smoke>   the same as a runner job named by its claim number (QUEUE)
#   bash ui2.sh contracts <settings>                the data contracts (contracts/*.json) checked on the data this settings file names
# Exit: 0 done; 2 refused before any output; 3 a step or a check failed (RESULT.txt says which).
set -uo pipefail
HOME_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
VERSION=V2.116; TOOL=UI2
FACES=dashboard,dayone,live,livelayer,news,calendar,livemetrics,chat,crew,project
TOP=" _about version paths python port test_port node out forbid queue max_job_min "
DATA_KEYS="U2_FORENSICS_ROOT U2_LAB_DAYS U2_LAB_DAYS_LIVE U2_INTEL_DAYS U2_NEWS_STATE U2_FEED_ROOT U2_LIVE_SETTINGS U2_LIVE_STATE U2_LIVE_CACHE U2_API_LOG_DIR"
die(){ echo "REFUSED: $*" >&2; exit 2; }
stamp(){ date -u +%Y%m%dT%H%M%SZ; }
s16(){ shasum -a 256 "$1" 2>/dev/null | cut -c1-16 || sha256sum "$1" | cut -c1-16; }
load_settings(){   # the one JSON settings file: its python read as text first, then every field read by that python (json, nothing run)
  local f=$1 k v
  [ -f "$f" ] || die "settings file not found: $f"
  SETTINGS=$(cd "$(dirname "$f")" && pwd -P)/$(basename "$f")
  PY=$(sed -n 's/^ *"python": *"\(.*\)",\{0,1\} *$/\1/p' "$SETTINGS" | head -n 1)
  [ -n "$PY" ] && [ -x "$PY" ] || die "settings: python is missing or not executable: '$PY'"
  local dump; dump=$("$PY" -B -c '
import json, sys
top = set(sys.argv[2].split())
d = json.load(open(sys.argv[1]))
bad = sorted(set(d) - top)
if bad:
    print("ERR\tunknown settings field(s): " + ", ".join(bad)); sys.exit(0)
for k in ("python", "port", "test_port", "node", "out", "forbid", "queue", "max_job_min"):
    print("S_%s\t%s" % (k.upper(), "" if d.get(k) is None else d.get(k)))
for k, v in (d.get("paths") or {}).items():
    print("P_%s\t%s" % (k, v))
' "$SETTINGS" "$TOP" 2>&1) || die "settings unreadable: $dump"
  while IFS=$'\t' read -r k v; do
    [ "$k" = ERR ] && die "$v"
    [[ "$k" =~ ^[SP]_[A-Z0-9_]+$ ]] || die "settings read: $k"
    printf -v "$k" '%s' "$v"
  done <<< "$dump"
  for k in $DATA_KEYS; do v=P_$k; [ -n "${!v:-}" ] || die "settings: paths.$k is empty"; done
}
need(){ local k v; for k in "$@"; do v=S_$k; [ -n "${!v:-}" ] || die "settings: $(echo "$k" | tr A-Z a-z) is empty"; done; }
env_setup(){   # $1 $2 = the live cache and api log folders this process writes to (outside the home; '' = the settings' own)
  unset PYTHONPATH PYTHONHOME PYTHONSTARTUP LAB3_METRICS LAB3_OLD_TO_NEW LAB3_CODE CTXG_ISOLATE
  for k in $(env | sed -n 's/^\(U2_[A-Z0-9_]*\)=.*/\1/p'); do unset "$k"; done
  export PYTHONDONTWRITEBYTECODE=1 U2_SETTINGS="$SETTINGS" U2_FACES="$FACES" U2_LIVE_KEEP_S=60
  CACHE=${1:-$P_U2_LIVE_CACHE}; APILOG=${2:-$P_U2_API_LOG_DIR}
  [ -n "${1:-}" ] && export U2_LIVE_CACHE="$1"; [ -n "${2:-}" ] && export U2_API_LOG_DIR="$2"
  return 0
}
iso_on(){   # every Python process logs each file it opens under forbid outside this home and the settings' data (bin/isolation, the home kit)
  ISOLOG=$1; : > "$ISOLOG"
  if [ -n "$S_FORBID" ]; then
    local a="$HOME_DIR:$SETTINGS:$S_OUT:$CACHE:$APILOG" k v r
    for k in $DATA_KEYS; do [ "$k" = U2_FORENSICS_ROOT ] && continue; v=P_$k; a="$a:${!v}"; done
    [ -n "${P_U2_CREW_FEED:-}" ] && a="$a:$P_U2_CREW_FEED"   # V2.55: the crew board's feed (the Crew tab), under the dev tree on this machine
    while IFS=$'\t' read -r r _; do case "$r" in ''|'#'*|path) continue ;; esac; a="$a:$P_U2_FORENSICS_ROOT/$r"; done < "$HOME_DIR/LEGACY_DATA_V1.tsv"
    export PYTHONPATH="$HOME_DIR/bin/isolation" CTXG_ISOLATE=1 CTXG_FORBID="$S_FORBID" CTXG_ISOLATION_LOG="$ISOLOG" CTXG_ALLOW="$a"
  fi
}
iso_result(){
  if [ -z "$S_FORBID" ]; then echo "ISOLATION NOT CHECKED (forbid is empty in the settings)"; return 0; fi
  if [ -s "$ISOLOG" ]; then echo "ISOLATION FAILED: $(cut -f4 "$ISOLOG" | sort -u | wc -l | tr -d ' ') files opened under $S_FORBID outside this home and the settings' data, first: $(cut -f4 "$ISOLOG" | sort -u | head -n 5 | tr '\n' ' ')"; return 3; fi
  echo "ISOLATION OK: no Python process opened a file under $S_FORBID outside this home and the settings' data"; return 0
}
ledger(){ printf '%s\t%s\t%s\t%s\t%s\n' "$(date -u +%FT%TZ)" "$CMD" "$1" "$O" "$2" >> "$S_OUT/UI2_LEDGER_V1.tsv"; }
say(){ echo "$*" | tee -a "$O/RESULT.txt"; }
home_list(){ ( cd "$HOME_DIR" && find . -path ./.twins -prune -o -print | sort ); }
start_run(){   # $1 = the run folder (new)
  need PYTHON OUT
  [ -x "$PY" ] || die "PYTHON is not executable: $PY"
  case "$S_OUT/" in "$HOME_DIR"/*) die "OUT must be outside this home" ;; esac
  mkdir -p "$S_OUT" || die "OUT not writable: $S_OUT"
  O=$1; [ -e "$O" ] && die "run folder exists (one a second): $O"; mkdir -p "$O" || die "cannot make $O"
  ledger START "$TOOL $VERSION"
  trap 'rc=$?; if [ $rc = 0 ]; then ledger RESULT "$(tail -n 1 "$O/RESULT.txt" 2>/dev/null)"; else ledger FAILED "exit $rc"; fi' EXIT
  { echo "$TOOL $VERSION | command $CMD | utc $(date -u +%FT%TZ) | home $HOME_DIR"
    echo "settings $SETTINGS $(s16 "$SETTINGS") | VENDOR.tsv $(s16 "$HOME_DIR/VENDOR.tsv") | ui2.sh $(s16 "$HOME_DIR/ui2.sh")"
    echo "python $PY | $("$PY" -c 'import sys, numpy, pyarrow; print(sys.version.split()[0], "numpy", numpy.__version__, "pyarrow", pyarrow.__version__)' 2>&1)"; } > "$O/INPUTS.txt"
  home_list > "$O/HOME_BEFORE.txt"; : > "$O/HOME_MARK"
}
home_unchanged(){   # nothing written inside the home during the run: the same entries, none modified since the run began
  home_list > "$O/HOME_AFTER.txt"
  ( cd "$HOME_DIR" && find . -path ./.twins -prune -o -newer "$O/HOME_MARK" -print ) > "$O/HOME_NEWER.txt"
  if cmp -s "$O/HOME_BEFORE.txt" "$O/HOME_AFTER.txt" && [ ! -s "$O/HOME_NEWER.txt" ]; then
    echo "HOME UNCHANGED: $(wc -l < "$O/HOME_AFTER.txt" | tr -d ' ') entries, none added, removed or modified during the run"; return 0; fi
  echo "HOME CHANGED: $(diff "$O/HOME_BEFORE.txt" "$O/HOME_AFTER.txt" | grep -c '^[<>]') entries added or removed, $(wc -l < "$O/HOME_NEWER.txt" | tr -d ' ') modified: $( (diff "$O/HOME_BEFORE.txt" "$O/HOME_AFTER.txt" | grep '^[<>]'; cat "$O/HOME_NEWER.txt") | head -n 3 | tr '\n' ' ')"; return 3
}

cmd_check(){
  need PYTHON OUT; local bad=0 k v p
  v=$("$PY" -c 'import sys, numpy, pyarrow; print(sys.version.split()[0], "numpy", numpy.__version__, "pyarrow", pyarrow.__version__)' 2>&1)
  case "$v" in *numpy*pyarrow*) echo "PYTHON $PY $v" ;; *) echo "PYTHON NOT USABLE $PY: $v"; bad=1 ;; esac
  echo "SETTINGS $SETTINGS $(s16 "$SETTINGS")"
  ( unset U2_SETTINGS; for k in $(env | sed -n 's/^\(U2_[A-Z0-9_]*\)=.*/\1/p'); do unset "$k"; done
    "$PY" -B -c 'import sys; sys.path.insert(0, sys.argv[1]); import u2_settings as S
used = S.load(sys.argv[2])
print("SETTINGS LOADED: %d keys (%s)" % (len(used), ", ".join(sorted(k for k, v in used.items() if v[1] == "file")[:3]) + ", ..."))' "$HOME_DIR/code" "$SETTINGS" ) || { echo "SETTINGS REFUSED"; bad=1; }
  for k in U2_LAB_DAYS U2_LAB_DAYS_LIVE U2_INTEL_DAYS U2_FORENSICS_ROOT U2_FEED_ROOT U2_NEWS_STATE U2_LIVE_STATE; do v=P_$k; [ -d "${!v}" ] && echo "$k ok ${!v}" || { echo "$k MISSING ${!v}"; bad=1; }; done
  [ -f "$P_U2_LIVE_SETTINGS" ] && echo "U2_LIVE_SETTINGS ok $P_U2_LIVE_SETTINGS" || { echo "U2_LIVE_SETTINGS MISSING $P_U2_LIVE_SETTINGS"; bad=1; }
  while IFS=$'\t' read -r p _ _ must; do case "$p" in ''|'#'*|path) continue ;; esac
    if [ -e "$P_U2_FORENSICS_ROOT/$p" ]; then echo "old tree data ok $p"; elif [ "$must" = no ]; then echo "old tree data absent $p (the page says so; not needed)"; else echo "old tree data MISSING $p"; bad=1; fi
  done < "$HOME_DIR/LEGACY_DATA_V1.tsv"
  for v in "$S_OUT" "$P_U2_LIVE_CACHE" "$P_U2_API_LOG_DIR"; do case "$v/" in "$HOME_DIR"/*) echo "INSIDE THE HOME $v"; bad=1; continue ;; esac; mkdir -p "$v" 2>/dev/null && [ -w "$v" ] && echo "writable ok $v" || { echo "NOT WRITABLE $v"; bad=1; }; done
  [[ "$S_PORT" =~ ^[0-9]+$ ]] && [[ "$S_TEST_PORT" =~ ^[0-9]+$ ]] && [ "$S_PORT" != "$S_TEST_PORT" ] && echo "port $S_PORT, test_port $S_TEST_PORT" || { echo "port / test_port not two different numbers"; bad=1; }
  [ -z "$S_NODE" ] && echo "node empty: the 2 node printing tests run where node is (RUN_PROOF.md)" || { [ -x "$S_NODE" ] && echo "NODE $("$S_NODE" --version)" || { echo "NODE NOT USABLE $S_NODE"; bad=1; }; }
  [ -z "$S_FORBID" ] && echo "forbid empty: runs will not prove isolation" || echo "forbid $S_FORBID"
  "$PY" -B "$HOME_DIR/bin/home_v1.py" check || bad=1
  "$PY" -B "$HOME_DIR/bin/path_scan_v1.py" | tail -n 3; [ "${PIPESTATUS[0]}" = 0 ] || bad=1
  [ $bad = 0 ] && echo "CHECK OK" || { echo "CHECK FAILED"; return 3; }
}

cmd_units(){
  local u rc=0 r
  start_run "$S_OUT/ui2_units_$(stamp)"; u=$O/units; mkdir -p "$u"
  env_setup "$O/cache_live" "$O/api_log"; iso_on "$O/ISOLATION.log"
  say "UNITS $TOOL $VERSION from $HOME_DIR"
  # each test runs inside the run folder, so a relative open lands there, never in the job's folder
  t(){ local name=$1; shift; ( cd "$u" && "$@" ) > "$u/$name.log" 2>&1; r=$?; say "$name rc $r | $(tail -n 1 "$u/$name.log")"; [ $r = 0 ] || rc=3; }
  t home_check "$PY" -B "$HOME_DIR/bin/home_v1.py" check
  t path_scan "$PY" -B "$HOME_DIR/bin/path_scan_v1.py"
  t home_kit "$PY" -B "$HOME_DIR/tests/test_home_kit_v1.py" "$u/t_kit"
  t prefix "$PY" -B "$HOME_DIR/tests/test_prefix_v1.py" "$HOME_DIR" "$u/t_prefix"     # V2.12 guard G12: one name, one file
  t canon "$PY" -B "$HOME_DIR/tests/test_canon_v2.py" "$HOME_DIR" "$u/t_canon"       # V2.13 guard G13: the kit and its manual agree (V2.14: each entry once)
  t census "$PY" -B "$HOME_DIR/tests/test_kit_census_v3.py" "$HOME_DIR" "$u/t_census"  # V2.13 guard G14: drawing around the kit only goes down; V2.29 v2: sizes and colours from a value too, whole files; V2.31 v3: a word's colour from a value too
  t register "$PY" -B "$HOME_DIR/tests/test_register_v1.py" "$HOME_DIR" "$u/t_register"  # V2.17 guard G15: REGISTER.tsv and TOOL.json are true
  t version "$PY" -B "$HOME_DIR/tests/test_version_v1.py" "$HOME_DIR"   # V2.31 guard G16: one edition name (ui2.sh, TOOL.json, README, ARCHITECTURE, CHANGELOG)
  t contracts_check "$PY" -B "$HOME_DIR/verify/data_contracts_v3/test_check_data_contracts_v3.py" "$HOME_DIR/tools/check_data_contracts_v3.py" "$u/t_contracts"   # V2.31: the data contract checker on planted stores
  t page_keys "$PY" -B "$HOME_DIR/verify/data_contracts_v3/test_page_keys_v1.py" "$HOME_DIR"   # V2.31: every key the market page reads is in its contract
  t settings "$PY" -B "$HOME_DIR/verify/settings_v2/test_u2_settings_v2.py" "$HOME_DIR/code/u2_settings.py"
  t crew_reader "$PY" -B "$HOME_DIR/verify/crew_v1/test_crew_reader_v1.py" "$HOME_DIR"   # V2.55: the Crew tab's reader on planted feeds
  t intel_reader "$PY" -B "$HOME_DIR/verify/intel_dash_v1/test_intel_reader_v2.py" "$HOME_DIR/code/u2_faces/dashboard.py"
  t intel_v10_make "$PY" -B "$HOME_DIR/verify/intel_v10_3/test_make_v10_v3.py" "$HOME_DIR" "$u/t_intel10"   # V2.28: the served market page is the made one, no hand drawing; V2.29 v2: the shapes on the kit, markup and script; V2.31 v3: no colour from a value, no ladder
  t day_tab "$PY" -B "$HOME_DIR/verify/daytab_lab3/test_u2_lab3day_v2.py" "$HOME_DIR/code" "$HOME_DIR/tree/team/LAB3/code" "$u/t_day"
  t day_stale "$PY" -B "$HOME_DIR/verify/daytab_stale_v1/test_u2_lab3day_stale_v1.py" "$HOME_DIR/code" "$HOME_DIR/tree/team/LAB3/code" "$u/t_stale" "$HOME_DIR/verify/daytab_lab3"
  t day_drop "$PY" -B "$HOME_DIR/verify/daytab_drop_v1/test_daytab_drop_v1.py" "$HOME_DIR/code" "$HOME_DIR/tree/team/LAB3/code" "$u/t_drop" "$HOME_DIR/verify/daytab_lab3" "$HOME_DIR/verify/daytab_drop_v1/u2_lab3day_V2_4_ref.py"
  t live_nice "$PY" -B "$HOME_DIR/verify/livelayer_nice_v1/test_nicer_v1.py" "$HOME_DIR/code/u2_faces/livelayer.py"
  t live_keep "$PY" -B "$HOME_DIR/verify/livelayer_keep_v1/test_keeper_v1.py" "$HOME_DIR/code/u2_faces/livelayer.py"
  t live_slow "$PY" -B "$HOME_DIR/verify/livelayer_slow_v1/test_slow_errlog_v1.py" "$HOME_DIR/code/u2_faces/livelayer.py"
  t live_tear "$PY" -B "$HOME_DIR/verify/live_tear_v1/test_tear_v1.py" "$HOME_DIR/code"     # V2.16 one save, one view (the Live snapshot tear fix); V2.19 a short file is flagged
  t live_export "$PY" -B "$HOME_DIR/verify/live_export_v1/test_live_export_v1.py" "$HOME_DIR"   # V2.32: the live export reader
  t live_cadence "$PY" -B "$HOME_DIR/verify/live_metrics_v1/test_cadence_v1.py" "$HOME_DIR"   # V2.35: on time or late, per metric
  t live_now "$PY" -B "$HOME_DIR/verify/live_now_v1/test_live_now_v1.py" "$HOME_DIR"   # V2.38: newest per coin and market, by group
  t chat_proxy "$PY" -B "$HOME_DIR/verify/chat_proxy_v1/test_chat_proxy_v1.py" "$HOME_DIR"   # V2.46: the pass-through to the chat runner: doors, send, stream, limits
  t chat_state "$PY" -B "$HOME_DIR/verify/chat_state_v1/test_chat_state_v1.py" "$HOME_DIR"   # V2.45: the Chat tab's reader and face: where the runner is, start it, say why not
  t live_hist "$PY" -B "$HOME_DIR/verify/live_hist_v1/test_live_hist_v1.py" "$HOME_DIR"   # V2.39: the history keeper and the chart ids
  t live_trim "$PY" -B "$HOME_DIR/verify/live_trim_v1/test_live_trim_v1.py" "$HOME_DIR"   # V2.47: the nightly trim of _old and the Live cache (planted folders)
  t live_rows "$PY" -B "$HOME_DIR/verify/live_rows_v1/test_live_rows_v1.py" "$HOME_DIR"   # V2.50: the binary hour files (parquet, arrow parts) give the tsv lines back
  t live_light "$PY" -B "$HOME_DIR/verify/live_light_v1/test_live_light_v1.py" "$HOME_DIR"   # V2.48: the chart's rows since, the open groups only
  if [ -n "$S_NODE" ]; then
    t chat_kit "$S_NODE" "$HOME_DIR/verify/chat_kit_v1/test_chat_kit_v1.js" "$HOME_DIR/static/u2chart.js"   # V2.45: the chat thread and composer of the kit
    t chat_page "$S_NODE" "$HOME_DIR/verify/chat_page_v1/test_chat_page_v1.js" "$HOME_DIR/static/u2chart.js" "$HOME_DIR/static/chat.js"   # V2.45: the Chat page on a scripted runner
    t intel_print "$S_NODE" "$HOME_DIR/verify/intel_dash_v1/test_intel_fmt_v1.js" "$HOME_DIR/static/dashboard.js"
    t news_cal "$S_NODE" "$HOME_DIR/verify/news_cal_v1/test_news_cal_v1.js" "$HOME_DIR/static/news.js"
    t day_drop_js "$S_NODE" "$HOME_DIR/verify/daytab_drop_v1/test_daytab_drop_v1.js" "$HOME_DIR/static/dayone.js"
    t kit_timechart "$S_NODE" "$HOME_DIR/verify/kit_timechart_v3/test_timechart_v3.js" "$HOME_DIR/static/u2chart.js"   # V2.15 the kit time chart; V2.28 v2: fmt, left scale, ink per point, readout label/extra/last, edge names, pane titles, ladder, ref, range
    t kit_table "$S_NODE" "$HOME_DIR/verify/kit_table_v4/test_table_v4.js" "$HOME_DIR/static/u2chart.js"   # V2.16 the kit's one table (R4c); V2.17 tone, order, row class and hover; V2.22 node, cell class, cell ref, row click, group heads; V2.23 v4: cell ref after the drawing, head title
    t live_tab_r5 "$S_NODE" "$HOME_DIR/verify/live_tab_r5_v1/test_live_tab_r5_v1.js" "$HOME_DIR/static/livelayer.js"   # V2.23 R5: the Live table's tables on the kit
    t intel_dash_r5 "$S_NODE" "$HOME_DIR/verify/intel_dash_r5_v1/test_intel_dash_r5_v1.js" "$HOME_DIR/static/dashboard.js"   # V2.22 R5: the Dashboard's tables on the kit
    t news_story "$S_NODE" "$HOME_DIR/verify/news_story_v1/test_news_story_v1.js" "$HOME_DIR/static/u2chart.js" "$HOME_DIR/static/news.js"   # V2.17 R5: the News story table on the kit
    t news_ev_r5 "$S_NODE" "$HOME_DIR/verify/news_ev_r5_v1/test_news_ev_r5_v1.js" "$HOME_DIR/static/u2chart.js" "$HOME_DIR/static/news.js"   # V2.24 R5: the News event drawer on the kit
    t frame_r5 "$S_NODE" "$HOME_DIR/verify/frame_r5_v1/test_frame_r5_v1.js" "$HOME_DIR/static/u2.js"   # V2.24 R5: the page frame (lists, records, as-of strip) on the kit
    t day_about_r5 "$S_NODE" "$HOME_DIR/verify/day_about_r5_v1/test_day_about_r5_v1.js" "$HOME_DIR/static/u2chart.js" "$HOME_DIR/static/dayone.js"   # V2.25 R5: the Day tab's about table on the kit
    t day_route "$S_NODE" "$HOME_DIR/verify/day_route_v1/test_day_route_v1.js" "$HOME_DIR/static/dayone.js"   # V2.26: the Day tab's route after the old page moved out
    t kit_spark "$S_NODE" "$HOME_DIR/verify/kit_spark_v3/test_spark_v3.js" "$HOME_DIR/static/u2chart.js"   # V2.27 R5 charts: the kit's spark line; V2.28 v2: several runs on one scale; V2.29 v3: right-aligned runs, kit roles, a dash per run
    t kit_shapes "$S_NODE" "$HOME_DIR/verify/kit_shapes_v2/test_shapes_v2.js" "$HOME_DIR/static/u2chart.js"   # V2.29 R5 finished: heat grid, tile map, meter, columns; V2.31 v2: inkWord
    t live_chart_r5 "$S_NODE" "$HOME_DIR/verify/live_chart_r5_v1/test_live_chart_r5_v1.js" "$HOME_DIR/static/u2chart.js" "$HOME_DIR/static/livelayer.js"   # V2.27 R5 charts: the Live coin chart on the kit
    t dash_spark_r5 "$S_NODE" "$HOME_DIR/verify/dash_spark_r5_v1/test_dash_spark_r5_v1.js" "$HOME_DIR/static/dashboard.js"   # V2.27 R5 charts: the Dashboard tiles' spark on the kit
    t live_metrics_page "$S_NODE" "$HOME_DIR/verify/live_metrics_v1/test_livemetrics_v1.js" "$HOME_DIR/static/u2chart.js" "$HOME_DIR/static/livemetrics.js"   # V2.35: the Live metrics tab on the kit
    t live_light_js "$S_NODE" "$HOME_DIR/verify/live_light_v1/test_live_light_v1.js" "$HOME_DIR"   # V2.48: the page merges the rows since; the table every 30 s; no ask while hidden
    t crew_floor "$S_NODE" "$HOME_DIR/verify/crew_v1/test_crew_floor_v1.js" "$HOME_DIR/static/crewfloor.js"   # V2.58: the trading floor's models
    t dash_floor "$S_NODE" "$HOME_DIR/verify/dash_floor_v1/test_dash_floor_v1.js" "$HOME_DIR/static/dashfloor.js"   # V2.73: the market sky's models
    t crew_page "$S_NODE" "$HOME_DIR/verify/crew_v1/test_crew_page_v1.js" "$HOME_DIR/static/u2chart.js" "$HOME_DIR/static/crew.js"   # V2.55: the Crew tab on the kit
    t live_now_page "$S_NODE" "$HOME_DIR/verify/live_now_v1/test_livenow_v1.js" "$HOME_DIR/static/u2chart.js" "$HOME_DIR/static/livenow.js"   # V2.38: the new metrics on the Live tab
  else
    say "node tests NOT RUN here (NODE empty): intel_print 97, news_cal 41, day_drop_js 5, kit_timechart 15, kit_table 16 and news_story 6 run where node is; verify/kit_timechart_v3/browser_timechart_v1.js where Playwright is (RUN_PROOF.md)"
  fi
  iso_result | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || rc=3
  home_unchanged | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || rc=3
  say "UNITS $([ $rc = 0 ] && echo PASS || echo FAIL) | $O"
  return $rc
}

cmd_smoke(){
  local port=${1:-$S_TEST_PORT} rc=0 pid i up=0
  need TEST_PORT; [[ "$port" =~ ^[0-9]+$ ]] || die "port: a number"; [ "$port" != "$S_PORT" ] || die "smoke never uses the live port $S_PORT"
  if curl -s -o /dev/null -m 2 "http://127.0.0.1:$port/"; then die "port $port already answers: pick a free TEST_PORT"; fi
  start_run "$S_OUT/ui2_smoke_$(stamp)"
  env_setup "$O/cache_live" "$O/api_log"; mkdir -p "$O/cache_live" "$O/api_log"; iso_on "$O/ISOLATION.log"
  say "SMOKE $TOOL $VERSION from $HOME_DIR on port $port (faces $FACES)"
  ( cd "$HOME_DIR/code" && exec nice -n 10 "$PY" -B u2_server.py "$port" ) > "$O/server.log" 2>&1 &
  pid=$!
  for i in $(seq 1 120); do curl -s -o /dev/null -m 2 "http://127.0.0.1:$port/" && { up=1; break; }; "$PY" -c 'import time; time.sleep(0.5)'; done
  [ $up = 1 ] || { say "the server did not answer in 60 s: $(tail -n 3 "$O/server.log" | tr '\n' ' ')"; kill $pid 2>/dev/null; return 3; }
  say "server pid $pid up"
  "$PY" -B "$HOME_DIR/bin/smoke_ui2_v1.py" "http://127.0.0.1:$port" "$O/cache_live" "$O/pages" 2>&1 | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || rc=3
  kill $pid 2>/dev/null; "$PY" -c 'import time; time.sleep(2)'; kill -9 $pid 2>/dev/null
  pkill -f "$O/cache_live" 2>/dev/null
  if grep -q 'Fatal Python error' "$O/server.log"; then say "server.log: CRASH"; rc=3; else say "server.log: no crash"; fi
  iso_result | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || rc=3
  home_unchanged | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || rc=3
  say "SMOKE $([ $rc = 0 ] && echo PASS || echo FAIL) | $O"
  return $rc
}

cmd_run(){   # the live server in the foreground (a service manager or a runner job starts it)
  local port=${1:-$S_PORT}
  [[ "$port" =~ ^[0-9]+$ ]] || die "port: a number"
  start_run "$S_OUT/ui2_run_$(stamp)"
  env_setup "" ""; mkdir -p "$CACHE" "$APILOG"; iso_on "$O/ISOLATION.log"
  say "RUN $TOOL $VERSION from $HOME_DIR on port $port (faces $FACES); isolation log $O/ISOLATION.log"
  cd "$HOME_DIR/code" && exec "$PY" -B u2_server.py "$port"
}

cmd_contracts(){   # V2.31: every data contract in contracts/ checked on the data folders this settings file names; a run folder with RESULT.txt and CONTRACTS.json
  local rc=0
  start_run "$S_OUT/ui2_contracts_$(stamp)"
  say "CONTRACTS $TOOL $VERSION from $HOME_DIR with $SETTINGS"
  "$PY" -B "$HOME_DIR/tools/check_data_contracts_v3.py" "$HOME_DIR/contracts" --settings "$SETTINGS" --json "$O/CONTRACTS.json" 2>&1 | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || rc=3
  say "CONTRACTS $([ $rc = 0 ] && echo PASS || echo FAIL) | $O"
  return $rc
}

cmd_submit(){   # submit <claim> <check|units|smoke>
  need QUEUE; [ -d "$S_QUEUE/IN" ] || die "QUEUE has no IN folder: $S_QUEUE"
  local claim=${1:-} what=${2:-} n mins=10
  [[ "$claim" =~ ^[0-9]{3,12}$ ]] || die "submit <settings> <claim number> <check|units|smoke>: claim the job number first (the team's tools/job_alloc.py claim UI)"
  case "$what" in check|units|smoke) ;; *) die "submit: check, units or smoke" ;; esac
  [ -n "$S_MAX_JOB_MIN" ] && [ "$mins" -gt "$S_MAX_JOB_MIN" ] && die "this job would declare $mins minutes, over max_job_min $S_MAX_JOB_MIN"
  n=${claim}_ui2_$what; [ -e "$S_QUEUE/IN/$n.job.sh" ] && die "job exists: $S_QUEUE/IN/$n.job.sh"
  printf '# JOB %s -- UI2 %s %s (from its home %s)\n# QUEUE %s (declared minutes: %d)\n# WRITES_MB: 60\n# CORES: 1\n# MEM_MB: 3000\n# DRIVE: reads the settings data folders; writes one run folder under %s\nbash %q %s %q\n' \
    "$n" "$VERSION" "$what" "$HOME_DIR" "$(basename "$S_QUEUE")" "$mins" "$S_OUT" "$HOME_DIR/ui2.sh" "$what" "$SETTINGS" > "$S_QUEUE/$n.job.sh.tmp"
  mv -n "$S_QUEUE/$n.job.sh.tmp" "$S_QUEUE/IN/$n.job.sh" && echo "queued $S_QUEUE/IN/$n.job.sh"
}

CMD=${1:-}; [ $# -ge 2 ] || { sed -n 2,13p "$0"; exit 2; }
load_settings "$2"; shift 2
case "$CMD" in
  check) cmd_check ;;
  units) cmd_units ;;
  smoke) [ $# -le 1 ] || die "smoke <settings> [port]"; cmd_smoke "$@" ;;
  run) [ $# -le 1 ] || die "run <settings> [port]"; cmd_run "$@" ;;
  submit) cmd_submit "$@" ;;
  contracts) cmd_contracts ;;
  *) sed -n 2,13p "$0"; exit 2 ;;
esac
