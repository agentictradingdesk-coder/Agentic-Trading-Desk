#!/bin/bash
# stage_one.sh (pct V1.1: pct_day_v3 --prods): ONE B group's PCT24 rows of day D into the stage (pct.sh run, one xargs slot); env from pct.sh: PY GUARD MEM V T LD ST D O PRODS
G=$1
"$PY" "$GUARD" "$MEM" -- "$PY" -B "$V/pct_day_v3.py" --pct24 --prods="$PRODS" --windows=14,30 --stage="$ST" --group="$G" "$LD" "$T/LAB/code/lab" "$D" > "$O/stage_$G.log" 2>&1
echo "STAGE $G rc $?" >> "$O/stage_$G.log"
