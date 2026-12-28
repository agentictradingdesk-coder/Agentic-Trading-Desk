#!/bin/bash
# hl_download.sh (Daily_Build / hl_download V1.0, LAYERS 31 Oct 2026): THE DAY'S HYPERLIQUID NODE FILES. LIVE4's hl_node_sync_v1 runs
# LAYERS' downloader hl_download_v5 for day D and for D+1, as the nightly's HL step does, from s3://hl-mainnet-node-data (requester pays:
# the owner's AWS user; this tool reads no keys) into the archive DEST, at 10 MB/s (LIVE4's aws_s3_capped.cfg), only while the owner's HL
# gate STOPS/HL_DOWNLOAD_GATE.txt reads RUN. Writes the downloaders' own files: DEST/<folder>/<D>/<H>.lz4, DEST/MANIFEST_<D>.tsv and
# DEST/DOWNLOAD_LOG.txt; and a run folder in OUT. Runs only from this home: every script it calls is a copy inside it (tree/); this
# machine's paths come from one settings file. Stage 2 of the nightly's switch to the installs (team/LAYERS/notes/stage2_v1/PLAN_STAGE2_V1.md);
# a rule of the owner: every tool runs from the release folder alone.
#   bash hl_download.sh check <settings>       settings, the python, zsh, aws, the archive drive, the gate, OUT, fingerprints, path scan
#   bash hl_download.sh units <settings>       the home kit's tests, LIVE4's sync tests, this entry's own tests (no network), from this home
#   bash hl_download.sh run   <settings> <D>   sync D and D+1 into DEST (YYYYMMDD; the nightly's HL step); run folder OUT/hl_download_<D>_<stamp>_<pid>
# Exit: 0 both days synced, every hour there (or skipped by the sync's own guard); 1 hours missing after the sync (D+1's later hours:
#       normal before D+1 ends); 5 NOT RUN: the gate does not read RUN; 3 a step or a check failed; 2 refused before any output.
set -uo pipefail
HOME_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
VERSION=V1.0; TOOL=hl_download
TR=$HOME_DIR/tree; SY=$TR/team/LIVE4/tools/hl_node_sync; DL=$TR/team/LAYERS/tools/hl_sync_v1/hl_download_v5.sh; CFG=$SY/aws_s3_capped.cfg
KEYS=" PYTHON DEST STOPS OUT FORBID QUIET "
LIVE4_TESTS="test_missing_hours_named test_run_calls_script_once_and_flags_gap test_complete_day_ok_and_manifest_deterministic test_skip_until_backfill_done test_v8_log_counts_only_with_both_parts test_absent_drive_refused"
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
iso_on(){   # every Python process logs each file it opens under FORBID outside this home and its named data (bin/isolation/sitecustomize.py)
  ISOLOG=$1; : > "$ISOLOG"
  if [ -n "$S_FORBID" ]; then
    export PYTHONPATH="$HOME_DIR/bin/isolation" CTXG_ISOLATE=1 CTXG_FORBID="$S_FORBID" CTXG_ISOLATION_LOG="$ISOLOG"
    export CTXG_ALLOW="$HOME_DIR:$SETTINGS:$S_DEST:$S_STOPS:$S_OUT"   # the owner's gate folder may sit under the dev tree: data, not code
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
ledger(){ printf '%s\t%s\t%s\t%s\t%s\n' "$(date -u +%FT%TZ)" "$CMD" "$1" "$O" "$2" >> "$S_OUT/HL_DOWNLOAD_LEDGER_V1.tsv"; }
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
  trap 'rc=$?; case $rc in 0) ledger RESULT "$(tail -n 1 "$O/RESULT.txt" 2>/dev/null)" ;; 1) ledger GAP "$(tail -n 1 "$O/RESULT.txt" 2>/dev/null)" ;; 5) ledger NOT_RUN "$(tail -n 1 "$O/RESULT.txt" 2>/dev/null)" ;; *) ledger FAILED "exit $rc" ;; esac' EXIT
  { echo "$TOOL $VERSION | command $CMD | utc $(date -u +%FT%TZ) | home $HOME_DIR"
    echo "settings $SETTINGS $(s16 "$SETTINGS") | VENDOR.tsv $(s16 "$HOME_DIR/VENDOR.tsv") | hl_download.sh $(s16 "$HOME_DIR/hl_download.sh") | hl_node_sync_v1 $(s16 "$SY/hl_node_sync_v1.py") | hl_download_v5 $(s16 "$DL") | cfg $(s16 "$CFG")"
    echo "python $PY | $("$PY" -c 'import sys; print(sys.version.split()[0])' 2>&1)"; } > "$O/INPUTS.txt"
}
gate(){ head -n 1 "$S_STOPS/HL_DOWNLOAD_GATE.txt" 2>/dev/null; }
aws_path(){ PATH=/opt/homebrew/bin:/usr/bin:/bin:$PATH command -v aws; }   # the downloader's own PATH line (launchd lacks Homebrew's aws)

