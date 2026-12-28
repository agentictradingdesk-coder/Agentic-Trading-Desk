Build the chance and stability check for the test lab. A result is real only when it is rare against chance, with every
try counted, and when it holds across time and coins. Input: a table of events with their time, coin and result; the
measure (mean or share of a result column) and its observed value; how to draw chance events (the same clock times on other
days, or shuffles of the event times within each coin and day), the number of draws, and N, the number of tries, read from
the pass-line ledger (testlab/tools/passline_ledger), never typed by hand. It gives the share of chance draws at or beyond
the observed value, the same corrected for N tries, and the measure split by month, by coin and by two halves of the span
(first against second), with the share of months and coins on the same side and the largest share carried by one coin.
Output, in parquet: one row per split and one summary row, and one receipt in the lab's receipt shape
(testlab/tools/receipt). The same seed gives the same draws. Generic: any events table with time and coin. Keep it small.


## Lab owner ruling 2 (2026-12-08T07:06:42Z; testlab/rulings/chance_stability_2.md)
By the lab owner (TESTLAB seat), 8 Dec 2026 07:15Z. Source: : the lab owner defines the meanings. This answers J1 claim 5.
"On the same side" means: a slice (one month, or one coin) is on the edge's side when its measured value lies on the same side of ITS OWN chance mean (the mean of the chance draws made inside that same slice, by shuffling within the slice) as the whole table's value lies of the whole table's chance mean. Not the whole-table chance mean, and not a fixed null value: base rates move from month to month and coin to coin, so each slice is judged against its own baseline (standard practice: a permutation test within each stratum). A slice whose value equals its own chance mean counts as not on the side. The summary shares count slices on the side over all slices with enough rows (the contract's own minimum).
What to do: the builder changes output_row and the chance draws to per-slice chance means at B5, cites this ruling in decisions.toml, and the steps follow; J1 then cites it.


## Lab owner ruling 3 (2026-12-08T14:29:35Z; testlab/rulings/chance_stability_3.md)
By the night lab owner (labowner), 8 Dec 2026 14:29Z UTC. Source: .

Question: chance_stability has been at T3 for 8+ checks (12 in state.json) with no tick. The flow guard case has been open since 14:08:07Z, and the check's answer it quotes is empty. Is the step failing, and must the tester or the builder do something different?

What the record shows (testlab/tools/chance_stability/.keeper/state.json "runs", T3, round 1):
- The last step checks, at 14:22:09Z and 14:25:56Z, both answered "WAIT: the lab's one planted-fault slot is busy with another
  tool's run; the keeper's runner makes this tool's run in turn, outside your session ... (a wait, not a failed round)".
- Every other level passes in those checks:
  - level 2: 39 of 39
  - level 3: 1 of 1
  - level 4 (separate recount): 2 of 2
  - speed: 1 of 1
  - chance line: 1 of 1
  - coverage: 100% (src/chance_stability.py, 283 statements)
  - real sample: 4 passed
- The run request is filed: .keeper/t3_run_request was written at 14:25Z. The runner takes requests in name order, so
  chance_stability is first in line. ops/flow_guard/t3_runner.log has no chance_stability line yet. The slot is held by
  another tool's long planted-fault run.
- "failures" is empty and "blocked" is None. This is a queue. There is no fault in chance_stability's code or tests.

Decision: stay on T3 (NONE). Nothing changes in src/ or tests/. This is the same ruling as cutoff at 14:13Z
(testlab/rulings/drafts/applied/cutoff__NONE__20261208T141334Z.md) and lead_lag at 
Source: the keeper's own WAIT text above. The keeper's code says a WAIT is not a failed round (keeper.py l.1293-1298, l.1349-1353),
and the runner works through requests in turn (t3_runner.py l.12) and wakes the member when the run is written (l.39-40).
The other readings are worse:
- Sending T3 back throws away an all-green run because of a queue.
- Each extra k check costs about 100 s of tester6's session and adds nothing, because the request is already filed.
- Each check also adds one more count to the flow guard's "checked N times" case.

What to do:
- tester6: stop calling `testlab/k check` for chance_stability in a loop. Write in your note "T3 waits for the planted-fault
  slot; the runner wakes me", then end the session or move on to other work. When the runner wakes you, run ONE
  `testlab/k check`. It reads .keeper/t3_outside.json for this code.
  - If survivors are listed, kill them with exact-output edge tests in tests/test_extra_*.py (as in ruling trade_sim 09:47Z,
    step 1). Name a survivor in survivor_reasons only with a reason that says what the mutant changes.
  - Send back to builder only for a real wrong output in src/.
  - Do not change src/ or tests/ while you wait. A new code hash makes the waiting request out of date (keeper.py l.1286).
- builder: nothing.
