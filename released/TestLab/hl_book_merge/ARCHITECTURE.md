# ARCHITECTURE: hl_book_merge V0.1 (builder, TESTLAB test lab, 2026-12-23; status: DRAFT)

## 1. Identity
| field | value |
|---|---|
| tool | hl_book_merge (testlab/tools/hl_book_merge) |
| version | V0.1, the first edition |
| area | Lab (test lab tool, a one-time repair run for the words build) |
| owner seat | TESTLAB test lab: builder writes it, tester tests it, the step keeper holds the steps |
| reviewers | the keeper's independent review at each step; the tester at T1 to T3 |
| status | registered at B8 (2026-12-23); code in src/hl_book_merge.py equal to this file |
| asked by | Baker, repair item 1 (20261221T101822Z_baker_ac8812, 20261223T172615Z_baker_d9edcd), written down by the night lab owner in ASK.md, 23 Dec 2026 17:30Z; ruling 1 (testlab/rulings/hl_book_merge_1.md) |
| related | reads the stored books made by ONE_PLACE code/hl_book_minute_v0_1.py and the LAYERS day files; its outputs are read by HLInput and HLMinInput of words_build/P06/p06_dim7_book.py, then P06, P07, P09 are rebuilt by the words build |

## 2. Purpose and scope
### 2.1 The question it answers
Gives new HLBOOK_COIN.parquet books and new HYPE minute pilot files in which the minutes of the given days (the 16 days 16 to 22 Oct 2025 and 17 to 25 Nov 2025) that the stored book does not know are filled whole from the LAYERS day files, with new pin files and a parquet receipt that counts, per coin and day, what was kept and what was taken.
### 2.2 What it does NOT do
| expected | done instead by |
|---|---|
| make the books from the raw Hyperliquid books | ONE_PLACE code/hl_book_minute_v0_1.py (already done; the raw books lack the 16 days) |
| rebuild P06, P07, P09 or change words build settings | the words build, with its own command, after Baker reads the receipt |
| say whether repair item 1 is closed | Baker, from MERGE_RECEIPT.parquet |
| write into the stored files, their pins, words_days/HLBOOK, or any existing folder | nobody: these are read only |
| derive, round, average or carry forward a value, or work out a book age | nobody: rows are taken whole from one source |
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| tester | runs the one command once on the real files (card command, section 7.1) | the out folder and MERGE_RECEIPT.parquet |
| Baker | reads the receipt | MERGE_RECEIPT.parquet: counts and verdicts per coin and day |
| words build | points P06 at the new folder | HLBOOK_COIN.parquet, PINS.json, HLMIN/HYPE files, HLMIN/HLMIN_INPUTS.tsv |
### 2.4 Done means
One call with coins BTC,ETH,SOL,ZEC, hlmin-coins HYPE and the 16 days gives four HLBOOK files of 380,160 rows, every row outside the days equal to the stored row, known_after per day at least 1,440 on 16 to 22 Oct and 18 to 25 Nov (ZEC 22 Nov 1,439) and at least 1,189 on 17 Nov; PINS.json equal to the new files' sha256; every HYPE file outside the days byte equal to the old one and known_after on each day at least the day file's count; a separate recount by other code gives the same receipt numbers (ASK.md, Accepted when). Full run under 60 s, limit 300 s (ASK.md, Speed budget).

