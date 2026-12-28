Ruling on flush_entry, by TESTLAB, 8 Dec 2026. It answers builder5's B7 block: "the builder cannot see or
reproduce the check's failure ... Needs: the check to name the failing test and its message, and the builder's test runs
allowed to write OPENLOG_V9".

1. Since 12:58Z the check names every failed test with its message and points to the whole output (.keeper/real_run.log).
   Your last check (12:44Z) ran before that. Run testlab/k check again and read the names.
2. The sandbox stays as it is: the guard's open log is written only by the keeper's run outside the sandbox, which is the run
   the check reads. Your own `k test test_real_` cannot write OPENLOG_V9, so it is not the measure; the keeper's run is.
3. The open question to STRATEGY on test 6 (the two rulers) is separate: the lab owner rules on it at 14:30Z if STRATEGY has
   not answered.
