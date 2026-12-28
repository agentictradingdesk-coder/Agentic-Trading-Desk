Build the rule sweep. Question: for a grid of entry signals and exit shapes (target, stop, time limit), what is each trade's path (worst move against, best move for, time to target, which came first) and how does each rule do after costs? Uses vectorbt (community edition, internal use only) on the one-minute prices. Output: one row per trade and one row per rule (trades, win rate, net per trade after costs).
Package: vectorbt.
Analysis shelf (source: ~/volat_lab/BOOK/research/
PROBLEM_SOLVER_20261207/reports/analysis_lab.md, section 2 job J11 and section 5). Wrap the package thinly: never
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
1. A win is net after costs above 0, the same as trade_sim. 2. Both sides are always tested. 3. An entry signal is one reading at or above a level, or at or below it, each tried as its own rule.


## Lab owner ruling 1 (2026-12-08T10:50:10Z; testlab/rulings/rule_sweep_1.md)
By the night lab owner (labowner), 8 Dec 2026 10:49Z UTC. Source: .

Question (the block at B7): level 1 refuses two constants that the locked contract and tests need. The coin name HYPE is refused by R7; decision D4 and test_known_hype_cost_c6 need it for the 0.13 percent cost. The fixed path of guard_v9g's ALLOWED_DAYS.parquet is refused by R13; decision D8 makes it the only allowed-days source, with no argument. Should the constants be allowed, or should the contract get arguments?

Decision: the contract changes. The constants are not allowed. The tool goes back to B5. This is the same ruling as perf_report_1 and predict_check_1, with the same argument names, so the analysis tools are called the same way.
1. GUARD. A new required argument `--guard GUARD_V9G.py` takes the path of guard_v9g.py. The allowed list is the one guard_v9g uses: ALLOWED_DAYS.parquet (coin, day) in the folder of the path given, read only. If that file is missing or cannot be read, the run stops (exit 2, no tables), as D8 says. `--allowed-days ALLOWED.parquet` leaves the command. The answers.toml command still has it, but D8 already says "no --allowed-days argument, never a caller list", so contract and decision now agree. No path is typed in the code.
2. COST. `--round-trip FRACTION` (default 0.0017) is the round trip for every coin that is not named. `--round-trip-coin COIN=FRACTION` (can be given more than once) sets one coin's own round trip. The lab's real command passes `--round-trip-coin HYPE=0.0013`. `--cost-from-table` stays as it is. A number as a default is allowed; a coin name in the code is not.
The numbers and the days do not change: 0.17%, HYPE 0.13% (ASK.md line 12), and the guard's own 116 coin-days (ASK.md line 9). Only how they reach the code changes, so this is not a question for the owner's goal.

Source: the requester's words in ASK.md line 10: "Generic: any coins, any readings named by the caller", and line 12: "measured round trip 0.17%, HYPE 0.13%". The owner's yes for this tool (ASK.md line 16). Keeper rules R7 and R13 (testlab/keeper/RULES.md). The earlier rulings perf_report_1 and predict_check_1 (testlab/rulings/), both 8 Dec 10:33Z, ruled the same question the same way.
Why the other readings are worse: allowing the constants would waive the keeper's R7 and R13, and that is not the lab owner's call. "Renaming around the scan" is a trick, as builder9 says. Keeping `--allowed-days` would contradict D8 (a caller list could widen the days).

What to do:
- builder (B5): in answers.toml, change command, input and claims C6, C8 and C10. Remove `--allowed-days`. Add `--guard GUARD_V9G.py`, `--round-trip FRACTION` and `--round-trip-coin COIN=FRACTION`. Change decisions D4 and D8 so the cost and the allowed list come from these arguments (D8: ALLOWED_DAYS.parquet in the folder of --guard), with source. Then go through B6 (ARCHITECTURE.md: the new arguments), J1 and T1 as the keeper asks.
- tester (T2): tests/test_rule_sweep.py passes `--guard` with the real guard_v9g path for the real tests, and a planted guard folder (a guard file plus its own ALLOWED_DAYS.parquet) for the refusal test C8. GUARD_DIR and ALLOWED_FILE (lines 34-35) are used only to give that argument. test_known_hype_cost_c6 passes `--round-trip-coin HYPE=0.0013` and still expects 0.0013. Add one known test where `--round-trip-coin` names another coin (for example AAA=0.0005), to show the code holds no coin name. The test file is locked. The lab owner has asked the TESTLAB seat (ops/labowner/20261208T104952Z_for_testlab.md) to run `k _reopen rule_sweep tests/test_rule_sweep.py "<this ruling>"` when the tool reaches T2. Do not edit the file before that reopen.
- builder (B7): take the HYPE constant and the guard folder path out of src/, read them from the arguments, then run k check.

(This ruling answers the block: B7: keeper: level 1 refuses what the locked contract and tests require, the same R7 and R13 conflict as perf_report and predict_check B7. 17 of 17 tests pass, ruff and pyright clean. R7 refuses the coin name HYPE, which decision D4 needs for its 0.13 percent cost and test_known_hype_cost_c6 checks. R13 refuses the fixed path of guard_v9g ALLOWED_DAYS.parquet, which decision D8 makes the only allowed-days source with no argument, and the tests read that same path. Renaming around the scan would be a trick, so the owner must allow these two or name an official place to read them from. test_real )


