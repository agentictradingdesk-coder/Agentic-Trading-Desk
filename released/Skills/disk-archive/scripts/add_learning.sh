#!/bin/bash
# add_learning.sh "<what went wrong>" "<check that stops it>" "<evidence>" : appends one row to LEARNINGS.tsv (next id, today UTC).
set -u
D=${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/SKILLS/disk-archive
F=$D/LEARNINGS.tsv
[ $# -eq 3 ] || { echo "usage: add_learning.sh \"<what went wrong>\" \"<check>\" \"<evidence>\"" >&2; exit 2; }
for a in "$1" "$2" "$3"; do case "$a" in *$'\t'*|*$'\n'*) echo "no tabs or newlines" >&2; exit 2;; esac; done
n=$(awk -F'\t' 'NR>1{sub("L","",$1); if($1+0>m)m=$1+0} END{print m+1}' "$F")
printf "L%02d\t%s\t%s\t%s\t%s\n" "$n" "$(date -u +%F)" "$1" "$2" "$3" >> "$F"
echo "added L$(printf %02d $n)"
