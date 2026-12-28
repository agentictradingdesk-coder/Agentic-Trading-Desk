# FEEDDAY_R1 (Daily_Build / daily_chain V1.0, LAYERS 31 Oct 2026): the feed day of @D@ from the feed_day install's current (FEED_DAY_V1_0 proven:
# the nightly's FEEDDAY_V3 e52baf4f ported as one command, its A/B J20264718), read once at the start; the head above (the header, the temp
# line and the wait for the 24th sealed hour) is daily_day_v12's, byte for byte. Writes what FEEDDAY_V3 wrote (the feed union FU), the run's
# receipts and one board line.
J=@J@; D=@D@; FX=${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics; RC=$FX/team/LAYERS/receipts/q_$J; mkdir -p "$RC" || exit 6; exec > "$RC/run.log" 2>&1
HB=$FX/hb/LAYERS.txt
fin(){ echo "[$(date -u +%H:%M:%SZ)] JOB $J END rc $1: $2"; echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) LAYERS FEED DAY $J ($D): rc $1: $2" | cut -c1-570 >> "$HB"; exit $1; }
T00=$(date +%s); echo "[$(date -u +%H:%M:%SZ)] JOB $J START: the feed day $D (the feed_day install)"
FDI=$(cd ${HOME_DIR}/volat_release/Daily_Build/feed_day/current 2>/dev/null && pwd -P); FDR=$(basename "${FDI:-/none}"); FDS=$FDI/settings/SETTINGS_MAC_MINI.env
[ -n "$FDI" ] && [ -f "$FDI/RELEASE_$FDR.json" ] || fin 7 "NOT RUN: INSTALL MISSING: feed_day has no current release folder with its RELEASE json: LAYERS looks"
bash "$FDI/feed_day.sh" check "$FDS" > "$RC/check.txt" 2>&1 || fin 7 "NOT RUN: INSTALL CHECK FAILED: feed_day $FDR: $(tail -1 "$RC/check.txt" | cut -c1-160): LAYERS looks"
echo "INSTALL feed_day $FDR (RELEASE $(shasum -a 256 "$FDI/RELEASE_$FDR.json" | cut -c1-16)) at $FDI: check OK; read once from current (proven with FEED_DAY_V1_0 3a4daa66de158cb5)"
bash "$FDI/feed_day.sh" run "$FDS" $D publish > "$RC/feed_day.txt" 2>&1; rc=$?
tail -n 8 "$RC/feed_day.txt"
grep -h -E '^NOTE (AGGTRADES|TOPLONGSHORT) NOT MADE' "$RC/feed_day.txt" | while IFS= read -r l; do echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) LAYERS FEED DAY $J ($D): $l; the feed day goes on" | cut -c1-570 >> "$HB"; done
fin $rc "feed_day $FDR run rc $rc in $(( $(date +%s) - T00 )) s: $(tail -1 "$RC/feed_day.txt" | cut -c1-300)"
