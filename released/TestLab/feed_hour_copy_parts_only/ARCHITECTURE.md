# ARCHITECTURE: feed_hour_copy_parts_only V1.0 (builder4, 2026-12-13; status: BUILT and tested, not yet placed in DSK/scripts)

Sources, by their short names below: "ASK" is ASK.md (the request, then the design); "ruling 1" is testlab/rulings/feed_hour_copy_parts_only_1.md; "the program" is copy_feed_v2_day_v1.py as it ran before this edition; "line N" is a line of that old program, unless "new line N" is written, which is a line of src/copy_feed_v2_day_v1.py. DSK/scripts is ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/DSK/scripts.

## 1. Identity
| field | value |
|---|---|
| tool | feed_hour_copy_parts_only; its one file is copy_feed_v2_day_v1.py |
| version | V1.0, an edition of the program (sha256 starts 69afb2b7f47f3c3d, ASK, Reuses) |
| area | TestLab |
| owner seat | TESTLAB (built by builder4, tested by tester3) |
| reviewers | the keeper's independent reviewer at each step |
| status | built at B7, every level run at T3; the file in use in DSK/scripts is still the old one until the TESTLAB seat places this one |
| asked by | the lab owner (TESTLAB seat), 2026-12-13T07:36Z, message 20261213T073626Z_testlab_4d4363 (ASK, Requester) |
| related | started by feed_v2_cycle_v1.py; imported by it, by purge_feed_v2_hours_v1.py and by purge_feed_v2_sealed_v1.py, all in DSK/scripts. It calls no other tool |

## 2. Purpose and scope
### 2.1 The question it answers
Is there a copy of this closed recorder hour on the archive disk, equal byte for byte to the live files? The edition makes that copy without the sealed files of the hour, which the archive already keeps in the sealed-hour tar and then in the sealed-day tar.
### 2.2 What it does NOT do
- The other three copies (--hour with --sealed-only, --day, --day with --sealed-day) take the same members as today, and --verdict works as today.
- It deletes nothing and writes nothing over. Live hours are removed by purge_feed_v2_hours_v1.py, sealed days by purge_feed_v2_sealed_v1.py.
- It does not pack (feed_v2_pack_b_v1.py), and it does not change the hourly cycle or the shape of the parts.
- It does not put itself in DSK/scripts: the TESTLAB seat does (ruling 1 point 6).
### 2.3 Users and how they use it
| user | how (runner job, page, chain, live service) | what they read |
|---|---|---|
| feed_v2_cycle_v1.py | imports it; calls names() and copy() for each closed hour and each sealed day that is due | the number copy() returns (0 is good); the printed lines go to the job's log |
| purge_feed_v2_hours_v1.py | imports it; calls names(), verdict() and sha_file() before it removes a live hour | the verdict and the receipt's lines |
| purge_feed_v2_sealed_v1.py | imports it, for the sealed tars; their names and receipts do not change (ASK, Who reads the hour tars) | the sealed tars' receipts |
| a person of TESTLAB or DSK | the command of 7.1 | the printed line, the exit code |
### 2.4 Done means
- On one real closed hour whose old tar is on SEAGATE8, the new receipt has exactly the old receipt's lines that begin with live/ (name, bytes, sha256), and every line missing begins with sealed/ (ASK, Accepted when 1). A test_real_ test shows it.
- On the same planted folder, the other three copies have the same members as the old program gives.
- After the swap, the first cycle writes a GOOD hour tar, and the purge later removes that hour by its normal rule (ASK, Accepted when 2). The TESTLAB seat reads this, not the tests.

