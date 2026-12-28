# ARCHITECTURE: tidy_drive_holes V1.0 (Builder, 2026-12-11; status: TRIAL, built and tested, not installed)

Source of every fact: the code (src/tidy_drive.py), ASK.md (request, design, ruling 1), SCOPE.md, answers.toml, decisions.toml, .keeper/state.json (test runs), and the live tools/disk/tidy_drive.py ("today"), which is the tidy_drive_readers edition (ASK.md, Closest existing tool).

## 1. Identity
| field | value |
|---|---|
| tool | tidy_drive_holes: the next edition of tools/disk/tidy_drive.py |
| version | V1.0 of this edition, after tidy_drive_readers |
| area | lab program, tools/disk (card tools/cards/tidy_drive.md) |
| owner seat | TESTLAB seat |
| reviewers | the keeper's reviewer at each step, the tester at T2 and T3 |
| status | TRIAL: T3 and X1 passed on 2026-12-11; not installed by this step |
| asked by | the lab owner, 2026-12-11T00:11Z (ASK.md, Requester) |
| related | tools/disk/tidy_drive.py (copied whole, then changed); testlab/tools/tidy_drive_readers (its tests stay green) |

## 2. Purpose and scope
### 2.1 The question it answers
Which programs read this folder, and was all the code searched for that answer. When it was not, the answer is UNKNOWN, never "no reader".
### 2.2 What it does NOT do
See SCOPE.md "Not its job". The main ones: no delete without the owner's yes; "no reader" is never proof; cmd_report's owner guess, sizes and frees_gb are unchanged.
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| Tidy | ask with --keep notes, then hold | the ASK file, the READERS file, the printed lines |
| the owner | before a yes | the readers column |
### 2.4 Done means
Examples 1 to 3 of ASK.md hold on planted copies, every test of tidy_drive_readers stays green, and a real ask on one folder runs inside the 600 s limit (ASK.md, Accepted when).
Where it stands (.keeper/state.json, runs): T3 passed on 2026-12-11T01:08:58Z: 214 tests and 5 test_real_ tests passed, every line of src/ run, and of a sample of 60 planted faults none survived (1 counted as "other"). Two tests of older editions are left out, because they ask for the opposite of examples 1 and 3 (the T2 review). Still open: the real ask inside 600 s.
The fresh agent's trial (X1) ran examples 1 and 2 only; it was not allowed to make a file unreadable, so example 3 rests on the tests.

## 3. Requirements
### 3.1 Functional
| id | the tool must | test |
|---|---|---|
| F1 | read a code file above 2,000,000 bytes in pieces and find the same readers as in the whole text | example 1; a name planted at every place round a piece edge, against the whole text searched at once |
| F2 | not name a longer name (NAME2 for NAME) when a piece ends right after NAME | the same comparison |
| F3 | make every path with no reader UNKNOWN when a code file could not be read, naming the first file and the count; a path with a reader keeps it | example 3; one readable reader beside an unreadable file |
| F4 | leave a file inside an asked or yes path out for that path alone | example 2, the ABC_CACHE row |
| F5 | say UNKNOWN, "no code searched for this path", for a path with no code file outside it read | example 2, the parent's row |
| F6 | keep "-" for a path with at least 1 code file outside it read, no file unread and none naming it | ruling 1 |
| F7 | say the same in the READERS file, the ASK file, hold's refusal and the last printed line | examples 1 to 3 |
| F8 | leave everything else as today | the tests of tidy_drive_readers |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | one walk for all paths; a real ask inside 600 s; pieces add less than 10 % | the "code search" line of a real ask (Tidy or the TESTLAB seat) |
| N2 | memory peak | one window of one file: 2,000,000 characters and the overlap | CODE_MAX_BYTES |
| N3 | disk written per run | as today | the READERS file |
| N4 | cores | 1 | one process |
| N5 | same output every time | pairs sorted; folders and files walked in the disk's order as today | a test |
| N6 | availability | N/A: a command, not a service | - |
| N7 | tests | under 60 s | testlab/k test |
### 3.3 Constraints
Standard library only (B4). Tests use planted copies, never a real drive (ASK.md, Rules that apply).
### 3.4 Owner laws that apply
A false reader only keeps a folder; a missed one can lose data: when in doubt, UNKNOWN (ASK.md, Rules that apply). Nothing is deleted without the owner's yes.

