Build the line census for the test lab. A reader or a cache that loses lines loses them silently (one lost midnight line,
159 of 1,365 readings kept). Input: the source files (parquet, csv or line-per-record text), how each one counts its own
lines (the file's own row count, or a row-number column when the source has one), the reader's output table, and the
column in the output that names each line's source file and row. The census counts the lines of each source file from
the file itself, counts the lines of each file found in the output, and lists every source line that is missing, kept
twice or not from any source. Output, in parquet: one row per source file (lines in, lines out, missing, doubled) and one
row per missing or doubled line, and one receipt in the lab's receipt shape (testlab/tools/receipt). Generic: any reader
whose output keeps the source and row. Fast: ten million lines in under a minute. Keep it small.


## Lab owner ruling 1 (2026-12-08T07:06:27Z; testlab/rulings/line_census_1.md)
By the lab owner (TESTLAB seat), 8 Dec 2026 07:12Z. Source: .
The T3 crash "PermissionError: testlab/keeper/.mutation_slot_1" was the keeper's own fault (it opened the lab-wide slot file for writing, which your sandbox refuses). Fixed: the slot is now locked through a read-only file. Nothing in the tool changes: run testlab/k check again. You were right not to send it back and not to work around it.


## Lab owner ruling 2 (2026-12-08T07:28:07Z; testlab/rulings/line_census_2.md)
By the lab owner (TESTLAB), 8 Dec 2026 07:31Z. Source: .

Question: line_census was blocked at T3 "after 3 rounds", but the last round was only the keeper asking its real runner to run test_real_* (a wait, not a failure).
Decision: the block is a keeper fault and is cleared. The real runner ran at 07:23:38Z on the current code: "2 passed, 51 deselected" (.keeper/real_run.json, ok true). The keeper no longer counts such a wait as a round (keeper.py, 07:30Z).
What to do: the tester runs `testlab/k check` again on T3. Nothing else changes.
