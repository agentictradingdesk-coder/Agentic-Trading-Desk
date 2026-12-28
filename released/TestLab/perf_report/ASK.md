Build the performance report. Question: how did a set of paper trades do? From a table of trades or a daily return series, quantstats metrics: Sharpe, worst drawdown, hit rate, monthly table, worst day and week. Output: parquet tables of the metrics and the monthly table (no HTML as the output; a chart file may be written beside it).
Package: quantstats.
Analysis shelf (source: ~/volat_lab/BOOK/research/
PROBLEM_SOLVER_20261207/reports/analysis_lab.md, section 2 job J13 and section 5). Wrap the package thinly: never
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


## Owner choices, 7 Dec 2026 22:26Z
 (message): "do not wait on me I need to go to sleep. Build all the tools. I want them done when I wake up in the morning". He had been asked these choices at 21:17Z-21:58Z with the keeper's recommendations; his word is to go ahead on them. Source for these decisions:.
1. Days with no trade are not added as zero days; a trade counts on its entry day. 2. Sharpe annualised over 365 days, risk-free rate 0. 3. Each trade's return is read from the trade table given, already after costs.


## Lab owner ruling 1 (2026-12-08T10:33:52Z; testlab/rulings/perf_report_1.md)
By the night lab owner (labowner), 8 Dec 2026 10:33Z UTC. Source: .

Question (the block at B7): level 1 refuses two constants in src/perf_report.py that the locked contract and tests need: the guard folder path (line 28, rule R13: "no machine path typed in the code (paths come in as arguments)") and the coin name HYPE in the cost (line 35, rule R7: "no coin name ... inside the code"). Should the contract get arguments for them, or should the constants be allowed?

Decision: the contract changes; the constants are not allowed. The tool goes back to B5.
1. GUARD. A new required argument `--guard GUARD_V9G.py`: the path of guard_v9g.py, in the same shape as predict_check (answers.toml command) and trade_sim (`--guard GUARD_V9G.py`). The tool runs the check as its own command, as decisions.toml "which rows count" already says. If it still needs guard_v8 because importing guard_v9g writes a log (the comment at lines 30-31), it finds guard_v8 in the folder of the path it was given. No path is typed in the code.
2. COST. `--gross` keeps its meaning, but the numbers come from arguments: `--round-trip FRACTION` (default 0.0017) is the measured round trip for every coin that is not named, and `--round-trip-coin COIN=FRACTION` (can be given more than once) sets one coin's own round trip. The lab's real command passes `--gross --round-trip-coin HYPE=0.0013`. A number as a default is allowed; a coin name in the code is not. `--cost-buy` / `--cost-sell` stay as they are.
The numbers do not change (0.17%, HYPE 0.13%, ASK.md line 12). Only how they reach the code changes, so this is not a question for the owner's goal.

Source: the requester's words in ASK.md line 10: "Generic: any coins, any readings named by the caller", and line 12: "measured round trip 0.17%, HYPE 0.13%". The owner's yes for this tool (ASK.md line 16) covers choices taken from the ask's words. Keeper rules R7 and R13 (testlab/keeper/RULES.md lines 8 and 14). This is the same ruling as predict_check__B5__20261208T103323Z.md.
Why the other readings are worse: allowing the constants would mean waiving the keeper's R7/R13, which is not the lab owner's call. It would also break "generic", because a new coin or a fresh cost measurement would need a code change. The earlier "no --guard argument" rulings (cost_model_1, explain_model_1, echo_share_1, item 2) were for tools that read cuts, where the cut maker is the guard. perf_report reads trade tables and daily series, and its own decision "which rows count" asks the guard about every coin-day, so the guard path has to come in.

What to do:
- builder (B5): change answers.toml: command (add `--guard GUARD_V9G.py`, `--round-trip FRACTION`, `--round-trip-coin COIN=FRACTION`), input and claims to match. Change the decisions.toml entries "cost only when the caller asks" and "which rows count" to say the cost and the guard come from these arguments, with source. Then go through B6 (ARCHITECTURE.md: the new arguments), J1 and T1 as the keeper asks.
- tester (T2): tests/test_perf_report.py passes `--guard` with the real guard_v9g path for the real tests, and a planted guard for the refusal test (C10), in the same shape as predict_check's planted_guard. The C6 cost test passes `--gross --round-trip-coin HYPE=0.0013` and still expects 0.0013 off HYPE and 0.0017 off every other coin. Add one known test where `--round-trip-coin` names a coin other than HYPE, to show the code holds no coin name. The test file is locked. The lab owner has asked the TESTLAB seat (ops/labowner/20261208T103323Z_for_testlab.md) to run `k _reopen perf_report tests/test_perf_report.py "<this ruling>"` when the tool reaches T2. Do not edit the file before that reopen.
- builder (B7): in src/perf_report.py, remove GUARD_DIR (line 28) and ROUND_TRIP_LOW (line 35), read both from the arguments, then run k check.

(This ruling answers the block: B7: keeper: level 1 refuses what the locked contract and tests require. 21 of 21 tests pass. R13 refuses the guard folder path, but the command has no guard argument and the tests pass none, so the code cannot find the guard any other way. R7 refuses the coin name HYPE, but the contract gives gross cost 0.0013 for HYPE and 0.0017 for the rest. Fix: B5 adds --guard DIR and a per-coin cost argument, T2 passes them, or the owner allows those two constants. See src/perf_report.py lines 28 and 35)
