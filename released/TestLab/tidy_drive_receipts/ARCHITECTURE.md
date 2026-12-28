# ARCHITECTURE: tidy_drive_receipts V1.0 (Builder 5, 2026-12-19; status: BUILT and tested, not installed)

Source of every fact: ASK.md (request and design by the lab owner, rulings 1 and 2), SCOPE.md, answers.toml, decisions.toml, src/tidy_drive.py,
the keeper's runs in .keeper/state.json, and the live tools/disk/tidy_drive.py as read on 19 Dec 2026, the base. STAMP is a hold's start in UTC, YYYYMMDDTHHMMSSZ; NOW is the same form.
"Own choice" marks an engineering detail that ASK.md leaves open.

## 1. Identity
| field | value |
|---|---|
| tool | tidy_drive_receipts: the next edition of tools/disk/tidy_drive.py |
| version | V1.0 of the edition |
| area | lab program, tools/disk (card tools/cards/tidy_drive.md, level C) |
| owner seat | the TESTLAB seat installs it, through the gate (ASK.md Install) |
| reviewers | the keeper's independent reviewer at each step; the tester at T2 and T3 |
| status | code built at B7, tests passed at T3, registered at B8; not installed, section 13 |
| asked by | Tidy, 13 Dec 2026 (20261213T152247Z_tidy_ac32ef); written out and changed on 19 Dec by the lab owner |
| related | tools/disk/tidy_drive.py (the base); tools/tests/run_tests.py; tidy_drive_paths (never installed, changes the code search only) |

## 2. Purpose and scope
### 2.1 The question it answers
Was this path purged, and what happened to each file of a hold: answered from a receipt that is small from the start (ASK.md Job, Who uses it).
### 2.2 What it does NOT do
See SCOPE.md "Not its job": no rule of what may be held, purged or put back changes; no line is dropped; HOLD, RESTORE and REFUSED receipts keep names, columns and plain TSV; it does not install itself or pack the real receipts.
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| Tidy | hold, restore, purge, release as today; pack-receipts once after the install | the printed lines, the receipts |
| whoever asks whether a path was purged | unpacks PURGE_STAMP.tsv.gz | its rows |
### 2.4 Done means
The five points of ASK.md "Accepted when".

