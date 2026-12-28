# ARCHITECTURE: chance_stability V0.1 (BUILDER, 8 Dec 2026; status: DRAFT)

## 1. Identity
| field | value |
|---|---|
| tool | chance_stability (testlab/tools/chance_stability), V0.1, test lab, owner seat BUILDER, status DRAFT |
| reviewers | tester T1-T3, judge J1 (testlab/keeper/flow.toml) |
| asked by | ASK.md, with lab owner rulings 1 and 2 (testlab/rulings/chance_stability_1.md, _2.md) |
| related | runs testlab/tools/passline_ledger (count of tries N) and testlab/tools/receipt as their own commands; reads the real cuts of testlab/real_cases/cuts as stored |

## 2. Purpose and scope
2.1 Question: is a result "rare against chance, with every try counted", and does it "hold across time and coins" (ASK.md lines 1-2).
2.2 Not done: typing N by hand, its own receipt shape, a text document as output, a table tied to one study, draws that change from run to run, anything beyond this check (SCOPE.md).
2.3 Users: a lab check runs the one command on its events table (for example real cuts) and reads chance_stability.parquet and the receipt.
2.4 Done: on planted tables p_chance, p_corrected, every split and every slice chance mean equal a separate recount; a planted strong effect gives p_chance = 1/(m+1); the same seed gives the same file; a shuffle keeps each event in its own coin and day; no N gives zero rows, a FAIL receipt and a non-zero exit; test_real_ runs on the real_sample cuts pass.

