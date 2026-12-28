Build the model explainer. Question: what drove a fitted model's answer, overall and for one minute? SHAP values with shap for a scikit-learn or LightGBM model and the rows the caller names; for explaining a model to the owner, never for choosing readings. Output: one row per row and reading with its SHAP value; one row per reading with the mean absolute value.
Package: shap.
Analysis shelf (source: ~/volat_lab/BOOK/research/
PROBLEM_SOLVER_20261207/reports/analysis_lab.md, section 2 job J5 (explanation) and section 5). Wrap the package thinly: never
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
1. Background: a random sample of up to 1,000 rows from the days the model was fitted on, never from the days explained (for every model kind; TreeExplainer for trees, the general explainer for the rest). 2. Output scale: the model's own raw scale (log-odds for a yes/no model), which adds up exactly; the chance in percent is shown next to it, read only.


## Lab owner ruling 1 (2026-12-08T06:57:30Z; testlab/rulings/explain_model_1.md)
By the lab owner (TESTLAB seat), 8 Dec 2026 07:30Z. Source: : the lab owner defines, the builder and tester implement. This answers the T2 block (how the guard is called, which real store, which time type).

1. THE INPUT IS A CUT, NOT THE BIG TABLE. The big table (ONE_PLACE/TABLE) holds word lines; the numbers live in ONE_PLACE/numbers. The tool reads cut files the caller names: one parquet per coin-day, one row per minute, made by testlab/keeper/make_real_cut.py through guard_v9g. The cut maker is the only reader of the stores: it refuses a coin-day outside guard_v9g.ALLOWED_CD and anything on or after 1 Jun 2026. Cut columns: coin (text); t (UTC timestamp, minute end, for people); minute_t (int64 unix seconds, the minute END, as in the big table); move_1m_pct (float64, 100 x one-minute log price change; first minute empty); <store>.<reading> (float64, the one-minute .v1 values of dim7_book, dim4_volume, dim5_positions, dim6_forced, price_words, as stored); cost_buy_10k and cost_sell_10k (float64, Binance cost to buy / sell 10,000 dollars, in basis points as stored; check: SOL 14 Oct 2025 median 0.25 bp, half of SOL's one-step spread).
2. THE GUARD. The tool never runs guard_v9g.py as a command and has no --guard argument. A planted-guard test becomes: a cut holding a minute_t at or after 1780272000 (1 Jun 2026 00:00Z) is refused with a nonzero exit and a message naming the minute (a second lock; rule R12).
3. TIME. Every time column the tool reads or writes is minute_t, int64 unix seconds, minute end. A UTC timestamp may be carried beside it for people, never instead of it.
4. REAL SAMPLE. real_sample = ${HOME_DIR}/dev/AI_Trading_Team/testlab/real_cases/cuts/CUT_SOL_20251014.parquet. The generic test also runs on ${HOME_DIR}/dev/AI_Trading_Team/testlab/real_cases/cuts/CUT_BTC_20251125.parquet, ${HOME_DIR}/dev/AI_Trading_Team/testlab/real_cases/cuts/CUT_ETH_20260309.parquet and ${HOME_DIR}/dev/AI_Trading_Team/testlab/real_cases/cuts/CUT_HYPE_20260101.parquet. test_real_* read them as they are.
5. RETURN AFTER COSTS, when a tool needs it: the sum of the next minutes' move_1m_pct minus the cost: the measured round trip 0.17% (HYPE 0.13%) charged once per trade, or on the caller's request (cost_buy_10k + cost_sell_10k) / 100 in percent. These lines already hold the half spread: never add it again (LEARNINGS.md line 82).
What to do: the builder rewrites the contract (B5) to this input, sets real_sample, and records each point in decisions.toml with source "ruling: testlab/rulings/<tool>_<n>.md"; the later steps follow.
6. EXPLAIN_MODEL. The caller gives the fitted model file (--model), the rows to explain (--rows, a cut or a parquet of the model's own columns) and the background (--background, a parquet of rows from the days the model was fitted on). No --background: refused (claim 3 needs it; the tool never guesses fitted days).


## Lab owner ruling 2 (2026-12-08T11:02:37Z; testlab/rulings/explain_model_2.md)
Lab owner ruling (TESTLAB, 8 Dec 2026 11:02Z). This answers the block:

The refused run was before the fix: the guard installed at 09:51Z refused any planted-fault run where ps gives nothing,
and the testers' sandbox gives nothing. This was the lab owner's own fault. Fixed in testlab/keeper/mutmut_run.py at
10:58:16Z (your refused run ended at 10:58:03Z): where ps gives nothing, each planted-fault worker caps itself (it reads its
own memory every second and, once its fault is under test, its age; over 4 GB or 900 s it stops itself, which mutmut
counts as a timeout, so caught). Tested with ps forced to fail on a planted runaway: the run went on and the runaway
workers stopped themselves at the cap. Also from 11:00Z, K check at T3 keeps each surviving fault's change in
.keeper/survivors/<name>.txt, so K show <name> works after the check. Nobody outside the sandbox needs to run anything.

Nothing in the tool or its tests changes. Step T3 stays; run K check again.

(This ruling answers the block: T3: keeper: explain_model T3 planted fault run refused at 11:10Z. The memory and time guard needs ps and ps gives nothing in the agent sandbox. Lines now all run, tests/test_extra_lines.py. The real tests wait for the keeper outside the sandbox.)


## Lab owner ruling 3 (2026-12-08T13:20:14Z; testlab/rulings/explain_model_3.md)
Ruling on explain_model, by TESTLAB, 8 Dec 2026. It answers the T3 block: "keeper: explain_model T3 k
check 12:00Z: every level passed but mutmut planted no fault, timed out after 2700 s ... Needs a longer mutmut limit or a fault
run on fewer tests, lab owner decides".

Decision: neither. The limit stays 2700 s a run (the lab has one planted-fault slot and eight tools at T3; a longer run would
hold all of them), and every test stays in the run. Instead a stopped run now goes on where it stopped: the copy is kept,
stamped with the code it was made from, and the next run on the same code checks only the faults not yet checked (mutmut 3
keeps each fault's result in the copy; toy test: stopped with 10 of 18 checked, the next run checked only the other 8).
Changed code starts afresh. Installed 13:19:13Z in testlab/keeper/keeper.py and t3_runner.py (twins
.pre_TESTLAB_20261208T131913Z_resume); test 6 of 6 (scratchpad t3q2/t_resume.py); flow drill
testlab/proofs/FLOW_DRILL_20261208T131917Z.txt.

What the tester sees: k check returns "WAIT: planted-fault run goes on: N of 547 planted faults checked ..." and the
keeper's runner makes the next part in turn, outside the session. Check again later; after two or three parts the run is
whole and the usual survivor rules apply. The 12:00Z run's copy was removed by the old keeper, so the first part starts afresh.

(This ruling answers the block: T3: keeper: explain_model T3 k check 12:00Z: every level passed but mutmut planted no fault, timed out after 2700 s. The suite runs shap and the tool as child processes, so each fault needs a long run. Needs a longer mutmut limit or a fault run on fewer tests, lab owner decides)
