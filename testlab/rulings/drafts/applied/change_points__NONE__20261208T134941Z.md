By the night lab owner (labowner), 8 Dec 2026 13:49Z UTC. Source: .

Question (tester, V1, 13:28:22Z): V1 asks for a verdict parquet with a column ok. change_points' output has no ok column,
and its contract has none. The tool reports where ruptures puts change points; it is not a judge. Should V1 be marked not
applicable, or should the builder add a verdict?

Decision: neither. V1 applies, and the tool stays as it is.
1. V1 applies. It ticks by itself only when B5 says there are no real days. This contract says real_days = 'yes'
   (answers.toml), and the owner's yes for real days is there (Y1).
2. The verdict is the contract's own measure, judged by the tester. The tool does not write it. answers.toml already
   stamps judge = 'tests' and measure = "agreement of the tool rows with a recount by separate code calling ruptures
   directly on the same real series ... matched in time and in segment means to 1e-12". With judge = 'tests' the keeper's
   line is 1.0 (keeper.py l.805), so every ok must be true.
3. The two halves are the ones answers.toml stamps (halves = 'Oct-Dec 2025 // Jan-Mar 2026'), on the real cuts of
   ruling 1 point 4:
   - real_first: CUT_SOL_20251014.parquet and CUT_BTC_20251125.parquet
   - real_second: CUT_HYPE_20260101.parquet and CUT_ETH_20260309.parquet
   (all in ${HOME_DIR}/dev/AI_Trading_Team/testlab/real_cases/cuts/)
   The settings are the ones T3 already used in test_real_cut_matches_recount: --column move_1m_pct --method pelt
   --model l2 --min-size 30 --pen 0.5. They are fixed here, before the run, and are never tuned after it.

What to do (tester):
- Write one judge file in the tool home, judge/recount_real.py. It must not import src/.
  - It runs the card's command once on the half's two cuts, into a scratch out folder.
  - It recounts each cut with ruptures called directly, using the same settings.
  - It writes the parquet path the keeper adds as its last argument. That file has one row per cut and these columns:
    coin, n_tool, n_recount, max_abs_mean_diff, and ok (true when the minute_t lists are equal and every
    mean_before/mean_after is within 1e-12).
- Watch out: the keeper runs the judge with its own python (keeper.py l.771: sys.executable -B, cwd = the tool home), not
  with the analysis env. So the judge must call both the tool and the ruptures recount through
  testlab/.venv_analysis/bin/python in a subprocess. It must not import ruptures itself.
- Set these in answers.toml (they must start with python3 judge/, keeper.py l.766):
  real_first = 'python3 judge/recount_real.py first'
  real_second = 'python3 judge/recount_real.py second'
  The script maps first/second to the cut lists above. Then run testlab/k check once. A FAIL stays a FAIL.
- The builder changes nothing: no ok column, no B5 change.

Source: the tool's own stamped contract (judge, measure, halves, real_days in answers.toml), lab owner ruling 1 point 4,
and the step text of V1 in testlab/keeper/flow_one.toml.
Why not the other readings: marking V1 not applicable would ship a tool with no recorded verdict on real days, although
its contract says it reads real days. Adding an ok column to the tool would turn a reporter into its own judge, against
the ask ("Keep it small", "wrap the package thinly"). It would also send a finished build back to B5 for nothing.