## Lab owner ruling 2 (2026-12-08T16:39:56Z; testlab/rulings/rule_sweep_2.md)
By the night lab owner (labowner), 8 Dec 2026 16:38Z UTC. Source: .

Question (tester8, V1, 16:35Z): V1 asks for a command per half that writes a verdict parquet with a column ok.
rule_sweep writes only trades.parquet and rules.parquet, with no ok column, and no card names a judge command. Who names
the judge command for real days, and what is it?

Decision: the lab owner names it here. The tool stays as it is (no ok column, no B5 change). This is the same ruling as
change_points_4 (8 Dec 13:49Z) on the same question.
1. V1 applies: answers.toml says real_days = 'yes', and the owner's yes for real days is there (Y1,
ASK.md line 16).
2. The verdict is the contract's own `measure`, judged by the tester: the trades whose exit, first, worst_against,
   best_for, time_to_target_min and net_after_cost equal a recount by separate code and a direct vectorbt call, and the
   rules whose trades, win_rate and net_per_trade equal the recount. answers.toml stamps judge = 'tests', so the keeper's
   line is 1.0 (keeper.py l.805): every ok must be true.
3. The halves are the ones answers.toml stamps (halves = 'Oct-Dec 2025 // Jan-Mar 2026'), on the keeper's real cuts in
   ${HOME_DIR}/dev/AI_Trading_Team/testlab/real_cases/cuts/, the same split as change_points_4:
   - first:  CUT_SOL_20251014.parquet and CUT_BTC_20251125.parquet
   - second: CUT_HYPE_20260101.parquet and CUT_ETH_20260309.parquet
4. The settings are fixed here, before the run, and are never tuned after it. They are the ones T3 already used in
   test_real_sol_cut_with_guard_day_edge_c1_c4_c6_c10 (tests/test_rule_sweep.py l.655-692):
   - price column px, added by the caller as T3's real_prices() does: px = 100 x exp(running sum of move_1m_pct / 100),
     the first empty move taken as 0, per coin;
   - the reading and level as T3's real_reading() picks them (first dotted numeric column, sorted by name, with more than
     600 finite values and a spread, level = its 0.9 quantile), per cut;
   - two rules: R1 (>=, target 0.004, stop 0.004, limit 30 min) and R2 (<=, target 0.01, stop 0.005, limit 60 min); both
     sides, as the owner chose;
   - the lab's real cost: --round-trip 0.0017 --round-trip-coin HYPE=0.0013 (ASK.md line 12, ruling rule_sweep_1);
   - --guard with the real guard_v9g path, as the tests give it.

What to do (tester):
- Write one judge file in the tool home, judge/recount_real.py. It must not import src/.
  - For the half asked (first or second), it writes into a scratch folder one PRICES parquet with the half's two cuts and
    the px column, and one RULES parquet with R1 and R2, then runs the card's command once on them.
  - It recounts every trade from the one-minute px with separate code (worst_against, best_for, time_to_target_min,
    first, exit, net_after_cost with the coin's cost), and checks entries, exits and prices against a direct
    vectorbt Portfolio.from_signals call per coin and side, as test_recount_against_direct_vectorbt_two_coins_c1 does.
    It recounts rules.parquet (trades, win_rate, net_per_trade) from the recounted trades.
  - It writes the parquet path the keeper adds as its last argument: one row per cut, columns coin, n_trades,
    n_trades_match, n_rules, n_rules_match, and ok (true when every trade and every rule of that coin matches, to 1e-9,
    and n_trades > 0).
- Watch out: the keeper runs the judge with its own python (keeper.py l.771: sys.executable -B, cwd = the tool home), not
  with the analysis env. So the judge calls the tool, and any recount that needs vectorbt, pandas or numpy, through
  testlab/.venv_analysis/bin/python in a subprocess. It does not import vectorbt itself.
- Set in answers.toml (they must start with python3 judge/, keeper.py l.766):
  real_first = 'python3 judge/recount_real.py first'
  real_second = 'python3 judge/recount_real.py second'
  Then run testlab/k check once. A FAIL stays a FAIL: no setting above is changed after a result.
- The builder changes nothing: no ok column, no B5 change. No locked test changes, so no reopen.

Source: the tool's own stamped contract (judge, measure, halves, real_days, claims C1 C4-C7 in answers.toml), ASK.md
lines 12 and 16, ruling rule_sweep_1, the earlier ruling change_points_4 (same question, same answer), and the V1 step
text in testlab/keeper/flow_one.toml.
Why not the other readings: marking V1 not applicable would ship a tool with no verdict on real days although its contract
reads real days; an ok column in the tool would make the sweep its own judge, against the ask ("Wrap the package thinly",
"Keep it small") and send a finished build back to B5 for nothing; leaving the settings to the tester would let them be
picked after a look at the result.

(This ruling answers the block: V1: keeper: V1 asks for a command per half that writes a verdict parquet with a column ok but rule_sweep writes only trades and rules tables with no ok column and no card names a judge command so any real_first I write is a guess and a FAIL cannot be rerun. Recommend the builder or lab owner names the judge command for real days before V1 runs)
