# ARCHITECTURE: news_drift V0.1 (BUILDER, 2026-12-08, made equal to the code at B8 on 2026-12-09; status: built, registered at B8)

## 1. Identity
| field | value |
|---|---|
| tool | news_drift (testlab/tools/news_drift) |
| version | V0.1 (first edition, built under the step keeper) |
| area | TestLab |
| owner seat | BUILDER (code), TESTER (tests), held by the step keeper testlab/k |
| reviewers | the keeper's independent step reviewers and the TESTER at T2 and T3 |
| status | built: B7 passed (testlab/k check), T3 passed, registered at B8 of testlab/keeper/flow.toml |
| asked by | -12-08T22:03:34Z: "I agree, then let's implement what you researched including the history table", request written by TESTLAB 22:24Z (ASK.md) |
| related | reads news_class history output (history_run_v1.py), the news reader news_reader_v3 with adapters_v1, guard_v9g prices; runs the receipt tool; read by STRATEGY (Sleuth) and TESTLAB; neighbour news_watch is not touched |

## 2. Purpose and scope
### 2.1 The question it answers
For every news story on the five coins or on the whole market: how far did each coin keep moving 1, 4 and 24 hours after the moment we could first have read it, by kind, level, stream, breadth and whether the coin was already moving, and does that move beat 3 times the cost in both halves against a no-news control and a neutral-news control (ASK.md Job).
### 2.2 What it does NOT do
| nearest expectation | who does it instead |
|---|---|
| label headlines again | news_class (labels read as stored) |
| warn live, touch news_watch or the live layer | news_watch and a later request |
| trade, choose entries or exits | STRATEGY |
| read a day outside guard_v9g ALLOWED_CD or on or after 2026-06-01, fill a horizon it cannot measure | nobody: refused (R12) |
| judge the biggest falls | nobody: BIG_FALLS is a description, not a test (meaning 13) |
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| STRATEGY (Sleuth) | runs the one command, news step of every case | TABLE.parquet verdict of the case's cell, EVENTS rows of the story |
| TESTLAB for the owner | one full run, 116 days x 5 coins | TABLE.parquet, BIG_FALLS.parquet, COUNTS.parquet |
### 2.4 Done means
ASK.md "Accepted when": on the 116 allowed days and the five coins, (1) the rows of examples 1 and 2 come out as written; (2) three random cells recounted by different code give the same n, mean signed move and matched mean; (3) a story row planted 1 s after a checkpoint is left out of it and a planted wrong price changes the counted cell; (4) BIG_FALLS lists for BTC a fall starting within 30 minutes of 2026-02-05 16:55Z of 8.4% to 9.0%; (5) every cell has a verdict with its reason, and fewer than 20 stories in either half says CANNOT TELL. Full run under 300 s with caches (design Speed budget).

