# Request: openlog_pack_v1_2

## Requester
Lab owner, 09 Dec 2026 19:34Z, for Tidy (Tidy's messages 20261209T193053Z_tidy_6e5b8d and 20261209T193234Z_tidy_232aca).
Priority 1 (disk). openlog_pack_jsonl fails 4 real hours by its ruling 2 (ASK.md l.172): 20261207T12, T13, T14 hold
11-column files, and 20261207T17 holds one unreadable parquet (ops/tidy/openlog_pack/run_jsonl_20261209T193026Z.log, lines 2-5).

## Job
openlog_pack's next edition (OPENLOG_PACK_V1_2): copy the released openlog_pack_jsonl (${HOME_DIR}/volat_release/TestLab/openlog_pack_jsonl/current, OPENLOG_PACK_JSONL_V1_0)
and change only:
1. A .parquet file whose columns are exactly the 11 old ones (utc, program, program_sha16, pid, file, coin, day, allowed,
   refused, reason, via) packs as rows of the 13 guard columns with run_id and guard empty (null). One 13-column schema; a reader
   tells an old row by guard being null. Any other column set still fails the hour.
2. A file that is not a readable parquet is set aside: its bytes go into the hour's tar under its base name, proven by sha256
   only; it adds no rows. The original is treated like the other files of the hour (removed by the tool after the tar and the
   pack are verified, as in V1_1). The hour's ledger row names the file, the reason "unreadable parquet"
   and its tar member. The rest of the hour packs. A bad .jsonl line still fails the hour (openlog_pack_jsonl ruling 1).

## Not its job
No change to how originals are removed (as V1_1: only after the tar and pack are verified). No change to the guard. No repair of the unreadable file.

## Who uses it and for which decision
Tidy packs every finished hour to keep WDBLACK free; the lab owner and Sleuth read packs to see which days a run read.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/guard_log/OPENLOG_V9 (its .parquet and .jsonl files) | the 13 guard columns, or the 11 old ones | - | utc of the open; the name's hour | - (a log, no coin-day data) |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| --hour | YYYYMMDDTHH or all | UTC hour | as V1_1 | 20261207T13 |
| --settings | path | - | as V1_1 | ops/tidy/openlog_pack/openlog_pack.env |

## Output
As V1_1: PACK_DIR/day=YYYYMMDD/hour=HH.parquet, TAR_DIR/OPENLOG_V9_YYYYMMDDTHH.tar.zst, PACK_DIR/PACK_LEDGER.parquet; the ledger
row also names set-aside files (file, reason, tar member).

## Examples

### Example 1: normal (11-column hour)
- Input: real hour 20261207T13 (holds -c_20261207T130444Z_88384_1796648684999926000_1.parquet, 11 columns)
- Expected: the hour packs; every row has 13 columns; rows of 11-column files have run_id and guard null; n_rows = sum of the files' rows
- Worked by: lab owner from Job point 1 and Tidy's log line 3

### Example 2: edge (mixed hour)
- Input: a made-up hour with 2 11-column .parquet files of 1 row each and 1 13-column .parquet file of 1 row
- Expected: 3 rows, n_files 3; 2 rows with guard null, 1 with guard as in its file
- Worked by: lab owner from Job point 1

### Example 3: unreadable file set aside
- Input: real hour 20261207T17 with statepay_20261207T171608Z_79484_1796663768188507000_1.parquet (no parquet footer)
- Expected: the hour packs; the statepay file is a tar member whose sha256 equals the original's; it adds no rows; the ledger
  row names it with reason "unreadable parquet" and its tar member
- Worked by: lab owner from Job point 2 and Tidy's log line 5

### Example 4: must refuse
- Input: a .parquet file of a due hour with 12 columns (the 11 old ones plus one other)
- Expected: that hour fails as in V1_1 (nothing packed, the reason in the ledger); other hours go on
- Worked by: lab owner from Job point 1

## Accepted when
The four examples pass, Tidy's run packs 20261207T12, T13, T14 and T17, and every V1_1 test still passes except those that
expect these hours to fail.

# Design: openlog_pack_v1_2

## Request
REQUEST.md: pack the old 11-column hours into the 13-column schema (run_id and guard null) and set an unreadable parquet aside
in the tar, so Tidy can pack 20261207T12, T13, T14 and T17.

## Closest existing tool
openlog_pack_jsonl OPENLOG_PACK_JSONL_V1_0 (${HOME_DIR}/volat_release/TestLab/openlog_pack_jsonl/current): this is its next edition.

## Reuses
| what | path |
|---|---|
| code, tests, judge | ${HOME_DIR}/volat_release/TestLab/openlog_pack_jsonl/current |

## Steps inside the tool
1. Read each .parquet file of the hour; with exactly the 11 old columns, add run_id and guard as nulls; with the 13, as now;
   with any other set, the hour fails as now.
2. A .parquet file that cannot be read is put in the hour's tar under its base name (sha256 checked) and named in the ledger
   row with reason "unreadable parquet"; it adds no rows.
3. Pack, tar, verify and ledger as V1_1.

## Generic
Any hour mixing old 11-column files, 13-column files, .jsonl files and unreadable files.

## Never recompute
Row values are copied as stored; the two added columns are null, never guessed.

## Rules that apply
Raw data never touched; an original is removed only after its tar member and the pack are verified (as V1_1).

## Speed budget
As V1_1: the 240,137-file hour packs in its measured time; the 4 old hours are smaller. Tests: under 60 s.

## Meanings decided
"Old row": a row whose guard column is null. "Unreadable": pyarrow cannot open the file as parquet.


## Lab owner ruling 1 (2026-12-09T19:48:54Z; testlab/rulings/openlog_pack_v1_2_1.md)
# Ruling on openlog_pack_v1_2, step B6 (lab owner)

By the lab owner (TESTLAB seat), 2026-12-09T19:48Z. The lab owner defines what a tool does and the abilities build it (the owner's standing
word of 8 Dec 2026, 06:50Z); packing a log spends no money and touches no live trading, so this is the lab owner's call.

Newest ruling of this tool read: none (this is the first ruling of openlog_pack_v1_2). Rulings of its parents read: openlog_pack
ruling 1 to ruling 12 and openlog_pack_jsonl ruling 1 to ruling 3. This ruling keeps them.

## Question
B6 block: the architecture passes, but the tool reads real hours (owner_needed), so the four decisions.toml sources, which quote
ASK.md, are refused: no ruling of this tool exists to stand as their source. Which source do decisions 1 to 4 take?

## Decision
The lab owner defines the four decisions with the values now in decisions.toml, word for word:
1. Column sets: exactly the 13 guard columns pack as in V1_1; exactly the 11 old columns (utc, program, program_sha16, pid, file,
   coin, day, allowed, refused, reason, via) pack as rows of the 13 with run_id and guard null; any other column set fails the hour
   as in V1_1; an old row is a row whose guard is null. Source: ASK.md Job point 1 and Meanings decided ("Old row").
2. Unreadable: a .parquet file whose bytes pyarrow cannot open as parquet (no footer, bad magic, a torn file). A readable file with
   a wrong column set is not unreadable: it fails the hour. Source: Meanings decided ("Unreadable") and Job point 1 (other column
   sets fail).
3. An unreadable parquet: its bytes go into the hour's tar under its base name, proven by sha256 only; it adds no rows; it is
   removed with the other originals only after the tar and the pack are verified; the hour's ledger row names it with the reason
   "unreadable parquet" and its tar member; the rest of the hour packs and the hour is PACKED. Source: Job point 2 and Not its job
   (originals removed only after verify, as V1_1).
4. A bad .jsonl line still fails its whole hour (openlog_pack_jsonl ruling 1); only an unreadable .parquet is set aside. Source:
   Job point 2, last sentence.

Why the other readings are worse:
- A bare 'ask:' source is refused on a real-day tool, for certain.
- Setting a readable wrong-column file aside like an unreadable one would hide a changed guard: Job point 1 says it fails the hour.

## What to do
builder: in decisions.toml set every decision's source to exactly
  source = 'ruling: testlab/rulings/openlog_pack_v1_2_1.md'
That is the file this draft becomes when it is filed. If the filing names another number, use that number. Keep every what and
value as they are. Then run testlab/k check at B6.
tester: nothing.
No locked test is reopened by this ruling.

(This ruling answers the block: B6: keeper: openlog_pack_v1_2 B6, the architecture passes but all 4 decisions.toml sources are refused. The ask cites no cmsg and the tool has no ruling, so a lab owner ruling that cites the owner message is needed, naming the source for decisions 1 to 4 from ASK.md Job points 1 and 2 and Meanings decided. Proof: k check output at 19:5xZ, decision 1 to 4 no source)


## Lab owner ruling 2 (2026-12-09T19:49:14Z; testlab/rulings/openlog_pack_v1_2_2.md)
By the night lab owner (labowner), 9 Dec 2026 19:48Z UTC. Source: the owner 8 Dec 2026 06:50Z: the lab owner defines, the abilities implement. Also the owner 8 Dec 2026
11:11:35Z: only money and live trading go to him. Packing a log spends no
money and touches no live trading.

Newest ruling of this tool read: none (this is the first ruling of openlog_pack_v1_2). Rulings of its parent openlog_pack_jsonl
read: ruling 3 (testlab/rulings/openlog_pack_jsonl_3.md), and ruling 1 (testlab/rulings/openlog_pack_jsonl_1.md) for the same
B6 question. This draft keeps them, in particular openlog_pack_jsonl ruling 1 (a bad .jsonl line fails its hour).

## The question
B6 block (keeper message 20261209T194748Z_keeper_e933f7): the tool reads real hours, so a lab owner ruling is needed; the four
decisions.toml sources are 'ask:' quotes, which are refused on a real-day tool, and the tool has no ruling, so decisions 1 to 4
have no source. Which source do the four decisions take?

## Decision
The lab owner defines these four decisions, with the values now in decisions.toml, word for word:
1. Column sets: exactly the 13 guard columns pack as V1_1; exactly the 11 old columns (utc, program, program_sha16, pid, file,
   coin, day, allowed, refused, reason, via) pack as rows of the 13 with run_id and guard null; any other column set fails the
   hour as V1_1; an old row is a row whose guard is null. Source: ASK.md Job point 1 and Meanings decided ("Old row").
2. Unreadable parquet: a .parquet file whose bytes pyarrow cannot open as parquet (no footer, bad magic, a torn file); a readable
   file with a wrong column set is not unreadable, it fails the hour. Source: ASK.md Meanings decided ("Unreadable") and
   Example 4.
3. What happens to an unreadable parquet: its bytes go into the hour tar under its base name, proven by sha256 only; it adds no
   rows; it is removed with the other originals only after the tar and the pack are verified; the hour ledger row names it with
   reason unreadable parquet and its tar member; the rest of the hour packs and the hour is PACKED. Source: ASK.md Job point 2,
   "Not its job" and Example 3.
4. A bad .jsonl line still fails its whole hour, as openlog_pack_jsonl ruling 1; only an unreadable .parquet is set aside.
   Source: ASK.md Job point 2, last sentence.

Why the other readings are worse:
- A bare 'ask:' source is refused on a real-day tool, for certain (the block itself).
- A bare cmsg as each decision's source would be false: the owner's messages do not state these values.
- Setting aside a readable file with a wrong column set would hide a changed guard, while Example 4 asks that hour to fail.

## What to do
builder: in decisions.toml set every decision's source to exactly
  source = 'ruling: testlab/rulings/openlog_pack_v1_2_1.md'
That is the file this draft becomes when the flow guard files it. If the flow guard's message names another number, use that number.
Keep every what and value as they are. Then run testlab/k check at B6.
tester: nothing.
No locked test is reopened by this ruling.


## Lab owner ruling 3 (2026-12-09T20:49:58Z; testlab/rulings/openlog_pack_v1_2_3.md)
By the night lab owner (labowner), 9 Dec 2026 20:49Z UTC. Source: the owner 8 Dec 2026 06:50Z: the lab owner defines, the abilities implement. Also the owner 8 Dec 2026
11:11:35Z: only money and live trading go to him. Packing a log spends no
money and touches no live trading.

Newest ruling of this tool read: ruling 2 (testlab/rulings/openlog_pack_v1_2_2.md), and ruling 1. This draft keeps both, in
particular decision 1 (any other column set fails the hour) and its "why": setting aside a readable wrong-column file would
hide a changed guard.

## The question
V1 block (keeper case 20261209T204747Z_keeper_ec2c83): "V1: FAIL on real days (real_second: score 0.5556 below the stamped
line 1.0)". receipts/REAL_SECOND.parquet: hour 20261207T17 passes all 14 checks. Hour 20261207T14 fails: hour_whole n_tool 1100
(the judge's own recount, separate code, classes 1100 of the hour's 16094 files as "bad": not 11 old columns, not 13, not
jsonl, not unreadable), tool_exit_0 1 (the tool also failed the hour), nothing packed, no tar, log_left_of_hour 16094 (no
original removed). The first half (T12, T13) passes every check. So the tool and the judge agree: T14 holds files of a third
kind. ASK.md "Accepted when" expects Tidy's run to pack T14; ASK.md Job point 1 says "Any other column set still fails the
hour" (Example 4, decision 1). Which one rules hour T14?

