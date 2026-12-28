# ARCHITECTURE: news_drift_v1_1 V1.1 (BUILDER, 2026-12-09; status: B8 register, equal to src/news_drift_v1_1.py after B7)

## 1. Identity
| field | value |
|---|---|
| tool | news_drift_v1_1 (testlab/tools/news_drift_v1_1) |
| version | V1.1, the next edition of news_drift V1.0 (released ${HOME_DIR}/volat_release/TestLab/news_drift/NEWS_DRIFT_V1_0) |
| area | TestLab |
| owner seat | BUILDER (code), TESTER (tests), held by the step keeper testlab/k |
| reviewers | the keeper's independent step reviewers and the TESTER at T2 and T3 |
| status | B8 register: code built at B7 (tests passed under the keeper), this file made equal to the code |
| asked by | -12-08T22:03:34Z: "I agree, then let's implement what you researched including the history table"; this version's request written by TESTLAB 2026-12-09 05:05Z (ASK.md, ruling news_drift_v1_1_1 for the times) |
| related | starts from testlab/tools/news_drift/src/news_drift.py (copied, then changed); reads the V1.0 caches, news_class history output, news_reader_v3 with adapters_v1, guard_v9g prices; runs the receipt tool; read by STRATEGY (Sleuth) and TESTLAB |

## 2. Purpose and scope
### 2.1 The question it answers
The same as V1.0 (how far each coin keeps moving 1, 4 and 24 hours after a story is first known, by cell, against two controls), made usable on the real feed, where a kept story arrives every 15 minutes: events are P1 and P2 stories only, control 1 is every minute of the asked days, each cell counts its distinct batches, BIG_FALLS lists only P1 and P2 stories, and the full 116-day run fits 300 s and 4 GB (ASK.md Job 1-4).
### 2.2 What it does NOT do
| nearest expectation | who does it instead |
|---|---|
| label headlines again or re-judge P1, P2, P3 | news_class (levels read as stored, ASK Not its job) |
| warn live, trade, choose entries | news_watch, STRATEGY |
| read a day outside guard_v9g ALLOWED_CD or on or after 2026-06-01 | nobody: refused (R12) |
| judge the biggest falls | nobody: BIG_FALLS is a description, not a test |
| use P3 stories as events | nobody: P3-only checkpoints are counted, not events (meaning 1) |
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| STRATEGY (Sleuth) | runs the one command in the news step of every case | TABLE.parquet verdict of the case's cell, EVENTS rows of the story |
| TESTLAB for the owner | one full run, 116 days x 5 coins | TABLE.parquet, MATCHED.parquet, BIG_FALLS.parquet, COUNTS.parquet |
### 2.4 Done means
ASK.md "Accepted when": (1) the three examples exactly (counts exact, values to 0.1 bps and 0.0001 cost units); (2) on example 1's call, EVENTS equals V1.0's stored EVENTS filtered to level_at P1 or P2, cell by cell; (3) three random TABLE cells of the full run recounted by separate code to the same n, n_batches, mean, control 1 and control 2 per half; (4) the full run, 116 days and five coins with the caches, at most 300 s and at most 4 GB peak for the whole process tree, measured on the real run and written in the receipt; (5) BIG_FALLS of the full run holds no P3 story and every fall row gives n_p3_6h.

