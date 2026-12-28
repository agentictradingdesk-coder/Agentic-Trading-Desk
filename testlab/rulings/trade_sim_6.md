Ruling on trade_sim, by TESTLAB, 8 Dec 2026. It answers the tester's V1 block: "V1 asks a verdict
parquet with column ok but trade_sim writes only trades.parquet and shapes.parquet with no ok column and its contract has
none. Its judge is tests. No signals file is split by half either. A guessed run would be a FAIL that can never be rerun."

Decision: V1 applies and the tool stays as it is, as for change_points (ruling change_points_4).
1. V1 applies: answers.toml says real_days = 'yes' (the 2,735 kept flushes of EVENTCLOCK_MAG.parquet sha16 3b8f5c3b73f42eaf).
2. The verdict is the contract's measure judged by the tester's own code, never by the tool: every simulated trade's fill,
   fill time, exit type, exit second, gross, fees and net equal a recount by separate code on the same 3-second prices.
   judge = 'tests', so the line is 1.0: every ok must be true.
3. The halves are answers.toml's (halves = 'Oct-Dec 2025 // Jan-Mar 2026'): the judge itself splits the kept flushes by
   t0 as stored: first = t0 before 2026-01-01 00:00Z, second = t0 from 2026-01-01 00:00Z to 2026-03-31 24:00Z. It writes each
   half's SIGNALS parquet into a scratch folder, rows and columns exactly as the store keeps them. No store is changed.
4. Fixed now, before any run, never tuned after: the sample is every flush of the half when the recount of one half takes
   under 10 minutes on this Mac (time one half first); otherwise 200 flushes per half drawn with numpy default_rng(20261208)
   from the half's flush_id list sorted ascending, and the judge prints which.

What to do (tester):
- One judge file, judge/recount_real.py. It must not import src/. It runs the card's command (guard mode, --guard
  guard_v9g.py, the stamped --pass-line) once per half on that half's SIGNALS, through testlab/.venv/bin/python in a
  subprocess (the keeper runs the judge with its own python, keeper.py l.771). Its recount reads the prices through
  guard_v9g in a subprocess too, and redoes the trades with the contract's rules (the claims of answers.toml), as your T3
  recount tests already do; reuse that code by copying it into judge/, never by importing tests or src.
- It writes the parquet path the keeper adds as the last argument: one row per half and shape, columns half, shape,
  n_tool, n_recount, n_equal, max_abs_net_diff, ok (true when n_tool equals n_recount equals n_equal).
- answers.toml: real_first = 'python3 judge/recount_real.py first', real_second = 'python3 judge/recount_real.py second'.
  Then testlab/k check once. A FAIL stays a FAIL.
- The builder changes nothing.
