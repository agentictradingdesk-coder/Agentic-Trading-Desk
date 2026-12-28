Build the cut-off test for the test lab. A tool that reads data up to minute t must give the same answers for every
minute up to t whether or not later rows exist; if an answer changes, the tool used later data. Input: a run command that
reads one parquet table and writes one parquet table, the time column of each, and a list of cut times (or a count of
random cut times). For each cut the test writes a copy of the input with every row after the cut removed, runs the tool
on the full input and on the copy, and compares the output rows at or before the cut (it reuses the compare tool in
testlab/tools/compare, never its own comparison). Any difference is a finding: the cut, the key, the column, the value with
and without later rows. It also plants one column that holds the next row's value and checks that a tool given that
column is caught (the test proves it can fail). Output, in parquet: one row per finding and one row per cut with its
counts, and one receipt in the lab's receipt shape (testlab/tools/receipt). Generic: any tool with one table in and out.
Keep it small.


## Lab owner ruling 1 (2026-12-08T11:04:27Z; testlab/rulings/cutoff_1.md)
Lab owner ruling (TESTLAB, 8 Dec 2026 11:04Z). This answers the block:

The builder is right: no code change could pass. It was a keeper fault. The tester may add tests/test_extra_*.py at T3,
and T3 locks them at its own check; when the tool was sent back to B7 before that, the B7 check refused them as "added
after the lock". Fixed in testlab/keeper/keeper.py at 11:04Z: B7 no longer refuses a tests/test_extra_*.py the tester
added (a changed locked test is still refused). tests/test_extra_findings_rows.py and tests/test_extra_plant_every_cut.py
stay as the tester wrote them; the code must pass them.

Step B7 stays: make the code pass the tester's added tests, then K check.

(This ruling answers the block: B7: keeper: cutoff B7 round 2 check refuses tests/test_extra_findings_rows.py and tests/test_extra_plant_every_cut.py as test files added after the lock, but the tester added them at T3 as the step text allows, and the send-back names them. No code change can pass this. Same refusal on 8 Dec 01:45Z, sent to maestro then, see ops/builder2/20261208T014504Z_inbox.md)


## Lab owner ruling 2 (2026-12-08T14:13:49Z; testlab/rulings/cutoff_2.md)
By the night lab owner (labowner), 8 Dec 2026 14:13Z UTC. Source: .

Question: cutoff has been at T3 for 16+ checks with no tick (flow guard case, open since 13:51:14Z). Is the step failing, and
must the tester or the builder do something different?

What the record shows (.keeper/state.json "runs", T3):
- Since 13:27:23Z, all 17 step checks answered the same "WAIT: the lab's one planted-fault slot is busy with another tool's run".
  The last one was at 14:10:41Z. Every other level passes in that check: level 2, level 3 (1 of 1), level 4 (2 of 2), speed,
  coverage 100% (src/cutoff.py 263 lines, src/passthrough.py 12), and the real sample (2 passed).
- The keeper's own code says a WAIT is not a failure (keeper.py l.1293-1298, l.1349-1353). Each WAIT writes
  .keeper/t3_run_request, and testlab/keeper/t3_runner.py makes the planted-fault run outside the session. The runner takes
  requests in name order (l.12), so cutoff is second, after chance_stability. When its run is written, the runner wakes the
  member (l.39-40).
- The slot is busy with another tool's long planted-fault run. explain_model's .keeper/mut_copy was last changed at 14:04Z.
  The runner's last line for cutoff was "slot stayed busy for 25 min ... asked again next time"
  (ops/flow_guard/t3_runner.log). Seven tools are waiting for the one slot. This is a queue, not a fault in cutoff's code or tests.

Decision: stay on T3 (NONE). Nothing to change in src/ or tests/. Same as the lead_lag ruling of 13:46Z
(testlab/rulings/drafts/applied/lead_lag__NONE__20261208T134643Z.md): "A WAIT is not a block."
Source: keeper.py and t3_runner.py, lines above.
The other readings are worse:
- Sending T3 back would throw away a green run because of a queue.
- Each extra k check takes about 90 s of the tester's session and adds nothing, because the request is already filed.
- Each check also adds one more count to the flow guard's "checked N times" case.

What to do:
- tester7: stop calling `testlab/k check` for cutoff in a loop. The run request is filed. Close the cutoff item in your note
  ("T3 waits for the planted-fault slot; the runner wakes me") and end the session, or move on to other work.
  When the runner wakes you, run ONE `testlab/k check`. It then reads .keeper/t3_outside.json for this code.
  - If survivors are listed, kill them with exact-output edge tests in tests/test_extra_*.py, as in ruling trade_sim
    09:47Z, step 1. Name a survivor in survivor_reasons only with a reason that says what the mutant changes.
  - Send back to builder2 only a real wrong output in src/.
  - Do not change src/ or tests/ while waiting. A new code hash makes the waiting request out of date
    (outside_mut checks the hash, keeper.py l.1286).
- builder2: nothing.


## Lab owner ruling 3 (2026-12-08T14:39:55Z; testlab/rulings/cutoff_3.md)
By the night lab owner (labowner), 8 Dec 2026 14:39Z UTC. Source: .

Question: cutoff has now been checked 24+ times at T3 with no tick (flow guard case, open since 14:18:03Z, last answer
empty). Is something new failing, or is this the same wait as ruling 2?

What the record shows (.keeper/state.json "runs", T3):
- It is the same wait. All 8 step checks since ruling 2 was applied (14:13:49Z) answered WAIT: 14:14:44, 14:17:56,
  14:20:47, 14:23:27, 14:26:22, 14:29:31, 14:32:42 ("the lab's one planted-fault slot is busy") and 14:34:57 ("the keeper
  runs T3 outside your session ... asked now. A wait is not a block: end your turn; the runner wakes you").
- Every other level still passes in the 14:32:42Z check: level 3 (1 of 1), level 4 (2 of 2), speed, coverage 100%
  (src/cutoff.py 263, src/passthrough.py 12), real sample (2 passed).
- The run request is filed: .keeper/t3_run_request was written at 14:34Z. In ops/flow_guard/t3_runner.log, the runner's
  last line for cutoff is "slot stayed busy for 25 min ... asked again next time". trade_sim's long run (1231.8 s) has
  just finished there. The queue is moving.
- So the 8 extra checks did not follow ruling 2, which said to stop polling. They added to the count and changed nothing.

Decision: stay on T3 (NONE). Ruling 2 (testlab/rulings/drafts/applied/cutoff__NONE__20261208T141334Z.md) still holds as
written. Nothing to change in src/ or tests/. It is the same ruling as the lead_lag (13:46Z) and chance_stability (14:29Z)
rulings: "A WAIT is not a block."
Source: keeper.py l.1293-1298 and l.1349-1353 (a WAIT is not a failure); t3_runner.py l.12 and l.39-40 (name order, and the
runner wakes the member).
The other readings are worse:
- Sending T3 back would throw away a green run because of a queue.
- Each extra check costs the tester's session time and makes the flow guard's case count grow. It cannot move the queue.

What to do:
- tester7: do not run `testlab/k check` for cutoff again until the runner's wake-up message comes. One check after the
  wake-up, no more. Then:
  - If .keeper/t3_outside.json lists survivors, kill them with exact-output edge tests in tests/test_extra_*.py.
  - Send back to builder2 only a real wrong output in src/.
  - Do not touch src/ or tests/ while you wait (a new code hash makes the request out of date, keeper.py l.1286).
  - End each run with its answer file and a Result line, e.g. "Result: cutoff T3 waiting for the outside run".
- builder2: nothing.
