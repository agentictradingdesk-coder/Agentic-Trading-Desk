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
