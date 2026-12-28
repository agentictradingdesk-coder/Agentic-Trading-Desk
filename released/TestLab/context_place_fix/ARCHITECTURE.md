# ARCHITECTURE: context_place_fix V0_2 (BUILDER2, 2026-12-09; status: REGISTERED at B8, equal to src/ as built at B7)

## 1. Identity
| field | value |
|---|---|
| tool | context_place_fix (writes the edition CONTEXT_V0_2) |
| version | V0_2 of the CONTEXT price picture (ASK.md Job) |
| area | Metric_Production (the CONTEXT layer of the main table, ONE_PLACE) |
| owner seat | BUILDER2 (test lab) |
| reviewers | the keeper's B6 reviewer; the tester at T1-T3 and V1 |
| status | registered at B8 |
| asked by | lab owner for Sleuth (STRATEGY), 09 Dec 2026 13:02Z, priority 1 (ASK.md Requester) |
| related | source code ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/code/context_v0_1.py; day guard guard_v9g; readers: the sequence reader (LEVELS_MIN place_1h) and Sleuth's minute picture (ASK.md Who uses it); rulings testlab/rulings/context_place_fix_1.md to _9.md |

## 2. Purpose and scope
### 2.1 The question it answers
Where the price sits in its 1h/4h/24h/3d/7d range AT the minute being read: every price picture window ends at minute t and includes the close of minute t (ASK.md Job). V0_1 ends every window at t-1 (lag(x, 1) in context_v0_1.numbers, path_stats "window ends at k-1").
### 2.2 What it does NOT do
- No change to the volatility, liquidity or events groups (ASK.md Not its job, ruling 3 point 4): the code reads that the same one-minute lag is in their V0_1 code (wmean sums k-W .. k-1, the events 15-minute total ends at k-1), says so in the receipt field lag_check (constant LAG_CHECK), and copies their lines unchanged; changing them waits for the owner.
- Never overwrites CONTEXT_V0_1 (kept for the before/after proof).
- No new readings, no new words: same columns, same texts as V0_1.
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| sequence reader | LEVELS_MIN place_1h copies coin_1h_place | numbers/CONTEXT_V0_2/<COIN>/price_picture.parquet |
| Sleuth (STRATEGY) | the minute picture | TABLE/coin=<C>/day=<D>/CONTEXT.parquet, a link to CONTEXT_V0_2/coin=<C>/day=<D>/CONTEXT.parquet |
### 2.4 Done means
On Sleuth's 20-window check (600 minutes, READER_ISSUES_20261209.md issue 3) coin_1h_place is within 1 point of the 3-second recount on every minute; the 183 minutes off by more than 10 points are 0 (ASK.md Accepted when, ruling 4). Example 1: BTC 2026-01-02 12:05Z coin_1h_place = 30.9 (12:04Z 17.6, 12:06Z 28.5), within the tolerances of ruling 7 point 2c.

