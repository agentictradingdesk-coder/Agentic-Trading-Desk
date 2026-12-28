# DLINV_R1 (Daily_Build / daily_chain V1.0, LAYERS 31 Oct 2026): the download list of @D@ from the downloads install's current (DOWNLOADS_V1_0_2
# proven: the nightly's dlinv ported as one command, its A/B J20264728, J20264730), read once at the start; the head above (the header and the
# temp line) is daily_day_v12's, byte for byte. Read only, nothing downloaded. Writes the inventory's run folder OUT/dlinv_@D@_J@J@ (OUT of the
# install's settings), the run's receipts, the log the pulls' gates read (team/LAYERS/notes/dl_v1/JOB@J@.log, its last line 'END rc <rc>: ...'
# as v12's dlinv wrote it) and one board line.
J=@J@; D=@D@; FX=${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics; RC=$FX/team/LAYERS/receipts/q_$J; mkdir -p "$RC" || exit 6; exec > "$RC/run.log" 2>&1
HB=$FX/hb/LAYERS.txt; N=$FX/team/LAYERS/notes/dl_v1; L=$N/JOB$J.log; mkdir -p "$N" || exit 6
fin(){ echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] END rc $1: $2" >> "$L"; echo "[$(date -u +%H:%M:%SZ)] JOB $J END rc $1: $2"; echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) LAYERS JOB $J (download list $D, read only, the downloads install): rc $1: $2" | cut -c1-570 >> "$HB"; exit $1; }
T00=$(date +%s); echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] JOB $J START: the download list of $D (the downloads install)" | tee -a "$L"
DLI=$(cd ${HOME_DIR}/volat_release/Daily_Build/downloads/current 2>/dev/null && pwd -P); DLR=$(basename "${DLI:-/none}"); DLS=$DLI/settings/SETTINGS_MAC_MINI.env
[ -n "$DLI" ] && [ -f "$DLI/RELEASE_$DLR.json" ] || fin 7 "NOT RUN: INSTALL MISSING: downloads has no current release folder with its RELEASE json: LAYERS looks"
bash "$DLI/downloads.sh" check "$DLS" > "$RC/check.txt" 2>&1 || fin 7 "NOT RUN: INSTALL CHECK FAILED: downloads $DLR: $(tail -n 1 "$RC/check.txt" | cut -c1-160): LAYERS looks"
OUT=$(sed -n 's/^OUT=//p' "$DLS" | tail -n 1); [ -n "$OUT" ] && [ -d "$OUT" ] || fin 7 "NOT RUN: no OUT folder in $DLS: LAYERS looks"
echo "INSTALL downloads $DLR (RELEASE $(shasum -a 256 "$DLI/RELEASE_$DLR.json" | cut -c1-16)) at $DLI: check OK; read once from current (proven with DOWNLOADS_V1_0_2 d6c43425924bf24c)"
I=$OUT/dlinv_${D}_J$J
bash "$DLI/downloads.sh" inventory "$DLS" $D "dlinv_${D}_J$J" > "$RC/inventory.txt" 2>&1; rc=$?
tail -n 6 "$RC/inventory.txt"
fin $rc "downloads $DLR inventory rc $rc in $(( $(date +%s) - T00 )) s: $(tail -n 2 "$I/RESULT.txt" 2>/dev/null | head -n 1 | cut -c1-300); run folder $I"