## 3. Requirements
### 3.1 Functional
| id | the tool must | test |
|---|---|---|
| F1 | refuse a day not in ALLOWED_CD, any day on or after 20260601 and a coin not in COINS before any read, exit 2, nothing written | tester's refusal tests (ask Example 3) |
| F2 | read class.csv once per day with the named columns, cache it as parquet named by the csv sha16, read the parquet next time | tester's cache tests (design step 2) |
| F3 | read GDELT tone once per day through the reader, cache it, at most 3 processes | tester's tone tests (design step 3) |
| F4 | build stories by cluster_id with t_first = smallest known_at_utc; count P0-only and other-coin stories in COUNTS | tester's story tests (design step 4) |
| F5 | checkpoints 0, 15, 30 min: rows with known_at_utc at or before t_c only; level_at, breadth, n_items (distinct item_id), tone_mean over distinct items, direction | tester's checkpoint tests, ask Example 2 (b), (c) |
| F6 | moves prior, +60, +240, +1440 from guard_v9g prices; a refused horizon empty with why_not and counted | tester's price tests, ask Example 2 (a) |
| F7 | MATCHED no-news pools per coin, half, direction, state, horizon | tester's pool tests (design step 7) |
| F8 | TABLE cells with per-half stats, bootstrap ci, placebo, size ratio, verdict and its reason | tester's table tests (meaning 11) |
| F9 | BIG_FALLS: 10 largest 4-hour falls per coin, stories known 6 h before | tester's falls tests (design step 9) |
| F10 | write five parquet files and the receipt once at the end | tester's output tests (design step 10) |
| F11 | run on the real stores for any allowed day and coin, with the guard day edges | test_real_ tests (REAL DATA, ALWAYS) |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | full run with caches under 60 s, limit 300 s; one-time tone cache about 260 s with 3 processes | run_s in the receipt |
| N2 | memory peak | under 2,000 MB (minute prices of 116 days x 5 coins are about 0.8 million float64 values) | a full run at V1 |
| N3 | disk written per run | five parquet files, a few MB; caches one small parquet per day | file sizes in out and cache |
| N4 | cores | 1, and at most 3 processes for the one-time tone cache | design step 3 |
| N5 | same output every time | same rows on a re-run: sorted keys, fixed bootstrap seed 20261208 | tester's re-run test |
| N6 | availability | N/A: a batch command, not a live service | - |
| N7 | parquet in, parquet out, no text document as output | only .parquet written | R15, R15b |
### 3.3 Constraints
The Mac mini, the testlab Python env testlab/.venv (pyarrow 25.0.0, numpy 2.4.6, B3 libraries row), the guard's 116 allowed days 2025-10-11 to 2026-03-28, the class store on ${DATA_DRIVE}, no data from 2026-06-01 on.
### 3.4 Owner laws that apply
| law | source |
|---|---|
| read and write as fast as possible, read the data once, fast formats only, parquet, no text | -12-08 06:51Z and 07:00Z (design Speed budget, R15, R15b) |
| all tools made for real cases | -12-07 21:03Z (RULES.md REAL DATA, ALWAYS) |
| no silent cuts: every left-out row counted | design meaning 7 |
| cost 0.17% round trip, HYPE 0.13% | -12-07 17:24:37Z (PASS_LINE_20261207T172455Z.txt) |
| a language-model label needs the owner's yes | -12-08 11:11:35Z (design meaning 1) |

