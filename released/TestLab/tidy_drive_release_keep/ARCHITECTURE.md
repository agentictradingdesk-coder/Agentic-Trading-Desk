# ARCHITECTURE: tidy_drive_release_keep V1.0 (Builder 2, 2026-12-15; B8 register 2026-12-16; status: BUILT, T3 passed)

Source of every fact: ASK.md (request by Tidy, design by the TESTLAB seat from the lab owner's decision,
ops/labowner/20261215T061418Z_for_testlab.md section 1), SCOPE.md, answers.toml, decisions.toml, and the live
tools/disk/tidy_drive.py (cmd_release l.894-948, yes_rows l.597-606, KEEP_VALUES l.60, hold_core l.780-812).

## 1. Identity
| field | value |
|---|---|
| tool | tidy_drive_release_keep: the next edition of tools/disk/tidy_drive.py |
| version | V1.0 of the edition (ASK.md Job: "A next edition of tools/disk/tidy_drive.py") |
| area | lab program, tools/disk (card tools/cards/tidy_drive.md) |
| owner seat | TESTLAB seat installs it (ASK.md: filed by the TESTLAB seat) |
| reviewers | the keeper's independent reviewer at each step; the tester at T2/T3 |
| status | BUILT: B7 passed, T3 passed (195 of 195 tests, 100% lines, 59 of 60 planted faults caught, 1 equivalent named), proven at T3, receipt .keeper/t3_outside.json |
| asked by | Tidy, 15 Dec 2026 (20261215T060605Z_tidy_5f9f5c, 20261215T060621Z_tidy_58373f, 20261215T110357Z_tidy_8558a3); yes by the lab owner 06:14Z |
| related | tools/disk/tidy_drive.py (last edition tidy_drive_readers_v1_1), its card R7, R15, R16; tools/tests/run_tests.py |

## 2. Purpose and scope
### 2.1 The question it answers
A seat's release list may say keep = notes for a path, so its release frees the folder whole (small data files too, only notes and links go back) instead of only its big files (ASK.md Requester, Job).
### 2.2 What it does NOT do
See SCOPE.md "Not its job": no new keep value (no "none"); never-list paths and KEEP rows still refuse first; it never registers a seat's list in team.toml; every other rule of release, hold and purge unchanged; no settings change.
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| Tidy | python3 tools/disk/tidy_drive.py release [--dry], then purge | the printed lines, RELEASE_ROWS_<UTC>.txt, HOLD and PURGE receipts |
| a seat (e.g. baker) | writes its release list with an optional keep column | - |
### 2.4 Done means
ASK.md Accepted when: the three examples hold, each with a test that fails on today's tidy_drive.py and passes on the new one; every existing tidy_drive test still passes; card R15 gets the line "a release row may carry keep = notes, read and checked as a yes row's keep (R7, R16)".