## 3. Requirements
### 3.1 Functional (numbered; each one tested, section 12)
| id | the tool must | test |
|---|---|---|
| F1 | refuse, writing nothing, when out exists (Example 3) | test of the out refusal, by the tester at T2 |
| F2 | refuse, writing nothing, when a stored HLBOOK file or a HYPE file differs from its pin (sha256, sha16) | pin refusal test |
| F3 | refuse, writing nothing, when a day file is missing, has other columns or types, or its t is not 1440 steps of 60 s | day file refusal tests |
| F4 | apply the minute rule per row: stored row when stored knows; else day file row whole when the day file knows; else stored row | Example 1 (BTC 20251017), Example 2 (BTC 20251016), planted conflict test |
| F5 | keep every row outside the given days equal value by value to the stored row; 380,160 rows | ALL_OTHER row test, real run |
| F6 | HYPE: same rule on the 22 book columns of each line whose as_of_utc meets a t of the day files; other columns and the first line as written; day file values in %.6g; other pinned files copied byte for byte | planted two-day HYPE set test |
| F7 | write PINS.json (files: sha256, bytes, rows, first_t, last_t) and HLMIN/HLMIN_INPUTS.tsv (file, sha16) of the bytes written | pin file tests; new files pass HLInput and HLMinInput |
| F8 | write MERGE_RECEIPT.parquet last, one row per coin and day plus ALL_OTHER, with the verdict OK or the first rule broken of ROWS, OUTSIDE_CHANGED, MIXED_ROW, KNOWN_LOST | receipt tests, test_real_ on the real sample |
| F9 | take every path, coin and day as an argument, none with a default | argument test |
### 3.2 Non-functional (each with a number and how it is measured)
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | one coin with 16 days under 5 s; full run under 60 s; limit 300 s | the keeper's real run at B7, time in .keeper/real_run.log |
| N2 | memory peak | about 4 tables of 380,160 rows by 23 float64 columns, one at a time: about 70 MB a coin, under 500 MB | the real run |
| N3 | disk written per run | about 4 x 50 MB parquet plus 273 HYPE text files (copied) plus small pins and receipt | sizes in the out folder after the real run |
| N4 | cores | 1 | the code: no pool |
| N5 | same output every time | same input gives byte identical HLBOOK files, pins and receipt (no wall clock in outputs) | re-run test into a second out folder |
| N6 | availability | N/A: a one-time command, not a service | - |
| N7 | text output | none as a report: the receipt is parquet; HYPE stays text only because HLMinInput reads text (R15, R15b) | the output list |
### 3.3 Constraints
Mac mini, the lab Python testlab/.venv with pyarrow 25.0.0 (B3 row libraries, k libs pyarrow). Inputs are on ${DATA_DRIVE} and ${HOME_DIR}/volat_release; no data is read from 1 Jun 2026 on (all 16 days are in Oct and Nov 2025). The stored files are 380,160 rows each, dated 24 Nov (ruling 1, Source).
### 3.4 Owner laws that apply (quote each with its date)
- "ALL TOOLS NEED TO BE MADE FOR REAL CASES FROM NOW ON" (owner, 7 Dec 2026 21:03Z): the tool reads the real stores as they are.
- The lab owner defines, the abilities implement (owner, 8 Dec 2026 06:50Z): every meaning comes from ASK.md and ruling 1.
- "never rule a date, coin or path as a default" (the lab owner, ASK.md Rules that apply): every path, coin and day is an argument.
- Rules R3 R6 R7 R9 R12 R15 R15b (testlab/keeper/RULES.md) and lesson NA005, set at B2.