## 3. Requirements
| id | the tool must (tests: tester, T2) |
|---|---|
| F1 | read N as n_tries of the given check and question from the passline_ledger count command, never from an argument |
| F2 | measure = mean of the result column, or share of true (or 1) results, over the events |
| F3 | draw m chance event sets by clock (same clock time, other day, same coin) or shuffle (within each coin and day), from one numpy default_rng(seed) |
| F4 | p_chance = (b+1)/(m+1), b the draws at or beyond the observed value on the given side |
| F5 | p_corrected = min(1, N x p_chance) |
| F6 | split rows by month, coin and half, each with n_events, measure, its own chance_mean from m draws inside that split only, and same_side against that own chance_mean (ruling 2) |
| F7 | summary row: observed, draws, the whole-table chance_mean, p_chance, n_tries, p_corrected, share_months_same_side, share_coins_same_side (over splits at or over the minimum), largest_coin, largest_coin_share |
| F8 | read the table as stored: int64 seconds or timestamp time, event as a column or a NAME>VALUE / NAME<VALUE rule, guard day edges, empty results left out, a time at or after 1780272000 refused |
| F9 | one receipt through the receipt tool run as its own command; no N: zero-row file, FAIL receipt, non-zero exit |
Non-functional: 1 core; same seed gives the same rows in the same order; plain types (string, int64, float64, bool). Speed: one read of the named columns of all tables in one call (R15); draws are numpy index arrays, no Python loop over rows; seconds for the four real cuts and m = 1000 (R11, the tester's speed test sets the line).
Constraints: testlab/.venv; imports set at B4: numpy, pyarrow, subprocess, sys, argparse.
Owner laws: RULES.md R1-R5, R7-R15, R15b, R16 and lessons CL01-CL05, TL01-TL03, TL05.

## 4. Context
TABLE.parquet files and LEDGER.parquet (arguments) -> [chance_stability] -> OUT_DIR/chance_stability.parquet and a draft -> receipt tool -> OUT_DIR receipt. LEDGER.parquet is read only through the passline_ledger count command. Contracts: answers.toml; receipt DRAFT_SCHEMA in testlab/tools/receipt/src/receipt.py.

## 5. Data
5.1 Inputs: --table (one or more parquet), columns named by --time-col (int64 unix seconds such as minute_t, the minute end, or a timestamp of any unit), --coin-col (text), --result-col (float64 for mean; bool or 0/1 for share), --event (a bool or 0/1 column, or NAME>VALUE / NAME<VALUE on a column); --ledger parquet; --check, --question text; --observed float; --side above or below; --draw clock or shuffle; --draws, --seed int. Read only, never copied.
5.2 Outputs: chance_stability.parquet columns split, value, n_events, measure, chance_mean, same_side, observed, draws, p_chance, n_tries, p_corrected, share_months_same_side, share_coins_same_side, largest_coin, largest_coin_share (summary fields empty on split rows); receipt draft and receipt in OUT_DIR.
5.3 Time: UTC. Time is turned to int64 seconds once. Day = guard edge (d0, d0+86400]: d0 = floor((t-1)/86400) x 86400, clock = t - d0 in (0, 86400], month = month of d0. Receipt times in whole seconds.
5.4 Empty and refused: rows with an empty result dropped before anything; a split under the minimum (no event, or no non-event moment) has same_side empty and is left out of the shares; no N gives zero rows and FAIL (exit 3); a missing column, bad argument, bad --event text, unreadable table or a time at or after 1780272000: message on stderr, nothing written, exit 2.

## 6. Design
6.1 Layers: L1 settings N/A (all arguments, R7, R13); L2 readers read_tables (one pyarrow read of the named columns), event_mask, read_n_tries (subprocess); L3 compute day_clock, measure, draw_clock, draw_shuffle, chance_share, correct, slice_rows, coin_share (no writes); L4 writers write_rows, write_receipt (subprocess; never overwrite); L5 main.
6.2 Flow: main -> read_n_tries -> read_tables -> event_mask, drop empty results -> day_clock -> whole-table draws -> chance_share, correct -> for each month, coin, half: draws inside that slice -> slice_rows -> coin_share -> write_rows -> write_receipt.
6.3 Quantity register:
| quantity | defined in | source |
|---|---|---|
| event, rows that count | event_mask | decisions.toml how the event is given, which rows count |
| day, clock, month | day_clock | decisions.toml the day and clock time of a moment |
| measure | measure | decisions.toml the measure |
| chance draw | draw_clock, draw_shuffle | decisions.toml the clock draw, the shuffle draw, the seed |
| p_chance | chance_share | decisions.toml at or beyond the observed value |
| p_corrected | correct | decisions.toml corrected for N tries |
| slice chance_mean, same_side, minimum | slice_rows | decisions.toml the chance draws of a slice, on the same side, the minimum rows |
| largest_coin_share | coin_share | decisions.toml the largest share carried by one coin |
| receipt counts, result | write_receipt | decisions.toml receipt counts and result |
6.4 One process; children for passline_ledger and the receipt tool through subprocess; no threads.
6.5 Exit codes: 2 bad input; 3 no N in the ledger or a child tool fails; 0 written.
6.6 Tables read once into numpy arrays; each draw is an index array; a slice's draws run the same draw function on the slice's row indices.
6.7 Same output: one default_rng(seed), draws in a fixed order (whole table, then slices in row order); rows sorted (decisions.toml row order); no wall clock in the parquet.
6.8 Extension N/A: "Keep it small" (ASK.md line 9).

## 7. Interfaces
The answers.toml command: testlab/.venv/bin/python -B testlab/tools/chance_stability/src/chance_stability.py --table TABLE.parquet [--table TABLE2.parquet ...] --time-col NAME --coin-col NAME --result-col NAME --event NAME|NAME>VALUE|NAME<VALUE --measure mean|share --observed VALUE --side above|below --draw clock|shuffle --draws M --seed S --ledger LEDGER.parquet --check NAME --question ID --out OUT_DIR. TOOL.json N/A: the lab card holds the command.
The card's one command, word for word (answers.toml command):
testlab/.venv/bin/python -B testlab/tools/chance_stability/src/chance_stability.py --table TABLE.parquet [--table TABLE2.parquet ...] --time-col NAME --coin-col NAME --result-col NAME --event NAME|NAME>VALUE|NAME<VALUE --measure mean|share --observed VALUE --side above|below --draw clock|shuffle --draws M --seed S --ledger LEDGER.parquet --check NAME --question ID --out OUT_DIR (ask: the table, the measure and its observed value, how to draw chance events, the number of draws, N read from the pass-line ledger never typed by hand, the same seed gives the same draws, generic. Every name and path is an argument, R7 and R13. N comes from the passline_ledger count command run as its own command through subprocess, and the receipt from the receipt tool the same way, never imported, research row lab_tools)

## 8. Implementation
Python 3.11, numpy, pyarrow (B4). R13: with for every open, no bare except, no machine path, sibling tools found by searching folders above the code and the working folder, -B, ruff and pyright clean. Shared code N/A (shared base empty).

## 9. Where everything is placed
Home testlab/tools/chance_stability: ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml, src/chance_stability.py, tests/. Outside: tables, ledger and OUT_DIR from arguments; no caches, no copies (R16).

## 10. Settings
N/A: all arguments (R7, R13).

## 11. Running it on the Mac
N/A: run directly in the lab.

## 12. Tests
Tester's tests at T2 on planted tables with the real_sample schema, and test_real_ on the real cuts (real_sample in answers.toml); proof: separate recount, planted strong effect, same-seed equality, shuffles kept in coin and day, null calibration, the guard day edge (a moment at 00:00:00 in the day before).

## 13. Release and install
N/A: test lab tool; B8 registers it.

## 14. Operations
Watch the exit code and receipt. Runbook: the command of section 7.

## 15. Safety
Inputs only read; never overwrites; writes only in OUT_DIR; refuses times from 1 Jun 2026 on (R12).

## 16. Documents of the tool
ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml.

## 17. Decisions (each in decisions.toml with the same source)
| id | decision | source |
|---|---|---|
| D1 | the table holds every candidate moment; the event marks the real ones | ruling 1 |
| D2 | event as a bool/0-1 column or a NAME>VALUE / NAME<VALUE rule | ask line 2 |
| D3 | rows with an empty result are left out | ask line 2 |
| D4 | day, clock and month by the guard day edges | ask line 4 |
| D5 | clock draw: same coin and clock time on a random other day | ask line 3 |
| D6 | shuffle draw: random rows of the same coin and day, no replacement | ask line 4 |
| D7 | measure: mean, or share of true results, over the events | ask line 3 |
| D8 | p_chance = (b+1)/(m+1) on the side given | ask line 5 |
| D9 | p_corrected = min(1, N x p_chance) | ruling 1 |
| D10 | splits: month, coin, halves at the midpoint of first and last event time | ask line 6 |
| D11 | same side: against the slice's own chance mean, equal is not on the side | ruling 2 |
| D12 | a slice's draws are made inside that slice only | ruling 2 |
| D13 | minimum: at least one event and one non-event moment in the slice | ruling 2 |
| D14 | largest coin share = coin events x (coin measure - chance_mean) over the same sum for all events | ruling 1 |
| D15 | receipt counts and result as in answers.toml | ask line 8 |
| D16 | one default_rng(seed), fixed order; row order month, coin, half, summary | ask line 9 |

## 18. Words used
event: a row the --event marks. draw: one chance set of events, as many as the real ones. m: draws. b: draws at or beyond the observed value. N: n_tries from the ledger. slice: a month, a coin or a half. chance_mean: mean of the measure over the draws of the whole table (summary) or of one slice (split row). same side: the slice measure is on the side of its own chance_mean that the observed value is on of the whole-table chance_mean.

## 19. Risks, open questions, what to revisit
| item | kind | who |
|---|---|---|
| clock draw when a coin has no row at that clock time on any other day (the four real cuts are one day per coin) | question, no source yet | judge at B7 |
| shuffle when a coin and day has as many events as rows (the draw equals the real set) | question | judge at B7 |
| largest_coin_share when the sum over all events is zero, or coins pull in opposite ways | question, no source yet | judge at B7 |
| the receipt pass_line when the ledger has no stamp line (the receipt tool refuses it empty) | question, no source yet | judge at B7 |
| an observed value that differs from the measure on the table's events | revisit | tester at T2 |
| share on real cuts needs a bool or 0/1 result column, which the cuts may not hold | revisit | tester at T2 |

## 20. Release checklist
N/A: not released; the keeper's steps stand in for it.
