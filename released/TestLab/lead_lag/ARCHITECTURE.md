# ARCHITECTURE: lead_lag V0.1 (BUILDER7, 7 Dec 2026; made equal to the code at B8 by BUILDER4, 8 Dec 2026; status: REGISTERED)

## 1. Identity
| field | value |
|---|---|
| tool | lead_lag (testlab/tools/lead_lag), V0.1, test lab, owner seat BUILDER7, status DRAFT |
| reviewers | tester T1-T3, judge J1 (testlab/keeper/flow_one.toml) |
| asked by | the owner's analysis shelf (ASK.md); owner yes |
| related | runs guard_v9g and testlab/tools/receipt as their own commands |

## 2. Purpose and scope
2.1 Question: does one series move before another, by how much and is it stable (ASK.md line 1).
2.2 Not done: pick pairs, readings or lags; use an outside scan package (ask line 2); cut or copy the data; run on a disallowed coin-day or on anything from 1 Jun 2026 on; a return after costs (not needed, ask lines 10-11); a text document as output (SCOPE.md).
2.3 Users: the analysis shelf and any lab member run the one command and read lags.parquet and peaks.parquet; the tester's tests.
2.4 Done: the tester's tests pass in testlab/.venv_analysis, test_real_* included: a planted lag is found as the peak, the corr equals a hand count, a disallowed day stops the run with no output files (proven at T3, receipt receipts/receipts.parquet; test_real_* on the lab's own stores passed at B7 in the keeper's runner, receipt receipts/receipts.parquet).