## 4. Context
```
 stored HLBOOK_COIN.parquet + HLBOOK_INPUTS_V1.json     \
 LAYERS day files HLBOOK_COIN_D.parquet                  ==  [ hl_book_merge ]  ==  out folder  ==  P06 HLInput, HLMinInput; Baker
 HYPE HLMIN_HYPE_D.tsv + HLMIN_INPUTS_V7.tsv            /
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| ONE_PLACE/numbers HLBOOK_COIN.parquet | in | 23 columns, 380,160 rows | pin sha256 in HLBOOK_INPUTS_V1.json | words build (read only) |
| hl_book_seller_20261205/days | in | HLBOOK_COIN_D.parquet, 1,440 rows, same 23 columns | schema equal to the stored file, t 1440 steps of 60 s | LAYERS (read only) |
| hl_minute_20261110/HYPE | in | HLMIN_HYPE_D.tsv text | sha16 in HLMIN_INPUTS_V7.tsv | dim7_book (read only) |
| out folder | out | new books, PINS.json, HLMIN files, HLMIN_INPUTS.tsv, MERGE_RECEIPT.parquet | the card's receipt_fields and output_row | testlab builder |
| P06 p06_dim7_book.py | reader | the new files | HLInput l.752-773 and HLMinInput l.817-845 read them unchanged | words build |
| Baker | reader | MERGE_RECEIPT.parquet | the receipt table of ASK.md, Output | Baker |

## 5. Data (research-tool-design 0c)
### 5.1 Inputs (every one; data is never copied into the home, H8)
| input | setting key | path | format, edition | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| stored books | --stored-dir | stored-dir/HLBOOK_COIN.parquet | parquet, 23 columns: t int64 unix s minute end, 22 float64 book columns | about 50 MB each, 380,160 rows | sha256 and bytes equal to the pin file entry; t multiple of 60, steps of 60 | none: refuse |
| stored pins | --stored-pins | HLBOOK_INPUTS_V1.json | json, files: sha256 bytes rows first_t last_t | small | json loads; an entry for each coin | none: refuse |
| day files | --days-dir | days-dir/HLBOOK_COIN_D.parquet | parquet, same 23 columns and types | 1,440 rows each | present for each coin and day; schema equal to the stored file; t equal to the 1,440 minute ends of day D | none: refuse |
| HYPE minute pilot files | --hlmin-dir | hlmin-dir/COIN/HLMIN_COIN_D.tsv | tab text: a first line, a header, as_of_utc YYYY-MM-DDTHH:MMZ minute end | 273 files | sha16 equal to the pin row | none: refuse |
| HYPE pins | --hlmin-pins | HLMIN_INPUTS_V7.tsv | tsv: file, sha16 | small | rows for each hlmin coin | none: refuse |
| HYPE day files | --days-dir | days-dir/HLBOOK_HYPE_D.parquet | as the day files | 1,440 rows each | as the day files | none: refuse |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| HLBOOK_COIN.parquet, one a coin | out (a new folder, given by the caller) | parquet, the stored schema | 23 columns as stored, 380,160 rows, t sorted unique | P06 HLInput |
| PINS.json | out | json, the form of HLBOOK_INPUTS_V1.json | files: sha256, bytes, rows, first_t, last_t | P06 HLInput |
| HLMIN/COIN/HLMIN_COIN_D.tsv | out/HLMIN | text, the named exception: HLMinInput reads text | as the old file; changed book columns only | P06 HLMinInput |
| HLMIN/HLMIN_INPUTS.tsv | out/HLMIN | tsv, header "file	sha16" | file, sha16 of the bytes written | P06 HLMinInput |
| MERGE_RECEIPT.parquet | out, written last | parquet | coin, file, day, rows, known_before, known_day_file, known_after, rows_from_day_file, rows_equal_stored, verdict | Baker, tester |
### 5.3 Time
t is the minute END in unix seconds (int64), on both the stored files and the day files, matched by equal value. Day D holds t in (d0, d0+86400], d0 = D 00:00Z excluded, D+1 00:00Z included, the guard's day edges: the minute ending at 00:00 belongs to the day before. A HYPE line belongs to day D when its as_of_utc, read as a minute end, falls in that range; the file of D holds D 00:01 to D+1 00:00, so the minute D+1 00:00 of day D sits in the file of D, and day D's lines can also sit in no other file. No value is moved in time; nothing is read after 1 Jun 2026. The --days list is sorted and de-duplicated before use (parse_args).
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| a minute neither source knows | the stored row as stored (NaN stays NaN) | a filled, zero or carried value |
| a value missing in a HYPE line | empty text, the old files' own form (read at B7 in HLMIN_HYPE_20251117.tsv); a NaN or null day file value is written as empty text | a zero, 'nan' or a new word |
| a day of days with no stored rows at t | refusal ROWS on that receipt row | a silent pass |
| refusal before writing | a message naming the cause, exit 2, out not made | a partial folder |

## 6. Design
### 6.1 Layers (calls go down only; each layer one job)
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 arguments | parse_args: the nine named arguments, all required; days sorted and de-duplicated | the command line | paths, coin lists, day list | no default for any path, coin or day (F9) |
| L2 readers and paths | read_hlmin_pins, book_path, day_path, sha256_bytes, day_start, day_ends; stored books read by pq.ParquetFile(p).read() inside the checks and run | paths | tables and bytes as stored | read only; no computing |
| L3 checks before writing | refuse_inputs, calling check_stored, check_day_files, check_hlmin: out exists, pins, day files present, schema, t grid | L2 values | a Refusal with its message, or the day tables and HYPE bytes | nothing written before it passes (F1 to F3) |
| L4 rule | known_mask, count, rows_equal, merge_block, merge_book; HYPE: fmt, text_known, line_t, merge_hlmin_file, merge_hlmin; DayLookup holds a day file's rows by t | tables | new table, per-day counts | one definition each (6.3) |
| L5 verdicts | verdict_for: ROWS, OUTSIDE_CHANGED, MIXED_ROW, KNOWN_LOST in that order; receipt_row builds one receipt row | counts and tables | verdict words | the first rule broken wins |
| L6 writers | write_book, write_pins_json, write_hlmin, write_receipt; HLMIN_INPUTS.tsv written in run | new tables and bytes | files in out | out made once; receipt last |
| L7 entry | run (check, merge, write), main (exit codes) | arguments | exit 0 or 2; an unexpected error exits 1 (6.5) | refuses before any output |
### 6.2 Components
```
 src/hl_book_merge.py   one module, functions by layer L1 to L7
   main  ==  parse_args, run  ==  refuse_inputs  ==  per coin: ParquetFile.read, merge_book (merge_block, count)
                                                ==  per hlmin coin: merge_hlmin (merge_hlmin_file), or copy bytes
                                           ==  write_book, write_pins_json, write_hlmin, write_receipt (last)
