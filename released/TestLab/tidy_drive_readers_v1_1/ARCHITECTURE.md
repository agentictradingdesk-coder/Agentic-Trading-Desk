# ARCHITECTURE: tidy_drive_readers_v1_1 V1.1 (Builder 7, 2026-12-12; status: REGISTERED at B8, not installed)

Source of every fact: the code (src/tidy_drive.py), ASK.md (request and design by the lab owner, 12 Dec 2026), SCOPE.md, answers.toml, decisions.toml (D1 to D8 below are its rows 1 to 8), the keeper's record .keeper/state.json (runs), and the released tidy_drive_readers (testlab/tools/tidy_drive_readers/src/tidy_drive.py and its ARCHITECTURE.md). "Released" means that tool.

## 1. Identity
| field | value |
|---|---|
| tool | tidy_drive_readers_v1_1: the next edition of the released tidy_drive_readers (tools/disk/tidy_drive.py) |
| version | V1.1 |
| area | lab program, tools/disk (card tools/cards/tidy_drive.md) |
| owner seat | TESTLAB seat |
| reviewers | the keeper's reviewer at each step, the tester at T2 and T3, a fresh agent at X1 |
| status | built (B7), T3 passed 2026-12-12T10:38:04Z (.keeper/state.json, runs); not installed: the live tools/disk/tidy_drive.py is still the released edition |
| asked by | the lab owner, 12 Dec 2026, from Tidy's report ops/inbox/testlab/live_read/20261212T093556Z_tidy_041ad5.md (ASK.md) |
| related | released tidy_drive_readers (copied whole, one change); Tidy reads its ASK, READERS and HOLD files |

