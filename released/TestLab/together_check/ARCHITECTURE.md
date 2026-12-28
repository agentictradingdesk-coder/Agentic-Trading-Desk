# ARCHITECTURE: together_check V0.1 (BUILDER8, 7-8 Dec 2026; status: REGISTERED at B8, equal to the code)

## 1. Identity
| field | value |
|---|---|
| tool | together_check (testlab/tools/together_check), V0.1, test lab, owner seat BUILDER8, status registered at B8 |
| reviewers | tester T2-T3, judge J1 = tests, verdict V1, fresh trial X1 (testlab/keeper/flow.toml) |
| asked by | ASK.md (analysis shelf); lab owner rulings together_check_1 to _4 (testlab/rulings/) |
| related | wraps pyunicorn EventSeries; loads guard_v9g in one child process; runs testlab/tools/receipt as its own command |

## 2. Purpose and scope
2.1 Question: do events of stream A follow events of stream B within a window more often than chance, against a null that keeps the bursts (ASK.md line 1).
2.2 Not done: no rate of its own (pyunicorn gives it), no Poisson null, no window, lag, level, coin or reading chosen by the tool, no day outside the guard, no copy of the data, no text report, no return after costs (SCOPE.md; decisions.toml).
2.3 Users: a lab member or check runs the one command on a table it cut, then reads OUT_DIR/together.parquet and the receipt.
2.4 Done: proven at T3, receipt receipts/receipts.parquet (known answers 60 of 60, random inputs, recount 2 of 2, speed, chance 2 of 2, 100% lines, 60 planted faults with 3 survivors named); proven at V1, receipt receipts/receipts.parquet (real_first and real_second score 1.0, line 1.0); proven at X1, receipt receipts/receipts.parquet (a fresh agent ran the command, PASS, exit 0).

## 3. Requirements (each proven at T3, receipt receipts/receipts.parquet, by the locked tests in tests/)
| id | the tool does |
|---|---|
| F0 | parse_stream: each stream of --a and --b is COL>=LEVEL, COL<=LEVEL or a bare COL; event_mask: an event is a reading at or above (at or below) the level, or true/1 in a bare boolean or 0/1 column; a null reading is no event (ruling 1 item 1) |
| F1 | settings, read_input, check_days refuse before any event is used: a missing argument, a bad null/pairing/gaps word, draws below 1 or not whole, a window or lag not whole minutes at or above 0, a stream in no allowed form, a missing column, a bare COL not boolean or 0/1, a level on a non-numeric column, a time column neither timestamp nor integer, a time at or after 2026-06-01 UTC (CUTOFF_S 1780272000), a guard-disallowed coin-day, no guard answer, pyunicorn not importable, an OUT_DIR already holding together.parquet or the draft |
| F2 | scan: coin pairs from --pairing (same_coin: each coin with itself; every_coin_pair: every ordered pair); pair_rows: every A stream with every B stream, every window, every lag (rulings 2 item 2, 3 item 2) |
| F3 | trigger_hits: coincidence_rate is the second value of pyunicorn EventSeries.event_coincidence_analysis(A, B, window, lag=lag), the trigger rate of A following B (rulings 2 item 1, 3 item 1); n_kept: n_b_events is its denominator, the B events left after the package's end cut (ruling 4); pooled: over several series the hits and denominators are summed |
| F4 | surrogates: --null shift = one circular whole-minute offset per series, the pushed minutes come back at its start, nothing wraps across a gap (ruling 2 item 3, ruling 3 item 3); --null hour = A shuffled within the same UTC hour of day of the same series; B never moved; one numpy Generator seeded by (--seed, pair number, A stream index) |
| F5 | null_stats: null_rate = mean of the draws, null_spread = sample sd with ddof 1 (empty for one draw), share_at_or_beyond = draws at or above the rate / draws |
| F6 | a pair with no kept B event: n_b_events 0, coincidence_rate, null_rate, null_spread, share_at_or_beyond empty |
| F7 | a refused run writes no together.parquet, only a FAIL receipt, stderr "REFUSED: <why>", exit 2 or 3 |
| F8 | write_receipt: one receipt through the receipt tool run as a command; n_cases = rows, n_pass = rows with a rate, n_fail the rest |
Non-functional: same rows in the same order on a re-run with the same --seed, proven at T3, receipt receipts/receipts.parquet; 1 core; speed: the tester's speed test, proven at T3, receipt receipts/receipts.parquet.
Constraints: testlab/.venv_analysis with pyunicorn 1.0.0 (ruling 1 item 3). Real sample: testlab/real_cases/cuts/CUT_SOL_20251014.parquet; test_real_* 2 passed, proven at T3, receipt receipts/receipts.parquet.
Owner laws: RULES.md R1-R7, R9, R11-R14; lessons CL01-CL05, TL01, TL05, L-008-L-010 (set at B2).

