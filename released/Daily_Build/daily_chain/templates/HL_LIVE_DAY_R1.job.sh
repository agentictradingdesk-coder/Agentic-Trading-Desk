# JOB @J@_judge_LAYERS_hl_@D@
# QUEUE Q_DL (declared minutes: 30)
# WRITES_MB: 3000
# MEM_MB: 12000
# CORES: 1
# R1 (LAYERS 31 Oct; Daily_Build/daily_chain V1.0; the owner 31 Oct 00:13 Berlin: every tool runs only from the release folder): = V4 56e9fd314785213c with the sync from the hl_download install's current (HL_DOWNLOAD_V1_0: LIVE4's sync and LAYERS' downloader with the owner's HL gate, D and D+1) and the intel filer from the daily_chain install's current (its exact copy file_intel_v4 and its two templates); nothing of the dev tree runs; each current read once at the start.
# V4 (LAYERS 30 Oct; stage 1, team/LAYERS/notes/stage1_v1/PLAN_STAGE1_V1.md; the owner 30 Oct 18:08 Berlin): = V3 f1eb377e7b6d984f with the HL parts from the hl_live_day_tool install's current, read once at the start (the owner's release law, 30 Oct: services run only from current; proven with HL_LIVE_DAY_TOOL_V1_0 41bffd9752b6a64b): hl.sh check, units, then hl.sh run (0 BUILT, 4 WAIT, else STOPPED, as V3); the sync (a download) unchanged; the intel filer file_intel_v4.
# V3 (LAYERS 29 Oct; asked for by the owner): = V2 98e2f626 with the sync on the owner's HL gate HL_DOWNLOAD_GATE.txt and hl_download_v5 d9f66140 (the same gate inside, 10 MB/s cap), never the recorder's lag state.
# LAYERS (28 Oct 2026; asked for by the owner: the dashboard is never blind,
# and the day's build makes what it shows): the Hyperliquid LIVE parts (X1.HL*) of day @D@ with QUANT's hl_live_day_v1, filed by the hourly tick
# (file_hl_v1) once BUILT_@D@.ok is there, and filed again by it while the raw is not complete (rc 4). The steps of QUANT's README (Daily):
#  1. LIVE4's hl_node_sync_v1 --day @DH@ and --day @NH@ (hour 0 of the next day; rc 1 = hours still to come); not run while the recorder gate reads PAUSE.
#  0. QUANT's tool + settings pinned (3179af93 e1dcf88d; moved: rc 7, STOPPED).  2. QUANT's tests + mutants (red: no run, rc 8).  3. hl_live_day_v1 run --day @D@ (0 BUILT/EXISTS, 4 WAIT, else STOPPED: notes/hl/STOPPED_@D@.txt, QUANT).
#  4. unless WAIT: the intel filer file_intel_v3 (pinned) at once: intel, or its --rebuild when the intel went without HL (V2; V1 = 97576476 + this line).
# Writes: raw on SEAGATE8 (LIVE4's tool), columns on SEAGATE8 + the live store volat_store/live_hl (QUANT's tool), team/LAYERS/notes/hl, receipts/q_@J@.
set -u
J=@J@; D=@D@; FX=${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics; RC=$FX/team/LAYERS/receipts/q_$J; mkdir -p "$RC" || exit 6; exec > "$RC/run.log" 2>&1
HB=$FX/hb/LAYERS.txt; NO=$FX/team/LAYERS/notes/hl; mkdir -p $NO || exit 6
PF=/Library/Frameworks/Python.framework/Versions/3.11/bin/python3
HH=$(cd ${HOME_DIR}/volat_release/Metric_Production/hl_live_day_tool/current 2>/dev/null && pwd -P); HHR=$(basename "${HH:-/none}"); HHS=$HH/settings/SETTINGS_MAC_MINI.env   # V4: the install's current, read once (TOOLS_V1.tsv)
DC=$(cd ${HOME_DIR}/volat_release/Daily_Build/daily_chain/current 2>/dev/null && pwd -P); FI=$DC/tree/team/LAYERS/tools/daily_chain_v1/file_intel_v4.py; FIPIN=2a8cd813a5284af1; IT=$DC/tree/team/LAYERS/jobs/daily_go_v6
HD=$(cd ${HOME_DIR}/volat_release/Daily_Build/hl_download/current 2>/dev/null && pwd -P); HDR=$(basename "${HD:-/none}"); HDS=$HD/settings/SETTINGS_MAC_MINI.env
export PATH=/opt/homebrew/bin:/usr/bin:/bin:$PATH; export PYTHONDONTWRITEBYTECODE=1; export TMPDIR=${HOME_DIR}/volat_store/tmp_quant; mkdir -p $TMPDIR
T0=$(date +%s); echo "[$(date -u +%H:%M:%SZ)] JOB $J START: HL live of $D"
fin(){ echo "J$J rc $1 $(date -u +%FT%TZ) $2" >> $NO/RESULT_$D.tsv; echo "[$(date -u +%H:%M:%SZ)] JOB $J END rc $1 ($2)"; exit $1; }
test -f $FX/team/LAYERS/notes/built/BUILT_$D.ok || fin 9 "no BUILT_$D.ok"
for f in $HD/RELEASE_$HDR.json $HDS $HH/RELEASE_$HHR.json $HHS $FI $IT/INTEL_DAY_V2.job.sh $IT/INTEL_REBUILD_V2.job.sh; do echo "SHA $(shasum -a 256 $f | cut -c1-16) $f"; done
HP=$(shasum -a 256 $HH/RELEASE_$HHR.json 2>/dev/null | cut -c1-16)   # V4: the release current points to, by its RELEASE json
if [ -z "$HH" ] || [ -z "$HP" ]; then rc=7; W="NOT RUN: INSTALL MISSING: hl_live_day_tool has no current release folder with its RELEASE json (${HH:-no current}): LAYERS looks"
elif ! bash $HH/hl.sh check $HHS > $RC/check.txt 2>&1; then rc=7; W="NOT RUN: INSTALL CHECK FAILED: hl_live_day_tool $HHR: $(tail -1 $RC/check.txt | cut -c1-160): LAYERS looks"
else
echo "INSTALL hl_live_day_tool $HHR (RELEASE $HP) at $HH: check OK; read once from current (proven with HL_LIVE_DAY_TOOL_V1_0 41bffd9752b6a64b)"
if [ -z "$HD" ] || ! bash $HD/hl_download.sh check $HDS > $RC/hd_check.txt 2>&1; then echo "SYNC NOT RUN: the hl_download install ${HD:-none} (current): $(tail -1 $RC/hd_check.txt 2>/dev/null | cut -c1-160) (the raw already there is used)"
else echo "INSTALL hl_download $HDR (RELEASE $(shasum -a 256 $HD/RELEASE_$HDR.json | cut -c1-16)) at $HD: check OK"; s0=$(date +%s); bash $HD/hl_download.sh run $HDS @D@ > $RC/sync.txt 2>&1; echo "SYNC (@DH@ and @NH@) rc $? in $(( $(date +%s)-s0 )) s: $(grep -h -E '^(SYNC|RUN)' $RC/sync.txt | tr '\n' ' ' | cut -c1-400)"; fi
cd $RC || fin 6 "cd $RC"
bash $HH/hl.sh units $HHS > $RC/units.txt 2>&1; t=$?
echo "UNITS rc $t: $(tail -1 $RC/units.txt | cut -c1-240)"
if [ $t -ne 0 ]; then rc=8; W="NOT RUN: the hl install's units red ($(tail -1 $RC/units.txt | cut -c1-160))"
else s0=$(date +%s); bash $HH/hl.sh run $HHS $D > $RC/live.out 2>&1; rc=$?; W="hl.sh run ($HHR) rc $rc in $(( $(date +%s)-s0 )) s: $(tail -1 $RC/live.out | cut -c1-200)"; tail -5 $RC/live.out; fi
fi
echo "$W"
case $rc in 0) V=BUILT;; 4) V="WAIT (raw not complete; the tick files it again)";; *) V=STOPPED; [ -f $NO/STOPPED_$D.txt ] || echo "J$J rc $rc $(date -u +%FT%TZ) $W" > $NO/STOPPED_$D.txt;; esac
[ $rc = 4 ] || echo "$(date -u +%FT%TZ) LAYERS DAILY HL J$J ($D): $V; $W; $(( $(date +%s)-T0 )) s in all$([ $rc = 0 ] || echo "; FOR QUANT: see team/LAYERS/receipts/q_$J (intel goes without HL)")" >> $HB
if [ $rc != 4 ]; then if [ "$(shasum -a 256 $FI | cut -c1-16)" = $FIPIN ]; then echo "INTEL FILER: $($PF -B $FI --day $D --tpl $IT/INTEL_DAY_V2.job.sh --rtpl $IT/INTEL_REBUILD_V2.job.sh 2>&1 | tail -1 | cut -c1-300)"; else echo "INTEL FILER NOT RUN: $FI moved (the tick files intel)"; fi; fi
fin $rc "$V"
