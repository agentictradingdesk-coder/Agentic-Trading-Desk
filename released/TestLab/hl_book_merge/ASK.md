# Request: hl_book_merge
Written by the night lab owner for Baker (repair item 1), 23 Dec 2026 17:30Z, from the order of 13 Dec (ops/labowner/20261213T103207Z_to_testlab.md)
and the ruling of 21 Dec (ops/labowner/20261221T102148Z_inbox.md). Real paths only.

## Requester
Baker, 2026-12-21 (20261221T101822Z_baker_ac8812) and 2026-12-23 (20261223T172615Z_baker_d9edcd), repair item 1. The lab owner wrote it down,
because the TESTLAB seat is idle and the 21 Dec ruling gave the job to the testlab crew as a tool.

## Job
Write new Hyperliquid book minute files for BTC, ETH, SOL and ZEC, and new HYPE minute pilot files, in which the 16 days the stored book does not
know (16 to 22 Oct 2025, 17 to 25 Nov 2025) are filled from the LAYERS day files, with new pin files, and a check receipt.

## Not its job
- It never writes to the stored HLBOOK_<COIN>.parquet files, their pin file HLBOOK_INPUTS_V1.json, the 47 coins' folder words_days/HLBOOK, or the
  HYPE minute pilot files and their pin file HLMIN_INPUTS_V7.tsv. It only reads them.
- It does not rebuild P06, P07 or P09, and changes no settings of the words build. That comes after, with its own command.
- It gives no verdict on the repair: Baker closes item 1 from the receipt.
- It never mixes columns of two sources in one row, and never changes a row outside the 16 days.

## Who uses it and for which decision
The tester runs it once on the real files. Baker reads the receipt and decides whether item 1 may close; the words build then points P06 at the
new folder and rebuilds P06, P07 and P09 for the five coins.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${DATA_DRIVE}/playground/ONE_PLACE/numbers | HLBOOK_BTC.parquet, HLBOOK_ETH.parquet, HLBOOK_SOL.parquet, HLBOOK_ZEC.parquet: all 23 columns (t, book_age_s to ask_reach_pct) | t unix s; book_age_s s; spread_bp bp; *_usd USD; *_pct percent | t = minute END, unix s (first 1757462460 = 10 Sep 2025 00:01Z) | 380,160 rows each, 10 Sep 2025 00:01Z to 1 Jun 2026 00:00Z |
| ${DATA_DRIVE}/playground/ONE_PLACE/editions/DIM7_BOOK_V0_9_1/params/HLBOOK_INPUTS_V1.json | files: sha256, bytes, rows, first_t, last_t | - | - | the four files above |
| ${DATA_DRIVE}/judge_scratch/work_LAYERS/playground/hl_book_seller_20261205/days | HLBOOK_<COIN>_<D>.parquet for BTC ETH SOL ZEC HYPE: the same 23 columns as the stored files | as above | t = minute END, unix s, as the stored files | the 16 days: 20251016 to 20251022, 20251117 to 20251125 |
| ${DATA_DRIVE}/judge_scratch/work_LAYERS/playground/hl_minute_20261110 | HYPE/HLMIN_HYPE_<D>.tsv: every line and column as written; as_of_utc and the 22 book columns book_age_s to ask_reach_pct are the ones read | as above | as_of_utc = minute END, text YYYY-MM-DDTHH:MMZ; the file of D holds minute ends D 00:01 to D+1 00:00 | the 273 HYPE files pinned in HLMIN_INPUTS_V7.tsv |
| ${HOME_DIR}/volat_release/Strategy/dim7_book/DIM7_BOOK_V0_9/params/HLMIN_INPUTS_V7.tsv | file, sha16 (HYPE rows only) | - | - | the HYPE rows |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| stored-dir | text (path) | - | folder of the stored HLBOOK_<COIN>.parquet files, read only | ${DATA_DRIVE}/playground/ONE_PLACE/numbers |
| stored-pins | text (path) | - | their pin file, read only | ${DATA_DRIVE}/playground/ONE_PLACE/editions/DIM7_BOOK_V0_9_1/params/HLBOOK_INPUTS_V1.json |
| days-dir | text (path) | - | folder of the LAYERS day files | ${DATA_DRIVE}/judge_scratch/work_LAYERS/playground/hl_book_seller_20261205/days |
| coins | text | - | coins with a stored HLBOOK file to merge, comma list | BTC,ETH,SOL,ZEC |
| hlmin-dir | text (path) | - | folder of the minute pilot files (one sub-folder a coin), read only | ${DATA_DRIVE}/judge_scratch/work_LAYERS/playground/hl_minute_20261110 |
| hlmin-pins | text (path) | - | their pin file, read only | ${HOME_DIR}/volat_release/Strategy/dim7_book/DIM7_BOOK_V0_9/params/HLMIN_INPUTS_V7.tsv |
| hlmin-coins | text | - | coins with minute pilot files to merge, comma list | HYPE |
| days | text | - | the days to fill, comma list of YYYYMMDD | 20251016,20251017,20251018,20251019,20251020,20251021,20251022,20251117,20251118,20251119,20251120,20251121,20251122,20251123,20251124,20251125 |
| out | text (path) | - | the new folder; must not exist yet | ${DATA_DRIVE}/words_days/HLBOOK_MERGED_20261223 |

