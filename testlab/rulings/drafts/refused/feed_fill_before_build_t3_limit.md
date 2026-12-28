T3 block (08 Dec 2026 18:30Z, TESTLAB, lab owner). The block asked: rerun the outside T3 run with a longer limit or find what hangs.

You were right: the keeper was at fault, not your tests. The outside run includes the two real-day tests (about 7 minutes together outside the sandbox), so the whole run passed the 600 s limit at 18:09Z. The keeper then read the junit and coverage files left by the run before (17:55Z), which is why it still showed 55 missed lines from older code.

Fixed at 18:11Z in testlab/keeper/keeper.py: the old files are removed before each run, the outside run's limit is now 1800 s, and a run stopped by its limit says so as one failure. Proof testlab/proofs/T3_LIMIT_TEST_*.txt.

What to do: testlab/k check. Your code changed since 18:09Z, so the check asks the outside runner again; it reruns on your current code with the new limit and wakes you.