## 3. Requirements
### 3.1 Functional (numbered; each one tested, section 12)
"old test N" is test_N of tests/test_copy_feed_v2_day_v1.py, the 20 tests of the old program. Names that begin with test_extra_ are in tests/test_extra_lines.py, the others in tests/test_hour_parts_only.py.
| id | the tool must | test |
|---|---|---|
| F1 | --hour H: the tar holds every file of live/hour=H and nothing else; GOOD, exit 0 | old test 12, changed: two members, "GOOD 2 EQUAL" twice; test_known_example_1_two_members_and_the_exact_words; test_property_members_are_the_live_files_of_the_hour |
| F2 | --hour H: the members are the same with and without a sealed file for that hour | test_known_same_members_with_and_without_a_sealed_file |
| F3 | --hour H: the folder is there but holds no file: "REFUSED NO HOURS", exit 3, nothing written, also when the hour has a sealed file | test_planted_hour_without_a_live_file_is_refused; test_planted_empty_hour_stands_between_open_and_exists |
| F4 | --hour H: no folder: "REFUSED NO HOURS", exit 3; hour still open: "REFUSED OPEN", exit 3 | old tests 14 and 13; test_planted_example_3_open_hour_writes_nothing; test_planted_open_hour_by_the_utc_clock |
| F5 | --hour H --sealed-only: the hour's parquet files, MANIFEST.tsv and SEALED_H.ok, as today; refused without the .ok file | old tests 18, 19 and 20; test_recount_other_copies_equal_the_old_program |
| F6 | --day D: as today, sealed files included; refused when open or without hours | old tests 1 to 5; test_recount_other_copies_equal_the_old_program |
| F7 | --day D --sealed-day: as today | test_recount_other_copies_equal_the_old_program; test_extra_sealed_day_needs_60_quiet_minutes |
| F8 | --verdict: a tar is held against its own receipt; an old hour tar of three members stays "GOOD 3 EQUAL"; a damaged tar is BAD | old test 7; test_known_verdict_on_a_hand_made_old_tar_of_three_members; test_planted_damage_in_an_old_tar_is_bad |
| F9 | never write over a tar or a receipt that is there: "REFUSED EXISTS", exit 4 | old test 6; test_planted_tar_or_receipt_there_is_never_written_over |
| F10 | a member or a source that differs when read again: "BAD", exit 5, no tar under its final name | old tests 10 and 11; test_planted_live_file_that_grows_while_copied_is_bad |
| F11 | less room than the bytes x 1.1: "REFUSED NO ROOM", exit 6, nothing written | old test 17; test_known_room_is_asked_for_the_live_bytes_only |
| F12 | leave the source as it was, and no .tmp file after a good copy | old tests 8 and 9 |
| F13 | copy a real closed hour of the recorder, equal to the live lines of its old receipt | test_real_closed_hour_equals_the_live_lines_of_its_old_receipt |
### 3.2 Non-functional (each with a number and how it is measured)
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | the hour copy opens no file under sealed/, so it reads, writes and reads back about a tenth less per hour than today (ASK, Speed budget). No bar of seconds on a real hour, because its size changes threefold (ruling 1); the keeper's limit for the real tests is 900 s | test_speed_hour_copy_opens_nothing_under_sealed on planted files; the real test's seconds are in 12.5 |
| N2 | memory peak | one block of 1 MB at a time for each file read (CHUNK, line 26); the snapshots are held whole and are small (the manifest of a day, the state file). The peak was not measured | by design, unchanged |
| N3 | disk written per run | the hour's live bytes, plus the tar's headers and a small receipt. Sealed share left out: 11 % on 13 Dec 01Z (about 368 of 3,423 MB), 14 % on 5 Dec 12Z (about 1,212 of 8,773 MB) (ASK, Saving) | the bytes on the program's own printed line; not measured on a real hour, see 12.5 |
| N4 | cores | 1, as now | by design |
| N5 | same output every time | the members, sizes and hashes are equal on a second copy to another folder; the receipt's first line differs by its time of writing | F2; the comparison with the old program |
| N6 | availability (live services only) | N/A: no service, it runs inside the hourly cycle | N/A |
| N7 | same words and codes as today | no new printed word, no new exit code, no new argument | F3 to F11 |
### 3.3 Constraints
- The Mac mini. The recorder writes on the Mac's disk, the archive is SEAGATE8 (354 GB free on 13 Dec, ASK).
- The program runs with the Python of DSK's job, with nothing but the standard library. Which Python version that is was not looked up, so the new lines use only plain syntax that the program already uses.
- Closed hours only. The cycle waits until no file of the hour has changed for 10 minutes (its function quiet); the program itself checks only that the hour is over.
### 3.4 Owner laws that apply (quote each with its date)
- "the lab owner defines, the abilities implement" (the owner, 8 Dec 2026 06:50Z, as ruling 1 cites it).
- Clean up after yourself (the owner, 7 Dec 2026, AGENTS.md): tests write only in pytest's tmp_path, and the real test deletes its tar, also when it fails.
- Lab rules that hold: R1 R6 R7 R8 R9 R10 R12 R13 R14 R16 (step B2). R7 holds for every line, R13 and R16 for every new line.
- Lab rules that do not apply, by ruling 1 point 2: R3, R4, R5, R11, R15 (read once) and R15b.
- R12 (no data from 1 June 2026 on): the files are copied as bytes. No row, price or coin is opened (ruling 1 point 5).