cmd_check(){
  need PYTHON DEST STOPS OUT; local bad=0
  [ -x "$PY" ] && echo "PYTHON $("$PY" -c 'import sys; print(sys.version.split()[0])' 2>&1)" || { echo "PYTHON NOT USABLE: $PY"; bad=1; }
  [ -x /bin/zsh ] && echo "ZSH ok /bin/zsh" || { echo "ZSH MISSING /bin/zsh"; bad=1; }
  aws_path > /dev/null && echo "AWS ok $(aws_path)" || { echo "AWS MISSING (not on /opt/homebrew/bin:/usr/bin:/bin nor the PATH)"; bad=1; }
  [ -d "$(dirname "$S_DEST")" ] && echo "DEST drive ok $(dirname "$S_DEST") (DEST $S_DEST)" || { echo "DEST DRIVE MISSING $(dirname "$S_DEST")"; bad=1; }
  [ -f "$S_STOPS/HL_DOWNLOAD_GATE.txt" ] && echo "GATE ok $S_STOPS/HL_DOWNLOAD_GATE.txt reads $(gate)" || { echo "GATE MISSING $S_STOPS/HL_DOWNLOAD_GATE.txt"; bad=1; }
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
  O=$S_OUT/hl_download_units_$(stamp)_$$
  start_run "$O"; u=$O/units; mkdir -p "$u"
  say "UNITS $TOOL $VERSION from $HOME_DIR"
  "$PY" -B "$HOME_DIR/bin/home_v1.py" check > "$u/home.log" 2>&1; r=$?; say "home fingerprints rc $r | $(tail -n 1 "$u/home.log")"; [ $r = 0 ] || rc=3
  "$PY" -B "$HOME_DIR/bin/path_scan_v1.py" > "$u/paths.log" 2>&1; r=$?; say "machine-path scan rc $r | $(tail -n 1 "$u/paths.log")"; [ $r = 0 ] || rc=3
  "$PY" -B "$HOME_DIR/tests/test_home_kit_v1.py" "$u/t_kit" > "$u/t_kit.log" 2>&1; r=$?; say "home kit tests rc $r | $(tail -n 1 "$u/t_kit.log")"; [ $r = 0 ] || rc=3
  local t=""; for x in $LIVE4_TESTS; do t="$t test_hl_node_sync_v1.Sync.$x"; done
  ( cd "$SY/tests" && TMPDIR="$u" "$PY" -B -m unittest $t ) > "$u/t_sync.log" 2>&1; r=$?; say "LIVE4's sync tests (6 of its 8; its two edition-history tests need v2-v4, which this home does not carry) rc $r | $(tail -n 1 "$u/t_sync.log")"; [ $r = 0 ] || rc=3
  "$PY" -B "$HOME_DIR/tests/test_hl_download_tool_v1.py" "$u/t_tool" > "$u/t_tool.log" 2>&1; r=$?; say "hl_download tool tests rc $r | $(tail -n 1 "$u/t_tool.log")"; [ $r = 0 ] || rc=3
  iso_result | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || rc=3
  say "UNITS $([ $rc = 0 ] && echo PASS || echo FAIL) | $O"
  return $rc
}

cmd_run(){   # run <D>
  local D=$1 d dd r s0 rr=0 gap=0 g
  [[ "$D" =~ ^20[0-9]{6}$ ]] || die "D $D: YYYYMMDD"
  need PYTHON DEST STOPS OUT
  [ -x "$PY" ] || die "PYTHON is not executable: $PY"
  O=$S_OUT/hl_download_${D}_$(stamp)_$$
  start_run "$O"
  g=$(gate)
  echo "day $D | dest $S_DEST | gate $S_STOPS/HL_DOWNLOAD_GATE.txt reads '$g'" >> "$O/INPUTS.txt"
  if [ "$g" != RUN ]; then say "SYNC NOT RUN: $S_STOPS/HL_DOWNLOAD_GATE.txt reads '$g', not RUN (the owner's HL gate; the raw already there is used)"; return 5; fi
  export HL_DEST="$S_DEST" HL_STOPS="$S_STOPS" HL_AWS_CONFIG="$CFG"
  for dd in "$D" "$("$PY" -c "import datetime,sys; print((datetime.datetime.strptime(sys.argv[1],'%Y%m%d')+datetime.timedelta(days=1)).strftime('%Y%m%d'))" "$D")"; do
    d=${dd:0:4}-${dd:4:2}-${dd:6:2}; s0=$(date +%s)
    "$PY" -B "$SY/hl_node_sync_v1.py" --day "$d" --dest "$S_DEST" --script "$DL" > "$O/sync_$dd.log" 2>&1; r=$?
    say "SYNC $d rc $r in $(( $(date +%s)-s0 )) s: $(tail -n 1 "$O/sync_$dd.log" | cut -c1-240)"
    case $r in 0) ;; 1) gap=1 ;; *) rr=3 ;; esac
  done
  iso_result | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || rr=3
  if [ $rr != 0 ]; then say "RUN $D FAILED | $O"; return 3; fi
  if [ $gap = 1 ]; then say "RUN $D GAP (hours missing after the sync) | $O"; return 1; fi
  say "RUN $D OK | $O"; return 0
}

CMD=${1:-}; [ $# -ge 2 ] || { sed -n 2,16p "$0"; exit 2; }
load_settings "$2"; shift 2
case "$CMD" in
  check) cmd_check ;;
  units) cmd_units ;;
  run) [ $# = 1 ] || die "run <settings> <D>"; cmd_run "$1" ;;
  *) sed -n 2,16p "$0"; exit 2 ;;
esac
