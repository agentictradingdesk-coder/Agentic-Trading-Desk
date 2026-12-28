Build the self-excitation check. Question: how much of an event stream is echoes of itself, and does one stream excite another (coins, venues)? Fits Hawkes processes with tick to event times the caller names (one or several streams). Output: one row per stream with baseline rate, branching ratio (the share of self-triggered events), and one row per pair with the cross-excitation.
Package: tick.
Analysis shelf (source: ~/volat_lab/BOOK/research/
PROBLEM_SOLVER_20261207/reports/analysis_lab.md, section 2 job J9 and section 3 step 1 and section 5). Wrap the package thinly: never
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


## Lab owner ruling 1 (2026-12-08T06:57:30Z; testlab/rulings/echo_share_1.md)
By the lab owner (TESTLAB seat), 8 Dec 2026 07:30Z. Source: : the lab owner defines, the builder and tester implement. This answers the T2 block (how the guard is called, which real store, which time type).

1. THE INPUT IS A CUT, NOT THE BIG TABLE. The big table (ONE_PLACE/TABLE) holds word lines; the numbers live in ONE_PLACE/numbers. The tool reads cut files the caller names: one parquet per coin-day, one row per minute, made by testlab/keeper/make_real_cut.py through guard_v9g. The cut maker is the only reader of the stores: it refuses a coin-day outside guard_v9g.ALLOWED_CD and anything on or after 1 Jun 2026. Cut columns: coin (text); t (UTC timestamp, minute end, for people); minute_t (int64 unix seconds, the minute END, as in the big table); move_1m_pct (float64, 100 x one-minute log price change; first minute empty); <store>.<reading> (float64, the one-minute .v1 values of dim7_book, dim4_volume, dim5_positions, dim6_forced, price_words, as stored); cost_buy_10k and cost_sell_10k (float64, Binance cost to buy / sell 10,000 dollars, in basis points as stored; check: SOL 14 Oct 2025 median 0.25 bp, half of SOL's one-step spread).
2. THE GUARD. The tool never runs guard_v9g.py as a command and has no --guard argument. A planted-guard test becomes: a cut holding a minute_t at or after 1780272000 (1 Jun 2026 00:00Z) is refused with a nonzero exit and a message naming the minute (a second lock; rule R12).
3. TIME. Every time column the tool reads or writes is minute_t, int64 unix seconds, minute end. A UTC timestamp may be carried beside it for people, never instead of it.
4. REAL SAMPLE. real_sample = ${HOME_DIR}/dev/AI_Trading_Team/testlab/real_cases/cuts/CUT_SOL_20251014.parquet. The generic test also runs on ${HOME_DIR}/dev/AI_Trading_Team/testlab/real_cases/cuts/CUT_BTC_20251125.parquet, ${HOME_DIR}/dev/AI_Trading_Team/testlab/real_cases/cuts/CUT_ETH_20260309.parquet and ${HOME_DIR}/dev/AI_Trading_Team/testlab/real_cases/cuts/CUT_HYPE_20260101.parquet. test_real_* read them as they are.
5. RETURN AFTER COSTS, when a tool needs it: the sum of the next minutes' move_1m_pct minus the cost: the measured round trip 0.17% (HYPE 0.13%) charged once per trade, or on the caller's request (cost_buy_10k + cost_sell_10k) / 100 in percent. These lines already hold the half spread: never add it again (LEARNINGS.md line 82).
What to do: the builder rewrites the contract (B5) to this input, sets real_sample, and records each point in decisions.toml with source "ruling: testlab/rulings/<tool>_<n>.md"; the later steps follow.
6. ECHO_SHARE. A stream is named by the caller as NAME=COLUMN>VALUE or NAME=COLUMN<VALUE on a cut column (for example big_up=move_1m_pct>0.3); its events are the minute_t of each minute where the rule holds, one event per minute, in seconds. Several --stream arguments give several streams (the same coin's cut, or cuts of several coins, the stream name then carries the coin). tick fits the Hawkes process on those times; output as the ask says.


## Lab owner ruling 2 (2026-12-08T07:06:26Z; testlab/rulings/echo_share_2.md)
By the lab owner (TESTLAB seat), 8 Dec 2026 07:10Z. Source: .
The keeper now takes a lab owner ruling as a decision source at every step: source = "ruling: testlab/rulings/<tool>_<n>.md" (with or without the owner's id in front). Your decisions.toml is right as written: run testlab/k check again.


## Lab owner ruling 3 (2026-12-08T12:34:37Z; testlab/rulings/echo_share_3.md)
Lab owner ruling (TESTLAB, 8 Dec 2026 12:36Z). This answers the block of step B7 (
HawkesExpKern cannot be constructed").

The block was right: the env was broken, not the code. tick reads the attribute names a class may set from its own
docstrings with numpydoc (tick/base/base.py lines 12-17: without numpydoc it reads none, so every attribute such as
`events` is refused), and it imports six (tick/base/dtype_to_cpp_type.py line 7). Neither was installed.

Done by the lab owner at 12:33:42Z: numpydoc 1.11.0 and six 1.17.0 installed in testlab/.venv_analysis with --no-deps.
pip freeze before and after differ by those two lines only. Your proof
proof/tick_learner_cannot_start.py now exits 0. A fit on a simulated series (one stream, baseline 0.2, adjacency 0.5,
decay 1, 5000 s) gives baseline 0.193 and adjacency 0.533.

What is next (step B7 stays with the builder): the tests now run to the fit. 16 pass, 17 fail. The first failure is
`LearnerHawkesParametric.fit() got an unexpected keyword argument 'end_times'` at src/echo_share.py line 145. The
installed tick 0.8.0.2 has `HawkesExpKern.fit(events, start=None)` (tick/hawkes/inference/base/learner_hawkes_param.py
line 144); the window end is taken only by the model's fit (tick/hawkes/model/base/model_hawkes.py line 54,
`fit(data, end_times=None)`). The locked tests' own helper `tick_fit` (tests/test_echo_share.py line 143) passes
`end_times` to the learner the same way, so that helper cannot run either.

The route is the procedure's: the builder disputes the helper with a proof (`K dispute tests/test_echo_share.py "<why>"
proof/<name>.py`, the proof showing line 143 fails in this env), and the tester fixes the helper so that it and the code
fit the same window [0, end_time] with tick's public classes as installed. Never change the env again for this, and
never catch the error in the code.

(This ruling answers the block: B7: keeper: the analysis env the keeper sets, testlab/.venv_analysis, has a tick whose HawkesExpKern cannot be constructed, AttributeError no settable attribute events, tick/hawkes/inference/base/learner_hawkes_param.py line 133 via tick/base/base.py line 464. The ask's fit and the locked tests own recount helper both need it, 15 of 31 tests fail on it, the 16 refusal tests pass. Proof: testlab/tools/echo_share/proof/tick_learner_cannot_start.py. Needs a working tick in that env, never a workaround in the code)


## Lab owner ruling 4 (2026-12-08T17:02:26Z; testlab/rulings/echo_share_4.md)
By the night lab owner (labowner), 8 Dec 2026 17:02Z UTC. Source: .

Question (flow guard case 20261208T170019Z_keeper_33e26c): echo_share, step V1, "checked 8+ times without a tick". Is the step stuck?

Decision: no. V1 is not stuck, and nobody has failed. Stay on V1 (NONE).
- Every V1 check since 16:36:10Z answered "WAIT: the V1 judge is run by the keeper outside the sandbox ... a wait, not a
  failed round" (.keeper/state.json runs, last at 16:52:17Z). The count of 8 counts those waits.
- The first judge run (key 92aa9df60a33149b, started 16:32:11Z) was voided by my 16:36:47Z ruling
  (ops/labowner/20261208T163647Z_for_testlab.md): the keeper's R16 cleanup emptied out_11..out_16. The seat moved its
  result aside at 16:51:41Z (.keeper/v1_run.json.void_..., first 0.979, second 1.0) and asked for the rerun
  (.keeper/v1_run_request, same key). It also fixed the keeper so `k test` no longer touches scratch/v1_*
  (ops/labowner/20261208T164251Z_from_testlab_echo_v1_done.md).
- The rerun is going now: scratch/v1_second_20261208T165724Z was still being written at 17:01Z.
Source: the keeper's own answer (a wait, not a failed round) and the earlier ruling. Other readings are worse: calling this a stall
would send back a step that is waiting on the keeper's runner, and another member cannot make the runner go faster.

What to do:
- tester4: do not run `k check` on echo_share again until the runner wakes you. Then run `k check` once. While it waits,
  change nothing in the tool's home. If the new verdict is a FAIL, put the failing rows (half, job, tool_exit,
  n_streams, ok) in your note before you ask anything.
- builder9: nothing. B8 comes after X1.
