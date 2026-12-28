# ARCHITECTURE: metrics_complete_check V0.1 (BUILDER3, 2026-12-13; status: BUILT, brought in line with src at B8)

Sources: ASK.md (request, design), lab owner rulings 1 to 13 (testlab/rulings/metrics_complete_check_1.md to
metrics_complete_check_13.md), SCOPE.md (B1), answers.toml (B5), decisions.toml (B6), src as it stands at B8, and the keeper's records
(.keeper/state.json, .keeper/t3_outside.json, .keeper/x1_trial_20261213T014123Z.json).

Read this first. answers.toml, SCOPE.md and the request are closed and hold older words. Where they differ, this holds:
| older text | what holds | from |
|---|---|---|
| a full coin in under 30 s (answers.toml claims, ASK.md) | at most 150 s with 8 workers; one coin-day at most 2 s with 1 worker | rulings 3, 10 and 11 |
| any coin of the 5 stored (answers.toml real_days) | ONE_PLACE/TABLE holds BTC only since 12 Dec 2026; another coin there is refused with exit 2 | ruling 13 point 5 |
| --list defaults to FULL_BUILD_LIST_V1.parquet (answers.toml command) | --list must be given; without it the run is refused with exit 2. No machine path may stand in src (R7) | src/mcc_args.py |
| the command without --workers (answers.toml command) | --workers N can be added; it is 8 when left out | ruling 10 point 2 |
| minute_t in the type and unit the file stores | int64, unix seconds, in the stored BTC files | the trial's reader, who opened one (X1 reply) |
| exit 0 when every row is PRESENT (SCOPE.md) | exit 0 when every row is PRESENT or NOT_IN_STORE | ruling 2 point 3 |

## 1. Identity
| field | value |
|---|---|
| tool | metrics_complete_check (testlab/tools/metrics_complete_check) |
| version | V0.1 (first edition, built under the step keeper) |
| area | TestLab (a check tool for Daily_Build, words_parts and Live) |
| owner seat | BUILDER3 builds; the lab owner (TESTLAB) owns the ask |
| reviewers | the keeper's independent reviewer at the steps it reviews; tester3 (T1 to V1) |
| status | built; T3 passed 2026-12-12T20:49:27Z, V1 2026-12-13T01:40:38Z, X1 2026-12-13T01:41:23Z (.keeper/state.json runs) |
| asked by | the owner, 12 Dec 2026 (a proper test that checks that all metrics are there from now on), written as ASK.md by the lab owner; source of the rulings a message of the owner |
| related | reads the stored big table (ONE_PLACE/TABLE) and FULL_BUILD_LIST_V1.parquet; meant to run after words_parts, the daily build and live, and nightly by Baker |

## 2. Purpose and scope
### 2.1 The question it answers
For a coin and a run of days: is every item of the full build list there for every minute of each day, as a value or an EMPTY with a
reason? The older count (one_table COVERAGE) counts files per coin-day; this counts items.
### 2.2 What it does NOT do
- Compute any metric or judge a value right: the builder's line-for-line proof does that.
- Write into any store, or fill a missing day: the build tools do that.
- Rebuild the list: FULL_BUILD_LIST_V1.parquet is read as it is.
- Choose coins or days: the caller gives them.
- Check the 77 model input / form / word items: on --kind table they are only written NOT_IN_STORE.
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| words_parts, daily build, live | run after writing a day | exit code; a day with exit 1 is not used |
| Baker | nightly over yesterday | the COMPLETE parquet and stdout lines |
| lab owner and readers | before using a coin and range | the COMPLETE parquet |
These are the users the request names. No build and no nightly duty has been wired to the tool by its builder.
### 2.4 Done means
Examples 1 to 3 of ASK.md give the exits and states of ruling 1 on planted copies; real days give one row per list_id with the states
and minutes of a separate recount; the two speed bars of N1 hold.