## 3. Requirements
### 3.1 Functional
| id | the tool must | test |
|---|---|---|
| F1 | refuse a day not in ALLOWED_CD, any day on or after 20260601, a coin or ref coin not in COINS, before any read, exit 2, no output folder | tester's refusal tests (ask Example 3) |
| F2 | read class rows and tone per day from the V1.0 caches as they are, one day at a time, dropping a day's class rows before the next day | tester's cache tests (design step 2) |
| F3 | build stories and checkpoints as V1.0, keep only checkpoints whose level_at is P1 or P2, count each P3-only story checkpoint once in checkpoints_left_out_p3_only | tester's checkpoint tests (ask Example 2) |
| F4 | keep the first-known times of P3 stories per coin, MARKET included, as int64 arrays for BIG_FALLS | tester's falls tests |
| F5 | read guard_v9g.prices once per coin and allowed day into float64 minute arrays shared by events, control 1 and falls | tester's price tests (design step 3) |
| F6 | measure the event moves as V1.0 (prior 900 s, +60, +240, +1440 min, refused horizons empty with why_not and counted) | tester's move tests (ask Example 2) |
| F7 | build control 1 from every minute end of the asked allowed days per coin and half, no news filter, in the state the direction gives, signed in that direction, leaving out and counting unmeasurable minutes, into MATCHED.parquet with n_left_out | tester's control 1 tests (ask Job 2) |
| F8 | build TABLE cells as V1.0 with matched and excess from control 1, n_batches_h1 and n_batches_h2, control 2 from P1/P2 events with direction none, and the pass line on n_batches | tester's table tests (meanings 4, 5) |
| F9 | list in BIG_FALLS only P1/P2 stories known in the 6 hours before a fall, plus n_p3_6h per fall | tester's falls tests (ask Job 4, Accepted when 5) |
| F10 | write five parquet files and the receipt once at the end, the receipt holding run_s and peak memory | tester's output tests (design step 8) |
| F11 | run on the real stores for any allowed day and coin, with the guard day edges | test_real_ tests (REAL DATA, ALWAYS) |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | full run with caches about 70 s expected, limit 300 s | run_s in the receipt of the real full run |
| N2 | memory peak | limit 4 GB for the whole process tree; expected well under 1 GB (price arrays under 10 MB, about 100,000 event rows) | peak memory in the receipt of the real full run |
| N3 | disk written per run | five parquet files, a few MB | file sizes in out |
| N4 | cores | 1 with the caches present; at most 3 processes only when a tone cache day is missing (as V1.0) | design step 2 |
| N5 | same output every time | same rows on a re-run: sorted keys, bootstrap seed 20261208 | tester's re-run test |
| N6 | availability | N/A: a batch command, not a live service | - |
| N7 | parquet in, parquet out, no text document as output | only .parquet written | R15, R15b |
### 3.3 Constraints
The Mac mini; the testlab Python env testlab/.venv (pyarrow 25.0.0, numpy 2.4.6, B3 libraries row); the guard's 116 allowed days 2025-10-11 to 2026-03-28; the class store and the V1.0 caches on /Volumes/WDBLACK; no data from 2026-06-01 on.
### 3.4 Owner laws that apply
| law | source |
|---|---|
| read and write as fast as possible, read the data once, fast formats only, parquet, no text | -12-08 06:51Z and 07:00Z (design Speed budget, R15, R15b) |
| all tools made for real cases | -12-07 21:03Z (RULES.md REAL DATA, ALWAYS) |
| no silent cuts: every left-out row or minute counted | ASK Job 1 and 2 ("counted, never silent") |
| cost 0.17% round trip, HYPE 0.13% | PASS_LINE_20261207T172455Z.txt |
| a heavy run never goes uncapped | lesson L-038 (B2) |

