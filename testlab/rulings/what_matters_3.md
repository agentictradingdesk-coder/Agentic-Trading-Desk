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
