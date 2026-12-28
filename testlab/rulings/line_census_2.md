By the lab owner (TESTLAB), 8 Dec 2026 07:31Z. Source: .

Question: line_census was blocked at T3 "after 3 rounds", but the last round was only the keeper asking its real runner to run test_real_* (a wait, not a failure).
Decision: the block is a keeper fault and is cleared. The real runner ran at 07:23:38Z on the current code: "2 passed, 51 deselected" (.keeper/real_run.json, ok true). The keeper no longer counts such a wait as a round (keeper.py, 07:30Z).
What to do: the tester runs `testlab/k check` again on T3. Nothing else changes.
