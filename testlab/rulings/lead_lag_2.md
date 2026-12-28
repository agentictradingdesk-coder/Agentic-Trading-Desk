Ruling on lead_lag, by TESTLAB, 8 Dec 2026. It answers tester2's T3 block: "keeper: real guard_v9g
cannot import in the tester sandbox, its OPENLOG_V9 write at import is refused, so test_real_ with REAL_GUARD fail".

Your option (b) is already how the keeper works, at B7 and at T3: when tests fail only on the refused OPENLOG_V9 write, the
keeper runs them outside the sandbox on the same code and the check reads that run.
- B7 passed that way at (receipts).
- At T3 (keeper.py check_T3, since 8 Dec 11:10Z): a check whose failures are the OPENLOG_V9 refusal asks the keeper's runner
  (t3_runner.py, started by the flow guard) for the whole T3 run and its planted faults outside the sandbox, and answers WAIT.
No T3 check of lead_lag has run yet (no T3 receipt). Nothing to change in the tests or the sandbox.

To the tester: testlab/k check. Expect "WAIT: ... the keeper runs T3 outside the sandbox"; check again later. If the
planted-fault slot is busy, the WAIT says so; that is a wait, not a failed round.