## 3. Requirements
### 3.1 Functional
| id | the tool must | test |
|---|---|---|
| F1 | a release row with keep = notes is held with keep = notes; purge deletes the small .parquet and puts back README.md and the link (R7) | test_known_example1_keep_notes_deletes_data_puts_back_note_and_link: proven at T3, receipt .keeper/t3_outside.json |
| F2 | a list without the keep column, or the column empty: exactly as today, every file under keep_small_mb goes back | test_known_example2_no_keep_puts_every_small_file_back[no_column], [empty], test_real_list_without_keep_column_is_released_as_today (both real_sample lists): proven at T3, receipt .keeper/t3_outside.json |
| F3 | keep = none (and all, yes, notes2, note, -, 0) refused with "REFUSED <path>: keep = <V> is not empty or notes" (V as written in the list), counted bad, nothing held | test_planted_example3_other_keep_values_refused_nothing_held, test_property_any_other_value_is_refused: proven at T3, receipt .keeper/t3_outside.json |
| F4 | keep = notes row whose path a .py under code_roots names: refused by hold_core's R16 check, nothing held | test_planted_example3_code_named_notes_row_refused_by_r16[full], [join]: proven at T3, receipt .keeper/t3_outside.json |
| F5 | keep read case-blind after strip ("Notes " is notes) | test_known_keep_is_read_case_blind_after_strip, test_property_notes_or_empty_in_any_case_is_kept_normalised: proven at T3, receipt .keeper/t3_outside.json |
| F6 | never-list paths and rows outside the seat's roots still refuse with keep = notes; --dry writes and moves nothing | test_planted_never_list_path_still_refused_with_keep_notes, test_planted_row_outside_roots_still_refused_with_keep_notes, test_known_dry_writes_and_moves_nothing: proven at T3, receipt .keeper/t3_outside.json |
| F7 | every existing tidy_drive test (tidy_drive_notes_only P-, tidy_drive_readers R-) still passes; the examples fail on today's file | test_known_existing_test_stays_green (all cases), test_speed_existing_test_stays_green, test_known_today_fails_the_examples: proven at T3, receipt .keeper/t3_outside.json |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | as now; the R16 search runs only for keep = notes rows (ASK.md Speed budget) | test_speed_release_of_200_notes_rows_with_300_code_files, test_speed_the_release_command_runs_as_a_program: proven at T3, receipt .keeper/t3_outside.json (whole suite 24.6 s) |
| N2 | memory peak | as now (one more short text per row) | design |
| N3 | disk written per run | as now: RELEASE_ROWS file and receipts | receipts |
| N4 | cores | 1 | one process |
| N5 | same output every time | rows in list order, as now | existing tests |
| N6 | availability | N/A: a command, not a service | - |
| N7 | old lists | a list without keep reads as today | Example 2 |
### 3.3 Constraints
Tests work on planted copies only and never touch ${DATA_DRIVE} (card R6). Settings come from team.toml [tidy_drive] and [[tidy_drive.release]], the owner's locked file; no settings change (ASK.md Generic).
### 3.4 Owner laws that apply
Never delete what code reads (R16, lesson of 9 Dec 2026); raw data never deleted (R12); a seat's release counts as its yes only inside its registered roots (R15).