## 3. Requirements
### 3.1 Functional
| id | the tool must | test (the tester's, at T2) |
|---|---|---|
| F1 | purge writes PURGE_STAMP.tsv.gz: one # hold line per hold folder, the header original, bytes, status, one row per thing done; no plain file | Example 1 |
| F2 | both forms mean purged, for free_stamp, cmd_restore and cmd_purge | Example 2 |
| F3 | a killed purge leaves a .part that lacks at most the last 1,000 lines; the next purge renames it to PURGE_STAMP_KILLED_NOW.tsv.gz and purges the rest | Accepted when 3: a child process killed half-way |
| F4 | the receipt is read back and its rows counted before the rename; on a difference the .part stays, the run says so and ends with 1 | a planted fault in the read back |
| F5 | pack-receipts: same bytes in gzip, sha256 compared, then the rename, then the plain file goes | Example 2, Accepted when 4 |
| F6 | pack-receipts with both forms: equal content removes the plain one; other content is REFUSED, both stay, the other stamps go on, exit 1 | Example 3, ruling 1 with two stamps |
| F7 | hold writes its receipt whole twice, and one HOLDLOG line per path between; a killed hold can be restored and purged | Accepted when 5: a child process killed half-way |
| F8 | every old column is worked out again from the new receipt without a difference | Accepted when 2, on the first 200,000 real lines |
| F9 | --dry of purge and pack-receipts writes and changes nothing | file list before and after |
| F10 | a name with a tab, a quote, a line break, a line break followed by #, or a carriage return comes back whole | planted names; two planted drives |
| F11 | everything else as today | the tidy_drive tests of run_tests.py, with the five lines of 13 changed |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | purge time | at most 10 % longer than today for 100,000 planted files | base and new file side by side, the load noted |
| N2 | pack-receipts | 3.41 GB under 300 s, one file after the other | timed on copies of real receipts |
| N3 | hold time | 34,000 small files under 300 s | timed on a planted hold |
| N4 | disk written | first 200,000 real lines under 2 MB; the 15 large receipts under 5 % of their size; the 34,000 hold under 100 MB of receipts | file sizes; bytes written counted |
| N5 | memory | no list of all purge rows in memory | 6.6 |
| N6 | cores | 1 | one process |
### 3.3 Constraints
Standard library only, as the live file. Tests hold and purge planted folders only, never a real drive; real receipts are read, and packed only as copies.
### 3.4 Owner laws that apply
A purge is read only from its receipt (team.toml, named in ASK.md); cut a large file at the source (AGENTS.md, 10 Dec 2026); raw data never deleted.

## 4. Context
```
yes file or release list  to  [ hold ]   to  HOLD_STAMP.tsv (HOLDLOG_STAMP.tsv while it runs)
HOLD_STAMP.tsv            to  [ purge ]  to  PURGE_STAMP.tsv.gz
PURGE_STAMP.tsv (old)     to  [ pack-receipts ]  to  PURGE_STAMP.tsv.gz
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| ops/tidy/receipts | in and out | HOLD, HOLDLOG, PURGE, RESTORE, REFUSED files | answers.toml | Tidy |
| hold folders on the drives | in and out | files deleted or put back | card R5 to R7 | Tidy |
| team.toml [tidy_drive] | in | settings as today | as today | the owner |
| tools/proc/seats/tidy.py | out | reads HOLD and REFUSED receipts | unchanged | TESTLAB |
| tidy_program: testlab/tools/tidy_program/src/readers.py, purge_rows | out | today it reads plain PURGE files only; it also calls purge every hour | must be mended and live before the install (ruling 2) | TESTLAB |

## 5. Data
### 5.1 Inputs
| input | path | format | size | checked how | rebuild if missing |
|---|---|---|---|---|---|
| HOLD receipt | ops/tidy/receipts/HOLD_STAMP.tsv | TSV, 11 columns, keep optional | under 1 MB each (ASK.md, 13 Dec) | read_tsv, and each HELD row's hold_path as today | refused, as today |
| hold log | ops/tidy/receipts/HOLDLOG_STAMP.tsv | TSV: path, status, utc | one line per path | a cut last line is passed over | none is normal |
| old purge receipt | ops/tidy/receipts/PURGE_STAMP.tsv | TSV: hold_file, original, bytes, status | up to 1.12 GB | handled as bytes, never parsed | N/A |
| settings | team.toml [tidy_drive] | TOML | small | as today | refused, as today |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| purge receipt | ops/tidy/receipts/PURGE_STAMP.tsv.gz | TSV in gzip, UTF-8; not parquet, the request fixes the form | # hold lines, then original, bytes, status | Tidy, whoever asks |
| killed purge | PURGE_STAMP_KILLED_NOW.tsv.gz | the same, may be cut at its end | the same | a person |
| hold log | HOLDLOG_STAMP.tsv | TSV | path, status, utc | hold_rows |
| other receipts | as today | as today | as today | as today |

No code relies on original standing only once: a reader takes every row of a path, with its status.
```
# hold /planted/drive/_HOLD_TIDY_20261201T000000Z
original	bytes	status
/planted/drive/old/a.bin	9000000	DELETED
/planted/drive/old/note.md	100	PUT_BACK
```
### 5.3 Time
UTC everywhere. STAMP is the start of the hold, NOW the start of the purge that found the .part, utc in the log the time after the move. No market day is read.
### 5.4 Empty values and refusals
| case | word shown or written | never |
|---|---|---|
| size could not be read | bytes = -1 | left out |
| a hold with nothing left to purge | a receipt with # lines, header and 0 rows | no receipt |
| both forms, other content, or a .tsv.gz that cannot be unpacked | REFUSED and the stamp, exit 1 | one replaced by the other |
| restore of a purged hold | REFUSED, "was purged", exit 1 | restored |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 settings | settings | team.toml | s | unchanged |
| L2 readers | hold_rows, hold_log, read_purge_rows | receipts | rows | 5.1 |
| L3 compute | purge_row, Tally, purge_line, held_above | rows, files | counts, rows | rules unchanged |
| L4 writers | RowWriter, PurgeReceipt, finish_receipt, set_aside_killed, HoldLog, write_whole, pack_one | rows | receipts | 5.2 |
| L5 entry | main, cmd_hold, cmd_restore, cmd_purge, cmd_pack_receipts | arguments | exit code | 7.1 |
### 6.2 Components
One file, src/tidy_drive.py: a copy of the live file with these changes and nothing else.

| part | new or changed | what it does |
|---|---|---|
| purge_receipt(st) | new | the path of the stamp's purge receipt: the .tsv.gz, else the plain .tsv, else an empty text. The only place that asks whether a hold was purged |
| purge_names(st) | new | the names of the two forms and of the .part; no other place builds them |
| RowWriter | new class | writes receipt rows as write_tsv does; a row with a carriage return gets every field quoted (6.9) |
| PurgeReceipt | new class | given the open .part, writes the # lines and the header; append(row) counts and writes one row; end() only ends the gzip stream. With --dry it only counts |
| ReceiptFailed | new class | the error "the purge receipt cannot be written". No OSError on purpose: purge_row would take that as a fault of the purged file |
| finish_receipt(st, n_rows, why) | new | the read back, then the rename of the .part to its final name; or the line RECEIPT NOT WHOLE, and the .part stays |
| purge_held | new | purge_row for each HELD row that is still in the hold; used by purge and by purge --dry |
| purge_hold | new | one hold: set_aside_killed, opens the .part, purge_held, and in the finally block finish_receipt and remove_empty |
| set_aside_killed(st) | new | renames a .part that stands without a purge receipt to the KILLED name; waits for the next second if that name is taken |
| read_purge_rows(path) | new | the rows of a purge receipt: takes the leading # hold lines apart, then the csv reader; a # later in the file is data |
| Tally | changed | also counts kept, kept bytes, failed, deleted, hard links and made writable as rows come in |
| purge_row | unchanged in its rules | still calls out.append([hold file, original, size, status]); PurgeReceipt.append stores the last three and counts |
| purge_line(st, tally, dry) | changed | the same words, from Tally's sums |
| cmd_purge | changed | asks purge_receipt; opens the receipt before the first delete; returns 1 when a read back failed |
| cmd_restore, free_stamp | changed | ask purge_receipt |
| hold_log_name(st) | new | the path of HOLDLOG_STAMP.tsv |
| HoldLog | new class | one line per path, flushed at once |
| hold_log(st) | new | path and status of each whole line of the log a killed hold left; empty without a log |
| hold_rows | changed | lays the hold log over the receipt before its check of every HELD row's hold_path |
| held_above(path, seen) | new | the path or the folder above it that is already held, from a set |
| hold_rows_now | changed | two whole writes, the log between |
| write_whole | new | write_tsv to HOLD_STAMP.tsv.part, then os.replace, for both whole writes: a kill never leaves half a HOLD receipt (own choice) |
| pieces, sha_of | new | a file in pieces of 1 MB (PIECE_BYTES), and the sha256 over them |
| same_as_packed(plain, packed) | new | compares the two sha256 of a stamp with both forms; an empty text when equal, else why not |
| pack_one, cmd_pack_receipts | new | 6.6 |
| main and the usage text | changed | the new command; ReceiptFailed ends with the STOPPED line and 1 |
### 6.3 The quantity register
| quantity | defined in | unit | inputs | card name |
|---|---|---|---|---|
| purged | purge_receipt | yes or no | receipts folder | R17 (new) |
| goes back | goes_back, unchanged | yes or no | size, name, keep | R7 |
| held rows of a killed hold | hold_rows | rows | HOLD receipt, HOLDLOG, the two paths | R5, R6 |
| bytes freed | Tally.freed, unchanged | bytes on disk | lstat | R14 |
| rows per flush | FLUSH_ROWS = 1000 | rows | - | R17 (new) |
### 6.4 Processes, threads and limits
One process, one file after the other.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code | logged where |
|---|---|---|---|
| a file cannot be deleted or moved | FAILED row, goes on, as today | as today | PURGE receipt |
| the read back counts other rows, or cannot read to the end | the .part stays, a line RECEIPT NOT WHOLE with the stamp says so, the other holds go on, the last line counts them | 1 | screen |
| the receipt itself cannot be written (ReceiptFailed) | the whole purge stops, so at most the one thing just done, and what was not flushed, has no line; RECEIPT NOT WHOLE, then STOPPED; the .part stays | 1 | screen |
| an error stops a purge in the middle | the receipt is closed, read back and renamed in the finally block, as today | the error | PURGE receipt |
| kill -9 in a purge | the .part stays; the next purge sets it aside and goes on | - | KILLED file |
| kill -9 in a hold | receipt PLANNED plus log; see below | - | HOLD, HOLDLOG |
| pack-receipts: other content, or sha256 differs after packing | REFUSED for that stamp, the plain file stays, its own .part goes, the next stamps go on | 1 | screen |
| pack-receipts: a disk error on one stamp | FAILED for that stamp, the plain file stays, the next stamps go on (own choice) | 1 | screen |

Killed hold: the log line is written after the move. A row still PLANNED with no log line counts as HELD when its hold_path is there and its path is not. A completed hold has no PLANNED row, so this never touches one. If the kill came between the last whole write and the removal of the log, the log says the same as the receipt.

The read back catches OSError, EOFError, csv.Error and zlib.error: a cut or broken gzip file can raise each of them.
### 6.6 Speed and memory design
- Purge: each row goes through the csv writer and a text layer into one gzip stream (GZIP_LEVEL 6, own choice; the size and time tests pass with it). At every 1,000th row the text layer, the compressor (sync flush) and the file are flushed, in that order. After a kill at most 999 written rows and the one thing just done are missing. A kill is covered; a power cut may lose more.
- No list of rows: counts are running sums. The read back goes row by row.
- pack-receipts: the plain file is read in pieces of 1 MB, hashed and compressed in one pass; the .part is synced to disk, unpacked and hashed in a second pass; then os.replace, and last the plain file is removed. A .part beside a plain file is an earlier killed pack and is written again.
- pack-receipts with both forms: the two sha256 are compared; nothing is written.
- pack-receipts takes only names of the form PURGE_STAMP.tsv. Side files such as PURGE_STAMP_LINKS.tsv are no purge receipts and stay as they are.
- It prints one line per stamp, PACKED, SAME (both forms, equal content), REFUSED or FAILED, then the sums.
- Hold: held_above asks a set for the path and each folder above it, instead of every earlier path.
### 6.7 Same output every time
Rows stand in the order of the folder walk, as today, so tests compare them sorted. The gzip header carries time 0 and no name, so the same rows give the same bytes.
### 6.8 Extension
Another form of receipt means one more name in purge_names and purge_receipt.

### 6.9 Names that are hard to write
- The csv writer ends a line with a line feed, as today. Whether it puts quotes round a bare carriage return depends on the Python version, so a row that holds one is written with every field quoted; it reads back the same.
- Text is UTF-8 with surrogateescape, so a name that is not valid UTF-8 cannot stop the receipt after a delete (own choice).
- The # lines name hold folders, one per drive root of the hold's HELD rows, sorted. hold_file is the folder of the longest drive root that holds original, then original.

## 7. Interfaces
### 7.1 The one command
```
python3 src/tidy_drive.py pack-receipts [--dry] (the one new command), and the commands of today with the same arguments: purge [--dry], hold YES_FILE [--dry], restore STAMP, release [--dry], check, ask, report, sandbox, openfiles. Settings from team.toml [tidy_drive] as today, none added.
```
Which lab it works on: there is no option for a folder. The tool finds the lab from where its own file sits: LAB is the folder above tools/ for tools/disk/tidy_drive.py (and for the pointer tools/tidy_drive.py), and for a file in any other folder, such as src/, the folder above that one. From LAB it takes team.toml, ops/tidy/receipts and approved/tidy. So src/tidy_drive.py run in this home looks for team.toml in testlab/tools/tidy_drive_receipts, finds none and stops with an error.

To try it away from the real receipts: make an empty folder X, copy src/tidy_drive.py to X/tools/disk/tidy_drive.py, write X/team.toml, put copies of receipts in X/ops/tidy/receipts, and run that copy. The settings it needs:

| command | keys of [tidy_drive] |
|---|---|
| pack-receipts | none is read, but the section must be there with at least one key, for example reach = [] |
| purge, restore | reach: the roots of the planted drives. Without hold_hours it is 24, without keep_small_mb it is 5 |
| the others | as the live file; see [tidy_drive] in the lab's team.toml |

| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| pack-receipts | makes old plain PURGE files small | --dry: the list only | .tsv.gz, removes the plain file | 0; 1 when a stamp was refused or failed |
| purge | as today, small receipt | --dry | PURGE_STAMP.tsv.gz | 0; 1 when a read back failed or the receipt could not be written |
| hold, release | as today | as today | HOLD, HOLDLOG while it runs | as today |
| restore | as today | STAMP | RESTORE | as today |
### 7.2 Files and APIs other tools read
HOLD and REFUSED receipts, read by tools/proc/seats/tidy.py: unchanged. While a hold runs, its receipt says PLANNED for every row until the end.
### 7.3 TOOL.json
N/A: the lab program has its card tools/cards/tidy_drive.md instead.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | the lab's python3 | - | PSF |
| gzip, csv, hashlib | standard library | B4 | PSF |
| zlib | standard library; only for its error class in the read back. Not in B4's list, which the keeper no longer takes at B6 | here | PSF |
| the live file's own imports (os, re, shutil, stat, subprocess and others) | standard library | the base | PSF |
### 8.2 Code rules
docs/CODING.md and testlab/keeper/RULES.md; no path of this machine typed in code. Before an unlink in a finally block, is_file is asked first (CA010).
### 8.3 Shared code and copies
| copy in the home | source | role | sha256 | patched |
|---|---|---|---|---|
| src/tidy_drive.py | ${HOME_DIR}/dev/AI_Trading_Team/tools/disk/tidy_drive.py | code | base starts 4dc82f76, the same at B7 as in ASK.md; to be compared again before the install. The built file starts 1b1f347b | yes: 6.2 |

## 9. Where everything is placed
### 9.1 The home
```
testlab/tools/tidy_drive_receipts/
  ASK.md READ_BACK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/tidy_drive.py
  tests/   (the tester's)
  proof/diff_base.py      the built file against the live one, line by line
  proof/find_readers.py   the search for other readers of PURGE files
```
### 9.2 Outside the home
| what | where |
|---|---|
| live file | tools/disk/tidy_drive.py |
| receipts | ops/tidy/receipts |

## 10. Settings
No new key. Used as today: reach, hold_hours, keep_small_mb, release and the rest of team.toml [tidy_drive]. Three constants stand in the code: FLUSH_ROWS = 1000, because ASK.md fixes it; GZIP_LEVEL = 6; PIECE_BYTES = 1 MB.

## 11. Running it on the Mac
### 11.1 Runner job
N/A: Tidy runs it.
### 11.2 Live services (if any)
N/A: no service.

## 12. Tests
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| L2 to L5 | the tester's, at T2 | a planted lab with one and two drives, receipts in both forms | F1 to F11 | the planted lab |
| real | test_real_*, at T2 | PURGE_20261212T144802Z.tsv and HOLD_20261212T144802Z.tsv, read only | F5, F8, N2, N4 | copies |
### 12.2 Proof of meaning
Example 1 by hand in READ_BACK.md: a.bin and b.bin DELETED, note.md PUT_BACK. On real lines: hold_file, original, bytes and status worked out again and compared with the old file.
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| fail before | the three examples fail on the live file | the same tests on the base |
| killed half-way | F3 and F7 | a child process gets SIGKILL; its receipt is compared with what is gone or moved |
| flush reaches the disk | F3 | the .part is read by another process while the purge runs |
### 12.4 Change and refactor gate
The tidy_drive tests of run_tests.py give the same results as on the base, apart from the new receipt name.
This is for the install (section 13, step 4): run_tests.py was not run on the new file in this build. The tester's own comparison with the live file, test_recount_the_live_file_gives_the_same_rows_and_words, passed at T3.
### 12.5 Performance
N1 to N4. The tests for them passed at T3 (.keeper/state.json, runs): they compare with the limits and print no figure, so none is given here. N1 is tested as 5 turns of 20,000 files for each tool, best turn against best turn, not as one hold of 100,000.
### 12.6 What T3 ran
110 tests that are not test_real_ and 3 that are: all passed. All 1223 statements of src/tidy_drive.py are run by a test. 60 faults planted in the code: 58 caught, 2 survived and are named with their reason in answers.toml.

## 13. Release and install
| step | command | where | proof |
|---|---|---|---|
| 1 compare | the live file's sha256 with the base; later changes carried over first | tools/disk/tidy_drive.py | the two sums |
| 2 the other reader first | tidy_program mended and live, one real hour with rc=0 (ruling 2) | testlab/tools/tidy_program | that hour's log |
| 3 stage and install | the TESTLAB seat, through the gate | a staged copy | its install record |
| 4 crew tests | lines 12082, 12221, 12250, 12266 and 12271 of tools/tests/run_tests.py take the new name | the seat | the test output |
| 5 documents | section 16 | the seat | - |
| 6 pack | Tidy: pack-receipts --dry, then pack-receipts | ops/tidy/receipts | its printed lines |

Step 2 stands before the install and not only before step 6: tidy_program calls purge every hour, so the first .tsv.gz can come right after the install.

The search for other readers (ASK.md Hazards) was done at B7 with proof/find_readers.py over the code roots of team.toml: one found, tidy_program. Not read: code files last changed before 1 Nov 2026, links, documents, tables and .json files, and folders outside the code roots.

## 14. Operations
### 14.1 Watching it
The last line of each command, and the size of ops/tidy/receipts.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| a purge was killed | a .part, later a KILLED file | the next purge goes on | nothing; the KILLED file holds the first part of the rows |
| the receipt could not be written | RECEIPT NOT WHOLE, then STOPPED, exit 1 | the purge stops, the .part stays, the hold does not count as purged | free the disk or mend the folder, run purge again |
| a read back failed | RECEIPT NOT WHOLE and the stamp, exit 1 | the .part stays, the hold does not count as purged | look at the disk, run purge again |
| a stamp is REFUSED by pack-receipts | REFUSED line, exit 1 | both files stay | compare the two by hand |
### 14.3 Runbook
To look up a path: unpack PURGE_STAMP.tsv.gz to the screen and search it; search the KILLED files of that stamp too. A KILLED file ends with an error about its end: its rows up to there are good. A receipt made by pack-receipts has the old four columns and no # line; one made by purge has # lines and three columns.

## 15. Safety
- The receipt is open before the first delete, so no delete goes without a place for its line.
- The plain file is removed only after the packed one was synced, unpacked and found equal.
- No rule of what may be held, purged or put back is changed.
- A hold_path is still checked for every HELD row, those from the log too.

## 16. Documents of the tool
| file | holds |
|---|---|
| SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml | this edition |
| tools/cards/tidy_drive.md | to be added by the seat: R17 (small receipts, both names read), H18 (a purged hold not seen as purged), H19 (a killed purge without a receipt) |
| docs/procedures/TIDY_PROCEDURES.md | line 26 gets the new name, by the seat |

## 17. Decisions
| id | decision | options considered | why this one | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1 to D15 | the rows of decisions.toml, in their order | as ASK.md names them | their source lines | as written there | lab owner, 13 and 19 Dec 2026 |
| E1 | gzip level 6 | 1, 9 | the usual middle; the tests of N1, N2 and N4 pass with it | stays 6 | engineering |
| E2 | both whole HOLD writes through a .part | write in place, as today | a kill would leave half a receipt | none for readers | engineering |

## 18. Words used
| word | means |
|---|---|
| plain | an old PURGE receipt, not compressed |
| packed | the same bytes in gzip |
| read back | the new receipt read once to its end, its rows counted |
| set aside | a killed purge's .part renamed to its KILLED name |
| hold folder | _HOLD_TIDY_STAMP on a drive, with the full old paths below it |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| another program opens a plain PURGE file by name: found, tidy_program (testlab/tools/tidy_program/src/readers.py, purge_rows). It does not see a .tsv.gz and gives no error. This corrects row 5 of "Meanings decided" in ASK.md | risk, open until it is mended | ruling 2: before the install, section 13 step 2 | TESTLAB |
| restore after a killed purge: a path already deleted from the hold stops restore with an error, as in the live file; not changed here | risk | another request | lab owner |
| a row of a killed hold that counts as HELD can also be purged, after the same wait | known effect | decided in decisions.toml | - |
| purge time with a flush every 1,000 rows | closed: the test of N1 passed at T3 | - | - |

## 20. Release checklist (ticked with evidence before step 6 of section 13)
- [x] Every section filled or N/A with its reason; every fact with its source: B8
- [ ] Every functional and non-functional requirement has a test that passed: F1 to F10 and N1 to N4 at T3; F11 is open until run_tests.py has run on the staged copy (section 13, step 4)
- [ ] Guards of 12.3 all pass; planted faults caught: killed half-way and the flush passed at T3, 58 of 60 faults caught and 2 named; that the three examples fail on the live file is not on record in state.json
- [x] Proof of meaning: the old columns worked out again from real lines, equal: test_real_first_200000_lines_are_small_and_lose_nothing, T3
- [x] Performance within section 3.2: the test_speed_ and test_real_ tests, T3
- [ ] The live file's sha256 equals the base, or its changes are carried over: section 13, step 1
- [x] Other readers of plain PURGE files searched for: B7, one found
- [ ] tidy_program mended and live, one real hour with rc=0: section 13, step 2
- [ ] Documents of section 16 up to date: section 13, step 5
