# PULL_F_R1 (Daily_Build / daily_chain V1.0, LAYERS 31 Oct 2026): the trades fill's files + DVOL of @D@ that the download list J@JDL@ named, from the downloads
# install's current (DOWNLOADS_V1_0_2 proven: the nightly's step ported as one command, its A/B J20264728, J20264730), read once at the start;
# the head above (the header and the wait for the list's 'END rc 0') is daily_day_v12's, byte for byte. Writes what v12's pull_f wrote (F_OUT and DVOL_ROOT of the install's settings), the run folder OUT/pull_f_@D@_J@J@, the run's receipts and one board line; the feed gate, the transfer cap and
# the exit codes are the install's (downloads.sh: 0 done, 3 a transfer or a drive, 4 the gate, 5 the floor; 7 here: the install).
J=@J@; D=@D@; JI=@JDL@; FX=${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics; RC=$FX/team/LAYERS/receipts/q_$J; mkdir -p "$RC" || exit 6; exec > "$RC/run.log" 2>&1
HB=$FX/hb/LAYERS.txt; N=$FX/team/LAYERS/notes/dl_v1
fin(){ echo "[$(date -u +%H:%M:%SZ)] JOB $J END rc $1: $2"; echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) LAYERS JOB $J (the trades fill's files + DVOL $D, the downloads install): rc $1: $2" | cut -c1-570 >> "$HB"; exit $1; }
T00=$(date +%s); echo "[$(date -u +%H:%M:%SZ)] JOB $J START: pull_f of $D from the download list J$JI (the downloads install)"
DLI=$(cd ${HOME_DIR}/volat_release/Daily_Build/downloads/current 2>/dev/null && pwd -P); DLR=$(basename "${DLI:-/none}"); DLS=$DLI/settings/SETTINGS_MAC_MINI.env
[ -n "$DLI" ] && [ -f "$DLI/RELEASE_$DLR.json" ] || fin 7 "NOT RUN: INSTALL MISSING: downloads has no current release folder with its RELEASE json: LAYERS looks"
grep -q 'END rc 0' "$N/JOB$JI.log" 2>/dev/null || fin 4 "NOT RUN: the download list J$JI has not ended rc 0 ($N/JOB$JI.log): nothing pulled"
bash "$DLI/downloads.sh" check "$DLS" > "$RC/check.txt" 2>&1 || fin 7 "NOT RUN: INSTALL CHECK FAILED: downloads $DLR: $(tail -n 1 "$RC/check.txt" | cut -c1-160): LAYERS looks"
OUT=$(sed -n 's/^OUT=//p' "$DLS" | tail -n 1); [ -n "$OUT" ] && [ -d "$OUT" ] || fin 7 "NOT RUN: no OUT folder in $DLS: LAYERS looks"
I=$OUT/dlinv_${D}_J$JI
[ "$(tail -n 1 "$I/RESULT.txt" 2>/dev/null)" = "RUN $D OK" ] || fin 4 "NOT RUN: the list's run folder $I does not end 'RUN $D OK': nothing pulled"
echo "INSTALL downloads $DLR (RELEASE $(shasum -a 256 "$DLI/RELEASE_$DLR.json" | cut -c1-16)) at $DLI: check OK; read once from current (proven with DOWNLOADS_V1_0_2 d6c43425924bf24c)"
P=$OUT/pull_f_${D}_J$J
bash "$DLI/downloads.sh" pull_f "$DLS" $D "$I" "$P" > "$RC/pull_f.txt" 2>&1; rc=$?
tail -n 6 "$RC/pull_f.txt"
fin $rc "downloads $DLR pull_f rc $rc in $(( $(date +%s) - T00 )) s: $(tail -n 1 "$P/RESULT.txt" 2>/dev/null | cut -c1-300)"
