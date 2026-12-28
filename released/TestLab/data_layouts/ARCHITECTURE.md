# ARCHITECTURE: data_layouts V0.1 (Builder 4, 12 Dec 2026; status: built, B8 register; synced with src/ at B8)

B8 sync (12 Dec 2026 10:30Z): lab owner ruling 10 made every output Parquet: DATA_LAYOUTS.parquet, DATA_COVERAGE.parquet,
DATA_GAPS.parquet, LAYOUT_CODES_PROOF.parquet and receipts/run.parquet (one row, the fields run.json held; a per-store dict or
a list is JSON text in its cell). Wherever this file below says .tsv or run.json for an output of the tool, read .parquet
(columns unchanged). Inputs DATA_STORES.tsv and SETTINGS.json stay as the lab writes them. Ruling 11 fixed the V1 judge
(judge/recount_real.py) to read DATA_LAYOUTS.parquet; the tool did not change. The code as built is in section 8.4.

Sources used throughout: testlab/tools/data_layouts/ASK.md (request, design, lab owner rulings 1-11; ruling 5 points 1-4 in testlab/rulings/data_layouts_5.md), SCOPE.md, answers.toml
(the B5 contract), decisions.toml, ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/PROCESS_V1/DATA/SETTINGS.json and DATA_STORES.tsv
(read 12 Dec 2026 at B6).

## 1. Identity
| field | value |
|---|---|
| tool | data_layouts (test lab tool, testlab/tools/data_layouts) |
| version | V0.1 (first edition) |
| area | Metric_Register (the data index: a sibling of make_index.py and data.py in PROCESS_V1/DATA) |
| owner seat | Builder 4 (build), Tester (tests), the lab owner TESTLAB (rulings) |
| reviewers | the keeper's independent review at each step (B1-B8) and the tester's T steps |
| status | DRAFT, not released |
| asked by | Sleuth (STRATEGY seat), for the owner, 12 Dec 2026 (ASK.md Requester) |
| related | reads DATA_STORES.tsv and SETTINGS.json written beside make_index.py; asks onefmt_open (path in SETTINGS.json reader) for codes on the open proof day only; read by `data layout` and the data page |

## 2. Purpose and scope
### 2.1 The question it answers
For every store and every run of days: which parts hold the readings, which reader reads them, and whether those days are open,
closed or mixed under the guard's day rule; plus a proof that the lab_days layout change of 20 Jul 2026 kept the same reading codes.
### 2.2 What it does NOT do
| nearest expectation | done instead by |
|---|---|
| open a closed day, change the day rule | the guard onefmt_open (only reported here) |
| read or print any value or price | onefmt_open and the data tool's show verb; here `--values` is refused |
| rewrite DATA_INDEX.tsv or DATA_STORES.tsv | make_index.py |
| change a store or the raw data | nobody (stores are read-only) |
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| every agent at step zero | `data_layouts.py layout STORE [DAY]`, or `data layout` once the lab owner wires it (ruling 5 point 2) | the row(s) of DATA_LAYOUTS.tsv |
| DATA/data.py and the data page | call layout_rows(store, day=None) from src/data_layouts.py; wired by the lab owner at install, with its own test (ruling 5 point 2) | a layouts verb and section |
| the lab owner | `data_layouts.py build` after make_index.py | the four tsv tables and receipts/run.json |
### 2.4 Done means
Ask "Accepted when" 1-3: examples 1-3 pass; the sum of days over DATA_LAYOUTS.tsv rows equals the day folders on disk for every
store whose root was listed (a refused or empty root is left out of that count, ruling 5 point 4); Accepted 3 (the data page) is
the lab owner's install wiring (ruling 5 point 2); LAYOUT_CODES_PROOF.tsv holds the proof days 20260719, 20260721 and 20260531 with every one-sided code named; the build lists
about 470 day folders x 2 stores in under 30 s and the proof in under 60 s (design Speed budget).