## 4. Context
```
 recorder: feed_v2/live/hour=H  --->  [ copy_feed_v2_day_v1.py ]  --->  feed_v2_hour=H.tar + its receipt  --->  purge of live hours, packing
 (feed_v2/sealed: only for the       ^
  three copies that do not change)   |  names(), copy(), verdict(), sha_file()
                                     +--- feed_v2_cycle_v1.py, the two purges
```
| neighbour | direction | what passes | contract (file, schema, sha16) | owner seat |
|---|---|---|---|---|
| the recorder's folder feed_v2 | in | files, as bytes | answers.toml, input | the recorder; not looked up which seat |
| feed_v2_cycle_v1.py | in, calls | copy(src, dst, day, now_hour, hour, sealed_only, sealed_day) by position, and names(dst, day, hour, sealed_only, sealed_day) | the order of the arguments and the returned number stay as they are | DSK |
| purge_feed_v2_hours_v1.py | out | the hour tar, its receipt; verdict() returns 0 for GOOD | it removes an hour only when both its tars are GOOD and every live file is in the hour receipt with equal bytes and sha256 (its function judge) | DSK |
| purge_feed_v2_sealed_v1.py | out | the sealed tars, unchanged | ASK, Who reads the hour tars | DSK |
| feed_v2_pack_b_v1.py | out | the hour tar, packed whole | the same table | DSK |
| FEED_AVAIL_FROM_ARCHIVE_V1_0 | out | the .arrow and .fsync.tsv members, by name | the same table | TESTLAB |

## 5. Data (research-tool-design 0c)
### 5.1 Inputs (every one; data is never copied into the home, H8)
| input | setting key | path (relative to its root) | format, edition | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| the live files of hour H | --src | live/hour=YYYYMMDDHH/ , every file directly in it (today STREAM.r(k).arrow and STREAM.r(k).fsync.tsv, ASK) | any: read as bytes | about 3 to 9 GB an hour with the sealed share still in (ASK, Saving) | the hour is over, the folder is there and holds a file | none: it is the recorder's own record |
| the sealed files (not for the hour copy) | --src | sealed/day=YYYYMMDD/ | any: read as bytes | 9.0 GB on 12 Dec, 20.1 GB on 5 Dec (ASK) | as today | the sealer |
| health, marks, state (only --day) | --src | health/, marks/, state/last_ids.json | text, as bytes | small | taken when there, as today | none |
| a tar and its receipt (only --verdict) | --dst | the names of 5.2 | tar, tsv | as written | both must be there, else BAD | none |
### 5.2 Outputs
| output | where (OUT, never inside the home or volat_release) | format | fields (DATA_DICTIONARY.tsv) | who reads it |
|---|---|---|---|---|
| feed_v2_hour=H.tar | --dst | tar (PAX), not packed | one member a file, named live/hour=H/FILE | the live-hour purge, the packing, FEED_AVAIL_FROM_ARCHIVE |
| feed_v2_hour=H.tar.sha256.tsv | --dst | tsv, as today (ruling 1 point 2) | a first line that begins with #; then name, bytes, sha256 for each member; last "# tar_sha256" and the tar's own sha256 | verdict(), the live-hour purge |
| feed_v2_sealed_hour=H.tar, feed_v2_D.tar, feed_v2_sealed_day=D.tar and their receipts | --dst | as today | as today | as today |
### 5.3 Time
Hours and days are UTC and are taken from the folder name, never from the rows (ASK, Never recompute). An hour is closed when --now-hour is a later hour; --now-hour is the UTC clock when it is not given. The tool tells nothing about the market, so there is no lookahead to prevent.
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| --hour, the live folder is missing | REFUSED NO HOURS, exit 3 | an empty tar |
| --hour, the live folder is there and holds no file | REFUSED NO HOURS, exit 3, the same text (ruling 1 point 1) | "GOOD 0 EQUAL" |
| --hour, no sealed file for the hour | nothing is said: it is not looked at | a refusal |
| a .tmp file of an earlier BAD copy in --dst | nothing is said, as today | removed or written over |