## 4. Context
```
 V1.0 class cache (else class store) ---+
 V1.0 tone cache (else reader) ----------+-- into [ news_drift_v1_1 ] -- out: EVENTS, MATCHED, TABLE, BIG_FALLS, COUNTS (.parquet) + receipt -- read by STRATEGY, TESTLAB
 guard_v9g prices -----------------------+
 cost line file -------------------------+
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| V1.0 caches | in | class rows and tone per day, named by input sha16 | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_drift_v0_1/cache | TESTLAB |
| news_class history store | in | class.csv rows, only for a day whose cache is missing | receipts/real_sample_schema.parquet | news_class release |
| news_reader_v3 and adapters_v1 | in | tone per GDELT item, only for a missing tone cache day | adapters_v1 FILES, _rows, sha16 | news_class release |
| guard_v9g | in | ALLOWED_CD, COINS, prices(coin, t_from, t_to) | guard_v9g.py | lab owner |
| cost line | in | 17 bps, HYPE 13 bps | PASS_LINE_20261207T172455Z.txt | the owner |
| receipt tool | out | the run's receipt | testlab/tools/receipt, run as its own command | TESTLAB |
| STRATEGY, TESTLAB | out | five parquet files | answers.toml output_row | readers |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| class rows | --cache, --class-root | cache/class/day=D/SHA16.parquet, else day=D/class_*/class.csv | parquet cache, csv of history_run_v1.py | about 49,000 rows a day | day folder exists for each asked day, else exit 3 naming it | news_class history_run_v1.py, then the cache as V1.0 |
| tone | --cache, --reader-home, --for-root, --packs, --class-code | cache/tone/day=D/SHA16.parquet, else packs news_v4 through the reader | parquet cache | small | paths exist, else exit 3 | the reader as V1.0 |
| prices | --guard | guard_v9g.py | the lab's 3-second mids | one call per coin-day | module loads, else exit 3 | lab owner |
| cost | --cost-line | PASS_LINE_20261207T172455Z.txt | one text line | bytes | the cost line is found, else exit 3 | the owner |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| EVENTS.parquet | --out | parquet | V1.0 columns, only level_at P1 or P2 | STRATEGY, TESTLAB |
| TABLE.parquet | --out | parquet | V1.0 columns plus n_batches_h1, n_batches_h2 | STRATEGY, TESTLAB |
| MATCHED.parquet | --out | parquet | coin, half, direction, state, horizon_min, n_minutes, mean_signed_cu, mean_abs_cu, n_left_out | TESTLAB |
| BIG_FALLS.parquet | --out | parquet | V1.0 columns, only P1/P2 stories, plus n_p3_6h | TESTLAB |
| COUNTS.parquet | --out | parquet | name, value; V1.0 counts plus checkpoints_left_out_p3_only, control1_minutes_left_out | TESTLAB |
| receipt | OUT_DIR/receipts, written by the receipt tool | parquet | answers.toml receipt_fields; run_s in its column, run_s and peak_rss_mb also in the check text | the keeper, TESTLAB |
### 5.3 Time
All times UTC. known_at_utc is int64 microseconds and is compared to t_c in microseconds (a row counts when known_at_utc is at or before t_c); t_first and t_c are int64 unix seconds. Price at a time = the last 3-second bin ending at or before it. A day is the guard's (d0, d0+86400], so a minute ending at 00:00 belongs to the day before; control 1's minute ends of day D are d0+60 to d0+86400. No lookahead: a checkpoint uses only rows known by t_c, and a prior uses t_c - 900 s to t_c. Control 1 minutes take their prior and forward moves from the same minute arrays, so a forward range touching a refused day is left out and counted.
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| a horizon the guard refuses | move and cost-unit columns empty, why_not_h holds the guard's refusal text, counted in COUNTS | a zero or a filled value |
| a checkpoint whose best level is P3 only | no event row, counted once in checkpoints_left_out_p3_only | a silent drop, one count per coin |
| a control 1 minute without a measurable prior or move | left out of its pool, counted in n_left_out and control1_minutes_left_out | a zero move |
| no GDELT item at a checkpoint | tone_mean empty, direction none | a zero tone |
| direction none | signed_cu empty, verdict SIZE ONLY | a signed value |
| fewer than 20 batches in a half, or control 2 n under 20 | verdict CANNOT TELL with its reason | PAYS or NO |
| a fall with no P1/P2 story in the 6 h before | one BIG_FALLS row saying none, n_p3_6h still given | no row |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 arguments | parse_args, admit, allowed_days, check_day_text, day_text, day_int, day0_of, day_of_s, next_day, prev_day | command line | coins, allowed days, paths | the only place a path enters; refusal before any read |
| L2 readers | load_module, read_cost, pct_bps, class_csv, read_class_day, write_atomic, tone_key, tone_day, read_tones, Prices | paths from L1 | values as stored | read only; caches read as they are (write_atomic only for a missing cache day, as V1.0) |
| L3 compute | column, day_events, event_rows, breadth_word, direction_of, state_of, half_of, cost_of, event_moves, minute_grid, control1_pools, matched_per_event, boot_ci, mean_or_nan, verdict_of, cell_row, table_cells, big_falls | readers' values | the quantities | one definition per quantity (6.3) |
| L4 writers | arrow_col, to_table, rows_table, events_table, peak_memory, run_receipt, find_receipt_tool | L3 tables | five parquet files, receipt | written once at the end |
| L5 entry | concat_events, run, main | arguments | exit 0, 2 or 3 | refuses before any output |
### 6.2 Components
```
main, parse_args, run
  load_module (guard), ref-coin check, admit (ALLOWED_CD, COINS), read_cost
  class_csv for every day to read (exit 3 before any write), load_module (adapters_v1) for MARKET
  read_tones (V1.0 tone cache; tone_day through the reader only for a missing day)
  for each asked day, one at a time, with the day before and after when read:
      read_class_day (V1.0 class cache)
      day_events: stories, checkpoints, count P3-only, P3 first-known times
      event_rows: keep P1/P2 checkpoints, one row per asked coin
      class rows outside the day window dropped
  Prices (guard_v9g.prices once per coin-day, own numpy copies)
  event_moves from Prices.at
  control1_pools over minute_grid: MATCHED; matched_per_event
  table_cells (cell_row with n_batches, boot_ci, verdict_of): TABLE
  big_falls with n_p3_6h: BIG_FALLS
  events_table, rows_table: five parquet files, then peak_memory and run_receipt with run_s and peak_rss_mb
