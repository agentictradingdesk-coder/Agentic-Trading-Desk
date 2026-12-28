# ARCHITECTURE: midnight_gap_check V0.1 (builder3, 8 Dec 2026; status: DRAFT)

## 1. Identity
| field | value |
|---|---|
| tool | midnight_gap_check (testlab/tools/midnight_gap_check) |
| version | V0.1 (first edition, no CHANGELOG yet) |
| area | TestLab (a check tool of the daily build, run by the procedure keeper for baker) |
| owner seat | builder3 (build), the step keeper holds the steps |
| reviewers | the keeper's independent reviewer at each step, the tester at T2 and T3 |
| status | DRAFT |
| asked by | ; |
| related | reads the build's LOG.txt (build_day_v1), BUILT markers, the feed-day job folders and the feed_v2 day tars; read by baker P3 Q1 and the morning duty; method taken from holes_midnight_v1/known_midnight_gaps_v1.py lines 23-27 and 36-50 |

## 2. Purpose and scope
### 2.1 The question it answers
For a built day D: does D start with a midnight gap (book 'start' rows in D's feed-day gap files; on such a day, D-1 hour-23 trade and bookTicker rows received at or after D 00:00Z), and is each gap KNOWN (on the known-gaps list) or NEW (ask: Job).
### 2.2 What it does NOT do
It does not repair, rebuild, re-seal or refile anything; it does not list or read the lab days; it does not run on a day with no BUILT_D.ok; it does not decide a NEW gap is acceptable (the owner's choice, raised by baker); it does not re-measure the cold start from the live book files; it does not count mid-day breaks (ask: Not its job, Never recompute, Example 1; SCOPE.md).
### 2.3 Users and how they use it
| user | how (runner job, page, chain, live service) | what they read |
|---|---|---|
| the procedure keeper | P3 Q1, daily 09:30Z once D is built, one command per day | MIDNIGHT_D.parquet and the printed counts |
| baker | morning duty, the "midnight gaps" fact of each of the last seven days | the same parquet |
### 2.4 Done means
For each of 28 Nov to 7 Dec 2026 one NO_GAP row; for 26 Nov the rows of holes_midnight_v1/out/KNOWN_GAPS_MIDNIGHT_20261126.tsv, all KNOWN (depth 85 coins, BTCUSDT 94.785 s; trades 9 coins; book_ticker 35 coins, BTCUSDT 0.121 s with 24 rows missing); for 27 Nov 85 depth coins NEW (BTCUSDT 630.195 s, ADAUSDT 669.059 s); a no-gap day in under 1 s, a gap day under 300 s (ask: Accepted when, Examples 1-2, Speed budget).

## 3. Requirements
### 3.1 Functional (numbered; each one tested, section 12)
| id | the tool must | test |
|---|---|---|
| F1 | refuse a day with no NOTES_ROOT/built/BUILT_D.ok, exit 2, no parquet | the tester's Example 3 test |
| F2 | find the feed-day job from the last "feedday J<n> OK" line of D's LOG.txt, else the job folder whose book0 holds feedbook_D_gaps.tsv, else refuse exit 2 | T2 tests (27 Nov restart case) |
| F3 | no kind == start row in book0..book3: one row ALL/ALL, seconds 0, NO_GAP | Example 1 |
| F4 | per coin with a start row: a book_snapshot_25 row and a quotes row with from_us, to_us, seconds as written | Example 2 A and B |
| F5 | on a start-row day: D-1 hour-23 trade and bookTicker rows with recv_wall_ns >= D 00:00 counted per coin (rows_missing), window D 00:00 to the last such receipt | Example 2 A (from the 25 Nov tar) |
| F6 | tar missing or drive not mounted: one NOT_CHECKED row per group (trades, book_ticker) with the reason, exit 0 | T2 tests |
| F7 | status KNOWN when (day, feed_group) or (day, ALL) is in the --known parquet, else NEW; NO_GAP and NOT_CHECKED kept | Examples 2 A (KNOWN) and B (NEW) |
| F8 | never read or list the lab days folder; refuse a root inside it | Example 3 second part |
### 3.2 Non-functional (each with a number and how it is measured)
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | no-gap day under 1 s; gap day under 300 s limit (ask: Speed budget) | T3 run time on 6 Dec and 26 Nov |
| N2 | memory peak | N/A: four gap files of about 100 lines and one hour of two streams; no number in the ask | none |
| N3 | disk written per run | one small parquet; the hour-23 scratch removed after the read | T3 |
| N4 | cores | 1 | none |
| N5 | same output every time | the same parquet on a re-run of the same day | T2 test |
| N6 | availability (live services only) | N/A: not a live service | none |
| N7 | read only | nothing outside OUT_DIR is written but the temporary scratch, removed at the end (R16) | T2 test |
### 3.3 Constraints
Runs with testlab/.venv/bin/python -B and the B4 imports (pyarrow, pyarrow.parquet, tarfile, csv, re, argparse, pathlib, datetime, tempfile, shutil) plus sys for argv, stderr and the exit code. The D-1 tar lives on /Volumes/SEAGATE8, which may not be mounted (F6). The feed-day job folders are kept about 12 days (ask: What exists).
### 3.4 Owner laws that apply (quote each with its date)
read and write as fast as possible, read the data once, fast formats only, parquet, no text (R15, R15b). : all tools made for real cases (REAL DATA). The owner (7 Dec 2026): clean up after yourself, delete every in-between file (R16).

## 4. Context
```
 NOTES_ROOT/build_day_v1/D/LOG.txt + NOTES_ROOT/built/BUILT_D.ok + FEEDDAY_ROOT/<n>/book0..3/feedbook_D_gaps.tsv + TAR_ROOT/feed_v2_sealed_day=D-1.tar + known_gaps.parquet
   -->  [ midnight_gap_check ]  -->  OUT_DIR/MIDNIGHT_D.parquet  -->  procedure keeper P3 Q1, baker morning duty
```
| neighbour | direction | what passes | contract (file, schema, sha16) | owner seat |
|---|---|---|---|---|
| build_day_v1 LOG.txt | in | the feed-day job number | text lines, answers.toml input 1 | the build |
| BUILT_D.ok | in | presence only | answers.toml input 2 | the build |
| feedbook gap files | in | start rows: symbol, from_us, to_us, seconds | tab text with header, answers.toml input 3 | the feed day |
| feed_v2 day tar of D-1 | in | hour-23 trade and bookTicker: symbol, recv_wall_ns | parquet members, answers.toml input 4 | the recorder |
| known_gaps.parquet | in | day, feed_group, said | answers.toml input 5 | baker |
| MIDNIGHT_D.parquet | out | one row per (coin, feed_group) | answers.toml output_row | baker, the procedure keeper |

## 5. Data (research-tool-design 0c)
### 5.1 Inputs (every one; data is never copied into the home, H8)
| input | setting key | path (relative to its root) | format, edition | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| built marker | --notes-root | built/BUILT_D.ok | presence | tiny | exists, else refuse (F1) | N/A: written by the build |
| build log | --notes-root | build_day_v1/D/LOG.txt | text, UTC ISO first word | about 25 lines | absent: the folder fallback (F2) | N/A |
| gap files | --feedday-root | <n>/book0..book3/feedbook_D_gaps.tsv | tab text, header symbol kind from_us to_us from_utc to_utc seconds msgs_dropped hours | about 100 lines each | all four exist, else refuse naming the missing one | N/A: the job folders live about 12 days |
| D-1 day tar | --tar-root | feed_v2_sealed_day=D-1.tar, members sealed/day=D-1/{trade,bookTicker}/hour=23* | tar of parquet | one hour of two streams read | exists and readable, else NOT_CHECKED (F6) | N/A |
| known list | --known | the given file | parquet day, feed_group, said | tiny | exists and has the three columns, else refuse exit 2 | baker keeps it |
### 5.2 Outputs
| output | where (OUT, never inside the home or volat_release) | format | fields (DATA_DICTIONARY.tsv) | who reads it |
|---|---|---|---|---|
| MIDNIGHT_D.parquet | --out (ops/baker/midnight on the lab) | parquet | day, feed_group, coin, from_us, to_us, from_utc, to_utc, seconds, rows_missing, status, source (answers.toml output_row) | baker, the procedure keeper |
### 5.3 Time
The gap files' from_us/to_us stay int64 microseconds UTC as written; recv_wall_ns stays int64 nanoseconds UTC; from_utc/to_utc are the same instants as ISO UTC text. D 00:00:00Z is D (UTC) minus the 1970 epoch with datetime (day_start), computed once in microseconds and nanoseconds. A day is the UTC calendar day D; D-1 hour 23 means the sealed members hour=23* of D-1. No wall clock is read and no clock value is written but the data's own. Lookahead: N/A, a check of a past built day.
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| no start row | one row ALL/ALL, seconds 0, status NO_GAP, window null | a row per coin |
| coin with no start row on a gap day | no depth row | a live-file fallback gap |
| tar missing or not mounted | NOT_CHECKED rows, the reason in source | NO_GAP or zero rows_missing |
| depth rows | rows_missing null | a zero |
| no BUILT_D.ok | stderr "D not built: no BUILT_D.ok; its midnight gaps are not checked yet", exit 2 | a parquet |
| no feed-day job | stderr "no feed-day job found for D", exit 2 | a guessed job |

## 6. Design
### 6.1 Layers (calls go down only; each layer one job)
| layer | holds | input | output | contract (each a test, section 12.3) |
|---|---|---|---|---|
| L1 settings | parse_args | the command line | roots, day, known path, out | no path typed in the code (R13) |
| L2 readers | is_built, find_feedday_job, read_start_rows, read_hour23_receipts, read_known | paths | values as stored | read only; the scratch removed |
| L3 compute | depth_rows, late_rows, mark_status | readers' values | rows | one definition per quantity |
| L4 writers | write_table, print_summary | rows | parquet, stdout | one write at the end |
| L5 entry | main | arguments | exit 0 / 2 | refuses before any output |
### 6.2 Components
```
main -> parse_args -> is_built -> find_feedday_job -> read_start_rows (4 files once)
     -> [no start row] NO_GAP row
     -> [start rows] depth_rows ; read_hour23_receipts (tar members to a temp folder, read, removed) -> late_rows
     -> read_known -> mark_status -> write_table, print_summary
```
### 6.2b Every file and function of src/
src/ holds one file, src/midnight_gap_check.py, with the class Refused and these functions:
| layer | function | does |
|---|---|---|
| L1 | parse_args | the command line: --day and the five roots |
| L1 | check_roots | refuse any root inside the lab days folder |
| L1 | day_start | D 00:00Z in us and ns, and D-1 |
| L1 | iso_utc | ISO UTC text of a microsecond instant |
| L2 | is_built | refuse a day with no BUILT_D.ok |
| L2 | find_feedday_job | last "feedday J(n) OK" line, else the folder holding book0's gap file, else refuse |
| L2 | read_start_rows | the four gap files read once, kind == start rows per coin |
| L2 | read_hour23_receipts | the D-1 tar present or a NOT_CHECKED reason; scratch folder made and removed |
| L2 | extract_and_count | extract the hour-23 trade and bookTicker members, count late rows per coin |
| L2 | read_late_columns | symbol and recv_wall_ns of the row groups that can hold a late receipt |
| L2 | read_known | the known-gaps parquet as (day, feed_group) pairs, refuse if a column is missing |
| L3 | row | one output row |
| L3 | depth_rows | book_snapshot_25 and quotes rows per start-row coin |
| L3 | late_rows | trades and book_ticker rows, or NOT_CHECKED |
| L3 | mark_status | KNOWN / NEW, and the row order |
| L4 | write_table | one parquet, written only when its content differs |
| L4 | print_summary | one line per group and the status counts |
| L5 | run | the steps in order, refusing before any output |
| L5 | main | entry, exit 0 or 2 |
### 6.3 The quantity register (one definition each)
| quantity | defined in (function) | unit | inputs | card / catalog name |
|---|---|---|---|---|
| D 00:00 bound | midnight_gap_check.day_start | us and ns | D | none |
| depth gap window | midnight_gap_check.depth_rows | us, s | start rows as written | seconds |
| rows_missing | midnight_gap_check.late_rows | rows | recv_wall_ns >= D 00:00 per coin | rows_missing |
| late window | midnight_gap_check.late_rows | us, s | D 00:00 to the last late receipt | seconds |
| status | midnight_gap_check.mark_status | word | rows, known list | status |
### 6.4 Processes, threads and limits
One process, no thread, no child process (tarfile in Python, no tar command); a gap day ends within the 300 s limit.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| a missing input | no marker, no job, a missing gap file or a bad known list: refuses before any output, names it | 2 | stderr |
| tar missing | NOT_CHECKED rows, run goes on | 0 | the parquet source column |
| done | parquet written, one line per group and the status counts printed | 0 | stdout |
### 6.6 Speed and memory design
The four gap files are read once with the csv module (tab), keeping symbol, from_us, to_us, seconds of kind == start rows. The tar is opened only on a start-row day; only members matching sealed/day=D-1/{trade,bookTicker}/hour=23* are extracted to one temporary folder, read on symbol and recv_wall_ns with ParquetFile.read_row_groups (row groups whose recv_wall_ns max is before D 00:00 skipped by their statistics), counted where recv_wall_ns >= D 00:00, and the folder removed. One parquet write at the end. No cache.
### 6.7 Same output every time
Rows sorted by feed_group in the order book_snapshot_25, quotes, trades, book_ticker, then coin; seconds as written for depth, (to - from)/1e6 for the late window; no wall clock in the output. A re-run of the same day writes a new file only if the content differs (ask: Where the output goes).
### 6.8 Extension
N/A: one tool, one table; a new coin appears from the gap files with no code change.

## 7. Interfaces
### 7.1 The one command
| subcommand | does | arguments (each with its rule) | writes | exit codes |
|---|---|---|---|---|
| check | N/A: no subcommands | none | nothing | none |
| units | N/A: tests run by testlab/k test | none | nothing | none |
| run | testlab/.venv/bin/python -B testlab/tools/midnight_gap_check/src/midnight_gap_check.py --day YYYYMMDD --notes-root NOTES_ROOT --feedday-root FEEDDAY_ROOT --tar-root TAR_ROOT --known KNOWN_PARQUET --out OUT_DIR | as answers.toml command | OUT_DIR/MIDNIGHT_D.parquet | 0 / 2 |
| read | N/A: the parquet is read by baker | none | nothing | none |
| submit | N/A: run by the procedure keeper, not filed as a job | none | nothing | none |
The card's one command (answers.toml command), word for word:
```
testlab/.venv/bin/python -B testlab/tools/midnight_gap_check/src/midnight_gap_check.py --day YYYYMMDD --notes-root ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes --feedday-root ${DATA_DRIVE}/judge_scratch/work_LAYERS/feedday --tar-root /Volumes/SEAGATE8/volat_archive/feed_v2 --known ops/baker/known_gaps.parquet --out ops/baker/midnight
```
### 7.2 Files and APIs other tools read
MIDNIGHT_D.parquet with the columns of 5.2: day, feed_group, coin, from_utc, to_utc, status, source text; from_us, to_us, rows_missing int64 (nullable); seconds float64.
### 7.3 TOOL.json
N/A: the test lab keeps the command in answers.toml and the keeper card.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | testlab/.venv | testlab/.venv | PSF |
| pyarrow | 25.0.0 | testlab/.venv | Apache-2.0 |
### 8.2 Code rules
docs/CODING.md and the keeper rules R1-R16: no machine path, no date text in code, run with -B, pyright and ruff clean, small named functions with docstrings.
### 8.3 Shared code and copies (H1-H3, H17, 0d)
N/A: testlab/base holds no function for this; the old tool's two measures are re-written as methods, not copied (ask: Closest existing tool, R2).

## 9. Where everything is placed
### 9.1 The home (dev tree: testlab/tools/midnight_gap_check)
```
midnight_gap_check/  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml  src/midnight_gap_check.py  tests/ (the tester's)
```
### 9.2 Outside the home
| what | where |
|---|---|
| run folders, ledger | --out, ops/baker/midnight on the lab |
| caches | N/A: none; the hour-23 temporary folder is removed in the same run |
| live outputs (services) | N/A: none |
| runner jobs | N/A: run by the procedure keeper directly |

## 10. Settings
| key | meaning | example | required |
|---|---|---|---|
| --day | the built day D | 20261206 | yes |
| --notes-root | the LAYERS notes root holding build_day_v1 and built | ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes | yes |
| --feedday-root | the feed-day job folders | ${DATA_DRIVE}/judge_scratch/work_LAYERS/feedday | yes |
| --tar-root | the feed_v2 day tars | /Volumes/SEAGATE8/volat_archive/feed_v2 | yes |
| --known | the known-gaps parquet | ops/baker/known_gaps.parquet | yes |
| --out | the output folder | ops/baker/midnight | yes |

## 11. Running it on the Mac
### 11.1 Runner job
N/A: a one-command check run by the procedure keeper at P3; no runner job.
### 11.2 Live services (if any)
N/A: not a live service.

## 12. Tests (written first; small, planted, seconds; run by `units`)
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| all | the tester's tests/ (written at T2, never read before B7) | made-up gap files and tables copying the real sample schema (feedbook_20261126_gaps.tsv) | F1-F8 | testlab/k test |
### 12.2 Proof of meaning
The old tool's output KNOWN_GAPS_MIDNIGHT_20261126.tsv and KNOWN_GAPS_MIDNIGHT_20261125.tsv matched row for row on the depth groups; one no-gap day of 28 Nov to 5 Dec other than 6 Dec gives NO_GAP (ask: Proven by) (proven at T3, receipt receipts/receipts.parquet).
### 12.3 Guards (each contract of section 6 as a test)
| guard | proves | how |
|---|---|---|
| paths | no machine path in code | keeper level 1 (R13) |
| mutants | the tests catch planted faults | a planted copy of a gap file with one start row added for one coin turns that day into one NEW coin; mutmut at T3 |
| type check | zero errors | pyright in testlab/k check |
| scratch | nothing left behind | the temporary folder is gone after a gap-day run |
### 12.4 Change and refactor gate
N/A: first edition.
### 12.5 Performance
Timed at T3 on the real 6 Dec (no gap, under 1 s) and 26 Nov (gap day with the 25 Nov tar, under the 300 s limit).

## 13. Release and install (H20-H22, the seven steps of H21)
| step | command | where | proof |
|---|---|---|---|
| 1 change | B7 build | testlab/tools/midnight_gap_check | testlab/k test |
| 2 edition | B8 register | the keeper | receipts/receipts.parquet |
| 3 install | the owner's release | released by the owner | N/A for the builder |

## 14. Operations
### 14.1 Watching it
The procedure keeper reads the printed counts at P3; baker reads the parquet in the morning duty.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| D not built | exit 2, stderr | nothing written | run again once BUILT_D.ok exists |
| job folder gone (older than about 12 days) | exit 2, stderr | nothing written | the day can no longer be checked; baker writes "not checked" |
| SEAGATE8 not mounted | NOT_CHECKED rows | depth rows still written | mount the drive and run again |
| disk full | write error, exit 2 | no parquet | free space |
### 14.3 Runbook
The command of 7.1 with the lab roots of answers.toml, one day a day after BUILT_D.ok.

## 15. Safety
Read only: nothing is repaired, refiled or deleted in the stores; the lab days are never listed; it writes only OUT_DIR/MIDNIGHT_D.parquet and its own temporary folder, removed in the same run.

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | the request and the lab owner's design and rulings |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml, decisions.toml | the contract and the decisions with sources |

## 17. Decisions (one row per decision; the reasoning kept)
| id | decision | options considered | why this one (trade-off) | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1 | a midnight gap is a start row (depth), on such a day, D-1 hour-23 rows received at or after D 00:00 (trades, book_ticker) | live-file fallback / start rows | ask Meanings decided | no false gaps on a normal day | ruling midnight_gap_check_3 (8 Dec 11:05Z, under) |
| D2 | a coin with no start row gets no depth row | fallback / none | ask Meanings decided | 85 false gaps avoided | ruling midnight_gap_check_3 |
| D3 | KNOWN when (day, feed_group) or (day, ALL) is on the list | day only / day and group | ask Steps 6 | list rows can name one group or all | ruling midnight_gap_check_3 |
| D4 | tar missing: NOT_CHECKED rows, exit 0 | refuse / NOT_CHECKED | ask Meanings decided | depth answer still given | ruling midnight_gap_check_3 |
| D5 | feed-day job: last OK line, else the folder holding feedbook_D_gaps.tsv, else refuse | log only / log then folder | ask Steps 2 (27 Nov restart) | 27 Nov checkable | ruling midnight_gap_check_3 |
| D6 | no BUILT_D.ok: refuse exit 2 | run / refuse | ask Steps 1, Example 3 | no check of an unbuilt day | ruling midnight_gap_check_3 |
| D7 | no start row: one NO_GAP row ALL/ALL, 0 s | no row / one row | ask Steps 4 | "no gap" is a written fact | ruling midnight_gap_check_3 |
| D8 | late window: D 00:00 to the last late receipt per coin | first / last receipt | ask Steps 5, the old tool lines 36-50 and KNOWN_GAPS_MIDNIGHT_20261126.tsv (BTCUSDT 0.121 s) | matches the old output | ruling midnight_gap_check_3 |
| D9 | output OUT/MIDNIGHT_D.parquet, a re-run writes only if the content differs | overwrite / write on change | ask Meanings decided | written once (R15b) | ruling midnight_gap_check_3 |
| D10 | depth window as written in the start row, never re-measured | re-measure / as written | ask Never recompute | no live-file reads | ruling midnight_gap_check_3 |

## 18. Words used (one definition each)
| word | means |
|---|---|
| D | the built day checked (UTC calendar day) |
| start row | a gap file row with kind == start: the book missing from 00:00Z |
| depth groups | book_snapshot_25 and quotes |
| late rows | D-1 hour-23 trade or bookTicker rows with recv_wall_ns at or after D 00:00Z |
| feed-day job | the runner job n of the feedday step of D |
| known list | the parquet of (day, feed_group, said) kept by baker |

## 19. Risks, open questions, what to revisit
| item | kind (risk / question / revisit) | when it is decided | who |
|---|---|---|---|
| the tar members' schema (symbol, recv_wall_ns) taken from the ask, the tar not yet opened | risk | B7 on the real 25 Nov tar | builder |
| ops/baker/known_gaps.parquet may not exist yet (baker seeds it) | risk | T2 / before P3 use | baker |
| the late window's seconds are (last receipt - D 00:00); to be matched with the 26 Nov old output | question | B7 judge | the judge |
| a second run of the same day writes only if the content differs: how a changed answer is named | question | B7 judge | the judge |

## 20. Release checklist (ticked with evidence before step 5 of section 13)
- [ ] Every section filled or N/A with its reason; every fact with its source
- [ ] Every functional and non-functional requirement has a test that passed (job numbers)
- [ ] Guards of 12.3 all pass; mutants all caught
- [ ] Proof of meaning: the independent answer and the rebuild of a known real result EQUAL
- [ ] Performance measured on the full workload within section 3.2 (job number)
- [ ] Tests from the install with the dev tree and GitHub forbidden: check, units, one real run, ISOLATION OK
- [ ] Docs of section 16 up to date in this edition; the agent card set passed a blind agent
- [ ] 2 reviews answered point by point
- [ ] RUN_PROOF.md and BASELINE.tsv written; the same RELEASE sha16 in home, install and GitHub
