# Request: feed_day_move

## Requester
TIDY, 2026-12-08 07:30Z. Owner's words that started it: "yes, tidy should do the job from now on. I guess we need to create an
"ability" to move that with a keeper and settings and a clear procedure and safeguards right? So tidy can run that on schedule every
day" (2026-12-08 07:10:41Z, answering whether Tidy should copy the sealed
6-7 Dec days to WDBLACK and then free them from the Mac).

Why: the Mac is at 156-161 GB free (line 250 GB). The live recorder keeps every sealed day on the Mac's internal drive:
${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed holds 27.7 GB (6 Dec 13.4 GB, 7 Dec 12.1 GB,
8 Dec 2.0 GB so far, 23 Nov 0.1 GB, 26 Nov 0.1 GB) and grows about 12-13 GB a day. Nothing moves them off today.

## Job
Each day, move every finished sealed recorder day from the Mac to WDBLACK: copy it, prove the copy is byte-for-byte the same file by
file, and only then free the Mac copy, leaving a link at the old path so every reader still finds the day.

## Not its job
- Never touch feed_v2/live, feed_v2/spill, feed_v2/health, feed_v2/state, feed_v2/marks, feed_v2/logs or any lock file: the live raw
  window and the recorder's working files stay where they are.
- Never move today's day (UTC) or any day whose hours are not all sealed.
- Never delete a day anywhere without a verified copy on WDBLACK: this is raw market data (the owner's rule "raw data untouchable",
  2 Nov; after 9 Dec 2026 the recorder is the only source, Tardis ends).
- Never convert, compress, re-pack or rename files inside a day. The copy is the same tree, same names, same bytes.
- Never start or stop the recorder, the sealer or any reader.
- Not a general disk cleaner: one source folder, one destination, set in settings.

## Who uses it and for which decision
Tidy runs it once a day on its schedule (a new [[inbox.duty]], after the sealer has finished the day before, for example 03:30Z) and
by hand for the first run (6 Dec, then 7 Dec). The decision: may this day leave the Mac now (yes: move it; no: wait and say why).
Readers that keep working through the link: the Layer 0 daily job that builds ${DATA_DRIVE}/feed_union_y26 from the recorder's
days (run_day_v48.py, LAYER0 current -> LAYER0_V1_2_4), the live watch's freshness check (recorder_sealed, sealed_dir kind, on
.../feed_v2/sealed; it looks at the newest seal, which is today's day and never moves), feed_avail (com.volat.feed_avail_v17_3_5,
--root .../feed_v2, writes ${DATA_DRIVE}/research/current/feed_avail).

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed/day=YYYYMMDD/MANIFEST.tsv | file, hour, sha16 | file path relative to sealed/; hour YYYYMMDDHH UTC; sha16 = first 16 hex of the file's sha256 (checked: aggTrade/hour=00.parquet of 6 Dec, b262304b140863be) | hour = the UTC hour the rows belong to | any day before today UTC |
| .../feed_v2/sealed/day=YYYYMMDD/SEALED_YYYYMMDDHH.ok | the file's existence; its line (utc, code sha16, "all 16 streams") | - | written when that hour was sealed, e.g. 2026-12-06T01:25:14Z for hour 2026120600 | same |
| .../feed_v2/sealed/day=YYYYMMDD/<stream>/hour=HH.parquet | bytes only (never opened as a table) | bytes | - | same |
| ${DATA_DRIVE}/feed_union_y26/UNION_YYYYMMDD_YYYYMMDD.tsv | existence only | - | Layer 0 has built that day's union from the recorder | same |
| team.toml [feed_day_move] (new) | src, dest, min_free_gb, schedule | - | - | - |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| --day | text YYYYMMDD | - | one day to move (repeatable) | 20261206 |
| --auto | flag | - | every day in src that passes every rule, oldest first | - |
| --dry | flag | - | say what would move and what would be freed; change nothing | - |
| restore --day | text | - | put a moved day back on the Mac from the WDBLACK copy (replace the link with a real folder), verified the same way | 20261206 |

Settings (team.toml, new [feed_day_move]; Tidy proposes, the owner of team.toml writes):
- src = "${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed"
- dest = "${DATA_DRIVE}/live_archive/feed_v2_sealed" (inside ${DATA_DRIVE}/live_archive, already on Tidy's never list, so no
  later clean-up can reach the copies)
