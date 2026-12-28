# lead_lag: tool card (LEAD_LAG_V1_1)

## What it does
For the pairs of series the caller names, compute the "Cross-correlation of one-minute (or finer, as the table allows) moves at lags the caller names, per month and per half of the span, with the lag of the peak", and write it to parquet as "one row per pair, lag and month; one row per pair with the peak lag and its stability across months", plus "one receipt in the lab's shape (testlab/tools/receipt)" (ask, lines 1 and 12-13).

## Command
`testlab/.venv_analysis/bin/python -B ${HOME_DIR}/volat_release/TestLab/lead_lag/LEAD_LAG_V1_1/src/lead_lag.py --input IN.parquet --coin COL --time COL --pairs A,B[;A,B...] --lags L1,L2,... --step SECONDS --move pct|diff --guard GUARD.py --out OUT_DIR (ask: lags the caller names, one-minute or finer moves as the table allows, generic any coins and any readings named by the caller, runs in the analysis env testlab/.venv_analysis, input a parquet table cut from the one big table through guard_v9g. A series is named coin:column, a pair is leader series then follower series, decisions.toml. --step is the time step of the moves in seconds, 60 for one minute, the caller gives it, no default. --move says whether a move is the relative change or the difference of the reading, the caller gives it, no default. --guard is the path of guard_v9g, run as its own command through subprocess, never imported, so a test can give it a planted guard)`

## Inputs
IN.parquet: one parquet table cut from the one big table (ask: read with ONE_PLACE/code/one_table_v0_1.py, the caller cuts it, this tool keeps no copy of its own). Columns: --coin names the coin column (text), --time names the time column (UTC timestamp, one row per coin per step), and each column named in a series of --pairs is a numeric reading (float, the unit is the reading own unit); other columns are not read. Before any move is worked out, every coin-day of the input (coin, UTC date of --time) is given to the guard, and any time on or after 2026-06-01 UTC is refused by the tool itself; a disallowed day stops the run with an error (ask). The input is only read, never changed

## Outputs
OUT_DIR/lags.parquet: one row is one pair, one lag and one period (ask: one row per pair, lag and month, per month and per half of the span): leader, follower, lag (in steps, a positive lag means the leader moves first), period_kind (month or half), period (YYYY-MM for a month, first or second for a half), n (number of step times where both moves exist), corr (Pearson correlation of the leader move at time t with the follower move at time t plus lag times step, polars pl.corr, null when n is below 2). OUT_DIR/peaks.parquet: one row is one pair (ask: one row per pair with the peak lag and its stability across months): leader, follower, peak_lag, peak_corr (over the whole span), n_months, months_at_peak, stability (months_at_peak divided by n_months), first_half_peak_lag, second_half_peak_lag. What a move is, which lag is the peak and what stability is: decisions.toml. A run that is refused (a disallowed day, a time on or after 2026-06-01, a named column missing or not numeric, a series coin not in the input, no --lags, --step or --move) writes no lags or peaks file, only the receipt with result FAIL and the error text, and exits non-zero  Key columns: lags.parquet: leader, follower, lag, period_kind, period. peaks.parquet: leader, follower. Receipt: the lab receipt shape, written by the receipt tool run as its own command (ask: plus one receipt in the lab's shape, testlab/tools/receipt): tool, tool_fp, check (lead_lag), input_fp of the input table, pass_line, pass_line_utc, started_utc, result, n_cases, n_pass, n_fail, run_s, written_utc. n_cases = the pairs, n_pass = the pairs given a peak lag, n_fail = n_cases - n_pass; result PASS when every coin-day was allowed and both files were written, else FAIL (decisions.toml).

## Limits
Real days: yes: the coin-days of the table the caller gives, cut from the one big table, only the 116 allowed coin-days Oct 2025 - Mar 2026 that guard_v9g allows (look-back and look-forward included), nothing from 1 Jun 2026 on (ask). Imports: polars,pyarrow,subprocess,argparse,sys. Mutation survivors: lead_lag.x_check_days__mutmut_9 // lead_lag.x_moves__mutmut_6 // lead_lag.x_read_input__mutmut_65 // lead_lag.x_read_input__mutmut_71 // lead_lag.x_read_input__mutmut_78 lead_lag.x_read_input__mutmut_71: equivalent, split on colon then index 0 gives the same coin with or without maxsplit 1

## Tests
tests/ (pytest). Pass lines: {"tests": "every test passes", "coverage": "every line of src/ is run by a test (100%)", "planted_faults": "every planted fault is caught, or named with its reason", "speed": "the tester's speed test passes", "chance": "on shuffled input the judge sits at its chance line (when the tool has one)", "real_days": "the verdict on real days passes in both halves; a FAIL stays a FAIL"}. Judge: tests.

## How to change
A change is a new edition through the test lab's keeper and release_testlab.py; never edit an installed edition.

## Owner
the owner (asked 7 Dec 2026). Built by builder4, tested by tester6,
kept by the TESTLAB seat.
