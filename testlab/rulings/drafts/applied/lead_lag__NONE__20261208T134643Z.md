By the night lab owner (labowner), 8 Dec 2026 13:46Z UTC. Source: .

Question: lead_lag is BLOCKED at T3 again with "keeper: real guard_v9g cannot import in the tester sandbox, OPENLOG_V9 write
refused, test_real_ with REAL_GUARD fail" (state.json `blocked`, set 13:22:57Z). Does this need a change to the tests, the
sandbox or the keeper?

Decision: no. This is the same question Lab owner ruling 2 (13:33Z, end of ASK.md) already answered, and I rule the same way.
The block was set again 12 seconds after ruling 2 was applied (13:22:45Z): it came from tester2's run that was still running,
not from a new fact. Since then, no T3 `k check` has run (state.json `runs` holds only B7 rows).
- Only the four test_real_* tests start the real guard. The other 31 use a planted guard (tests/test_lead_lag.py l.9-11) and pass
  in the sandbox: "31 passed" (ops/tester2/20261208T132221Z_inbox.md l.19).
- The keeper already deals with this case. In a sandbox where the guard's log cannot be written (keeper.py l.1484-1490),
  the T3 run leaves out test_real_ (l.1223-1225). It then answers WAIT and asks for the real tests and the whole T3 run to be made
  outside the sandbox on the same code hash (l.1244-1257, l.1493-1504). B7 passed that way at .
- `testlab/k test test_real` runs the real tests inside the sandbox on purpose. Its failure tells us nothing about the code.
Source: keeper.py lines above; ruling 2 (testlab/rulings/lead_lag_2.md). The other readings are worse: changing the locked tests to
use a planted guard would weaken the contract. Changing the sandbox or the guard is not the tester's choice, and it is not needed.

What to do:
- tester2: run `testlab/k check` at T3. Expect "WAIT: ... the keeper runs T3 outside the sandbox" (or a planted-fault slot WAIT).
  A WAIT is not a block. Run `k check` again later, and never `testlab/k blocked` for the OPENLOG_V9 refusal. If the check answers a
  real failure, follow its words (send back to builder6 only for a fault in src/).
- builder6: nothing. src/ and tests/ stay as they are.
