#!/bin/bash
# daily_chain.sh (Daily_Build / daily_chain V1.0, LAYERS 31 Oct 2026): THE NIGHTLY BUILD'S OWN MACHINERY, run only from this home (the owner
# 31 Oct 00:13 Berlin: "make all the tools run 100% from the release folder"; PLAN_RELEASE_ALL_V1 section 3): the hourly tick (the week's
# rosters, the go, the marker, the HL and intel steps, the 12 UTC alarm), the supervisor of day D and its job maker. Every script it runs is
# a copy inside it (tree/, exact: every pin between the copies holds) or this home's own (code/, templates/, bin/); the steps call their
# tools' installs, each read once from its current (Daily_Build roster, hl_download, downloads, feed_day; Metric_Production: the producers).
# The data stay where they were (the notes, receipts, the board, the runner, the stores; small files move later): the settings name them.
# The Seller fallback is retired (the owner 31 Oct, asked by LAYERS): a day the recorder has not sealed by D+1 06:00Z waits for it.
#   bash daily_chain.sh check     <settings>            settings, the python, the installs (TOOLS_R1.tsv), the data, fingerprints, path scan
#   bash daily_chain.sh units     <settings> [<D>]      every copy's tests and this home's, the shim and the isolation hook on
#   bash daily_chain.sh tick      <settings>            what the LaunchAgent runs at :12 every hour
#   bash daily_chain.sh supervise <settings> <D> <J>    what the BUILD_DAY_R1 job runs: units, installs, the 24 seals, build_day_r1
#   bash daily_chain.sh dry       <settings> <D>        the day's job texts from this home (nothing claimed, nothing filed), each checked
# Exit: 0 done; 3 a check failed; 4 units red; 7 a pin or an install missing; 2 refused before any output.
set -uo pipefail
HOME_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
VERSION=V1.0; TOOL=daily_chain; TREE=$HOME_DIR/tree; CODE=$HOME_DIR/code; TPLD=$HOME_DIR/templates; REL=$(basename "$HOME_DIR")
T_L=$TREE/team/LAYERS; DCT=$T_L/tools/daily_chain_v1; S1=$T_L/scripts/build_day_v1; S2=$T_L/scripts/build_day_v2; S3=$T_L/scripts/build_day_v3
H10=$T_L/scripts/daily_v10; H11=$T_L/scripts/daily_v11; H12=$T_L/scripts/daily_v12; H6=$T_L/scripts/daily_v6; IV=$T_L/scripts/installs_v1
WP=$T_L/scripts/daily_v1/wait_path_v1.py; FR=$T_L/scripts/roster_v4/file_roster_week_v2.py; G=$S3/file_build_day_v4.py
BM=$DCT/built_marker_v2.py; FH=$DCT/file_hl_v4.py; FI=$DCT/file_intel_v4.py; IT=$T_L/jobs/daily_go_v6; RT=$T_L/jobs/roster_v4/ROSTER_WEEK_V4.job.sh
BDT=$TPLD/BUILD_DAY_R1.job.sh; BDPIN=edf53ada132e6d9a; HLT=$TPLD/HL_LIVE_DAY_R1.job.sh; HLPIN=802300f003380b6a; TOOLS=$HOME_DIR/TOOLS_R1.tsv
KEYS=" PYTHON FX_DATA RUNNER FEED OUT TMP FORBID ALLOW_DATA "
die(){ echo "REFUSED: $*" >&2; exit 2; }
s16(){ shasum -a 256 "$1" 2>/dev/null | cut -c1-16 || sha256sum "$1" | cut -c1-16; }
stamp(){ date -u +%Y%m%dT%H%M%SZ; }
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
  PY=$S_PYTHON; FX=$S_FX_DATA; HB=$S_FX_DATA/hb/LAYERS.txt
}
need(){ local k v; for k in "$@"; do v=S_$k; [ -n "${!v}" ] || die "settings: $k is empty"; done; }
env_on(){   # the shim (dev paths of the copies read from tree/) and the isolation hook (every open under FORBID logged) in every Python process
  ISOLOG=$1; : > "$ISOLOG"
  unset PYTHONHOME PYTHONSTARTUP
  export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$HOME_DIR/bin/dcsite:$HOME_DIR/bin/isolation" DC_TREE="$TREE" DC_SHIM="$HOME_DIR/bin/dc_shim_v1.py"
  export TMPDIR="$S_TMP"
  if [ -n "$S_FORBID" ]; then export CTXG_ISOLATE=1 CTXG_FORBID="$S_FORBID" CTXG_ISOLATION_LOG="$ISOLOG" CTXG_ALLOW="$HOME_DIR:$SETTINGS:$S_ALLOW_DATA"; fi
}
iso_result(){
  if [ -z "$S_FORBID" ]; then echo "ISOLATION NOT CHECKED (FORBID is empty in the settings)"; return 0; fi
  if [ -s "$ISOLOG" ]; then echo "ISOLATION FAILED: $(cut -f4 "$ISOLOG" | sort -u | wc -l | tr -d ' ') files opened under FORBID outside this home and its named data, first: $(cut -f4 "$ISOLOG" | sort -u | head -n 5 | tr '\n' ' ')"; return 3; fi
  echo "ISOLATION OK: no Python step opened a file under FORBID outside this home and its named data"; return 0
}
pins(){   # every file the tick and the supervisor run, by its sha16 (the tree's copies are VENDOR.tsv's; these are the ones named here)
  local bad=0 f w
  while read -r f w; do [ "$(s16 "$f")" = "$w" ] || { echo "PIN $f is $(s16 "$f") not $w"; bad=1; }; done <<PINS
$G b484098d87688692
$FR 22bc23b309bfdb7e
$BM 7c15eeb875e01fd6
$FH 4e42241332447b03
$FI 2a8cd813a5284af1
$RT 728cbcd0e4916b59
$IT/INTEL_DAY_V2.job.sh 91b7b37be7ac052c
$IT/INTEL_REBUILD_V2.job.sh 1c1ce3993a8476bb
$BDT $BDPIN
$HLT $HLPIN
$WP ff08c7dfab07a2a6
PINS
  return $bad
}