## 3. Requirements
### 3.1 Functional
All tests named here passed at T3 (56 of 56, .keeper/t3_outside.json).
| id | the tool must | test |
|---|---|---|
| F1 | write one row per list_id per coin-day (1,312 with the real list), columns coin, day, list_id, state, minutes_present, list order, days ascending | test_known_output_columns_and_types, test_known_day_folder_absent_two_days, test_property_one_row_per_list_id_and_exit_rule |
| F2 | a complete planted day gives every table line PRESENT with 1,440 and exit 0 (Example 1) | test_known_example1_complete_day |
| F3 | an EMPTY with label starting EMPTY: or class empty counts as present (Example 2, ruling 2 point 4) | test_known_example2_empty_with_reason |
| F4 | a deleted layer file gives MISSING 0 for every table line of that layer, table written, exit 1 (Example 3, ruling 1 point 1) | test_known_example3_deleted_layer, test_known_day_folder_absent_two_days |
| F5 | an EMPTY without a reason gives EMPTY_NO_REASON, also for a blank or null text; some minutes give PARTIAL | test_known_empty_no_reason, test_known_blank_text_no_reason, test_extra_null_text_is_empty, test_known_partial_minutes, test_property_state_follows_counts |
| F6 | model input / form / word items are NOT_IN_STORE 0 on --kind table, not a failure (ruling 2 point 3) | test_known_example1_complete_day, test_real_btc_20251015_rows_and_recount |
| F7 | count for day D only the minutes of (d0, d0+86400], each once | test_cutoff_day_edge_planted, test_cutoff_minute_at_day_end_belongs_to_day, test_real_day_edge_shifted_copy, test_known_duplicate_rows_count_once |
| F8 | refuse bad input with exit 2 and no table | the test_planted_ tests of the coin, days, root, list and --kind wparts; test_extra_day_text_not_eight_digits_refused |
| F9 | run on the real stores as they are | test_real_btc_20251015_rows_and_recount, test_real_day_edge_shifted_copy |
| F10 | look a line up by column AND window, and ignore rows of other lines | test_known_rows_of_other_lines_ignored |
| F11 | count an unreadable layer file as absent and name it | test_planted_unreadable_layer_file, test_extra_read_each_keeps_the_readable_file |
| F12 | put every pool worker just under the live jobs, or end the run (ruling 9) | the tests of tests/test_extra_priority.py |
No test leaves --list out; that refusal was read in src/mcc_args.py (required=True).
### 3.2 Non-functional
| id | need | target | measured |
|---|---|---|---|
| N1 | speed | BTC over all its stored days to 31 May 2026 at most 150 s with 8 workers; one coin-day at most 2 s with 1 worker | section 12.5 |
| N2 | memory peak | under 500 MB | not measured; each worker holds one layer file's key columns at a time |
| N3 | disk written per run | one parquet per coin, 1,312 rows per day | the bytes were not measured |
| N4 | cores | --workers, 8 when left out (ruling 10) | by design |
| N5 | same output every time | byte-identical on a re-run | test_known_rerun_same_bytes |
| N6 | availability | N/A: not a service, one run and exit |  |
| N7 | reads names and keys only | at most minute_t, column, window, text, label, class | columns= in src/mcc_read.py |
### 3.3 Constraints
The Mac mini, macOS: the priority call uses the system library /usr/lib/libSystem.B.dylib, so a run with more than one worker works only
there. The lab Python testlab/.venv with pyarrow 25.0.0 (B3 libraries row). The store on ${DATA_DRIVE} is only read. The tests and
the judge read no data from 1 Jun 2026 on; the tool itself has no such limit, the caller gives the days.
### 3.4 Owner laws that apply
- Real data always (7 Dec 2026): the tool reads the lab's stores as they are, with the guard's day edges.
- Parquet in, parquet out; never a text document as output.
- Never change raw data; the tool writes only its OUT folder.
- The design's rules R1 R2 R3 R4 R5 R6 R7 R9 R10 R13 R14 R15 (testlab/keeper/RULES.md), set at B2.

