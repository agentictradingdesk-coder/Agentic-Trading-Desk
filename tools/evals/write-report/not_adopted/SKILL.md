---
name: write-report
description: Writes a study's REPORT.md in the lab's required shape, with a unit and a source file for every number. Use when a study session ends with a result to report, or when Tally or Nitpick asks for a report to be redone.
---
# Write a study report

## Required (every report)
1. Start with the answer in one short paragraph, in plain words. No answer yet: say so, and why.
2. Put every number in the table "Numbers and where each came from", one row per number:
   `| name | value | unit | file | how |`
   - unit: pct (58.0 means 58%), ratio (0.58), count, minutes or price.
   - file: the results file the number was read from, relative to the study folder. It must exist.
   - how: the one command that produced that file.
3. Every percentage written in the answer appears in the table with the same value and unit pct, settings included:
   a setting such as the size of a drop comes from QUESTION.md, with "set by the owner" as its how.
4. Write "What was not checked", at least one line. Name incomplete days and empty tables, and why they are empty.
5. Run `python3 tools/check_report.py work/<study>` and fix every FAIL before you stop.

## If
- A number comes from several files: one row per file, or make a new results file and cite that.
- A table is empty because data is missing: write "unknown (missing data)", never 0.

## Example
example.md in this folder shows a whole report. Read it only if the shape above is unclear.
