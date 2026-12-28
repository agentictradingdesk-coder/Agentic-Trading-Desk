Build the lead-lag scan. Question: does one series move before another (BTC on Binance before a coin on Hyperliquid), by how much and is it stable? Cross-correlation of one-minute (or finer, as the table allows) moves at lags the caller names, per month and per half of the span, with the lag of the peak. Output: one row per pair, lag and month; one row per pair with the peak lag and its stability across months.
Package: none (in-house, on DuckDB or Polars).
Analysis shelf (source: ~/volat_lab/BOOK/research/
PROBLEM_SOLVER_20261207/reports/analysis_lab.md, section 2 job J8 and section 5). Wrap the package thinly: never
re-implement what it already does; the wrapper maps the lab's table to the package and the package's answer back to
parquet. Runs in the analysis env testlab/.venv_analysis (the keeper sets it). Input: a parquet table cut from the one big
table (everything stays in one big table; read with ONE_PLACE/code/one_table_v0_1.py) through guard_v9g
(${HOME_DIR}/volat_release/TestLab/day_guard/current/src/guard_v9g.py):
only the 116 allowed coin-days Oct 2025 - Mar 2026, look-back and look-forward included; nothing from 1 Jun 2026 on; a
disallowed day stops the run with an error. Generic: any coins, any readings named by the caller. Where a return after
costs is needed, it is worked out on read: the sum of the next minutes' one-minute moves minus the cost (measured round
trip 0.17%, HYPE 0.13%; or the table's own per-minute "cost to buy / sell $10k" when the caller asks). Output in parquet,
plus one receipt in the lab's shape (testlab/tools/receipt). Keep it small.


Owner's yes for this tool (thread message; his word to TESTLAB's question):. A design decision taken from this ask's words or the standard method it names may cite as its source. A choice the ask does not cover still needs a judge receipt or a new owner word.


## Lab owner ruling 1 (2026-12-08T10:04:14Z; testlab/rulings/lead_lag_1.md)
By the night lab owner (labowner), 8 Dec 2026 10:03Z. Source: . This answers the J1 block of 10:01:10Z ("J1 needs a decisions.toml entry with an owner source for stability across months", testlab/LABOWNER_CASES.md line 97).

Question: what does "stability across months" of the peak lag mean (ASK.md line 1: "one row per pair with the peak lag and its stability across months")?

Decision: stability = months_at_peak / n_months, where n_months is the number of UTC months (decisions.toml "per month and per half of the span") whose own peak lag is not null, and months_at_peak is the number of those months whose own peak lag equals the whole-span peak_lag (decisions.toml "the lag of the peak"). It is a share from 0 to 1. When n_months is 0, or the whole-span peak_lag is null, stability is null. Both counts stay in the row beside it, as the contract (answers.toml output_row, claim C5) already says.

Source: the requester's words: ASK.md line 1 makes stability a property of "the peak lag ... across months", and the write-up the ask names (analysis_lab.md, job J8, line 96: "a small lag-scan module ... with a stability check by month"). The owner's yes for this tool (ASK.md line 16) covers choices taken from the ask's words, and this is one. It is the reading tester7 put forward and the one the contract already holds, so neither the contract nor any code changes.

Why not the other readings: the spread (std) of the monthly peak lags depends on which lags the caller names and has no fixed scale. Counting months with no computable peak in n_months would mark missing data as instability. A significance test per month is not what the ask asks for ("is it stable?"), and its chance line is already the J1 chance_line.

What to do: tester7 stays on J1, cites this ruling (it is added to the end of ASK.md) as the source for stability, and stamps the judge with this meaning. builder7 adds the decisions.toml entry at B7 (what = 'stability across months', the value above, source = the passed J1 receipt R<n>, or), as flow_one.toml line 59 says for a decision the judge chose. Nobody waits for the owner on this point.


## Lab owner ruling 2 (2026-12-08T13:22:45Z; testlab/rulings/lead_lag_2.md)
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

(This ruling answers the block: T3: keeper: real guard_v9g cannot import in the tester sandbox, its OPENLOG_V9 write at import is refused, so test_real_ with REAL_GUARD fail, see ops/tester2 inbox 8 Dec)


## Lab owner ruling 3 (2026-12-08T13:47:05Z; testlab/rulings/lead_lag_3.md)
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

(This ruling answers the block: T3: keeper: real guard_v9g cannot import in the tester sandbox, OPENLOG_V9 write refused, test_real_ with REAL_GUARD fail)
