# Request: tidy_drive_receipts

## Requester
Tidy, 2026-12-13T15:22Z (messages 20261213T152247Z_tidy_ac32ef to builder and 20261213T152246Z_tidy_4c636f to testlab). The builder passed it to the lab owner (20261213T152608Z_builder_00b87d). Written out by the lab owner's second seat (labowner). Changed 2026-12-19T12:30Z by the lab owner: it no longer waits for tidy_drive_paths; its base is the live file.

## Job
The next edition of tools/disk/tidy_drive.py, which writes each purge receipt small from the start, and writes a hold receipt twice instead of once per moved path.

## Not its job
- It changes no rule of what may be held, purged or put back: yes files, never words, links, open files, jobs, the code search and the 24 h hold stay.
- It drops no line: every delete, put back, failure and folder made writable keeps its own line.
- HOLD, RESTORE and REFUSED receipts keep their names, columns and plain TSV form. tools/proc/seats/tidy.py reads HOLD and REFUSED ones.
- The snapshots in ops/tidy/open are not touched.

## Who uses it and for which decision
Tidy, at every purge. Whoever asks later whether a path was purged: that is read only from its PURGE receipt (team.toml, words of the ask).

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${HOME_DIR}/dev/AI_Trading_Team/tools/disk/tidy_drive.py | the live code as it is today, the base of this edition | - | - | - |
| ${HOME_DIR}/dev/AI_Trading_Team/ops/tidy/receipts | PURGE files: hold_file, original, bytes, status | bytes | the stamp in the name: start of the hold, UTC | all |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| the arguments of tools/tidy_drive.py | as today | - | hold, restore, purge: nothing new to type | purge --dry |
| pack-receipts | new command, with --dry | - | makes the old plain PURGE files small | pack-receipts --dry |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| PURGE_(stamp).tsv.gz: lines starting with # | text | - | one line per drive: "# hold" and the hold folder of that drive |
| PURGE_(stamp).tsv.gz: original | text | - | the path before the hold |
| PURGE_(stamp).tsv.gz: bytes | int | bytes | size of the file; -1 when it could not be read |
| PURGE_(stamp).tsv.gz: status | text | - | the same words as today |
| HOLDLOG_(stamp).tsv: path, status, utc | text | UTC | one line per path moved, added as it happens |

## Examples
All use made-up folders. The drive is /planted/drive. The hold has the stamp 20261201T000000Z and holds one folder, /planted/drive/old, with a.bin (9,000,000 bytes), b.bin (8,000,000 bytes) and note.md (100 bytes). keep_small_mb is 5 and keep is empty.

### Example 1: normal
- Input: the hold above, older than 24 h ; call: purge
- Expected: 2 files deleted, 1 put back. PURGE_20261201T000000Z.tsv.gz has 1 line starting with #, the header line and 3 rows; no row holds the word _HOLD_TIDY_. No plain PURGE file of that stamp. A second purge does nothing for this hold.
- Worked by: two files over 5 MB go and the note goes back; hold folder + original gives the old hold_file column.

### Example 2: edge
- Input: a plain PURGE file of an older hold with 4 rows in the old four columns ; call: pack-receipts, then purge, then restore of that stamp
- Expected: 1 file packed; its unpacked bytes equal the old file's; the plain file is gone. purge passes over the hold. restore refuses with "was purged".
- Worked by: both names mean "this hold was purged".

### Example 3: must refuse
- Input: a plain PURGE file and a .tsv.gz of the same stamp with other content ; call: pack-receipts
- Expected: REFUSED for that stamp, exit 1, both files stay as they are.
- Worked by: a receipt is never replaced by another one.

## Accepted when
1. The three examples hold, with a test each that fails on the live file and passes on the new one.
2. A copy of the first 200,000 lines of PURGE_20261212T144802Z.tsv (73.6 MB), put through the new writer, gives a file under 2 MB, and every old column is worked out from it again without a difference.
3. A purge killed half-way leaves a receipt that lacks at most the last 1,000 lines of what was done.
4. pack-receipts on a copy of the 15 receipts over 10 MB: the new files are under 5 % of the old size together, and each unpacks to the same sha256.
5. A made-up hold of 34,000 small files ends in under 300 s and writes under 100 MB of receipts. A hold killed half-way: restore brings back every moved file.

# Design: tidy_drive_receipts
Written by the lab owner's second seat (labowner), 13 Dec 2026 15:31Z, for the TESTLAB seat.

## Request
REQUEST.md in this folder: Tidy's wish of 13 Dec 2026 15:22Z.

## Closest existing tool
tools/disk/tidy_drive.py as it is live on 19 Dec 2026 (sha256 starts 4dc82f76). Changed 19 Dec: this edition waited for tidy_drive_paths to be installed. That one finished on 13 Dec and was never installed, and the live file has had fixes since that it lacks (keep = small, CODE_SKIP_FILES), so waiting for it stops this one for nothing. The two change different parts: that one the code search, this one the receipts. It cannot do the job: cmd_purge writes the plain four-column file in one go at the end, and hold_rows_now writes its whole receipt again after every move. Steps 7 and 8 of the withdrawn design tidy_drive_exceptions are taken over here; nothing else of it is.

