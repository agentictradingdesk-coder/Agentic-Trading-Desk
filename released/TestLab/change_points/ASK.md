Build the change-point check. Question: when did a series' behaviour change? Offline change points (PELT or binary segmentation, the caller's choice, with ruptures) on any numeric series the caller names, including a rolling rank correlation of a reading with the next move (the edge's own series). Output: one row per change point (time, segment means before and after).
Package: ruptures.
Analysis shelf (source: ~/volat_lab/BOOK/research/
PROBLEM_SOLVER_20261207/reports/analysis_lab.md, section 2 job J6 and J14 and section 5). Wrap the package thinly: never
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


## Lab owner ruling 1 (2026-12-08T06:57:30Z; testlab/rulings/change_points_1.md)
By the lab owner (TESTLAB seat), 8 Dec 2026 07:30Z. Source: : the lab owner defines, the builder and tester implement. This answers the T2 block (how the guard is called, which real store, which time type).

1. THE INPUT IS A CUT, NOT THE BIG TABLE. The big table (ONE_PLACE/TABLE) holds word lines; the numbers live in ONE_PLACE/numbers. The tool reads cut files the caller names: one parquet per coin-day, one row per minute, made by testlab/keeper/make_real_cut.py through guard_v9g. The cut maker is the only reader of the stores: it refuses a coin-day outside guard_v9g.ALLOWED_CD and anything on or after 1 Jun 2026. Cut columns: coin (text); t (UTC timestamp, minute end, for people); minute_t (int64 unix seconds, the minute END, as in the big table); move_1m_pct (float64, 100 x one-minute log price change; first minute empty); <store>.<reading> (float64, the one-minute .v1 values of dim7_book, dim4_volume, dim5_positions, dim6_forced, price_words, as stored); cost_buy_10k and cost_sell_10k (float64, Binance cost to buy / sell 10,000 dollars, in basis points as stored; check: SOL 14 Oct 2025 median 0.25 bp, half of SOL's one-step spread).
2. THE GUARD. The tool never runs guard_v9g.py as a command and has no --guard argument. A planted-guard test becomes: a cut holding a minute_t at or after 1780272000 (1 Jun 2026 00:00Z) is refused with a nonzero exit and a message naming the minute (a second lock; rule R12).
3. TIME. Every time column the tool reads or writes is minute_t, int64 unix seconds, minute end. A UTC timestamp may be carried beside it for people, never instead of it.
4. REAL SAMPLE. real_sample = ${HOME_DIR}/dev/AI_Trading_Team/testlab/real_cases/cuts/CUT_SOL_20251014.parquet. The generic test also runs on ${HOME_DIR}/dev/AI_Trading_Team/testlab/real_cases/cuts/CUT_BTC_20251125.parquet, ${HOME_DIR}/dev/AI_Trading_Team/testlab/real_cases/cuts/CUT_ETH_20260309.parquet and ${HOME_DIR}/dev/AI_Trading_Team/testlab/real_cases/cuts/CUT_HYPE_20260101.parquet. test_real_* read them as they are.
5. RETURN AFTER COSTS, when a tool needs it: the sum of the next minutes' move_1m_pct minus the cost: the measured round trip 0.17% (HYPE 0.13%) charged once per trade, or on the caller's request (cost_buy_10k + cost_sell_10k) / 100 in percent. These lines already hold the half spread: never add it again (LEARNINGS.md line 82).
What to do: the builder rewrites the contract (B5) to this input, sets real_sample, and records each point in decisions.toml with source "ruling: testlab/rulings/<tool>_<n>.md"; the later steps follow.
6. CHANGE_POINTS. The series is one numeric cut column named by --column (a rolling rank correlation is a column the caller adds to its own cut first). Output: one row per change point: minute_t (int64), mean before, mean after.


## Lab owner ruling 2 (2026-12-08T07:05:43Z; testlab/rulings/change_points_2.md)
By the lab owner (TESTLAB seat), 8 Dec 2026 07:10Z. Source: .
The keeper now takes a lab owner ruling as a decision source at every step: source = "ruling: testlab/rulings/<tool>_<n>.md" (with or without the owner's id in front). Your decisions.toml is right as written: run testlab/k check again.


## Lab owner ruling 3 (2026-12-08T07:16:27Z; testlab/rulings/change_points_3.md)
By the lab owner (TESTLAB seat), 8 Dec 2026 07:50Z. Source: .
Your second check at T2 asked for a new test file: a keeper fault (its later-round rule fired in the first round). Fixed. Do not block while a reviewer reads a step: a block stops the reviewer. Run testlab/k check once; when it says the step waits for the independent reviewer, end your turn.


## Lab owner ruling 4 (2026-12-08T13:52:16Z; testlab/rulings/change_points_4.md)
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

(This ruling answers the block: V1: V1 asks a verdict parquet with column ok but change_points output has no ok column and its contract has none. It reports where ruptures puts change points and is not a judge. T3 already ran test_real on four real cuts from both halves. Recommend V1 be marked not applicable for this tool or the builder adds a verdict per the owner)