## 4. Context
```
 class store (news_class history) --+
 GDELT packs via news_reader_v3 ----+-->  [ news_drift ]  -->  EVENTS, MATCHED, TABLE, BIG_FALLS, COUNTS (.parquet) + receipt  -->  STRATEGY, TESTLAB
 guard_v9g prices ------------------+
 cost line file --------------------+
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| news_class history store | in | class.csv rows per day | receipts/real_sample_schema.parquet, DATA_DICTIONARY.tsv of news_class | news_class release |
| news_reader_v3 and adapters_v1 | in | id, bad, tone per GDELT row | adapters_v1 FILES, _rows, sha16 | news_class release |
| guard_v9g | in | ALLOWED_CD, COINS, prices(coin, t_from, t_to) | guard_v9g.py | lab owner |
| cost line | in | 17 bps, HYPE 13 bps | PASS_LINE_20261207T172455Z.txt | the owner |
| receipt tool | out | the run's receipt | testlab/tools/receipt, run as its own command | TESTLAB |
| STRATEGY, TESTLAB | out | five parquet files | answers.toml output_row | readers |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| class rows | --class-root | day=YYYYMMDD/class_*/class.csv | csv written by history_run_v1.py | about 49,200 rows a day (20260217) | folder exists for each asked day, else exit 3 naming it | news_class history_run_v1.py |
| tone | --reader-home, --for-root, --packs, --class-code | packs news_v4 crypto, macro, political | GDELT packs through the reader | - | paths exist, else exit 3 | news_class release |
| prices | --guard | guard_v9g.py | the lab's 3-second mids | 0.003 s a coin-day | module loads, else exit 3 | lab owner |
| cost | --cost-line | PASS_LINE_20261207T172455Z.txt | one text line | bytes | the cost line is found, else exit 3 | the owner |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| EVENTS.parquet | --out | parquet | answers.toml output_row | STRATEGY |
| TABLE.parquet | --out | parquet | answers.toml output_row | STRATEGY, TESTLAB |
| MATCHED.parquet | --out | parquet | coin, half, direction, state, horizon_min, n_minutes, mean_signed_cu, mean_abs_cu | TESTLAB |
| BIG_FALLS.parquet | --out | parquet | answers.toml output_row | TESTLAB |
| COUNTS.parquet | --out | parquet | name, value | TESTLAB |
| receipt | written by the receipt tool | parquet | answers.toml receipt_fields | the keeper, TESTLAB |
### 5.3 Time
All times UTC. known_at_utc is int64 microseconds and is compared to t_c in microseconds (row counted when known_at_utc is at or before t_c); t_first and t_c are int64 unix seconds. Price at a time = the last 3-second bin ending at or before that time. A day is the guard's (d0, d0+86400], so a bin ending at 00:00 belongs to the day before. No lookahead: a checkpoint uses only rows known by t_c, the prior uses t_c - 900 to t_c, and the control pool drops minutes with news within 60 minutes either side. The tester's planted row 1 s after a checkpoint tests this (ask Accepted when (3)).
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| a horizon the guard refuses | move and cost-unit columns empty, why_not_h holds the guard's refusal text, counted in COUNTS | a zero or a filled value |
| no GDELT item at a checkpoint | tone_mean empty, direction none | a zero tone |
| direction none | signed_cu empty, verdict SIZE ONLY | a signed value |
| checkpoint with level_at P0 only | no event row, counted in COUNTS | a silent drop |
| fewer than 20 stories in a half | verdict CANNOT TELL with its reason | PAYS or NO |
| a fall with no story in the 6 h before | one BIG_FALLS row saying none | no row |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 arguments | parse_args, admit | command line | coins, allowed days, paths | the only place a path enters; refusal before any read |
| L2 readers | load_module, read_cost, class_csv, read_class_day, tone_key, tone_day, read_tones, Prices (day, at) | paths from L1 | values as stored | read only, cached as parquet |
| L3 compute | stories (with the checkpoints), events (the moves), matched_pools, matched_per_event, table_cells, cell_row, boot_ci, verdict_of, big_falls | readers' values | the quantities | one definition per quantity (6.3) |
| L4 writers | events_table, rows_table, to_table, run_receipt | L3 tables | five parquet files, receipt | written once at the end |
| L5 entry | run, main | arguments | exit 0, 2 or 3 | refuses before any output |
### 6.2 Components
```
main -> parse_args -> run -> load_module (guard) -> --ref-coin check -> admit (guard ALLOWED_CD, COINS) -> read_cost
     -> read_class_day (csv once -> cache/class parquet)                     \
     -> read_tones / tone_day (reader once -> cache/tone parquet, 3 processes) > stories (checkpoints) -> events (moves) -> matched_pools -> matched_per_event -> table_cells (cell_row, boot_ci, verdict_of) -> big_falls
     -> Prices.day / Prices.at (guard_v9g.prices once per coin-day)          /
     -> events_table, rows_table -> five parquet files -> run_receipt (find_receipt_tool, subprocess)