```
### 6.3 The quantity register (one definition each)
| quantity | defined in (function) | unit | inputs | card / catalog name |
|---|---|---|---|---|
| known minute | known_mask | bool per row | spread_bp, book_age_s | known: spread_bp finite and book_age_s finite in 0 to 60 s (MAX_AGE 60.0) |
| day of a t | day_start, day_ends | YYYYMMDD | t | (d0, d0+86400] |
| new row source | merge_block, merge_book | stored or day | the two known masks | the minute rule |
| rows, known_before, known_day_file, known_after, rows_from_day_file, rows_equal_stored | count | int64 count | stored, day and new tables | receipt columns |
| row equal to stored | rows_equal | bool per row | stored and new rows, NaN equal to NaN | rows_equal_stored |
| verdict | verdict_for | word | counts, equality, row count | verdict |
| sha256 and sha16 | sha256_bytes (sha16 is its first 16 hex characters) | hex text | bytes | pins |
| known HYPE line, HYPE value text | text_known, fmt | bool, text | the line's book fields, a day file value | %.6g; NaN or null written as empty text |
### 6.4 Processes, threads and limits
One process, one thread, started by the caller. No pool, no child process. The keeper's real run stops it at 900 s; the design limit is 300 s. A hang is seen as no receipt in out.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| out exists, pin differs, day file missing, schema or t grid wrong | refuses before any output, names the file and the cause | 2 | stderr |
| a HYPE file whose header lacks a book column, or no pin row for an hlmin coin | refuses before any output, names the file | 2 | stderr |
| a write fails during the run | not caught in V0.1: the OSError ends the process with a traceback; the receipt is missing, so the folder reads as not a finished run | 1 (not 3) | stderr |
| a verdict other than OK | still writes every file and the receipt, with the verdict; Baker decides | 0 | the receipt |
| done | prints the out folder and the receipt row count | 0 | stdout |
### 6.6 Speed and memory design
Each stored book read once, all 23 columns, into memory (about 70 MB). The t index of the given days is built once from the day list and used for all coins. Each day file read once. The minute rule is vector work in pyarrow.compute (is_in on t, the known mask, if_else to choose the row index), then Table.take on a concatenation of stored and day rows, so whole rows move. HYPE: only the 2 to 3 files a day touches are parsed; the others are hashed and copied as bytes. No cache: the tool runs once.
### 6.7 Same output every time
Rows sorted by t as stored; the receipt sorted by coin, then file, then day with ALL_OTHER last; json written with sorted keys and a fixed indent; no time stamp inside any output; HYPE values from day files with %.6g. A re-run into a new out folder gives the same bytes.
### 6.8 Extension
A new coin is an argument (--coins, --hlmin-coins), new days are an argument (--days); no code change. A new verdict rule is one more check in verdict_for, after the four in order.

## 7. Interfaces
### 7.1 The one command
| subcommand | does | arguments (each with its rule) | writes | exit codes |
|---|---|---|---|---|
| (one command, no subcommand) | refuses, merges, writes, receipt last | --stored-dir, --stored-pins, --days-dir, --coins, --hlmin-dir, --hlmin-pins, --hlmin-coins, --days (YYYYMMDD comma list), --out (must not exist); all required, no default | out folder | 0 / 2 (1 on an uncaught write error, 6.5) |
| check, units, read, submit | N/A: a test-lab tool; tests are run by the keeper (testlab/k test), and the receipt is read with pyarrow | - | - | - |

The real run (the card's command, run by the tester once):
python3 -B testlab/tools/hl_book_merge/src/hl_book_merge.py --stored-dir ${DATA_DRIVE}/playground/ONE_PLACE/numbers --stored-pins ${DATA_DRIVE}/playground/ONE_PLACE/editions/DIM7_BOOK_V0_9_1/params/HLBOOK_INPUTS_V1.json --days-dir ${DATA_DRIVE}/judge_scratch/work_LAYERS/playground/hl_book_seller_20261205/days --coins BTC,ETH,SOL,ZEC --hlmin-dir ${DATA_DRIVE}/judge_scratch/work_LAYERS/playground/hl_minute_20261110 --hlmin-pins ${HOME_DIR}/volat_release/Strategy/dim7_book/DIM7_BOOK_V0_9/params/HLMIN_INPUTS_V7.tsv --hlmin-coins HYPE --days 20251016,20251017,20251018,20251019,20251020,20251021,20251022,20251117,20251118,20251119,20251120,20251121,20251122,20251123,20251124,20251125 --out ${DATA_DRIVE}/words_days/HLBOOK_MERGED_20261223

It needs no settings file and finds no folder by itself: every path is an argument.
### 7.2 Files and APIs other tools read
HLBOOK_COIN.parquet: the stored schema, unchanged (card input). PINS.json: the form of HLBOOK_INPUTS_V1.json. HLMIN files and HLMIN_INPUTS.tsv: the form HLMinInput reads (p06_dim7_book.py l.817-845). MERGE_RECEIPT.parquet: the card's receipt_fields. A change of any of these is a new edition through the keeper.
### 7.3 TOOL.json
N/A: a test-lab tool; its card is in .keeper/state.json (card) and the command above.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | the lab's testlab/.venv | testlab/.venv | PSF |
| pyarrow, pyarrow.parquet, pyarrow.compute | 25.0.0 | B4 imports in .keeper/state.json | Apache 2.0 |
| hashlib, json, argparse, math, pathlib, sys | standard library | - | PSF |
### 8.2 Code rules
docs/CODING.md and check_code: parquet read as ParquetFile(p).read(columns=...) (CA023); pyarrow.compute as pc.call_function(name, [args]) (CA013); no machine path in code (all paths are arguments); run with -B; pyright clean; small functions named for what they return; docstrings say inputs, outputs, refusals; no probe left in src.
### 8.3 Shared code and copies (H1-H3, H17, 0d)
| copy in the home | source | role | sha16 | patched |
|---|---|---|---|---|
| none | - | the reader rules of p06_dim7_book.py HLInput and HLMinInput, and the form of hl_book_minute_v0_1.py, are followed, not copied | - | no |

## 9. Where everything is placed
### 9.1 The home (testlab/tools/hl_book_merge)
```
hl_book_merge/
  ASK.md SCOPE.md ARCHITECTURE.md decisions.toml READ_BACK.md answers.toml
  src/hl_book_merge.py        the one command, layers L1 to L7
  tests/                      the tester's tests (locked at T1/T2)
  proof/                      read-only proof scripts of the builder at B7
  .keeper/                    the step keeper's state and run logs