## Reuses
| what | absolute path | used for |
|---|---|---|
| the live file | ${HOME_DIR}/dev/AI_Trading_Team/tools/disk/tidy_drive.py | the base; copy it, and compare its sha256 with the live file again before the install |
| crew tests | ${HOME_DIR}/dev/AI_Trading_Team/tools/tests/run_tests.py | the tidy_drive tests give the same results as before; lines 12082, 12221, 12250, 12266 and 12271 open or look for a plain PURGE file: they change to the new name |

## What was measured (13 Dec, 15:28Z)
- The 15 receipts over 10 MB stand in ops/tidy/receipts; Tidy counts 3.41 GB in all. The largest is 1.12 GB with 3,017,917 lines, about 370 bytes each.
- What repeats: hold_file is the hold folder plus original, so each path stands there twice, and neighbouring lines share most of their path.
- The first 200,000 lines of that file: 73.6 MB plain; 2.08 MB after gzip; 1.28 MB after gzip without hold_file.
- No HOLD receipt is over 1 MB today.
- 19 Dec, 12:25Z: the receipts folder is 4.5 GB. Nearly every line is a file put back: 3,016,604 of 3,017,917 lines in the largest receipt, 1,556,319 of 1,559,915 in the 9 Dec 17:48Z one, 200,705 of 201,849 in today's 10:18Z one.

## Steps inside the tool
1. One function gives the purge receipt of a stamp: the .tsv.gz, or the plain .tsv of older holds, or none. free_stamp, cmd_restore and cmd_purge all ask it; no other place builds that name.
2. purge opens PURGE_(stamp).tsv.gz.part before the first delete and writes the # lines and the header. Each row goes in right after its delete or move. The compressed stream is flushed so that it can be read (a full or sync flush) at every 1,000th row.
3. At the end, in the finally block as today, the stream is closed, the file is read back once (number of rows equal to the number written) and renamed to its final name. If the read back fails, the .part stays, the run says so and ends with 1.
4. A .part that an earlier killed purge left is renamed to PURGE_(stamp)_KILLED_(now).tsv.gz before the new one is opened. It never counts as "purged", so the rest of the hold is purged as today.
5. purge_line gets its counts from running sums in Tally, not from a list of all rows. So 3 million rows no longer stand in memory.
6. purge --dry writes nothing, as today.
7. pack-receipts: for each plain PURGE file, the same bytes go through gzip into a .part; that is unpacked and its sha256 compared with the plain file's; then the rename, and only then the plain file is removed. Columns of old files are not changed. A stamp that has both forms: equal content = remove the plain one; other content = REFUSED. It prints files, bytes before and bytes after. --dry prints the list only.
8. hold: the HOLD receipt is written whole once with all rows PLANNED, before anything moves (card R5), and once more at the end. In between each move adds one line to HOLDLOG_(stamp).tsv. hold_rows reads the receipt and lays the log over it, so a killed hold can be restored and purged. When the second whole write is done, the log is removed.
9. The check "already held with a folder above it" uses a set and asks for each parent folder of the path.