## 4. Context
```
 FULL_BUILD_LIST_V1.parquet  ---+
                                 +--  [ metrics_complete_check ]  --  COMPLETE_COIN_FIRST_LAST.parquet, exit code  --  builds, Baker, lab owner
 ONE_PLACE/TABLE coin day layer -+
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| FULL_BUILD_LIST_V1.parquet | in | list_id, kind, layer, name, window | ruling 2 point 2 | TESTLAB |
| ONE_PLACE/TABLE/coin=COIN/day=D/LAYER.parquet | in | minute_t, column, window, text, label, class | 15 columns as stored, ruling 2 point 2; BTC only since 12 Dec 2026, ruling 13 point 5 | daily build |
| words store of all coins (volat_store/words_days) | in, later | another layout | its reader is not built (ruling 2 point 1, ruling 13 point 5) | words_parts |
| COMPLETE parquet | out | coin, day, list_id, state, minutes_present | answers.toml output_row | this tool |

## 5. Data
### 5.1 Inputs
| input | argument | path | format | checked before the first read of a day |
|---|---|---|---|---|
| the list | --list, required | ${HOME_DIR}/volat_lab/SEATS/TESTLAB/data_index/FULL_BUILD_LIST_V1.parquet | parquet, 1,312 rows: 1,235 table lines and 77 other items | opens and has the five needed columns, else exit 2 |
| table store | --root, required | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/TABLE, BTC only since 12 Dec 2026 | parquet, one file per layer per coin-day | the root and the coin=COIN folder exist, else exit 2 |
A missing day folder or layer file is not refused: its lines are MISSING.
### 5.2 Outputs
| output | where | fields | who reads it |
|---|---|---|---|
| COMPLETE_COIN_FIRST_LAST.parquet | the --out folder, made when missing | coin string, day int32 YYYYMMDD, list_id as stored, state string, minutes_present int32 | builds, Baker, lab owner |
| stdout | the caller | one JSON line per row that is PARTIAL, MISSING or EMPTY_NO_REASON (coin, day, list_id, state, minutes_present), and one plain line "unreadable layer file PATH" per such file | the caller |
A run over days that are not stored writes rows for them too: every calendar day from FIRST to LAST has its 1,312 rows.
### 5.3 Time
minute_t is the minute end in UTC, int64 unix seconds in the stored BTC files. The code also takes milliseconds, microseconds and
nanoseconds: it finds the unit from the size of the values (src/mcc_count.py minute_slots). A minute belongs to day D when d0 is before
minute_t and minute_t is at most d0 + 86400 (d0 = D at 00:00 UTC), so a minute ending at 00:00 belongs to the day before. Rows outside
that window, and rows with a null minute_t, are not counted. A time that is not on a whole minute counts for the minute it falls in.
The tool counts presence and predicts nothing, so there is no lookahead question.
### 5.4 Empty values and refusals
| case | word written | never |
|---|---|---|
| no row for the item in a minute | the minute is not counted; PARTIAL or MISSING | a filled value |
| text null, blank or EMPTY, with a reason (label starts EMPTY: or class is empty) | the minute counts as present | EMPTY_NO_REASON |
| text null, blank or EMPTY, without a reason | EMPTY_NO_REASON; that minute is not in minutes_present | PRESENT |
| a minute with both a good row and an EMPTY without reason | the same: the bad row wins | PRESENT |
| layer file or day folder absent, or file unreadable | MISSING, 0 | exit 2 |
| non-table item on --kind table | NOT_IN_STORE, 0 | MISSING |

## 6. Design
### 6.1 Layers
| layer | file | holds |
|---|---|---|
| L1 args | src/mcc_args.py | build_parser (the arguments), check_inputs, parse_days, day_start, day_names; Refused, the one error that gives exit 2 |
| L2 readers | src/mcc_read.py | read_list (the list), read_layer_each, read_layer_days and _read_one (key columns of layer files), no_empty_text (the footer's proof), day_of |
| L3 count | src/mcc_count.py | count_day (minutes per day, column, window), minute_slots, no_reason_rows, state_of |
| L4 writer | src/mcc_write.py | write_complete: one parquet per coin, written once |
| L5 entry | src/metrics_complete_check.py | main, check_coin, all_counts, layer_counts, the pools (Pools, threaded, batch_priority), day_rows, report |
### 6.2 Components
```
src/metrics_complete_check.py  main (L5)
   mcc_args.build_parser, mcc_args.check_inputs        (L1)  refusals, exit 2
   mcc_read.read_list                                  (L2)  the list, once per run
   check_coin, for each coin
      all_counts: stored_files lists the day folders; chunks_of and layer_paths make jobs (one layer, up to 8 days)
         layer_counts, one job, in a worker
            mcc_read.read_layer_each                   (L2)  one file at a time
            mcc_count.count_day                        (L3)
      day_rows with mcc_count.state_of                 (L3)  a state per list item
      report                                                 the stdout lines
      mcc_write.write_complete                         (L4)  OUT/COMPLETE_COIN_FIRST_LAST.parquet