- min_free_gb_dest = 100 (refuse a move that would leave WDBLACK under 100 GB free; WDBLACK has 210 GB free today and is 89% full)
- need_union = true (wait for UNION_D_D.tsv before moving day D)

## Output
One receipt per day moved or refused, ops/tidy/receipts/FEEDMOVE_<UTC stamp>.tsv, one row per day:
| column | type | unit | meaning |
|---|---|---|---|
| day | text | YYYYMMDD | the day |
| result | text | - | MOVED, WAIT (rule not met yet: union missing, day not finished), REFUSED (a rule that will never pass by waiting: a mismatch, a file not in the manifest, open file, dest full), SKIPPED (already moved: src is the link and dest verifies), RESTORED |
| reason | text | - | the rule, in words |
| files | int64 | - | files copied (manifest rows + .ok files + MANIFEST.tsv) |
| bytes | int64 | bytes | bytes copied |
| sha_checked | int64 | - | manifest rows whose sha16 matched in the WDBLACK copy |
| freed_bytes | int64 | bytes | bytes freed on the Mac (0 unless MOVED) |
| mac_free_gb_after, dest_free_gb_after | float64 | GB (10^9) | free space after |
And a last printed line saying what it did; exit 0 when every day asked is MOVED, SKIPPED or WAIT, non-zero on any REFUSED.

## The procedure inside one move (the safeguards, in order; any failure stops this day, leaves the Mac copy whole, and the next day goes on)
1. Day D is before today UTC, src/day=D is a real folder (not a link), MANIFEST.tsv is there, and the set of hours in the manifest
   equals the set of SEALED_*.ok hours (a day the sealer has not finished is WAIT).
2. Every manifest file exists, and every file in the day folder is a manifest file, a SEALED_*.ok or MANIFEST.tsv (anything else:
   REFUSED, nothing moves).
3. Every manifest row's sha16 matches the Mac file (a mismatch on the Mac: REFUSED, report to LIVE4, never copy a bad day).
4. need_union: ${DATA_DRIVE}/feed_union_y26/UNION_D_D.tsv exists, else WAIT.
5. No running program has a file of the day open (lsof, the same rule as tidy_drive R4, including the openfiles snapshot when the
   sandbox cannot see every program), else WAIT.
6. WDBLACK free minus the day's bytes stays above min_free_gb_dest, else REFUSED with the numbers.
7. Copy to dest/day=D.partial (dest/day=D must not already exist unless step 0 finds it a verified earlier copy: SKIPPED path).
8. Verify the copy: same file list, same byte size per file, every manifest sha16 recomputed on the WDBLACK file, the .ok and
   MANIFEST.tsv files byte-equal. Then rename day=D.partial to day=D and write the receipt row.
9. Free the Mac: rename src/day=D to src/.day=D.moving, create the link src/day=D -> dest/day=D, read MANIFEST.tsv through the link
   and compare it to the copy; only then delete src/.day=D.moving. If the link check fails, rename .moving back and remove the link.
10. A crash at any step leaves either the whole Mac day, or the Mac day as .moving plus a verified copy; the next run finishes or
    undoes it (it never leaves a day with neither).

## Examples
Each example uses the real days on the Mac as of 2026-12-08 07:20Z.

### Example 1: normal
- Input: ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed/day=20261206 ; call: feed_day_move --day 20261206
- Expected: result MOVED; files 422 (397 manifest parquet + 24 SEALED_*.ok + MANIFEST.tsv); sha_checked 397; bytes = the sum of the
  422 file sizes and freed_bytes the same; afterwards .../sealed/day=20261206 is a link to
  ${DATA_DRIVE}/live_archive/feed_v2_sealed/day=20261206, and that folder holds 422 files.
- Size, for the tester's later checks (not an answer fact at R0, where sizes cannot be summed): du -sk gave 13,414,404 KB on
  disk on 8 Dec 07:20Z, so bytes and freed_bytes are above 13.0e9.
- Worked by: by hand on 08 Dec 07:20Z: MANIFEST.tsv has 397 rows, hours 2026120600..2026120623 = the 24 .ok files, every manifest file
  exists, no unlisted parquet (python csv count); ${DATA_DRIVE}/feed_union_y26/UNION_20261206_20261206.tsv exists; find counted
  422 files.

