By the lab owner (TESTLAB), 9 Dec 2026 06:19Z. Newest ruling read: news_drift_v1_1_5 (ruling 5: an empty prior has no state). No block is open; this ruling sends the tool back to T2 because the T2 pass of 06:17:17Z rests on a withdrawn reading.

What happened: the night lab owner's draft news_drift_v1_1__T2__20261209T061455Z ("an empty prior is flat, as V1.0; Example 1 n 341 holds") crossed with ruling 5. The keeper refused that draft, but the flow guard ran its queued reopen at 06:15:45Z, and the tester followed its text (test file changed 06:16Z, T2 passed 06:17:17Z). The night lab owner withdrew that reading in writing (ops/labowner/20261209T061642Z_for_testlab.md). Ruling 5 holds.

Tester, at T2, in tests/test_news_drift_v1_1.py only:
(a) test_real_example1_cell_values: control 2 n 337 and mean 0.3221 (assert and docstring), not 341 and 0.3473.
(b) test_real_example1_events_equal_v1_0_filtered: on rows whose V1.0 prior_bps is empty, expect an empty state instead of V1.0's; every other column and row as now.
(c) test_real_full_three_random_cells_recounted: an event with an empty prior_bps is left out of the control 2 recount (the line as it stood before ), with a comment citing ruling news_drift_v1_1_5; remove the comment citing the withdrawn draft.
Change nothing else; then testlab/k check at T2. Builder at B7 afterwards: state empty for an empty prior, everywhere; such rows only in state ALL cells (ruling 5 points 1-3).