## 3. Requirements
### 3.1 Functional
| id | the tool must | test |
|---|---|---|
| F1 | write one DATA_LAYOUTS.tsv row per store and run of consecutive days with the same sorted part-name set | the tester's T2 tests (example 1, ruling 1 run table of 19 lab_days rows) |
| F2 | drop ".aside_" names from parts and count them in aside_dirs | example 2 test (day=20260720: 229 entries, 90 aside, joins 20260720-20261024) |
| F3 | layout_id = first 16 hex of sha256 of the sorted names, each followed by ";" | ruling 1 layout ids |
| F4 | open per row: OPEN, CLOSED, MIXED or NONE from SETTINGS.json unless the reader's own guard FIRST/LAST wins (named in note) | open tests (ruling 4 point 3) |
| F5 | coins, coin_list per row and DATA_COVERAGE.tsv for coins on only some days | coverage tests (ruling 1 point 4) |
| F6 | every DATA_STORES.tsv store plus each --extra-root; a root missing from the index is a row with reader "NONE (not in the index)" and a DATA_GAPS.tsv row | gaps tests (ruling 1 point 5) |
| F7 | LAYOUT_CODES_PROOF.tsv for the proof days, closed days from index names only, the open day from the guard's codes(day) | proof tests (ruling 4 points 1-2) |
| F8 | `layout STORE [DAY]` prints the store's rows or the one row holding DAY; layout_rows(store, day=None) returns the same rows (ruling 5 point 2) | layout verb tests |
| F11 | a calendar gap in a store's day folders splits the run and is a DATA_GAPS.tsv row (first_day, last_day, days, "no day folder") (ruling 5 point 1) | gaps tests |
| F12 | a refused or empty root: DATA_GAPS.tsv row with days 0 and the reason, no layout row, run.json day_folders "unknown" (ruling 5 point 4) | gaps tests |
| F9 | refuse `--values`, any value-asking flag, an unknown store: REFUSED, exit 2, nothing printed | example 3 test |
| F10 | receipts/run.json with days_in_layouts equal to day_folders per listed store ("unknown" for a refused or empty root) | real run test (test_real_*) |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | build names listing under 30 s, proof under 60 s (design) | seconds in receipts/run.json |
| N2 | memory peak | under 200 MB (names only, one day folder listed at a time) | the B7 real run |
| N3 | disk written per run | under 1 MB (four small tsv files and one json) | size of OUT after the real run |
| N4 | cores | 1 | one process plus one short child for the guard |
| N5 | same output every time | byte-identical tables on a re-run over the same disk (run.json holds utc and seconds, so it differs) | re-run test |
| N6 | availability | N/A: a command, not a service | - |
| N7 | names and counts only | no value file opened; closed days never read through the guard | the proof and refusal tests |
### 3.3 Constraints
Python of testlab/.venv (pyarrow 25.0.0, B3); imports limited to argparse, csv, hashlib, json, os, subprocess, sys, pyarrow (B4);
stores on ${HOME_DIR}/volat_store and ${DATA_DRIVE}, read-only; the sandbox may refuse some roots (a refused root is a note,
never a silent drop).
### 3.4 Owner laws that apply
- "ALL TOOLS NEED TO BE MADE FOR REAL CASES FROM NOW ON" (the owner, 7 Dec 2026 21:03Z): real stores, real schema, test_real_* runs.
- The lab owner defines, the abilities implement (the owner, 8 Dec 2026 06:50Z).
- Never read data from 1 Jun 2026 on as values; never change raw data (builder role file).
- Generic: stores, roots and readers come from DATA_STORES.tsv; nothing about lab_days in src (design Generic).

