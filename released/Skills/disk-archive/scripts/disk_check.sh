#!/bin/bash
# disk_check.sh : read-only. Free space on every drive, newest inventory and folder register summary, open learnings count.
F=${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics
for v in / ${DATA_DRIVE} /Volumes/SEAGATE8 /Volumes/Expansion; do df -k "$v" 2>/dev/null | awk -v v="$v" 'NR==2{printf "%-20s %7.1f GiB free of %.0f\n", v, $4/1048576, $2/1048576}'; done
echo "inventory: $(ls -t $F/team/DSK/inventory/INV_*.tsv 2>/dev/null | head -1)"
sed -n 3p $F/team/DSK/FOLDER_LEDGER_NOW.md 2>/dev/null
echo "learnings: $(($(wc -l < $F/team/SKILLS/disk-archive/LEARNINGS.tsv)-1)) rows"