## 4. Context
caller cuts IN.parquet from the one big table -> together_check -> one guard child (sys.executable -B -c GUARD_CHILD, loads guard_v9g from --guard by importlib spec_from_file_location, reads the coin-days as JSON on stdin, writes the disallowed ones as a JSON list on stdout) -> pyunicorn EventSeries -> OUT_DIR/together.parquet; one-row draft OUT_DIR/together_check_draft.parquet -> receipt tool -> OUT_DIR receipt, draft removed. Contracts: answers.toml; receipt DRAFT_SCHEMA in testlab/tools/receipt/src/receipt.py.

## 5. Data
5.1 Inputs: IN.parquet, read only, only the named columns: --coin (cast to text), --time (a timestamp cast to int64 unix seconds, or int64 unix seconds as stored, the minute's end), the columns of the --a and --b streams. --guard: path of guard_v9g (a module with ALLOWED_CD; ruling 1 item 2).
5.2 Outputs: OUT_DIR/together.parquet, schema OUT_SCHEMA: coin_a, coin_b, stream_a, stream_b (string), window, lag, n_b_events (int64), coincidence_rate, null_rate, null_spread, share_at_or_beyond (float64); key coin_a, coin_b, stream_a, stream_b, window, lag; rows in the order coin pair, A stream, B stream, window, lag; one receipt in OUT_DIR.
5.3 Time: a coin-day = coin and the UTC date of (time - 1 s), the guard's day edges (d0, d0 + 1 day]; every coin-day guarded in one child call before use; the hour null uses the hour of (minute end - 60 s); receipt times in whole seconds (timestamp[s, UTC]).
5.4 Empty and refused: no kept B event gives empty rates, never zero; a refusal writes only the FAIL receipt and the error text.

## 6. Design
6.1 Functions in src/together_check.py (the only file of src/):
| layer | functions |
|---|---|
| L5 arguments | parse_args (every flag optional to argparse, so a missing one is refused with a receipt), whole_list, parse_stream, settings |
| L2 readers | event_mask, read_input (pq.ParquetFile.read with named columns), check_days (cut-off, then the guard child) |
| L3 compute | segments (--gaps fill: one grid first to last minute; stretch: each run of back-to-back minutes both coins have), lookup, on_grid (a missing minute is no event), n_kept, trigger_hits (the only pyunicorn call), pooled, surrogates, null_stats, pair_rows, scan |
| L4 writers | write_new (exclusive create, never overwrites), fingerprint (sha256, 16 hex), find_lab_tool (searches above the code and the working folder), write_receipt |
| L5 entry | run (refusals, then scan and the one table), main (exit codes, the FAIL receipt) |
6.2 Flow: parse_args -> settings -> pyunicorn import check -> OUT_DIR not taken -> read_input -> check_days -> scan (per coin pair: segments, then per A stream the draws, per B stream, window, lag: pooled on the real series and on each draw, null_stats) -> write_new -> write_receipt.
6.3 Quantity register:
| quantity | defined in | source |
|---|---|---|
| event | parse_stream, event_mask | decisions.toml what an event is (ruling 1) |
| coincidence_rate, n_b_events | trigger_hits, n_kept, pooled | decisions.toml which rate (rulings 2, 3, 4) |
| pair | scan, pair_rows | decisions.toml what a pair is (rulings 2, 3) |
| series and gaps | segments, on_grid | decisions.toml minutes and missing minute |
| null draw | surrogates | decisions.toml the null that keeps the bursts, shift end (rulings 2, 3) |
| null_rate, null_spread, share_at_or_beyond | null_stats | decisions.toml null rate, spread, share |
| receipt counts, result, pass line | run, write_receipt, PASS_LINE | decisions.toml receipt counts and result |
6.4 One process; two children through subprocess: the guard child (once per run, every coin-day in one call) and the receipt tool; no threads.
6.5 Exit: 0 written; 2 a bad argument or input (or --out not given, then no receipt); 3 a disallowed day, a time past the cut-off, an output name taken, or the guard or receipt tool failed.
6.6 The table is read once with the named columns; series are numpy bool arrays per coin pair and series.
6.7 Extension N/A: "Keep it small" (ASK.md line 13).

## 7. Interfaces
The card's one command: testlab/.venv_analysis/bin/python -B testlab/tools/together_check/src/together_check.py --input IN.parquet --a A1,A2 --b B1,B2 --window W1,W2 --lag L1,L2 --null shift|hour --pairing same_coin|every_coin_pair --gaps stretch|fill --draws N --seed S --coin COL --time COL --guard GUARD.py --out OUT_DIR (ask: window and lag from the caller, a null that keeps the bursts by shift whole waves in time or shuffle within the same hour of day, runs in the analysis env testlab/.venv_analysis, input a parquet table cut from the one big table through guard_v9g, generic any coins and any readings named by the caller. --a and --b each take a comma list of streams, a stream written COL>=LEVEL, COL<=LEVEL or a bare COL (lab owner ruling 1 item 1, decisions.toml what an event is), for example --a ret_1m>=0.004 --b oi_change<=-0.002; the level is the caller choice, as window and lag are. Window and lag in whole minutes. --pairing and --gaps have no default: the ask does not say which coins are paired or how a missing minute counts, so the caller names them, as it names window and lag, see decisions.toml. --draws and --seed fix the null draws so a re-run gives the same rows. --guard GUARD_V9G.py: the tool starts one child process with its own interpreter (sys.executable); the child loads guard_v9g from the path given with importlib.util.spec_from_file_location and answers for each coin-day of the input whether it is in the guard ALLOWED_CD, as JSON on stdout; the main process never imports the guard, so the guard open-log hook and its OPENLOG_V9 writes stay in the child; the tool still refuses any time on or after 2026-06-01 itself (lab owner ruling 1 item 2). pyunicorn is installed in testlab/.venv_analysis (lab owner ruling 1 item 3))
Stdout on success: the receipt tool's output, then the path of together.parquet. TOOL.json N/A: the lab card holds the command.

## 8. Implementation
Python 3.11 in testlab/.venv_analysis. Imports in the code: argparse, datetime, hashlib, json, re, subprocess, sys, time, pathlib (standard library), numpy, pyarrow, pyarrow.parquet; pyunicorn.eventseries imported inside run (the check) and trigger_hits (the call). R13: with for every open, no bare except, no machine path, -B, ruff and pyright clean (proven at B7, receipt receipts/receipts.parquet).

## 9. Where everything is placed
Home testlab/tools/together_check: ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml, src/together_check.py, tests/, proof/, receipts/. Outside: IN.parquet and OUT_DIR from arguments; no caches.

## 10. Settings
N/A: all arguments (R7, R13).

## 11. Running it on the Mac
N/A: run directly in the lab with the command of section 7.

## 12. Tests
Tester's locked tests: tests/conftest.py, test_together_check.py, test_ruling2.py, test_ruling3.py, test_extra_t2_main_all.py, test_extra_t3_lines.py, test_extra_t3_survivors.py; all levels proven at T3, receipt receipts/receipts.parquet. Survivors named by the tester (event_mask nan argument, two strict=None zips of equal-length lists), proven at T3, receipt receipts/receipts.parquet.

## 13. Release and install
N/A: test lab tool; B8 registers it in the lab's tools index.

## 14. Operations
Watch the exit code and the receipt result. Runbook: the command of section 7.

## 15. Safety
Reads the input only; never changes raw data; refuses any day the guard disallows and any time from 2026-06-01; writes only in OUT_DIR, never overwrites (open "xb").

## 16. Documents of the tool
ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml, proof/real_schema_receipt_has_no_minute_t.py (B7 dispute).

## 17. Decisions (each in decisions.toml with its source)
| id | decision | source |
|---|---|---|
| D0 | event: COL>=LEVEL, COL<=LEVEL or bare boolean/0-1 COL, level from the caller |, ruling 1 |
| D1 | coincidence rate = pyunicorn trigger rate of A following B, taumax = window, lag = lag; n_b_events its denominator | same, rulings 2, 3, 4 |
| D2 | coin pairing is the caller's --pairing; every A stream with every B stream | same, rulings 2, 3 |
| D3 | gaps are the caller's --gaps, no default | same |
| D4 | null shift circular inside each series, or hour (same UTC hour), B fixed, seeded | same, rulings 2, 3 |
| D5 | null mean, sample sd, share at or above | same |
| D6 | disallowed day or time from 2026-06-01 stops the run | same |
| D7 | no return after costs | same |
| D8 | receipt counts, result and pass line | same |

## 18. Words used
stream: COL>=LEVEL, COL<=LEVEL or a bare COL. event: a minute where the reading is at or above (at or below) the level, or true or 1 in a bare column. pair: (coin of A, coin of B, stream A, stream B). window: taumax in minutes. lag: minutes after a B event where the window starts. null draw: one burst-keeping move of A. share at or beyond: draws with a rate at or above the real rate, over draws.

## 19. Risks, open questions, what to revisit
| item | kind | status |
|---|---|---|
| guard child and its OPENLOG_V9 writes inside the sandbox | risk | the keeper runs test_real_* and V1 outside the sandbox; proven at V1, receipt receipts/receipts.parquet |
| trigger or precursor rate | question | closed by rulings 2 and 3: trigger, B as trigger |
| which A stream goes with which B stream | question | closed by rulings 2 and 3: every A with every B |
| shift null at the series end | question | closed by rulings 2 and 3: wrap round inside the series |
| exit codes | question | closed in the code: 2 bad argument or input, 3 day, cut-off, output taken, guard or receipt tool failed |
| B4 import list (pyunicorn, numpy, pyarrow, subprocess) is shorter than the standard modules the code uses | revisit | standard library only; ruff and pyright clean at B7 |

## 20. Release checklist
N/A: not released; the keeper's steps stand in for it.
