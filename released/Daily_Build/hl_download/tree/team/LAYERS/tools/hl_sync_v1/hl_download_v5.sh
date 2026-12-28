#!/bin/zsh
# v5 (LAYERS, 29 Oct 2026) = LIVE4's hl_download_v4.sh with the gate line only: HL_DOWNLOAD_GATE.txt.
# v4 = v3 31d38766 with the gate line only: reads stops/RECORDER_STATE.txt when it exists (LIVE4 24 Oct). v3 = hl_download_v2.sh f4c1be7e with config path and PATH.
# Hyperliquid node data download (STRATEGY/LEAD, owner yes 23 Oct 2026 16:05Z, about 130 GB, about 12 USD requester-pays).
# Day by day, resumable (aws s3 sync skips files already there), bandwidth capped, pauses while the recorder gate says PAUSE.
DEST=${HL_DEST:?HL_DEST unset: hl_download.sh sets it from the settings}
STOPS=${HL_STOPS:?HL_STOPS unset: hl_download.sh sets it from the settings}
GATE=$STOPS/HL_DOWNLOAD_GATE.txt   # v5 (LAYERS 29 Oct; asked for by the owner): the HL-only gate the owner keeps (first line RUN or PAUSE), never the recorder's lag state (PAUSE all of 29 Oct 01:34Z..09:xxZ: lag_red, load 6, CPU 70 pct idle); the 10 MB/s cap stays
LOG=$DEST/DOWNLOAD_LOG.txt
export AWS_CONFIG_FILE=${HL_AWS_CONFIG:?HL_AWS_CONFIG unset: hl_download.sh sets it to this home copy}   # v3 (LIVE4 23 Oct): the copy beside this script, not STRATEGY's /tmp
export PATH=/opt/homebrew/bin:/usr/bin:/bin:$PATH   # v3: launchd's PATH lacks Homebrew's aws
export AWS_DEFAULT_REGION=us-east-1
mkdir -p $DEST/misc_events_by_block $DEST/node_fills_by_block
days() { python3 -c "
import datetime as d
a=d.date.fromisoformat('$1'); b=d.date.fromisoformat('$2')
while a<=b: print(a.strftime('%Y%m%d')); a+=d.timedelta(1)"; }
wait_gate() { while [[ "$(head -1 $GATE 2>/dev/null)" != "RUN" ]]; do echo "$(date -u +%FT%TZ) gate PAUSE, waiting" >> $LOG; sleep 60; done; }
get_day() {  # $1 prefix, $2 day
  wait_gate
  if aws s3 sync s3://hl-mainnet-node-data/$1/hourly/$2/ $DEST/$1/$2/ --request-payer requester --only-show-errors >> $LOG 2>&1; then
    echo "$(date -u +%FT%TZ) OK $1 $2 $(du -sk $DEST/$1/$2 | cut -f1) KB" >> $LOG
  else
    echo "$(date -u +%FT%TZ) FAIL $1 $2" >> $LOG
  fi
}
A=${1:-2025-09-01}; B=${2:-2026-02-28}; MA=${3:-2025-09-27}
echo "$(date -u +%FT%TZ) START $A..$B" >> $LOG
for d in $(days $MA $B); do get_day misc_events_by_block $d; done
for d in $(days $A $B); do get_day node_fills_by_block $d; done
echo "$(date -u +%FT%TZ) END $A..$B" >> $LOG