## Decision
Job point 1 rules. T14 is, on real bytes, the ask's Example 4: the tool must fail it as V1_1 does (nothing packed, the reason
in the ledger, every original left in place), and that is a pass for this tool. The acceptance line "packs ... T14" was
written from Tidy's log line 4, which names only the first failing file of the hour (an 11-column one); it never saw the 1100
others. T12, T13 and T17 must still pack, as now.
Source: the requester's own words, ASK.md Job point 1 last sentence and Example 4; ruling 1 and 2 decision 1.
Why the other readings are worse:
- Keeping "T14 must pack" would ask the tool to break decision 1 (pack or hide files of an unknown column set), which ruling 1
  refused because it hides a changed guard.
- Widening the tool to the third column set now would be a new request with no requester's words saying what that set is; it
  is a next edition (Tidy asks for it once the set is named), not a V1 fix.
- Voiding V1 or dropping T14 from the half would hide a real hour the ask names; judging it as a must-refuse hour keeps it.

## What to do
tester: in judge/recount_real.py, for hour 20261207T14 only (the second half's hours stay T14 and T17), judge it as a
must-refuse hour:
  - print to stderr, for the "bad" files, each distinct column list (sorted) with its file count and one file name;
  - the hour passes only if every "bad" file is a readable .parquet whose column set is neither the 13 guard columns nor the
    11 old ones (pq.ParquetFile opens it and pf.read() succeeds), and n_bad > 0; a bad file that fails to read, or a bad .jsonl,
    keeps the FAIL;
  - checks for T14: tool_exit_nonzero (tool exit is not 0); ledger_failed_row (one ledger row for the hour, not PACKED, its
    reason names a file the recount classed "bad"); no_pack (no pack file for the hour); no_tar (no tar for the hour);
    log_left_of_hour (every original of the hour still in the scratch log, n_tool equals the recount's file count). Drop
    pack_rows, pack_src_*, pack_columns_as_stored, old_rows_guard_null, tar_listing, tar_member_sha for T14 only.
  - Every other check of T12, T13, T17 stays as it is. Write the judge source line: "openlog_pack_v1_2 ruling <the number this
    draft is filed as> (T14 is Example 4 on real bytes)".
  Then testlab/k check once at V1. If the column lists printed show that the bad files are not another column set, the FAIL
  stands: write it in your note and do nothing more.
builder: nothing. No src change: the tool already fails T14 as Job point 1 asks.
No locked test is reopened by this ruling (the judge is not a locked test; test_real_hour_edge_tidy_hours_12_13_14 passed).

(This ruling answers the block: V1: FAIL on real days (real_second: score 0.5556 below the stamped line 1.0). A FAIL stays a FAIL; the owner reads it.)