```
Every function and class of src/news_drift_v1_1.py (the one file of src/), as the code holds them:
| def | layer | returns |
|---|---|---|
| Stop (class, __init__) | all | the refusal (exit 2) or unreadable input (exit 3) with its message |
| sha16_bytes | L2 | the 16-hex sha256 of bytes |
| sha16_file | L2 | the 16-hex sha256 of a file |
| add | all | adds a value to a named count of COUNTS |
| parse_args | L1 | the parsed command line (12 required arguments) |
| load_module | L2 | guard_v9g, adapters_v1 or the news reader loaded from its path, exit 3 if it cannot load |
| day_text | L1 | YYYYMMDD as YYYY-MM-DD |
| day_int | L1 | YYYY-MM-DD as int YYYYMMDD |
| day0_of | L1 | unix s of 00:00Z of a day |
| day_of_s | L1 | the day of a unix s by the guard day edges (d0, d0+86400] |
| next_day | L1 | the next calendar day |
| prev_day | L1 | the calendar day before |
| allowed_days | L1 | the days the guard allows for every asked coin |
| check_day_text | L1 | a day as int, refusing a bad text or a day on or after 20260601 |
| admit | L1 | coins, sorted allowed days and the allowed set, refusing before any read |
| read_cost | L2 | the cost in bps and its per-coin exceptions from the cost line |
| pct_bps | L2 | a percent text as bps |
| class_csv | L2 | the class.csv path of a day, exit 3 if missing |
| read_class_day | L2 | the class rows of one day through the V1.0 cache, and the cache path |
| write_atomic | L2 | writes a cache parquet through a .part file |
| tone_key | L2 | V1.0's tone cache key of a day |
| tone_day | L2 | one day's tone per item_id through the news reader |
| read_tones | L2 | tone per item_id of the days and the cache paths read |
| Prices (class: __init__, day, at) | L2 | guard_v9g prices once per coin-day as own numpy copies, or the guard refusal text; the log price and refusal reason at each time |
| column | L3 | a table column as a numpy array |
| day_events | L3 | one day's stories with their checkpoint columns, P3 news coins and P3 first-known unix s |
| breadth_word | L3 | small, large, very large (V1.0 meaning 3) |
| direction_of | L3 | down, up, none (V1.0 meaning 4) |
| state_of | L3 | with, against, flat, moving, quiet (V1.0 meaning 5) |
| half_of | L3 | H1 or H2 (V1.0 meaning 12) |
| cost_of | L3 | the coin's cost in bps |
| event_rows | L3 | the event rows: P1/P2 checkpoints, one row per asked coin |
| event_moves | L3 | prior, moves, cost units, state (empty for an empty prior, ruling 5) and btc_prior_bps of the event rows |
| minute_grid | L3 | every minute end of the days, d0+60 to d0+86400 |
| control1_pools | L3 | the MATCHED rows and the pool means per coin, half, direction, state, horizon |
| matched_per_event | L3 | the control 1 means set on each event row |
| boot_ci | L3 | the day-clustered bootstrap interval of the pooled excess |
| mean_or_nan | L3 | a mean, or empty for no values |
| verdict_of | L3 | the verdict and its reason, n read as n_batches |
| cell_row | L3 | one TABLE cell's numbers with n_batches_h1 and n_batches_h2 and control 2 (ruling 6 a) |
| table_cells | L3 | all TABLE cells |
| big_falls | L3 | the BIG_FALLS rows with n_p3_6h |
| arrow_col | L4 | one typed arrow column |
| to_table | L4 | a typed parquet table |
| rows_table | L4 | a typed table of rows sorted by its key columns |
| events_table | L4 | EVENTS sorted by story_id, coin, checkpoint_min |
| peak_memory | L4 | the peak memory of the process and its children in MB |
| run_receipt | L4 | the receipt written by the receipt tool run as its own command, run_s and peak_rss_mb in its check text |
| find_receipt_tool | L4 | the path of the receipt tool |
| concat_events | L5 | the event rows of all days joined |
| run | L5 | the exit code of the full run |
| main | L5 | the exit code, Stop turned into its message and code |
### 6.3 The quantity register
| quantity | defined in | unit | inputs | card name |
|---|---|---|---|---|
| allowed (coin, day) list | admit | - | coins, days, ALLOWED_CD | design step 1 |
| t_first, t_c, level_at, breadth, n_items, tone_mean | day_events | unix s, -, count, count, tone | rows known at t_c, tone per item_id | V1.0 meanings 2-4 |
| event or not | day_events | - | level_at P1 or P2 | meaning 1 |
| checkpoints_left_out_p3_only | day_events | count of story checkpoints | level_at P3 only | ASK Example 2 |
| P3 first-known times | day_events | unix s | P3 stories per coin or MARKET | meaning 6 |
| log price at a time, minute grid | Prices.at, minute_grid | log price, unix s | guard_v9g bins | design step 3 |
| prior_bps, move_bps_h, signed_cu_h, abs_cu_h, state | event_moves, state_of | bps, cost units | minute arrays, cost | V1.0 meanings 5, 6 |
| control 1 mean, n_minutes, n_left_out | control1_pools | cost units, counts | minute arrays | meaning 2 |
| n_batches per half | cell_row | count of distinct t_c | the cell's events with a measurable move | meaning 4 |
| cell numbers, excess, placebo | cell_row | cost units, counts | events, control 1 pools | design step 6, meaning 3 |
| ci_lo, ci_hi | boot_ci | cost units | excess per day | V1.0 meaning 11 |
| verdict, verdict_why | verdict_of | - | cell stats | meaning 5 |
| falls, n_p3_6h | big_falls | bps, count | minute arrays, P3 times | meaning 6 |
| peak memory | peak_memory | MB | resource usage of the process and its children | ASK Accepted when 4 |
### 6.4 Processes, threads and limits
One process when the caches are present (the full run). Only when a tone cache day is missing, V1.0's concurrent.futures pool of at most 3 processes runs, falling back to one by one when the pool cannot start (notebook 2026-12-08 23:09Z); a worker failure stops the run with exit 3 naming the day. No live process.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code | logged where |
|---|---|---|---|
| a day not in ALLOWED_CD, a day on or after 20260601, a coin or ref coin not in COINS | refuses before any read, names it, writes no output folder | 2 | stderr |
| a needed input cannot be read | stops, names the file, writes no output | 3 | stderr |
| done | five parquet files and the receipt written | 0 | receipt |
### 6.6 Speed and memory design
V1.0 measured 0.2 GB a day because it kept all P3 events (about 52,000 rows a day, 32 columns). This version reads one day at a time, keeps only P1/P2 checkpoint rows (about 830 a day) and an int64 array of P3 first-known times per coin, and drops the day's class rows before the next day. Prices: one guard call per coin-day into float64 minute arrays (116 x 1,440 x 5, under 10 MB), shared by events, control 1 and falls. Control 1 is computed in numpy on those arrays: per coin, prior and forward moves of every minute as vector differences, masks for not measurable, then group means by half, direction, state and horizon; no per-minute Python loop. Bootstrap vectorised (2,000 draws). Expected full run about 70 s; limit 300 s and 4 GB, measured on the real full run (L-149, ASK Accepted when 4).
### 6.7 Same output every time
Rows sorted by their key columns (answers.toml key_columns); bootstrap numpy default_rng(20261208); no wall clock in the five parquet files (times and peak memory only in the receipt).
### 6.8 Extension
A new cut is one more name in the cut list of table_cells; a new horizon is one more value in the horizon list; another event level set would be one argument of day_events, a new version.

## 7. Interfaces
### 7.1 The one command
The card's command as answers.toml holds it, word for word:
```
testlab/.venv/bin/python -B testlab/tools/news_drift_v1_1/src/news_drift_v1_1.py --coins COINS --ref-coin BTC --days DAYS --class-root ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/NEWS_CLASS_HISTORY/sealed --guard ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/story_states_v0_1/picture_v1/cont_model_v1/plan_ab/MODEL1/tool_v4/guard_v9g.py --class-code ${HOME_DIR}/volat_release/Live/news_class/current/code --reader-home ${HOME_DIR}/volat_release/Live/news_class/current/tree/team/LAYERS/tools/news_reader_v3 --for-root ${HOME_DIR}/volat_store/news_class_v1/frozen_root/volat-agent/forensics --packs ${HOME_DIR}/volat_store/news_class_v1/packs/news_v4 --cost-line ${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/PASS_LINE_20261207T172455Z.txt --cache ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_drift_v0_1/cache --out OUT_DIR (ask: Input "as V1.0", the same command with the new tool's path; ask Data it reads, the V1.0 caches read as they are). COINS is a comma list of guard_v9g.COINS, DAYS is YYYYMMDD days as a list or a range a..b (a range keeps only the allowed days and prints how many). --ref-coin is the coin whose prior fills btc_prior_bps, a guard_v9g.COINS coin, required, refused with exit 2 before any read otherwise (as V1.0, ruling news_drift_4). Every path is an argument, with no coin, day, story id or path inside the code (design Generic, R7, R13). guard_v9g, adapters_v1 and the news reader are loaded with importlib from the given paths, and the receipt tool is run as its own command through subprocess (as V1.0). Exit 0 with the five parquet files and the receipt written; exit 2 on a refusal before any read, with stderr naming the refused day or coin, for example "REFUSED: day 20251013 is not an allowed day (guard_v9g ALLOWED_CD) for BTC,ETH,SOL,HYPE,ZEC", and no output folder written (ask Example 3, design step 1, R12); exit 3 when a needed input cannot be read, with stderr naming the file and no output written
```
| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| (one command, no subcommand) | the full run | --coins, --ref-coin, --days (list or range a..b), the paths above, --cache, --out | five parquet files and the receipt | 0 / 2 / 3 |
### 7.2 Files and APIs other tools read
The five parquet files, columns as in answers.toml output_row and key_columns; V1.0's columns kept, the new columns added; a change of columns is a new version.
### 7.3 TOOL.json
N/A: the test lab keeps the command in answers.toml and the card (state.json); no TOOL.json is made under the keeper.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | testlab/.venv interpreter | testlab/.venv | PSF |
| pyarrow | 25.0.0 | testlab/.venv (B3 libraries row) | Apache-2.0 |
| numpy | 2.4.6 | testlab/.venv (B3 libraries row) | BSD-3 |
| stdlib | argparse, concurrent.futures, hashlib, importlib.util, os, resource, subprocess, sys (B4 imports, plus resource for peak memory, taken by level 1 at B7) | B4 | PSF |
| pyarrow.csv, pyarrow.parquet | parts of pyarrow 25.0.0 | testlab/.venv | Apache-2.0 |
### 8.2 Code rules
docs/CODING.md and RULES.md R1-R16: no coin, day, story id or path in the code (R7, R13); run with -B; pyright clean; small functions named for what they return; parquet read with named columns (R15b); class.csv read with pyarrow open_csv include_columns (C5 hook); lab readers called with named arguments (notebook 2026-12-09 01:09Z).
### 8.3 Shared code and copies
| copy in the home | source | role | sha16 | patched |
|---|---|---|---|---|
| src/news_drift_v1_1.py | testlab/tools/news_drift/src/news_drift.py | starting code, copied then changed as section 6 says | taken at B7 | yes: the four changes of ASK Job |
| none else | guard_v9g, adapters_v1, news_reader_v3 are loaded by importlib from their own paths | code | - | no |

## 9. Where everything is placed
### 9.1 The home
```
testlab/tools/news_drift_v1_1/
  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/news_drift_v1_1.py   the one command, all layers
  tests/                   the tester's tests (not read by the builder before B7)
  receipts/                the keeper's receipts and the real sample schema
```
### 9.2 Outside the home
| what | where |
|---|---|
| run outputs | --out, a new folder per run |
| caches | --cache, ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_drift_v0_1/cache (V1.0's, read as they are) |
| live outputs | N/A: no live service |
| runner jobs | N/A: run by the keeper and the readers as one command |

## 10. Settings
| key | meaning | example | required |
|---|---|---|---|
| --coins | comma list of guard_v9g.COINS | BTC,ETH,SOL,HYPE,ZEC | yes |
| --ref-coin | the coin whose prior fills btc_prior_bps, a guard_v9g.COINS coin (ruling news_drift_4) | BTC | yes, no default |
| --days | YYYYMMDD list or range a..b | 20251011..20251020 | yes |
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
N/A: no live service (ASK Not its job).

## 12. Tests
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| all | tests/ written by the TESTER at T2 | planted class rows (a story P3 at 0 and 15, P1 at 30), planted prices, planted refused day | the ask's examples and F1-F10 | testlab/k test |
### 12.2 Proof of meaning
Acceptance 2: example 1's EVENTS equal V1.0's stored EVENTS of the same call filtered to P1/P2; acceptance 3: three random cells recounted by the tester's code; test_real_ tests on the sealed class store, the V1.0 caches and guard_v9g prices, one at the guard's day edge.
### 12.3 Guards
| guard | what it checks | how |
|---|---|---|
| paths | no machine path in code | the keeper's level-1 scan (R7, R13) |
| type check | zero errors | pyright in testlab/k check |
| imports | only the B4 imports | level-1 scan |
| same output | a re-run gives the same rows | tester's re-run test |
| mutants | the tests catch planted faults | the keeper's mutant run at T3 |
### 12.4 Change and refactor gate
V1.0 against V1.1 on example 1's call: EVENTS of V1.1 equal V1.0's EVENTS filtered to level_at P1 or P2 (acceptance 2).
### 12.5 Performance
run_s and peak memory in the receipt of the real full run (116 days, 5 coins), against N1 and N2.

## 13. Release and install
| step | command | where | evidence |
|---|---|---|---|
| 1 build | B7 under the keeper | testlab/tools/news_drift_v1_1/src | testlab/k check |
| 2 register | B8 testlab/k check | the keeper's register | the keeper's receipt |
| 3 release | by the lab owner, not the builder | volat_release TestLab | the owner's release |

## 14. Operations
### 14.1 Watching it
The receipt (result, n_cases, n_pass, n_fail, run_s, peak memory) and COUNTS.parquet; TESTLAB reads them after each full run.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| class day missing | exit 3, stderr names the folder | nothing written | run news_class history_run_v1.py for that day |
| reader fails on a missing tone day | exit 3, stderr names the day | nothing written | check the reader paths |
| too slow or too big | run_s over 300 s or peak over 4 GB in the receipt | run finishes, receipt shows it | profile first, redesign |
| disk full | write error, exit 3 | no receipt | free space on the out disk |
### 14.3 Runbook
Normal run and re-run: the command of 7.1 with --out a new folder. Logs: stderr and the receipt.

## 15. Safety
Raw data only read, never changed; outputs only under --out; the V1.0 caches are read as they are; no data from 2026-06-01 on; no secrets.

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | the request, design and rulings |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml | the contract (command, input, output, keys, receipt) |
| decisions.toml | every design decision with its source |

## 17. Decisions
| id | decision | options considered | why this one | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1 | events are P1/P2 checkpoints, P3-only counted | all levels / P1 P2 only | about 3,400 P3 stories a coin a day fill every batch | about 830 event rows a day |, design meaning 1 |
| D2 | control 1 = every minute of the asked days, no news filter | news-free minutes / all minutes | no news-free minute exists in this feed (V1.0: MATCHED 0 rows) | the constant-mean model of event studies | same, design meaning 2 |
| D3 | pass line counts batches, not events | n / n_batches | stories of one batch share one price path | fewer PAYS cells | same, design meanings 4 and 5 |
| D4 | day by day, class rows dropped | all days in memory / one day at a time | 4 GB limit; V1.0 needed about 23 GB | memory is the price arrays and the P1/P2 rows | same, design meaning 7 |
| D5 | read the V1.0 caches as they are | new cache / V1.0's | complete for all 116 days, design "no new cache" | same names and keys as V1.0 | same, design Speed budget |
| D6 | --ref-coin required, no coin name in code | constant / argument | R7 | the command passes --ref-coin BTC | ruling news_drift_4 |
All decisions with their sources are in decisions.toml.

## 18. Words used
| word | means |
|---|---|
| story | the rows of one news_class cluster_id |
| t_first | smallest known_at_utc of the story's rows, in unix s |
| checkpoint, t_c | t_first + 0, 15 or 30 min |
| event | a story checkpoint whose best level known at t_c is P1 or P2, one row per asked coin it applies to |
| batch | the events sharing one t_c |
| cost unit | the coin's round-trip cost: 17 bps, HYPE 13 bps |
| prior | log move from t_c - 900 s to t_c |
| state | with, against, flat (or moving, quiet for direction none) |
| control 1 | the mean signed move over every measurable minute end of the asked allowed days of that coin and half, in the cell's state |
| control 2 | the mean of the P1/P2 events with direction none, signed in the cell direction, in its state |
| half | H1 2025-10-11 to 2025-12-31, H2 2026-01-01 to 2026-03-28 |
| cell | one TABLE row: cut, value, checkpoint, state, direction, horizon, coin |
| not measurable | a horizon or minute the guard prices cannot give |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| peak memory of the whole process tree: peak_memory uses the stdlib resource module (getrusage of self and children), which level 1 took at B7; the receipt tool's fixed schema has no notes column, so run_s and peak_rss_mb sit in the receipt's check text | settled at B7 | B7 | BUILDER |
| a tone cache day missing would make the tool write into V1.0's cache folder (same names as V1.0); the design says the caches are complete, so no write is expected | risk | B7, first full run | BUILDER |
| the full run of 300 s and 4 GB is only known on the real run, not on a planted one | risk | B7 real run, V1 | BUILDER, TESTER |
| many cells CANNOT TELL with 20 batches a half | risk | after the full run | TESTLAB reports, the owner decides |

## 20. Release checklist
- [ ] Every section filled or N/A with its reason; every fact with its source
- [ ] Every functional and non-functional requirement has a test that passed
- [ ] Guards of 12.3 all pass; mutants all caught
- [ ] Proof of meaning: the independent answer and the rebuild of a known real result EQUAL
- [ ] Performance measured on the full workload within section 3.2
- [ ] Tests from the install: check, units, one real run
- [ ] Docs of section 16 up to date in this edition
- [ ] 2 reviews answered point by point
- [ ] RUN_PROOF.md and BASELINE.tsv written; the same RELEASE sha16 in home, install and GitHub
