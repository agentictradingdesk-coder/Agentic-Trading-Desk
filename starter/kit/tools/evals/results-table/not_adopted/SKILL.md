---
name: results-table
description: Saves study results as a CSV file in the fixed shape that Tally's recount reads. Use whenever a study step produces numbers that a report will quote.
---
# Save results in the project's table shape

## Required
1. One CSV file per run: `work/<study>/results/run_NNN.csv` (NNN = the next free number). Never overwrite a run file.
2. Columns, in this order: `study,subject,month,measure,value,unit,n_events,source`
   - subject: one of the subjects in team.toml, or ALL. month: YYYY-MM or ALL.
   - unit: one of the units in team.toml (the same words as the write-report skill).
   - n_events: how many events the value is computed from. Never blank.
   - source: the data folder or earlier run file the row was computed from (relative to the project). It must exist.
3. A value that cannot be computed is left empty, with n_events 0. Never write 0 for unknown.
4. Save the command that made the file in `run_NNN.cmd` next to it.
5. Run `python3 tools/check_results.py work/<study>/results/run_NNN.csv` and fix every FAIL.

## Example
    study,subject,month,measure,value,unit,n_events,source
    late-deliveries,CENTRE,2025-09,ordered_again_after_late,41.0,pct,388,data/tables
    late-deliveries,NORTH,2025-10,ordered_again_after_late,,pct,0,data/tables