```
src/mcc_count.py also takes two constants from the layers below it: DAY_SECS (mcc_args) and EMPTY_WORD (mcc_read).
### 6.3 The quantity register
| quantity | defined in | unit | from |
|---|---|---|---|
| minute of the day | mcc_count.minute_slots | 1 to 1,440; 0 is outside the day | minute_t, d0 |
| EMPTY without reason | mcc_count.no_reason_rows | rows | text, label, class |
| minutes_present | mcc_count.count_day | distinct minutes, 0 to 1,440 | minutes with a row and no EMPTY without reason |
| minutes with an EMPTY without reason | mcc_count.count_day | distinct minutes | internal, not written |
| state of a table line | mcc_count.state_of | word | the two counts above |
| NOT_IN_STORE | metrics_complete_check.day_rows | word | kind is not table line |
### 6.4 Processes, threads and limits
| case | what reads and counts |
|---|---|
| --workers 1 (or below) | the main thread, no pool and no priority call (rulings 12 and 13: measured, no gain) |
| more workers, under 200 layer files for the coin (PROCESS_FROM_FILES), as a run of one day | threads |
| more workers, 200 files or more | worker processes, one pool started once per run; threads where processes cannot start, as in a sandbox |
The day folders are listed by threads when there is more than one worker. Every pool worker, process or thread, first calls batch_priority:
pthread_set_qos_class_self_np(0x15, -4), priority 27, just under the live jobs at 31 and up, with normal disk reads (ruling 9). Each file
is read by the calling thread only (use_threads=False), so pyarrow starts no threads that would miss that priority.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code | said where |
|---|---|---|---|
| unknown coin, bad days, root missing, list unreadable or lacking a column, --kind wparts, a missing or unknown argument | refuses, writes nothing | 2 | stderr |
| any row PARTIAL, MISSING or EMPTY_NO_REASON | writes the table | 1 | stdout, the parquet |
| every row PRESENT or NOT_IN_STORE | writes the table | 0 | the parquet |
| a layer file there but unreadable | its table lines are MISSING, table written | 1 | stdout |
| the priority call refused, a worker killed, or OUT not writable | stops with a Python traceback; the table of that coin is not written | 1 | stderr |
The last row shares exit 1 with "something is missing": a caller is safe (the day is not used), but exit 1 without a COMPLETE file means a
crash, not a missing metric.
### 6.6 Speed and memory design
The list is read once. Each layer file is opened once and only key columns are read. The text column is most of a file's bytes, so the
footer is asked first: when its statistics show that no text is null, blank or EMPTY (no_empty_text), text, label and class are not read.
Without full statistics they are read. Counting marks minutes in a bit map per line, whole columns at once (numpy). Nothing is kept between runs.
### 6.7 Same output every time
Rows in list order within a day, days ascending, whatever worker ends first; no clock and no chance in the output; the file name is from
the arguments only.
### 6.8 Extension
A new store kind is a reader in src/mcc_read.py and its name in READERS of src/mcc_args.py; today check_coin reads the table layout only,
so it must also choose the reader. A new list edition is another --list file, no code change.

## 7. Interfaces
### 7.1 The one command
The contract's text, word for word from answers.toml (its older points are named at the top of this file):
```
testlab/.venv/bin/python -B testlab/tools/metrics_complete_check/src/metrics_complete_check.py --kind table --root ROOT --coins COIN[,COIN...] --days FIRST-LAST --list LIST_PARQUET --out OUT_DIR. --kind is table (now: the stored big table, ROOT = ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/TABLE) or wparts (the words_parts store; its reader is added when words_parts is released, until then --kind wparts is refused with exit 2, ruling 2 point 1). --list defaults to ${HOME_DIR}/volat_lab/SEATS/TESTLAB/data_index/FULL_BUILD_LIST_V1.parquet. Days are YYYYMMDD, one day or FIRST-LAST inclusive. Coins, days, root, list and out are arguments; no coin, layer or path is written in src (design Generic, R7). Writes OUT_DIR/COMPLETE_<COIN>_<FIRST>_<LAST>.parquet per coin and prints one line per row whose state is not PRESENT or NOT_IN_STORE. Exit 0 when every row is PRESENT or NOT_IN_STORE, 1 when any row is PARTIAL, MISSING or EMPTY_NO_REASON (the table is still written), 2 refused input with no table written: unknown coin (no coin=COIN folder under ROOT), bad day range (not YYYYMMDD, first after last), ROOT missing, list file unreadable or lacking a needed column, or --kind wparts before its reader exists (ruling 1 point 1)
```
What differs today: --list must be given, and --workers N may be added. A command to copy is in 14.3.
### 7.2 Files and APIs other tools read
The COMPLETE parquet, its columns in 5.2; a change of columns is a new version.
### 7.3 TOOL.json
N/A: test-lab tools are described by answers.toml and the keeper's registration at B8.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where |
|---|---|---|
| Python | 3.11 | testlab/.venv |
| pyarrow | 25.0.0 | testlab/.venv (B3 libraries row) |
| numpy | as installed, version not looked up | testlab/.venv |
| argparse, concurrent.futures, ctypes, json, pathlib | standard library | |
numpy, concurrent.futures and ctypes came in at B7; the imports row of B4 does not name them.
### 8.2 Code rules
docs/CODING.md and the keeper's level 1: no store path, coin or layer name in src (R7), run with -B, pyright clean, parquet read with
ParquetFile(p).read(columns=...) (CA023), pyarrow.compute through pc.call_function (CA013), small functions with docstrings.
### 8.3 Shared code and copies
N/A: the shared base held no function at B3; nothing copied.

## 9. Where everything is placed
### 9.1 The home
```
testlab/tools/metrics_complete_check/
  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml READ_BACK.md
  src/metrics_complete_check.py src/mcc_args.py src/mcc_read.py src/mcc_count.py src/mcc_write.py
  tests/    (the tester's, locked)
  judge/recount_real.py   (the V1 judge)
  proof/    (the builder's measurements, program and parquet)
  receipts/ .keeper/      (the keeper's)
```
### 9.2 Outside the home
| what | where |
|---|---|
| run output | the --out folder the caller gives |
| caches | none |
| live outputs, runner jobs | N/A: run by the caller |

## 10. Settings
| argument | meaning | example | required |
|---|---|---|---|
| --kind | store kind | table | yes |
| --root | store root | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/TABLE | yes |
| --coins | coins, comma separated | BTC | yes |
| --days | YYYYMMDD or FIRST-LAST | 20251015 | yes |
| --list | the build list | ${HOME_DIR}/volat_lab/SEATS/TESTLAB/data_index/FULL_BUILD_LIST_V1.parquet | yes |
| --out | output folder | a scratch folder | yes |
| --workers | parallel readers; below 1 counts as 1 | 8 | no, 8 when left out (ruling 10) |
Fixed in src/metrics_complete_check.py: up to 8 days per job (CHUNK_DAYS), processes from 200 files (PROCESS_FROM_FILES), the priority of
ruling 9 (QOS_CLASS, QOS_OFFSET). There is no settings file.

## 11. Running it on the Mac
### 11.1 Runner job
N/A: a check run by the build that wrote the day, or by Baker's nightly duty; no runner job of its own.
### 11.2 Live services
N/A: not a service.

## 12. Tests
### 12.1 Unit tests per layer
| layer | test file | planted data | checks |
|---|---|---|---|
| L1 to L5 | tests/test_mcc.py | copies of the real schemas, read at run time, with planted faults; two tests on the real BTC day 20251015; two speed tests on the real store | F1 to F11, N1, N5 |
| L1, L2, L5 | tests/test_extra_lines.py | a real layer file and a broken one | day text, the kept readable file, the script entry |
| L5 | tests/test_extra_priority.py | a stand-in system library and process pool | F12 |
| L5 | tests/test_extra_process_fallback.py | a process pool that refuses to start | threads take over |
| L3, L5 | tests/test_extra_faults.py | null texts, unequal lists | the planted faults T3 had left alive |
Proven at T3, receipt receipts/receipts.parquet: 56 of 56 tests pass and every line of src is run by a test (320 of 320); of a random
sample of 60 planted faults (from 1,056) one survived, mcc_count.x__codes__mutmut_17, which cannot give another result (.keeper/t3_outside.json).
### 12.2 Proof of meaning
V1, judge/recount_real.py, which imports nothing from src or tests (.keeper/state.json runs, step V1). Score 1.0 in both halves: every
row, exit code and printed line equal to the judge's recount. First half 15 Oct, 15 Nov, 15 Dec 2025; second half 15 Jan, 15 Feb,
15 Mar 2026; BTC. Each half had the real days, a copy of its first day with six planted changes, and the range over all stored days to
31 May 2026, of which the rows of the three fixed days were compared.
X1: a fresh agent ran the command from these documents on a made-up list of 6 items and two days, and got the five states it expected.
Its three unclear points (type of minute_t, speed bar and workers, --workers missing from the command) are answered at the top of this file.
### 12.3 Guards
| guard | shows | how |
|---|---|---|
| paths and coins | no store path or coin in src | keeper level 1 scan (R7) |
| type check | zero errors | pyright in the keeper's check |
| same output | a re-run is byte-identical | test_known_rerun_same_bytes |
| read only | the store is left as it was | test_planted_writes_nothing_into_store |
| real data | works on the real store | test_real_ tests, run by the keeper |
### 12.4 Change and refactor gate
N/A: first edition.
### 12.5 Performance
Wall seconds of the present reading code. The load of the Mac was mostly not recorded, and it moves these times a lot.
| run | seconds | source |
|---|---|---|
| BTC, 264 stored days, 8 workers, the T3 run that passed (20:48Z) | 30.8 | .keeper/t3_outside.json |
| the same, two earlier T3 runs | 93.1 and 91.3 | ruling 11 |
| the same, the T3 run of 20:05:56Z, over the bar | 245.0 | ruling 12 point 5 |
| the same with 12 workers | 124.7 and 65.3 | ruling 11 |
| one BTC day, 1 worker, the T3 run that passed | 0.48 | .keeper/t3_outside.json |
| one BTC day, 1 worker, two T3 runs over the bar | 3.93 and 3.87 | ruling 12 |
One BTC day (20251015), 1 worker, a new process each time, 10 runs per form, the files already in memory (proof/speed_one_day.parquet, table in ruling 13):
| form | median wall s | range s |
|---|---|---|
| nice 0, as src is | 0.359 | 0.336 to 0.402 |
| nice 0, with the priority call | 0.379 | 0.340 to 0.398 |
| nice 15, as src is | 0.372 | 0.349 to 0.422 |
| nice 15, with the priority call | 0.373 | 0.337 to 0.399 |
One day from a cold disk is not measured. The full-coin bar was 30 s in the request and 60 s in ruling 3; ruling 11 moved it to 150 s
because the tool missed 60 s.

## 13. Release and install
| step | command | where | shown by |
|---|---|---|---|
| register | testlab/k check at B8 | the lab's tools index, written by the keeper | the tick of B8 |
A release into volat_release is a locked step of the lab owner's side, not this seat's.

## 14. Operations
### 14.1 Watching it
The caller reads the exit code; Baker reads the nightly parquet.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| store root missing (disk not mounted) | exit 2, stderr | nothing written | mount the disk, run again |
| another coin than BTC on ONE_PLACE/TABLE | exit 2, unknown coin | nothing written | no reader for the store of all coins yet (19) |
| a day not built | exit 1, MISSING rows | table written | rebuild the day with the daily build |
| a layer file damaged | exit 1, its lines MISSING, the file named on stdout | table written | rebuild that layer's file |
| exit 1 and no COMPLETE file | a traceback on stderr | a crash, not a missing metric | read the traceback, run again |
| run slow | over the bars of N1 | it finishes all the same | look at the load of the Mac; ask for fewer days per run |
### 14.3 Runbook
One day, from the lab's folder, OUT_DIR a folder of the caller:
```
testlab/.venv/bin/python -B testlab/tools/metrics_complete_check/src/metrics_complete_check.py --kind table --root ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/TABLE --coins BTC --days 20251015 --list ${HOME_DIR}/volat_lab/SEATS/TESTLAB/data_index/FULL_BUILD_LIST_V1.parquet --out OUT_DIR
```
Add --workers 1 for the single-reader form that the 2 s bar is about.

## 15. Safety
Read only on every store; writes only into --out, where a file of the same coin and days is replaced; no delete; no secrets; no network.

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | the request, design and rulings 1 to 13 |
| SCOPE.md | what it is and is not (B1) |
| ARCHITECTURE.md | this file |
| answers.toml | the contract (B5), with the older points named at the top of this file |
| decisions.toml | each meaning with its source (B6) |

## 17. Decisions
| id | decision | why | consequence | source |
|---|---|---|---|---|
| D1 | read the TABLE store now, wparts later | the words store did not exist | --kind wparts gives exit 2 | ruling 2 point 1 |
| D2 | a table line is found by layer file, column == name and window == window | the ruling gives it | other items are NOT_IN_STORE | ruling 2 point 3 |
| D3 | a reasoned EMPTY has a label starting EMPTY: or class empty | the store has no reason column | same rule for both stores | ruling 2 point 4 |
| D4 | EMPTY_NO_REASON wins over PRESENT and PARTIAL | an unexplained empty is the worse fault | one state per row | ruling 1 point 4 |
| D5 | day window (d0, d0+86400] | the guard's day edges, minute end UTC | a 00:00 minute counts for the day before | ASK.md Data it reads; real data law |
| D6 | exit 1 still writes the table; exit 2 writes none | the caller needs the rows | Example 3 gives rows | ruling 1 point 1 |
| D7 | key columns only, one layer file at a time per worker | speed and memory | no whole-file read | ASK.md Accepted when 2, ruling 3 point 1 |
| D8 | parallel readers, 8 by default | 12 were slower and used more processor time | --workers stays an argument | rulings 3 and 10 |
| D9 | worker priority by one call in each worker, not taskpolicy or nice | the older clamp also braked the disk | any answer but 0 ends the run | ruling 9 |
| D10 | no priority call with 1 worker | 40 measured runs showed no gain | the main thread keeps the caller's priority | rulings 12 and 13 |
| D11 | skip text, label and class where the footer shows no empty text | text is most of the bytes | a file without full statistics is read in full | builder, B7; equal to the recount at T3 and V1 |

## 18. Words used
| word | means |
|---|---|
| item | one row of the build list (one list_id) |
| table line | an item of kind table line: a layer, a column name and a window |
| present minute | a minute of day D with a row of the item, and no row of it that is an EMPTY without reason |
| EMPTY | a row whose text is null, blank or the word EMPTY |
| reason | label starting EMPTY: or class empty |
| day D | minutes ending after D 00:00 UTC up to and including D+1 00:00 UTC |
| worker | one thread or process that reads and counts layer files |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| the wparts reader: today the tool can check BTC only, while the request wants every coin | limit of this edition | when words_parts is released (ruling 2 point 1) | lab owner |
| the 77 model input / form / word items are checked nowhere | limit of this edition | with the wparts reader | lab owner |
| answers.toml says --list has a default, src requires it; no test leaves it out | difference from the contract | the next edition, or a corrected card | lab owner |
| why one day took 3.93 and 3.87 s at T3 is unknown; it did not come back in 40 runs or in the last T3 run | open question | if the 2 s test fails again: ruling 13 point 4 | lab owner |
| the full-coin run took 245.0 s once, over its bar | risk: a busy Mac | if the 150 s test fails again: ruling 12 point 5 | lab owner |
| a crash gives exit 1 like a missing metric | risk: a wrong cause is assumed | next edition | lab owner, BUILDER3 |
| memory peak and output bytes not measured (N2, N3) | question | next edition | BUILDER3 |

## 20. Release checklist
- [x] Every section filled or N/A with its reason
- [ ] Every requirement has a passing test: F1 to F12, N1 and N5 have one; N2 and N3 are not measured
- [x] Guards of 12.3 pass (T3)
- [x] Proof of meaning: planted states and the real recount agree (T3, V1)
- [x] Performance within the bars of N1 in the T3 run that passed; earlier runs over them are in 12.5
- [x] Real tests pass (T3, 2 of 2)
- [ ] Registered by the keeper at B8: the keeper's tick is the record
