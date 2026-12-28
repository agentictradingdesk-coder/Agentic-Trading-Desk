# ARCHITECTURE: tidy_drive_notes_only V1.0 (Builder 5, 2026-12-10; status: DRAFT)

Source of every fact: ASK.md (request by Tidy, design by the lab owner 17:04Z, ruling 1), SCOPE.md, answers.toml, decisions.toml.

## 1. Identity
| field | value |
|---|---|
| tool | tidy_drive_notes_only: the next edition of tools/disk/tidy_drive.py |
| version | V1.0 of the edition (design: "next edition") |
| area | lab program, tools/disk (level C, card tools/cards/tidy_drive.md l.3) |
| owner seat | TESTLAB seat installs it (design "How the edition reaches tools/disk") |
| reviewers | the keeper's independent reviewer at each step, tester5 at T2/T3 |
| status | DRAFT |
| asked by | Tidy, 9 Dec 2026 17:55Z (20261209T175548Z_tidy_9df00e), again 10 Dec 16:56Z |
| related | tools/disk/tidy_drive.py (copied whole), its card R1-R15, tools/tests/run_tests.py TD1-TD24 |

## 2. Purpose and scope
### 2.1 The question it answers
For a path whose owner's yes says keep = notes, purge puts back only notes and links and deletes every other file, small data files too, once ask and hold have found no code file that names the path.
### 2.2 What it does NOT do
See SCOPE.md "Not its job": no delete without the owner's yes; a row without keep works as today (R7); no reuse of an old yes; no MOVE; never, never_words, reach, named_in, open files, restore, report, release, sandbox and openfiles unchanged; it never writes team.toml.
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| Tidy | tools/tidy_drive.py ask OWNER --why TEXT --keep notes PATH, then hold, then purge | the ask file, the HOLD and PURGE receipts |
| the owner | reads the ask file before his yes | frees_gb, keep, readers |
### 2.4 Done means
TD25-TD27 pass on the staged copy and fail on the live file; TD1-TD24 pass unchanged. Accepted when (ASK.md): ask --keep notes on Tidy's list says what a purge frees (about 70 GB) and names any code that reads it, with the search line under 90 s.

## 3. Requirements
### 3.1 Functional
| id | the tool must | test |
|---|---|---|
| F1 | keep = notes row: purge deletes small non-note files (DELETED), puts back notes and links (PUT_BACK) (card R7) | TD25 |
| F2 | row without keep, or receipt without keep: as today; keep "Notes " works, "all" refused | TD25 |
| F3 | ask --keep notes: keep = notes, frees_gb counts small non-notes by the hard-link rule, last line says only notes go back (R13) | TD26 |
| F4 | code search: readers listed by ask, hold refuses a reader or UNKNOWN; longer names, files inside the path and code_skip folders are not readers (R16) | TD27 |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | one walk of the code roots per command, stopped at code_search_seconds (90) | the code search line |
| N2 | memory peak | each code file read at most 2,000,000 bytes | design step 3 |
| N3 | disk written per run | only the TSV ask file and receipts, as today | receipts |
| N4 | cores | 1 | design (one walk) |
| N5 | same output every time | readers sorted | TD27 |
| N6 | availability | N/A: a command, not a service | - |
| N7 | slow never means no readers | past the limit every open path is UNKNOWN | TD27 (code_search_seconds = 0) |
### 3.3 Constraints
Tests work on planted copies only and never touch ${DATA_DRIVE} (card R6). Settings come from team.toml [tidy_drive], the owner's locked file.
### 3.4 Owner laws that apply
Never delete without the owner's yes (ASK.md Not its job); raw data never deleted (R12); a folder goes only after a check that nothing reads it (lesson of 9 Dec 2026).

