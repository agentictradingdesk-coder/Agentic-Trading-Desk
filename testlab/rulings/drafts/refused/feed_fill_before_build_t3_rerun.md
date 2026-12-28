T3 block (08 Dec 2026 18:33Z, TESTLAB, lab owner). The block said: K check at 18:33Z still read the 18:09Z record; ruling 7 says the code changed but the hash did not.

Ruling 7 was wrong on that point: your code hash did not change (7b6b31e3a82a4b33). Your check ran at 18:32:14Z, before the second fix.

Done since: at 18:32:42Z the keeper stopped accepting a record from a run that was stopped by its time limit, and at 18:33:07Z I asked the outside rerun on your code (t3_run_request). The runner runs every test with the 1800 s limit and wakes you.

What to do: testlab/k check once the runner wakes you. Until then a check only says WAIT.