```
### 9.2 Outside the home
| what | where |
|---|---|
| the real run's out folder | the --out argument; for the real run ${DATA_DRIVE}/words_days/HLBOOK_MERGED_20261223 |
| caches | none |
| live outputs | none |
| runner jobs | none: the tester runs the command once |

## 10. Settings
N/A: no settings file. All nine inputs are required arguments (section 7.1), as the lab owner wrote: none has a default.

## 11. Running it on the Mac
### 11.1 Runner job
N/A: a one-time command run by the tester from the lab, not a runner job.
### 11.2 Live services (if any)
N/A: no service.

## 12. Tests (written first; small, planted, seconds; run by `units`)
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| L1 to L7 | tests/ written by the tester at T1/T2 | made-up tables copying the real schema of receipts/real_sample_schema.parquet | refusals, minute rule, HYPE lines, pins, receipt, verdicts | testlab/k test |
| real | tests named test_real_ | the real_sample stores: HLBOOK_BTC.parquet and HLBOOK_BTC_20251016.parquet | Example 2 and the day edge at 00:00 | the keeper's real run |
### 12.2 Proof of meaning
Examples 1 and 2 of ASK.md, worked by the lab owner's 13 Dec count and ruling 1: BTC 20251017 known_before 0, rows_from_day_file 1440; BTC 20251016 known_before 601, rows_from_day_file 839, rows_equal_stored 601. A separate recount by other code (a proof/ script at B7, and the tester at T3) of rows, known minutes and rows equal to each source per coin and day, and sha256 of new files against PINS.json (B3 row proof).
### 12.3 Guards (each contract of section 6 as a test)
| guard | proves | how |
|---|---|---|
| paths | no machine path in code | check_code and the keeper's R13 scan |
| direction | calls go down the layers only | serena references at B7 |
| nothing unused | every function used | pyright and ruff in k check |
| one definition | known minute defined once | known_mask only (6.3) |
| type check | zero errors | pyright in k check |
| schemas | outputs match the stored schema and the receipt fields | tests |
| same output | re-run byte identical | re-run test |
| isolation | the stored files unchanged | sha256 of the stored files equal to their pins after the run |
| home unchanged | N/A: no release step here | - |
| mutants | a planted conflict minute keeps the stored row | planted test (ASK.md, Generic) |
### 12.4 Change and refactor gate
N/A: the first edition.
### 12.5 Performance
The keeper's real run at B7 and the tester's real run: time of the full run against 60 s, limit 300 s.

## 13. Release and install (H20-H22, the seven steps of H21)
| step | command | where | proof |
|---|---|---|---|
| 1 change | edit src at B7 | testlab/tools/hl_book_merge | testlab/k test |
| 2 edition | B8 register | testlab/k check at B8 | the keeper's state |
| 3 to 7 | N/A: a test-lab tool run once; no install in volat_release, no GitHub step | - | - |
Rollback: N/A: the stored files are never written; the out folder is new.

## 14. Operations
### 14.1 Watching it
The tester reads stdout, exit code and MERGE_RECEIPT.parquet; Baker reads the receipt.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| out exists | exit 2, message names the folder | nothing written | give a new out folder |
| pin differs or day file missing or wrong | exit 2, message names the file | nothing written | ask the lab owner which file is right |
| run too slow | over 300 s | stopped by the caller | redesign first (ASK.md, Speed budget) |
| disk full or write fails | exit 1 and a traceback (no handler in V0.1) | no receipt in out | free space, run again into a new out folder |
| a verdict not OK | the receipt | all files written | Baker decides |
### 14.3 Runbook
Normal run: the card command in 7.1. Re-run: the same command with a new --out. Read the receipt: pyarrow.parquet.ParquetFile(out/MERGE_RECEIPT.parquet).read().

## 15. Safety
Never writes the stored books, HLBOOK_INPUTS_V1.json, words_days/HLBOOK, the HYPE files or HLMIN_INPUTS_V7.tsv; refuses an existing out folder; deletes nothing; no secret in the home; no data from 1 Jun 2026 on.

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | the request, the design and ruling 1 |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| decisions.toml | the meaning decisions, each with its source |
| src/hl_book_merge.py | the code |
| README.md, REQUIREMENTS.md, CHANGELOG.md, TOOL_CHECKLIST.md, TOOL_CARD.md, TOOL.json, DATA_DICTIONARY.tsv | N/A: a test-lab tool; section 3 here and the keeper's card hold them |

## 17. Decisions (one row per decision; the reasoning kept)
| id | decision | options considered | why this one (trade-off) | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1 | known minute: spread_bp finite and book_age_s finite in 0 to 60 s | spread only / spread and age | the 13 Dec order point 2, MAX_AGE 60.0 | the same test as P06 | ASK.md Meanings decided; a message of the owner |
| D2 | rows of the days: t equal to a t of the day files, day edges (d0, d0+86400] | by position / by t | t is the minute end on both sides | no shift between sources | ASK.md Meanings decided |
| D3 | minute rule per whole row, stored wins when it knows | per field / per row | the order: never mix two sources in a row | a known stored minute is never changed | ASK.md; ruling 1 |
| D4 | receipt counts per coin | together / per coin | ruling 1 | Example 2 stands as written | testlab/rulings/hl_book_merge_1.md |
| D5 | verdict order ROWS, OUTSIDE_CHANGED, MIXED_ROW, KNOWN_LOST | - | the Output table's order | the first rule broken is shown | ASK.md Output, Steps 5 |
| D6 | HYPE: same rule on 22 book columns, %.6g, others copied byte for byte | rewrite all / change only touched lines | the reader HLMinInput takes text; nothing else may change | HYPE files outside the days stay byte equal | ASK.md Meanings decided |
| D7 | refuse before writing on five causes | write and mark / refuse | never write a partial folder | out is made only after all checks | ASK.md Steps 1 |
| D8 | one module, one process, receipt written last | several modules / one | small tool run once | a missing receipt means an unfinished run | ASK.md Steps 6 |

## 18. Words used (one definition each)
| word | means |
|---|---|
| stored file | HLBOOK_COIN.parquet in --stored-dir, pinned in --stored-pins |
| day file | HLBOOK_COIN_D.parquet in --days-dir, 1,440 rows of day D |
| minute pilot file | HLMIN_COIN_D.tsv in --hlmin-dir/COIN, pinned in --hlmin-pins |
| t | the minute end, unix seconds, int64 |
| known minute | spread_bp finite and book_age_s finite in 0 to 60 s |
| minute rule | stored row when it knows; else the day file row whole when it knows; else stored row |
| ALL_OTHER | every row outside the given days, one receipt row a coin |
| sha16 | the first 16 hex characters of sha256 of the bytes |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| the real BTC 20251016 known_before may not be 601 | risk; ruling 1 says it is a fact for the tester's report | the real run | tester |
| the exact text HYPE files use for a missing value and the number form | answered at B7: empty text, numbers in %.6g form (5.4) | B7 | builder |
| HLMinInput's first-line and header form (l.817-845) | answered at B7: first line and header copied as written | B7 | builder |
| exit 3 on a failed write | not built in V0.1 (6.5): a write error exits 1 | a later edition | builder |
| a stored row at t inside the days that the stored file lacks | risk: ROWS verdict | the real run | tester |

## 20. Release checklist (ticked with evidence before step 5 of section 13)
- [ ] Every section filled or N/A with its reason; every fact with its source
- [ ] Every functional and non-functional requirement has a test that passed (k test run)
- [ ] Guards of 12.3 all pass; the planted conflict caught
- [ ] Proof of meaning: Examples 1 and 2 and the separate recount EQUAL
- [ ] Performance measured on the full workload within section 3.2 (the real run)
- [ ] Tests from the install: N/A, a test-lab tool
- [ ] Docs of section 16 up to date
- [ ] The keeper's reviews answered
- [ ] The receipt read by Baker