## 2. Purpose and scope
### 2.1 The question it answers
Which programs, settings files and seat pages read a path, now without counting DSK's record files as readers, so that keep = notes can hold the 33 cleared paths named only in DSK records (ASK.md, Requester and Job).
### 2.2 What it does NOT do
SCOPE.md "Not its job": no delete; no other rule of the search changes; DSK programs (DSK/tools/*.py) still count; no record path in code.
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| Tidy | ask with --keep notes, then hold | ASK file, READERS file, printed lines |
### 2.4 Done means
ASK.md Accepted when: examples 1 to 3 each pass with a test, and Tidy's 46 cleared paths re-run give the 33 DSK-only refusals as passes and the other 13 unchanged (against ops/tidy/checks/HOLD_DRY_LINES_20261212T093538Z.txt).
Where it stands: examples 1 to 3 proven at T3, receipt .keeper/state.json runs ("level 2 known answers and planted inputs", 26 of 26 passed, 2026-12-12T10:38:04Z). Accepted when 2 (the 46 real paths) is not yet run: it waits for the install and Tidy's re-run.

## 3. Requirements
### 3.1 Functional
| id | the tool must | test | where it stands |
|---|---|---|---|
| F1 | not count a file under a reader_skip_records entry as a reader: a path named only in DSK/inventory/INV_x.tsv gets '-', and hold with keep = notes allows it | example 1 | proven at T3, receipt .keeper/state.json runs (level 2, 26 of 26) |
| F2 | still count every other reader: named in INV_x.tsv and in a .py under team/LAYERS gives one reader, the .py, and hold refuses | example 2 | proven at T3, receipt .keeper/state.json runs (level 2, 26 of 26) |
| F3 | count a DSK program (DSK/tools/x.py) as a reader; hold refuses | example 3 | proven at T3, receipt .keeper/state.json runs (level 2, 26 of 26) |
| F4 | with reader_skip_records missing or empty, answer exactly as released | tests/test_extra_released.py | proven at T3, receipt .keeper/state.json runs (level 4 recount 2 of 2, coverage 100%) |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | as released (ASK.md Speed budget): one walk, one extra test per file with a hit only | proven at T3, receipt .keeper/state.json runs ("speed", 1 of 1) |
| N2 | memory peak | as released: one file's text at a time, CODE_MAX_BYTES | code |
| N3 | disk written per run | as released | READERS file |
| N4 | cores | 1 | one process |
| N5 | same output every time | READERS pairs sorted, as released | a test |
| N6 | availability | N/A: a command, not a service | - |
| N7 | tests | planted copies, plus test_real_* on the real DSK folders (real_sample) | proven at T3, receipt .keeper/state.json runs (real sample, 5 passed) |
### 3.3 Constraints
Standard library only, B4 list: csv, datetime, fnmatch, json, os, re, shutil, stat, subprocess, sys, time, tomllib.
### 3.4 Owner laws that apply
Nothing is deleted without the owner's yes, and Tidy's hold stays as it is (ASK.md, Not its job).

## 4. Context
```
paths or YES file, team.toml (with reader_skip_records), code roots --> [ tidy_drive.py ask / hold ] --> ASK, READERS, HOLD files --> Tidy
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| team.toml [tidy_drive] | in | released keys plus reader_skip_records | D5 | TESTLAB seat |
| code roots (with forensics/team/DSK under them) | in | file text | as released | - |
| ops/tidy/checks, asks, receipts | out | READERS, ASK, HOLD | answers.toml output_row | Tidy |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | size | checked how | rebuild if missing |
|---|---|---|---|---|---|---|
| record paths | reader_skip_records | absolute, under ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/DSK | list of text | 7 entries | record_entries: must be a list of absolute paths (each starts with /), else REFUSED; a trailing / is dropped, an empty entry left out | N/A: missing means none left out |
| programs, registers, yes rows | as released | as released | as released | as released | as released | N/A |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| READERS file | ops/tidy/checks/READERS_UTC.tsv | TSV | path, reader | Tidy |
| ASK file, HOLD receipt | ops/tidy/asks, ops/tidy/receipts | TSV as released | as released | Tidy, purge |
### 5.3 Time
N/A for market time (real_days = no). File stamps as released (UTC, YYYYMMDDTHHMMSSZ).
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| only record files name the path | '-', as released for no reader | a blank |
| search could not answer | UNKNOWN: WHY, as released | '-' |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 settings | settings(), record_entries(s) | team.toml | s, the entry list | the only place a record path is read (D5) |
| L2 match | NameFinder (released), is_record(fp, entries) (new) | text, paths; a file path | named paths; yes or no | is_record is the only place the record rule is written (D6) |
| L3 search | code_search (one change), code_readers, use_reason | paths, files | readers, unknown, cut line | a hit in a record file is not added (D4, D7) |
| L4 writers | readers_text, write_readers | L3 | READERS file | unchanged |
| L5 entry | cmd_ask, cmd_hold, hold_core, main | arguments | lines, exit code | unchanged |
### 6.2 Components
```
main -> cmd_ask / cmd_hold -> code_readers -> code_search -> record_entries(s); NameFinder.named_in (hits) -> is_record(fp, records) -> add reader or drop
```
The one code change, in code_search: `if hits and not is_record(fp, records): for p in hits: readers[p].add(fp)`. The file is still read and counted in files read (D7). record_entries(s) is called once at the top of code_search, so a bad list is refused before any walk.

Every function and class of src/tidy_drive.py (as in the code; new in V1.1: record_entries, is_record):
- classes: Refused, NameFinder, PurgeView, Screen, Tally
- settings and helpers: now, stamp, settings, tokens, never_reason, is_drive_root, reach_reason, lsof_view, open_paths, watched_texts, name_pattern, use_reason, skip_dir, inside, record_entries, is_record
- search and readers: code_search, code_readers, readers_text, write_readers
- rows and files: size_newest, goes_back, all_reasons, write_tsv, read_tsv, yes_rows, paths_from, drive_hold_root, free_stamp, hold_core, hold_rows_now, release_regs, done_before, hold_rows, remove_empty, purge_now, purge_row, purge_line, tree_rows, ledger_owners, owner_of, ask_args
- commands: cmd_openfiles, cmd_check, cmd_ask, cmd_hold, cmd_release, cmd_restore, cmd_purge, cmd_report, cmd_sandbox, main
### 6.3 The quantity register
| quantity | defined in | unit | inputs | card name |
|---|---|---|---|---|
| a file is a record | is_record | yes / no | file path, entries | R16 |
| readers of a path | code_search | sorted file list | code roots, paths, entries | R16 |
### 6.4 Processes, threads and limits
One process; the code_search_seconds limit as released.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| reader_skip_records not a list of absolute paths | Refused before any search: "team.toml [tidy_drive] reader_skip_records must be a list of absolute paths" | 1 | stdout |
| everything else | as released | as released | as released |
### 6.6 Speed and memory design
The record test runs only for a file where named_in found a hit, so files with no hit cost nothing more.
### 6.7 Same output every time
As released: pairs sorted, written once.
### 6.8 Extension
A new record path is one more entry in reader_skip_records; no code change.

## 7. Interfaces
### 7.1 The one command
The command, word for word from answers.toml:

python3 src/tidy_drive.py ask <owner> --why <text> [--keep notes] <path ...> | hold <yes_file> [--dry] (the same commands and arguments as the released tidy_drive_readers, nothing new to type, ASK.md Input: the path asked, as now; settings from team.toml [tidy_drive], which gains one list, reader_skip_records, the DSK record paths, as ASK.md Generic says: a list in settings, not code)

| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| ask, hold | as released, record files dropped from readers | as released | as released | 0 / 1 |
| openfiles, check, release, restore, purge, report, sandbox | as released | as released | as released | as released |
### 7.2 Files and APIs other tools read
Columns unchanged (D8). code_readers(paths, s) still returns (found, unknown).
### 7.3 TOOL.json
N/A: a lab program; its card is tools/cards/tidy_drive.md.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | the lab's python3 | - | PSF |
| standard library | the B4 list (3.3); fnmatch is new for D6 | B4 | PSF |
### 8.2 Code rules
docs/CODING.md; no machine path or folder name in the code. Level 1 ruff and pyright clean at B7 (.keeper/state.json runs, 2026-12-12T10:01:58Z).
### 8.3 Shared code and copies
| copy in the home | source | role | sha16 | patched |
|---|---|---|---|---|
| src/tidy_drive.py | testlab/tools/tidy_drive_readers/src/tidy_drive.py | code | d23fe416db2c4870 (the keeper's snapshot of the home copy, T3 to B8) | yes: record_entries, is_record, the code_search lines |

## 9. Where everything is placed
### 9.1 The home
```
testlab/tools/tidy_drive_readers_v1_1/
  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml READ_BACK.md
  src/tidy_drive.py   (the only file of src/)
  tests/              (the tester's: conftest.py, test_tidy_drive_readers_v1_1.py, test_extra_released.py,
                       test_extra_refusal.py, test_extra_survivors.py; locked)
  .keeper/state.json  (the keeper's record: steps, runs, locks)
```
### 9.2 Outside the home
| what | where |
|---|---|
| live file | tools/disk/tidy_drive.py, installed by the TESTLAB seat |
| the reader_skip_records list | team.toml [tidy_drive], written by its owner at install |

## 10. Settings
| key | meaning | example | required |
|---|---|---|---|
| reader_skip_records (new) | absolute paths whose files are never readers; each entry matched name by name with fnmatchcase, a folder entry covering every file under it | ".../forensics/team/DSK/inventory/INV_*.tsv", ".../forensics/team/DSK/notes" (the 7 of ASK.md Job, full paths) | no: missing means none |
| every released key | as released (released ARCHITECTURE.md section 10) | as there | as there |

## 11. Running it on the Mac
### 11.1 Runner job
N/A: Tidy runs it by hand, as released.
### 11.2 Live services (if any)
N/A: no service.

## 12. Tests
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| L2 to L5 | tests/test_tidy_drive_readers_v1_1.py | planted lab with DSK/inventory/INV_x.tsv, team/LAYERS/x.py, DSK/tools/x.py | F1 to F3, N1 | testlab/k test |
| released behaviour | tests/test_extra_released.py | planted lab, no entries | F4 | testlab/k test |
| refusals, survivors | tests/test_extra_refusal.py, tests/test_extra_survivors.py | planted lab | 6.5, planted faults | testlab/k test |
Results: proven at T3, receipt .keeper/state.json runs: level 2 26 of 26, level 3 1 of 1, level 4 2 of 2, speed 1 of 1, coverage 100% of 927 lines, level 5 60 planted faults with 1 survivor, named with its reason (cmd_check mutmut_77, utf-8), real sample 5 passed.
### 12.2 Proof of meaning
Example 1, 0 readers; example 2, 1 reader (the .py); example 3, 1 reader (DSK/tools/x.py): proven at T3, receipt .keeper/state.json runs (level 2).
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| unchanged | released answers hold with no entries | tests/test_extra_released.py, proven at T3, receipt .keeper/state.json runs |
| code rules | clean | the keeper's level 1 scan at B7 (.keeper/state.json runs) |
### 12.4 Change and refactor gate
With reader_skip_records empty, every output equals the released one; with it set, only rows whose reader is a record file go.
### 12.5 Performance
Planted timing beside released: proven at T3, receipt .keeper/state.json runs ("speed", 1 of 1). The real walk is timed at Tidy's re-run of the 46 paths.

## 13. Release and install
| step | command | where | proof |
|---|---|---|---|
| install | the TESTLAB seat's testlab/keeper/lab_install.py | tools/disk/tidy_drive.py | install log |
| settings | the 7 entries added to team.toml [tidy_drive] reader_skip_records | team.toml | the owner's edit |
| re-run | Tidy's 46 cleared paths, ask --keep notes | ops/tidy | 33 pass, 13 unchanged |

## 14. Operations
### 14.1 Watching it
The code search line and the READERS file, as released.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| entries missing from team.toml | the 33 paths still refused | released behaviour | add the key |
| an entry with a typo | that record folder still gives readers | hold refuses (the safe side) | fix the entry |
| an entry not absolute | REFUSED before the search | exit 1 | write the full path |
### 14.3 Runbook
As released: openfiles, ask with --keep notes, read the READERS file, the owner's yes, hold.

## 15. Safety
The change only lets more paths through keep = notes, and only those whose sole readers are record files the lab owner named. A typo or a missing key fails safe (more refusals). Hold, wait and restore are unchanged.

## 16. Documents of the tool
| file | holds |
|---|---|
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml, decisions.toml | the contract and its decisions |

## 17. Decisions
| id | decision | options considered | why this one | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1 | the 7 record paths of ASK.md Job, nothing else in DSK | - | ASK.md Job | DSK/tools stays a reader | lab owner, 12 Dec 2026 |
| D2 | a record: a file under the named folders, or INV_*.tsv / FOLDER_LEDGER_V1.tsv | - | ASK.md Meanings decided 1 | - | lab owner, 12 Dec 2026 |
| D3 | a reader: program, settings file or seat page, by the released rules | - | ASK.md Meanings decided 2 | - | lab owner, 12 Dec 2026 |
| D4 | drop at the hit, before it is counted | drop at the hit / prune folders in the walk | ASK.md design step 2 names the hit | files read count unchanged | lab owner, 12 Dec 2026 |
| D5 | settings key reader_skip_records; missing = none | settings / code | ASK.md Generic | released answers when unset | lab owner, 12 Dec 2026 |
| D6 | match: fnmatchcase on the first n names of the file path, n = the names in the entry, so a folder entry covers its files and * never crosses a slash | fnmatch / pathspec / prefix only | INV_*.tsv needs a pattern, folders a prefix; standard library (B3) | one rule in is_record | lab owner, 12 Dec 2026 |
| D7 | nothing else in the search changes; use_reason untouched | - | ASK.md Never recompute | registers still refuse as released | lab owner, 12 Dec 2026 |
| D8 | output columns unchanged | - | ASK.md Output | Tidy reads as today | lab owner, 12 Dec 2026 |

## 18. Words used
| word | means |
|---|---|
| record | a file whose path, or a folder above it, matches a reader_skip_records entry name by name (D2, D6) |
| reader | a code file naming the path by the released rules, not a record (D3) |
| entry | one absolute path of reader_skip_records |
| hit | a file where NameFinder.named_in finds the path |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| a code root reached through a link gives file paths that do not start with the entries' real paths, so records would still count (safe side) | risk | at install, when Tidy re-runs the 46 paths | TESTLAB seat |
| B6's risk that fnmatch's * crosses a slash is closed: is_record matches name by name, so inventory/sub/INV_x.tsv is not a record | closed at B7 | - | - |
| if a watch_files or named_in register sits in a record folder, use_reason still refuses, because D7 leaves it as released | question | the lab owner | lab owner |
| Accepted when 2 (the 46 real paths) is not run yet | open | at install | TESTLAB seat, Tidy |

## 20. Release checklist (ticked with evidence before step 5 of section 13)
- [x] Every section filled or N/A with its reason; every fact with its source
- [x] Every functional and non-functional requirement has a test that passed: proven at T3, receipt .keeper/state.json runs (2026-12-12T10:38:04Z)
- [x] Guards of 12.3 all pass; mutants caught but one, named with its reason: proven at T3, receipt .keeper/state.json runs (level 5)
- [ ] Proof of meaning: the independent answer and the rebuild of a known real result EQUAL (the 46 real paths wait for the install)
- [ ] Performance measured on the full workload within section 3.2 (the real walk waits for Tidy's re-run)
- [ ] Tests from the install with the dev tree and GitHub forbidden: check, units, one real run, ISOLATION OK
- [ ] Docs of section 16 up to date in this edition; the agent card set passed a blind agent
- [ ] 2 reviews answered point by point
- [ ] RUN_PROOF.md and BASELINE.tsv written; the same RELEASE sha16 in home, install and GitHub
