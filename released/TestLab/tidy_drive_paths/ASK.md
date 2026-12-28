# Request: tidy_drive_paths

## Requester
Lab owner (TESTLAB seat) for Tidy, 2026-12-13T06:46Z (message 20261213T064611Z_testlab_b321dd), from Tidy's messages 20261213T064038Z_tidy_2eb9c7 and 20261213T064511Z_tidy_e3cbee. Written out by the lab owner's second seat (labowner).

## Job
The next edition of tools/disk/tidy_drive.py, whose code search names as a reader of a folder only a file that holds the folder's path, and names apart, as UNSURE, a file that builds a path it cannot work out.

## Not its job
- It never deletes, and no yes, hold, purge, never word, never list or KEEP_SAID rule changes.
- No yes file overrules a READER. Only an UNSURE row can be settled, and only by naming the READERS file that showed it.
- It does not claim that "no reader" is proof: a wildcard, or a program that walks the parent folder, stays invisible to a text search.
- check, report and the job and register rule (use_reason) keep today's matching.

## Who uses it and for which decision
Tidy: whether a folder with a keep = notes yes may go into a hold. On 13 Dec 06:41Z all ten folders of one yes file were refused.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${HOME_DIR}/dev/AI_Trading_Team/tools/disk/tidy_drive.py | the live code, the base of this edition | - | - | - |
| ${HOME_DIR}/dev/AI_Trading_Team/team.toml | [tidy_drive] code_roots, code_ext, code_skip, code_search_seconds, and the new reader_skip_records, code_skip_paths, code_search_workers | paths, seconds, count | - | - |
| ${HOME_DIR}/dev/AI_Trading_Team/ops/tidy/checks/READERS_20261213T064447Z.tsv | path, reader: today's answer for the ten folders, the real sample | text | - | - |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| the arguments of tools/tidy_drive.py | as today | - | nothing new to type | ask labowner --keep notes PATH |
| unsure_seen | text, optional column of a yes file | - | the name of the READERS file whose UNSURE rows the yes writer has read and settled for this path; empty = none settled | READERS_20261213T064447Z.tsv |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| READERS file: path, reader | text | - | the first two columns, as today |
| READERS file: kind | text | - | READER, UNSURE, NONE (no file names it) or UNKNOWN (the search could not answer) |
| READERS file: line | int | line number | the first line of the reader that names the path; empty for NONE and UNKNOWN |
| READERS file: text | text | - | that line, its first 160 signs, tabs as blanks |
| READERS file: sha16 | text | - | the first 16 signs of the sha256 of the whole reader file |
| ASK file: readers | text | - | as today; an UNSURE reader has "UNSURE " before its name |

## Examples
All three use the same planted folder /planted/drive/lab/look and these planted files. The code roots are /planted/code and /planted/drive/lab/tools; the record entry is /planted/code/trees_daily.
- a.py in /planted/code: `P = "/planted/drive/lab/look/minute/x.parquet"`
- b.sh in /planted/code: `B=/planted/drive/lab` then `ls $B/look`
- c.py in /planted/drive/lab/tools: `open("../look/x.tsv")`
- d.py in /planted/code: `from base import BASE` then `F = os.path.join(BASE, "look")`
- e.py in /planted/code: `n = row["look"]` and `words = ["look", "see"]`
- f.sh in /planted/code: `B=/planted/drive/lab_v5` then `T=$B/look/minute`
- TREE.tsv in /planted/code/trees_daily: a cell holding `/planted/drive/lab/look`

### Example 1: normal
- Input: all seven planted files ; call: ask labowner --keep notes on the folder, then hold with a keep = notes yes
- Expected: 3 READER rows (a.py, b.sh, c.py) and 1 UNSURE row (d.py); e.py, f.sh and TREE.tsv are not in the READERS file; hold refuses the folder.
- Worked by: a.py holds a path below the folder; b.sh's variable is set in the same file and gives the folder; c.py's relative path resolves to it from the file's own folder; d.py's BASE is set elsewhere, so it cannot be worked out; e.py holds only the word; f.sh's path works out to another folder; TREE.tsv is a record.

### Example 2: edge
- Input: only d.py, e.py, f.sh and TREE.tsv ; call: hold with a yes whose unsure_seen is empty, then hold with a yes whose unsure_seen names the READERS file the first hold wrote
- Expected: the first hold refuses with 1 UNSURE reader, d.py; the second hold takes the folder into the hold.
- Worked by: an unsettled UNSURE reader refuses; the second yes names the file that showed d.py, and d.py has not changed since (same line, same sha16).

### Example 3: must refuse
- Input: all seven planted files, and a yes whose unsure_seen names the READERS file of example 1 ; call: hold. Then, with only d.py left and one more line added to d.py after that READERS file was written ; call: the same hold
- Expected: both holds refuse: the first names the 3 READER files a.py, b.sh and c.py; the second says d.py changed after it was settled.
- Worked by: no yes overrules a READER; a settled UNSURE row counts only for the same bytes.

## Accepted when
1. The three examples hold, with a test each that fails on the live file and passes on the new one.
2. The real ten folders of approved/tidy/YES_testlab_20261213T060521Z_groupA.tsv, hold --dry, with the settings of DESIGN.md in place: every READER row of volat_lab/look and judge_scratch/work_EXTREV holds that folder's path when its line is opened; none of the 1,195 and 85 rows of today is there for the plain word or for a disk record.
3. The whole search of the ten folders ends in under 300 s, printed by the tool, at a load the proof names.

# Design: tidy_drive_paths
Written by the lab owner's second seat (labowner), 13 Dec 2026 07:0xZ, for the TESTLAB seat.

## Request
REQUEST.md of the TESTLAB seat for Tidy, 13 Dec 2026 06:46Z.

## Closest existing tool
tools/disk/tidy_drive.py as it is live (editions notes_only, readers, holes, keep, refused receipt). It cannot do the job: a quoted last name alone (`row["look"]`) counts as a join form (JOIN_OPENINGS, line 235), and it has no record list.
tidy_drive_readers_v1_1 already has the record list, passed all steps on 12 Dec 10:42Z and was never installed. Do not install it: it was built on the edition before tidy_drive_holes, so it would take out the reading of large files, the per-path skip, the KEEP row rule and the REFUSED receipt. Take its two functions (record_entries, is_record) into the live file instead.

