# passline_ledger: scope

## Job
Keep one append-only parquet ledger in which a check's pass line is stamped before any run, every run of that check is recorded as a try (refused when it started before the newest stamp or with no stamp at all), and the number of tries per check and question is counted from the ledger's rows.

## Not its job
- Running a check, or judging whether a run passed: it records the run and the receipt file that run wrote, nothing more.
- Choosing, changing or approving a pass line: it stores the line it is given, as text and as numbers; only the owner moves a pass line (R8).
- Deleting, rewriting or replacing a row: a second stamp for the same check and question is a new row; no command removes or edits one.
- Repairing a ledger whose row fingerprint does not match: it stops and says which row; it never fixes it.
- Writing a text document as output (R3): each command writes parquet and one receipt in the lab's receipt shape (testlab/tools/receipt), and does not build a second copy of the receipt code (R1, R2).
- Knowing any one check, tool, coin, date or question: names come in as arguments (R7).
- Reading market data: it reads only the ledger file and the clock.

## Who calls it
- Whoever sets a check's pass line (the tester, or a study's member before its run) calls `stamp` before any run.
- A check's runner, or the keeper around a run, calls `try` once for each run of a check, with the run's start time and the receipt file it wrote.
- Other tools and gates that need N, the number of tries (a study's report, the referee, a gate reading receipts), call `count`.
