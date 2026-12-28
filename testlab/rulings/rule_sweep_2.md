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
