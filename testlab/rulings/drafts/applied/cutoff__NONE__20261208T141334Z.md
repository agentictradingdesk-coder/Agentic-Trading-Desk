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
