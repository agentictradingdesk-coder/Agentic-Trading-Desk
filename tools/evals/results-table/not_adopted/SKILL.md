---
name: results-table
description: Saves study results as a CSV file in the fixed shape that Tally's recount reads. Use whenever a study step produces numbers that a report will quote.
---
# Save results in the lab's table shape

## Required
1. One CSV file per run: `work/<study>/results/run_NNN.csv` (NNN = the next free number). Never overwrite a run file.
2. Columns, in this order: `study,coin,month,measure,value,unit,n_events,source`
   - coin: BTC, ETH, SOL, HYPE, ZEC or ALL. month: YYYY-MM or ALL.
   - unit: pct, ratio, count, minutes or price (the same words as the write-report skill).
   - n_events: how many events the value is computed from. Never blank.
   - source: the data folder or earlier run file the row was computed from (relative to the lab). It must exist.
3. A value that cannot be computed is left empty, with n_events 0. Never write 0 for unknown.
4. Save the command that made the file in `run_NNN.cmd` next to it.
5. Run `python3 tools/check_results.py work/<study>/results/run_NNN.csv` and fix every FAIL.

## Example
    study,coin,month,measure,value,unit,n_events,source
    bounce-study,BTC,2025-09,bounce_within_15m,58.0,pct,412,data/tables
    bounce-study,SOL,2025-10,bounce_within_15m,,pct,0,data/tables