## Generic
- Can vary: any drive in reach, a hold over several drives, any number of rows, names with tabs, quotes or line breaks (the csv writer as today).
- Proven by: a hold over two planted drives (two # lines), a file name with a tab and one with a line break.

## Never recompute
- The sizes and counts of a purge come from the one walk that deletes. The old hold_file column is never stored, it follows from the # line and original.

## Rules that apply
R1 to R10, R13 to R16, as the live file keeps them today. On the card tools/cards/tidy_drive.md first: R17 (small receipts, both names read) with hazards H18 (a purged hold not seen as purged) and H19 (a killed purge without a receipt).

## Speed budget
- A purge may take at most 10 % longer than today for 100,000 planted files; the time is measured beside the load.
- pack-receipts for 3.41 GB: under 300 s, one file after the other.
- Size per day: 12 Dec wrote about 2.2 GB (Tidy's figure). At the share measured above, about 1.7 %, it would be about 40 MB. This is an estimate from one file's first lines.

## Meanings decided
| question | decision | source |
|---|---|---|
| 1. Shorter lines, gzip, or both | both: hold_file goes, and the file is compressed as it is written. Worse: gzip alone, because the repeat would stay in the source | AGENTS.md, standing rule of 10 Dec: cut at the source |
| 2. One line per folder instead of per file | no, for files put back too (Tidy asked again on 19 Dec): every file keeps its line. With the prefix gone and gzip, the first 200,000 lines go from 73.6 to 1.28 MB, so a count per folder would save little more and lose which file went back | team.toml: whether a path was purged is read only from its receipt |
| 3. The 3.41 GB that are there | packed once by pack-receipts, without loss, run by Tidy after the install | they are kept for look-ups, not for speed |
| 4. Name of the hold log | HOLDLOG_, never HOLD_..._LOG: cmd_purge takes every HOLD_ name ending in .tsv as a stamp and would stop on it | read in cmd_purge, 13 Dec |
| 5. Other readers of PURGE files | none found in tools/, testlab/keeper and .claude/hooks except the tool and run_tests.py; proc_drill_crew.py names one only in a sample text | searched 13 Dec 15:29Z |

## Hazards
- A reader outside those folders that opens a plain PURGE file by name: not searched for. The builder searches the code roots of team.toml once before B7 ends.
- A gzip file cut off in the middle reads up to its last flush, and then raises an error: a person reading a KILLED file must expect that.

## Install
The seat's, through the gate, on a staged copy. If the live file changed since the base was copied, those changes are carried over first. Then Tidy: pack-receipts --dry, then pack-receipts. docs/procedures/TIDY_PROCEDURES.md line 26 gets the new name.


## Lab owner ruling 1 (2026-12-19T13:33:30Z; testlab/rulings/tidy_drive_receipts_1.md)
By the night lab owner (labowner), 2026-12-19 13:33Z UTC. Source: a rule of the owner: the lab owner defines, the abilities implement. Newest ruling of this tool read: none, this is the first (ruling 1).

Question (R0): what must example 1 state beyond the values already in READ_BACK.md? And with which exit code does pack-receipts end when it refuses, in example 3?

Decision:
1. Example 1 has no missing value. Your working is right: 2 files deleted, 1 put back, 1 line starting with #, the header and 3 rows, and no plain receipt. The fourth fact is the bare word PURGE. You wrote it only inside file names (PURGE_20261201T000000Z.tsv.gz) and as PURGED, and the keeper counts neither of those as the word. So this is a matter of wording, not of meaning.
2. Example 3: exit code 1, as you read it. A refused stamp changes nothing, and both of its files stay as they are.
3. With several stamps, pack-receipts goes on with the others after a refused one, prints REFUSED for that stamp, and ends with 1. Worse: stopping at the first refusal, because one bad stamp would then keep all the later files large.

Source: 1: keeper.py, expected_of (from line 2360), which compares numbers and whole words in capitals; the request's output table and design steps 1 to 3. 2: the live tools/disk/tidy_drive.py, main, lines 1294 to 1297 (a refusal prints REFUSED and returns 1). 3: design step 7 refuses "a stamp", not the run; cmd_restore in the live file also goes through all its rows and ends with 1 if any was bad (line 991).

What to do:
- tester: in READ_BACK.md, example 1, add to the "- Expected:" line: "No plain PURGE file of that stamp is there." Keep the rest. Examples 2 and 3 stay as they are. Then run the check of R0 again.
- builder, later: points 2 and 3 belong in the contract at B5.
- tester, later: at T2, one test with two stamps, one refused and one packed, ending with exit code 1.

(This ruling answers the block: R0: pack: example 1: one of its 4 facts is not in my answer after 2 checks and the request does not show which. Please rule what example 1 must state beyond these values already in READ_BACK.md: exit code 0, receipt PURGE_20261201T000000Z.tsv.gz and no plain one, 1 line starting with # hold naming /planted/drive/_HOLD_TIDY_20261201T000000Z, header original bytes status with 3 columns, 3 rows being a.bin 9000000 DELETED and b.bin 8000000 DELETED and note.md 100 PUT_BACK, 2 files deleted, 1 put back, 0 failed, 0.0 GB freed. Please also rule the exit code of pack-receipts when it refuses in examp)


## Lab owner ruling 2 (2026-12-19T14:08:05Z; testlab/rulings/tidy_drive_receipts_2.md)
By the night lab owner (labowner), 2026-12-19 14:07Z UTC. Source: a rule of the owner: the lab owner defines, the abilities implement. Newest ruling of this tool read: tidy_drive_receipts_1.md (ruling 1); this is ruling 2.

Question (builder5, 20261219T140504Z_builder5_a1f41b): the request says no other program reads PURGE files, but testlab/tools/tidy_program/src/readers.py (purge_rows) does. What must happen before the install?

Decision:
1. "Meanings decided", row 5, is corrected: there is one other reader, tidy_program.
2. The code of this tool does not change for it. The mend is in tidy_program.
3. The install waits until the mended tidy_program is live and one real hour of it has ended with rc=0. Waiting only with pack-receipts is worse: tidy_program calls purge every hour, so the first .tsv.gz can come right after the install.
4. T3, V1, X1 and B8 do not wait.

Source: proof/find_readers.py of this tool; tidy_program src/steps.py line 303 (the call) and step7_purge (the hourly purge). The full ruling for tidy_program is ops/labowner/20261219T140719Z_for_testlab.md.

What to do:
- tester: nothing changes in T3 or in the tests. Go on.
- builder5, at B8: in ARCHITECTURE.md, section 13, put "tidy_program mended and live, one real hour with rc=0" as the step before the install, and in section 19, row 1, name tidy_program as the reader found.