```
Every function of src/news_drift.py (the only file of src/):
| function | layer | returns |
|---|---|---|
| Stop (class) | all | the refusal (exit 2) or unreadable input (exit 3) with its message |
| sha16_bytes, sha16_file | L2 | the 16-hex sha256 of bytes or a file |
| parse_args | L1 | the parsed command line |
| load_module | L2 | guard_v9g, adapters_v1 or the news reader loaded from its path |
| day_text, day_int, day0_of, day_of_s | L1 | day conversions, day_of_s by the guard day edges (d0, d0+86400] |
| allowed_days | L1 | days allowed by the guard for every asked coin |
| admit | L1 | coins, days and the allowed set, refusing before any read |
| check_day_text | L1 | a YYYYMMDD day or the refusal |
| read_cost, pct_bps | L2 | the cost per round trip in bps and its per-coin exceptions |
| class_csv | L2 | the class.csv path of a day, or exit 3 with the root listing |
| read_class_day | L2 | the class rows of a day, through the parquet cache |
| write_atomic | L2 | a parquet written to .part then moved into place |
| tone_key | L2 | the sha16 of a day's pack manifests (the tone cache name) |
| tone_day | L2 | a day's item_id and first tone through the news reader |
| read_tones | L2 | tone per item_id for the days, cached, at most 3 processes |
| Prices (class: day, at) | L2 | guard_v9g prices once per coin-day; the log price at a time and the refusal reason |
| column | L3 | a table column as numpy |
| stories | L3 | per-story arrays at each checkpoint, and the counts of left-out stories |
| breadth_word, direction_of, state_of, half_of | L3 | the meaning 3, 4, 5 and 12 words |
| events | L3 | one row per story, kept checkpoint and coin, with prior, moves, cost units and btc_prior_bps |
| cost_of | L3 | the cost of a coin in bps |
| minute_grid | L3 | the minute ends of the days |
| matched_pools | L3 | the no-news minute pools and their rows |
| matched_per_event | L3 | the pool means joined to each event |
| boot_ci | L3 | the day-clustered bootstrap interval of the pooled excess |
| mean_or_nan | L3 | a mean, empty when no value |
| verdict_of | L3 | the verdict and its reason (meaning 11) |
| cell_row | L3 | one TABLE cell's numbers |
| table_cells | L3 | every TABLE cell |
| big_falls | L3 | the BIG_FALLS rows |
| arrow_col, to_table, rows_table, events_table | L4 | the typed, sorted parquet tables |
| run_receipt, find_receipt_tool | L4 | the receipt written by the receipt tool run as its own command |
| run, main | L5 | the exit code |
### 6.3 The quantity register
| quantity | defined in | unit | inputs | card name |
|---|---|---|---|---|
| allowed (coin, day) list | news_drift.admit | - | coins, days, ALLOWED_CD | design step 1 |
| t_first | news_drift.stories | unix s | known_at_utc of the story's rows | design step 4 |
| level_at, breadth, n_items, tone_mean | news_drift.stories | -, count, count, tone | rows known at t_c, tone per item_id | meanings 3, 4 |
| direction | news_drift.direction_of | - | tone_mean | meaning 4 |
| log price at a time | news_drift.Prices.at | log price | Prices.day bins | design step 6 |
| prior_bps, move_bps_h, btc_prior_bps | news_drift.events | bps | Prices.at | meanings 5, 6, ruling news_drift_4 |
| state | news_drift.state_of | - | prior_bps, direction, cost_bps | meaning 5 |
| signed_cu_h, abs_cu_h | news_drift.events | cost units | move_bps_h, cost_bps, direction | meaning 6 |
| matched means | news_drift.matched_pools, matched_per_event | cost units | minute prices, kept stories | meaning 9 |
| cell numbers | news_drift.cell_row | cost units, counts | events, pools | design step 8 |
| ci_lo, ci_hi | news_drift.boot_ci | cost units | excess per day | design step 8 |
| verdict, verdict_why | news_drift.verdict_of | - | cell stats | meaning 11 |
| big falls | news_drift.big_falls | bps | minute prices | design step 9 |
### 6.4 Processes, threads and limits
One process. The one-time tone cache runs days side by side in a concurrent.futures pool of at most 3 processes (design step 3); a worker failure stops the run with exit 3 naming the day. No live process.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code | logged where |
|---|---|---|---|
| a day not in ALLOWED_CD, a day on or after 20260601, a coin or ref coin not in COINS | refuses before any read, names it, writes nothing | 2 | stderr |
| a needed input cannot be read | stops, names the file, writes no output | 3 | stderr |
| done | five parquet files and the receipt written | 0 | receipt |
### 6.6 Speed and memory design
Caches: cache/class/day=D/SHA16.parquet (key: sha16 of class.csv) and cache/tone/day=D/SHA16.parquet (key: sha16 of the pack manifests); a changed input gets a new name, an unchanged day is never read again. Prices once per coin-day, minute log prices kept in numpy arrays and shared by events, pools and falls. Table and bootstrap vectorised in numpy (2,000 draws). Budget from the design: under 60 s with caches, limit 300 s.
### 6.7 Same output every time
Rows sorted by their key columns (answers.toml key_columns); bootstrap numpy default_rng(20261208); no wall clock in the five parquet files (times only in the receipt).
### 6.8 Extension
A new cut is one more name in the cut list of table_cells; a new horizon is one more value in the horizon list; a model label (later version, the owner's yes) would be a new reader in L2.

## 7. Interfaces
### 7.1 The one command
```
testlab/.venv/bin/python -B testlab/tools/news_drift/src/news_drift.py --coins COINS --ref-coin BTC --days DAYS --class-root ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/NEWS_CLASS_HISTORY/sealed --guard ${HOME_DIR}/volat_release/TestLab/day_guard/current/src/guard_v9g.py --class-code ${HOME_DIR}/volat_release/Live/news_class/current/code --reader-home ${HOME_DIR}/volat_release/Live/news_class/current/tree/team/LAYERS/tools/news_reader_v3 --for-root ${HOME_DIR}/volat_store/news_class_v1/frozen_root/volat-agent/forensics --packs ${HOME_DIR}/volat_store/news_class_v1/packs/news_v4 --cost-line ${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/PASS_LINE_20261207T172455Z.txt --cache CACHE_DIR --out OUT_DIR
```
The card's command as answers.toml holds it, word for word:
```
testlab/.venv/bin/python -B testlab/tools/news_drift/src/news_drift.py --coins COINS --ref-coin BTC --days DAYS --class-root ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/NEWS_CLASS_HISTORY/sealed --guard ${HOME_DIR}/volat_release/TestLab/day_guard/current/src/guard_v9g.py --class-code ${HOME_DIR}/volat_release/Live/news_class/current/code --reader-home ${HOME_DIR}/volat_release/Live/news_class/current/tree/team/LAYERS/tools/news_reader_v3 --for-root ${HOME_DIR}/volat_store/news_class_v1/frozen_root/volat-agent/forensics --packs ${HOME_DIR}/volat_store/news_class_v1/packs/news_v4 --cost-line ${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/PASS_LINE_20261207T172455Z.txt --cache CACHE_DIR --out OUT_DIR (ask: Input table: coins, days, class_root, reader paths, cache, out; design Reuses for the guard, the news_class code, the reader and the cost line). COINS is a comma list of guard_v9g.COINS, DAYS is YYYYMMDD days as a list or a range a..b (a range keeps only the allowed days and prints how many). REF_COIN is the coin whose own prior move fills btc_prior_bps (ASK Output, meaning 5), a guard_v9g.COINS coin, required, refused with exit 2 before any read otherwise (ruling news_drift_4); it need not be among COINS and is read through guard_v9g.prices like any coin. Every path is an argument, with no coin, day, story id or path inside the code (design Generic, R7, R13). guard_v9g, adapters_v1 and the news reader are loaded with importlib from the given paths (design Reuses, guard_v9g "imported as a module"), and the receipt tool is run as its own command through subprocess (B3 lab_tools row). Exit 0 with the five parquet files and the receipt written; exit 2 on a refusal before any read, with stderr naming the refused day or coin (a day not in guard_v9g ALLOWED_CD, any day on or after 20260601, a coin not in COINS; ask Example 3, design step 1, R12) and nothing written; exit 3 when a needed input cannot be read, with stderr naming the file and no output written
```
| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| (one command, no subcommand) | the full run | --coins, --ref-coin, --days (list or range a..b), the paths above, --cache, --out | five parquet files, receipt, caches | 0 / 2 / 3 |
### 7.2 Files and APIs other tools read
The five parquet files, columns as in answers.toml output_row and key_columns; a change of columns is a new version.
### 7.3 TOOL.json
N/A: the test lab keeps the command in answers.toml and the card (state.json); no TOOL.json is made under the keeper.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | testlab/.venv interpreter | testlab/.venv | PSF |
| pyarrow | 25.0.0 | testlab/.venv (B3 libraries row) | Apache-2.0 |
| numpy | 2.4.6 | testlab/.venv (B3 libraries row) | BSD-3 |
| stdlib | argparse, importlib, hashlib, os, sys, subprocess, concurrent.futures | B4 imports | PSF |
### 8.2 Code rules
docs/CODING.md and RULES.md R1-R16: no coin, day, story id or path in the code (R7, R13); run with -B; pyright clean; small functions named for what they return; parquet read with named columns (R15b); class.csv read with pyarrow open_csv include_columns (C5 hook).
### 8.3 Shared code and copies
| copy in the home | source | role | sha16 | patched |
|---|---|---|---|---|
| none | guard_v9g, adapters_v1, news_reader_v3 are loaded by importlib from their own paths | code | - | no |

## 9. Where everything is placed
### 9.1 The home
```
testlab/tools/news_drift/
  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/news_drift.py      the one command, all layers (the only file of src/; every function is listed in 6.2)
  tests/                 the tester's tests (not read by the builder before B7)
  receipts/              the keeper's receipts and the real sample schema
```
### 9.2 Outside the home
| what | where |
|---|---|
| run outputs | --out, e.g. ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_drift_v0_1/run_ALL |
| caches | --cache, e.g. ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_drift_v0_1/cache |
| live outputs | N/A: no live service |
| runner jobs | N/A: run by the keeper and the readers as one command |

## 10. Settings
| key | meaning | example | required |
|---|---|---|---|
| --coins | comma list of guard_v9g.COINS | BTC,ETH | yes |
| --ref-coin | REF_COIN is the coin whose own prior move fills btc_prior_bps (ASK Output, meaning 5), a guard_v9g.COINS coin, required, refused with exit 2 before any read otherwise; it need not be among --coins (ruling news_drift_4) | BTC | yes, no default |
| --days | YYYYMMDD list or range a..b | 20260217 | yes |
| --class-root | sealed news_class history folder | path in 7.1 | yes |
| --guard | guard_v9g.py | path in 7.1 | yes |
| --class-code | news_class code folder (adapters_v1) | path in 7.1 | yes |
| --reader-home, --for-root, --packs | the news reader and its roots | paths in 7.1 | yes |
| --cost-line | the cost line file | path in 7.1 | yes |
| --cache, --out | cache and output folders | paths in 9.2 | yes |
Unknown arguments are refused by argparse.

## 11. Running it on the Mac
### 11.1 Runner job
N/A: the keeper runs the tests and the real run; readers run the one command of 7.1.
### 11.2 Live services
N/A: no live service (ASK.md Not its job).

## 12. Tests
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| all | tests/ written by the TESTER at T2 | planted class rows (duplicate item_id, row at t_c + 1 s), planted prices, planted guard refusal for +1440 | the ask's examples and F1-F10 | testlab/k test |
### 12.2 Proof of meaning
Examples 1 and 2 values (story 85e724249be0c878 on 20260217) recounted by separate code at T2 and V1 (ruling news_drift_1); test_real_ tests on the sealed class store and guard_v9g prices, one at the guard's day edge.
### 12.3 Guards
| guard | what it checks | how |
|---|---|---|
| paths | no machine path in code | the keeper's level-1 scan (R7, R13) |
| type check | zero errors | pyright in testlab/k check |
| imports | only the B4 imports | level-1 scan |
| same output | a re-run gives the same rows | tester's re-run test |
| mutants | the tests catch planted faults | the keeper's mutant run at T3 |
### 12.4 Change and refactor gate
N/A: first edition.
### 12.5 Performance
run_s in the receipt of the full run (116 days, 5 coins), against N1.

## 13. Release and install
| step | command | where | evidence |
|---|---|---|---|
| 1 build | B7 under the keeper | testlab/tools/news_drift/src | testlab/k check |
| 2 register | B8 testlab/k check | the keeper's register | the keeper's receipt |
| 3 release | by the lab owner, not the builder | volat_release TestLab | the owner's release |

## 14. Operations
### 14.1 Watching it
The receipt (result, n_cases, n_pass, n_fail, run_s) and COUNTS.parquet; TESTLAB reads them after each full run.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| class day missing | exit 3, stderr names the folder | nothing written | run news_class history_run_v1.py for that day |
| reader fails | exit 3, stderr names the day | nothing written | check the reader paths |
| too slow | run_s over 300 s | run finishes | profile first (L-015), redesign |
| disk full | write error, exit 3 | no receipt | free space on the out disk |
### 14.3 Runbook
Normal run and re-run: the command of 7.1 (a re-run reads the caches). Logs: stderr and the receipt.

## 15. Safety
Raw data only read, never changed; outputs and caches only under --out and --cache; no data from 2026-06-01 on; no secrets.

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | the request and design |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml | the contract (command, input, output, keys, receipt) |
| decisions.toml | every design decision with its source |

## 17. Decisions
| id | decision | options considered | why this one | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1 | labels from news_class as stored | language model / news_class | a model costs money | v1 is free |, 2026-12-08 |
| D2 | clock at known_at_utc | publication / known time | known time avoids fake drift | no backdating | same |
| D3 | pass line meaning 11 fixed before any result | - | agreed by the owner | many cells may be CANNOT TELL | same |
| D4 | price at a time = last bin ending at or before it | nearest bin / last bin | no lookahead | - | same (ask Example 1 "Worked by") |
| D5 | tone cache with at most 3 processes | 1 / 3 | one-time 260 s | - | same (design step 3) |
| D6 | the reference coin of btc_prior_bps is a required --ref-coin argument, no coin name in code | constant in code / optional with default / required argument | R7: no coin name inside the code | the saved command passes --ref-coin BTC | ruling news_drift_4, 2026-12-08T23:23Z |
All decisions with their sources are in decisions.toml.

## 18. Words used
| word | means |
|---|---|
| story | the rows of one news_class cluster_id |
| t_first | smallest known_at_utc of the story's rows, in unix s |
| checkpoint, t_c | t_first + 0, 15 or 30 min |
| cost unit | the coin's round-trip cost: 17 bps, HYPE 13 bps |
| prior | log move from t_c - 900 s to t_c |
| state | with, against, flat (or moving, quiet for direction none) |
| half | H1 2025-10-11 to 2025-12-31, H2 2026-01-01 to 2026-03-28 |
| cell | one TABLE row: cut, value, checkpoint, state, direction, horizon, coin |
| not measurable | a horizon the guard refuses |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| many cells CANNOT TELL with 116 days | risk | after the full run | TESTLAB reports, the owner decides |
| tone cache 260 s one time | risk | first full run | BUILDER |
| a language-model label | revisit | needs the owner's yes | the owner |

## 20. Release checklist
- [ ] Every section filled or N/A with its reason; every fact with its source
- [ ] Every functional and non-functional requirement has a test that passed
- [ ] Guards of 12.3 all pass; mutants all caught
- [ ] Proof of meaning: the independent answer and the rebuild of a known real result EQUAL
- [ ] Performance measured on the full workload within section 3.2
- [ ] Tests from the install: check, units, one real run
- [ ] Docs of section 16 up to date in this edition
- [ ] 2 reviews answered point by point
- [x] The keeper's register holds the tool (B8, written by testlab/k check)