## 4. Context
```
paths or YES file, team.toml, code roots --> [ tidy_drive.py ask / hold ] --> ASK file, READERS file, HOLD receipt --> Tidy, the owner
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| approved/tidy/YES_*.tsv | in | yes rows | answers.toml input | the owner |
| team.toml [tidy_drive] | in | code_roots, code_ext, code_skip, code_search_seconds and today's other keys | section 10 | the owner |
| ops/tidy/checks | out | READERS file | answers.toml output_row | Tidy |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | size | checked how | rebuild if missing |
|---|---|---|---|---|---|---|
| yes rows | - | approved/tidy/YES_*.tsv | TSV | small | read_tsv's required columns | N/A: the owner writes it |
| programs | code_roots, code_ext, code_skip | under each root | text, or binary read as text with bad bytes replaced | any | a root, folder or file that cannot be read makes UNKNOWN | N/A |
| jobs, keep lists, registers | watch_files, named_in | as set | text | as today | as today | N/A |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| READERS file | ops/tidy/checks/READERS_UTC.tsv | TSV | path, reader | Tidy, the owner |
| ASK file | ops/tidy/asks | TSV | nine columns as today | the owner |
| HOLD receipt | ops/tidy/receipts | TSV | as today | purge |
### 5.3 Time
N/A for market time (real_days = no). UTC in a file name is the moment it is written, YYYYMMDDTHHMMSSZ, as today.
### 5.4 Empty values and refusals
The first reason that fits a path is the one shown, from the top:
| case | word shown | which paths |
|---|---|---|
| no code_roots in the settings (today) | UNKNOWN: code_roots not set | every path |
| a root or folder cannot be read (today) | UNKNOWN: today's reason | every path, those with readers too |
| the time limit (today) | UNKNOWN: search passed S s | every path with no reader |
| N code files could not be read | UNKNOWN: cannot read FILE: ERROR (N not searched) | every path with no reader |
| no code file outside the path was read | UNKNOWN: no code searched for this path | that path |
| none of these, and no file names it | "-" | that path |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 settings | settings | team.toml | s | unchanged |
| L2 match | NameFinder | paths, a text | the paths it names | the only place the reader rule is written |
| L2b pieces | NameFinder.named_in_file | an open code file | the paths it names, piece by piece | the same paths as the whole text |
| L3 search | code_search, code_readers | paths, s | readers, unknown, last line | one walk for all paths |
| L4 writers | write_readers, readers_text | L3 | READERS file, the readers column | unchanged |
| L5 entry | cmd_ask, hold_core, hold_rows_now, main | arguments | printed lines, exit code | L3's last line is printed last |
### 6.2 Components
```
main -> cmd_ask ---------------> code_search -> walk of code_roots
     -> cmd_hold, cmd_release -> hold_core -> hold_rows_now -> code_search