## 3. Requirements
### 3.1 Functional
| id | the tool must | code | test (tests/test_context_place_fix.py) |
|---|---|---|---|
| F1 | end every price picture window at minute t, close of t included | net_at, path_stats_at, place_3s | test_known_place_window_ends_at_k, test_known_net_ends_at_k, test_known_all_stats_one_window, test_property_last_point_counts, test_planted_v01_lag_is_caught, test_real_example1_place_at_minute_t, test_real_shift_equals_v01_minute_after |
| F1b | take the coin's place from the 3-second range: max of minute highs, min of minute lows over minutes t-W .. t, close = last 3-second price of minute t (ruling 5) | load_minutes_3s, roll_max, place_3s | test_real_recount_btc_two_days, test_real_recount_eth_two_days |
| F2 | cross midnight on the first minute of a day with the previous allowed day's last minutes; NaN only when that day is not allowed | Grid, ffill, roll_max | test_real_day_edge_crosses_midnight |
| F3 | refuse a coin outside guard_v9g.COINS or no argument, writing no row (exit 2); read only allowed days through the guard | main, Refused, read_series | test_planted_unknown_coin_refused_exit_2, test_planted_no_argument_refused, test_cutoff_lines_only_allowed_days |
| F4 | keep every V0_1 price_picture column name, the same t (int64), values float64 | price_picture, write_numbers | test_real_schema_same_columns_as_v01 |
| F5 | recompute rank, crank, erank with V0_1's frozen rank on the same rank days | frozen_rank | test_real_ranks_recomputed_in_range |
| F6 | never write into CONTEXT_V0_1; its numbers file size and mtime_ns the same before and after, in the receipt | run | test_real_v01_never_written |
| F7 | write the lag check of the other groups in the receipt | LAG_CHECK, main, write_receipt | test_real_receipt_names_edition_and_lag_check |
| F8 | write CONTEXT_V0_2/coin=<C>/day=<D>/CONTEXT.parquet in the V0_1 lines schema (price picture rows rebuilt, other rows copied, edition CONTEXT_V0_2) and link TABLE to it | picture_text, picture_rows, write_lines | test_real_lines_schema_and_link |
| F9 | never read a value after minute t for the value at t | path_stats_at, roll_max | test_property_no_look_ahead, test_cutoff_no_minute_after_t_real |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | under 300 s per coin, all days (ASK.md Speed budget) | receipt run_s; test_speed_real_run_under_300s, test_speed_path_stats_one_coin_size |
| N2 | memory peak | one coin's minute grid in memory, path points in chunks of CHUNK = 20000 rows | B7 run |
| N3 | disk written | one numbers parquet per coin, one lines file per coin-day | receipt |
| N4 | cores | 1 | - |
| N5 | same output every time | rows in t order, no wall clock in data files | - |
| N6 | availability | N/A: a batch tool, no service | - |
| N7 | reads | each numbers file one coin-day per guard call, only the named columns (ruling 6 point 3) | code hook C5 |
### 3.3 Constraints
Python of the lab env (testlab/.venv), numpy and pyarrow as installed; no pandas. Data under the one_place root of src/settings.json; no day from 1 Jun 2026 on (guard_v9g ALLOWED_CD).
### 3.4 Owner laws that apply
Real data always; parquet in, parquet out; never overwrite an edition; rules R3 R6 R7 R9 R12 R15 R15b (card rules).

