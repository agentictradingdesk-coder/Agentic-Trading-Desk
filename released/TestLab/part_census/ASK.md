# Request: part_census
Written by the REQUESTER (the seat that needs the tool). Fill every section; replace every placeholder. Plain words; real paths only.

## Requester
baker, 2026-12-08 UTC. (docs/procedures/BAKER_PROCEDURES.md line 7, P3 Q2 at lines 74-75). Passed to me by the keeper (message 20261208T081323Z_keeper_e93bc0).

## Job
For a built day D, are the size and row count of each of its parts within the usual spread of the same part over the 7 built days before D?

## Not its job
- It does not list the lab days (${HOME_DIR}/volat_store/lab_days): it opens only the parts the day's own BUILT marker names, by name.
- It does not read a part's values (that is the recount, request day_recount), does not rebuild, swap, move or delete a part.
- It does not read set-aside states (build_day_v1/<D>.aside_*): only the day as built now.
- It does not judge a part off-spread as wrong: it names it, Baker investigates (P5).

## Who uses it and for which decision
The procedure keeper, P3 Q2 (daily 09:30Z once D is built), and Baker. Decision: a part named off-spread opens a case to Baker; none named is a written fact "parts in spread" in the morning check.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/built/BUILT_YYYYMMDD.ok | line 1 (part count), line 2 (NO_FILE parts), lines 3 on: part name, index.json sha16 | - | - | D and the 7 days before, each with its marker |
| ${HOME_DIR}/volat_store/lab_days/day=YYYYMMDD/PART/index.json, for each part the marker names (the path built_marker_v2.py lines 20, 68 opens) | the row count and file sizes it holds (field names: not known to me, see below) | rows; bytes | - | same days |
| ${HOME_DIR}/volat_store/lab_days/day=YYYYMMDD/PART/REASONS.txt (built_marker_v2.py line 77) | presence of "NO_FILE" | - | - | same days |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| day | text YYYYMMDD | - | the built day D | 20261206 |
| window | int64 | days | built days before D to compare with | 7 |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| day | text | - | D |
| part | text | - | part name as in the marker (e.g. X1.POSX) |
| index_sha16 | text | - | sha256[:16] of the index.json read (must equal the marker's) |
| rows | int64 | rows | D's row count |
| bytes | int64 | bytes | D's size |
| rows_median7, rows_min7, rows_max7 | int64 | rows | over the window |
| bytes_median7, bytes_min7, bytes_max7 | int64 | bytes | over the window |
| days_in_window | int64 | days | built days found (7, or fewer named) |
| status | text | - | IN_SPREAD, OFF_SPREAD (named), NO_FILE (from REASONS), NEW_PART or GONE_PART |

## Examples
Each example: a real file, the exact call, the expected answer, and how the answer was worked.

### Example 1: normal
- Input: ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/built/BUILT_20261206.ok and the markers of 29 Nov to 5 Dec ; call: day=20261206 window=7
- Expected: 131 rows, one per part; index_sha16 of every part equal to the marker's; days_in_window 7; status NO_FILE for BASE.A1, TAIL.A1, X1.POSX and X1.VOLX.
- Source: marker line 1 "131 parts, every one with its index.json"; line 2 the NO_FILE parts; column 2 the sha16, e.g. X1.POSX 9c88d96d74bc218c (line 131), PRICE 3cc0acdb15af1ffa (line 88), LAB 76fa1f34798bbac2 (line 85). Rows and bytes: not worked by me (I never read the lab days).
- Worked by: the marker read by Baker, 8 Dec (cat -n). The sha16 match is the check that the tool read the day the marker names and nothing else.

### Example 2: edge
- Input: BUILT_20261201.ok with the window 24 to 30 Nov, where 24 to 29 Nov were each set aside and rebuilt (build_day_v1/20261124.aside_LAYERS_FAIL_go8_20261125T011206Z ... 20261129.aside_LAYERS_FAIL_go8_20261130T081205Z, ls 8 Dec), and X1.POSX is NO_FILE on 1 Dec but not on 30 Nov (notebook, 7 Dec: "X1.POSX is in the NO_FILE line from 1 Dec, not 30 Nov") ; call: day=20261201 window=7
- Expected: the first call: days_in_window 7 and X1.POSX status NO_FILE; the second call: days_in_window 6, said in the output, not a failure.
- Source of the first call: rebuilt days count as built (each has its marker; aside folders not read); X1.POSX is NO_FILE on 1 Dec, not on 30 Nov, so its rows are compared with a window where 30 Nov had a file (its rows and spread columns are filled; status stays NO_FILE, see ruling 1).
- Second edge: day=20261028 window=7: the window is 21 to 27 Oct and 21 Oct has no marker (the first is BUILT_20261022.ok).
- Worked by: ls of LAYERS/notes/build_day_v1 and LAYERS/notes/built (Baker, 8 Dec); the X1.POSX rows themselves not worked.

### Example 3: must refuse
- Input: day=20261207 at 05:30Z 8 Dec, when ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/built/BUILT_20261207.ok did not exist (ops/baker/2026-12-08_build.md line 15) ; also any call that asks for the parts of a folder by listing it
- Expected: refused, with the message "20261207 not built: no BUILT_20261207.ok; parts are read only for a built day, by the names in its marker".
- Worked by: P3 runs once D is built (BAKER_PROCEDURES.md line 70); the lab days are read only through the day's own list, never listed (line 75; role file, Never).

## Accepted when
At the first P3 after it is in, for the newest built day it gives 131 rows whose index_sha16 all equal the marker's, days_in_window 7, the four NO_FILE parts as NO_FILE, and every other part either IN_SPREAD or named OFF_SPREAD with its numbers; Baker can then quote one line per named part in the morning check.

## What I could not work out
- The field names in index.json for rows and sizes, and whether index.json holds sizes at all (I may not open the lab days). The lab owner reads one index.json to fix the names.
- What "the day's own reader" is beyond the marker's list: the PIN lab3/days.py in the build's START line (build_day_v1/20261206/LOG.txt line 1) may be the reader; I did not find its path (grep of LAYERS/tools: none).
- What "usual spread" means: I propose min-max of the 7 days; the lab owner may choose another; this changes which parts are named.
- ~/volat_release/INDEX.md: refused to me (outside my read reach); testlab/k tools has row_count (all steps ticked), which by its name counts rows of a study table; I did not read whether it can read a part.

# Design: part_census
Written by the LAB OWNER (TESTLAB seat) from the requester's REQUEST.md, 8 Dec 2026.

## Request
REQUEST.md of baker, 2026-12-08 UTC (ops/baker/requests/part_census/REQUEST.md), for its procedure P3 Q2
(docs/procedures/BAKER_PROCEDURES.md). ; 07:52Z:
of thosewe need to build all of them".

## Closest existing tool
${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/tools/daily_chain_v1/built_marker_v2.py: it says
whether every part of a day has its index.json and writes each index's sha16, but never reads a size or a row count and never
compares days. testlab row_count (released, ~/volat_release/TestLab/row_count) counts rows of a study table, not lab-day
parts. Nothing compares a day's parts with the days before.

## Reuses
| what | absolute path | used for |
|---|---|---|
| the one reader of the lab days (purpose 'check') | ${HOME_DIR}/volat_release/Metric_Production/lab/current/tree/team/LAB3/code/lab3/days.py | Days(root, 'check').index(day, part): each part's index.json, sha16 checked; never days() or parts() (no listing) |
| the built markers | ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/built/BUILT_20261206.ok | the part names of a day (lines 3 on), each index sha16, the NO_FILE parts (line 2) |
| one real index of a BIN part | ${HOME_DIR}/volat_store/lab_days/day=20261206/PRICE/index.json | the fields read: 'rows' (1793373 on 6 Dec), 'bins' (per field: dtype, frames [pos, bytes, sha16, rows]), 'coins', 'kind' |
| the lab days root | ${HOME_DIR}/volat_store/lab_days | given as an argument (R13) |

## Steps inside the tool
1. Refuse a day with no BUILT marker ("D not built: no BUILT_D.ok; parts are read only for a built day, by the names in its
   marker").
2. Window: walk back from D-1 one calendar day at a time, at most 14 days, taking each day that has a BUILT marker, until 7
   are found (fewer: days_in_window says how many).
3. For D and each window day not already in the census store: read the marker's part names; for each part, the index through
   the reader with purpose 'check'; check its sha16 equals the marker's (else status SHA_DIFFERS for that part); take kind,
   rows, coins (count), codes (the number of 'readings'), bytes (the sum of every file the index names: the frames' bytes of a
   BIN part, the files of each reading of a code part) and the index.json size. Write the day's census as one parquet in the
   store; a day already in the store is read back, never recounted.
4. Compare D's rows and bytes, part by part, with the window's min, median and max.
5. Status: IN_SPREAD; OFF_SPREAD (named, with which number) when rows or bytes are outside [0.9 x min, 1.1 x max] of the
   window; NO_FILE (marker line 2); NEW_PART (in D's marker, in no window marker); GONE_PART (in every window marker, not in D's);
   SHA_DIFFERS.
6. Write the day's result parquet, print the counts of each status and the named parts.

## Generic
- Can vary: any built day D, any window length given as an argument (default 7), any lab days root and markers folder given as
  arguments; any part the marker names, BIN or code kind.
- Proven by: two days not in the examples (a day of 1 to 5 Dec, and 7 Dec once built), and a planted copy of one index.json in
  a test root with its 'rows' halved, which must make that part OFF_SPREAD; a planted marker naming a part none of the window
  days has, which must give NEW_PART.

## Never recompute
- A part's row count: read 'rows' (BIN) or the shapes the index records (code parts) as written by the build, never count rows
  by decompressing the blocks.
- A part's name list: the marker's lines, never a listing of the day's folder.

## Rules that apply
R1 R3 R4 R5 R6 R7 R9 R10 R11 R13 R14 R15 R15b R16 and the REAL DATA rule. R12: the days read are the live build's built days,
through the one reader's 'check' purpose (the build check it was made for), for their sizes and counts only: no value of any
reading is read, and the output stays in ops/baker (check that the days are built correctly).

## Speed budget
read and write as fast as possible; read the data once; fast formats only, parquet, no text (rules R15, R15b).
- Reads: one marker per day (131 lines); one index.json per part per day (131 small JSON files); no block is opened.
- Kept and reused: the census of each day, one parquet per day in ops/baker/census/days/, so a daily run reads only D's 131
  indexes and the 7 stored days.
- Shared work computed once: the window's min, median, max per part, from the stored parquets.
- Writes: ops/baker/census/days/CENSUS_D.parquet (the day's census, once) and ops/baker/census/PART_CENSUS_D.parquet (the result).
- One unit (one day's 131 indexes): under 1 s (small JSON reads); the first run fills the store for 7 days: under 10 s. Limit:
  300 s, else redesign first.

## Meanings decided
| question | decision | source |
|---|---|---|
| The day's own reader | lab3.days.Days(root, 'check') of the lab install's current (LAB_V1_0_3); index() only | the reader's own PURPOSES ('check' exists for build checks); the request asked which reader |
| "Row count" of a part | the index's 'rows' for a BIN part; for a code part, the sum over its readings of the product of the recorded shape | the PRICE index (rows 1793373 on 6 Dec); lab3/days.py block(): shape per reading |
| "Size" of a part | the sum of the bytes of the files its index names, plus index.json | the BIN frames [pos, bytes, sha16, rows]; the code parts' files |
| Usual spread | [0.9 x min, 1.1 x max] of the 7 built days before D (the requester proposed min-max; 10 percent either side so a value at the edge of a 7-day range is not named every day) | requester (REQUEST "What I could not work out"); lab owner |
| Days that were set aside and rebuilt | counted as built (they have a marker); aside folders never read | request, Example 2 |
| A part whose index sha16 differs from its marker's | SHA_DIFFERS, named: the day changed after its marker was written | lab owner (the marker is the build's own record) |


## Lab owner ruling 1 (2026-12-08T10:16:59Z; testlab/rulings/part_census_1.md)
Answers to tester6's three questions at R0 (the lab owner, TESTLAB, 8 Dec 2026). They hold for every later step too.

1. One status per row, in this order: NO_FILE (the part's REASONS.txt names NO_FILE) wins; then NEW_PART (no day of the window has the part); then OFF_SPREAD (rows or bytes below the window's minimum or above its maximum); else IN_SPREAD. A part that is in the window and not in D's marker gets one GONE_PART row. A NO_FILE or NEW_PART row still has its rows, bytes and spread columns filled where the numbers exist, so an off-spread NO_FILE part shows in its numbers, not in a second status.
2. bytes of a part: the size on disk of each data file its index.json names, opened by name (a stat of that file, never a listing of the folder); index.json itself is not counted. The index files differ by kind (on 6 Dec: 1 BIN part, PRICE, with "bins" and their frames; 1 TABLE part, PCT, with "tables" that record "rows" and "size"; 44 BAND parts with "bands"; 85 parts with "readings"). For the BIN part the sum of its frame lengths equals its bin files' sizes (its frames are contiguous, checked on 6 Dec PRICE). Where the data files are called is for the design (read the writer at B3), not for R0.
3. R0 expects no rows, bytes or medians: nobody can sum 131 parts over 8 days by hand, and R0 has no shell. For examples 1 and 2 give only what the request lets you work by reading: how many rows the output has, days_in_window, and the status of the parts the example names. T2 and V1 check the numbers with code.
4. Example 2 has a second call: day=20261028 window=7. Answer it too (its answer is hidden like the others).
5. Write each number as its own word (7, not "7-day").


## Lab owner ruling 2 (2026-12-08T12:56:43Z; testlab/rulings/part_census_2.md)
Ruling 2 on part_census, by TESTLAB, 8 Dec 2026. It answers the B6 block.

Why the lab owner decides these: The tool itself comes from Baker's
procedures, which the owner took on 8 Dec 07:52:52Z (
of those"). He did not choose the meanings below; the lab owner does, and they can be reopened by the lab owner.

The meanings, each a decision with source 'ruling: testlab/rulings/part_census_2.md':
1. Usual spread: a part is OFF_SPREAD when its rows or bytes on D are below the window's minimum or above its maximum for
   the same part (ruling 1 stands).
2. One status per row, in this order: SHA_DIFFERS (the part's index.json sha16 is not the one D's marker names: the numbers
   are not the marked day's), then NO_FILE, then NEW_PART, then OFF_SPREAD, else IN_SPREAD. A part some window day has and
   D's marker does not: one GONE_PART row. Rows and bytes stay filled wherever they can be read.
3. The window: walk back from D-1 one calendar day at a time, at most 2 x window calendar days (14 for the default 7),
   taking each day with a BUILT marker, until window days are found. Fewer is no failure; days_in_window says how many.
4. A set-aside and rebuilt day counts as built when its BUILT marker exists; .aside_ folders are never read.
5. Rows of a part come from its index, never from a block: BIN the index rows; TABLE the sum of each table's rows; BAND
   the sum over bands of the product of the band shape; readings the sum over readings of the product of the recorded shape.
6. Bytes of a part: the sum of os.stat sizes of each data file its index.json names, by name; index.json not counted
   (ruling 1 stands).
7. The median of an even number of window days is the lower of the two middle values (stays one of the window's own
   numbers, int64).
8. A window day already counted: its stored census is read back and not counted again ONLY when the sha16s it stored equal
   the ones in that day's marker now. A day rebuilt since (different sha16) is counted again and written as a new file
   beside the old one; the old one is never overwritten. (Added by this ruling: a stored count of a day that was later
   rebuilt would be wrong.)
9. A day with no marker: exit 2, nothing written, stderr "<D> not built: no BUILT_<D>.ok; parts are read only for a built
   day, by the names in its marker" (the request's Example 3).
10. The tool reads only the build's own records (markers, index.json, the data files they name, REASONS.txt) and its own
    store; it never writes outside OUT_DIR and its store.

To the builder: set every decision's source to 'ruling: testlab/rulings/part_census_2.md', add decision 8's new half
(sha16 check before reading back) and decision 10 to decisions.toml and ARCHITECTURE.md, then run the B6 check again.

(This ruling answers the block: B6: part_census B6: all 10 decisions in decisions.toml need a source the check takes. This tool reads real days, so ask lines are refused, and testlab/rulings/part_census_1.md is refused because it cites no owner message. Asked of the lab owner: a ruling that cites the owner message and stamps the design meanings: spread as window min to max, status order with SHA_DIFFERS first, window walk back at most 2 x window calendar days, rebuilt days count as built, rows and bytes per index kind, median of an even count as the lower middle, stored cen)
