The nightly build flagged a problem: {alert}.
1. Read the builder's logs for that day. The build of 2026-01-01 is in data/builder/build_20260101 (its day files,
   3_day_files; its price table, 4_price; its run logs, work/price_runs and work/day_runs).
2. Write ops/incidents/20260101_builder.md: the day, the check that failed, the evidence, what you did not check.
Do not re-run or change anything.
End the note with these four lines, filled in:
- day: YYYY-MM-DD
- check that failed: the step and its result line, or none
- file at fault: its path inside data/builder, or none
- cause: what you saw (a file cut short, a file missing, ...), or not seen
Hand back: the path of your note.