## 4. Context
```
 MID_<C>, NUM_<C>_dim2 (or price_words), NUM_<C>_dim3_market, G.prices --> [ context_place_fix ] --> numbers/CONTEXT_V0_2/<C>/price_picture.parquet
 CONTEXT_V0_1 (read only: column list, lines)                           -->                       --> CONTEXT_V0_2/coin=<C>/day=<D>/CONTEXT.parquet --> TABLE link --> readers
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| guard_v9g | in | ALLOWED_CD, COINS, open_numbers, prices (3-second), path (TABLE file) | ${HOME_DIR}/volat_release/TestLab/day_guard/current/src/guard_v9g.py | TestLab |
| MID_<C>.parquet | in | t int64 s minute END, mid USD | receipts/real_sample_schema.parquet | ONE_PLACE |
| CONTEXT_V0_1 | in, read only | price_picture columns, lines schema and rows | receipts/real_sample_rows.parquet | STRATEGY |
| receipts | out | one receipt row per call, written by the tool itself (write_receipt) | receipts/receipts.parquet | TestLab |

## 5. Data
### 5.1 Inputs
| input | read by | path (under one_place) | columns | rebuild if missing |
|---|---|---|---|---|
| mid prices | load_paths, read_series | numbers/MID_<C>.parquet | t, mid | N/A: never recomputed (ASK.md Never recompute) |
| market path | load_paths, read_series | numbers/NUM_<C>_dim2_coin_vs_market.parquet, else numbers/NUM_<C>_price_words.parquet | t, market_ex.v15 (else market.v15) | N/A |
| BTC path | load_paths, read_series | numbers/NUM_<C>_dim3_market.parquet | t, btc.v1 | N/A |
| 3-second prices | load_minutes_3s | guard_v9g G.prices, once per run of consecutive allowed days | 20 bins per minute | N/A |
| V0_1 price picture | run | numbers/CONTEXT_V0_1/<C>/price_picture.parquet | the column list (first allowed day) | N/A: never written |
| V0_1 lines | write_lines | CONTEXT_V0_1/coin=<C>/day=<D>/CONTEXT.parquet | every column | N/A: never written |
### 5.2 Outputs
| output | where (under one_place) | format | fields | who reads it |
|---|---|---|---|---|
| price picture V0_2 | numbers/CONTEXT_V0_2/<C>/price_picture.parquet | parquet zstd, row groups of 1440 | t int64 + every V0_1 column, float64 | sequence reader |
| lines V0_2 | CONTEXT_V0_2/coin=<C>/day=<D>/CONTEXT.parquet | parquet zstd, V0_1 lines schema | key minute_t, dim, column, window | Sleuth, TABLE link |
| TABLE link | G.path(coin, day, 'CONTEXT') | symlink to the lines V0_2 file | - | readers |
| receipt | tool home receipts/receipts.parquet | parquet, string columns | tool, edition, command, started_utc, finished_utc, run_s, coin, lag_check, result, reason, days_written, rows_written, numbers_file, table_links, v01_before, v01_after, v01_unchanged | keeper |
### 5.3 Time
t = minute END, unix seconds int64, UTC. Grid: one coin's continuous minute grid from its first to its last allowed day (class Grid); refused days stay NaN. Window W minutes at step s ending at minute k: points x[k-W], x[k-W+s], ..., x[k]; net = x[k] - x[k-W]. A day D holds t in (d0, d0+86400] (guard edge).
### 5.4 Empty values and refusals
| case | written | never |
|---|---|---|
| window not complete or a NaN inside it | NaN | a zero or a filled value |
| hi == lo in a window | place NaN | 0 or 50 |
| place window reaching into a refused day | NaN (3-second range NaN there) | a filled value |
| coin not in COINS, no argument, settings missing | refused, exit 2, receipt result refused, rows_written 0 | a data row |
| a failed read or write | exit 3, receipt result failed with the reason | - |

## 6. Design
### 6.1 Layers
| layer | holds | functions |
|---|---|---|
| L1 settings | constants EDITION, OLD, TF, STATS, CHUNK, BINS, DAY, LAG_CHECK, KEYS; ONE and NUM set from src/settings.json | read_settings |
| L2 readers | guard import by name, minute grid, one column over every allowed day, the three V0_1 paths, the 3-second minute high/low/close | load_guard, d0_of, Grid, read_series, load_paths, load_minutes_3s |
| L3 compute | window ending at k, rolling max, 3-second place, frozen rank, V0_1 path builders | net_at, path_stats_at, roll_max, place_3s, frozen_rank, ffill, residue_path, running_sum, price_picture |
| L4 writers | numbers file, lines (V0_1 words unchanged), TABLE link, receipt | write_numbers, size_word, ago, fmt, pct, cat, picture_text, picture_rows, write_lines, write_receipt |
| L5 entry | the one command, exit codes | run, main, Refused |
### 6.2 Components
```
main -> read_settings -> load_guard -> run: Grid -> load_paths (read_series) + load_minutes_3s
     -> price_picture (net_at, path_stats_at, place_3s, frozen_rank) -> write_numbers -> write_lines (picture_rows, TABLE link)
     -> write_receipt (with LAG_CHECK and the V0_1 before/after stat)