## 4. Context
```
approved/tidy/YES_*.tsv, team.toml, held drive paths, code roots --> [ tidy_drive.py ask / hold / purge ] --> ASK file, HOLD and PURGE receipts --> Tidy, the owner
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| approved/tidy/YES_*.tsv | in | path, owner, said_utc, said_by, source, optional keep | answers.toml input | the owner |
| team.toml [tidy_drive] | in | keep_small_mb, reach, never, named_in, code_roots, code_ext, code_skip, code_search_seconds | design Settings | the owner |
| ops/tidy/receipts | in and out | HOLD and PURGE TSV | answers.toml output_row | Tidy |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | size | checked how | rebuild if missing |
|---|---|---|---|---|---|---|
| yes rows | - | approved/tidy/YES_*.tsv | TSV, keep optional | small | read_tsv required columns, keep read apart | N/A: the owner writes it |
| HOLD receipt | - | ops/tidy/receipts/HOLD_UTC.tsv | TSV, keep optional | small | hold_rows, keep default empty | N/A: written by hold |
| code files | code_roots, code_ext, code_skip | under each root | text, at most 2,000,000 bytes | per file | os.walk with onerror | N/A: missing root means UNKNOWN |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| ASK file | as today's ask | TSV (not parquet: R3 is not in the design's rules) | old seven columns, then keep, readers | the owner |
| HOLD receipt | ops/tidy/receipts | TSV | today's head plus keep last | purge |
| PURGE receipt | ops/tidy/receipts | TSV | status DELETED or PUT_BACK per file | Tidy |
### 5.3 Time
N/A for market time: no market day is read (real_days = no). said_utc is the owner's yes time in UTC; purge runs after hold_hours as today.
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| no reader found | readers "-" | a blank |
| root missing, unreadable or limit passed | readers "UNKNOWN: WHY", hold refuses | "-" |
| keep not empty or notes | REFUSED PATH: keep = V is not empty or notes | held |
| ask without --keep | keep empty, readers "-" (no search) | - |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 settings | today's settings loader | team.toml | s dict | code_ext and code_skip default to the design's lists; code_roots has no default |
| L2 readers | yes_rows, hold_rows | TSV files | rows with keep | keep read apart, default empty |
| L3 compute | code_readers, PurgeView(notes) | paths, s | readers, frees_gb | one regex (R4 l.215-216), one walk |
| L4 writers | cmd_ask, hold_core, cmd_purge | L3 | ASK file, receipts | new columns last |
| L5 entry | argument parser | ask --keep notes | exit codes | --keep takes only notes |
### 6.2 Components
```
src/tidy_drive.py  (one file, a copy of tools/disk/tidy_drive.py with the design's 8 steps)
  main -> cmd_ask -> code_readers, PurgeView
       -> cmd_hold -> yes_rows, code_readers, hold_core
       -> cmd_purge -> hold_rows
```
### 6.3 The quantity register
| quantity | defined in | unit | inputs | card name |
|---|---|---|---|---|
| readers of a path | code_readers | file list | code roots, paths | R16 |
| frees_gb | PurgeView | GB | held files, notes flag | R13 |
| is a note | NOTE_EXT (l.48) | - | file name | R7 |
### 6.4 Processes, threads and limits
One process; the code search stops at code_search_seconds (default 90) and marks every open path UNKNOWN.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| --keep other than notes | refuses the command | as today's argument refusal | stderr |
| ask row with readers or UNKNOWN | row written, last line adds the count | 1 | ASK file |
| hold row with reader | REFUSED PATH: code names it (FILES) | 1 | stdout |
| hold row UNKNOWN | REFUSED PATH: readers UNKNOWN (WHY) | 1 | stdout |
| done | | 0 | receipts |
### 6.6 Speed and memory design
One walk per command, all paths in one compiled regex; code_skip names (entries ending in * as prefixes) and the asked paths pruned in place; followlinks False; files over 2,000,000 bytes not read.
### 6.7 Same output every time
Readers sorted, joined with "; ", first 5 and +N more.
### 6.8 Extension
A new keep value needs a new card rule and a new yes; nothing else reads keep.

## 7. Interfaces
### 7.1 The one command
```
python3 src/tidy_drive.py ask <owner> --why <text> [--keep notes] <path ...> | hold <yes_file> [--dry] | purge (the edition of tools/disk/tidy_drive.py, same commands, settings from team.toml [tidy_drive]: keep_small_mb, reach, never, named_in, code_roots, code_ext, code_skip, code_search_seconds)
```
| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| ask | what a purge frees, readers | OWNER, --why, --keep notes, paths or --paths-from | ASK file | 0 / 1 |
| hold | holds yes rows, searches again | yes file, --dry | HOLD receipt | 0 / 1 |
| purge | deletes or puts back after hold_hours | none new | PURGE receipt | as today |
### 7.2 Files and APIs other tools read
ASK file and HOLD receipt: new columns last, so readers of old files still work (design step 4).
### 7.3 TOOL.json
N/A: the lab program has its card tools/cards/tidy_drive.md instead.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | the lab's python3 | - | PSF |
| stdlib only | csv, datetime, os, re, shutil, stat, subprocess, sys, time | B4 list | PSF |
### 8.2 Code rules
docs/CODING.md; no machine path typed in code: code_roots and the rest come from team.toml.
### 8.3 Shared code and copies
| copy in the home | source | role | sha16 | patched |
|---|---|---|---|---|
| src/tidy_drive.py | ${HOME_DIR}/dev/AI_Trading_Team/tools/disk/tidy_drive.py | code | taken at B7 | yes: design steps 1-8 |

## 9. Where everything is placed
### 9.1 The home
```
testlab/tools/tidy_drive_notes_only/
  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/tidy_drive.py
  tests/   (the tester's)
```
### 9.2 Outside the home
| what | where |
|---|---|
| staged copy | testlab/requests/tidy_drive_notes_only/staged/tidy_drive.py |
| live file | tools/disk/tidy_drive.py, installed by the seat through testlab/keeper/lab_install.py |
| receipts | ops/tidy/receipts |

## 10. Settings
| key | meaning | example | required |
|---|---|---|---|
| keep_small_mb | small file size | 5 | yes (today) |
| code_roots | where code is searched | ${HOME_DIR}/dev, ${HOME_DIR}/volat_release | no: missing means UNKNOWN |
| code_ext | code file endings | .py .sh .toml .json .md ... | no: default list |
| code_skip | folders never entered | OPENLOG_V9, .git, .venv* ... | no: default list |
| code_search_seconds | search limit | 90 | no: default 90 |

## 11. Running it on the Mac
### 11.1 Runner job
N/A: Tidy runs it by hand through tools/tidy_drive.py.
### 11.2 Live services (if any)
N/A: no service.

## 12. Tests
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| L2-L4 | tools/tests/run_tests.py TD25-TD27 | planted am3 folder, planted code root | Examples 1-3 | the planted lab |
### 12.2 Proof of meaning
Examples 1-3 of ASK.md worked by hand: .parquet 9,952 bytes DELETED, ARCHITECTURE.md 6,537 bytes PUT_BACK.
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| fail before | TD25-TD27 fail on the live file | lab_install.py gate |
| unchanged | TD1-TD24 pass | full set once on the live file (NA004) |
| code rules | check_code.py clean | tools/check_code.py |
### 12.4 Change and refactor gate
Rows without keep must give today's output: TD1-TD24 and TD25's no-keep case.
### 12.5 Performance
Ask --keep notes on Tidy's real list (dry) with the search line under 90 s; if over, a wider code_skip, never a bigger limit.

## 13. Release and install
| step | command | where | proof |
|---|---|---|---|
| 1 stage | copy src/tidy_drive.py to the staged path | testlab/requests | - |
| 2 install | python3 testlab/keeper/lab_install.py install ... tidy_notes_only | tools/disk/tidy_drive.py | INSTALLS.tsv, .pre_TESTLAB_ copy |
| 3 full tests | TD1-TD24 on the live file | tools/tests | run output |
| 4 notice | one notice to the owner: the four team.toml lines are ready | - | - |

## 14. Operations
### 14.1 Watching it
The code search line prints roots, files read, seconds and skipped.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| code_roots not set | readers UNKNOWN | hold refuses, nothing deleted | the owner adds the team.toml lines |
| search too slow | UNKNOWN: search passed 90 s | hold refuses | widen code_skip |
| reader found | readers column | hold refuses | a new ask after the code stops reading it |
### 14.3 Runbook
ask --keep notes, the owner's yes with keep = notes, hold, purge after hold_hours; restore as today.

## 15. Safety
A row with any reader or UNKNOWN is never held. never paths and raw stores are refused first (R1, R12). Hold time and restore stay the guard for a path built from parts.

## 16. Documents of the tool
| file | holds |
|---|---|
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml, decisions.toml | the contract and its meanings |
| tools/cards/tidy_drive.md | R7, R13 changed, R16 new |

## 17. Decisions
| id | decision | options considered | why this one | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1-D10 | decisions.toml rows 1-10 | as in the design | the design's Meanings decided | as written there | ASK.md design, 10 Dec 17:04Z |

## 18. Words used
| word | means |
|---|---|
| note | a NOTE_EXT name under keep_small_mb, or a link |
| reader | a code file under code_roots, outside the path, naming the path or its last two names |
| UNKNOWN | the search could not say; hold refuses |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| a path built from parts is not found | risk | hold time and restore guard it | design Hazards |
| a wrong code_skip hides a reader | risk | the seat may drop scratch | TESTLAB seat |
| team.toml lines not yet added | question | until then every notes row is refused | the owner |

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
