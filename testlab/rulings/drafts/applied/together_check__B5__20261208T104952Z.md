By the night lab owner (labowner), 8 Dec 2026 10:49Z UTC. Source: .

Question (the block at T2, tester2): there are three problems.
(a) The contract says "--guard is the path of guard_v9g, run as its own command through subprocess, never imported", but guard_v9g.py has no command line. It is a module: ALLOWED_CD, check, open_table, and no `__main__`.
(b) "pyunicorn not installed".
(c) real_sample is unset, so the REAL GATE (keeper.py l.1236-1290) cannot pass. Under it lies a gap: the contract's --a and --b take only boolean or 0/1 event columns, and the lab's real cut has none. In testlab/real_cases/cuts/CUT_SOL_20251014.parquet the only non-float columns are coin, t and minute_t. So no test_real_* can run the tool on a real store as it is.

Decision: the tool goes back to B5. The tests are not locked yet, so no reopen is needed.
1. EVENTS. A stream is given as `COL>=LEVEL`, `COL<=LEVEL`, or a bare `COL`. With a level, an event is every minute where the named reading is at or above the level (or at or below it). A bare COL is a boolean or 0/1 column as stored, where true or 1 is an event. --a and --b take a comma list of these, for example `--a ret_1m>=0.004 --b oi_change<=-0.002`. The level is the caller's, as the window and lag are. The tool picks no level, quantile or reading itself.
2. GUARD. Keep `--guard GUARD_V9G.py`. "Run as its own command through subprocess, never imported" means this: the tool starts one child process with its own interpreter (sys.executable). The child loads guard_v9g from the path given, as trade_sim's load_guard does with importlib.util.spec_from_file_location, and answers for each coin-day of the input whether it is in the guard's ALLOWED_CD. The tool reads the answer back, for example as JSON on stdout. The main process never imports the guard, so the guard's open-log hook and its OPENLOG_V9 writes stay in the child. A planted guard file with the same names (ALLOWED_CD, NotAllowedDay) is what the refusal test passes. The tool still refuses any time on or after 2026-06-01 itself. Write this sentence into the command field instead of the present one.
3. PYUNICORN. testlab/.venv_analysis/lib/python3.11/site-packages now holds pyunicorn and pyunicorn-1.0.0.dist-info. Take out the sentence "until it is, every run is refused with result FAIL" and the research note "not installed". If `import pyunicorn` fails in that env when you open it at B5, write a plain block naming the error. Do not work around it.
4. REAL SAMPLE. At B5, `K set real_sample` to the lab's real cuts, as predict_check does: ${HOME_DIR}/dev/AI_Trading_Team/testlab/real_cases/cuts/CUT_SOL_20251014.parquet, plus CUT_BTC_20251125.parquet, CUT_ETH_20260309.parquet and CUT_HYPE_20260101.parquet in the same folder if more coins are needed for every_coin_pair. They are cut through guard_v9g by testlab/keeper/make_real_cut.py, which is what the ask's "a parquet table cut from the one big table through guard_v9g" means.

Source:
- The requester's words, ASK.md line 10: "Generic: any coins, any readings named by the caller", and line 1: "events of stream A ... window and lag from the caller".
- The standard method the ask names: event coincidence analysis (Donges, Schleussner, Siegmund and Donner 2016, Eur. Phys. J. Special Topics 225, 471-487; pyunicorn EventSeries). It turns a continuous reading into an event series by marking every time step where the reading passes a threshold.
- The lab's own choice for the same question on rule_sweep: the owner's owner choice 3, "one reading at or above a level, or at or below it".
- The owner's yes for this tool (ASK.md line 16), which covers standard methods.
- The REAL GATE, .
Why the other readings are worse:
- Boolean columns only: the tool could not run on any real store as it is, and the REAL GATE forbids a hand-made event table.
- A quantile threshold: it would read the whole table to set the level, which is a look across all the days.
- Only crossings as events: this is not the ECA standard, and the burst-keeping null already handles runs of event minutes.
- Importing the guard in-process: this contradicts the contract's own words. Reading ALLOWED_DAYS.parquet directly would bypass the guard the ask names.
Nothing here changes the owner's goal: the days, coins and money are untouched.

What to do:
- builder (B5):
  - In answers.toml, change command (the stream form, the guard sentence of item 2, and the pyunicorn sentence taken out), input (the event columns become readings with an optional level) and the claims to match.
  - Add a decisions.toml entry "what an event is" with value = item 1 and source (ECA standard method), and say lab precedent rule_sweep D1.
  - Set real_sample as in item 4.
  - Then go through B6 (ARCHITECTURE.md: stream parsing and the guard child) and J1 as the keeper asks.
- tester (T2), after that: the test_real_* tests run the tool on the real cut(s) with streams given by a reading and a level, using columns that are really in the cut. Read the names from the real_sample receipt real_sample_schema.parquet; do not guess them. They also touch the guard's day edge. Add one known test with hand-made 0/1 series where the coincidence rate is worked out by hand, one with a bare boolean column, and one refusal test with a planted guard that leaves out one coin-day.