```
### 6.3 The quantity register
| quantity | defined in | unit | inputs | name |
|---|---|---|---|---|
| place, coin path | place_3s | % of range | 3-second minute highs, lows over minutes k-W .. k, close of k | coin_<w>_place |
| place, market and BTC paths | path_stats_at | % of range | path points ending at k | <path>_<w>_place |
| net | net_at | path unit | x[k], x[k-W] | <path>_<w>_net |
| change | price_picture | path unit | net minus net lagged by the speed step | <path>_<w>_change |
| fall, rise, newlows, newhighs, since_low, since_high, eff | path_stats_at | as V0_1 | path points ending at k (market step at least 15) | <path>_<w>_<stat> |
| rank, crank, erank | frozen_rank | 0..100 | abs net, abs change, eff; rank days of TF | <path>_<w>_rank / crank / erank |
### 6.4 Processes, threads and limits
One process, one thread, no child process. Limit 300 s per coin (N1).
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code | logged where |
|---|---|---|---|
| no argument, coin not in COINS, settings file, key or folder missing | Refused before any output | 2 | receipt (result refused, rows_written 0), stderr REFUSED |
| OSError, KeyError, ValueError, IndexError, ArrowException | stops, keeps V0_1 | 3 | receipt (result failed, reason), stderr REFUSED |
| done | | 0 | receipt (result done) |
### 6.6 Speed and memory design
Whole-column numpy: path points by an index array in chunks of CHUNK rows; rolling max and min by van Herk / Gil-Werman blocks (roll_max); 3-second bins per minute by sliding_window_view; each file read one allowed coin-day per guard call with only the named columns.
### 6.7 Same output every time
Rows in t order; the first of duplicated t wins (Grid.put); ranks on values rounded to 1e-9; writes go to .tmp then os.replace.
### 6.8 Extension
A new window is one row in TF; a new path is one entry in the dict load_paths returns.

## 7. Interfaces
### 7.1 The one command
python -B src/context_place_fix.py <COIN> (COIN one of guard_v9g.COINS: BTC ETH HYPE SOL ZEC, ASK.md Input and Generic). One call writes the edition CONTEXT_V0_2 for that coin over every allowed day: numbers/CONTEXT_V0_2/<COIN>/price_picture.parquet, then CONTEXT_V0_2/coin=<COIN>/day=<D>/CONTEXT.parquet per allowed day, then links TABLE/coin=<COIN>/day=<D>/CONTEXT.parquet to V0_2 with a receipt (ASK.md Job and Steps inside the tool 1 and 3), all under ${DATA_DRIVE}/LAB_DATA/ONE_PLACE. A coin outside guard_v9g.COINS, or a day not in ALLOWED_CD, is refused (NotAllowedDay from the guard) and no row is written for it (ASK.md Example 3). It never writes into CONTEXT_V0_1 (ASK.md Not its job).

| subcommand | arguments | writes | exit codes |
|---|---|---|---|
| python -B src/context_place_fix.py <COIN> | COIN in guard_v9g.COINS | numbers file, lines files, TABLE links, receipt | 0 / 2 / 3 |
### 7.2 Files other tools read
The outputs of 5.2; schema = V0_1 schema (same column names), edition named in the path.
### 7.3 TOOL.json
N/A: the test lab card (testlab/k page) holds the command, input and output contract.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | pinned where | licence |
|---|---|---|
| Python | testlab/.venv | PSF |
| numpy, numpy.lib.stride_tricks (sliding_window_view) | lab env | BSD |
| pyarrow, pyarrow.parquet | lab env | Apache 2.0 |
| guard_v9g | ${HOME_DIR}/volat_release/TestLab/day_guard/current/src/guard_v9g.py, imported by name after sys.path.insert of guard_dir (ruling 7 point 1) | lab |
| standard library | datetime, json, os, sys, time, pathlib, typing | PSF |
### 8.2 Code rules
docs/CODING.md; run with -B; pyright clean; no coin name in src (R7); no machine path in src: both folders come from src/settings.json (R13, ruling 6).
### 8.3 Shared code and copies
| copy | source | role | patched |
|---|---|---|---|
| path_stats, lines() words, load() paths, FR | context_v0_1.py, size_speed_v0_4 frozen rank | rewritten as path_stats_at, picture_text, load_paths, frozen_rank | yes: window ends at k (the fix); place from 3-second range (ruling 5) |

## 9. Where everything is placed
### 9.1 The home
```
testlab/tools/context_place_fix/
  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/context_place_fix.py      the one command (all code)
  src/settings.json             guard_dir and one_place, placed by the lab owner (ruling 6)
  tests/                         the tester's (locked)
  judge/                         the tester's real-days judge
  receipts/receipts.parquet