code_search -> NameFinder.named_in_file -> NameFinder.named_in   (a window at a time)
code_search -> why_unknown                                       (the reasons of section 5.4)
```
New: NameFinder.named_in_file, NameFinder.in_variable (step 4 below), why_unknown. Changed: NameFinder.__init__ (how many signs a place needs before and behind it), NameFinder.named_in (an optional place to stop), code_search. Every other function is copied as it is today; cmd_ask and hold_core already print code_search's third value last.

How named_in_file reads a file in pieces:
1. It reads the open text file CODE_MAX_BYTES characters at a time. Python's reader keeps letters whole across two reads, so the pieces joined are the whole text. A piece shorter than asked is the end; a file that fits in one piece is searched as today.
2. The window is the kept end of the last window plus the new piece. Unless it is the last one, a place (the quote or slash before a name) is judged only when the longest NAME and one sign more still fit behind it. So a longer name is never cut into a match.
3. The places not judged yet, and before them as many signs as the longest parent name and two more, are kept for the next window. Every searched text fits in that.
4. One searched text has no fixed length: $WORD/NAME, where WORD may be longer than the kept end. So when the cut falls inside a WORD, and the sign before that WORD is $, the kept end starts with a $. in_variable finds this by looking back only as far as the WORD goes. Only that $ decides the join form, so the answer is that of the whole text.
5. Between two pieces it tests the time limit and stops the search when it has passed.

How code_search changes:
1. Which paths hold a folder (own) is worked out once per folder. A folder inside every searched path is not entered; one inside some paths only is entered.
2. Each regular file with a code ending, of any size, is searched. The paths it names become its readers, except the own paths and a path that is the file itself.
3. Any error on a file (lstat, open or read) puts its full path and the error in the "not searched" list. Readers found in it before the error are kept.
4. It counts all files read, and for each path those inside it (own_read): a path was searched when the first count is the larger.
5. After the walk, why_unknown gives each path its reason, in the order of section 5.4. The last line is today's CUT SHORT line, else, when files could not be read, "code search NOT WHOLE: N files not searched, first FILE: every path with no reader is UNKNOWN".
### 6.3 The quantity register
| quantity | defined in | unit | inputs | card name |
|---|---|---|---|---|
| the paths a text names | NameFinder.named_in | set of paths | text, paths | R4, R16 |
| readers of a path | code_search | sorted file list | code roots, paths | R16 |
| files read outside a path | code_search | files | the walk | R16 |
| files not searched | code_search | full paths with their errors, in the order met | the walk | R16 |
### 6.4 Processes, threads and limits
One process. The walk stops at code_search_seconds, tested at each folder as today and between two pieces of a file.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| ask: a path with readers or UNKNOWN | row written, counted on the ask line | 1, as today | ASK and READERS files |
| hold: such a row | REFUSED, nothing of it held | 1, as today | stdout, READERS file |
| a code file cannot be read | section 5.4; last line NOT WHOLE | as the rows say | stdout, READERS file |
| the search is cut | section 5.4; last line CUT SHORT, also when files could not be read | as today | stdout |
| everything else | as today | as today | as today |
### 6.6 Speed and memory design
One walk for all paths. The check for own paths runs once per folder. A file of one piece costs what it costs today; a larger one costs its own reading, at most one window in memory. The design asks to count the files above the limit under the real roots first: not done here, section 19.
### 6.7 Same output every time
READERS pairs are sorted and written once each, as today. Which unread file is "first" follows the walk's order.
### 6.8 Extension
A new join opening longer than two signs needs the kept end of section 6.2 made longer.

## 7. Interfaces
### 7.1 The one command
```
python3 src/tidy_drive.py ask <owner> --why <text> [--keep notes] <path ...> | hold <yes_file> [--dry] (the next edition of tools/disk/tidy_drive.py: the same commands and arguments, nothing new to type; settings from team.toml [tidy_drive])
```
| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| ask | sizes; with --keep notes the code search | as today | ASK file; READERS file when it searches | 0 / 1 |
| hold | searches again for keep = notes rows, then holds | as today | READERS file (--dry too), HOLD receipt | 0 / 1 |
| the others | as today | as today | as today | as today |
### 7.2 Files and APIs other tools read
The columns of the ASK, READERS, HOLD, PURGE and RESTORE files are unchanged. code_search(paths, s) still returns (found, unknown, last line) and code_readers(paths, s) its first two, so the parent's tests still call them.
### 7.3 TOOL.json
N/A: a lab program; its card is tools/cards/tidy_drive.md.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | the lab's python3 | - | PSF |
| standard library | csv, datetime, glob, json, os, re, shutil, stat, subprocess, sys, time, tomllib | B4 list | PSF |
### 8.2 Code rules
docs/CODING.md; no folder name and no machine path typed in the code.
### 8.3 Shared code and copies
| copy in the home | source | role | sha16 | patched |
|---|---|---|---|---|
| src/tidy_drive.py (B7) | tools/disk/tidy_drive.py | code | bb9bee4a92f07a34 | yes: design steps 1 to 5 and ruling 1 |

## 9. Where everything is placed
### 9.1 The home
```
testlab/tools/tidy_drive_holes/
  ASK.md READ_BACK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/tidy_drive.py   (the only code file)
  tests/              (the tester's: conftest.py, test_tidy_drive_holes.py, test_extra_holes.py, test_extra_holes_survivors.py)
```
### 9.2 Outside the home
| what | where |
|---|---|
| live file | tools/disk/tidy_drive.py, installed by the TESTLAB seat |
| READERS files | ops/tidy/checks |

## 10. Settings
All in team.toml, section [tidy_drive]. No new key and no changed meaning.
Where the tool looks: the lab folder is worked out from the program's own place. Installed as tools/disk/tidy_drive.py it is the lab; run as src/tidy_drive.py it is the folder above src/. team.toml, approved/tidy and ops/tidy are read and written there. So a trial copies src/tidy_drive.py into its own folder's src/, with a team.toml beside that src/.
ask and hold also need to see which files are open: lsof's view of the whole machine, or a snapshot by the openfiles command no older than open_snapshot_seconds (default 120); else they refuse.
| key | meaning | example | required |
|---|---|---|---|
| reach | the folders a path must lie under | as in team.toml | yes in practice: without it every path is refused, "outside the reach" |
| code_roots | where programs are searched | as in team.toml | no: missing means UNKNOWN (today) |
| code_ext, code_skip | file endings read, folders never entered | as in team.toml | no: today's defaults |
| code_search_seconds | the search's limit | 600 | no: default 90 (today) |
| the other keys | as today | as in team.toml | as today |

## 11. Running it on the Mac
### 11.1 Runner job
N/A: Tidy runs it by hand.
### 11.2 Live services (if any)
N/A: no service.

## 12. Tests
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| L2 to L5 | tests/test_tidy_drive_holes.py (T2), test_extra_holes.py and test_extra_holes_survivors.py (T3) | a planted lab, folders and programs | examples 1 to 3, F1 to F8 | testlab/k test |
### 12.2 Proof of meaning
By hand. Example 1: 1 reader, the large program. Example 2: 2 rows refused, the parent UNKNOWN with 0 files read outside it, ABC_CACHE with 1 reader. Example 3: 0 readers, UNKNOWN naming the file.
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| pieces equal whole | no reader is lost or made up at a piece edge | the same text searched in pieces and at once, the $WORD form with a very long WORD too |
| unchanged | today's answers hold | the tests of tidy_drive_readers |
| code rules | clean | the keeper's scan at B7 |
### 12.4 Change and refactor gate
Every reader today's search finds is still found. The edition only adds readers and UNKNOWN answers.
### 12.5 Performance
Planted: pieces against one read of the same large file. Real: one ask on one folder inside 600 s, run by Tidy or the TESTLAB seat, because tests never touch a real drive.

## 13. Release and install
| step | command | where | proof |
|---|---|---|---|
| install | the TESTLAB seat's testlab/keeper/lab_install.py | tools/disk/tidy_drive.py | its install log |
| card | R16 says: UNKNOWN when a file was not read or no code was searched | tools/cards/tidy_drive.md | the seat's edit |

## 14. Operations
### 14.1 Watching it
The "code search" line, the line naming the READERS file, and the NOT WHOLE or CUT SHORT line.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| a code file cannot be read | NOT WHOLE, the last line | UNKNOWN, hold refuses | its owner fixes the file's rights, then ask again |
| a code file went away during the walk | the same, "No such file or directory" | UNKNOWN, hold refuses | ask again |
| the search is cut | CUT SHORT, the last line | UNKNOWN, hold refuses | a wider code_skip |
| every code root lies inside the path | "no code searched for this path" | hold refuses | ask for a smaller folder |
### 14.3 Runbook
openfiles, ask with --keep notes, read the READERS file, the owner's yes, hold; restore as today.

## 15. Safety
The edition only refuses more rows. A folder is held only after the same checks as today, and the hold time and restore stay.

## 16. Documents of the tool
| file | holds |
|---|---|
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml, decisions.toml | the contract and its meanings |
| tools/cards/tidy_drive.md | the requirements (the seat's) |

## 17. Decisions
| id | decision | options considered | why this one | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1 to D5 | decisions.toml, rows 1 to 5: what is read, what is UNKNOWN | as in the design and ruling 1 | ASK.md | as written there | the lab owner, 2026-12-11 |
| D6 | the window of a file in pieces (row 6) | whole file in memory; pieces | design step 1 | the $WORD form needs the extra step 4 of section 6.2 | the lab owner's design |
| D7 | any error on a file counts (row 7) | only "no permission"; any error | design step 1 says "an error" | a file that goes away during the walk gives UNKNOWN | the lab owner's design |
| D8 | the limit is tested between pieces too (row 8) | per folder only | one huge file could pass the limit | a cut search says CUT SHORT | the lab owner's design |
| D9 | not entered: only a folder inside every searched path (row 9) | enter all; today's rule | no path is left to search it for | a one-path ask costs what it costs today | the lab owner's design |

## 18. Words used
| word | means |
|---|---|
| NAME | a path's own last name |
| reader | a code file outside the path that holds its full path, its last two names or a join form of NAME |
| join form | NAME right after a quote, a quote and a slash, "}/", "$WORD/", "./" or "../", and no longer name |
| piece | the next CODE_MAX_BYTES characters of a file |
| window | the kept end of the last window and the new piece |
| own path | a searched path that a folder or file lies inside, or is |
| UNKNOWN | the search could not answer; hold refuses |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| how many code files above 2,000,000 bytes lie under the real roots, and how many bytes; the last walk took 484 s of 600 s (ASK.md), so large data files with a code ending could cut the search short | question | before the install | TESTLAB seat |
| a busy code root where files come and go may often give UNKNOWN (D7) | revisit | after the first real asks | TESTLAB seat |
| an unreadable file inside an asked path makes the other searched paths UNKNOWN | risk | by design (step 3: it is searched for the others) | - |
| code under a folder in code_skip, or behind a link, is not searched and not reported | risk | as today | TESTLAB seat |

## 20. Release checklist (ticked with evidence before step 5 of section 13)
- [ ] Every section filled or N/A with its reason; every fact with its source
- [ ] Every functional and non-functional requirement has a test that passed (job numbers)
- [ ] Guards of 12.3 all pass; mutants all caught
- [ ] Proof of meaning: the independent answer and the rebuild of a known real result EQUAL
- [ ] Performance measured on the full workload within section 3.2 (job number)
- [ ] Tests from the install with the dev tree and GitHub forbidden: check, units, one real run, ISOLATION OK
- [ ] Docs of section 16 up to date in this edition; the agent card set passed a blind agent
- [ ] 2 reviews answered point by point
- [ ] RUN_PROOF.md and BASELINE.tsv written; the same RELEASE sha16 in home, install and GitHub