## 3. Requirements
| id | the tool must |
|---|---|
| F1 | read only --coin, --time and the series columns of --input (answers.toml input) |
| F2 | give every coin-day (coin, UTC date of --time, the guard's day edges) to guard_v9g run as its own command, and refuse any time on or after 2026-06-01 UTC, before any move |
| F3 | work the move of each series at --step as --move says (decisions.toml) |
| F4 | corr of leader move at t with follower move at t plus k steps, for each caller lag k, per month and per half (polars pl.corr), with n |
| F5 | the peak lag over the whole span, in each month and each half (decisions.toml); stability = months_at_peak / n_months (Lab owner ruling 1, end of ASK.md) |
| F6 | write OUT_DIR/lags.parquet and OUT_DIR/peaks.parquet with the answers.toml columns |
| F7 | on any refusal write no lags or peaks file, only the receipt FAIL with the error, exit non-zero; never change an input, never overwrite an output |
| F8 | one receipt through the receipt tool run as its own command |
Non-functional: seconds to a minute per run on the 116 coin-days (R11); 1 core; same rows in the same order on a re-run; memory: the named columns only. Availability N/A.
Constraints: testlab/.venv_analysis; imports set at B4: polars, pyarrow, subprocess, argparse, sys.
Owner laws: RULES.md R1-R14; lessons CL01-CL05, TL01, TL05, L-007-L-009 (set at B2).

## 4. Context
IN.parquet (cut from the one big table) -> guard_v9g (each coin-day) -> [lead_lag] -> OUT_DIR/lags.parquet, OUT_DIR/peaks.parquet, receipt -> analysis shelf, tester. Contracts: answers.toml (B5); receipt DRAFT_SCHEMA in testlab/tools/receipt/src/receipt.py.

## 5. Data
5.1 Inputs (arguments, never copied): --input IN.parquet; --coin, --time column names; --pairs leader,follower as coin:column; --lags; --step seconds; --move pct or diff; --guard path; --out OUT_DIR. The --time column must be a parquet timestamp (refused otherwise) and is turned into int64 unix seconds inside the run (read_input); a missing or non-numeric series column, a missing coin, or a missing argument is refused before any output.
5.2 Outputs: lags.parquet key leader, follower, lag, period_kind, period; peaks.parquet key leader, follower (answers.toml).
5.3 Time: UTC throughout; a coin-day is (d0, d0+86400], the guard's day edge, so a step ending at 00:00 belongs to the day before; month from the UTC time.
5.4 Empty and refused: corr null when n is below 2; peak lag null when every corr is null; a refusal writes the error on stderr and the receipt FAIL only.

## 6. Design
6.1 Layers and functions (every function of src/lead_lag.py): class Refused (exit code and error text); L5 argument helpers parse_args, parse_pairs, settings (lags, step, move: the caller gives each, no default); L2 readers read_input (pyarrow ParquetFile, named columns only, then polars; time to int64 seconds), check_days (cutoff, then every coin-day with the guard's day edges to guard_v9g run as its own command through subprocess); L3 compute moves (join to the row one step earlier, no move across a gap), points (leader move at t beside follower move at t + lag x step, with month and half), corr_stats (n and pl.corr per group, corr null when n is below 2), peak (the lag with the largest non-null corr, a tie: the larger lag), scan_pair (one pair's lags rows and peaks row: month peaks, months_at_peak, n_months, stability, half peaks), scan (span midpoint, every pair, fixed schema, sorted); L4 writers write_new (exclusive create, never overwrite), fingerprint, find_lab_tool (receipt tool searched above the code and the working folder), write_receipt (draft, receipt tool as its own command, draft removed); L5 entry run, main.
6.2 Flow: main -> parse_pairs -> run (settings, output names free, read_input, check_days: refuse on any) -> scan (moves -> points -> corr_stats -> peak, per pair by scan_pair) -> write_new lags.parquet, peaks.parquet -> write_receipt PASS; on Refused: write_receipt FAIL, exit code.
6.3 Quantity register:
| quantity | defined in | source |
|---|---|---|
| move | moves | decisions.toml series, pair, move |
| corr, n | corr_stats (polars pl.corr) | decisions.toml lags and sign |
| period | points, scan_pair | decisions.toml month and half |
| peak_lag, peak_corr | peak | decisions.toml lag of the peak |
| stability, months_at_peak, n_months | scan_pair | Lab owner ruling 1 (end of ASK.md), decisions.toml |
6.4 One process; children for the guard and the receipt tool through subprocess; no threads.
6.5 Exit codes: 2 bad or missing input or argument; 3 a disallowed day, a time on or after the cutoff, output exists or receipt tool fails; 0 written, paths on stdout.
6.6 Only the named columns are read; one pass per lag.
6.7 Rows sorted by leader, follower, lag, period_kind, period; fixed columns and types; no wall clock in the parquet files.
6.8 Extension N/A: one job.

## 7. Interfaces
7.1 The command (answers.toml, word for word):
testlab/.venv_analysis/bin/python -B testlab/tools/lead_lag/src/lead_lag.py --input IN.parquet --coin COL --time COL --pairs A,B[;A,B...] --lags L1,L2,... --step SECONDS --move pct|diff --guard GUARD.py --out OUT_DIR (ask: lags the caller names, one-minute or finer moves as the table allows, generic any coins and any readings named by the caller, runs in the analysis env testlab/.venv_analysis, input a parquet table cut from the one big table through guard_v9g. A series is named coin:column, a pair is leader series then follower series, decisions.toml. --step is the time step of the moves in seconds, 60 for one minute, the caller gives it, no default. --move says whether a move is the relative change or the difference of the reading, the caller gives it, no default. --guard is the path of guard_v9g, run as its own command through subprocess, never imported, so a test can give it a planted guard)
7.2 TOOL.json N/A.

## 8. Implementation
Python in testlab/.venv_analysis; polars for shift, group by and pl.corr, pyarrow for the read and write (B4); no own correlation math. R13: with for every open, no bare except, no machine path, lab tools found by searching folders above the code and the working folder, -B, ruff and pyright clean. Shared code N/A (shared base empty, B3).

## 9. Where everything is placed
Home testlab/tools/lead_lag: ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml, src/, tests/. Outside: inputs and OUT_DIR from arguments; no caches.
Files of src/: src/lead_lag.py (the whole tool, every function in 6.1).

## 10. Settings
N/A: all arguments (R7, R13).

## 11. Running it on the Mac
N/A: run directly in the lab.

## 12. Tests
The tester's tests at T2, test_real_* on the real_sample stores with the guard's day edge. Proof of meaning (B3 proof row): a follower that is the leader shifted by a known lag plus noise gives that lag as the peak; a corr against a hand count; two independent series give no stable peak. Guards: paths at B7 level 1, mutants at T3. Change gate N/A.

## 13. Release and install
N/A: test lab tool; B8 registers it.

## 14. Operations
Watch the exit code and the receipt. Runbook: the section 7 command, once the tests pass.

## 15. Safety
Inputs read only; never overwrites; writes only in OUT_DIR; nothing from 1 Jun 2026 on.

## 16. Documents of the tool
ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml.

## 17. Decisions (each in decisions.toml)
| id | decision | source |
|---|---|---|
| D1 | series coin:column, pair leader then follower, move at --step as --move says | |
| D2 | caller lags in steps; positive lag = leader first | |
| D3 | month = UTC month; halves split at the span midpoint | |
| D4 | peak lag = the lag with the largest corr | |
| D5 | a disallowed day or a time from 1 Jun 2026 stops the run | |
| D6 | no return after costs | |

## 18. Words used
series: one reading column for one coin. pair: leader series, follower series. move: change of the reading over one step. lag: steps the follower move is taken after the leader move. peak lag: D4. period: a UTC month or a half of the span.

## 19. Risks, open questions, what to revisit
| item | kind | who |
|---|---|---|
| stability across months: settled by Lab owner ruling 1 (months_at_peak / n_months, end of ASK.md) | settled | lab owner |
| a tie between two lags at the peak: the code takes the larger lag (peak sorts corr then lag, descending); B5 had proposed the smallest | question, no owner source | judge |
| receipt n_pass, PASS/FAIL rule and pass_line text (n_pass = pairs given a peak lag, as coded in run and write_receipt) | question, no owner source | judge |
| guard_v9g cannot import in a sandbox that refuses its OPENLOG_V9 write; the keeper runs test_real_* outside the sandbox (Lab owner rulings 2 and 3) | risk, handled by the keeper | keeper |
| the --time column must be a timestamp: a store with int64 seconds is refused (read_input) | limit | caller |

## 20. Release checklist
N/A: not released; the keeper's steps stand in for it.