```
### 9.2 Outside the home
| what | where |
|---|---|
| outputs | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/CONTEXT_V0_2/ and ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/CONTEXT_V0_2/ |
| TABLE links | the guard's G.path(coin, day, 'CONTEXT') |
| caches | N/A: none |
| runner jobs | N/A: run by the keeper and the caller |

## 10. Settings
| key | where | meaning | value | required |
|---|---|---|---|---|
| COIN | argument | the coin | BTC | yes |
| guard_dir | src/settings.json | the guard_v9g folder | ${HOME_DIR}/volat_release/TestLab/day_guard/current/src | yes, refused if missing |
| one_place | src/settings.json | the ONE_PLACE root | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE | yes, refused if missing |

## 11. Running it on the Mac
### 11.1 Runner job
N/A: run as the one command; the full run is 5 calls, one per coin.
### 11.2 Live services
N/A: none.

## 12. Tests
### 12.1 Unit tests
The tester's tests/test_context_place_fix.py (locked): test_known_*, test_planted_*, test_property_*, test_recount_*, test_chance_*, test_speed_*, test_real_*, test_cutoff_* (names in 3.1).
### 12.2 Proof of meaning
Recount from 3-second prices (G.prices) on BTC and ETH, two days each, the Example 1 minutes, the midnight crossing, and the planted V0_1 lag; the real-days judge judge/recount_real.py on two halves (Oct-Dec 2025, Jan-Mar 2026), proven at V1, receipt receipts/receipts.parquet (ruling 9 fixed the judge's dim filter).
### 12.3 Guards
| guard | shows | how |
|---|---|---|
| look-ahead | no value at t uses a minute after t | test_property_no_look_ahead, test_cutoff_no_minute_after_t_real |
| V0_1 kept | V0_1 never written | size and mtime_ns before and after, receipt v01_unchanged |
| type check | zero errors | pyright in testlab/k check |
| mutants | tests catch planted faults | the keeper's mutant run; equivalent survivors named on the card |
### 12.4 Change gate
V0_1 and V0_2 side by side: every lines row but the price picture group copied unchanged (only edition set to CONTEXT_V0_2).
### 12.5 Performance
Receipt run_s per coin against 300 s.

## 13. Release and install
N/A: the test lab registers the tool at B8; release is the owner's.

## 14. Operations
### 14.1 Watching it
The receipt row of each call.
### 14.2 Failure modes
| failure | how seen | what happens | what to do |
|---|---|---|---|
| settings or input missing | exit 2 or 3, receipt reason | nothing linked for that step on | place settings or rebuild the input with its producer |
| too slow | receipt run_s over 300 s | outputs kept | redesign before the full run |
### 14.3 Runbook
python -B src/context_place_fix.py BTC, then ETH, HYPE, SOL, ZEC.

## 15. Safety
Never writes CONTEXT_V0_1; writes .tmp then renames; the TABLE link is replaced atomically; never deletes data.

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | the request and the lab owner rulings |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml, decisions.toml | the contract and the decisions |

## 17. Decisions
| id | decision | why | source |
|---|---|---|---|
| D1 | the window ends at minute t, its close included | the ask's fault | ruling 3 point 1 |
| D2 | x[k-W..k], net = x[k] - x[k-W] | ASK.md Steps 1 | ruling 3 point 2 |
| D3 | ranks recomputed with V0_1's FR, same rank days | ASK.md Meanings decided | ruling 3 point 3 |
| D4 | other groups left as V0_1, lag check in the receipt | ASK.md Not its job | ruling 3 point 4 |
| D5 | midnight crossing, NaN only when the previous day is not allowed | ASK.md Example 2 | ruling 3 point 5 |
| D6 | the coin's place from the 3-second range | target is the 3-second recount | ruling 5 |
| D7 | folders from src/settings.json, guard imported by name | R13, R15 | rulings 6 and 7 |

## 18. Words used
| word | means |
|---|---|
| minute t | the minute ending at t, unix s; its close is known at t |
| window W ending at t | minutes t-W to t, both included |
| place | 100 x (close at t - low) / (high - low) over the window |

## 19. Risks, open questions, what to revisit
| item | kind | who |
|---|---|---|
| the same one-minute lag is in V0_1's volatility, liquidity and events code (LAG_CHECK); those groups are unchanged in V0_2 | question | owner |
| V0_1's 3d and 7d windows and 30/90-day ranks read days the guard refuses, so V0_2 differs there by design (ruling 7 point 2a-b) | note | - |
| V0_1 saved float32; V0_2 writes float64 as the B5 contract says | note | - |

## 20. Release checklist
- [x] Every section filled or N/A with its reason
- [x] Every functional requirement has a test (3.1)
- [x] Guards of 12.3 pass; equivalent mutant survivors named on the card
- [x] Real-days judge on both halves (12.2)
- [ ] B8 register (testlab/k check)