cmd_check(){
  need PYTHON FX_DATA RUNNER FEED OUT TMP; local bad=0 d
  [ -x "$PY" ] && echo "PYTHON $("$PY" -c 'import sys; print(sys.version.split()[0])' 2>&1)" || { echo "PYTHON NOT USABLE: $PY"; bad=1; }
  for d in "$S_FX_DATA/team/LAYERS/notes" "$S_FX_DATA/team/LAYERS/receipts" "$S_RUNNER" "$S_FEED"; do [ -d "$d" ] && echo "DATA ok $d" || { echo "DATA MISSING $d"; bad=1; }; done
  [ -f "$HB" ] && echo "BOARD ok $HB" || { echo "BOARD MISSING $HB"; bad=1; }
  mkdir -p "$S_OUT" "$S_TMP" 2>/dev/null && [ -w "$S_OUT" ] && echo "OUT ok $S_OUT" || { echo "OUT NOT WRITABLE $S_OUT"; bad=1; }
  case "$S_OUT/" in "$HOME_DIR"/*) echo "OUT INSIDE THIS HOME: refused"; bad=1 ;; esac
  pins || bad=1
  unset PYTHONPATH
  "$PY" -B "$IV/installs_v1.py" --check --tools "$TOOLS" | tail -n 1 || bad=1
  "$PY" -B "$HOME_DIR/bin/home_v1.py" check | tail -n 2 || bad=1
  "$PY" -B "$HOME_DIR/bin/path_scan_v1.py" | tail -n 1 || bad=1
  [ $bad = 0 ] && echo "CHECK OK" || { echo "CHECK FAILED"; return 3; }
}

run_units(){   # $1 = the units folder, $2 = D; every copy's tests the dev supervisor job runs, then this home's
  local u=$1 D=$2 rc=0 r
  one(){ local name=$1; shift; ( cd "$u" && "$@" ) > "$u/$name.txt" 2>&1; r=$?; echo "$name rc $r | $(tail -n 1 "$u/$name.txt" | cut -c1-160)"; [ $r = 0 ] || rc=4; }   # from the units folder: a test's relative names land there, never in the runner's cwd
  one kit "$PY" -B "$HOME_DIR/tests/test_home_kit_v1.py" "$u/t_kit"
  one bd1 env BD1_DAY=$D "$PY" -B "$S1/test_build_day_v1.py"
  one bd2 env BD2_DAY=$D "$PY" -B "$S2/test_build_day_v2.py"
  one us env TMPDIR="$u" "$PY" -B "$H6/unstick_v2.py" --selftest
  one dd10 "$PY" -B "$H10/test_daily_day_v10.py"
  one dd11 "$PY" -B "$H11/test_daily_day_v11.py" "$D"
  one dd12 "$PY" -B "$H12/test_daily_day_v12.py" "$D"
  one bd3 env BD3_DAY=$D "$PY" -B "$S3/test_build_day_v3.py"
  one bm2 "$PY" -B "$BM" --selftest
  one iv1 "$PY" -B "$IV/installs_v1.py" --selftest
  one fbd4 "$PY" -B "$G" --selftest
  one fhl4 "$PY" -B "$FH" --selftest
  one fin4 "$PY" -B "$FI" --selftest
  one frw2 "$PY" -B "$FR" --selftest
  one wp1 "$PY" -B "$T_L/scripts/daily_v1/test_wait_path_v1.py"
  one r1 "$PY" -B "$HOME_DIR/tests/test_daily_chain_r1.py" "$u/t_r1" "$D"
  return $rc
}

cmd_units(){
  need PYTHON FX_DATA OUT TMP
  local D=${1:-$(date -u -v-1d +%Y%m%d 2>/dev/null || date -u -d yesterday +%Y%m%d)} O rc
  O=$S_OUT/units_$(stamp)_$$; mkdir -p "$O" || die "cannot make $O"
  echo "UNITS $TOOL $VERSION ($REL) from $HOME_DIR, day $D"
  env_on "$O/ISOLATION.log"
  run_units "$O" "$D" | tee "$O/RESULT.txt"; rc=${PIPESTATUS[0]}
  iso_result | tee -a "$O/RESULT.txt"; [ "${PIPESTATUS[0]}" = 0 ] || rc=3
  echo "UNITS $([ $rc = 0 ] && echo PASS || echo FAIL) | $O" | tee -a "$O/RESULT.txt"
  return $rc
}

cmd_tick(){   # = daily_chain_tick_v14.sh (the dev chain's) with every script this home's copy and the go's template BUILD_DAY_R1
  need PYTHON FX_DATA OUT TMP
  local Y H LOG IL
  Y=$(/bin/date -u -v-1d +%Y%m%d); H=$(/bin/date -u +%H)
  LOG=$S_FX_DATA/team/LAYERS/notes/daily_chain/tick_$(date -u +%Y%m%d).log; mkdir -p "$(dirname "$LOG")" 2>/dev/null || LOG=/dev/null
  pins > /dev/null || { echo "$(date -u +%FT%TZ) STOP release $REL: $(pins | head -n 1)" >> "$LOG"; exit 7; }
  mkdir -p "$S_OUT/tick" && IL=$S_OUT/tick/ISO_$(stamp).log
  env_on "$IL"
  echo "$(date -u +%FT%TZ) release $REL roster: $(nice -n 10 "$PY" -B "$FR" --tpl "$RT" 2>&1 | tail -1 | cut -c1-300)" >> "$LOG"
  echo "$(date -u +%FT%TZ) release $REL go: $(nice -n 10 "$PY" -B "$G" --tpl "$BDT" --tpin $BDPIN --g5 "$CODE/g5_retired" 2>&1 | tail -2 | tr '\n' ' ')" >> "$LOG"
  echo "$(date -u +%FT%TZ) release $REL marker $Y: $(nice -n 10 "$PY" -B "$BM" "$Y" 2>&1 | tail -1 | cut -c1-300)" >> "$LOG"
  echo "$(date -u +%FT%TZ) release $REL hl $Y: $(nice -n 10 "$PY" -B "$FH" --tpl "$HLT" --tpin $HLPIN 2>&1 | tail -1 | cut -c1-300)" >> "$LOG"
  echo "$(date -u +%FT%TZ) release $REL intel $Y: $(nice -n 10 "$PY" -B "$FI" --tpl "$IT/INTEL_DAY_V2.job.sh" --rtpl "$IT/INTEL_REBUILD_V2.job.sh" 2>&1 | tail -1 | cut -c1-300)" >> "$LOG"
  [ "$H" = 12 ] && echo "$(date -u +%FT%TZ) release $REL alarm $Y: $(nice -n 10 "$PY" -B "$BM" "$Y" --alarm 2>&1 | tail -1 | cut -c1-300)" >> "$LOG"
  echo "$(date -u +%FT%TZ) release $REL $(iso_result)" >> "$LOG"
  exit 0
}

cmd_supervise(){   # = BUILD_DAY_V4's body from this home
  local D=$1 J=$2 RC u SW h rc
  [[ "$D" =~ ^20[0-9]{6}$ ]] && [[ "$J" =~ ^[0-9]+$ ]] || die "supervise <settings> <D> <J>"
  need PYTHON FX_DATA RUNNER FEED OUT TMP
  RC=$S_FX_DATA/team/LAYERS/receipts/q_$J; mkdir -p "$RC" || exit 6; exec >> "$RC/run.log" 2>&1
  stop(){ echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) LAYERS BUILD DAY R1 J$J ($D): STOP, $1" | cut -c1-570 >> "$HB"; echo "STOP $1"; exit $2; }
  mkdir -p "$S_TMP" || exit 6
  echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] JOB $J START: the supervisor (build_day_r1, daily_chain $REL RELEASE $(s16 "$HOME_DIR/RELEASE_$REL.json")) of $D"
  pins > "$RC/pins.txt" || stop "a pin of this release moved: $(head -n 1 "$RC/pins.txt")" 7
  unset PYTHONPATH; "$PY" -B "$HOME_DIR/bin/home_v1.py" check > "$RC/home_check.txt" 2>&1 || stop "the release's fingerprints: $(tail -n 1 "$RC/home_check.txt")" 7
  u=$RC/units; mkdir -p "$u"; env_on "$RC/ISOLATION_units.log"
  run_units "$u" "$D" > "$RC/units.txt" 2>&1 || stop "units: $(grep -v 'rc 0 |' "$RC/units.txt" | head -n 2 | tr '\n' ' ' | cut -c1-300)" 4
  unset PYTHONPATH
  "$PY" -B "$IV/installs_v1.py" --check --tools "$TOOLS" > "$RC/installs.txt" 2>&1 || stop "the installs: $(grep -h 'INSTALL PROBLEM' "$RC/installs.txt" | head -2 | tr '\n' ' ')$(tail -1 "$RC/installs.txt")" 4
  echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] UNITS PASS ($(wc -l < "$RC/units.txt" | tr -d ' ') sets); $(tail -1 "$RC/installs.txt" | cut -c1-300)"
  grep -q '^NOTE ' "$RC/installs.txt" && echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) LAYERS BUILD DAY R1 J$J ($D): FOR LAYERS: $(grep -h '^NOTE ' "$RC/installs.txt" | tr '\n' ' ' | cut -c1-400)(followed: the owner's release law, services run only from current)" >> "$HB"
  SW=""; for h in 00 01 02 03 04 05 06 07 08 09 10 11 12 13 14 15 16 17 18 19 20 21 22 23; do SW="$SW file:$S_FEED/sealed/day=$D/SEALED_$D$h.ok"; done
  "$PY" -B "$WP" 420 $SW > "$RC/seal_wait.txt" 2>&1 || stop "the feed has not sealed the 24 hours of $D after 420 s ($(tail -1 "$RC/seal_wait.txt" | cut -c1-160)); not started, the next tick decides again" 3
  echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] SEALS of $D: $(tail -1 "$RC/seal_wait.txt" | cut -c1-120)"
  env_on "$RC/ISOLATION.log"
  ( cd "$CODE" && "$PY" -B build_day_r1.py "$D" ); rc=$?
  echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] $(iso_result)"
  echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] JOB $J END rc $rc"; exit $rc
}

cmd_dry(){
  local D=$1 O rc
  [[ "$D" =~ ^20[0-9]{6}$ ]] || die "dry <settings> <D>"
  need PYTHON FX_DATA RUNNER OUT TMP
  O=$S_OUT/dry_${D}_$(stamp)_$$; mkdir -p "$O" || die "cannot make $O"
  env_on "$O/ISOLATION.log"
  # stricter than a night: a dry run writes no day text, so the day texts' folder (it holds the dev templates too) is not allowed here
  [ -n "${CTXG_ALLOW:-}" ] && export CTXG_ALLOW=$(echo "$CTXG_ALLOW" | tr ':' '\n' | grep -v '/team/LAYERS/jobs/daily_v1$' | paste -s -d: -)
  ( cd "$CODE" && "$PY" -B daily_day_r1.py "$D" "$O/texts" ) > "$O/dry.txt" 2>&1; rc=$?
  cat "$O/dry.txt"; iso_result | tee -a "$O/dry.txt"; [ "${PIPESTATUS[0]}" = 0 ] || rc=3
  echo "DRY $D $([ $rc = 0 ] && echo OK || echo FAILED) | $O"; return $rc
}

CMD=${1:-}; [ $# -ge 2 ] || { sed -n 2,16p "$0"; exit 2; }
load_settings "$2"; shift 2
case "$CMD" in
  check) cmd_check ;;
  units) [ $# -le 1 ] || die "units <settings> [<D>]"; cmd_units "$@" ;;
  tick) cmd_tick ;;
  supervise) [ $# = 2 ] || die "supervise <settings> <D> <J>"; cmd_supervise "$1" "$2" ;;
  dry) [ $# = 1 ] || die "dry <settings> <D>"; cmd_dry "$1" ;;
  *) sed -n 2,16p "$0"; exit 2 ;;
esac