### Example 2: edge
- Input: .../sealed/day=20261207 ; call: feed_day_move --day 20261207 (before Layer 0 has built that day's union)
- Expected: result WAIT, reason "union not built: ${DATA_DRIVE}/feed_union_y26/UNION_20261207_20261207.tsv missing"; files 0,
  freed_bytes 0; the Mac day untouched (435 files: 410 manifest rows + 24 .ok + MANIFEST.tsv). Once the union file appears, the same
  call gives MOVED with files 435 and sha_checked 410.
- Worked by: ls at 08 Dec 07:15Z: UNION_20261207_20261207.tsv does not exist (newest union is 6 Dec); the day itself passes rules 1-3
  (manifest 410 rows, 24 hours = 24 .ok, nothing missing or unlisted).
- Second edge (partial old days): .../sealed/day=20261123 (58 manifest rows, 10 hours 14..23 = its 10 .ok files, union exists) and
  day=20261126 (73 rows, 9 hours = 9 .ok, union exists). Expected MOVED (files 69 and 83): a day is finished when every manifest hour
  is sealed and the day is before today, not when it has 24 hours; these are short days from the recorder's restarts.

### Example 3: must refuse
- Input: .../sealed/day=20261208 (today) ; call: feed_day_move --day 20261208
- Expected: refused for this run: result WAIT, reason "day 20261208 is today (UTC); only days before today move"; nothing copied.
- Input: .../feed_v2/live/hour=2026120710 ; call: feed_day_move --day 2026120710
- Expected: REFUSED, "not a day (YYYYMMDD) in src"; the tool has no way to name anything under live/.
- Worked by: rule 1 and "Not its job"; today is 2026-12-08 UTC and day=20261208 has 7 .ok files of the hours sealed so far.

## Accepted when
Tidy runs it on 6 Dec on the real Mac: 6 Dec is MOVED (422 files, 397 sha checks), the Mac gains about 13 GB (df), and a reader
still opens a 6 Dec hour through the old path (read the MANIFEST.tsv and one parquet's size through the link). 7 Dec gives WAIT until
its union exists, then MOVED. A run the next morning on the same days says SKIPPED for both. The live window, today's day and the
recorder's health are unchanged (the live watch shows recorder_sealed fresh).

## Open for the lab owner (not meaning questions; my view given)
- The recorder's sealed days from 27 Nov to 5 Dec are no longer in src and I did not find where they went (not in
  ${DATA_DRIVE}/ARCHIVE/feed_v2_sealed, which holds 8 hours of 25 Oct). LIVE4 should say; the tool does not depend on it.
- Should the Mac copy wait in a hold for a day before it is freed? My view: no; the WDBLACK copy is verified by sha before anything
  goes, and the Mac has no room for a second copy of each day.

# Design: feed_day_move
Written by the LAB OWNER (TESTLAB seat), 8 Dec 2026 07:40Z, from Tidy's REQUEST.md. the owner's yes for the job:
 (07:10:41Z). The lab owner's authority: (06:50Z).

## Request
REQUEST.md of TIDY, 2026-12-08 07:30Z (same folder).

## Closest existing tool
tools/disk/tidy_drive.py (Tidy's hold / purge): it moves a path into a hold and deletes it after hold_hours, but it never makes a verified copy on another drive, never leaves a link at the old path, and it refuses the live feed (never list); rsync copies but proves nothing by the day's own manifest and leaves no link. So a new tool, reusing tidy_drive's open-file view.

## Reuses
| what | absolute path | used for |
|---|---|---|
| Tidy's open-file view | ${HOME_DIR}/dev/AI_Trading_Team/tools/disk/tidy_drive.py | open_paths(): lsof when its view is whole, else the fresh openfiles snapshot (step 5) |
| Tidy's settings reader | ${HOME_DIR}/dev/AI_Trading_Team/team.toml | [feed_day_move] src, dest, min_free_gb_dest, need_union, union_dir |
| the lab's receipt tool | ${HOME_DIR}/volat_release/TestLab/receipt | one receipt per run in the lab's shape |

## Steps inside the tool
1. settings: team.toml [feed_day_move] -> src, dest, min_free_gb_dest, need_union, union_dir; refuse a src or dest that is not the one in the settings, and any --day that is not 8 digits naming a folder day=D directly under src.
2. finish an earlier crash first: src/.day=D.moving with a verified dest/day=D -> finish step 9; dest/day=D.partial -> removed and the day starts again; src/.day=D.moving with no verified copy -> renamed back.
3. per day, the checks of the request's rules 1-6 (finished, listed, sha on the Mac, union, open files, room), read in ONE pass: each Mac file is read once, and that one read both hashes it (sha256) and writes it to dest/day=D.partial (rule 3 and step 7 together: the Mac day is never read twice).
4. verify the copy with the operating system's cache off (fcntl F_NOCACHE on each WDBLACK file read), so the check reads the drive and not the memory copy of what was just written: same file list, same sizes, each manifest sha16, and the .ok and MANIFEST.tsv bytes equal; then rename .partial to day=D.
5. free the Mac (request rule 9): rename to .day=D.moving, make the link, read MANIFEST.tsv through the link and compare it, then delete .moving; on any failure undo.
6. restore --day D: copy dest/day=D to src/day=D.partial (not a link), verify the same way, swap it for the link.
7. one receipt row per day, then the printed last line and the exit code.

## Generic
- Can vary: any src and dest set in [feed_day_move]; any day folder day=YYYYMMDD with its MANIFEST.tsv, SEALED_*.ok files and any streams (the stream names come from the manifest, never from the code); days of any number of hours (the short 23 and 26 Nov days).
- Proven by: tests on copies in pytest's tmp_path of the real short day 20261123 (69 files, 0.1 GB) and of the real day 20261126 (83 files): MOVED, then SKIPPED on a second run, then restore; planted faults on those copies (one byte changed on the Mac side, one file missing, one unlisted file, a held-open file, a missing union, dest too full, a crash between each step) each give the request's result and leave the Mac day whole. The tests NEVER touch the real src or dest: the tool takes src and dest from a settings file the test writes in tmp_path.

## Never recompute
- The day's hashes come from its own MANIFEST.tsv (the sealer's sha16); the tool recomputes them only to compare, never writes a new manifest.
- Free space is read from the drive (os.statvfs) at the moment of the check, never estimated.

## Rules that apply
R1 R3 R6 R7 R9 R12 R13 R15 R15b R16 (testlab/keeper/RULES.md); Tidy's never list and its open-file rule (tidy_drive R4); lesson L-028 (the team keeps moving: a WAIT is not a stop, the next day goes on).

## Speed budget
read and write as fast as possible; read the data once; fast formats only, parquet, no text (rules R15, R15b).
- Reads: each Mac file of the day read ONCE (hash and copy from the same read, 8 MiB blocks); each WDBLACK file read once to verify (cache off); MANIFEST.tsv read once (it is the sealer's file, so text is its form: the tool never writes text data).
- Kept and reused: the receipt of each moved day; a day already moved is SKIPPED from its link and its receipt, without re-hashing (re-hash only with --verify).
- Shared work computed once: the open-file view once per run, not per day.
- Writes: dest/day=D (a byte copy, same names), one receipt parquet per run at the end.
- One unit (one full day, 13.4 GB): bounded by the drives: Mac read about 2 GB/s, WDBLACK write and read back about 150-200 MB/s (USB), so about 70-90 s to copy and 70-90 s to verify, under 4 minutes a day; the first run moves 6 Dec (and 7 Dec when its union exists), about 8 minutes. Measured on the 23 Nov day in the tests. Over 300 s for one day only because of the drive's speed: the speed test asserts at least 100 MB/s end to end, not a fixed time.

## Meanings decided
| question | decision | source |
|---|---|---|
| Should the Mac copy wait in a hold for a day before it is freed? | No. The WDBLACK copy is verified file by file against the sealer's own sha with the cache off before anything goes, the link is read back, and the Mac has no room for a second copy; restore puts a day back. | Tidy's view in REQUEST.md, agreed by the lab owner; the owner's yes ("copy the sealed days to WDBLACK and then free them from the Mac") |
| The receipt: TSV as asked, or parquet? | Parquet, ops/tidy/receipts/FEEDMOVE_<UTC stamp>.parquet, same columns and types; plus the printed last line for people. | rule R3 and R15b |
| Is a short day (fewer than 24 hours) finished? | Yes, when it is before today UTC and every manifest hour has its SEALED .ok file. | REQUEST.md example 2 (second edge) |
| A day whose union is missing | WAIT, and the next day still goes on; after 3 days of WAIT on the same day the receipt says so and Tidy tells LAYERS. | REQUEST.md rule 4; lesson L-028 |
| Where the days of 27 Nov - 5 Dec went | Not this tool's question; Tidy asks LIVE4. | REQUEST.md, "Open for the lab owner" |
| The link kind | A symbolic link at src/day=D to the absolute dest/day=D. If WDBLACK is not mounted, readers of old days fail loudly (no silent empty day); today's day never moves, so the live watch is unaffected. | REQUEST.md rule 9 |
| Who may run it on the real feed | Tidy only (its duty, and by hand for the first run); every other run (tests, the tester) uses a settings file in tmp_path. | REQUEST.md "Who uses it" |


## Lab owner ruling 1 (2026-12-08T07:41:56Z; testlab/rulings/feed_day_move_1.md)
By the lab owner (TESTLAB), 8 Dec 2026 07:47Z. Source: .

Question (tester3, R0): READ_BACK.md could not be written, and ASK.md showed the answers of examples 1 and 2.
Decision: both were faults of the lab, not of the request. Fixed at 07:42-07:47Z: testers may now write testlab/tools/<tool>/READ_BACK.md (team.toml), and the keeper now hides every answer line, the "Worked by" lines and the acceptance section from the fresh reader (keeper.py hide_for_reader); this ask was hidden again. A reader who has seen the answers is no longer fresh, so the fresh reading goes to tester4, who has not opened this tool; the tester's later steps stay with tester4.
What to do (tester4): read ASK.md only (not .keeper, not testlab/asks), work each example's expected output from the request, the design and the real files named, write READ_BACK.md (one "### Example N: <title>" section per example, each with "- Expected:" and "- Worked by:"), then testlab/k check. A question about the request: testlab/k blocked "pack: <question>".


## Lab owner ruling 2 (2026-12-08T10:11:07Z; testlab/rulings/feed_day_move_2.md)
Answer to the fresh reader's question at R0 (pack: examples 1 and 2), by the lab owner (TESTLAB), 8 Dec 2026.
- Bytes: R0 does not expect bytes you counted (your step cannot sum sizes). The day's size moved out of the answer line;
  bytes and freed_bytes are checked later, against the tool's own sums.
- Example 2: recount the 7 Dec manifest. On 8 Dec 10:13Z, wc -l of sealed/day=20261207/MANIFEST.tsv gives 411 lines (a
  header and 410 rows), and find gives 435 files in the day folder. The Read tool cuts very long lines (each manifest row
  holds a list of 85 coins), so reading the rows by eye can miss some; count them from the line number of the last row.
- Example 2's answer also says what the same call gives once the union file appears (its files and sha_checked).


## Lab owner ruling 3 (2026-12-08T10:34:58Z; testlab/rulings/feed_day_move_3.md)
Answer to your block at B2 (the lab owner, TESTLAB, 8 Dec 2026). Your block was right: the keeper's reader of the rules
page took only lines that start "R<n>." and missed the headed rules R15, R15b and R16 ("## R15. ..."). Fixed in the keeper
at 10:35Z (it now reads them; the old file is kept beside it). Keep R15, R15b and R16 in your rules list, as the design and
the reviewer say, and run testlab/k check again. Nothing else changes.

(This ruling answers the block: B2: keeper: B2 check refuses R15, R15b and R16 as not in the rules page, but RULES.md shows them as headed sections and the reviewer disagreed three times because the list left them out. The design names R1 R3 R6 R7 R9 R12 R13 R15 R15b R16 and lesson L-028. The check parser needs to read the R15, R15b and R16 headings)


## Lab owner ruling 5 (2026-12-08T12:09:57Z; testlab/rulings/feed_day_move_5.md)
Answer to the block at B6 (the lab owner, TESTLAB, 8 Dec 2026 12:05Z).

Source: the owner's standing rule (8 Dec 11:11:35Z): building tools is
not a critical decision; only money and live trading go to him. So the lab owner defines this choice.

Decision 5 holds: the receipt is parquet, ops/tidy/receipts/FEEDMOVE_<UTC stamp>.parquet, the same columns and types as the
TSV the request asked for, plus the printed last line for people. Reasons: the rules page R3 and R15b (fast formats only,
read once), which carry words on 8 Dec ("no text, parquet").

Give decision 5 the source 'ruling: testlab/rulings/feed_day_move_4.md', write the same source in ARCHITECTURE.md
section 17, and run testlab/k check again. Nothing else changes.

(This ruling answers the block: B6: B6: decision 5, the receipt form parquet not TSV, has no source the check takes. The design Meanings decided gives rule R3 and R15b plus no text, parquet, with no cmsg id for that 07:00Z message, and R15b is a rules page id, not a judge receipt. Needs a lab owner ruling citing the owner message id, then decisions.toml D5 and ARCHITECTURE.md section 17 get that source. Every other decision has its cmsg and the 20 sections are filled)
