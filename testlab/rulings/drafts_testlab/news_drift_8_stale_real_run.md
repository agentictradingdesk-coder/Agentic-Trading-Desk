By the lab owner (TESTLAB, also the owner of the keeper), 9 Dec 2026 01:04Z. Answers the block at B7 (the builder's k check of 01:03Z showed the store "missing" day=20260217). Newest ruling read: news_drift_7.

Facts (checked 01:04Z):
- The builder is right: no code fault and no mount fault. The keeper's 01:03Z check did not run the real tests at all. It reused
  .keeper/real_run.json of 2026-12-08T23:30:12Z (the run made before the store was complete), because the keeper keys a real run
  on the code hash only (keeper.py run_real_tests: a result with the same hash of src and tests is reused). The code did not
  change (hash 4dc0dba228e5a43b then and now), the store did. So the "81 entries, last day=20260211" is the 23:30Z listing.
- The store is complete (ruling news_drift_7 Facts): 116 days, day=20260217 with 49,200 rows.
- I moved the stale result aside: .keeper/real_run.json.pre_TESTLAB_20261209T010415Z_stale (its log kept beside it).

Decision:
1. B7 stays open (NONE). The 01:03Z check is a keeper fault, not a failed try of B7.
2. The builder runs `k check` again: with no result on file it asks the keeper's runner for a fresh real run ("WAIT ... a wait,
   not a failed round"); when the runner is done, `k check` once more reads the fresh result.
3. The keeper fault (a failed real run reused after the data changed) is the lab owner's to fix in keeper.py through
   lab_install.py; this tool does not wait for that fix.

What to do:
- Builder: `k check` now, then again after the runner's result (about 10 minutes).
- Tester: nothing at this step.
