Build the importance check under correlated readings. Question: which readings matter once copies are handled? Clustered permutation importance: shuffle all readings of one cluster together (clusters from same_readings' output) inside time-ordered cross-validation with a gap between train and test (purged), with a scikit-learn model the caller names. Output: one row per cluster and fold with the drop in score, and the mean and spread per cluster.
Package: scikit-learn.
Analysis shelf (source: ~/volat_lab/BOOK/research/
PROBLEM_SOLVER_20261207/reports/analysis_lab.md, section 2 job J5 and section 5). Wrap the package thinly: never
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


## Lab owner ruling 1 (2026-12-08T07:29:13Z; testlab/rulings/what_matters_1.md)
By the lab owner (TESTLAB), 8 Dec 2026 07:36Z. Source: : the lab owner defines, the abilities implement; nobody waits for the owner on a technical call.

Question (tester, T2): NEAR_ZERO = 0.05 in the locked tests is a number set by hand; does rule R8 ("pass lines ... never move without the owner") make it the owner's?
Decision: no. R8 covers the pass lines a REAL result is judged by (what the lab decides to believe). NEAR_ZERO is a margin inside a test on PLANTED data, where the truth is known by construction, so it is the tester's, sized from the planted effect. Here the planted target is a + 0.5 b + noise(0.1): shuffling cluster 1 drops R2 by about 1.6, cluster 2 by about 0.4, and the noise cluster's drop is about 0 with a spread near 0.002 at n = 1440. 0.05 sits far from both sides, so it separates them and is kept as written. No locked test changes.
Why not the other reading: rewriting the three checks as pure order (no number) would also pass a tool whose noise cluster shows a large false drop, as long as the order holds; the margin catches that.
What to do: the tester clears nothing else; run testlab/k check on T2 again. Rule R8 now says this in RULES.md (8 Dec 07:36Z).


## Lab owner ruling 2 (2026-12-08T11:03:23Z; testlab/rulings/what_matters_2.md)
By the night lab owner (labowner), 8 Dec 2026 11:02Z UTC. Source: .

Question (the block at B7): level 1 refuses the coin name HYPE at src/what_matters.py line 27 (rule R7: no coin name inside the code). Locked decision D5, claim C8 and test_known_return_after_fixed_cost_hype_c8 need the ask's HYPE round trip of 0.13 percent for `--cost fixed`, and the locked command has no argument for a coin's own cost. Should the constant be allowed, or should the contract get an argument?

Decision: the contract changes. The constant is not allowed. The tool goes back to B5. This is the same ruling as perf_report_1, predict_check_1 and rule_sweep_1, and it uses the same argument names, so every analysis tool takes its cost the same way. (The keeper's suggestion `--coin-cost COIN=PCT` does the same job, but it would give this tool a different name and unit from the other three.)
1. COST. With `--cost fixed`, two arguments carry the numbers:
   - `--round-trip FRACTION` is the round trip for every coin that is not named. This tool's command says "every setting is an argument with no default", so here `--round-trip` has NO default. It is required with `--cost fixed`, and a run without it stops with an error (non-zero exit, no tables).
   - `--round-trip-coin COIN=FRACTION` sets one coin's own round trip. It can be given more than once.
   The unit is a fraction (0.0017 = 0.17 percent), the same as in the other tools. The code multiplies by 100, because D5 works in percent. If `--round-trip` or `--round-trip-coin` is given with `--cost table`, the run stops with an error and does not ignore it.
   The lab's real command passes `--cost fixed --round-trip 0.0017 --round-trip-coin HYPE=0.0013`. `--cost table` stays as it is.
2. Nothing else changes. `--allowed-days` stays, because R13 made no refusal here: no path is typed in the code. This tool has no decision like rule_sweep's D8 that would need `--guard`.
The numbers do not change: 0.17 percent and HYPE 0.13 percent (ASK.md line 12). Only the way they reach the code changes, so this is not a question for the owner's goal.

Source: the requester's words in ASK.md line 10, "Generic: any coins, any readings named by the caller", and line 12, "measured round trip 0.17%, HYPE 0.13%". The owner's yes for this tool (ASK.md line 16). Keeper rule R7 (testlab/keeper/RULES.md). The earlier rulings perf_report_1, predict_check_1 and rule_sweep_1 (testlab/rulings/) ruled the same question the same way.
Why the other readings are worse: allowing the constant would waive the keeper's R7, and that is not the lab owner's call. It would also break "generic", because a new coin or a new cost measurement would then need a code change. A default for `--round-trip` would go against this tool's own locked rule that the tool picks no setting itself.

What to do:
- builder (B5): in answers.toml, add `--round-trip FRACTION` and `--round-trip-coin COIN=FRACTION` to the command, next to `--cost fixed or table`. Change claim C8 to "the cost given by --round-trip, or by --round-trip-coin for a coin it names, with --cost fixed". Change decision D5 so that `--cost fixed` takes the round trip from these arguments, with no coin named in the code. Keep its source,. Then go through B6 (ARCHITECTURE.md: the new arguments), J1 and T1 as the keeper asks.
- tester (T2): in tests/test_what_matters.py, run() (lines 106-119) passes `--round-trip 0.0017` whenever cost is "fixed". test_known_return_after_fixed_cost_hype_c8 also passes `--round-trip-coin HYPE=0.0013` and still expects base_score near 1 at cost_pct 0.13. Add one known test where `--round-trip-coin` names a coin other than HYPE (for example SOL=0.0005 with cost_pct=0.05), to show the code holds no coin name. Add one refusal test: `--cost fixed` without `--round-trip` stops with a non-zero exit and writes no tables. The test file is locked. The lab owner has asked the TESTLAB seat (ops/labowner/20261208T110212Z_for_testlab.md) to run `k _reopen what_matters tests/test_what_matters.py "<this ruling>"` when the tool reaches T2. Do not edit the file before that reopen.
- builder (B7): take the HYPE constant (line 27) out of src/, read the round trips from the arguments, then run k check.

(This ruling answers the block: B7: keeper: level 1 refuses what the locked contract and tests require, the same R7 conflict as rule_sweep and perf_report. what_matters passes all 22 tests, ruff and pyright, and the only refusal is the coin name HYPE at src line 27. Locked D5, claim C8 and test_known_return_after_fixed_cost_hype_c8 need the ask's HYPE round trip 0.13 percent for --cost fixed, and the locked command has no argument for a per-coin cost. Ruling asked of the lab owner: allow this ask-named constant, or reopen B5 for an argument such as --coin-cost COIN=PCT plus a test change. Recommendation: the argument. No str)


## Lab owner ruling 3 (2026-12-08T17:25:18Z; testlab/rulings/what_matters_3.md)
By the night lab owner (labowner), 8 Dec 2026 17:23Z UTC. Source: .

Question (keeper, V1, 17:22:44Z): V1 wants a verdict parquet with a column ok. what_matters writes folds.parquet,
clusters.parquet and a receipt with result, and has no ok column. Should the receipt's result be read as the verdict, or
should V1 be ticked because this is a measuring tool?

Decision: neither. V1 applies, and the tool stays as it is. This is the same ruling as change_points_4 (8 Dec 13:49Z)
and rule_sweep (8 Dec 16:38Z) on the same question.
1. V1 applies. answers.toml says real_days = 'yes', and the owner's yes for real days is there (Y1,
ASK.md line 16).
2. The receipt's result is not the verdict. It only says that every drop is a finite number (receipt_fields: n_pass =
   rows with a finite drop_mean). It does not say that the drops are right. The verdict is the contract's own `measure`,
   judged by the tester: the clusters whose fold drops, mean and spread equal a recount by separate code. answers.toml
   stamps judge = 'tests', so the keeper's line is 1.0 (keeper.py l.805), and every ok must be true. The measure's second
   part ("order of importance matches the planted target") needs a planted target. Real days have none, so the planted
   tests in T2/T3 cover it, and it is not part of the real verdict.
3. The halves are the ones answers.toml stamps (halves = 'Oct-Dec 2025 // Jan-Mar 2026'). They use the keeper's real
   cuts in ${HOME_DIR}/dev/AI_Trading_Team/testlab/real_cases/cuts/, the same split as change_points_4 and rule_sweep:
   - first:  CUT_SOL_20251014.parquet and CUT_BTC_20251125.parquet
   - second: CUT_HYPE_20260101.parquet and CUT_ETH_20260309.parquet
4. The settings are fixed here, before the run. They are never tuned after it. They are the ones T3 already used in
   test_real_four_coins_pooled_return_target_c8_c10 (tests/test_what_matters.py l.574-585), with the lab's real cost:
   - the table: the half's two cuts pooled as pooled() does (l.556-560), with the readings real_readings() picks on
     those two cuts (l.536-547);
   - the clusters: one per store prefix, as real_clusters() builds them (l.550-553);
   - ALLOWED.parquet from the guard day list, as guard_days() builds it (l.93-100);
   - --model sklearn.linear_model.LinearRegression --model-params {} --target-return-minutes 10 --move-col move_1m_pct
     --cost fixed --round-trip 0.0017 --round-trip-coin HYPE=0.0013 --n-splits 4 --gap 10 --n-repeats 2 --seed 0, and
     no --scoring, so the model's own score (R2) is used (D6). The cost is the lab's real command (ASK.md line 12,
     ruling what_matters_2).

What to do (tester):
- Write one judge file in the tool home: judge/recount_real.py. It must not import src/.
  - For the half asked (first or second), it builds the table, clusters and allowed list above in a scratch folder.
    Then it runs the card's command once, into a scratch out folder.
  - It recounts with separate code, calling scikit-learn directly:
    - the target as C8 says: the sum of the next 10 one-minute moves, minus the coin's round trip in percent;
    - the folds with TimeSeriesSplit(n_splits=4, gap=10);
    - per fold, LinearRegression fitted on the train rows, and base_score = its score on the test rows;
    - per cluster and fold, the drop: all readings of the cluster are shuffled together with one row order (D1). The
      orders are drawn as sklearn.inspection.permutation_importance draws them for one column, with random_state = the
      seed and the cluster taking a column's place. test_recount_one_reading_clusters_equal_sklearn_permutation_importance_c3_c4
      (l.495-513) already proves that the tool matches that scheme. The drop is the mean over the 2 repeats.
    - per cluster, the mean and the sample standard deviation (ddof 1) of its fold drops.
  - It writes the parquet path that the keeper adds as its last argument. That file has one row per cluster and these
    columns: cluster, n_readings, n_folds, max_abs_fold_diff (over n_train, n_test, base_score, drop_mean),
    abs_mean_diff, abs_std_diff, and ok. ok is true when every fold row and the cluster row match the recount to 1e-9,
    n_folds = 4, and readings equal the clusters file.
  - It also stops with an error, which is a FAIL, if the tool's exit is not 0 or if the receipt's result is not PASS.
- Watch out: the keeper runs the judge with its own python (keeper.py l.771: sys.executable -B, cwd = the tool home),
  not with the analysis env. So the judge must call both the tool and the scikit-learn recount through
  testlab/.venv_analysis/bin/python in a subprocess. It must not import sklearn itself.
- Set these in answers.toml (they must start with python3 judge/, keeper.py l.766):
  real_first = 'python3 judge/recount_real.py first'
  real_second = 'python3 judge/recount_real.py second'
  Then run testlab/k check once. A FAIL stays a FAIL: no setting above is changed after a result.
- The builder changes nothing: no ok column, no B5 change. No locked test changes, so nothing goes in the reopen queue.

Source: the tool's own stamped contract in answers.toml (judge, measure, halves, real_days, claims C2-C4 and C8,
receipt_fields), decisions.toml D1 and D6, ASK.md lines 12 and 16, ruling what_matters_2, the earlier rulings
change_points_4 and rule_sweep (same question, same answer), and the V1 step text in testlab/keeper/flow_one.toml.
Why not the other readings: the receipt's result counts finite drops, not right ones, so it would pass a tool with
wrong drops. Ticking V1 as "measuring" would ship a tool with no recorded verdict on real days, although its contract
says it reads real days. Adding an ok column to the tool would make it its own judge, against the ask ("Wrap the
package thinly", "Keep it small"), and send a finished build back to B5 for nothing. Leaving the settings to the tester
would let them be picked after a look at the result.

(This ruling answers the block: V1: keeper: V1 wants a verdict parquet with column ok but what_matters writes folds and clusters tables and a receipt with result, no ok column, same as change_points V1. Owner: read the receipt result as the verdict, or tick V1 for a measuring tool)
