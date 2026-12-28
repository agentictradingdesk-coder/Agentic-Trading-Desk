# ARCHITECTURE: news_class_v1_6 V1.6 (BUILDER, 2026-12-09; status: DRAFT)

## 1. Identity
| field | value |
|---|---|
| tool | news_class_v1_6 (test lab home testlab/tools/news_class_v1_6; the edition after Live/news_class/LIVE_NEWS_CLASS_V1_5) |
| version | V1.6 (V1_5 with only the writer's row loop changed, design "Closest existing tool") |
| area | Live (news_class service) |
| owner seat | BUILDER (code); Scribe owns the news_class service (ask: Requester) |
| reviewers | the TESTER (steps T1-T3) and the keeper's independent reviews |
| status | DRAFT, not released |
| asked by | Scribe, 2026-12-09T02:20Z, from TESTLAB's message ops/labowner/20261209T020916Z_from_testlab_news_class_bare_cr.md and maestro's message 20261209T021313Z_maestro_7c7978; owner's words: none (ask: Requester) |
| related | reads V1_5's code folder ${HOME_DIR}/volat_release/Live/news_class/LIVE_NEWS_CLASS_V1_5/code (nc_l0_base, nc_l1_settings, nc_l2_inputs, nc_l3_classify, nc_l4_store, adapters_v1, history_run_v1); read by the live service, the history run and TESTLAB's news_drift (ask: Who uses it) |

## 2. Purpose and scope
### 2.1 The question it answers
Can a class.csv that holds a text field with '\r' or '\n' be read back as one row per record by Python's csv and by pyarrow read_csv? V1_6 writes such a field with each '\r' and '\n' replaced by one space, so every reader sees exactly MANIFEST rows lines of 24 fields (ask: Job, Output).
### 2.2 What it does NOT do
| nearest expectation | who does it instead |
|---|---|
| change the classifier, rules, coins or any clean row | nobody: they stay V1_5's, byte-identical (ask: Not its job) |
| switch the live service | Scribe writes the owner's paste after the release (ask: Not its job) |
| re-make the 8 days in the sealed history store, run news_drift | TESTLAB, after the release (ask: Not its job) |
| find where the '\r' enters | nobody yet (ask: Not its job) |
| change class.csv's format | nobody: it stays the released text output (design: Speed budget) |
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| live news_class service | its writer write_class_csv | class.csv, MANIFEST.json |
| history run (history_run_v1.py) | re-makes one sealed day | class.csv, MANIFEST.json, the history receipt |
| TESTLAB | re-makes the 8 days after release, reads them in news_drift (pyarrow) | class.csv of 116 days |
| Scribe | decides whether the live service moves to V1_6 | the tests' result |
### 2.4 Done means
- A planted row with '\r', '\n' and '\r\n' in a title and in a second text column, written with ',' and with tab, reads back through Python's csv and pyarrow read_csv (newlines_in_values False and True) as one row of 24 columns (ask: Accepted when; design: Generic).
- Day 20251205 re-made gives csv rows = 52,523 = MANIFEST rows, 20251227 gives 22,756, 20260109 gives 50,371, 20260209 gives 50,715 (ask: Examples 1-2, Accepted when).
- Day 20260217 re-made keeps class_csv_sha16 a4f30fa041280363 and 49,200 rows; the same for all 108 clean days, each keeping the class_csv_sha16 of its MANIFEST.json (ask: Example 3; ruling testlab/rulings/news_class_v1_6_1.md).
- write_class_csv on day 20251205 within 10 % of V1_5's time; the 4 breaking days plus one clean day under 300 s (design: Speed budget).

## 3. Requirements
### 3.1 Functional
| id | the tool must | test |
|---|---|---|
| F1 | replace every '\r' and every '\n' of a str field value by one space, one for one ('\r\n' gives two spaces) | the tester's planted CR, LF, CRLF tests (T2 names them) |
| F2 | return a str value without '\r' or '\n', and every non-str value, unchanged | planted clean row byte-identical to V1_5's writer |
| F3 | write with csv.writer exactly as V1_5: same delimiter (',' or tab), lineterminator '\n', same quoting, tmp, fsync, os.replace | planted round trip with ',' and with tab |
| F4 | re-make a history day D through V1_5's history_run_v1 into OUT_DIR/sealed/day=D/class name/ with class.csv and MANIFEST.json | test_real_ tests on the history store days |
| F5 | keep a clean day byte-identical (class_csv_sha16 of MANIFEST.json) | test_real_ on 20260217 and one seeded clean day |
| F6 | refuse a day on or after 20260601, an --out inside the --code folder or inside the sealed store, before any read, exit 2, nothing written | planted argument tests |
| F7 | exit 3 naming the file when an input cannot be read | planted missing-input test |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | write_class_csv on day 20251205 within 10 % of V1_5; 4 breaking days plus one clean day under 300 s | the tester's time.perf_counter test (design: Speed budget) |
| N2 | memory peak | as V1_5's history run (one day of about 50,000 rows held once) | N/A: no new data held; V1_5 unchanged |
| N3 | disk written per run | one class.csv and one MANIFEST.json per day, as V1_5, in OUT_DIR only | the test's scratch folder |
| N4 | cores | --workers N, N at most 4, as history_run_v1 allows | the argument check |
| N5 | same output every time | byte-identical class.csv on a re-run (no clock, no random in the writer) | sha16 of two runs |
| N6 | availability | N/A: the live switch is not this tool (ask: Not its job) | - |
| N7 | Python version | the planted round trip passes under the service's S_PYTHON and the lab's python3 (design meaning 6) | the planted test on both |
### 3.3 Constraints
The Mac mini; the test lab Python testlab/.venv/bin/python with pyarrow 25.0.0 (B3 row libraries); the history store on ${DATA_DRIVE} read only; no data from 1 Jun 2026 on (R12); the code folder of V1_5 is read only (released).
### 3.4 Owner laws that apply
- "ALL TOOLS NEED TO BE MADE FOR REAL CASES FROM NOW ON" (RULES.md REAL DATA, ALWAYS).
- "read and write as fast as possible; read the data once; fast formats only" (R15, R15b); class.csv stays text as the released output (design: Speed budget).
- Never read data from 1 Jun 2026 on (R12); no day, coin or path literal in the code (R7); THE TEAM KEEPS MOVING (L-028).

## 4. Context
```
 GDELT packs + macro calendar --(V1_5 reader, adapters, classifier)--  [ news_class_v1_6 write_table ]  --  class.csv + MANIFEST.json  --  live service, history run, news_drift
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| V1_5 code folder (--code) | in | modules loaded with importlib: nc_l0_base CLASS_COLUMNS (24) and sha16_file, nc_l1_settings, nc_l2_inputs, nc_l3_classify, nc_l4_store (its write_table replaced in this process), adapters_v1, history_run_v1 | released, read only | Scribe |
| GDELT packs (--packs) | in | news items | ${HOME_DIR}/volat_store/news_class_v1/packs/news_v4 as V1_5 reads it | Baker |
| frozen root (--for-root), rosters (--rosters), calendar (--calendar V3) | in | V1_5's history run inputs | as history_run_v1 takes them | Scribe |
| sealed history store | in, read only | the "before" class.csv and MANIFEST.json of each day | 24 columns, MANIFEST rows and class_csv_sha16 | TESTLAB |
| OUT_DIR | out | sealed/day=D/class name/class.csv, MANIFEST.json, receipts/HISTORY_RUN_*.json | V1_5's shapes | the caller |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format, edition | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| V1_5 code | --code | ${HOME_DIR}/volat_release/Live/news_class/LIVE_NEWS_CLASS_V1_5/code | Python modules | small | the folder and each module file exist, else exit 3 naming it | N/A: released |
| GDELT packs | --packs | ${HOME_DIR}/volat_store/news_class_v1/packs/news_v4 | V1_5's packs | per day | read by V1_5's reader; a missing day file gives exit 3 naming it | Baker's pack job |
| frozen root | --for-root | ${HOME_DIR}/volat_store/news_class_v1/frozen_root/volat-agent/forensics | as V1_5 | - | exists, else exit 3 | N/A |
| rosters | --rosters | the ROSTER_monday.csv folder | csv | small | exists, else exit 3 | Scribe |
| sealed history store (before) | none, the tests read it | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/NEWS_CLASS_HISTORY/sealed/day=YYYYMMDD/class_r805d1aa7_cdc523713/ | class.csv (24 columns) and MANIFEST.json | about 50,000 rows a day | read only, never written | TESTLAB |
| live sealed store | none, the tests may read it | ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/news_class_v1/sealed/ | the same | 47 days | read only | N/A |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| class.csv | OUT_DIR/sealed/day=D/class name/ (never the sealed store, never the code folder) | text csv, V1_5's format (named exception: the released output, design Speed budget) | the 24 CLASS_COLUMNS: item_id, row, coin, stream, kind, level, rule, match, quality, cluster_id, n_sources, spread_min, source, source_kind, family, trust, published_utc, known_at_utc, time_rule, first_poll_after_start, title, url, rules_sha, roster_sha | the tests, later TESTLAB |
| MANIFEST.json | beside class.csv | json as V1_5 | day, class_name, rules_sha, coins_sha, rows, class_csv_sha16, code_sha16 | the tests |
| history receipt | OUT_DIR/receipts/HISTORY_RUN_first_last_class name.json | json as V1_5 | tool, tool_sha16, first, last, class_name, rules_sha, coins_sha, calendar, calendar_sources, workers, days, made, stopped, rows, seconds, first_roster_used_before, per_day | the tests |
### 5.3 Time
published_utc and known_at_utc are integer microseconds UTC (V1_5 INT_COLS). A history day D holds the rows V1_5's history_day keeps for D, on known_at_utc, as V1_5 cuts it; V1_6 does not touch the cut. The writer only rewrites characters inside text fields after classification, so it cannot add a look-ahead. Days on or after 20260601 are refused (R12).
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| an empty text field | written as V1_5 writes it (empty) | a space or a filler |
| a day V1_5 stops in the quiet window | STOPPED_QUIET_WINDOW in the receipt's per_day, as V1_5 | a made-up class.csv |
| a refused argument | stderr names it, exit 2, nothing written | a partial file |
| an input not readable | stderr names the file, exit 3 | a filled value |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 arguments | parse_args, refuse_args, _day, _inside, _in_sealed_store | the command line | named paths and days | every path is an argument (R7); refusals before any read |
| L2 load | missing_input, load_v1_5 (importlib from --code) | the --code folder | V1_5's module objects (V15_MODULES) | never copied; a missing module gives exit 3 |
| L3 clean | clean_value, clean_row | one row of values | the same row with '\r' and '\n' in str values as spaces | one definition of the clean step |
| L4 writer | write_table (V1_6), _write_rows, _batch_text, _rows_text, _getter; V1_5's write_class_csv, history_day, write_manifest call it | rows | class.csv (MANIFEST.json by V1_5) | tmp, fsync, os.replace |
| L5 entry | main, run_days | the arguments | exit 0 / 2 / 3 | runs V1_5's history run (chunk_job, receipt) in this process with V1_6's write_table in place |

Every def of src/news_class_v1_6.py (the one file of src/):
| def | layer | does |
|---|---|---|
| clean_value | L3 | a str holding '\r' or '\n' -> each one space; any other value -> the same object |
| clean_row | L3 | a list of values -> each through clean_value |
| _getter | L4 | operator.itemgetter of the columns, a tuple for any number of columns |
| _write_rows | L4 | the data rows into the open file, BATCH (16384) rows at a time |
| _rows_text | L4 | rows -> their text from csv.writer into a fresh StringIO |
| _batch_text | L4 | a batch's text as V1_5 writes it; written again from cleaned rows when it holds '\r' or more '\n' than rows |
| write_table | L4 | header then rows; tmp, fsync, os.replace; the tmp removed on any failure |
| parse_args | L1 | the command line -> namespace (argparse, exit 2 on unknown or missing) |
| _day | L1 | YYYYMMDD text -> int day or None |
| _inside | L1 | path is folder or under it (real paths) |
| _in_sealed_store | L1 | --out inside a 'sealed' folder, or under a folder whose 'sealed' holds day= folders |
| refuse_args | L1 | the reason for exit 2 or None (bad day, first after last, day on or after CUTOFF 20260601, workers outside 1-4, --out inside --code or a sealed store) |
| missing_input | L2 | the first input folder or V1_5 module file that does not exist |
| load_v1_5 | L2 | imports V1_5 from --code, puts write_table into nc_l4_store, returns history_run_v1 |
| run_days | L5 | V1_5's days, chunks and chunk_job in this process, then the receipt by V1_5's write_whole |
| main | L5 | parse, refuse (2), missing input (3), run (OSError gives 3), print the receipt path, 0 |
### 6.2 Components
```
 news_class_v1_6.py main
   -- parse_args, refuse_args
   -- missing_input, load_v1_5 (importlib: nc_l0_base, nc_l1_settings, nc_l2_inputs, nc_l3_classify, nc_l4_store, adapters_v1, history_run_v1)
   -- puts V1_6 write_table into V1_5's nc_l4_store module object for this process only
   -- run_days: history_run_v1 days, chunk_job (V1_5) -- write_class_csv -- write_table (V1_6: batches through csv.writer, cleaned rows only where a batch holds '\r' or '\n')
   -- files: OUT_DIR/sealed/day=D/class name/class.csv, MANIFEST.json, OUT_DIR/receipts/
```
### 6.3 The quantity register
| quantity | defined in | unit | inputs | name |
|---|---|---|---|---|
| a cleaned text value | news_class_v1_6.clean_value | text | one field value | design step 1 |
| a cleaned row | news_class_v1_6.clean_row | list of values | one row | design step 1 |
| class_csv_sha16 | V1_5 nc_l0_base.sha16_file (loaded, not copied) | 16 hex | the file as written | design step 3 |
| rows | V1_5 write_manifest | count | the rows written | design step 3 |
### 6.4 Processes, threads and limits
One process: run_days calls V1_5's chunk_job for each chunk one after the other in this process, so V1_6's write_table is the one that writes; --workers N (1 to 4) only sets the chunks, as the receipt's workers field. No thread and no process pool of its own.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| a day on or after 20260601, --out inside --code or the sealed store, bad --workers | refuses before any read, names it | 2 | stderr |
| an input or V1_5 module not readable | stops, names the file | 3 | stderr |
| done | class.csv, MANIFEST.json, receipt written | 0 | the receipt |
### 6.6 Speed and memory design
No cache and no new read. Rows are taken with operator.itemgetter and written BATCH (16384) at a time by csv.writer into a fresh StringIO; one check per batch (a '\r' in the text, or more '\n' than rows) decides whether the batch is written again from clean_row values, where str.translate runs only on a field that holds '\r' or '\n' (design: Speed budget). The translate table is built once at import.
### 6.7 Same output every time
No clock, seed or sort of its own; V1_5's order of rows is kept; a re-run writes the same bytes.
### 6.8 Extension
A new text column of CLASS_COLUMNS is cleaned with no change: every str value is cleaned (design meaning 3).

## 7. Interfaces
### 7.1 The one command
The card's one command, word for word (answers.toml command):
```
testlab/.venv/bin/python -B testlab/tools/news_class_v1_6/src/news_class_v1_6.py --code ${HOME_DIR}/volat_release/Live/news_class/LIVE_NEWS_CLASS_V1_5/code --first DAY --last DAY --out OUT_DIR --packs ${HOME_DIR}/volat_store/news_class_v1/packs/news_v4 --for-root ${HOME_DIR}/volat_store/news_class_v1/frozen_root/volat-agent/forensics --rosters ROSTERS_DIR --calendar V3 --workers N (design Reuses: history_run_v1 re-makes one history day in the tester's scratch, examples 1-3; ask Examples "call: re-make day D with the new edition's writer"). The file under src/ holds V1_6's write_table (design Steps 1-2: each str field value has every '\r' and every '\n' replaced by one space with str.translate, a value without them is the same object, then csv.writer exactly as V1_5: same delimiter, lineterminator '\n', same quoting, tmp, fsync, os.replace) and write_class_csv, history_day, write_manifest as V1_5 (design Reuses). V1_5's own modules (nc_l0_base CLASS_COLUMNS and sha16_file, nc_l1_settings, nc_l2_inputs, nc_l3_classify, adapters_v1, history_run_v1) are loaded with importlib from the --code folder, never copied, so the classifier, rules and coins stay V1_5's (ask Not its job, design Never recompute). DAY is YYYYMMDD, OUT_DIR is a scratch folder (never the sealed history store: ask Not its job, the store is TESTLAB's to re-make), ROSTERS_DIR is the weekly ROSTER_<monday>.csv folder history_run_v1 takes, N at most 4 as history_run_v1 allows. No day, coin or path inside the code: every path is an argument (R7). Exit 0 with each day's class.csv and MANIFEST.json written under OUT_DIR/sealed/day=D/<class name>/ and the history receipt; exit 2 on a refused argument (a day on or after 20260601, R12; an --out inside the --code folder or the sealed store) before any read, nothing written; exit 3 when an input cannot be read, stderr naming the file
```
As built: write_class_csv, history_day and write_manifest are V1_5's own functions (loaded, not in src/); src/ puts only V1_6's write_table into V1_5's nc_l4_store module object, so V1_5's write_class_csv writes through it.
| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| check | N/A: one command only, no subcommands (answers.toml command) | - | - | - |
| units | N/A: the tests run through testlab/k test | - | - | - |
| run (the command above) | re-makes days DAY..DAY with V1_6's writer | --code, --first, --last (YYYYMMDD, before 20260601), --out (scratch), --packs, --for-root, --rosters, --calendar, --workers (1 to 4) | OUT_DIR/sealed/, OUT_DIR/receipts/ | 0 / 2 / 3 |
| read | N/A: class.csv is read by its readers | - | - | - |
| submit | N/A: no runner job in the test lab | - | - | - |
### 7.2 Files and APIs other tools read
class.csv and MANIFEST.json in V1_5's shape (section 5.2); the module function write_table(path, cols, rows, delimiter=',') with V1_5's signature, so write_class_csv and the gold tables call it unchanged.
### 7.3 TOOL.json
N/A in the test lab: the card's command (answers.toml) is the tool's one command; a TOOL.json comes with the release (section 13).

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | testlab/.venv/bin/python (the lab's), and S_PYTHON of news_class.sh for the planted test | the command | PSF |
| argparse, csv, datetime, importlib, io, itertools, json, operator, os, sys, time | stdlib | B4 imports | PSF |
| pyarrow | 25.0.0, tests only (the read-back) | the lab venv | Apache 2.0 |
### 8.2 Code rules
docs/CODING.md and RULES.md; no machine path in code (R7); run with -B; pyright clean; functions small with docstrings saying inputs, outputs, refusals; no print debugging.
### 8.3 Shared code and copies
| copy in the home | source | role | sha16 | patched |
|---|---|---|---|---|
| none | V1_5 modules are loaded with importlib from --code, never copied | code | the receipt's tool_sha16 | no |

## 9. Where everything is placed
### 9.1 The home (testlab/tools/news_class_v1_6)
```
news_class_v1_6/
  SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/news_class_v1_6.py      the one file: arguments, load, clean, write_table, entry
  tests/                      the tester's (never read before B7)
  receipts/                   the keeper's (real_sample schema and rows)
```
### 9.2 Outside the home
| what | where |
|---|---|
| run folders | OUT_DIR, a scratch folder the caller gives |
| caches | none |
| live outputs | N/A: the live switch is not this tool |
| runner jobs | N/A in the test lab |

## 10. Settings
| key | meaning | example | required |
|---|---|---|---|
| --code | V1_5's code folder | ${HOME_DIR}/volat_release/Live/news_class/LIVE_NEWS_CLASS_V1_5/code | yes |
| --first, --last | days YYYYMMDD, before 20260601 | 20251205 | yes |
| --out | scratch output folder | a tester scratch path | yes |
| --packs | GDELT packs | ${HOME_DIR}/volat_store/news_class_v1/packs/news_v4 | yes |
| --for-root | frozen root | ${HOME_DIR}/volat_store/news_class_v1/frozen_root/volat-agent/forensics | yes |
| --rosters | ROSTER folder | the weekly rosters folder | yes |
| --calendar | calendar edition | V3 | yes |
| --workers | processes, 1 to 4 | 1 | yes |
Unknown arguments are refused (argparse, exit 2).

## 11. Running it on the Mac
### 11.1 Runner job
N/A: the test lab runs the command through the keeper and the tests; a runner job comes with the release, by Scribe.
### 11.2 Live services
N/A: the live switch is Scribe's owner paste after the release, the way back first, never 23:50-00:40 UTC (ask: Accepted when).

## 12. Tests
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| L1-L5 | the tester's tests/ (written at T2, read at B7) | rows with the real schema of receipts/real_sample_schema.parquet, with CR, LF, CRLF in two text columns | round trip, refusals, byte identity | testlab/k test |
### 12.2 Proof of meaning
TESTLAB's per-day counts (ask: Examples table, message 20261209T022857Z_labowner_5c371d): csv rows = MANIFEST rows on the 4 breaking days, and class_csv_sha16 unchanged on day 20260217 and a seeded clean day (test_real_ tests).
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| paths | no machine path in code | the keeper's level 1 (R7) |
| direction | calls go down | the layer table, by review |
| nothing unused | every def used | level 1 and the tests |
| one definition | the clean step defined once | section 6.3 |
| type check | zero errors | pyright in testlab/k check |
| schemas | 24 columns | the round-trip tests |
| same output | re-run byte-identical | sha16 test |
| isolation | V1_5 never copied | importlib from --code |
| home unchanged | N/A until release | - |
| mutants | the tests catch faults | the keeper's mutant run at T3 |
### 12.4 Change and refactor gate
V1_5 and V1_6 side by side on the same day: every clean day EQUAL by class_csv_sha16 (108 days); only rows with '\r' or '\n' differ (ask: Accepted when).
### 12.5 Performance
write_class_csv on day 20251205, V1_5 and V1_6, time.perf_counter, V1_6 within 10 %; full run under 300 s (design: Speed budget).

## 13. Release and install
| step | command | where | proof |
|---|---|---|---|
| 1 change | the B7 code in testlab/tools/news_class_v1_6/src | the test lab | testlab/k check |
| 2 edition | N/A in the test lab: Scribe makes LIVE_NEWS_CLASS_V1_6 from it | - | - |
| 3 install | the owner's release step | ~/volat_release/Live/news_class/ | sha16 |
| 4 test from the install | the tests on the installed edition | - | - |
| 5 current | Scribe's owner paste (ask: Not its job) | - | - |
| 6 records | N/A here | - | - |
| 7 commit | the owner | GitHub | commit id |
Reviews: the tester's T steps and the keeper's reviews. Rollback: the live service stays on V1_5 until the paste.

## 14. Operations
### 14.1 Watching it
The history receipt per run (per_day MADE / UP TO DATE / STOPPED_QUIET_WINDOW, rows, seconds).
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| input missing | exit 3, stderr names the file | nothing more written | rebuild the input (packs: Baker) |
| refused argument | exit 2 | nothing written | fix the argument |
| run too slow | the receipt's seconds over 300 for 5 days | the run still ends | report to Scribe |
| disk full | os.replace or fsync error, exit 3 | the final path stays as it was | free space |
### 14.3 Runbook
A normal run is the command of 7.1 with a scratch --out; a re-run is the same command (UP TO DATE days as V1_5); rollback: keep V1_5; logs: the receipt and stderr.

## 15. Safety
Never writes the sealed history store, the live store or the V1_5 code folder (refused, exit 2); never deletes; writes only OUT_DIR; no secrets; no data from 1 Jun 2026 on.

## 16. Documents of the tool
| file | holds |
|---|---|
| README.md | N/A in the test lab: SCOPE.md and this file; the release adds it |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| REQUIREMENTS.md | N/A: section 3 here |
| CHANGELOG.md | N/A until the release |
| TOOL_CHECKLIST.md | N/A: section 20 here |
| TOOL_CARD.md, TOOL.json, DATA_DICTIONARY.tsv | N/A until the release |

## 17. Decisions
| id | decision | options considered | why this one | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1 | replace each '\r' and '\n' in a text field by one space | replace / quote / QUOTE_ALL / CRLF terminator | quoting leaves line-splitting readers broken and depends on the Python version; QUOTE_ALL or CRLF change all 116 days | the 4 quoted days change sha16 | decisions.toml (design meaning 1) |
| D2 | '\r\n' gives two spaces | two spaces / one | one for one keeps length and every other byte | none | decisions.toml (design meaning 2) |
| D3 | every str value in all 24 columns and the gold tables | all str / a column list | a list must be kept up to date | non-str values never touched | decisions.toml (design meaning 3) |
| D4 | rows without '\r' or '\n' byte-identical | - | ask Not its job | 108 clean days keep sha16 | decisions.toml (design meaning 4) |
| D5 | the 4 quoted days lose the '\r', still read whole | keep / replace | one rule for all | their sha16 changes | decisions.toml (design meaning 5) |
| D6 | tests run on S_PYTHON and the lab's python3 | one / both | the fault depends on the csv version | - | decisions.toml (design meaning 6) |
| D7 | V1_5 loaded with importlib from --code, never copied | copy / load | classifier stays V1_5's | V1_5 must be present | decisions.toml |
| D8 | --out refused inside --code or the sealed store | allow / refuse | the store is TESTLAB's to re-make | - | decisions.toml |

## 18. Words used
| word | means |
|---|---|
| clean step | each '\r' and '\n' of a str field value replaced by one space |
| clean day | a history day whose class.csv holds no '\r' or '\n' in any field (108 of 116) |
| breaking day | a day V1_5 cannot read whole: 20251205, 20251227, 20260109, 20260209 |
| quoted day | a day with a quoted '\r' that reads whole today: 20251107, 20251218, 20260223, 20260320 |
| MANIFEST rows | rows in the day's MANIFEST.json |
| sha16 | class_csv_sha16, V1_5 nc_l0_base.sha16_file of class.csv |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| re-making a day needs V1_5's inputs (packs, rosters, calendar) to give the same rows as the sealed day | risk | B7, test_real_ | BUILDER, TESTER |
| where the '\r' enters | question | not this tool | nobody yet (ask: Not its job) |
| decisions' sources: the ask carries no owner message id | question | B6 check | the lab owner |

## 20. Release checklist
- [ ] Every section filled or N/A with its reason; every fact with its source
- [ ] Every functional and non-functional requirement has a test that passed
- [ ] Guards of 12.3 all pass; mutants all caught
- [ ] Proof of meaning: the independent answer and the rebuild of a known real result EQUAL
- [ ] Performance measured on the full workload within section 3.2
- [ ] Tests from the install with the dev tree and GitHub forbidden
- [ ] Docs of section 16 up to date in this edition
- [ ] 2 reviews answered point by point
- [ ] RUN_PROOF.md and BASELINE.tsv written
