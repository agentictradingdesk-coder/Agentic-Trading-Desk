# ARCHITECTURE: tidy_drive_paths V1.0 (Builder 2, 2026-12-13; status: BUILT and tested, not installed)

Source of every fact: src/tidy_drive.py (sha16 7b3d6c04a8b1d912), ASK.md (request, design and the lab owner's rulings 1 to 10), SCOPE.md, answers.toml, decisions.toml, and the keeper's results in .keeper/ (t3_outside.json, real_run.json, state.json). "Today" is the live tools/disk/tidy_drive.py; "v1_1" is testlab/tools/tidy_drive_readers_v1_1/src/tidy_drive.py.

## 1. Identity
| field | value |
|---|---|
| tool | tidy_drive_paths: the next edition of tools/disk/tidy_drive.py |
| version | V1.0 of this edition, after tidy_drive_holes, the KEEP row rule and the refused receipt |
| area | lab program, tools/disk (card tools/cards/tidy_drive.md, level C) |
| owner seat | TESTLAB seat |
| reviewers | the keeper's reviewer at each step, the tester at T2 and T3, a fresh agent at X1 |
| status | built at B7, tested at T3; the live file is unchanged until the seat installs this one |
| asked by | the lab owner for Tidy, 2026-12-13T06:46Z (ASK.md, Requester) |
| related | tools/disk/tidy_drive.py (the base); v1_1 (two functions taken); testlab/tools/tidy_drive_holes/tests (older tests) |

## 2. Purpose and scope
### 2.1 The question it answers
Which code files name this folder by its path, and which ones build a path that may be this folder. In the live file a quoted last name alone counts as a reader, so a folder called look can never go.
### 2.2 What it does NOT do
See SCOPE.md "Not its job". It never deletes; no yes overrules a READER; "no reader" is never proof; check, report and use_reason keep today's matching (class NameFinder).
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| Tidy | ask with --keep notes, then hold | the ASK file, the READERS file, the printed lines |
| the yes writer | opens each UNSURE row's file at its line, then names the READERS file in unsure_seen | the READERS file |
### 2.4 Done means
ASK.md, Accepted when:
1. The three examples hold: proven at T3, receipt .keeper/t3_outside.json (test_known_example1, test_known_example2, test_planted_example3).
2. On the real ten folders every READER row of volat_lab/look and judge_scratch/work_EXTREV leads to its folder, and none is a disk record: proven at T3, receipt .keeper/real_run.json. The test calls code_search with the settings of ASK.md, not hold --dry, because hold would write into the live ops/tidy.
3. That search ends in under 300 s: proven at T3, receipt .keeper/real_run.json (section 12.5).

## 3. Requirements
### 3.1 Functional
| id | the tool must | test |
|---|---|---|
| F1 | call a file READER when a written path in it gives the folder or a path below it | test_known_example1, test_known_every_written_form, test_property_every_way_to_write_one_path |
| F2 | call it UNSURE when the path is built from something it cannot work out and the written names fit | test_known_example1 (d.py), test_recount_variable_paths |
| F3 | never count the last name alone, a longer name, or a path that gives another folder | test_known_example1 (e.py, f.sh), test_known_a_name_that_starts_another |
| F4 | leave out data files under a record entry and count them; still search programs there | test_known_records_skip_data_files_only |
| F5 | leave out code_skip_paths and all below them | test_known_code_skip_paths_leave_out_all_below |
| F6 | write kind, line, text and sha16 beside path and reader | test_known_first_line_of_the_kind_text_and_sha16 |
| F7 | refuse a hold for a READER, whatever unsure_seen says | test_planted_example3 |
| F8 | refuse a hold for an UNSURE reader unless it is settled by the same path, reader, kind, line and sha16 | test_known_example2, test_planted_a_row_that_differs, test_planted_every_unsure_reader_must_be_settled |
| F9 | give the same rows with 1 worker and with 8, and with any window size | test_known_one_worker_and_eight, test_property_any_window_size |
| F10 | give UNKNOWN, never NONE, when a worker ends badly or a file is not read | test_planted_workers_that_end_badly, tests/test_extra_workers.py |
| F11 | leave everything else as today | tests/test_older_editions.py: the older tests, less the cases Meanings 1 to 3 change |
| F12 | follow links, find a path run from another working folder, read a backslash as the shell does (ruling 1) | tests/test_ruling_1.py, tests/test_real_ruling_1.py |
| F13 | read a shell brace list as the shell does (ruling 3) | tests/test_extra_rulings_3_4.py |
### 3.2 Non-functional
| id | need | target | measured |
|---|---|---|---|
| N1 | speed | the real ten folders in under 300 s of wall time with 8 workers at normal priority, whatever the load (ruling 7) | met; every run in section 12.5 |
| N2 | memory of a worker | under 200 MB, and it does not grow with the size of a file (ruling 5; the first estimate was 100 MB) | 152 MB, the highest of a worker in proof/measure_ten.py (ruling 5); how it divides was not measured. See below |
| N3 | disk written per run | one READERS file, as today | by design |
| N4 | cores | 8 workers at normal priority (ASK.md, Speed budget) | code_search_workers |
| N5 | same output every time | rows sorted by path then reader, whichever worker ends first | F9's tests |
| N6 | availability | N/A: a command, not a service | - |

"Does not grow" (N2) means what the program itself keeps, not the process peak (ruling 6):
- Python's own count (tracemalloc) for a 3 MB file is at most 1.0 MB above the count for a 0.5 MB file: proven at T3, receipt .keeper/t3_outside.json (tests/test_extra_memory.py; a second test there shows that this count sees a search which keeps the text).
- A worker's peak stays under 200 MB on a 4 MB and a 24 MB file: proven at T3, receipt .keeper/t3_outside.json. That peak is no measure of growth: on one same 24 MB file it varied from 50.6 to 73.4 MB (ruling 6).
### 3.3 Constraints
Standard library only, plain python3 (Meaning 9). It must work inside Tidy's sandbox: subprocess and pipes, no multiprocessing queue or lock. Tests use planted copies; the real tests only read.
### 3.4 Owner laws that apply
A false reader only keeps a folder; a missed one can lose data. So what cannot be worked out is UNSURE, and what was not read is UNKNOWN. The 24 h hold and restore stay behind it.

## 4. Context
```
paths or YES file, team.toml, code roots, an earlier READERS file --> [ tidy_drive.py ask / hold ] --> ASK, READERS, HOLD or REFUSED files --> Tidy, the yes writer
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| approved/tidy/YES_*.tsv | in | yes rows, with the optional keep and unsure_seen | answers.toml input | the yes writer |
| team.toml [tidy_drive] | in | section 10 | section 10 | the TESTLAB seat |
| ops/tidy/checks/READERS_*.tsv | in and out | one search's rows | answers.toml output_row | Tidy |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | size | checked how | rebuild if missing |
|---|---|---|---|---|---|---|
| yes rows | - | approved/tidy/YES_*.tsv | TSV | small | read_tsv's required columns | N/A: the yes writer makes it |
| settled rows | - | ops/tidy/checks, the name in unsure_seen | TSV | small | section 6.2, Settling | N/A: ask again |
| programs, settings, lists | code_roots, code_ext, code_skip | under each root | bytes | any | one that cannot be read gives UNKNOWN | N/A |

A yes file (tabs between the columns; keep and unsure_seen may be absent):
```
path	owner	said_utc	said_by	source	keep	unsure_seen
/planted/drive/lab/look	labowner	2026-12-13T09:00Z	labowner	thread	notes	READERS_20261213T085500Z.tsv
```
The whole team.toml that the three examples need:
```
[tidy_drive]
reach = ["/planted/drive"]
code_roots = ["/planted/code", "/planted/drive/lab/tools"]
reader_skip_records = ["/planted/code/trees_daily"]
```
### 5.2 Outputs
All of them stand in the lab folder the program finds from its own place (section 10).
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| READERS file | ops/tidy/checks/READERS_UTC.tsv | TSV | path, reader, kind, line, text, sha16 | Tidy, the yes writer, a later hold |
| ASK file | ops/tidy/asks/ASK_OWNER_UTC.tsv | TSV | the nine columns of today: path, gb, frees_gb, newest_utc, files, why, in_use, keep, readers | the folder's owner |
| HOLD receipt | ops/tidy/receipts/HOLD_UTC.tsv | TSV | as today; unsure_seen as a last column only when a row was let go by settled UNSURE readers | purge, restore |
| REFUSED receipt | ops/tidy/receipts/REFUSED_UTC.tsv | TSV | as today: path, reason, yes_file; written when a hold (not --dry) held nothing | the hourly check |

A READERS file (the csv module doubles the quotes inside a quoted cell; read it with a csv reader):
```
path	reader	kind	line	text	sha16
/planted/drive/lab/look	/planted/code/d.py	UNSURE	2	"F = os.path.join(BASE, ""look"")"	0123456789abcdef
```
### 5.3 Time
N/A for market time (real_days = no). A UTC stamp in a file name is the moment it is written, as today.
### 5.4 Empty values and refusals
The first reason that fits a path is the one shown, from the top (why_unknown, code_search):
| case | READERS row | which paths |
|---|---|---|
| no code_roots in the settings (today) | UNKNOWN: code_roots not set | every path |
| a root or folder cannot be read (today) | UNKNOWN: today's reason | every path, those with a READER too |
| at least one READER | its READER and UNSURE rows | that path |
| the time limit (today) | UNKNOWN: search passed S s | every path with no READER |
| N code files not read (today) | UNKNOWN: cannot read FILE: ERROR (N not searched) | every path with no READER |
| no code file outside the path was read (today) | UNKNOWN: no code searched for this path | that path |
| at least one UNSURE file | its UNSURE rows | that path |
| none of these | reader "-", kind NONE | that path |

line, text and sha16 are empty for NONE and UNKNOWN. sha16 is empty too for a READER found in a file whose reading then failed: no whole file, no sum.

## 6. Design
### 6.1 Layers
All in src/tidy_drive.py.
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 settings | settings, absolute_list, record_entries, skip_paths, worker_count | team.toml | checked values | a wrong value refuses the command before any file is searched |
| L2 paths | written_place, written_paths and their helpers (read_back, joined_before, operand, call_base, out_of_list, list_after), PathFinder, FileSettings, FileSearch | one file's bytes, the asked paths | path, kind, line, text | the only place the new reader rule is written |
| L3 one file | windows, Window, search_file | a file name | rows, sha16, or its error | the same answer as if read whole |
| L4 search | CodeWalk, WalkShare, run_worker, end_worker, search_with_workers, cmd_search_worker, list_part, SearchAnswers, why_unknown, code_search | paths, settings | found, unknown, last line | one walk; every file searched by one process |
| L5 writers | Named, is_unsure, files_text, readers_text, write_readers, unsettled | L4 | READERS file, readers column, hold's refusal | sorted |
| L6 entry | cmd_ask, cmd_hold, hold_core, hold_rows_now, main | arguments | printed lines, exit code | as today |
### 6.2 Components
```
main -> cmd_ask ------------------------> code_search, write_readers
     -> cmd_hold, cmd_release -> hold_core -> hold_rows_now -> code_search, write_readers, unsettled
code_search -> CodeWalk.code_files, search_file (the first 200 files, in this process)
code_search -> search_with_workers -> one run_worker thread a worker, parts from WalkShare
run_worker  -> a copy of this program, search-worker -> cmd_search_worker -> search_file (files) or list_part (folders)
search_file -> windows, FileSearch -> written_place, FileSettings, PathFinder
code_search -> SearchAnswers, why_unknown
```
The rest of the file is the live one's. NameFinder stays whole: use_reason needs it, and the older tests call its parts. The file was typed, not copied, so "the rest is as today" rests on the older tests (section 12.1), not on a comparison of the two files.

**Walk (CodeWalk).** Today's walk of the roots. Left out: code_skip names, code_skip_paths (a folder with all below it, or one file), folders inside every asked path (all as folders never entered), links and other non-regular files, endings not in code_ext. A .tsv, .json, .csv or .ipynb file under a record entry is counted as a record and not opened.

**Who lists and who reads (code_search, WalkShare).** This process walks and reads the first 200 files itself. Only when the walk goes on are the workers started, so a small tree costs no new process. Then the walk ends here and what is left of it, files and folders, is shared under one threading.Condition. One thread per worker takes the next part and sends it as one JSON line: 200 files to search, or at most 64 folders to list; the folders and files found go back into the share. The listing is shared too because one process alone listed the drive too slowly for eight readers (ruling 3). With code_search_workers = 1 this process does everything.

**A worker** is `python3 -B tidy_drive.py search-worker`, not for typing. Its first line on stdin holds the asked paths, reach, the window size and the settings of the walk; it reads no team.toml. It ends when stdin closes, so none is left when the parent dies. When a worker ends badly or its answer is no JSON:
- the files of its open part are "not read" ("worker ended, exit N");
- the folders of its open part go back to the share, and another worker lists them;
- when no worker is left, this process lists the rest, and those files are not read ("no search worker left").

After a folder that cannot be read no more parts are given out: every path is UNKNOWN already.

**One file (search_file).**
1. lstat; not a regular file: passed over. Then it is opened once, as bytes, and read in windows of CODE_MAX_BYTES (2,000,000 bytes, under the 8 MB of the ask).
2. First look: is any asked last name in the window, as plain bytes, in its plain spelling or in the shell's (a backslash before each sign other than letters, digits and `_ . - + , @ % :`). No: next window. Nothing is decoded.
3. Yes: each place where the name stands whole (no letter, digit, "_", "." or "-" right before or after it) is judged, from at most 4,096 bytes before it and 4,096 bytes from it on, in a small file and a large one alike. Those bytes are kept from window to window, so a window edge changes nothing.
4. A place that waits (for a variable, or for the file's mention of another folder) is settled at the end. A file of one window has all it needs in memory. A file of more windows with a place that counts or waits is read again through the same open file: for its sha256, its variable settings and its mentions of the parent folder; once more when a value found there names another folder to look for, or when only a mention of the parent needs the settings. When its size or a change time moved meanwhile, it is "not read" ("changed while it was read").
5. Any error puts the file in "not read"; READER rows found before it are kept.
6. Once a path has a READER line in the file, that path's further places there are passed over. The line given is the first one of the strongest kind.

**Judging one place (written_paths, FileSearch.judge_place).** The written path is read backwards from the name to its start. A backslash before a sign that is no letter and no digit stands for that sign, in every name (ruling 1 point 3). A name of the folder's own that holds a blank or another sign is read whole. The first line that fits is the answer:

| the written path | answer |
|---|---|
| a. starts with a slash, and gives the folder or a path below it | READER, also when a join stands before its quote |
| b. holds an expression: at its start, in its middle or as part of a name | worked out, below |
| a. starts with a slash, gives another folder | nothing |
| c. relative, with a slash (look/x, ../look, volat_lab/look) | tried from the file's own folder, each folder above it up to the code root, and each root in reach: READER when one gives the folder |
| c. relative, with a slash, and none of those gives the folder | UNSURE when its names, without ".." at the start, are the end of the folder's path and the same file names the folder it must start from; a start folder "/" counts as named; else nothing (ruling 1 point 2) |
| d. the last name alone, in quotes; or a word of a shell list (for X in look see, X=(look see)) | UNSURE when the same file names the folder's parent, else nothing |
| the last name alone, anywhere else | nothing |

"Gives the folder" is tested in two ways: the text after os.path.normpath with a double slash at the start made one, or, when that differs, where the path as it is written really leads (os.path.realpath, before ".." is folded away). So a path through a link to the folder is a READER (ruling 1 point 1). A path that does not exist leads nowhere. Looked-up paths are kept for the run, at most 50,000 at a time.

Three readings of the code beside that table (ruling 3, decision 2): a quoted path that starts with a slash and holds a blank is read whole; a path right after a sign or a flag (-I/p, s#/p, @/p) starts at its slash; `NAME += "/look"` has a missing base.

**Brace lists (ruling 3).** A shell list `{look,see}` in a written path stands for each of its names, also in the middle (`/p/{lab,other}/look/x`), after a variable (`$B/{look,see}`) and right after the name (`look{,_v2}`). Each path so made is judged like any other. A list has a comma, no quote, no blank but one written with a backslash, and no `$` right before it. A list inside a list, a call or a pattern in a list, or more than 64 paths from one place is a missing value. `{name}` without a comma is an expression.

Expressions read by b, where B stands for any expression and x for the rest of the path:
| form | example |
|---|---|
| shell | $B/x, ${B}/x, "$B"/x, $B"/x", ${B:-/p}/x, $(cmd)/x, ~/x |
| string with a field | f"{B}/x", "{}/x".format(B), "%s/x" % B, a JavaScript `${B}/x` |
| sum | B + "/x", "/p" + "/x" |
| path object | B / "x", Path(B) / "x", Path(B, "x"), B.joinpath("x") |
| join | os.path.join(B, "y", "x"), path.join(B, "x"), "/".join([B, "x"]) |

Working it out (FileSettings, FileSearch.judge_built):
- A name's values are its plain settings anywhere in the same file, at the start of a statement: NAME=path, export NAME=path, NAME = "path", const NAME = "path", and ${NAME:-path} anywhere. The right side may itself use the forms above, so one name may be set from another, at most five deep. A dotted name (self.base) is a name.
- A value is missing when the name has no setting; when it also gets its value in a way that is not plain (a call, an index, NAME +=, for NAME in, import, as NAME, read NAME, a function's argument); when it goes deeper than five or gives more than 64 values; or when the expression has no name ($(cmd), {}, %s, ~).
- Each value is put in place and the path judged by a or c. One that gives the folder: READER.
- Else, when a value is missing: the written names after the last missing expression, and before the first one when the path starts with a slash, are compared with the folder's own names. They fit, or there are none: UNSURE. They differ: nothing. ".." at their start is dropped; a link in the names before is followed.
- Else: nothing, or UNSURE by the second line of c.

Naming the parent (for d) or a start folder (for c): that folder is looked for by the same rules a, b and c; READER or UNSURE counts. A written path that leads into it through a link counts too, whatever the link is called (look_links). A written path that goes on into another asked folder does not count.

**Answer (code_search).** It still returns (found, unknown, last line). found gives each path's READER files, sorted, then its UNSURE files, sorted. Each is a Named: the file's path as text, with kind, line, text and sha16 on it, so older callers still see a list of paths. A path with UNSURE files and no READER is UNKNOWN when the search was not whole (why_unknown, with "has a reader" meaning READER). The "first" unread file is the first by path.

**Settling (unsettled, for a keep = notes row of hold).** In this order, after today's other rules:
1. UNKNOWN: refused as today.
2. Any READER: "code names it (FILES)", the READER files only.
3. UNSURE files: unsure_seen must be the plain name READERS_STAMP.tsv of a file in ops/tidy/checks. For each UNSURE file, its row there is looked up by path and reader. Same kind UNSURE, line and sha16: settled. A row that differs: "FILE changed after it was settled". No row, or no such file: "UNSURE: FILES"; a name that is no READERS file there, or one that cannot be read, is said too. A file from before this edition has no kind, so its rows count as no row and settle nothing.
4. All settled: the row goes on, and the HOLD receipt keeps the name.
### 6.3 The quantity register
| quantity | defined in | unit | inputs | card name |
|---|---|---|---|---|
| kind of a file for a path | FileSearch.rows | READER, UNSURE or nothing | bytes, file name, code root, reach | R16 |
| line | Window.line_at | line number from 1, counted by newline bytes | bytes | R16 |
| text | Window.line_at | the line's first 160 signs, bad bytes replaced, tabs and other control signs as blanks | bytes | R16 |
| sha16 | search_file | first 16 signs of the sha256 of the whole file | bytes | R16 |
| record files left out | CodeWalk.records | files | the walk | R16 |
| what a job, list or register names | NameFinder | as today | text | R4 |
### 6.4 Processes, threads and limits
This process, code_search_workers workers (default 8) and one thread for each. The limit code_search_seconds covers the walk and the search. This process tests it at each folder and between two windows, as today; once workers run, it waits for them no longer than the limit, then kills them. Answers that came in by then are kept. In every case, an error too, the workers are ended before code_search returns.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| ask: a path with a READER, an UNSURE reader or UNKNOWN | row written, counted on the ask line | 1, as today | ASK and READERS files |
| hold: READER, unsettled UNSURE or UNKNOWN | REFUSED, nothing of it held | 1, as today | stdout, READERS file, REFUSED receipt when nothing was held |
| reader_skip_records or code_skip_paths is no list of absolute paths; code_search_workers is no whole number from 1 | the command is refused before the search; seen only by a command that searches (keep = notes) | 1, REFUSED | stdout |
| a file not read, a worker ended badly | section 5.4; last line NOT WHOLE, as today | as the rows say | stdout, READERS file |
| the search is cut | section 5.4; last line CUT SHORT, as today | as the rows say | stdout |
| wrong arguments, or none | the usage text | 2, as today | stdout |
| everything else | as today | as today | as today |
### 6.6 Speed and memory design
The plain reading of the real roots is 72 s for 533,723 files and 31.1 GB (ASK.md, Speed budget); the live search decodes every file in one process. Here a file without the name costs one read and one plain byte search per asked folder. A second reading happens only for a file over 2,000,000 bytes that has a place. It is kept cheap (ruling 4): only lines with a "=" are tried as settings, the other patterns start at their plain word, written paths are found from slash to slash, and settings are collected only when a waiting place holds a name. proof/same_rows.py compares it with the slow way.

Kept in memory: one window, 4,096 bytes before it, the places that wait, the settings of the file (at most 65 values a name) and up to 50,000 looked-up paths.

Two tables of old names (NAMES_V1_USES.tsv, 612.6 MB and 482.0 MB) are no code but stay in the search (ruling 5): the bar holds with them in, and a skipped path can hide a reader put there later.
### 6.7 Same output every time
Rows are sorted after all workers are done; every file is judged alone. Seconds in the printed line differ.
### 6.8 Extension
A new way to write a path is one more form in the functions of layer L2; nothing else changes.

## 7. Interfaces
### 7.1 The one command
```
python3 src/tidy_drive.py ask <owner> --why <text> [--keep notes] <path ...> | hold <yes_file> [--dry] (the next edition of tools/disk/tidy_drive.py: the arguments as today, nothing new to type, ASK.md Input; every other command of the live file stays; settings from team.toml [tidy_drive])
```
No argument names the settings or the output folder: both are found from the program's own place (section 10). To try it without touching the lab, copy src/tidy_drive.py to LAB/src/, write LAB/team.toml (section 5.1) and run that copy: every file it writes is then under LAB/ops/tidy, and yes files are read from LAB/approved/tidy.

| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| ask | sizes; with --keep notes the code search | as today | ASK file; READERS file when it searches | 0 / 1 |
| hold | searches again for keep = notes rows, then holds | as today; --dry holds nothing | READERS file (--dry too); HOLD or REFUSED receipt (not with --dry) | 0 / 1 |
| search-worker | one worker of the search; started by the tool only | none; stdin | stdout | 0 |
| report, check, release, restore, purge, openfiles, sandbox | as today | as today | as today | as today |

The search line is today's. When reader_skip_records has an entry it ends with the count:
```
code search: 2 roots, 6 files read in 0.1 s, 0 skipped, 1 record files left out
```
### 7.2 Files and APIs other tools read
READERS files gain four columns after the first two. code_search(paths, s) returns three values and code_readers(paths, s) its first two, as today. write_readers(paths, found, unknown) keeps its arguments; a plain text in found counts as a READER with line, text and sha16 empty.
### 7.3 TOOL.json
N/A: a lab program; its card is tools/cards/tidy_drive.md.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | the lab's python3 (tests: 3.11.3) | - | PSF |
| standard library | csv, datetime, fnmatch, glob, hashlib, itertools, json, math, os, re, shutil, stat, subprocess, sys, threading, time, tomllib | the imports of src/tidy_drive.py | PSF |
### 8.2 Code rules
docs/CODING.md; no asked folder's name and no data path typed in the code.
### 8.3 Shared code and copies
| copy in the home | source | role | sha16 | patched |
|---|---|---|---|---|
| src/tidy_drive.py (B7) | tools/disk/tidy_drive.py | the base | 7b3d6c04a8b1d912 is this edition's; the base's was not written down at B7 | yes: section 6.2 |
| record_entries, is_record | v1_1 | the record list | not written down at B7 | the data-file limit of Meaning 6 stands in CodeWalk.keep |

## 9. Where everything is placed
### 9.1 The home
```
testlab/tools/tidy_drive_paths/
  ASK.md READ_BACK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/tidy_drive.py   (the only code file)
  tests/              (the tester's)
  proof/              (measure_ten.py: the real ten folders measured; same_rows.py: fast against slow second reading; brace_cases.py: ruling 3)
  .keeper/            (the keeper's results)
```
### 9.2 Outside the home
| what | where |
|---|---|
| live file | tools/disk/tidy_drive.py, installed by the TESTLAB seat |
| READERS files, ASK files, receipts | ops/tidy/checks, ops/tidy/asks, ops/tidy/receipts |

## 10. Settings
All in team.toml, section [tidy_drive]. The lab folder is worked out from the program's own place, as today: for src/tidy_drive.py it is the folder above src/, for tools/disk/tidy_drive.py the folder above tools/. team.toml and approved/tidy are read there and ops/tidy is written there. ask and hold also need lsof's whole view or a fresh openfiles snapshot, as today.
| key | meaning | example | required |
|---|---|---|---|
| reach | the folders a path may lie in, also the roots a relative path is tried from | ["/planted/drive"] | yes: without it every path is refused |
| code_roots | the folders searched for readers | ["/planted/code"] | for keep = notes: without it every path is UNKNOWN |
| reader_skip_records (new) | absolute paths, folders or patterns (a * stays inside one name) whose data files are disk records | ["/planted/code/trees_daily"] | no: none |
| code_skip_paths (new) | absolute paths left out with all below them; no patterns | ["/planted/code/old_runner"] | no: none |
| code_search_workers (new) | copies that read; 1 = this process alone | 8 | no: 8 |
| code_search_seconds | the limit of the whole search | 600 | no: 90 (today) |
| code_ext, code_skip | endings searched; folder names never entered | as in team.toml | no: CODE_EXT and CODE_SKIP in the code (today) |
| never, never_words, named_in, watch_files | what is never let go; the lists, registers and jobs that may name a folder | as in team.toml | no: none, so a real lab must set them |
| open_snapshot_seconds, keep_small_mb, hold_hours | as today | 120, 5, 24 | no: these values |
| release, trees, tree_roots, tree_history, lines_gb and the other keys of release and report | as today | as in team.toml | not read by ask and hold |

The values for the real lab are in ASK.md, "Settings to change"; the seat sets them.

## 11. Running it on the Mac
### 11.1 Runner job
N/A: Tidy runs it by hand.
### 11.2 Live services (if any)
N/A: no service.

## 12. Tests
### 12.1 Results
All of the last T3 run, on src 7b3d6c04a8b1d912:
- 321 tests passed, none failed: proven at T3, receipt .keeper/t3_outside.json (305 known and planted, 4 random, 1 recount, 7 speed and the real ones; .keeper/state.json has the count per level).
- All 2,009 statements of src/tidy_drive.py ran: proven at T3, receipt .keeper/t3_outside.json.
- 60 planted faults, a fixed random sample of 6,695, and none survived: proven at T3, receipt .keeper/t3_outside.json. The other 6,635 were not tried.
- The 20 tests chosen by "test_real_" passed outside the sandbox: proven at T3, receipt .keeper/real_run.json. Most of the 20 are planted cases in files of that name; four read the lab's own folders or sample.

| test file | covers |
|---|---|
| tests/test_tidy_drive_paths.py | examples 1 to 3, F1 to F10 |
| tests/test_ruling_1.py, tests/test_real_ruling_1.py | F12: links, another working folder, backslash |
| tests/test_extra_rulings_3_4.py | F13, and a file over three windows |
| tests/test_extra_workers.py | workers that end, hang or answer wrongly; the share |
| tests/test_extra_memory.py | N2 |
| tests/test_older_editions.py, tests/test_extra_older.py | F11 |
| tests/test_real_group_a.py, tests/test_real_tidy_drive_paths.py | the real ten folders, N1 |
| tests/test_extra_lines_run.py, test_extra_survivors.py, test_extra_join_sign_alone.py, test_extra_unopened_signs.py | corners of the path reading and of the commands |
### 12.2 Proof of meaning
By hand, ASK.md. Example 1: READER a.py line 1, b.sh line 2, c.py line 1; UNSURE d.py line 2; 6 files read, 1 record left out. Example 2: first hold refuses with d.py, the second holds. Example 3: refused for a.py, b.sh, c.py; then refused because d.py changed.
A fresh agent got the same four rows of example 1 from the documents alone: proven at X1, receipt .keeper/x1_trial_20261213T134202Z.json. It did not run a hold without --dry, example 2 or the second half of example 3.
Generic: a common name (look, READER), a name with a blank, one with pattern signs, one that starts another, the same last name on two drives.
### 12.3 Guards
| guard | shows | how |
|---|---|---|
| same meaning, same answer | no form of a path is lost | one path written in every form of section 6.2 |
| window and workers | no reader is lost or made up at an edge or by a worker | small windows against one; 1 worker against 8 |
| unchanged | today's other answers hold | the older tests, less the cases Meanings 1 to 3 change |
| code rules | clean | the keeper's ruff and pyright at B7 |
### 12.4 Change and refactor gate
Older tests that pin the two-column READERS file, or expect a reader from a last name alone, '/NAME' alone or an unresolved BASE, changed with Meanings 1 to 3; tests/test_older_editions.py names each in CHANGED.
Old against new on the real ten folders: the tests open every READER row of the two named folders at its line. No list that explains each row of READERS_20261213T064447Z.tsv that is gone was among the files read at B8.
### 12.5 Performance
The real ten folders, 8 workers, the same src in every run. The bar is 300 s of wall time at normal priority (ruling 7). Load is the 1-minute load.
| run (UTC, 13 Dec) | priority | load before / after | search | source |
|---|---|---|---|---|
| builder 2, proof/measure_ten.py, before 11:24 | not known | 23.1 / not written here | 141.9 s | ruling 7 |
| keeper's real run, 11:24 | nice 15 | not written | passed; 114.28 s for all 20 tests | ruling 7 |
| keeper's real run, 11:55 | nice 15 | not written | passed; 161.08 s for all 20 tests | ruling 7 |
| keeper's real run, 12:09 | nice 15 | 24.5 / not written here | 392.2 s, over the bar | rulings 7, 8 |
| keeper's real run, 12:27 | nice 15 | 61.4 / 21.7 | 357.0 s, over the bar | ruling 8 |
| T3 run, ended 12:43, line count on | nice 15 | 19.8 / 41.6 | 419.5 s, over the bar | ruling 8 |
| keeper's real run, started 12:49 | normal | not recorded | passed; 149.66 s for all 20 tests | ruling 10: the deciding run |
| keeper's real run, written 13:24 | normal (ruling 8) | not recorded | passed; 239.73 s for all 20 tests | .keeper/real_run.json |
| T3 run, written 13:40, line count on | normal (ruling 8) | not recorded | passed; 243.02 s for the whole test | .keeper/t3_outside.json |

So at normal priority each recorded run met the bar. At nice 15 with a busy Mac the search can take longer than 300 s. Why was not measured; it is inferred that everything was slower, not one part (ruling 7). The limit code_search_seconds stays 600.

## 13. Release and install
| step | command | where | proof |
|---|---|---|---|
| install | the TESTLAB seat's, through the gate, on a staged copy | tools/disk/tidy_drive.py | its install log |
| settings | the three new keys (ASK.md) | team.toml | the seat's edit; before them: no records, no skipped path, 8 workers |
| card | R16, H16, H17 below | tools/cards/tidy_drive.md | the seat's edit |

Words for the card, which no builder step may write:
- R16: for a keep = notes path, ask and hold shall search the code under code_roots and name as READER each file outside the path that holds its full path, a path below it, a path that leads to it through a link or a relative path that gives it, and as UNSURE each file that builds a path it cannot work out and that may be it; never for the last name alone. Data files under reader_skip_records and everything under code_skip_paths are left out. A search that was not whole is UNKNOWN. hold shall refuse a READER and UNKNOWN always, and an UNSURE reader unless the yes names the READERS file that showed it with the same line and sha16.
- H16: hold | done when it should not be | a real reader is missed and its data deleted | guard: R16, the hold time of R7
- H17: ask | too long or too short | a search that never ends, or one cut short that reads as "no reader" | guard: R16, code_search_seconds

## 14. Operations
### 14.1 Watching it
The "code search" line, the line naming the READERS file, and the NOT WHOLE or CUT SHORT line.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| a file cannot be read, goes away or changes during the search | NOT WHOLE, the last line | UNKNOWN, hold refuses | ask again; its owner fixes the rights |
| a worker ends badly | NOT WHOLE, "worker ended, exit N" or "no search worker left" | UNKNOWN, hold refuses | ask again; code_search_workers = 1 if it stays |
| the search is cut | CUT SHORT, the last line | UNKNOWN, hold refuses | ask again at normal priority when the Mac is less busy; then more code_skip_paths |
| an UNSURE reader | "UNSURE: FILE" | hold refuses | open the file at its line; when it reads another folder, name the READERS file in unsure_seen |
### 14.3 Runbook
openfiles; ask with --keep notes; read the READERS file; the yes, with unsure_seen when UNSURE rows were read and settled; hold; restore as today.

## 15. Safety
It only names and refuses; what moves and what is deleted stays as today. No yes passes a READER or UNKNOWN. A settled row counts for the same bytes only.

## 16. Documents of the tool
| file | holds |
|---|---|
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml, decisions.toml | the contract and its meanings |
| testlab/rulings/tidy_drive_paths_1.md to _10.md | the lab owner's rulings, also at the end of ASK.md |
| tools/cards/tidy_drive.md | the requirements (the seat's) |

## 17. Decisions
Every meaning is in decisions.toml with its line of ASK.md or its ruling. Those with a real choice:
| id | decision | options considered | why this one | consequence | ruling / date |
|---|---|---|---|---|---|
| D1 | an expression in the middle of a path, or in part of a name, is worked out like one at the start | "starts with a slash, another path = nothing" | /p/{drive}/look is a path it cannot work out (ASK.md, Job) | a few more UNSURE rows | the lab owner's design, 2026-12-13 |
| D2 | a value set in a way that is not plain counts as missing | only the plain values count | a missed reader loses data | UNSURE instead of nothing | the same |
| D3 | a large file with a place is read again, from the same open file | keep settings and sums of every window | few files need it | one change of "each file once", for those files only | the same |
| D4 | this process reads the first 200 files | workers at once | small trees need no process; the older tests run in one | workers start a moment later | the same |
| D5 | the listing is shared with the workers | one process walks for all | one process listed too slowly for eight readers | one condition round the share | ruling 3 |
| D6 | NameFinder stays whole | remove the parts only the old search used | use_reason keeps today's matching; older tests call them | some code only tests run | the lab owner's design, 2026-12-13 |
| D7 | a path through a link is a READER; one run from another folder is UNSURE when the file names that folder; a backslash is read as the shell does | no row for the three | a missed reader can lose data | one look at the disk for a written path that does not give the folder | ruling 1 |
| D8 | a brace list is read as the shell reads it | no row; UNSURE for all | the paths can be worked out | as D7 | ruling 3 |
| D9 | no file is skipped for its size, and no time limit a file | a size limit | a lost reader can lose data | the second reading had to be made cheaper | ruling 4 |
| D10 | 200 MB a worker; the windows stay at 2,000,000 bytes | smaller windows | nothing depends on the first estimate of 100 MB | at most 1.6 GB for 8 workers | ruling 5 |

## 18. Words used
| word | means |
|---|---|
| last name | the asked folder's own name, without its path |
| place | one spot in a file where the last name stands whole |
| written path | what the file's text spells around a place, from its start to the name |
| expression | a part of a written path that is not plain text: a variable, a call, a field |
| READER | a file that names the folder or a path below it |
| UNSURE | a file that builds a path which cannot be worked out and may be the folder |
| NONE, UNKNOWN | no file names it; the search could not answer |
| settled | an UNSURE row the yes writer has read, named through unsure_seen |
| record | a data file under a reader_skip_records entry |
| window | the bytes of a file held at once |
| part | what one worker is given at a time: files to search or folders to list |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| a wildcard, a program that walks the parent, a base in one file and the name in another | risk | by design (ASK.md, Hazards) | - |
| a path through a link that leads to the folder | closed: READER (section 6.2) | ruling 1 point 1 | labowner |
| a link whose own last name is another word, as the folder's own name | risk: not found | ruling 1, "What stays unseen" | - |
| a relative path run from another working folder (cd /p, then look/x) | closed: UNSURE when the file names that folder; `cd $X` with X set elsewhere and no start folder named stays unseen | ruling 1 point 2 | labowner |
| a blank written with a backslash (My\ Folder) | closed: read as the shell reads it | ruling 1 point 3 | labowner |
| a path written with other capital letters than the folder has | risk: not looked at | ruling 1, "Not looked at" | - |
| the search takes over 300 s at low priority on a busy Mac | risk | section 12.5; past code_search_seconds the answer is UNKNOWN, never NONE | TESTLAB seat |
| a parent with a common name (checks) makes many UNSURE rows for a quoted last name | revisit | after the first real asks | TESTLAB seat |
| busy code roots where files change during the search may often give UNKNOWN | revisit | after the first real asks | TESTLAB seat |

## 20. Release checklist (ticked with evidence before step 5 of section 13)
- [x] Every section filled or N/A with its reason; every fact with its source (B8)
- [x] Every functional requirement, N1, N2 and N5 have a test that passed: .keeper/t3_outside.json, .keeper/real_run.json
- [x] Guards of 12.3 pass; no planted fault of the sample of 60 survived: .keeper/t3_outside.json
- [x] Proof of meaning: the separate recount is equal (test_recount_variable_paths_equal_a_second_count); no rebuild of a market day, real_days = no
- [x] Performance measured on the full workload within section 3.2 (section 12.5)
- [ ] Tests from the install with the dev tree and GitHub forbidden: not done, the seat's at install
- [x] Docs of section 16 up to date in this edition, less the card (the seat's); a fresh agent's trial passed (X1). What it found unclear is answered in 5.1, 7.1 and 10
- [ ] 2 reviews answered point by point: not checked at B8
- [ ] RUN_PROOF.md and BASELINE.tsv written; the same RELEASE sha16 in home, install and GitHub: not done, the seat's at install