## 6. Design
### 6.1 Layers (calls go down only; each layer one job)
One file, its functions as today. Only the two marked rows change.
| layer | holds | input | output | contract (each a test, section 12.3) |
|---|---|---|---|---|
| L1 settings | main(): the arguments | argv | src, dst, day or hour, switches | no machine path in the code; unchanged |
| L2 readers | members(): which files a copy takes. CHANGED: for an hour without --sealed-only it no longer walks the sealed folder | src, day, hour, switches | (hours, member names) | F1, F2; F5 to F7 equal to the old program |
| L2 readers | names(), is_snap(), sha_file(), sha_stream(), readback() | paths | names, hashes, the list of differences | unchanged |
| L3 compute (if any) | none: hashes and sizes only | - | - | N/A: it computes no quantity |
| L4 writers / builders | copy(): checks, tar, read back, receipt. CHANGED: an hour without a single member is refused like a missing hour | the members | the tar and its receipt, the number it returns | F3, F9 to F12 |
| L4 writers / builders | verdict(): a tar against its own receipt | dst, names | GOOD or BAD | unchanged (ruling 1 point 3) |
| L5 entry | main() called by the command | argv | the exit code | unchanged |
### 6.2 Components
```
 main() --+--> copy() --> members()        which files
          |       |-----> names()          tar and receipt names
          |       |-----> sha_file()       each source, before and after
          |       \-----> readback() --> sha_stream()   each member of the tar
          \--> verdict() --> names(), readback(), sha_file()
```
The change, and nothing else (ruling 1, What to do, builder4 point 3). In src/copy_feed_v2_day_v1.py it stands in members() at new lines 86 to 91, in copy() at new line 134, and in the text at the top at new lines 11 and 12:
1. **members(), lines 86 to 92.** The loop over the sealed folder has nothing to walk when an hour is given: its source becomes empty for an hour and stays os.walk(sealed) for a day. The test of line 91 (one hour's file name) then has no use and goes, so each file of the day is added. The loop keeps its place and its depth, so that the lines around it stay the old lines, text unchanged.
   - --sealed-only and --sealed-day return earlier in the function (lines 51 to 76) and never reach this loop.
2. **copy(), line 135.** The test "no hours" becomes "no hours, or an hour is asked for and there is no member". The printed text of line 136 stays.
   - It must look at the members: an empty folder is found by its name, so hours has one entry there.
   - It can only be true for the hour copy. With --sealed-only the function has already returned when there is no .ok file, and with one the members hold at least that file. With --day and --sealed-day no hour is asked for.
   - It stands before the test for an existing tar, where the refusal for a missing hour stands today. Nothing has been written by then.
3. **The text at the top, lines 11 and 12.** The hour tar takes live/hour=(H)/* only, with the reason and "13 Dec 2026, TESTLAB". No date in digits (ruling 1 point 4).
### 6.3 The quantity register (one definition each)
No market quantity. The numbers in the receipt and on the printed line, all as today:
| quantity | defined in (function) | unit | inputs | card / catalog name |
|---|---|---|---|---|
| bytes of a member | copy(), size | bytes | the source file, or its snapshot | none |
| sha256 of a member | sha_file(), or hashlib on the snapshot | hex text | the source's bytes | none |
| sha256 of the tar | sha_file() | hex text | the tar's bytes | none |
| hours | members() | count | the live folders taken | none |
| "GOOD N" | copy(), verdict() | count | the members taken; in a verdict the receipt's lines | none |
### 6.4 Processes, threads and limits
One process, one thread, as now. No limit of time of its own: the job that starts the cycle has one. A copy that is killed leaves its .tmp file and no tar under the final name, so the next cycle copies the hour again.
### 6.5 Errors, refusals and exit codes
The checks of the hour copy run in this order. Everything is as today but the second case of the third row.
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| wrong arguments | argparse's message | 2 | stderr |
| the hour is not over | refuses | 3, REFUSED OPEN | stdout |
| no live folder of the hour, or one that holds no file | refuses | 3, REFUSED NO HOURS | stdout |
| the tar or its receipt is there | refuses | 4, REFUSED EXISTS | stdout |
| too little room on the target | refuses | 6, REFUSED NO ROOM | stdout |
| a member or a source differs when read again | keeps the tar aside under its .tmp name | 5, BAD | stdout |
| the tar or its receipt appeared while copying | keeps the copy and its receipt, both under their .tmp names | 4, REFUSED EXISTS late | stdout |
| a .tmp file with the same process number is there already | stops with Python's FileExistsError and leaves that file as it was | 1, Python's message | stderr |
| --hour or --day is no real hour or day | stops with Python's ValueError, nothing written | 1, Python's message | stderr |
| done | renames the tar, then the receipt | 0, GOOD N EQUAL | stdout, the receipt |
Other copies keep their own refusals: 3, REFUSED NOT SEALED and REFUSED CHANGING. An error of the disk ends the program with Python's own message, as today.
### 6.6 Speed and memory design
Files are read in blocks of 1 MB. For the hour copy each source file is read three times, as today: for its sha256, into the tar, and again after the tar is written, which is the proof that it did not change meanwhile (ruling 1 point 2). The tar is read twice: each member, then the whole. No cache. The saving is the sealed files, left out of all of these reads.
### 6.7 Same output every time
Hours and files are sorted by name, so the members always come in the same order. The time of writing stands only in the receipt's first line. The tar also keeps each file's time of change and owner, as today.
### 6.8 Extension
A new stream or part number needs no change: every file of the hour's folder is taken. A new kind of copy would be a new edition.

## 7. Interfaces
### 7.1 The one command
The command, word for word as in answers.toml:

python3 src/copy_feed_v2_day_v1.py --src FEED_ROOT --dst ARCHIVE_DIR --hour YYYYMMDDHH [--now-hour YYYYMMDDHH]. This is the one copy that changes. The other calls stay as today, with the same arguments: --hour H --sealed-only, --day YYYY-MM-DD, --day YYYY-MM-DD --sealed-day, and --dst ARCHIVE_DIR with --day or --hour (and --sealed-only or --sealed-day) and --verdict, which needs no --src. No argument is new. --now-hour is the UTC hour now when it is not given. Exit codes and printed words as today: 0 GOOD; 3 REFUSED OPEN, REFUSED NO HOURS, REFUSED NOT SEALED or REFUSED CHANGING; 4 REFUSED EXISTS; 5 BAD; 6 REFUSED NO ROOM. One case is added to REFUSED NO HOURS, with its text as it is today: --hour without --sealed-only when live/hour=H holds no file. Every refusal leaves ARCHIVE_DIR as it was, except a late REFUSED EXISTS, which keeps the copy under its .tmp name as today; after BAD the tar is kept aside under its .tmp name

FEED_ROOT is the recorder's folder feed_v2, the parent of live/ and sealed/, never live/ itself. A good hour copy prints one line of this shape (the planted hour of ASK, Example 1; N, PATH and the 16 signs depend on the files):

GOOD 2 EQUAL 2026102222 hours 1 bytes N tar PATH/feed_v2_hour=2026102222.tar sha16 XXXXXXXXXXXXXXXX

| subcommand | does | arguments (each with its rule) | writes | exit codes |
|---|---|---|---|---|
| the hour copy | the copy that changes | --src FEED_ROOT --dst ARCHIVE_DIR --hour YYYYMMDDHH [--now-hour YYYYMMDDHH] | feed_v2_hour=H.tar and its receipt | 0, 2 to 6 |
| the sealed hour | as today | the same with --sealed-only | feed_v2_sealed_hour=H.tar and its receipt | 0, 2 to 6 |
| the day | as today | --src --dst --day YYYY-MM-DD [--now-hour] | feed_v2_D.tar and its receipt | 0, 2 to 6 |
| the sealed day | as today | the same with --sealed-day | feed_v2_sealed_day=D.tar and its receipt | 0, 2 to 6 |
| the verdict | as today | --dst, --day or --hour, the same switch, --verdict | nothing | 0, 2, 5 |
The template's check, units, read and submit are N/A: the request allows no new argument.
### 7.2 Files and APIs other tools read
- The tar and the receipt of 5.2, with their names and the receipt's shape as today.
- The functions names(), copy(), verdict() and sha_file(), which the cycle and the live-hour purge call by name and with arguments by position. Their names, the order of their arguments and what they return do not change.
### 7.3 TOOL.json
N/A: the register entry is the row the keeper writes at B8.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | testlab/.venv for the tests; DSK's job Python in use (3.3) | the keeper's environment | PSF |
| argparse, datetime, hashlib, io, os, shutil, sys, tarfile, time | Python's own | none needed | PSF |
| pytest (tests only) | 7.3.1 (step B3) | testlab/.venv | MIT |
### 8.2 Code rules
- The base is the program whose sha256 starts with 69afb2b7f47f3c3d. The new file was typed from a read of it, not copied by a command, and no line-by-line diff has been run: section 13, step 3 asks for one before the file is placed.
- Only the three places of 6.2 are meant to differ. Every other line stays as it is, line 195 too (now new line 194; ruling 1 point 3).
- A new line has no machine path, no date in digits and no coin name (R7, R13).
### 8.3 Shared code and copies (H1-H3, H17, 0d)
| copy in the home | source (dev tree) | role | sha16 | patched (PATCHES_V1.0.json) |
|---|---|---|---|---|
| src/copy_feed_v2_day_v1.py | DSK/scripts/copy_feed_v2_day_v1.py | the program | 69afb2b7f47f3c3d before the change, 7b45f0c670af44d1 after it (the keeper's state, B8) | yes, in the three places of 6.2; no patch file, the change is listed there |
The copy does not stay a second one: it takes the old file's place when the TESTLAB seat puts it in.

## 9. Where everything is placed
### 9.1 The home (dev tree: testlab/tools/feed_hour_copy_parts_only)
```
feed_hour_copy_parts_only/
  ASK.md READ_BACK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/copy_feed_v2_day_v1.py    the one file
  tests/                        the tester's: conftest.py, test_copy_feed_v2_day_v1.py,
                                test_hour_parts_only.py, test_extra_lines.py
  proof/wait_real_run.py        the builder's help at B7: waits for the keeper's real run; not part of the tool
  receipts/                     the keeper's
```
### 9.2 Outside the home
| what | where |
|---|---|
| the file in use | DSK/scripts/copy_feed_v2_day_v1.py, the old one kept beside it with its date; placed by the TESTLAB seat |
| the tars and receipts | --dst; for the cycle the archive folder on SEAGATE8 |
| a test's files | pytest's tmp_path |
| caches, run folders, ledger | N/A: none |

## 10. Settings
N/A: no settings file. Both folders come in as the arguments --src and --dst. The constants of the program stay: CHUNK (1 MB a read), STATE (the state file's name), QUIET_S (3,600 s, only for --sealed-day), and the factor 1.1 on the room asked for.

## 11. Running it on the Mac
### 11.1 Runner job
N/A for this tool: DSK's hourly cycle job starts it, and that job does not change.
### 11.2 Live services (if any)
N/A: no service. A cycle that is running has the old file loaded and finishes with it; the next one loads the new file (ASK, When to place it).

## 12. Tests (written first; small, planted, seconds; run by the keeper)
Results of T3, 13 Dec 2026 (the keeper's runs; receipt receipts/receipts.parquet):
- Known answers and planted inputs: 52 of 52 passed. Random inputs: 1 of 1. Equal to the separate recount: 15 of 15. Speed: 1 of 1.
- Every line of src/ is run by a test: 195 statements, 0 missed.
- Planted faults in the code: 60 planted, none survived, 1 counted by the keeper as "other".
- The real hour: 1 passed.
### 12.1 Unit tests per layer
The tests are the tester's, written at T2 by ruling 1's list, with tests/test_extra_lines.py added at T3 for the refusals and edges that T2 did not reach.
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| L2 members() | the 20 old tests, test 12 changed; new ones | the recorder folder of the old tests: three live hours, two sealed files, health, marks, state | F1, F2, F5 to F7 | seconds |
| L4 copy() | the same | an empty live folder, an existing tar, no room, a source that changes | F3, F4, F9 to F12 | seconds |
| L4 verdict() | the same | an old hour tar of three members; a damaged tar | F8 | seconds |
| L5 main() | the same | wrong arguments (old test 15) | exit 2 | seconds |
| real | test_real_ | none: the newest closed and quiet hour in the recorder's live folder that has an old receipt on SEAGATE8 | F13 | minutes; under the keeper's 900 s |
### 12.2 Proof of meaning
- Counted by hand: the two live files of the planted hour (ASK, Example 1).
- Old against new: both programs on the same planted folder. The three other copies have equal members; the hour tar differs only by the lines that begin with sealed/.
- Another tool's answer: the old receipt of the real hour, written by the old program, and the tar listed by separate code against the source files (ruling 1, tester3 point 3).
### 12.3 Guards (each contract of section 6 as a test)
| guard | proves | how |
|---|---|---|
| paths | no machine path in src/ | the keeper's check |
| direction | calls go down only | unchanged calls (6.2) |
| nothing unused | no function without a caller | unchanged functions |
| one definition | one place chooses the members | members() only |
| type check | zero errors on new lines | pyright in testlab/k check; lines copied unchanged are excused by ruling 1 point 3 |
| schemas | the receipt has its shape | old test 3, on the day copy; F13 on the hour copy |
| same output | a second copy has the same members | N5 |
| isolation | the hour copy opens nothing under sealed/ | test_speed_ (N1) |
| home unchanged | the tool writes only in --dst | F12 for the source |
| mutants | planted faults are caught | the keeper's, at T3 |
### 12.4 Change and refactor gate
The comparison of 12.2, old against new on the same folder: every output of the three other copies equal, but for the time of writing and the tar's hash where they differ by run.
### 12.5 Performance
The real test was run twice by the keeper, outside the sandbox, on 13 Dec 2026, against the limit of 900 s:
| run | seconds of the whole test | receipt |
|---|---|---|
| B7 | 96.78 | receipts/receipts.parquet, step B7 |
| T3 | 40.95 | receipts/receipts.parquet, step T3; .keeper/real_run.log |
These seconds cover the copy, the separate count and the hashes together, not the copy alone. Which hour each run took, its bytes and the seconds of the copy are not known: the test prints them, and pytest hides what a passing test prints. Why the second run took less than half the time was not looked into; the hour, and so its size, may differ.

## 13. Release and install (H20-H22, the seven steps of H21)
| step | command | where | proof |
|---|---|---|---|
| 1 change | build at B7 until the tests pass | testlab/tools/feed_hour_copy_parts_only | testlab/k check |
| 2 edition | the keeper's steps after T3 | the home | the keeper's receipts |
| 3 install | the TESTLAB seat puts the file in DSK/scripts between two cycle jobs, the old one kept beside it with its date. Before that, a diff of the old file and the new one, which must show only the three places of 6.2 (8.2) | DSK/scripts | sha256 of the file placed equals the home's (starts 7b45f0c670af44d1) |
| 4 test from the install | the first cycle after the swap | SEAGATE8 | a GOOD hour tar; later the purge removes that hour by its normal rule |
| 5 current | N/A: the file name is the same, so the cycle and the purges need no change | | |
| 6 records, GitHub | the register entry (B8) | the lab | the keeper's row |
| 7 commit | by the seats' own steps | | |
Rollback: put the old file back. Tars made in between stay good, because a verdict reads a tar's own receipt.

## 14. Operations
### 14.1 Watching it
The cycle prints "LIVE COPY H", then the program's line, and at its end "bad copies N". The tar's receipt says how many members an hour has.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| the live folder of an hour is empty | REFUSED NO HOURS in each cycle's log, and one more in "bad copies" | no tar; the purge keeps the folder ("no live copy"); nothing is lost | find out why the recorder wrote nothing in that hour |
| a live file changes while it is copied | BAD, exit 5 | the tar stays aside as .tmp; the next cycle tries again | nothing, unless it comes back |
| a live file comes after the tar was made | the purge prints "not in the copy" and keeps the hour | the hour stays on the Mac, as today | as today |
| too little room on the archive disk | REFUSED NO ROOM | no tar, the hour stays on the Mac | free the archive disk |
| the sealed-day tar goes bad after the packing job has removed the sealed-hour tars | the verdict on that tar | the sealed rows have no second copy in the hour tars any more | make them again from the parts with the sealer (ASK, What is lost) |
### 14.3 Runbook
- A copy by hand: the hour copy of 7.1. A check of a tar: the same --dst and --hour with --verdict.
- A re-run: an hour with a tar is refused; a second copy needs another --dst.
- A rollback: section 13.

## 15. Safety
The live-hour purge deletes the Mac's files on the strength of this tar, so level C was proposed (ASK, Rules that apply). What keeps that safe:
- The purge asks for a GOOD hour tar and a GOOD sealed-hour tar, and compares every live file with the receipt right before it removes it. None of this changes.
- Each refusal leads to no tar, and without a tar the purge keeps the hour. So the new refusal cannot make anything disappear.
- The tool removes and overwrites nothing. It writes only in --dst, first under a .tmp name.
- Tests never write on SEAGATE8 or in the recorder's folder; DSK/scripts is written by no builder.
- No secret is read or written.

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | the request, the design, ruling 1 |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml, decisions.toml | the contract; the decisions with their sources |
| the text at the top of src/copy_feed_v2_day_v1.py | how to use it |
| README.md, CHANGELOG.md, TOOL_CARD.md | whatever the keeper's later steps ask for |

## 17. Decisions (one row per decision; the reasoning kept)
D1 to D6 are the six points of ruling 1; all twelve stand in decisions.toml with their sources.
| id | decision | options considered | why this one (trade-off) | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1 | an hour whose live folder holds no file is refused: REFUSED NO HOURS, exit 3 | a GOOD tar of 0 members | an hour without one live file is odd and must be seen | the folder stays until someone looks | ruling 1 point 1, 13 Dec 2026 |
| D2 | R3, R4, R5, R11, R15 (read once) and R15b do not apply | a parquet receipt; one read of each source | the purge reads the tsv; the second read proves that a source did not change | the receipt and the reads stay as today | ruling 1 point 2 |
| D3 | line 195 is not changed | open the receipt in a with-statement | a tidy-up in verdict(), on which the purge deletes, gives no gain | the keeper excuses copied lines | ruling 1 point 3 |
| D4 | the old text at the top stays; the new date is in words | dates in digits | the keeper refuses those | lines 11 and 12 change | ruling 1 point 4 |
| D5 | the real sample is the recorder's live folder; the test picks a closed hour when it runs | a named hour; planted files alone | a named hour is gone after some hours; planted files alone never pass | the test fails, and says why, when no hour fits | ruling 1 point 5 |
| D6 | one file, the name of today, put in place by the TESTLAB seat | a second file under the tool's name | the cycle and both purges import it by name | no other program changes | ruling 1 point 6 |
| D7 | the hour tar holds live/hour=H only | keep the sealed files; a switch | no reader needs them there (ASK, Who reads the hour tars) | 11 to 14 % less in the two hours looked at | ASK, Output |
| D8 | no switch for the old behaviour | an argument | nobody needs it | no new argument | ASK, Meanings decided 2 |
| D9 | old tars stay and stay GOOD | write them again | a verdict reads the tar's own receipt | two kinds of hour tar live side by side | ASK, Meanings decided 3 |
| D10 | --day without --sealed-day is unchanged | leave its sealed files out too | not asked for; the cycle does not call it | the sealed walk stays for a day | ASK, Meanings decided 4 |
| D11 | the refusal of D1 stands where the missing hour is refused today: after the closed check, before the check for an existing tar | refuse later, or in members() | nothing is written by then, and members() is called for all four copies | an empty hour that has a tar gives REFUSED NO HOURS, as a missing one does | ASK, Steps inside the tool; ruling 1 point 1 |
| D12 | the functions keep their names, argument order and return values | a new argument on members() or copy() | three programs import it; the cycle and the live-hour purge call these functions by position, the sealed purge was not opened | the swap is one file | ASK, Meanings decided 1 |

## 18. Words used (one definition each)
| word | means |
|---|---|
| live files, parts | the files the recorder writes during an hour, in live/hour=H |
| sealed files | the parquet files the sealer makes from the parts, in sealed/day=D |
| hour tar | feed_v2_hour=H.tar |
| sealed-hour tar, sealed-day tar | feed_v2_sealed_hour=H.tar, feed_v2_sealed_day=D.tar |
| receipt | the tsv beside a tar, with each member's name, bytes and sha256 |
| member | one file inside a tar |
| verdict | a tar read again and compared with its own receipt |
| snapshot | a file that is read once and stored as read, because the recorder rewrites it (the day's MANIFEST.tsv, the state file) |
| the cycle | feed_v2_cycle_v1.py, DSK's hourly job |
| purge | a DSK program that removes files from the Mac after their copies were checked |

## 19. Risks, open questions, what to revisit
| item | kind (risk / question / revisit) | when it is decided | who |
|---|---|---|---|
| may the keeper's outside runner read SEAGATE8, where the old receipts lie? | answered: yes, the real test read an old receipt there and passed | B7 and T3 | closed |
| the old receipt must hold sealed/ lines, so the real test works only with an hour copied before the swap | risk | the tool is tested before the swap | TESTLAB seat |
| the seconds of the real test against the limit of 900 s | answered: 96.78 s and 40.95 s (12.5) | B7 and T3 | closed |
| has an empty live folder ever happened? Such a folder is now refused by every cycle and never leaves the Mac | question | the first time the log shows it | DSK |
| the program in DSK/scripts may change before the swap; the tests find the old one by its sha256, and they passed at T3 | risk | at the swap, by its sha256 | TESTLAB seat |
| the Python version of DSK's job | question | before the swap | TESTLAB seat |

## 20. Release checklist (ticked with evidence before step 5 of section 13)
- [x] Every section filled or N/A with its reason; every fact with its source (B8)
- [x] Every requirement F1 to F13 has a test that passed: proven at T3, receipt receipts/receipts.parquet
- [x] The old tests pass, only test 12 changed: proven at T3, receipt receipts/receipts.parquet
- [x] The other three copies equal the old program's on the same folder: proven at T3, receipt receipts/receipts.parquet
- [x] The real hour equals the live lines of its old receipt: proven at T3, receipt receipts/receipts.parquet. The test deletes its tar in a finally block; the folder was not looked at afterwards
- [x] Planted faults caught: proven at T3, receipt receipts/receipts.parquet (60 planted, none survived)
- [ ] The bytes of the real hour written in 12.5: not known, only the seconds are (12.5 says why)
- [ ] The register entry written: by the keeper when B8 is ticked
- [ ] The old and the new file compared line by line (13, step 3)
- [ ] The file placed by the TESTLAB seat, the old one kept; the first cycle's tar GOOD
