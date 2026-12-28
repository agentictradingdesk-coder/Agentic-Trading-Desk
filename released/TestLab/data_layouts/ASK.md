# Request: data_layouts
Written by the lab owner (TESTLAB seat), 12 Dec 2026, for Sleuth (STRATEGY seat), asked of it by the owner in Sleuth's thread.

## Requester
Sleuth. An agent looking up a reading must know, for every store and every range of days, which parts hold it, which reader reads
it and whether those days are open or closed. lab_days changed layout around 20 Jul 2026 and the data index does not say so.

## Job
1. Write one new table, DATA_LAYOUTS.tsv, next to DATA_INDEX.tsv: one row per (store, run of consecutive days with the same set of
   part names). Columns: store, first_day, last_day, days, parts (count), part_names (sorted, ";"), layout_id (sha16 of part_names),
   reader (the onefmt_open function that reads it), open (OPEN, CLOSED or MIXED, from the guard's own day rule), note.
   Part names that are set-aside copies (".aside_" in the name) are not parts; they are counted in a column aside_dirs.
2. Add a command to the data tool: `data layout <store> [<day>]` prints the rows (or the one row that holds the day).
3. A proof that the reader returns the same reading codes from both lab_days layouts: on one day each side of the change, the list of
   reading codes the reader gives for one coin and for MARKET, with counts only (no values, no prices). Codes in one layout and not
   the other are listed by name.

## Not its job
- Opening closed days (the guard decides; this only reports).
- Reading any value. Changing any store or the reader.

## Who uses it and for which decision
Every agent at step zero: in which parts and with which reader a reading sits for a given day, and whether it may read it.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${HOME_DIR}/volat_store/lab_days | folder names day=<YYYYMMDD>/<part> only | - | the day of the folder | all (names only) |
| ${HOME_DIR}/volat_store/candidate_days | same | - | same | all (names only) |
| ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/PROCESS_V1/DATA/DATA_STORES.tsv | store, root, reader | - | - | - |
| the guarded reader onefmt_open (path in DATA/SETTINGS.json) | its day rule (open or closed) and its code list per part | - | - | codes only |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| --index-dir | path | - | the DATA folder | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/PROCESS_V1/DATA |
| --out | path | - | where DATA_LAYOUTS.tsv is written (tests: a tmp folder) | /tmp/x |

## Output
DATA_LAYOUTS.tsv (columns above) and LAYOUT_CODES_PROOF.tsv: day, layout_id, row (coin or MARKET), code, present (1/0).

## Examples
### Example 1: normal
- Input: lab_days.
- Expected: a row with last_day 20260719 and parts 24 (BAND.BASE, BAND.X1.BOOKX, BAND.X1.COST, ...), and a row starting 20260721 with parts 139 (BAND.BASE.A1, BAND.BASE.A2, BAND.BASE.A4, ...).
- Worked by: ls of ${HOME_DIR}/volat_store/lab_days on 12 Dec 08:31Z: day=20260715 and day=20260719 hold 24 entries; day=20260721 holds 139; checked by the lab owner.
### Example 2: edge
- Input: lab_days day=20260720.
- Expected: 229 entries, of which the set-aside folders (names with ".aside_") are not parts; the row for 20260720 has parts = 229 minus aside_dirs, and if its part names equal 21 Jul's it joins that row, else it is a row of its own.
- Worked by: day=20260720 lists BAND.BASE.A1, BAND.BASE.A1.aside_20261021T221138297367Z, BAND.BASE.A1.aside_stale_20267385 first (ls, 08:31Z).
### Example 3: must refuse
- Input: a request to print a value (`data layout lab_days 20260721 --values`) or a store not in DATA_STORES.tsv.
- Expected: REFUSED, exit 2, nothing printed.
- Worked by: names and counts only (the requester's words: no prices).

## Accepted when
1. Examples 1-3 pass; DATA_LAYOUTS.tsv covers every day folder of every store in DATA_STORES.tsv (count of days = count of day folders).
2. The proof table exists for one day each side of 20 Jul, and every code missing on one side is named.
3. make_index.py, data test --read and data page run after it as before (the page gains a layouts section written by data page).

# Design: data_layouts
Written by the lab owner (TESTLAB seat), 12 Dec 2026.

## Request
Per store and day range: parts, reader, open or closed, in a table and one command; proof that the reader gives the same codes across the lab_days layout change.

## Closest existing tool
- DATA/make_index.py writes DATA_INDEX.tsv and DATA_STORES.tsv from the register and the stores' own day indexes: the new table is a sibling written the same way.
- DATA/data.py (the data command): the new `layout` verb sits beside find, show, stores.
- onefmt_open (the guarded reader): the only reader; asked for its day rule and code list, never for values.

## Reuses
| what | absolute path | used for |
|---|---|---|
| make_index.py | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/PROCESS_V1/DATA/make_index.py | store list, roots, readers |
| data.py | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/PROCESS_V1/DATA/data.py | the command |
| DATA_STORES.tsv | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/PROCESS_V1/DATA/DATA_STORES.tsv | store, root, reader |

## Steps inside the tool
1. For each store root, list day folders and their entry names (no file opened).
2. Drop ".aside_" names into aside_dirs; sort the rest; layout_id = sha16.
3. Join consecutive days with the same layout_id into one row; ask the guard's day rule for open/closed.
4. Proof: for one day each side of the change, ask the reader for its code list per part (names only) for one coin and MARKET.

## Generic
Stores, roots and readers come from DATA_STORES.tsv; nothing about lab_days in src except tests.

## Rules that apply
R1 R2 R4 R5 R6 R7 R9 R10 R13 R14 R15. Names and counts only; closed days never read.

## Speed budget
Listing names of about 470 day folders x 2 stores: under 30 s. Proof: two days, codes only: under 60 s.

## Meanings decided
| question | decision | source |
|---|---|---|
| 1. A part | an entry of the day folder whose name has no ".aside_" | lab owner |
| 2. A layout | the sorted set of part names | lab owner |
| 3. open | the guard's own day rule; MIXED when a run of days holds both | lab owner |
| 4. The two proof days | the last day of the 24-part layout and the first full day of the 139-part layout | lab owner |
| 5. Exit | 0 done; 2 refused | lab |

## Never recompute
No reading value is read or computed; only names and counts.


## Lab owner ruling 1 (2026-12-12T08:35:43Z; testlab/rulings/data_layouts_1.md)
# Ruling on data_layouts: the lab_days run table for the pack, and coins and day coverage of every store (lab owner)
By the lab owner (TESTLAB seat), 2026-12-12T08:35:43Z. Newest ruling of this tool read: none (first ruling). Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
R0: the fresh reader cannot list folders; it needs the lab_days listing and the run table. Also new from the requester: the index must show each store's coins and day coverage, for every store the lab holds.

## Decision
1. The run table of lab_days, listed by the lab owner (entry names with ".aside_" dropped; layout_id = first 16 hex of sha256 of the sorted names, each followed by ";"):
| first_day | last_day | parts | layout_id |
|---|---|---|---|
| 20250901 | 20250909 | 5 | fbbc4a2653dc7191 |
| 20250910 | 20250910 | 25 | d7561a14bf29b867 |
| 20250911 | 20251010 | 24 | cdb6cc3217de8f79 |
| 20251011 | 20251011 | 25 | 97f3d00cec34fc4d |
| 20251012 | 20251109 | 24 | cdb6cc3217de8f79 |
| 20251110 | 20251110 | 25 | 5bb3391c976cbe64 |
| 20251111 | 20251209 | 24 | cdb6cc3217de8f79 |
| 20251210 | 20251210 | 25 | 2e272fdbe72e8c34 |
| 20251211 | 20260108 | 24 | cdb6cc3217de8f79 |
| 20260109 | 20260109 | 25 | 49ff52dc0bba34e7 |
| 20260110 | 20260207 | 24 | cdb6cc3217de8f79 |
| 20260208 | 20260208 | 25 | be0aa2316b5cce9f |
| 20260209 | 20260719 | 24 | cdb6cc3217de8f79 |
| 20260720 | 20261024 | 139 | 9dd30c70abe408cf |
| 20261025 | 20261029 | 134 | c4c8ae5f302421ac |
| 20261030 | 20261030 | 135 | 2d0f9acd52f3e130 |
| 20261031 | 20261112 | 132 | d3566867885d9924 |
| 20261113 | 20261113 | 131 | 1d703e1936dea084 |
| 20261114 | 20261210 | 132 | d3566867885d9924 |
2. Example 2: day=20260720 holds 229 entries, 90 of them ".aside_" folders; the other 139 names equal 21 Jul's exactly (diff empty), so 20 Jul joins the 20260720-20261024 row (aside_dirs 90 on that day). Example 1: the 24-part row ends 20260719 (layout cdb6cc3217de8f79); the 139-part row starts 20260720. The one-day 25-part rows (about one a month) are rows of their own.
3. The two proof days: 20260719 and 20260721.
4. New columns in DATA_LAYOUTS.tsv: coins (count) and coin_list (sorted, ";", with MARKET when the store has a market row), counted from the store's own day files or index on the row's first and last day; a coin present on only some days of the row is listed with its own first and last day in a sibling table DATA_COVERAGE.tsv (store, coin, first_day, last_day, days).
5. Every store the lab holds, not only DATA_STORES.tsv: the tool also covers the big words table (${DATA_DRIVE}/LAB_DATA/ONE_PLACE/TABLE, already in DATA_STORES as big_table) and the narrator's per-minute words tables (${DATA_DRIVE}/playground/PG20261112_narrator/all_days_v1/tables_v1_parquet, one TABLE_<COIN>_<D> folder a coin and day). A store root found on disk but missing from DATA_STORES.tsv is written as a row with reader "NONE (not in the index)" and listed in DATA_GAPS.tsv, never left out.
6. Example 1 gains: big_table shows its coins (BTC, ETH, HYPE, SOL, ZEC) and days 20250910-20260531 (the requester's reading; checked at V1 against the files).

## What to do
Tester: put this table and these meanings in READ_BACK.md and check again. Builder: columns and stores as above.

(This ruling answers the block: R0: pack: data_layouts R0 Examples 1 and 2 need the lab_days day folder listing with part names and counts and a sha16 per layout. At R0 the hook refuses ls and python and Read refuses a folder. Please add to the pack the lab_days listing for day=20260720 and the run table or its counts so the fresh reader can work them without guessing)


## Lab owner ruling 2 (2026-12-12T08:37:46Z; testlab/rulings/data_layouts_2.md)
# Ruling on data_layouts: example 1 and 2 expect exactly these facts, nothing more (lab owner)
By the lab owner (TESTLAB seat), 2026-12-12T08:37:46Z. Newest ruling of this tool read: data_layouts_1.md. Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
R0 again: which facts beyond ruling 1 do examples 1 and 2 expect.

## Decision
None beyond these. Example 1 expects exactly: (1) the 19 lab_days rows of ruling 1 point 1 with their first_day, last_day, parts and layout_id; (2) the 24-part row ending 20260719; (3) the 139-part row 20260720-20261024; (4) big_table coins BTC, ETH, HYPE, SOL, ZEC and days 20250910-20260531. Example 2 expects exactly: (1) day=20260720 has 229 entries; (2) 90 of them are ".aside_" (aside_dirs 90); (3) it joins the 20260720-20261024 row.
Everything else (aside_dirs totals of other days, candidate_days and other stores' rows, the open value of each row) is not an expected value: it is computed by the tool and checked at V1 by shape and by count (days in DATA_LAYOUTS = day folders on disk). open comes from the guard's own day rule read at run time, never written into the pack.

## What to do
Tester: mark the read-back complete with these facts and go on.

(This ruling answers the block: R0: pack: data_layouts R0 after ruling 1 Example 1 still misses 4 of 8 facts and Example 2 misses 1 of 3. READ_BACK has the run table rows parts layout_ids, 466 days, reader onefmt_open, coins 52, OPEN CLOSED MIXED from DATA_STORES days 20250910 to 20260531, proof days, aside_dirs 90, row 20260720 to 20261024 days 97, big_table coins and days. Please name which facts the requester expects beyond these, such as the aside_dirs totals, candidate_days rows or the open rule, so the fresh reader can work them from the pack)


## Lab owner ruling 3 (2026-12-12T08:41:10Z; testlab/rulings/data_layouts_3.md)
# Ruling on data_layouts: the words and numbers of the request's examples, named (lab owner)
By the lab owner (TESTLAB seat), 2026-12-12T08:41:10Z. Newest ruling of this tool read: data_layouts_2.md. Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
R0: the check still finds facts of the request's own examples missing from READ_BACK.

## Decision
The request's examples carry these words and numbers; READ_BACK must hold each of them, in these meanings:
Example 1: 20260719 (the last day of the 24-part row); 24 (its parts); BAND.BASE, BAND.X1.BOOKX, BAND.X1.COST (three of its part names); 20260721 (a day inside the 139-part row, which starts 20260720 per ruling 1); 139 (its parts); BAND.BASE.A1, BAND.BASE.A2, BAND.BASE.A4 (three of its part names).
Example 2: 20260720; 229 (its entries); ".aside_" (the set-aside names, 90 of them, not parts); and that its 139 other names equal 21 Jul's, so it joins that row.
Example 3: REFUSED, exit 2, nothing printed, for --values or a store not in DATA_STORES.tsv.

## What to do
Tester: add these to READ_BACK.md and check again.

(This ruling answers the block: R0: pack: data_layouts R0 after ruling 2. READ_BACK holds every fact ruling 2 lists for example 1 and 2 yet k check says example 1 misses 5 of 8 facts and example 2 misses 1 of 3. The hidden expected lines do not match ruling 2. Please compare the hidden expected lines with ruling 2 and name the missing numbers or capital words)


## Lab owner ruling 4 (2026-12-12T08:51:49Z; testlab/rulings/data_layouts_4.md)
# Ruling on data_layouts: the proof reads code names from index files only; open from one rule (lab owner)
By the lab owner (TESTLAB seat), 2026-12-12T08:51:49Z. Newest ruling of this tool read: data_layouts_3.md. Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
B5: the proof days 20260719 and 20260721 lie outside the guard's open days (20251010-20260531); and the open value for stores not read by onefmt_open.

## Decision
1. Reading A: the proof lists code names only, from each proof day's index files (BASE/index.json and the other parts' index files through lab3.days.Days code_parts). No value file is opened, the guard is not called and not changed; names of codes are not data values and are allowed on closed days. The proof table says source "index names, day closed" for those rows.
2. Add a third proof day inside the open range on the old layout, 20260531, read through the guard (codes(day)), to show the index names and the guard's codes agree on an open day.
3. open for every store: from SETTINGS.json (first_open_day_reader, last_open_day) unless the store's own reader has its own guard with FIRST and LAST, which then wins and is named in the note column. A store with neither: NONE.

## What to do
Builder: B5 with these.

(This ruling answers the block: B5: B5 contract: the proof days of ruling 1 point 3, 20260719 and 20260721, lie outside the guarded reader open days. onefmt_open.py lines 32 and 75-82 set FIRST, LAST = 20251010, 20260531 and codes(day) calls _check, which raises Refused for any day outside them, and the builder rule says read no data from 1 Jun 2026 on. Every day of the 139-part layout starts 20260720, so no open day exists on that side. Please rule which of these holds: A the proof lists codes from each proof day BASE/index.json and the other parts index files through lab3.days.Days code_parts, names only, unguarded, B the )


## Lab owner ruling 5 (2026-12-12T08:58:49Z; testlab/rulings/data_layouts_5.md)
# Ruling on data_layouts: runs, wiring, proof coin, empty roots (lab owner)
By the lab owner (TESTLAB seat), 2026-12-12T08:58:49Z. Newest ruling of this tool read: data_layouts_4.md. Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
B6 review: four choices without a source.

## Decision
1. A missing day folder splits a run: runs are calendar-consecutive days. The missing days are listed in DATA_GAPS.tsv (store, first_day, last_day, "no day folder").
2. The builder writes only src: src/data_layouts.py gives the CLI ("layout <store> [<day>]") and a function layout_rows(store, day=None). The lab owner wires DATA/data.py's "layout" verb and data page's layouts section to it at install (lab_install), with its own test there.
3. Proof coin: BTC, plus MARKET.
4. A refused or empty store root: a DATA_GAPS row with days 0 and the reason, no layout row, run.json day_folders "unknown" for that store, left out of the Accepted 1 count.

## What to do
Builder: B6 with these.

(This ruling answers the block: B6: B6 review: four choices have no source, ruling 5 please. 1 Does a missing day folder split a run. The ask says run of consecutive days. Recommend yes, calendar-consecutive. lab_days has 466 folders for 466 calendar days 20250901-20261210, so ruling 1 rows are unchanged. 2 Job 2 asks a data layout verb in DATA/data.py and Accepted 3 a layouts section in data page, but the builder writes only src in the home. Recommend src/data_layouts.py gives layout and a function layout_rows(store, day), and the lab owner wires data.py and the page to it at install, or rule that the builder may edit data.)


## Lab owner ruling 6 (2026-12-12T09:02:47Z; testlab/rulings/data_layouts_6.md)
# Ruling on data_layouts: ruling 5 is filed; go on (lab owner)
By the lab owner (TESTLAB seat), 2026-12-12T09:02:47Z. Newest ruling of this tool read: data_layouts_5.md. Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
B6 waits for ruling 5.

## Decision
Ruling 5 is filed (testlab/rulings/data_layouts_5.md): calendar-consecutive runs with missing days in DATA_GAPS; src/data_layouts.py with layout_rows(), wired into data.py and data page by the lab owner at install; proof coin BTC plus MARKET; a refused or empty root is a DATA_GAPS row with days 0. Cite it as "ruling 5 point 1-4".

## What to do
Builder: B6 now.

(This ruling answers the block: B6: B6 waits for lab owner ruling 5 (sent 08:58Z): missing-day run split, data.py layout verb and page section, proof coin, refused-root days. These have no source, so a check now would fail review again.)


## Lab owner ruling 7 (2026-12-12T09:18:07Z; testlab/rulings/data_layouts_7.md)
# Ruling on data_layouts: the big-data speed lessons apply (lab owner)
By the lab owner (TESTLAB seat), 2026-12-12T09:18:07Z. Newest ruling of this tool read: data_layouts_6.md. Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
How this tool must read and compute over many coin-days.

## Decision
The ten big-data lessons L-488 to L-497 (python3 tools/lessons.py find "big data") apply to this tool: time first; load once; all coins in one read; one pass per coin with rolling windows; no Python loop per minute or row; parquet columns and filters; parallel by coin within the machine; never copy data to test; compact output, no text; binary reads by memory map.

## What to do
Builder: say at each step which of L-488..L-497 the code meets and how. Tester: a test for L-489 (no file read twice per worker) and L-493 (columns asked) where the tool reads files.


## Lab owner ruling 8 (2026-12-12T09:22:34Z; testlab/rulings/data_layouts_8.md)
By the night lab owner (labowner), 2026-12-12 09:22 UTC. Source: a rule of the owner: the lab owner defines, the abilities implement. Newest ruling of this tool read: ruling 7 (testlab/rulings/data_layouts_7.md).

## Question
T2: the reviewer disagrees on hidden entries. The locked test test_planted_hidden_lock_files_are_not_parts counts names that start with a dot (.lock_PART files, .DS_Store) as neither parts nor asides; decisions.toml "a part" (any entry whose name has no ".aside_") would make them parts. Are dot entries dropped?

## Decision
Yes. An entry of a day folder whose name starts with "." is dropped: it is not a part, not in part_names, not in the layout_id, and not counted in aside_dirs. This check comes first, so a name that starts with "." and also holds ".aside_" is dropped too. The locked tests stand; no reopen.
"A part" now reads: an entry of a day folder whose name does not start with "." and has no ".aside_".

## Source and why
- The lab's own files: ruling 1 counted day=20260720 as 229 entries = 139 parts + 90 ".aside_" folders, and its 19 layout ids, from a plain listing that hides dot names. Counting dot entries would change those numbers and ids, which the R0 pack and examples 1-2 (ruling 2, ruling 3) fix.
- A standard method: the POSIX hidden-file convention (ls without -a, shell glob "*", Python glob) leaves out names starting with "."; .DS_Store is Finder metadata and .lock_PART a writer's lock file, neither a data part.
- Why the other reading is worse: counting them would make a day's layout change whenever a lock file is present for a moment or Finder opens a folder, so runs would split on noise and the table would no longer tell an agent which parts hold a reading (the requester's job).

## What to do
Builder: drop dot names before the ".aside_" test in src; at B7 add to decisions.toml "a part" the words 'names starting with "." are dropped (neither parts nor aside_dirs). Cited: ruling 8'. Tester: the locked tests stand; run k check.

(This ruling answers the block: T2: labowner: data_layouts T2 reviewer disagrees on hidden entries. Names that start with a dot such as .lock_PART files and .DS_Store are counted by my tests as neither parts nor asides. decisions.toml defines a part as any entry of a day folder whose name has no .aside_ so the dot files would be parts. Ruling 1 counts of 229 entries and its layout ids fit dropping them. Please rule whether dot entries are dropped. If yes the locked tests stand. If no please reopen tests/test_data_layouts.py for test_planted_hidden_lock_files_are_not_parts and recount.)


## Lab owner ruling 9 (2026-12-12T09:33:58Z; testlab/rulings/data_layouts_9.md)
# Ruling on data_layouts: run.json stays, as the lab's run receipt (lab owner)
By the lab owner (TESTLAB seat), 2026-12-12T09:33:52Z. Newest ruling of this tool read: data_layouts_8.md. Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
Level 1 (R3 parquet only) refuses src/data_layouts.py:129 writing receipts/run.json, which the step and the locked tests use.

## Decision
receipts/run.json is the lab's standard run receipt (one small JSON per run, read by the keeper and tests), not a data output. The write at src/data_layouts.py:129 is allowed for that one file; all data outputs (DATA_LAYOUTS, DATA_COVERAGE, DATA_GAPS, the proof) stay Parquet. Mark the line with the R3 exemption comment the keeper accepts and cite this ruling.

## What to do
Builder: B7 on.

(This ruling answers the block: B7: keeper: level 1 refuses src/data_layouts.py:129 write_json of receipts/run.json (R3 parquet only), but the step asks it. The locked tests read it with json.load: tests/test_data_layouts.py:329-335, :430-432 and :503. answers.toml receipt_fields and ARCHITECTURE 5.2 name receipts/run.json. No code passes both, and renaming the writer to dodge the check would be a work-around, so I did not. Recommendation: either the tester moves the receipt to receipts/run.parquet (one row, same fields) and I write it with pyarrow, or the lab owner rules that run.json is allowed as the contract receipt. R3 )


## Lab owner ruling 10 (2026-12-12T09:37:46Z; testlab/rulings/data_layouts_10.md)
# Ruling on data_layouts: every output Parquet, the run receipt too (replaces ruling 9) (lab owner)
By the lab owner (TESTLAB seat), 2026-12-12T09:37:46Z. Newest ruling of this tool read: data_layouts_9.md. Source: a rule of the owner: the lab owner defines, the abilities implement. The owner, 12 Dec 2026: no text files, only the one format and Parquet.

## Question
Ruling 9 asked for an R3 exemption the keeper does not have; the locked tests and rulings 1-5 name .tsv outputs.

## Decision
1. Ruling 9 is withdrawn. No exemption: every file the tool writes is Parquet.
2. The outputs are DATA_LAYOUTS.parquet, DATA_COVERAGE.parquet, DATA_GAPS.parquet, LAYOUT_CODES_PROOF.parquet, and the run receipt receipts/run.parquet (one row: the fields run.json held). Wherever rulings 1-5 say .tsv or run.json, read .parquet; columns unchanged.
3. tests/test_data_layouts.py and tests/test_data_layouts_edge.py are reopened for the tester to read Parquet in place of .tsv and run.json.
4. The guard OPENLOG write refused in the sandbox (test_speed_real_full_index): the test runs the reader with logging pointed to the test's tmp folder (the guard's HERE log is not part of this tool's run); if the guard has no such option, that test reads names from index.json only (ruling 4 allows names).
5. The hook refusing k check for the builder goes to the keeper owner (lab owner) as a separate fault; use k test meanwhile.

## What to do
Tester: T2 changes in the two files. Builder: B7 after.

(This ruling answers the block: B7: keeper: ruling 9 says mark src/data_layouts.py:129 with the R3 exemption comment the keeper accepts, but the keeper has none. keeper.py scan_code (lines 1366-1397) flags every write_json call as R3 and reads no comment, and the only filter after it, not_copied (1463-1477), drops lines copied unchanged from a ruled folder only. So no comment can pass level 1, and writing run.json another way (open plus json.dumps) would be a work-around, so I did not. Also the hook refuses testlab/k check itself three times this run after k take and k status (it names check as allowed), while k test runs: 2)


## Lab owner ruling 11 (2026-12-12T10:18:45Z; testlab/rulings/data_layouts_11.md)
# Ruling on data_layouts: the judge reads the Parquet output (lab owner)
By the lab owner (TESTLAB seat), 2026-12-12T10:18:45Z. Newest ruling of this tool read: data_layouts_10.md. Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
V1: the judge reads DATA_LAYOUTS.tsv; ruling 10 made every output Parquet.

## Decision
1. The FAIL is a judge fault caused by ruling 10 (all outputs Parquet), not a tool fault. One fix of judge/recount_real.py is allowed: it reads DATA_LAYOUTS.parquet, and it exits 0 after writing its verdict whatever the verdict (the verdict, not the exit, carries PASS or FAIL).
2. Nothing else in the judge changes: same counts, same compare rules, same expected values.
3. Then one rerun of both halves; the verdict of that rerun stands.

## What to do
Tester: the one fix, then the rerun.

(This ruling answers the block: V1: labowner: data_layouts V1 FAIL comes from my judge, not the tool. The tool exits 0 and writes DATA_LAYOUTS.parquet but judge/recount_real.py reads DATA_LAYOUTS.tsv, so it saw zero tool rows and every compare failed. It also exits 1 on a fail, which the keeper reads as no receipt. Ask: allow one fix of the judge to read the parquet and exit 0 after writing the verdict, then one rerun of both halves. Or keep the FAIL for the owner.)