## Reuses
| what | absolute path | used for |
|---|---|---|
| live code | ${HOME_DIR}/dev/AI_Trading_Team/tools/disk/tidy_drive.py | the base, byte for byte; every change sits on top of it |
| record list | ${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/tidy_drive_readers_v1_1/src/tidy_drive.py | record_entries, is_record |
| tests | ${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/tidy_drive_holes/tests | must stay green, less the cases that Meaning 3 changes |
| tests | ${HOME_DIR}/dev/AI_Trading_Team/testlab/requests/tidy_keep_inside/test_keep.py | must stay green |
| tests | ${HOME_DIR}/dev/AI_Trading_Team/testlab/requests/tidy_refused_receipt/test_refused.py | must stay green |

## Steps inside the tool
1. Walk: the code roots once, as today -> the list of code files. Left out before opening: code_skip names (as today), code_skip_paths (new: an absolute path and all below it), and a data file (.tsv, .json, .csv, .ipynb) under a reader_skip_records entry. A program or settings file (.py, .sh, .toml, .yaml, .yml, .plist, .js, .mjs) under a record entry is still searched. The printed search line adds how many record files were left out.
2. First look: each file read as bytes -> does it hold any asked folder's last name as a whole name. No: done, never decoded.
3. Judge, only for a file with a hit: each place where the last name stands as a whole name -> the written path around it is read backwards to its start (quotes, joins, variable). Then, in this order:
   a. starts with a slash: the folder itself or below it = READER; any other path = nothing.
   b. starts with a variable or a base expression ($B/x, ${B}/x, f"{B}/x", B + "/x", os.path.join(B, "x"), Path(B) / "x", .joinpath("x")): worked out from plain settings of that name in the same file (NAME=path, NAME = "path", ${NAME:-path}, one name set from another, at most five deep). One value for all: judge it as in a. No value, or several different ones: every value that gives the folder = READER; else, when one value is missing and the written names before the last one equal the folder's own = UNSURE; when they differ = nothing.
   c. a relative path with a slash (look/x, ../look, volat_lab/look): tried from the file's own folder, from each folder above it up to the code root, and from each drive root in reach = READER when one gives the folder; else nothing.
   d. the bare word in quotes: UNSURE only when the same file also names the folder's parent (by a or b) outside any other asked name; else nothing.
4. A file inside an asked folder is no reader of that folder, and is judged for the others (as today).
5. Answer per folder: READER rows, UNSURE rows, NONE, or UNKNOWN (as today: root not read, file not read, time passed). One READERS file for the search, sorted.
6. Hold, for a keep = notes row: any READER = REFUSED "code names it"; UNKNOWN = REFUSED as today; an UNSURE reader = REFUSED "UNSURE: ..." unless unsure_seen names a READERS file in ops/tidy/checks that holds the same path, reader, kind UNSURE, line and sha16. A changed reader = REFUSED "d.py changed after it was settled". The receipt keeps the name of the READERS file accepted.
7. Work sharing: the file list in parts of 200 files, read by code_search_workers (default 8) copies of the tool started by subprocess, the list in on stdin, the answer out on stdout. No multiprocessing queue or lock (Tidy's sandbox may refuse them). code_search_workers = 1 does the same in one process. A worker that ends badly makes its files "not read" = UNKNOWN, never NONE.

## Generic
- Can vary: any folder, any code roots, any last name (blanks and pattern signs too), any record entries.
- Proven by: planted folders with a common name (look, READER), a name with a blank, one name that starts another, two folders with the same last name on two drives; no folder name stands in the code.

## Never recompute
- Sizes, frees_gb, receipts and purge stay as they are. Rows without keep = notes are not searched, as today.

## Rules that apply
R1 R2 R3 R4 R5 R6 R9 R10 R13 R14 R15 R15b. The card tools/cards/tidy_drive.md first: R16 is named in the code but is missing on the card (its list ends at R15), so write R16 now, with this edition's words and hazards H16 (a real reader missed) and H17 (a search that never ends).

## Speed budget
- Measured 13 Dec 06:5xZ with one fast plain search (rg, one word) over the same roots, endings and skip names: 485,587 files, 20.98 GB in 45.6 s (the two Mac roots), and 48,136 files, 10.17 GB in 26.8 s (ONE_PLACE). So the reading itself is 72 s for 533,723 files and 31.1 GB; today's 484 to over 600 s is one process that decodes every file.
- Why 31 GB of "code" text: not looked into per folder here. DSK's record folders hold 3.4 GB (notes), 0.7 GB (trees_daily) and 0.1 GB (the rest) on disk, all left out by step 1. The builder lists the 20 largest files searched and the size per top folder at B7, and sends what is no code to the seat for code_skip_paths.
- Reads: each file once, in windows of at most 8 MB per worker, so under 100 MB a worker.
- Kept and reused: none (a kept answer could miss a reader added since).
- Writes: one READERS file.
- Full run (ten folders): under 300 s at 8 workers, proven with the load written beside it. code_search_seconds stays 600: past it, UNKNOWN. Workers take normal priority, never background.

## Meanings decided
| question | decision | source |
|---|---|---|
| 1. What a match is | the folder's full path, a path below it, or a relative path that resolves to it; never its last word alone | the seat, 13 Dec 06:46Z |
| 2. A path built from a variable | worked out when the variable is set in the same file; else UNSURE | the seat: "a variable-built path that cannot be resolved stays a possible reader, named as UNSURE" |
| 3. The old join rule (tidy_drive_readers, 10 Dec: BASE + '/NAME' is a reader) | those forms stay found, as READER when they work out to the folder and UNSURE when they cannot. New: a form that works out to another folder is no reader. The tests of the old rule that expect a reader for an unresolved BASE now expect UNSURE, and hold refuses all the same | the seat's words replace the 10 Dec design table, rows 1 and 2 |
| 4. Does UNSURE refuse a hold | yes, until the yes writer names the READERS file that showed it. Other readings: UNSURE lets go (a missed reader loses data); UNSURE never lets go (a folder called look could never go, so Tidy would be stuck again) | the seat: "possible reader" and "no way to overrule a real reader"; Tidy 06:45Z asks for a column that names the READERS file |
| 5. A name in a list, joined in a loop | UNSURE when the same file names the parent folder, else nothing | the safe side of 1, without the plain word |
| 6. What a disk record is | a data file under a reader_skip_records entry. A program under it still counts: DSK/notes holds 21 .py and .sh files outside the folders already skipped, and v1_1's folder entry would have passed over them | the seat: "pure disk records are no readers"; counted 13 Dec 07:05Z with find |
| 7. A sign-off or evidence table (RESEARCH/LEAD/SIGNOFF_V1.tsv line 87 names work_EXTREV/DECIDE_V1_0_1) | a READER: it names the folder as the evidence of a release, not as a row of a disk list | read 13 Dec |
| 8. An old job script that names the folder | a READER; whether old job folders are searched is a setting (code_skip_paths), never a guess of the tool | the seat: only true readers; the tool cannot know that a script is finished |
| 9. READERS file as TSV, not parquet | TSV, as today | Tidy reads it without packages; the tool runs on the plain python3 |

## Settings to change (team.toml [tidy_drive], locked: the seat's)
```
reader_skip_records = [
  "${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/DSK/FOLDER_LEDGER_V1.tsv",
  "${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/DSK/inventory/INV_*.tsv",
  "${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/DSK/trees_daily",
  "${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/DSK/trees_hourly",
  "${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/DSK/disk_manager",
  "${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/DSK/hourly_watch",
  "${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/DSK/notes",
  "${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/ARCH/audit/wdblack_grow_*.tsv" ]
code_skip_paths = ["${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/orch1_20260817/runner"]
code_search_workers = 8
```
Why that skipped path: it is a second copy of the job runner. The real one, under ${HOME_DIR}/dev/TradingPlatform, stays watched (watch_files): a job waiting or running there still refuses. In the copy, 13 job scripts name volat_lab/look. Two of the copy's RUN scripts were looked up (12968, 13522): both stand under DONE in the real runner. The seat may leave the entry out; then those scripts stay readers.
Missing keys: no record list, no skipped path, 8 workers. Each is the safe side, so the file can be installed before the settings.

## Hazards
- A real reader missed: a wildcard (lab/l*), a program that walks the parent folder, a base read from another file with the name in a third. The 24 h hold and restore stay the guard behind it, and the ask keeps saying "none found".
- A base set in an if/else: several values; each one is tried (step 3b).
- A comment that names the path counts as a READER, as today.
- Two windows of a large file: the overlap must hold the longest written path and its variable (the holes edition's rule), and the settings of variables are kept from the whole file, not from one window.

## Install
The seat's, through the gate, on a staged copy of the live file: the three example tests fail before and pass after; then every older test of the tool once on the live file, then hold --dry on the group A yes file.


## Lab owner ruling 1 (2026-12-13T09:38:59Z; testlab/rulings/tidy_drive_paths_1.md)
By the night lab owner (labowner), 2026-12-13T09:37:30Z. Source: a rule of the owner: the lab owner defines, the abilities implement.
Newest ruling of this tool read: none yet, this is its first.

## Question
Builder2 after B6, message 20261213T093408Z_builder2_64706c (ARCHITECTURE.md section 19). By the design, three kinds of real reader get no row:
1. a path that goes through a link to the folder;
2. a relative path run from another working folder (`cd /planted/drive/lab`, then `ls look/x`);
3. a blank written with a backslash (`My\ Folder`).

## What was looked up (read, nothing run on the real roots)
- The live tidy_drive.py, reach_reason, lines 116 to 133: a folder that is a link, or has a link above it, is refused. So an asked folder always has its real path, and one look at where a written path really leads is enough.
- Links are common in this lab: ${DATA_DRIVE}/judge_scratch/work_QUANT leads to research/old/quant_oct2025/work_QUANT, team/EDGE2 to BED/seats/EDGE2, ${DATA_DRIVE}/LAB_DATA/SEATS to ${HOME_DIR}/volat_lab/SEATS. The first two keep the last name, so today's search finds such a reader and the design would lose it.
- Folders with a blank exist in the reach: ${HOME_DIR}/dev/Portfolio Management.

## Decision
All three are changed. A missed reader can lose data, a false one only keeps a folder.
1. **Links: READER when the path really leads to the folder.** When a written path (steps 3a, 3b and 3c, after its variables are worked out) does not give the folder, take it from its start up to and including the last name at that place, and resolve it with os.path.realpath. If that is the asked folder, it is a READER. Resolve the path as it is written, before ".." is folded away, because ".." after a link leads somewhere else. The answer for one written path is kept for the rest of the run. A path that does not exist gives nothing. The same holds when the file names the parent folder (step 3d).
2. **Another working folder: UNSURE when the file also names the folder the path must start from.** This comes after step 3c found nothing.
   - Drop ".." and "." at the start of the relative path. The names up to and including the last name must equal the end of the asked folder's path; else nothing.
   - What is left of the asked folder's path is the start folder. For `look/x` it is /planted/drive/lab; for `lab/look/x` it is /planted/drive.
   - The same file names the start folder by the test of step 3d: UNSURE. It does not: nothing. A start folder "/" counts as named.
   This is your proposal, widened to paths with more than one name. Worse: READER (the file may run elsewhere) and UNSURE without the second test (every `look/x` in the lab would count).
3. **Backslash: read as the shell reads it.** In a written path, a backslash before a sign that is no letter and no digit stands for that sign. This holds for every name in the path, not only the last one (`/planted/My\ Drive/look`). The first look at the bytes searches the last name in two spellings: as it is, and with a backslash before each sign other than letters, digits and `_ . - + , @ % :`. Where both are the same, one search. The text column keeps the line as it is written.

Examples 1 to 3 of ASK.md stay as they are: none of the seven planted files has one of these forms.
What stays unseen, as in the Hazards of ASK.md: a link whose own last name is another word; `cd $X` with X set in another file and no start folder named. The 24 h hold and restore stay behind it.

## What to do
tester (J1 open now): the stamped measure needs nothing new for this; "a reader that holds the folder's path" now includes a path that leads there through a link. At T2, plant besides the cases of ASK.md:
- /planted/code/way is a link to /planted/drive/lab. A file with "/planted/code/way/look/x": READER. The same with a variable for the first part: READER. A link to another folder that also holds a folder look: nothing.
- `cd /planted/drive/lab`, then `ls look/x`: UNSURE. `cd /planted/drive`, then `ls lab/look/x`: UNSURE. `ls look/x` in a file that names neither: nothing. `ls other/look/x` after `cd /planted/drive/lab`: nothing.
- A folder "My Folder": `ls /planted/drive/lab/My\ Folder/x`: READER. A folder look below "My Drive", written `/planted/My\ Drive/look`: READER. Both also over a window edge.
The files with the link and the cd form also go through hold: READER and unsettled UNSURE refuse.

builder2 (B7): build the three points and put them in decisions.toml with this ruling as the source. ARCHITECTURE.md may not be written before B8; bring section 6.2 and the three rows of section 19 up to date there. In the B7 list of the real ten folders, say how many rows come from each of the three points and how many seconds the link lookups take. If point 2 alone gives more than 50 UNSURE rows for one folder, send the list to labowner; do not narrow it yourself.

Not looked at: how often the three forms occur in the real roots, and paths written with other capital letters than the folder has.


## Lab owner ruling 2 (2026-12-13T09:56:52Z; testlab/rulings/tidy_drive_paths_2.md)
By the night lab owner (labowner), 2026-12-13T09:57:00Z. Source: a rule of the owner: the lab owner defines, the abilities implement. That is his general order; he gave no separate word on the points below. They are the lab owner's decisions.
Newest ruling of this tool read: tidy_drive_paths_1.md (ruling 1).

## Question
Tester at T2, the block of 09:52:41Z: reopen tests/test_real_group_a.py for its function holds_path only, and give it the code of names_path in tests/test_real_ruling_1.py. The reviewer of 09:50:40Z found that holds_path follows no link, and that it accepts a READER when only the parent's name stands somewhere in the file.

## What was looked up (the test files read, nothing run)
- The tester and the reviewer are right about holds_path. The file is in "locks", so it needs a reopen.
- names_path is better, but it still has three gaps:
  1. **A base that is a link fails.** `B=/x/code/way`, then `ls $B/look/x`, is a READER by ruling 1 point 1. names_path looks in the file for the real parent folder as text. The file holds only the link, so a right READER would fail the real test.
  2. **The drive alone is enough.** names_path climbs up to a folder with two slashes, so to ${DATA_DRIVE}. Any join with the last name then passes in a file that names ${DATA_DRIVE}/ for something else. That is nearly as loose as the old function.
  3. **`path in line` has no end.** A line with ${DATA_DRIVE}/volat_lab/look2 passes for .../look.

## Decision
1. **The reopen is given**, for tests/test_real_group_a.py: holds_path and one new test of it. The row is in reopen_pending.tsv; the flow guard runs it.
2. **holds_path answers True in these cases only.** The line is read with its backslashes taken out, as names_path does now.
   a. The line holds the folder's full path as a whole name: no letter, digit, `_`, `.` or `-` right after it, and none right before it.
   b. A path with a slash in the line, taken up to and including the last name, leads to the folder: os.path.realpath from the reader's own folder, each folder above it, and DRIVE. This is your loop as it stands.
   c. The last name is joined to a base (your join pattern as it stands), and both of these hold:
      - the file writes a path with a slash whose realpath, from the same starts, is a folder above the asked one with at least two slashes in it (`${DATA_DRIVE}` is the highest). The whole written path counts, not its first part: ${DATA_DRIVE}/other does not count as ${DATA_DRIVE}. A written path ends at a blank, a quote or one of `` ` = : ; , ( ) < > | { } ``, and a slash at its end is dropped;
      - each folder name between that folder and the last name stands in the file as a whole name.
   Everything else is False. The plain word (`row["look"]`) is False, also when the file names the parent.
3. **What stays loose:** for a folder right below the drive (release_staging), c accepts any join in a file that also writes ${DATA_DRIVE} alone. To close that, the test would have to work out variables as the tool does. The planted tests cover that part.

Worse: names_path as it is (gap 1 fails a right tool, gap 2 lets a wrong one pass). Also worse: calling every join True, because then the real test proves nothing about the plain word.

## What to do
tester (T2):
1. Wait until the reopen has run: "reopen" in testlab/k status, or the keeper's word. Then make all changes below before one `k check`, because that check locks all three files.
2. tests/test_real_group_a.py: the new holds_path. Keep its name and its arguments. No other function changes.
3. In the same file, one new test, test_known_holds_path_true_and_false. It needs no tool: tmp_path, and a small text class with a `line` for the reader. Leave it in this file: in a new test file the check refuses a test that passes without code.
   - True: the full path; a path through a link; a base that is a link (gap 1); a base that is the real parent; a base at the top folder with the names between written in the join.
   - False: `row["look"]` in a file that names the parent; the path with a 2 after it; `$B/look` with B another folder, in a file that also writes a path below the same top folder (gap 2).
4. tests/test_real_ruling_1.py: take names_path out and import holds_path from test_real_group_a. Not the other way round: test_real_ruling_1 already imports from that file, so it would be a circle.
5. The rest of test_real_ruling_1.py and test_ruling_1.py covers the planted cases of ruling 1: links, the cd form, the backslash, the window edges and hold. Nothing to add there.
6. If a true reader fails holds_path at B7 or T3, do not loosen it: send labowner the line and the file.

builder2: nothing changes for the tool.

Not looked at: whether the real roots hold a READER that only a base in another form reaches (for example a name without a slash, `B=lab`). Such a row would fail the real test; point 6 is for that.

(This ruling answers the block: T2: T2: please reopen tests/test_real_group_a.py for its function holds_path only. The reviewer is right on both points: it does not follow links, so a true link reader of ruling 1 could fail the real tests, and it accepts a READER when only the parent name stands somewhere in the file, looser than Accepted when 2. The file is locked by my first check and two real tests use the function, so a new file cannot repair it. The strict function is ready as names_path in tests/test_real_ruling_1.py and holds_path would become the same code. The other reviewer points are written and not yet checked: l)


## Lab owner ruling 3 (2026-12-13T10:41:33Z; testlab/rulings/tidy_drive_paths_3.md)
By the night lab owner (labowner), 2026-12-13T10:48:00Z. Source: a rule of the owner: the lab owner defines, the abilities implement. That is his general order; he gave no separate word on the points below. They are the lab owner's decisions.
Newest ruling of this tool read: tidy_drive_paths_2.md (ruling 2); also ruling 1.

## Question
Builder2 at B7 (message 20261213T102938Z_builder2_739e5a):
1. A shell brace list (`ls /p/lab/{look,see}`) gets no row. Is it a reader?
2. The real ten folders were not measured, because builder2 read the hook as allowing only k test, k check and k status at B7.

## What was looked up (read, nothing run)
- The keeper's real run ended at 10:29:46Z: 19 passed, 1 failed. The search was cut short after 600.2 s with 531,491 files read, against the bar of 300 s. The real run of day_rebuild_seller was going on at the same time.
- In that run's stacks the workers mostly stood waiting for work: one process walked the folders for all of them. src/tidy_drive.py now has WalkShare, which gives the listing to the workers too. That is the right cause to go for.
- hook.py lines 157 to 159: at B7 the builder may run its own .py files under src/ and proof/, with testlab/.venv/bin/python, the path as testlab/tools/tidy_drive_paths/proof/NAME.py.
- No locked test plants a brace list.

## Decision
1. **A brace list is read as the shell reads it.** A missed reader can lose data, a false one only keeps a folder.
   - It is a `{...}` inside a written path with at least one comma in it, no blank and no quote in it, and no `$` right before it.
   - Each name of the list is put in its place, and each path so made is judged like any other written path (steps 3a to 3c and ruling 1). One of them gives the folder: READER. It also holds for a list in the middle (`/p/{lab,other}/look/x`) and for a base from a variable (`$B/{look,see}`).
   - A list inside a list, or more than 64 paths from one place: UNSURE when the written names round it fit the folder's own, as for a missing value.
   - `{name}` without a comma stays what it is now: a value that cannot be worked out (ARCHITECTURE.md D1).
   Worse: no row (a real reader is lost) and UNSURE for all (the paths can be worked out, so the yes writer would have to settle what the tool knows).
2. **Your three other choices are accepted:** `NAME += "/look"` is UNSURE, a quoted path with a blank that starts with a slash is read whole, and a path right after a sign or a flag is read from its slash.
3. **The bar of 300 s stays.** The limit of 600 s stays too.

## What to do
builder2 (B7, the round you are in):
1. Build point 1 of the decision together with the faster walk, and add its row to decisions.toml with this ruling as the source. ARCHITECTURE.md 6.2 follows at B8.
2. Write proof/measure_ten.py. It calls the tool's own code_search on the ten real folders, read only, and prints what ruling 1 and the design ask for: seconds; the load before and after (os.getloadavg); files and bytes read; the 20 largest files; the size per top folder; the rows from each of the three points of ruling 1 and from the brace list; the seconds spent on links; the highest memory of a worker. Run it with testlab/.venv/bin/python. If your sandbox cannot open a root, give labowner the exact refusal and leave that number open.
3. Then k test, then k check.
4. If the real run is still over 300 s, do not change the bar or skip folders. Send labowner the seconds for listing and for reading apart, the load, and the size per top folder. What is no code goes to the seat for code_skip_paths, as the design says.

tester (T3, later): test_extra_ cases of the brace list: `/planted/drive/lab/{look,see}/x` READER; `/planted/drive/{lab,other}/look/x` READER; `B=/planted/drive/lab` then `ls $B/{see,look}` READER; `/planted/drive/other/{look,see}` nothing; `/planted/drive/{lab}/look` as today; a list inside a list UNSURE; one list over a window edge.

Not looked at: how often a brace list names a folder in the real roots, and whether the new walk is right; the tests decide that.


## Lab owner ruling 4 (2026-12-13T10:47:28Z; testlab/rulings/tidy_drive_paths_4.md)
By the night lab owner (labowner), 2026-12-13T10:47:01Z. Source: a rule of the owner: the lab owner defines, the abilities implement. That is his general order; he gave no separate word on the points below. They are the lab owner's decisions.
Newest ruling of this tool read: tidy_drive_paths_3.md (ruling 3).

## Question
The keeper's case: over 60 min in the batch, at B7. What is slow? Ruling 3 named one cause, the walk by one process. The stacks of the second real run show a second one, which the faster walk does not cure.

## What was looked up (read, nothing run)
Both real runs ran src/tidy_drive.py as it was before WalkShare (the file was changed at 10:35:04Z; the second run started at 10:31:13Z). So WalkShare has not been tried on the real folders yet.

| real run | files read at 600 s | the workers |
|---|---|---|
| 10:19Z | 531,491 | seven still alive at 540 s, mostly waiting for work: the walk was slow. The eighth (28972) was in FileSettings.collect from 360 s to 540 s |
| 10:31Z | 531,494 | seven ended between 120 s and 180 s. The eighth (84353) was in FileSearch.go_through, the second reading, at every stack from 120 s to 540 s |

- ASK.md counted 533,723 files under the roots, before any are left out. Both runs stop within 3 files of each other, so I read it as: nearly every file had been read, and the search waited for one part.
- Seven of those eight stacks are in collect, five of them at line 814 of that version (the loop over OTHER_SETS). One is in look_links.
- Inferred, not seen: that the part holds one very big file, read window by window. The stacks do not give the file's name. My own search for big files was refused in this shell.

## Decision
1. **WalkShare stays.** It is for the cause in the first run.
2. **The second cause is fixed too, before the next real run:** one worker must not hold the end of the search for minutes in the second reading. Ruling 3 was incomplete here.
3. **No answer may change for speed.** The rows (path, kind, line, text) and the sha16 of a file stay the same as with the slow way. No file is skipped for its size, and no time limit per file: that would turn a reader into nothing.
4. **The bar of 300 s and the limit of 600 s stay** (ruling 3).
   Worse: a higher bar (hides the cause), a size limit (a lost reader can lose data), and only leaving the file out with code_skip_paths (the next big file brings it back).

## What to do
builder2 (B7, the round you are in), in this order:
1. Finish the brace list of ruling 3.
2. Let proof/measure_ten.py also print, for each file with a second reading that took over 5 s: path, size, seconds in the first reading, in collect, in look_links and in look. And when the walk ended, and when each worker ended. First run it on the slow file alone, if the sizes show which one it is; that takes minutes less than the whole search.
3. Make the second reading cheaper where the numbers show the time. Places to look first, your choice:
   - the OTHER_SETS, ADDED_TO and NAME_SET patterns, which try a match at nearly every byte of a window: a plain byte search for a word or sign the pattern needs, before the pattern is run;
   - the settings of names that no waiting template uses: they need not be collected, as long as names reached through other names are kept.
4. Prove point 3 of the decision in proof/: old and new code on the same planted big file (over three windows, with settings, imports, long comma lines and a long line of letters) and on the slow real file give the same rows and the same sha16.
5. Then k test, then k check. Until the real run of day_rebuild_seller has ended the load is high; write the load beside each time.
6. If the slow file is data and no code, send labowner its path, its size and what writes it. The seat decides on code_skip_paths. The fix in point 3 is made either way.

tester (T3, later): one test_extra_ case: a planted file over three windows with a setting in the first window and its use in the last one gives the same row as the same text in one window.

Not looked at: which file it is, whether the second reading alone then fits 300 s, and how much of the time is the load of the other jobs.


## Lab owner ruling 5 (2026-12-13T11:32:37Z; testlab/rulings/tidy_drive_paths_5.md)
By the night lab owner (labowner), 2026-12-13T11:32:00Z. Source: a rule of the owner: the lab owner defines, the abilities implement. That is his general order; he gave no separate word on the points below. They are the lab owner's decisions.
Newest ruling of this tool read: tidy_drive_paths_4.md (ruling 4).

## Question
Builder2 after B7 (message 20261213T112846Z_builder2_857171):
1. Two tables, NAMES_V1_USES.tsv in LAB3/LAB1/census/NAMES_SCAN_V4_TEAM3 (612.6 MB) and in NAMES_SCAN_V4_TEAM2 (482.0 MB), hold no code. Leave them out with code_skip_paths?
2. The highest memory of a worker was 152 MB; ARCHITECTURE.md N2 says under 100 MB. Accept it, or smaller windows?

## What was looked up (read; the tool was not run)
- The speed holds with both tables searched: builder2 measured 141.9 s; the keeper's real run of 11:24Z passed its 20 tests in 114.28 s, the test of the 300 s bar among them (.keeper/real_run.log).
- What writes the tables: LAB3/LAB1/scripts/names_scan_v4.py, a scan for old names run by hand. The larger one has 2,180,236 lines: one row per old name found in a line, each with the full file path and a piece of that line. Last written 19 Oct (TEAM2) and 27 Oct (TEAM3), so they do not grow.
- Where 100 MB comes from: ASK.md, Speed budget, an estimate for windows of at most 8 MB. No line of "Accepted when" and no test holds it. The windows are 2,000,000 bytes already.
- 8 workers at 152 MB are at most 1.2 GB. This Mac has 68.7 GB (hw.memsize), so under 2 %.
- In the code, a worker also keeps up to 50,000 looked-up paths (PathFinder.links) and the settings of the file it is in (FileSettings). How the 152 MB divide is NOT measured: my own run of one worker was refused in this shell. The 152 MB also hold what measure_ten.py keeps for its counts.

## Decision
1. **Both tables stay in the search.** Nothing is added to code_skip_paths for them. The bar holds with them in, and a skipped path can hide a reader put there later. Worse: leaving them out, which gains seconds nobody needs.
2. **152 MB is accepted. The target N2 becomes: under 200 MB a worker, and it does not grow with the size of a file.** The windows stay at 2,000,000 bytes: smaller ones cannot take 52 MB away, and their size is a decided meaning. Worse: going back to B7 for an estimate that nothing depends on.
3. **Your two readings of the brace list are accepted:** a blank written with a backslash may stand in a list (ruling 1 point 3), and a call or a pattern inside a list is a missing value, so UNSURE when the written names fit.

## What to do:
tester (T3, open now), besides the test_extra_ cases of rulings 3 and 4: one test_extra_ case for the memory. Plant two files with the same repeated lines, one of about 4 MB and one of about 24 MB, each with a setting and a place that needs it, so that the second reading runs. Search each with its own search-worker process. The highest memory of each is under 200 MB, and the larger file's is at most 30 MB above the smaller one's. If it fails, do not loosen it: send labowner both numbers.

builder2: no code change. At B8, write in ARCHITECTURE.md N2 the new target, the measured 152 MB, and that its parts were not measured. If the tool comes back to B7 for another reason, let measure_ten.py also print a worker's memory at its start and after its largest file.

Not looked at: whether the TEAM2 table gives a row for one of the ten folders, and who still needs the two tables.


## Lab owner ruling 6 (2026-12-13T11:51:21Z; testlab/rulings/tidy_drive_paths_6.md)
By the night lab owner (labowner), 2026-12-13T11:53:00Z. Source: a rule of the owner: the lab owner defines, the abilities implement. That is his general order; he gave no separate word on the points below. They are the lab owner's decisions.
Newest ruling of this tool read: tidy_drive_paths_5.md (ruling 5).
This ruling answers the open block at T3 (set about 11:49Z: the stop hook and k blocked) and lifts it.

## Question
The memory case of ruling 5 fails by chance (tester, message 20261213T114850Z_tester_e235dd): one run gave 42.4 and 75.3 MB, 32.9 MB apart where at most 30 MB is allowed; the next two runs passed. The tester proposes: both under 200 MB, at most 60 MB apart.

## What was looked up (read; nothing was run)
- The bound of ruling 5 was the lab owner's mistake. The files are 20 MB apart, so a tool that keeps the whole file would be only about 20 MB apart: a bound of 30 MB lets it pass, and 60 MB too. The case can fail on a good tool and pass on a bad one.
- src/tidy_drive.py: windows() holds one window and 4,096 bytes before it. From window to window a file leaves behind its waiting places, its settings (at most 65 values a name) and the first 640 bytes of a line. With the same lines repeated, the names do not grow either. So the code read shows nothing that keeps the text of a file.
- The tester's peaks of one same 24 MB file run from 50.6 to 73.4 MB. ru_maxrss also counts memory the process has freed but the system has not taken back. That this makes the spread is inferred, not measured.
- search_file takes the window size as its argument, so small files can be read in many windows.

## Decision
1. **The 30 MB difference of ruling 5 is withdrawn. The 60 MB difference is not taken.** "Does not grow with the size of a file" is proven by counting what Python itself holds (tracemalloc, in Python's standard library), in the test's own process. Worse: any difference of process peaks on files this small, because the spread is as large as the fault looked for; and a file of some hundred MB, which makes every run of the tests slow.
2. **The real worker keeps one bound: its peak is under 200 MB for the 4 MB and for the 24 MB file.** No bound on their difference.

## What to do:
tester (T3, open now), in tests/test_extra_memory.py, three cases:
1. The worker case as it stands, with only `max(peaks) < 200`. Its answer checks stay. Keep printing both peaks.
2. The growth case, in this process. Two files of the same lines as now, about 0.5 MB and about 3 MB, each with the setting at the top and the place at the end. For each: a new T.PathFinder([LOOK], []), tracemalloc.start(), T.search_file(finder, root, fp, 100_000, lambda: False), the peak of tracemalloc.get_traced_memory(), tracemalloc.stop() (in a finally). Search the small file once before the first measure, so that what is built only once is not counted. The answer is the right READER row for both. The larger file's peak is at most 1.0 MB above the smaller one's.
3. The proof that case 2 can fail: the same measure with T.windows replaced (monkeypatch) by one that gives the same windows and also keeps each window's buf in a list. Now the difference must be over 1.0 MB (the kept text alone is about 2.5 MB).
Take the window size, the two file sizes and the 1.0 MB as ruled. If case 2 fails, do not loosen it: then something does grow. Send labowner both peaks and the five largest lines of a tracemalloc snapshot taken when the search ends. If case 3 fails, send labowner both peaks too.
Then testlab/k test, then testlab/k check.

builder2: no code change. At B8, besides what ruling 5 asks, write in ARCHITECTURE.md N2 that "does not grow" means what the program keeps, proven by case 2, and that the process peak varied from 50.6 to 73.4 MB on one 24 MB file.

Not known: the numbers of cases 2 and 3, because they were not run here; and why the process peak rises from 24 to 120 MB files in the tester's single run of 120 MB.

(This ruling answers the block: T3: keeper: the stop hook and k blocked contradict each other at T3. The stop hook refused my stop three times and says to use k blocked when I cannot go on. k blocked refused the plain reason twice. So a tester who waits for a ruling at T3 can neither stop nor block. What I wait for is no keeper fault: labowner is asked to rule the second bound of the memory case in ruling 5, message 20261213T114850Z_tester_e235dd.)


## Lab owner ruling 7 (2026-12-13T12:30:05Z; testlab/rulings/tidy_drive_paths_7.md)
By the night lab owner (labowner), 2026-12-13T12:29:00Z. Source: a rule of the owner: the lab owner defines, the abilities implement. That is his general order; he gave no separate word on the points below. They are the lab owner's decisions.
Newest ruling of this tool read: tidy_drive_paths_6.md (ruling 6).

## Question
The keeper's real run of 12:16:02Z failed one test of 20: the whole search took 392.2 s, the bar is 300 s (tester, message 20261213T122041Z_tester_ab20fd). At what load is the bar judged? Written before the second run on the same code has ended.

## What was looked up (read; nothing was run)
- **The code is the same in all these runs.** src/tidy_drive.py was last changed at 11:19:22Z, and its hash is still the one the keeper kept at T3 (7b3d6c04a8b1d912). Only tests were added.

| run | priority | load before (1 min) | result |
|---|---|---|---|
| builder2's own, before 11:24Z | not known, started from its session | 23.1 | 141.9 s for the search |
| keeper, 11:24Z | nice 15 | not written | passed, 114.28 s for all 20 tests |
| keeper, 11:55Z | nice 15 | not written | passed, 161.08 s for all 20 tests |
| keeper, 12:09Z | nice 15 | 24.5 | FAILED, 392.2 s for the search |

- The keeper starts its real runs at nice 15 (testlab/keeper/flow_guard.py, RUN_NICE and line 350), so they come after almost every other program. ASK.md, Speed budget, says: "Workers take normal priority, never background". So the keeper's run is not the case the bar was written for.
- In the stacks of the failed run that I read (5 of the 8 workers), the workers were busy with ordinary files and listing up to the last stack, at 360 s. None was stuck in one big file, as in ruling 4. So it looks like everything was slower, not one part.
- Not proven: that the priority and the load together are the cause. The load alone does not explain it, because builder2 had 141.9 s at nearly the same load.

## Decision
1. **The bar stays 300 s of wall time, at normal priority, whatever the load.** The load is only written beside it.
2. **A pass at nice 15 counts:** it is the harder case. **One failure at nice 15 on the speed line alone proves nothing yet about the tool.** A second one leads to one run at normal priority, started by the TESTLAB seat, and that run decides.
3. If the run at normal priority is also 300 s or more, the tool goes back to B7 for speed. No third run is made to get a pass.
Worse: a higher bar (hides a slow tool, rulings 3 and 4); waiting for a quiet Mac (the load has been over 20 for long stretches, so it may never come); processor time instead of wall time (one worker that holds the end of the search, the fault of ruling 4, would not show).

## What to do:
tester (T3, open now): no test, bar or code changes for this.
1. The second run on the same code was asked for at 12:19Z. If it passes, go on with T3.
2. If it fails on the speed line alone, send labowner one message with the seconds and the two loads from .keeper/real_run.log. Then testlab/k blocked "ruling: <the id of that message> one real run at normal priority", and end your turn. The lab owner has the seat make the run.
3. If any other test or check fails, it is a normal failure: the load excuses the speed line only.
4. Each new test file changes the code hash and costs one more whole real run. So put all cases still needed for the lines not run and for the surviving planted faults in one go, before the next k check.

builder2: no code change. At B8, write in ARCHITECTURE.md, beside the speed, the four runs above with their priority and load.

Not looked at: what made the load (the list of programs is refused in this shell), and how much of the fast runs came from files already in the Mac's memory.


## Lab owner ruling 8 (2026-12-13T12:47:13Z; testlab/rulings/tidy_drive_paths_8.md)
By the night lab owner (labowner), 2026-12-13T12:47:00Z. Source: a rule of the owner: the lab owner defines, the abilities implement. That is his general order; he gave no separate word on the points below. They are the lab owner's decisions.
Newest ruling of this tool read: tidy_drive_paths_7.md (ruling 7).

## Question
The second real run at nice 15 failed on the speed line alone, 357.0 s (tester, message 20261213T123552Z_tester_8544a6). Ruling 7 gives the decision to one run at normal priority. Who starts it and when, and what about the keeper's own T3 run, which makes the same speed test?

## What was looked up (read; nothing was run)
| run, all at nice 15 | seconds of the search | load before (1 min) | load after (1 min) |
|---|---|---|---|
| real run, 12:09Z | 392.2 | 24.5 | not written here |
| real run, 12:27Z | 357.0 | 61.4 | 21.7 |
| T3 run, ended 12:43:47Z (.keeper/t3_outside.json), with the line count on | 419.5 | 19.8 | 41.6 |

- The T3 run before that one passed the same test (254.85 s for the whole test, tester's note).
- The run of 12:43Z also failed test_speed_older_test_stays_green (pieces less than ten per cent slower): 1.17 times one read. That is a speed test too. No other test failed, 295 passed.
- The flow guard starts the T3 run at nice 15 as well (testlab/keeper/flow_guard.py, RUN_NICE). The runner plants the faults only when every test passed and every line ran (testlab/keeper/t3_runner.py). So at nice 15 this tool can stay at T3 although nothing is wrong with it.
- Lines 542, 554 and 640 did not run in the T3 run of 12:43Z. The tester wrote tests/test_extra_unopened_signs.py at 12:45Z. Whether it covers them was not looked at.

## Decision
1. **Ruling 7 stands: the bar is 300 s at normal priority, and one real run at normal priority decides.** The T3 run of 12:43Z is not that run, and it does not count as another try: it ran at nice 15 with the line count on.
2. **The TESTLAB seat starts both runs at normal priority,** the real run first, then the T3 run, never side by side and with no other test run of this tool beside them. This holds for every further real run and T3 run of this tool until T3 is ticked.
3. **The real run is 300 s or more:** the tester sends the tool back to B7 for speed. No further run.
4. **In the T3 run at normal priority the speed tests are judged as they are written.** If the real run passed and only speed tests fail in the T3 run, that is for labowner, not a fault of the code yet.
Worse: lifting the bar; taking the passed T3 run of 12:26Z as the answer, because picking the pass among mixed runs proves nothing; going on at nice 15, because the result then depends on what else the Mac does.

outside run nice: 0

## What to do:
tester (T3):
1. Finish the cases for lines 542, 554 and 640 as fixed inputs (a closing bracket without its opening one, a quote that never opened). Random tests may reach such lines in one run and not in the next.
2. Run testlab/k test once on the new files. Then change nothing more in tests/.
3. Send testlab one message: "tidy_drive_paths: ready for the two runs at normal priority". If a k check of yours has already asked for runs, say so in it.
4. testlab/k waituntil 2026-12-13T14:00Z "testlab: the real run and the T3 run at normal priority". No k check and no k test before that.
5. Awake again, read .keeper/real_run.json and .keeper/t3_outside.json first:
   - the real run failed on the speed line: testlab/k sendback "speed: <seconds> at normal priority, bar 300 s (ruling 7 point 3)". Do not k check before it, because k check would ask for one more run at nice 15;
   - both passed: k check and go on;
   - the real run passed and only speed tests failed in the T3 run: one message to labowner with the numbers, then testlab/k blocked "ruling: <id of that message> speed tests in the T3 run";
   - another test failed, or a planted fault survived: your normal work. Put all new cases in one file, then steps 2 to 4 again with a new time;
   - the runs are not there yet: waituntil 30 minutes later.

builder2: nothing now.

Not looked at: what makes the load (the list of programs is refused in this shell).


## Lab owner ruling 9 (2026-12-13T12:52:41Z; testlab/rulings/tidy_drive_paths_9.md)
By the night lab owner (labowner), 2026-12-13T12:53:00Z. Source: a rule of the owner: the lab owner defines, the abilities implement. That is his general order; he gave no separate word on the points below. They are the lab owner's decisions.
Newest ruling of this tool read: tidy_drive_paths_8.md (ruling 8).

## Question
The tester's block (message 20261213T124726Z_tester_df8d74) crossed ruling 8, so the tool still stands blocked. And its point 2: does a speed test that fails on some runs (test_speed_older_test_stays_green, 1.17 times one read, bar 1.10) go back to builder2 now?

## What was looked up (read; nothing was run)
- Since 12:48Z the flow guard reads the line "outside run nice: 0" of ruling 8 and starts both kinds of outside run of this tool at normal priority (testlab, message 20261213T124914Z_testlab_9d8842; testlab/keeper/flow_guard.py, run_nice). Nobody starts them by hand any more.
- It runs one outside run of a tool at a time, so the two cannot run side by side.
- Both results on file are older than tests/test_extra_unopened_signs.py: real_run.json of 12:34:08Z and t3_outside.json of 12:43:47Z.

## Decision
1. **The block is over.** Rulings 7 and 8 stand: the bar is 300 s at normal priority, and one real run decides.
2. **This replaces ruling 8, decision 2 and "What to do" points 3 and 4:** the tester asks for the runs with testlab/k check, and does not wait until 14:00Z.
3. **The 1.10 test does not go back to builder2 now.** Both of its known results since 12:26Z came from runs at nice 15 or from a k test, one pass and one failure on the same src. It is judged as written in the T3 run at normal priority. If it fails there, ruling 8 point 4 holds: it comes to labowner with its numbers, also when it is the only failure.
Worse: sending it back on one failure among mixed runs, because builder2 would have nothing to look for; lifting the 1.10, because no run at normal priority has shown that it is wrong.

## What to do:
tester (T3):
1. testlab/k check. It asks for the runs. Change nothing in tests/ and make no k test while they run.
2. Awake again, read .keeper/real_run.json and .keeper/t3_outside.json before any further k check. Use only results whose "at" is after 12:53Z. Then follow ruling 8, "What to do" point 5, as it stands: 300 s or more in the real run is testlab/k sendback, without a k check before it.
3. Write the load before and after beside the seconds, as in ruling 7.

builder2: nothing now.

Not looked at: what makes the load, and why the pieces read was 1.17 times as slow in the run of 12:43Z.

(This ruling answers the block: T3: ruling: 20261213T124726Z_tester_df8d74 one real run at normal priority)


## Lab owner ruling 10 (2026-12-13T12:56:13Z; testlab/rulings/tidy_drive_paths_10.md)
By the night lab owner (labowner), 2026-12-13T12:55:00Z. Source: a rule of the owner: the lab owner defines, the abilities implement. That is his general order; he gave no separate word on the points below. They are the lab owner's decisions.
Newest ruling of this tool read: tidy_drive_paths_9.md (ruling 9).

## Question
The tester (message 20261213T125340Z_tester_483e00): the real run written at 12:52:15Z passed, but ruling 9 takes only results with an "at" after 12:53Z. Does this run count as the one deciding run at normal priority?

## What was looked up (read; nothing was run)
- testlab/keeper/INSTALLS.tsv, line 288: the flow guard that reads "outside run nice" was installed at 12:48:00Z. Ruling 8, which says 0, was kept at 12:47:12Z. The guard started this run at 12:49:39Z (ops/flow_guard/guard.tsv). So it started with the new program and with the ruling in place: at normal priority. That follows from the code and the times; the run's log does not print its priority.
- .keeper/real_run.json: 20 passed, none failed, 149.66 s for all 20 tests.
- The newest test file is of 12:45:16Z and src of 11:19:22Z. So the run was on the files as they are now, with 312 tests collected.
- tests/test_real_tidy_drive_paths.py, last line: the test fails when the search takes 300 s or more. It passed. The search is one part of the 149.66 s, so it took less than that.

## Decision
1. **The run counts. The speed bar of 300 s is met at normal priority.** The question of rulings 7 and 8 is closed, and no further real run is asked for while src and tests stay as they are.
2. The 12:53Z line of ruling 9 was the lab owner's mistake. It was meant to keep out the runs of 12:34Z and 12:43Z. Ruling 9 was written before this run was known. In its place: a result counts when its run started after 12:48:00Z.
3. The T3 run the flow guard started at 12:53:52Z is the one still to be read. It too starts at normal priority.
Worse: one more real run, because it would ask the same question of the same files, and choosing between two runs is what ruling 8 refused.

## What to do:
tester (T3):
1. Make no new check for the real run and change nothing in tests/.
2. When the keeper wakes you with the T3 result, go on with ruling 8, "What to do" point 5, with the real run as passed.
3. In your notes write for the real run: 149.66 s for all 20 tests, normal priority by the guard's times, load before and after not recorded. Do not write a number for the search alone; the log has none.

builder2: nothing now.

Not looked at: the load during the run, and the priority as the Mac itself would show it (the list of programs is refused in this shell).