## 4. Context
```
team.toml [[tidy_drive.release]] -> seat release list TSV (path, time_utc, keep?) -> [ tidy_drive.py release ] -> hold_core -> HOLD receipt -> purge -> PURGE receipt -> Tidy
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| seat release list | in | path, time_utc, optional keep | answers.toml input | the seat |
| team.toml [[tidy_drive.release]] | in | seat, list, roots | as now | the owner |
| team.toml [tidy_drive] | in | keep_small_mb, never, code_roots, code_ext, code_skip, code_search_seconds | as now | the owner |
| ops/tidy/receipts | out | HOLD (keep column), PURGE | as now | Tidy |
| ops/tidy/checks/RELEASE_ROWS_<UTC>.txt | out | refused and skipped rows | as now, one new refusal wording | Tidy |

## 5. Data
### 5.1 Inputs
Example of a release list (TSV, tab-separated, header first):
```
path	time_utc	keep
${DATA_DRIVE}/baker/am3	2026-12-15T11:03:50Z	notes
${DATA_DRIVE}/baker/old_runs	2026-12-15T11:03:50Z
```
| input | setting key | path | format | size | checked how | rebuild if missing |
|---|---|---|---|---|---|---|
| release list | [[tidy_drive.release]] list | as registered | TSV: path, time_utc (YYYY-MM-DDTHH:MM:SSZ), keep optional | small (2,992 rows in ASK_baker example) | read_tsv required columns; keep read apart, default empty | N/A: the seat writes it; missing list prints "no list at" as now |
| files under each path | - | the released paths | files | any | size_newest, as now | N/A |
| code files | code_roots, code_ext, code_skip | under each root | text | per file | hold_core's R16 search, as now | N/A |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| HOLD receipt | ops/tidy/receipts | TSV (not parquet: a lab program, answers.toml input) | as now; keep column carries the row's keep | purge, Tidy |
| PURGE receipt | ops/tidy/receipts | TSV | as now | Tidy |
| RELEASE_ROWS_<UTC>.txt | ops/tidy/checks | text lines | as now plus "REFUSED <path>: keep = <V> is not empty or notes" | Tidy |
### 5.3 Time
N/A for market time: no market day is read (answers.toml real_days = no). time_utc is when the seat released the path (UTC), checked as now.
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| no keep column, or keep empty | keep empty: today's put-back | refused |
| keep not empty or notes | REFUSED <path>: keep = <V> is not empty or notes | held |
| keep = notes, code names the path | hold_core's R16 refusal, as for yes rows | held |
| keep = notes, readers UNKNOWN | hold_core's UNKNOWN refusal | held |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 settings | today's settings loader, release_regs | team.toml | s, regs | unchanged |
| L2 readers | read_tsv | release list | rows with keep | keep optional, default empty |
| L3 compute | the keep check in cmd_release | row["keep"] | keep or REFUSED note | KEEP_VALUES l.60, one list |
| L4 writers | hold_core, cmd_purge | release rows | receipts | unchanged |
| L5 entry | argument parser: release [--dry] | - | exit 0 / 1 | unchanged |
### 6.2 Components
```
src/tidy_drive.py  (one file, the only file of src/: a copy of tools/disk/tidy_drive.py, sha16 b2ef92452907b932, with the design's 3 changes in cmd_release, src l.895-955; no new function)
  main -> cmd_release -> release_regs, read_tsv(lst, ["path","time_utc"], ("keep",)), keep check -> hold_core (R16 for notes)
       -> cmd_purge (R7 for notes)
```
Order in cmd_release for each row: plain path and time check (as now), then the keep check (new), then the already-held, gone, roots and newer checks (as now). hold_core's never-list and KEEP refusals then come first among its own checks, as now.
### 6.3 The quantity register
| quantity | defined in | unit | inputs | card name |
|---|---|---|---|---|
| allowed keep | KEEP_VALUES (l.60) | - | - | R7 |
| is a note | NOTE_EXT | - | file name | R7 |
| readers of a path | code_readers | file list | code roots | R16 |
### 6.4 Processes, threads and limits
One process; the code search as now (code_search_seconds, default 90), run by hold_core only for keep = notes rows.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| keep not empty or notes | note REFUSED, bad += 1, row skipped | 1 | stdout and RELEASE_ROWS_<UTC>.txt |
| keep = notes and a reader found | hold_core refuses the path | 1 | stdout |
| every other refusal | as now | as now | as now |
| nothing refused | rows held | 0 | HOLD receipt |
### 6.6 Speed and memory design
No change: one more column read; the R16 walk only when a held row has keep = notes.
### 6.7 Same output every time
Rows kept in list order, as now; no wall clock in rows (the file name stamp as now).
### 6.8 Extension
A new keep value needs a new card rule and a new ask (ASK.md Not its job); KEEP_VALUES is the one list.

## 7. Interfaces
### 7.1 The one command
```
python3 src/tidy_drive.py release [--dry] (the same command and argument as the released tidy_drive, nothing new to type; ask, check, hold, purge, restore, report, sandbox and openfiles unchanged. Settings from team.toml [tidy_drive] and [[tidy_drive.release]] as now, no settings change: ASK.md Design, Generic)
```
| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| release | holds each seat's released rows with their keep | --dry | HOLD receipt, RELEASE_ROWS file | 0 / 1 |
| purge | deletes or puts back per keep | as now | PURGE receipt | as now |
### 7.2 Files and APIs other tools read
HOLD receipt: no new column; its keep column (already there) now shows notes for such release rows.
### 7.3 TOOL.json
N/A: the lab program has its card tools/cards/tidy_drive.md instead.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | the lab's python3 | - | PSF |
| stdlib only | as the released file (B4 list) | B4 | PSF |
### 8.2 Code rules
docs/CODING.md; no machine path typed in code; no new function, three changed lines in cmd_release (ASK.md Steps 1-3).
### 8.3 Shared code and copies
| copy in the home | source | role | sha16 | patched |
|---|---|---|---|---|
| src/tidy_drive.py | ${HOME_DIR}/dev/AI_Trading_Team/tools/disk/tidy_drive.py | code | base b2ef92452907b932 (live file when copied at B7, as the B7 ruling's proof printed, .keeper/state.json rulings[0]); src as tested at T3: 94c9d7aba34688f4 (.keeper/t3_outside.json hash) | yes: design steps 1-3 in cmd_release: read_tsv(lst, ["path", "time_utc"], ("keep",)); keep = r["keep"].strip().lower(), a value not in KEEP_VALUES is the note "REFUSED <path>: keep = <V> is not empty or notes", bad += 1, row skipped; the release row's "keep": keep |

## 9. Where everything is placed
### 9.1 The home
```
testlab/tools/tidy_drive_release_keep/
  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/tidy_drive.py
  tests/   (the tester's)
```
### 9.2 Outside the home
| what | where |
|---|---|
| live file | tools/disk/tidy_drive.py, installed by the TESTLAB seat |
| receipts | ops/tidy/receipts |
| refused rows | ops/tidy/checks/RELEASE_ROWS_<UTC>.txt |

## 10. Settings
| key | meaning | example | required |
|---|---|---|---|
| [[tidy_drive.release]] seat, list, roots | a seat's release list | baker, its list, its roots | as now |
| keep_small_mb, code_roots, code_ext, code_skip, code_search_seconds | as now | 5, ... | as now |
No new key (ASK.md Generic).

## 11. Running it on the Mac
### 11.1 Runner job
N/A: Tidy runs it by hand.
### 11.2 Live services (if any)
N/A: no service.

## 12. Tests
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| L2-L4 | tests/test_tidy_drive_release_keep.py and tests/test_extra_*.py (the tester's) | planted release list and folder (1 KB .parquet, README.md, folder link), planted code root holding one unrelated .py (B7 ruling, .keeper/state.json rulings[0]), planted copies of the two real_sample lists | Examples 1-3, 195 tests | the planted lab; 195 passed, proven at T3, receipt .keeper/t3_outside.json |
### 12.2 Proof of meaning
Example 1 worked by hand: the .parquet DELETED, README.md and the link PUT_BACK; Example 3: keep = none REFUSED, notes row named by a .py REFUSED by R16.
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| fail before | the example tests fail on the live file | test_known_today_fails_the_examples: proven at T3, receipt .keeper/t3_outside.json |
| unchanged | every existing tidy_drive test passes | test_known_existing_test_stays_green: proven at T3, receipt .keeper/t3_outside.json |
| coverage | every line of src/ run | 1001 of 1001 statements (100%): proven at T3, receipt .keeper/t3_outside.json |
| planted faults | 60 sampled of 3753; 59 caught, 1 equivalent (tidy_drive.x_owner_of__mutmut_9, reason in answers.toml survivor_reasons) | proven at T3, receipt .keeper/t3_outside.json |
| code rules | check_code.py clean | the keeper's B7 level-1 check (pyright, ruff, rules), passed at B7 |
### 12.4 Change and refactor gate
A list without keep gives today's output: Example 2 and the existing tests.
### 12.5 Performance
As now; no new walk.

## 13. Release and install
| step | command | where | proof |
|---|---|---|---|
| 1 stage | copy src/tidy_drive.py to the staged path | testlab/requests | - |
| 2 install | the TESTLAB seat's lab_install | tools/disk/tidy_drive.py | INSTALLS.tsv |
| 3 full tests | every tidy_drive test on the live file | tools/tests | run output |
| 4 card | R15 line added (ASK.md Accepted when 3) | tools/cards/tidy_drive.md | the card |

## 14. Operations
### 14.1 Watching it
The printed release lines and RELEASE_ROWS file, as now.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| bad keep value | REFUSED line | row not held, exit 1 | the seat fixes its list |
| code names a notes path | R16 refusal | not held | release it with keep empty, or stop the code first |
| search too slow | UNKNOWN | not held | widen code_skip |
### 14.3 Runbook
release [--dry], then purge, as now; restore as now.

## 15. Safety
A notes row with any reader or UNKNOWN is never held; never paths and KEEP rows refuse first (ASK.md Not its job); hold time and restore stay as now.

## 16. Documents of the tool
| file | holds |
|---|---|
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml, decisions.toml | the contract and its decisions |
| tools/cards/tidy_drive.md | R15 line added |

## 17. Decisions
| id | decision | options considered | why this one | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1-D6 | decisions.toml rows 1-6 | as in ASK.md's design | the design's steps and Meanings decided | as written there | lab owner, 15 Dec 06:14Z |

## 18. Words used
| word | means |
|---|---|
| release list | a seat's TSV of paths it gives up, registered in team.toml |
| keep | empty (small files go back) or notes (only notes and links go back) |
| note | a NOTE_EXT name under keep_small_mb, or a link |
| reader | a code file under code_roots naming the path (R16) |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| a seat writes keep = notes on a folder read through a path built from parts | risk | hold time and restore guard it, as for yes rows | card R16 |
| card R15 line | revisit | at install | TESTLAB seat |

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