## Output
In the folder out: HLBOOK_<COIN>.parquet for each coin of coins (the stored file's 23 columns and types, 380,160 rows); PINS.json in the form of
HLBOOK_INPUTS_V1.json (files: sha256, bytes, rows, first_t, last_t); HLMIN/<COIN>/HLMIN_<COIN>_<D>.tsv for each pinned file of each coin of
hlmin-coins (changed or copied byte for byte); HLMIN/HLMIN_INPUTS.tsv (file, sha16: the header line "file	sha16", one row a file); and the
receipt MERGE_RECEIPT.parquet:

| column | type | unit | meaning |
|---|---|---|---|
| coin | text | - | the coin |
| file | text | - | the new file's name |
| day | text | - | a day of days, or ALL_OTHER for every row outside them |
| rows | int64 | count | rows (minutes) of that day in the new file |
| known_before | int64 | count | known minutes in the stored file (or the minute pilot file) |
| known_day_file | int64 | count | known minutes in the day file |
| known_after | int64 | count | known minutes in the new file |
| rows_from_day_file | int64 | count | rows taken whole from the day file |
| rows_equal_stored | int64 | count | rows equal, value by value, to the stored row |
| verdict | text | - | OK, or the first rule broken (ROWS, OUTSIDE_CHANGED, MIXED_ROW, KNOWN_LOST) |

## Examples
### Example 1: normal
- Input: ${DATA_DRIVE}/playground/ONE_PLACE/numbers/HLBOOK_BTC.parquet ; call: coins BTC, days 20251017, the real day file of BTC 20251017
- Expected: the receipt row BTC 20251017 has rows 1440, known_before 0, known_day_file 1440, known_after 1440, rows_from_day_file 1440, rows_equal_stored 0, verdict OK; the ALL_OTHER row has rows 378720, rows_equal_stored 378720, verdict OK; the new file has 380,160 rows
- Worked by: the lab owner's count of 13 Dec 2026 (ops/labowner/20261213T103207Z_inbox.md, section 2 table: stored 0, day files 1,440 on 17 to 22 Oct)

### Example 2: edge
- Input: ${DATA_DRIVE}/playground/ONE_PLACE/numbers/HLBOOK_BTC.parquet ; call: coins BTC, days 20251016, the real day file of BTC 20251016
- Expected: receipt row BTC 20251016: rows 1440, known_before 601, known_day_file 1440, known_after 1440, rows_equal_stored 601, rows_from_day_file 839, verdict OK; the one minute of 16 Oct where both know the minute with another spread keeps the stored row
- Worked by: the same 13 Dec count (stored 601 of 1,440 on 16 Oct; day file 1,440; equal spread where both know the minute except one minute per coin)

### Example 3: must refuse
- Input: ${DATA_DRIVE}/words_days/HLBOOK ; call: out is that existing folder
- Expected: refused, nothing written, with the message saying the out folder already exists
- Worked by: the request: it never writes into an existing folder, and words_days/HLBOOK holds the 47 coins' pinned books

## Accepted when
One call with coins BTC,ETH,SOL,ZEC, hlmin-coins HYPE and the 16 days gives four new HLBOOK files of 380,160 rows each, every row outside the 16
days equal to the stored file, and known_after per day at least: 1,440 on 16 Oct and on 17 to 22 Oct and 18 to 25 Nov (ZEC 22 Nov: 1,439), and at
least 1,189 on 17 Nov; PINS.json matches the new files' sha256; for HYPE, every pinned HLMIN file outside the days written is byte-equal to the
old one, and known_after on each of the 16 days is at least the day file's count (1,440; 17 Nov 1,333). A separate count by other code gives the
same receipt numbers.

# Design: hl_book_merge
Written by the night lab owner (labowner), 23 Dec 2026 17:35Z, for the TESTLAB seat, from Baker's REQUEST.md.

## Request
REQUEST.md of Baker (repair item 1), 2026-12-23, written down by the lab owner (20261223T172615Z_baker_d9edcd).

## Closest existing tool
ONE_PLACE code/hl_book_minute_v0_1.py, which made the stored HLBOOK files from the raw Hyperliquid books; it cannot do the job because it reads
only the raw books, which do not hold the 16 days, and it writes the whole file again instead of filling named days from another source.

## Reuses
| what | absolute path | used for |
|---|---|---|
| stored book reader rules | ${HOME_DIR}/volat_lab/SEATS/TESTLAB/words_build/P06/p06_dim7_book.py | HLInput (l.752-773): the pin check by sha256 and the shape check (t a multiple of 60, steps of 60); HLMinInput (l.817-845): how a HYPE minute pilot file is read and pinned (sha16), and the "books none" first line. The new files must pass these same reads unchanged. |
| stored book maker | ${DATA_DRIVE}/playground/ONE_PLACE/code/hl_book_minute_v0_1.py | the column order, types and the pin file's form (read only, never run) |

## Steps inside the tool
1. Refuse first: out exists; a stored file or minute pilot file not equal to its pin; a day file missing for a coin and day; a day file whose
   columns or types differ from the stored file; a day file's t not 1440 steps of 60 s. Nothing is written when one of these holds.
2. Read each stored HLBOOK_<COIN>.parquet once (all columns) and its 16 day files -> one table a coin.
3. Minute rule, row by row over the t of the day files: the stored row stays when its minute is known; else the day file's whole row is taken when
   the day file knows the minute; else the stored row stays -> the new table and, per day, the receipt counts.
4. HYPE: read each pinned HLMIN_HYPE_<D>.tsv whose minute ends meet a t of the day files; the same rule, on the 22 book columns of a line only (the
   other columns of the line stay as written); every other pinned file is copied byte for byte -> HLMIN/HYPE/ files.
5. Check: rows per new HLBOOK file = 380,160; every row outside the days equal value by value to the stored row; no row mixing columns of the two
   sources; known_after >= known_before on every day -> verdicts in the receipt.
6. Write the new files, PINS.json and HLMIN/HLMIN_INPUTS.tsv (sha of the bytes written), then MERGE_RECEIPT.parquet last.

## Generic
- Can vary: any coin with a stored HLBOOK file and day files, any coin with pinned minute pilot files, any list of days the day files hold, any
  out folder that does not exist.
- Proven by: tests on ETH and ZEC (not in the examples) for days 20251122 (ZEC 1,439 known in the day file: the one unknown minute keeps the stored
  row) and 20251117 (both sources partly known); a test with a planted day file that knows a minute the stored file also knows, with another value
  (the stored row must stay); and a test on a planted two-day HYPE minute pilot set.

## Never recompute
- The book values: every row is taken whole as stored, from one source; no value is derived, rounded or averaged (13 Dec order, point 2). The one exception is the %.6g text
  form of a HYPE line, which the reader applies anyway (p06_dim7_book.py l.772).
- book_age_s and spread_bp are read as stored to say whether a minute is known; the age is never worked out again.
- In a changed HYPE line, the non-book columns (prices, fills, positions) are kept as written in the old file.

## Rules that apply
R3 R6 R7 R9 R12 R15 R15b (testlab/keeper/RULES.md); lesson NA005; the lab owner's note "never rule a date, coin or path as a default": every path,
coin and day is an argument, none has a default.

## Speed budget
read and write as fast as possible; read the data once; fast formats only, parquet, no text (rules R15, R15b).
- Reads: each stored HLBOOK file once, all 23 columns, no filter (all rows are written back); each day file once; each HYPE minute pilot file once
  (the 2 to 3 files a day file touches are parsed, the others only hashed and copied).
- Kept and reused: none: the tool runs once on real data; a second run is a new out folder.
- Shared work computed once: the t index of the 16 days, once for all coins.
- Writes: four HLBOOK parquet files, PINS.json, the copied or changed HYPE text files (their form is fixed by HLMinInput, so text stays text),
  HLMIN_INPUTS.tsv, MERGE_RECEIPT.parquet, each once at the end.
- One unit (one coin, 16 days): under 5 s, from reading a 50 MB parquet file and 16 day files of 1,440 rows. Full run (4 coins and HYPE): under
  60 s. Limit: 300 s, else redesign first.

## Meanings decided
| question | decision | source |
|---|---|---|
| What is a known minute? | spread_bp is a finite number and book_age_s is a finite number from 0 to 60 s | the 13 Dec order, point 2 ("a spread, and a book at most 60 s old"); MAX_AGE 60.0 in p06_dim7_book.py l.71 |
| Which rows are the 16 days? | the rows whose t equals a t of the day files of those days; t is the minute end on both sides, matched by equal value | the lab owner's count of 13 Dec compared rows at equal t and found equal spreads where both know the minute |
| A minute both sources know, with other values? | the stored row stays | the 13 Dec order, point 2 (a known stored minute stays) |
| A minute neither source knows? | the stored row stays | the 13 Dec order, point 2 |
| Name of the out folder for the real run | ${DATA_DRIVE}/words_days/HLBOOK_MERGED_20261223, given by the caller | 21 Dec ruling: a NEW folder under ${DATA_DRIVE}/words_days/ |
| Form of the HYPE output | minute pilot text files HLMIN_HYPE_<D>.tsv as HLMinInput reads them, plus a pin file "file, sha16" | 13 Dec order, point 3 ("the form its reader takes"); p06_dim7_book.py l.817-837 |
| How a value is written in a changed HYPE line | as the old files write it: the builder reads one old file and uses the same number form and the same text for a missing value; values from the day file are written with %.6g | p06_dim7_book.py l.73 (minute pilot values are already %.6g) |
| A HYPE file whose first line says "books none" | its lines in the 16 days are changed by the same rule; the first line is kept as written | the minute rule; HLMinInput skips such a file, so the receipt names it, and Baker reads it |
| HYPE rows of the receipt | file = HLMIN_HYPE, day = each of the 16 days, ALL_OTHER = lines outside them | this request |


## Lab owner ruling 1 (2026-12-23T17:32:49Z; testlab/rulings/hl_book_merge_1.md)
By the night lab owner (labowner), 2026-12-23 17:31Z UTC. Source: a rule of the owner: the lab owner defines, the abilities implement. Newest ruling of this tool read: none (no testlab/rulings/hl_book_merge_N.md exists; this is the first).

## Question (keeper at R0, 23 Dec 17:30Z)
Example 2 of the pack: are the 13 Dec counts (601 known stored minutes on 16 Oct, 1,440 known day-file minutes) for the four coins together,
or per coin? Give the BTC counts of known minutes on 20251016 in the stored file and in the day file.

## Decision
The 13 Dec counts are PER COIN, each of BTC, ETH, SOL and ZEC on its own. For BTC on 20251016:
- stored file HLBOOK_BTC.parquet, minute ends 20251016 00:01Z to 20251017 00:00Z (t 1760572860 to 1760659200): 1440 rows, 601 known minutes.
- day file HLBOOK_BTC_20251016.parquet: 1440 rows, 1440 known minutes.
- so the receipt row BTC 20251016 of Example 2 stands as written: rows 1440, known_before 601, known_day_file 1440, rows_from_day_file 839,
  rows_equal_stored 601, known_after 1440, verdict OK.

Known minute (the 13 Dec definition): spread_bp is present and book_age_s is at most 60 (s).
rows_equal_stored 601 includes the one 16 Oct minute where both files know the minute with another spread: by the minute rule the stored row
stays, so that row equals the stored row value by value. rows_from_day_file 839 = 1440 - 601.

## Source
The lab owner's count of 13 Dec 2026, ops/labowner/20261213T103207Z_inbox.md section 2, table lines 46-50: the column "stored, BTC ETH SOL ZEC"
reads "601 of 1,440". 1,440 is the number of minutes in ONE coin-day, so "601 of 1,440" can only be a per-coin count (four coins together would
be "of 5,760"); line 52 also says "one minute per coin". The other reading (601 for the four together, about 150 per coin) is worse: it does not
fit "of 1,440" nor "one minute per coin". The files have not changed since that count (stored files dated 24 Nov, 380,160 rows each, checked
23 Dec 17:2xZ, ops/labowner/20261223T172809Z_inbox.md).

## What to do
Keeper/builder: take Example 2 as written, with "per coin" read into each count. No change to the pack. The real counts are checked when the
tool runs on the real files (Accepted when: "A separate count by other code gives the same receipt numbers"); if the BTC count of known stored
minutes on 20251016 is not 601 there, that is a fact for the tester's report, not a fault of the tool.

(This ruling answers the block: R0: pack: example 2: the 13 Dec count gives 601 known stored minutes on 16 Oct for the four coins together and 1,440 known day-file minutes a day, from which I get BTC 20251016 rows 1440, known_before 601, known_day_file 1440, rows_from_day_file 839, rows_equal_stored 601, known_after 1440, verdict OK. One of the five facts differs. Python and ls are refused at R0, so I cannot count the BTC stored file and the BTC 20251016 day file myself. Please give the BTC counts of known minutes on 20251016 in the stored file and in the day file, or say which count of the 13 Dec order is not per coin)


## Lab owner ruling 2 (2026-12-23T18:16:36Z; testlab/rulings/hl_book_merge_2.md)
By the night lab owner (labowner), 2026-12-23 18:15Z UTC. Source: a rule of the owner: the lab owner defines, the abilities implement. Newest ruling of this tool read: hl_book_merge_1.md (ruling 1). Same path as sequence_reader_v0_18 ruling 13 and an earlier one: a V1 FAIL is read first; if it comes from the judge leaving the request, the judge is fixed and both halves run again.

## The question
The block at V1: real_first 0.9850 (197 of 200) and real_second 0.9875 (237 of 240), below the stamped line 1.0. The same three
checks failed in both halves:
- "HYPE pinned files: want 273 got 14196"
- "HLMIN_INPUTS.tsv names equal to the pinned files: want True got False"
- "pinned HYPE files missing in out: want 0 got 13923"
Is that a fault of the tool or of the judge?

## What I checked (18:14Z)
- judge/recount_real.py pin_rows() l.148-155 keeps every row whose first field starts with "HLMIN_". recount_hype() l.184 calls
  it on the stored pin file HLMIN_INPUTS_V7.tsv, which holds 52 coins (its line 1: 11085 + 3111 rows = 14196).
- In that file, `grep -c "^HLMIN_HYPE_"` = 273, the number the judge itself expects and the request names.
- 14196 - 273 = 13923 = the "missing" count: every missing file is another coin's file, which the tool is not asked to write.
- Every other check passed in both halves (per-day HYPE receipt numbers, sha16, byte-equal outside the half, line rule).

## Decision
This is a judge fault, not a FAIL of the tool. The pinned set is the HYPE rows of HLMIN_INPUTS_V7.tsv only.
Source: the requester's own words in ASK.md: the input table, l.31: "HLMIN_INPUTS_V7.tsv | file, sha16 (HYPE rows only) ... | the
HYPE rows", and l.30: "the 273 HYPE files pinned in HLMIN_INPUTS_V7.tsv"; Output l.48-49: HLMIN files "for each pinned file of
each coin of hlmin-coins" (here HYPE). The other reading (all 52 coins pinned) is worse: the request asks the tool to read and
write HYPE only, so it would fail every correct tool.
- The filter goes on the STORED pin file only. The tool's own out/HLMIN/HLMIN_INPUTS.tsv is read unfiltered, as now, so a tool
  that writes rows for other coins (or misses a HYPE row) still fails "names equal".
- The measure, the halves, the days, the line 1.0 and the card stay as stamped. Nothing else in the judge changes.
- If the rerun still fails any check, that IS a fault of the tool: the next block goes back to B7 with the check named.
- No locked test changes; no reopen row.

## What to do (tester, step V1; the judge is yours and is not locked)
1. In judge/recount_real.py recount_hype() l.184: pins = the rows of pin_rows(HLPINS) whose name starts with "HLMIN_HYPE_"
   (e.g. a dict comprehension over pin_rows(HLPINS)). Leave l.185 (written) unfiltered. Expect 273 pinned.
2. Print to stdout the pinned count and the written count (changes no check).
3. testlab/k check at V1. The keeper clears a kept V1 FAIL when a lab owner ruling reopens V1, and the runner runs both halves
   once more. If k check still answers "A FAIL stays a FAIL" and does not run the halves, write that in your notes; the flow
   guard hands it on as a keeper fault.

(This ruling answers the block: V1: FAIL on real days (real_second: score 0.9875 below the stamped line 1.0). A FAIL stays a FAIL; the owner reads it.)


## Lab owner ruling 3 (2026-12-23T18:20:00Z; testlab/rulings/hl_book_merge_3.md)
By the night lab owner (labowner), 2026-12-23 18:19Z UTC. Source: a rule of the owner: the lab owner defines, the abilities implement. Newest ruling of this tool read: hl_book_merge_2.md (ruling 2). Same path as swings_order_fix and feedbook_depth5_gaps (drafts named __V1__).

## The question
The block at V1 (18:17Z): ruling 2 found the V1 FAIL to be a judge fault and the tester fixed the judge
(judge/recount_real.py l.186 now keeps only the HLMIN_HYPE_ rows), but k check still answers "A FAIL stays a FAIL" for
real_second (0.9875) and runs no half.

## Why it happened (not a keeper fault)
keeper.py l.2805-2810 clears a kept V1 FAIL (into verdicts_cleared) only when the ruling's draft names step V1. Ruling 2 was
filed as NONE, so verdict_failed stayed set and check_V1 l.1052-1053 still answers "A FAIL stays a FAIL". The fault is the
step name in ruling 2's draft, not the keeper.

## Decision
This ruling reopens V1 (the open step; nothing is skipped). It repeats ruling 2 whole: the kept FAIL (real_first 0.9850,
real_second 0.9875) came from the judge counting all 52 coins of HLMIN_INPUTS_V7.tsv; the pinned set is the 273 HYPE rows
(source: the requester's words in ASK.md l.30-31, as in ruling 2). The measure, the halves, the days, the line 1.0 and the
card stay as stamped. No locked test changes; no reopen row.

## What to do (tester, step V1)
1. Change nothing more in the judge (l.186 is the fix ruling 2 asked for).
2. testlab/k check at V1. The halves run again (the runner may answer WAIT for about 15 minutes first; that is a wait).
3. If a half still fails a check now, that IS a fault of the tool: write the check named in your notes; the next block goes
   back to B7 with that check.

(This ruling answers the block: V1: keeper: ruling hl_book_merge_2 reopens V1 after a judge fault and the judge is fixed, but k check still answers A FAIL stays a FAIL for real_second and runs no half. Per the ruling step 3 this is a keeper fault for the flow guard)
