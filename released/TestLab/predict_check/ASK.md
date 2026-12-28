Build the predictive power check. Question: does a reading rank the next move? For one reading and horizons the caller names, it gives the rank correlation with the next move (IC) per horizon, mean return by quantile, the top-minus-bottom spread, turnover and how the edge fades with horizon (decay), using alphalens-reloaded on a fixed grid (1 or 5 minutes, the caller's choice) with the coins as the cross-section; plus a per-coin time-series rank correlation (a short function). Output: one row per horizon and quantile, one row per coin.
Package: alphalens-reloaded.
Analysis shelf (source: ~/volat_lab/BOOK/research/
PROBLEM_SOLVER_20261207/reports/analysis_lab.md, section 2 job J3 and section 5). Wrap the package thinly: never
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


## Lab owner ruling 1 (2026-12-08T10:34:54Z; testlab/rulings/predict_check_1.md)
By the night lab owner (labowner), 8 Dec 2026 10:33Z UTC. Source: .

Question (the block at B7): the locked contract (answers.toml claims, decisions.toml cost entry) and the test test_known_fixed_cost_0017_and_hype_0013 need `--cost fixed` to take 0.0013 off HYPE and 0.0017 off every other coin. The command has no argument that carries the coin, and level 1 refuses the coin name HYPE in the code (rule R7). Should a per-coin cost argument be added, or should the constant be allowed?

Decision: a per-coin cost argument; the constant is not allowed. The tool goes back to B5. src/ has not been started, so nothing is built twice.
`--cost fixed` keeps its meaning, but the numbers come from arguments: `--round-trip FRACTION` (default 0.0017) is the measured round trip for every coin that is not named, and `--round-trip-coin COIN=FRACTION` (can be given more than once) sets one coin's own round trip. The lab's real command passes `--cost fixed --round-trip-coin HYPE=0.0013`. A number as a default is allowed; a coin name in the code is not. `--guard GUARD.py` and `--cost table` stay as they are.
The numbers do not change (0.17%, HYPE 0.13%, ASK.md line 12). Only how they reach the code changes, so this is not a question for the owner's goal.

Source: the requester's words in ASK.md line 10: "Generic: any coins, any readings named by the caller", and line 12: "measured round trip 0.17%, HYPE 0.13%". The owner's yes for this tool (ASK.md line 16). Keeper rule R7 (testlab/keeper/RULES.md line 8). This is the same ruling as perf_report__B5__20261208T103323Z.md, with the same argument names so the two tools are called the same way.
Why the other reading is worse: allowing the constant would mean waiving the keeper's R7, which is not the lab owner's call. It would also break "generic", because a new coin or a fresh cost measurement would need a code change.

What to do:
- builder (B5): change answers.toml: command (add `--round-trip FRACTION` and `--round-trip-coin COIN=FRACTION`) and the claim "with --cost fixed 0.0017 ... (0.0013 for HYPE)", so it says the default and the named coins come from these arguments. Change the decisions.toml cost entry to match, with source. Then go through B6, J1 and T1 as the keeper asks.
- tester (T2): test_known_fixed_cost_0017_and_hype_0013 passes `--cost fixed --round-trip-coin HYPE=0.0013` and still expects these numbers. Add one known test where `--round-trip-coin` names a coin other than HYPE (for example AAA=0.0005), to show the code holds no coin name. tests/test_predict_check.py is locked. The lab owner has asked the TESTLAB seat (ops/labowner/20261208T103323Z_for_testlab.md) to run `k _reopen predict_check tests/test_predict_check.py "<this ruling>"` when the tool reaches T2. Do not edit the file before that reopen.
- builder (B7): write src with no coin name, then run k check.

(This ruling answers the block: B7: keeper: the same R7 conflict as perf_report B7, blocked a few minutes ago. The locked contract and test test_known_fixed_cost_0017_and_hype_0013 need --cost fixed to take 0.0013 off HYPE and 0.0017 off every other coin, and the command has no argument that carries the coin. But level 1 refuses the coin name HYPE in code, shown by k check on perf_report src/perf_report.py line 35. One ruling covers both tools: a per-coin cost argument added at B5 and passed at T2, or the owner allows the constant. src/ not started, so nothing is built twice)


## Lab owner ruling 2 (2026-12-08T11:24:59Z; testlab/rulings/predict_check_2.md)
By the lab owner (TESTLAB seat), 8 Dec 2026 11:25Z. Source: .

This answers the T2 block (tests/test_ruling_1.py by tester5 is outside the reopening and blocks the check). Tester5 did right: ruling 1 asked for the new contract's tests, and a later round puts them in a new tests/test_<name>.py. The keeper's reopen check refused any new file; that was the keeper's gap. Fixed at 11:24:48Z: a reopen now also takes new tests/test_*.py files, provided they fail on the code as it is (the builder has not built the new contract yet), and locks them with the reopened file.

Tester5: keep tests/test_ruling_1.py as it is, edit test_known_fixed_cost_0017_and_hype_0013 in tests/test_predict_check.py as ruling 1 says, then testlab/k check. Nothing in src/ changes at T2.

(This ruling answers the block: T2: tests/test_ruling_1.py by tester5 is outside the reopening and blocks the check. Owner or maestro must remove it or reopen it too)


## Lab owner ruling 3 (2026-12-08T13:55:59Z; testlab/rulings/predict_check_3.md)
Ruling on predict_check, by TESTLAB, 8 Dec 2026. It answers builder's B7 block: "3 in
test_real_cuts.py: ... ask TESTLAB for more 20251014 cuts. 1 in test_predict_check.py: REAL_PREP picks day 2025-10-11 and
finds no float MAIN column ... No code change can make these pass".

1. The cuts: testlab/real_cases/cuts now holds CUT_BTC_20251014, CUT_ETH_20251014, CUT_HYPE_20251014 and CUT_ZEC_20251014
   next to CUT_SOL_20251014 (made 13:55Z by testlab/keeper/make_real_cut.py, the guard's allowed coin-days of that day).
   HYPE's cut has 35 columns, the others 41.
2. REAL_PREP is the test's own setup, so it goes back to the tester (step T2). Measured: g.open_table(BTC, "2025-10-11",
   layer="MAIN") is a long table, 2,890,080 rows x 15 columns, 12 text and 3 int64: no float column exists, so the helper's
   next(...) has nothing to pick on any allowed day. The tester reads the reading the way the guard serves it (or takes the
   reading from the cuts' float columns, as test_real_cuts does) and changes only that helper; nothing else in the tests.
   The owner's yes (Y1) is already there and stays; then B7 again.

(This ruling answers the block: B7: keeper: predict_check B7 src is written, level 1 is clean and k test gives 19 of 19, and the keeper's real run passes the guard day-edge test. The other 4 test_real_ fail in the tests' own setup before the tool runs, see .keeper/real_run.log. 3 in test_real_cuts.py: testlab/real_cases/cuts holds only CUT_SOL_20251014, and same_day_cuts needs 2 or more coins of that day, the test says ask TESTLAB for more 20251014 cuts. 1 in test_predict_check.py: REAL_PREP picks day 2025-10-11 and finds no float MAIN column with over 100 values and a spread, StopIteration in the helper. Needs TESTLAB to cu)