## 4. Context
```
 DATA_STORES.tsv, SETTINGS.json  -->  [ data_layouts ]  -->  DATA_LAYOUTS.tsv, DATA_COVERAGE.tsv,  -->  data layout verb,
 store roots (folder names)      -->                       DATA_GAPS.tsv, LAYOUT_CODES_PROOF.tsv      data page, agents
 onefmt_open (child process)     -->                       receipts/run.json
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| DATA_STORES.tsv | in | store, root, reader | header store part kind what readings days first last coins market_row_days tables of_part root reader | make_index.py (lab owner) |
| SETTINGS.json | in | reader path, first_open_day_reader 20251010, last_open_day 20260531 | json keys as read 12 Dec 2026 | lab owner |
| store roots | in | day folder names and entry names | day=YYYYMMDD folders, or the store's own naming | the store's builder |
| day index files | in | coin names (BASE/index.json coins) and code names on the proof days | index json of one-format stores | the store's builder |
| onefmt_open | in | codes(day) on the open proof day, FIRST/LAST of its guard | run as a child process, names only | lab owner |
| the four tsv tables | out | rows of section 5.2 | answers.toml output_row | Builder 4 |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| store list | --index-dir | DATA_STORES.tsv | tsv | under 1 MB | header has store, root, reader, else exit 2 | make_index.py |
| day rule, reader path | --index-dir | SETTINGS.json | json | under 1 MB | keys reader, first_open_day_reader, last_open_day; missing day keys make open NONE | lab owner |
| store roots | DATA_STORES.tsv root | each root | folders | names only | os.scandir; a refused or missing root is a DATA_GAPS.tsv note | the store's builder |
| extra roots | --extra-root NAME=PATH | narrator tables root | TABLE_COIN_D folders | names only | must exist, else a gaps note | N/A: owned by the narrator |
| proof codes | --proof-days, --proof-coin | the proof days' index files; guard for the open one | json; child process | names only | the day folder exists, else exit 2 before any output | N/A |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| DATA_LAYOUTS.parquet | --out | Parquet (ruling 10); days and counts int64, the rest string | store, first_day, last_day, days, parts, part_names, layout_id, reader, open, aside_dirs, coins, coin_list, note | layout verb, data page |
| DATA_COVERAGE.parquet | --out | Parquet | store, coin, first_day, last_day, days | agents |
| DATA_GAPS.parquet | --out | Parquet | store, root, first_day, last_day, days, note (first_day, last_day 0 on a root row; ruling 5 points 1 and 4) | lab owner |
| LAYOUT_CODES_PROOF.parquet | --out | Parquet; present int8 0/1 | day, layout_id, row, code, present, source | requester |
| receipts/run.parquet | --out | Parquet, one row (ruling 10) | utc, index_dir, stores, day_folders, days_in_layouts, proof_days, reader_path, guard_first, guard_last, seconds, exit | keeper, tester |
### 5.3 Time
A day is the folder's day, YYYYMMDD as an int, the UTC calendar day the store's builder named; no clock inside a folder is read.
Consecutive means the next calendar day (ruling 5 point 1): a missing day folder splits a run, and each gap is a DATA_GAPS.tsv row
(store, root, first_day, last_day, days, "no day folder"); days counts folders. lab_days holds 466 folders for 466 calendar days
(20250901-20261210), so ruling 1's 19 rows have no gap.
No lookahead is possible: nothing is forecast and no value is read. Days from 1 Jun 2026 on are listed by name only.
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| store with no day rule and no own guard | open NONE | OPEN by default |
| root missing from DATA_STORES.tsv | reader "NONE (not in the index)", a DATA_GAPS.tsv row | left out |
| root refused or empty | a DATA_GAPS.tsv row with days 0 and the reason, no layout row, run.json day_folders "unknown", out of the Accepted 1 count (ruling 5 point 4) | a zero-day layout row |
| a missing day folder inside a store's span | the run splits; a DATA_GAPS.tsv row "no day folder" with the missing days (ruling 5 point 1) | a run joined across the gap |
| no coin index on a day | coins 0, coin_list empty, note "no coin index" | a guessed list |
| value asked, unknown store | REFUSED, exit 2, nothing on stdout | a partial print |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 settings | dl_settings.py: arguments and SETTINGS.json, DATA_STORES.tsv loaders | --index-dir, --out, --extra-root | store list (store, root, reader), day rule, reader path | the only place a path is taken in; no path in code |
| L2 readers | dl_read.py: day folder lister, coin index reader, proof code lister (index names), guard child call | roots, days | names as stored | read only; no value file opened |
| L3 compute | dl_compute.py: layout_id, runs, open per day and row, coverage, proof compare | L2 names | rows | one definition per quantity (6.3) |
| L4 writers | dl_write.py: tsv tables and run.json | L3 rows | files in --out | sorted, one format, written whole at the end |
| L5 entry | data_layouts.py: build and layout verbs, layout_rows(store, day=None) for data.py and the data page (ruling 5 point 2), refusals | argv, or a call | exit codes, or rows | refuses before any output |
### 6.2 Components
```
data_layouts.py (L5) --> dl_settings.py (L1) --> DATA_STORES.tsv, SETTINGS.json
        |           --> dl_read.py (L2) --> store roots (os.scandir), index json, child: python onefmt_open codes(day)
        |           --> dl_compute.py (L3)
        +-----------------> dl_write.py (L4) --> OUT/*.tsv, OUT/receipts/run.json
layout verb: data_layouts.py --> dl_settings.py --> OUT/DATA_LAYOUTS.tsv (read, print rows)
```
### 6.3 The quantity register
| quantity | defined in | unit | inputs | name |
|---|---|---|---|---|
| part names of a day | dl_read.list_day | names | a day folder | parts, part_names |
| aside count | dl_read.list_day | count | a day folder | aside_dirs |
| layout_id | dl_compute.layout_id | 16 hex | sorted names | layout_id |
| run of days | dl_compute.runs | rows | per-day layout ids in day order, split at a calendar gap | first_day, last_day, days |
| missing days | dl_compute.gaps | rows | day folder days of a store | DATA_GAPS.tsv "no day folder" |
| open of a day and a row | dl_compute.open_word | OPEN/CLOSED/MIXED/NONE | day rule, own guard | open |
| coins of a row | dl_compute.row_coins | names | first and last day coin lists | coins, coin_list |
| coverage | dl_compute.coverage | rows | per-day coin lists | DATA_COVERAGE.tsv |
| proof presence | dl_compute.proof_rows | 1/0 | code names per proof day | present |
### 6.4 Processes, threads and limits
One process. One child process per guarded call (the open proof day codes(day), and reading the reader's FIRST/LAST), started
with subprocess.run and a timeout of 60 s; on a timeout the tool stops with exit 3 and says which call.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| --values or another value-asking flag | prints nothing | 2, REFUSED on stderr | none |
| unknown store in `layout` | prints nothing | 2, REFUSED on stderr | none |
| missing DATA_STORES.tsv or a bad header | refuses before any output | 2 | stderr |
| a guard child fails or times out | stops, writes nothing | 3 | stderr, run.json not written |
| days in DATA_LAYOUTS differ from day folders listed for a store | stops, writes nothing (a bug) | 3 | stderr |
| done | tables and run.json written | 0 | receipts/run.json |
### 6.6 Speed and memory design
Streaming: one day folder listed at a time; only names and per-day layout ids kept (about 470 days x a few stores). No cache.
### 6.7 Same output every time
Rows sorted by store then first_day (coverage: store, coin, first_day; proof: day, row, code); names sorted as Python str;
no wall clock in the tables (only in run.json); tsv written with "\n" line ends.
### 6.8 Extension
A new store is a new DATA_STORES.tsv row or an --extra-root; a new day naming is one function in dl_read (folder name to day).

## 7. Interfaces
### 7.1 The one command
The card's command (answers.toml command), word for word:

testlab/.venv/bin/python -B testlab/tools/data_layouts/src/data_layouts.py build --index-dir INDEX_DIR --out OUT [--extra-root NAME=PATH ...] [--proof-days D1,D2,D3 --proof-coin COIN]; and testlab/.venv/bin/python -B testlab/tools/data_layouts/src/data_layouts.py layout STORE [DAY] --index-dir INDEX_DIR --out OUT (the `data layout <store> [<day>]` verb prints the rows of OUT/DATA_LAYOUTS.tsv for STORE, or the one row holding DAY, as tsv on stdout). Stores, roots and readers come from INDEX_DIR/DATA_STORES.tsv and the reader path from INDEX_DIR/SETTINGS.json; a store root the index lacks (the narrator tables, ruling 1 point 5) is a caller --extra-root, never a path in src (design: Generic, R7). Exit 0 done; exit 2 REFUSED with nothing printed for --values, any value-asking flag, or a STORE not in DATA_STORES.tsv nor an --extra-root (ask Example 3; design Meanings 5)

As built (ruling 10): `layout` reads OUT/DATA_LAYOUTS.parquet and prints its rows as tab-separated text on stdout (a screen
print, no file written); build also exits 3 when a guard child fails or the day counts differ (section 6.5).

| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| build | lists every store, writes the four tables and run.json | --index-dir, --out, --extra-root NAME=PATH (repeatable), --proof-days D1,D2,D3, --proof-coin COIN | OUT | 0 / 2 / 3 |
| layout | prints the rows of a store or the one row holding DAY | STORE [DAY], --index-dir, --out | nothing | 0 / 2 |
### 7.2 Files and APIs other tools read
DATA_LAYOUTS.tsv and its siblings, columns as in 5.2 (answers.toml output_row). A column change is a new edition.
### 7.3 TOOL.json
N/A at V0.1: the test lab registers the tool at B8 from the contract; no TOOL.json is asked.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | testlab/.venv | testlab/.venv | PSF |
| pyarrow | 25.0.0 | testlab/.venv (B3) | Apache-2.0 |
### 8.2 Code rules
docs/CODING.md (the hook checks every .py file); run with -B; pyright clean; no machine path in src; docstrings with inputs,
outputs and refusals; CA004 readers called by name; CA023 ParquetFile(p).read(columns=...) if a parquet file is read.
### 8.3 Shared code and copies
N/A: no code is copied; onefmt_open and lab3.days are run as child processes from their own paths (L-119).
### 8.4 The code as built (synced from src/ at B8)
Every file of src/, with its functions. Proof receipts: the T3 run of every test under coverage, 72 passed, 100% of the 448
lines of src/ run, 60 planted faults with 3 survivors named as equivalent (receipt .keeper/t3_outside.json, T3 step check
passed 2026-12-12T10:08:50Z in .keeper/state.json); test_real_* 9 passed on the real stores (receipt .keeper/real_run.log,
B7 step check passed 09:45:51Z); the V1 verdict on real days, score 1.0000 in both halves (receipts receipts/REAL_FIRST.parquet
and the second half's receipt, V1 step check passed 10:22:06Z); the fresh-agent trial (receipt .keeper/x1_trial_20261212T102333Z.json, X1).

src/data_layouts.py (L5 entry; the command of 7.1). proven at T3, receipt .keeper/t3_outside.json
| function | does |
|---|---|
| Parser | argparse that refuses with REFUSED on stderr, exit 2, nothing on stdout |
| parse | the build and layout verbs and their flags; an unknown flag such as --values is refused |
| _stem, _guarded | the SETTINGS reader's module name; whether a store's reader text names it |
| _proof_days | --proof-days text to sorted YYYYMMDD ints, else refused |
| build | lists every store and extra root, writes DATA_GAPS rows, runs, coverage, the day count check (exit 3), the four Parquet tables and receipts/run.parquet |
| _proof | LAYOUT_CODES_PROOF rows: an open day through the guard's codes(day), a closed day from index names |
| layout_rows | layout_rows(store, day=None, *, out_dir, index_dir, extra): the DATA_LAYOUTS.parquet rows of a store or the one row holding day (ruling 5 point 2) |
| main | dispatch, refusals exit 2, guard failure exit 3, layout print on stdout |

src/dl_settings.py (L1 settings). proven at T3, receipt .keeper/t3_outside.json
| function | does |
|---|---|
| Refused | the refusal raised to exit 2 |
| load_stores | DATA_STORES.tsv to (store, root, reader), one per store; a missing file or header refused |
| load_settings | SETTINGS.json as a dict (absent or not a dict: empty) |
| day_rule | (first_open_day_reader, last_open_day) or None |
| extra_roots | --extra-root NAME=PATH pairs, a bad pair refused |

src/dl_read.py (L2 readers, names only). proven at T3, receipt .keeper/t3_outside.json
| function | does |
|---|---|
| Day | one day: day, sorted parts, aside count, coins, the BASE index on a proof day |
| _visible, _day_of, _split | entries without a leading dot (ruling 8); YYYYMMDD text to int; parts and the .aside_ count |
| read_coins | the coins list of a day index, head only unless full |
| list_day_folder | a day=YYYYMMDD folder to a Day |
| list_root | a store root to (status, days): day= folders, else _keyed (KEY=COIN/day= folders), else _named (NAME_COIN_YYYYMMDD entries); missing, refused or empty is a status text |
| index_codes | closed proof day: code to rows from the part index files (ruling 4 point 1) |
| _child, GuardFailed | the guard asked in a child process, 60 s timeout; failure or timeout raises GuardFailed (exit 3) |
| guard_bounds, guard_codes | the reader's own FIRST and LAST; codes(day) on the open proof day (ruling 4 point 2) |

src/dl_compute.py (L3 compute, one definition per quantity of 6.3). proven at T3, receipt .keeper/t3_outside.json
| function | does |
|---|---|
| layout_id | first 16 hex of sha256 of the sorted names each followed by ";" |
| next_day | the next calendar day of a YYYYMMDD int (MONTH_DAYS, leap years) |
| runs | days to runs of calendar-consecutive days with one layout (ruling 5 point 1) |
| gaps | missing calendar days of a store as (first_day, last_day, days) |
| open_word | OPEN, CLOSED, MIXED or NONE of a run under a day rule |
| row_coins | coins and coin_list of a run from its first and last day |
| coverage | DATA_COVERAGE rows for coins on only some days of a run |
| layout_row | one DATA_LAYOUTS row |
| proof_rows | LAYOUT_CODES_PROOF rows, present 0 for a code on one side only |

src/dl_write.py (L4 writers, Parquet only, ruling 10). proven at T3, receipt .keeper/t3_outside.json
| function | does |
|---|---|
| column_type, _cell | the fixed type of each column (int64 days and counts, int8 present, string text) and a cell in it |
| write_table | rows to a Parquet table, columns in order |
| read_rows | a written table back to rows of text (ParquetFile(p).read(columns=...), CA023) |
| utc_text | unix seconds to ISO 8601 UTC text (pc.call_function strftime, CA013) |
| write_receipt | receipts/run.parquet, one row |
| write_all | every table into OUT, returns the last write's file time |

Imports as built: argparse, csv (dl_settings, reading DATA_STORES.tsv), json, os, subprocess, sys, hashlib (dl_compute), pyarrow, pyarrow.compute, pyarrow.parquet.
The module docstring of src/data_layouts.py still names .tsv outputs and run.json from before ruling 10; the code writes
Parquet. src/ is closed at B8, so the docstring is left for the next edition.

## 9. Where everything is placed
### 9.1 The home
```
testlab/tools/data_layouts/
  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/data_layouts.py          L5 entry, the command
  src/dl_settings.py           L1 settings
  src/dl_read.py               L2 readers
  src/dl_compute.py            L3 compute
  src/dl_write.py              L4 writers (Parquet)
  judge/recount_real.py        the tester's V1 judge (ruling 11)
  tests/                       the tester's (locked)
  receipts/                    the keeper's
```
### 9.2 Outside the home
| what | where |
|---|---|
| run folders | --out given by the caller (tests: a tmp folder; the lab: the DATA folder) |
| caches | N/A: none |
| live outputs | N/A: not a service |
| runner jobs | N/A: run as a command |

## 10. Settings
| key | meaning | example | required |
|---|---|---|---|
| --index-dir | the DATA folder | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/PROCESS_V1/DATA | yes |
| --out | where the tables go | a tmp folder | yes |
| --extra-root | a store root the index lacks | narrator=${DATA_DRIVE}/playground/PG20261112_narrator/all_days_v1/tables_v1_parquet | no |
| --proof-days, --proof-coin | the proof days and coin | 20260719,20260721,20260531 and BTC (ruling 5 point 3) | no |
Unknown flags refused (exit 2).

## 11. Running it on the Mac
### 11.1 Runner job
N/A: a short command (under 90 s), run by the caller after make_index.py; no runner queue.
### 11.2 Live services
N/A: not a service.

## 12. Tests
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| all | the tester's tests/ (T2) | a copied tree with the real schema (receipts/real_sample_schema.parquet) | the F rows | testlab/k test |
### 12.2 Proof of meaning
Ruling 1's 19 lab_days rows with their layout ids, computed by the lab owner's own listing; the sum of days equals an independent
count of day folders (ask Accepted 1).
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| paths | no machine path in src | check_code and the keeper |
| direction | calls go down the layers | imports per module (L5 imports L1-L4, L3 imports nothing of L2) |
| type check | zero errors | pyright |
| same output | a re-run gives equal tables | re-run test |
| real | runs on the real stores | test_real_* (keeper, B7) |
### 12.4 Change and refactor gate
N/A: first edition.
### 12.5 Performance
seconds in receipts/run.json on the real run at B7, against N1.

## 13. Release and install
N/A at V0.1: the keeper's B8 registers the tool; installing into volat_release is the lab owner's release step.

## 14. Operations
### 14.1 Watching it
receipts/run.json after each build: days_in_layouts equal to day_folders per store.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| a root refused or missing | a DATA_GAPS.tsv row | the store has no layout rows | fix access, re-run |
| guard child fails | exit 3 | nothing written | read stderr, check the reader path in SETTINGS.json |
| days mismatch | run.json days_in_layouts differs from day_folders | exit 3 | a bug: report it |
### 14.3 Runbook
build: testlab/.venv/bin/python -B testlab/tools/data_layouts/src/data_layouts.py build --index-dir ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/PROCESS_V1/DATA --out OUT --proof-days 20260719,20260721,20260531 --proof-coin BTC;
look up: the same program with layout lab_days 20260721 --index-dir ... --out OUT.

## 15. Safety
Read-only on every store, the reader and the guard; writes only in --out; no value read; closed days never read through the guard.

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | the request, design and rulings |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml | the contract |
| decisions.toml | each design decision with its source |

## 17. Decisions
| id | decision | options considered | why this one | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1 | a part is an entry without ".aside_" | count all / drop aside | design Meanings 1 | aside counted apart | the owner |
| D2 | layout_id and runs of consecutive equal layouts | merge by layout / by run | ruling 1 points 1-2 | a returning layout opens a new row | a message of the owner (ruling 1) |
| D3 | open from SETTINGS.json unless the reader's own guard wins; NONE with neither | guard only / settings only | ruling 4 point 3 | stores without onefmt_open still get a word | a message of the owner (ruling 4) |
| D4 | proof days 20260719, 20260721 from index names; 20260531 through the guard | guard on all / names only | ruling 4 points 1-2 | no closed day opened | a message of the owner (ruling 4) |
| D5 | coins on first and last day; coverage rows for partial coins | every day / ends | ruling 1 point 4 | coverage table is the detail | a message of the owner (ruling 1) |
| D6 | stores: DATA_STORES.tsv plus --extra-root; gaps listed | index only | ruling 1 point 5 | narrator tables covered | a message of the owner (ruling 1) |
| D7 | exit 0 done, 2 refused | - | design Meanings 5, example 3 | - | the owner |
| D8 | output sort and tsv format | parquet / tsv | the ask Output names tsv beside DATA_INDEX.tsv | page reads tsv | the owner |
| D9 | guard asked in a child process with a 60 s timeout | import / child | L-119, design Speed budget | a hung reader stops at exit 3 | a message of the owner (ruling 4) |
| D10 | runs are calendar-consecutive; missing days are DATA_GAPS rows | count folders only / calendar | ruling 5 point 1 | a gap splits a run | a message of the owner (ruling 5) |
| D11 | the builder writes only src; layout_rows() in src/data_layouts.py; data.py verb and data page wired by the lab owner | builder edits data.py / lab owner wires | ruling 5 point 2 | home-only writes | a message of the owner (ruling 5) |
| D12 | proof coin BTC plus MARKET | any coin | ruling 5 point 3 | fixed proof rows | a message of the owner (ruling 5) |
| D13 | a refused or empty root: gaps row days 0, no layout row, day_folders "unknown", out of Accepted 1 | zero-day row / gaps only | ruling 5 point 4 | the count stays honest | a message of the owner (ruling 5) |

## 18. Words used
| word | means |
|---|---|
| store | one row group of DATA_STORES.tsv (one root) or one --extra-root |
| day folder | a folder of a store root naming one day |
| part | an entry of a day folder without ".aside_" in its name |
| layout | the sorted set of part names of a day |
| row | one store and one run of consecutive day folders with the same layout |
| open | the guard's day rule word for a day or row |
| proof day | a day whose code names are listed in LAYOUT_CODES_PROOF.tsv |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| the narrator root's day naming (TABLE_COIN_D) | question | B7, from the real folder | Builder 4 |
| which non-onefmt readers have their own FIRST/LAST guard | question | B7, from each reader's code | Builder 4 |
| a sandbox-refused root on the real run | risk | B7 | Builder 4, a gaps note |
| a missing day splits a run; how Job 2 and Accepted 3 are delivered; the proof coin; a refused or empty root | decided | ruling 5 points 1-4 (12 Dec 08:58Z), D10-D13 | lab owner |
| answers.toml output_row still lists DATA_GAPS as store, root, days, note; ruling 5 point 1 adds first_day, last_day | risk: contract text older than the ruling | the tester at T2 reads ruling 5; the ruling wins | lab owner / tester |
| that lab3.days.Days code_parts opens only index files on a closed day | risk | B7, read its code | Builder 4 |

## 20. Release checklist
- [x] Every section filled or N/A with its reason; every fact with its source (synced at B8, section 8.4)
- [x] Every functional and non-functional requirement has a test that passed: proven at T3, receipt .keeper/t3_outside.json (72 passed, 100% of src/ lines)
- [x] Guards of 12.3 all pass: level 1 ruff and pyright clean, proven at B7, receipt .keeper/state.json (B7 runs, 09:45:51Z)
- [x] Proof of meaning: ruling 1 rows and the day count EQUAL: proven at T3, receipt .keeper/t3_outside.json (test_real_known_lab_days_ruling1_rows, test_real_receipt_matches_folders); proven at V1, receipt receipts/REAL_FIRST.parquet (score 1.0000 both halves)
- [x] Performance measured on the real run within section 3.2: proven at T3, receipt .keeper/t3_outside.json (test_speed_real_full_index 5.66 s, under the 30 s plus 60 s budget)
- [x] test_real_* pass at B7: proven at B7, receipt .keeper/real_run.log (9 passed)
- [x] Docs of section 16 up to date (ARCHITECTURE synced at B8; the stale src docstring named in 8.4)
- [x] Reviews answered point by point (rulings 5-11 folded in)
- [ ] Registered at B8 (testlab/k check writes the row)
