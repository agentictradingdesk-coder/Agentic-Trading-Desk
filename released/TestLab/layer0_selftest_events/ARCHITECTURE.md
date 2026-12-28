# ARCHITECTURE: layer0_selftest_events V0.1 (Builder, 2026-12-19; status: built and tested, made equal to the code at B8)

Sources: ASK.md (Baker's request of 03:33Z, the night lab owner's design of about 04:05Z, lab owner rulings 1 and 2), SCOPE.md, answers.toml (the
contract), decisions.toml, the B3 look-up, the code in src/, and these files of LAYER0_V1_2_4: run_day_v48.py (sha16 e5b6fbf3db3324a3; the parts
named by line below), layer0.sh, bin/home_v1.py, VENDOR.tsv. Line numbers are those of that run_day_v48.py. Names in capitals stand for a value.
Test results are those of the keeper's runs at B7 and T3 on 2026-12-19 (.keeper/state.json, .keeper/real_run.log).

## 1. Identity
| field | value |
|---|---|
| tool | layer0_selftest_events (testlab/tools/layer0_selftest_events) |
| version | V0.1; it makes the next edition of LAYER0_V1_2_4 |
| area | Metric_Production (layer 0) |
| owner seat | Builder (build), the lab owner TESTLAB (design, rulings, release), Baker (request) |
| reviewers | the step keeper's independent reviewer (B1 to B6, J1, T2); the tester (T steps) |
| status | built; every step up to X1 ticked; not released |
| asked by | Baker, 19 Dec 2026 03:33Z |
| related | LAYER0_V1_2_4 (the base, read only); recorder_book_conn_log (the staging pattern) |

## 2. Purpose and scope
### 2.1 The question it answers
Is layer 0's program right, whatever the load of the Mac? In the base, five of the 117 self-tests also fail when the Mac is only slow, and the
day is then not built (code 4).
### 2.2 What it does NOT do
| expected thing | who does it instead |
|---|---|
| release or install the edition, move the pins | the TESTLAB seat, between two builds |
| change how a day is built, or the gate | nobody: everything before the self-test part stays byte for byte the same |
| drop, skip or loosen a test | nobody |
| build a day | layer 0 itself |
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| the tester | stages editions, plants delays and wrong programs in copies of them | the PASS, FAIL and SELFTEST lines, exit codes |
| the TESTLAB seat | stages the edition it releases | the STAGED line |
| Baker | nothing to run; reads the build job's log | the SELFTEST line |
### 2.4 Done means
ASK.md "Accepted when", point by point:
| point | state |
|---|---|
| a planted 10 s delay before each stand-in program: every test passes | met at T3, in shards (12.2), not as one run that prints 117 of 117 |
| a real build that starts at a load over 40 passes | OPEN: the tool builds no real day; to be seen after the release |
| for each of the five tests a planted wrong program still makes it fail | met at T3 |

## 3. Requirements
### 3.1 Functional
Tests without a file name are in tests/test_layer0_selftest_events.py; test_real_* are in tests/test_real_layer0_selftest_events.py.
| id | the tool must | tests |
|---|---|---|
| F1 | copy BASE_DIR into a new or empty EDITION_DIR; only the run_day file and VENDOR.tsv differ, no file is added or missing | test_known_stage_changes_two_files_only, test_real_stage_changes_two_files |
| F2 | keep everything before the self-test part of the run_day file byte for byte (lines 1 to 3926) | the same two |
| F3 | give the run_day row of VENDOR.tsv the new home_sha16 and bytes, and change nothing else in that file | test_recount_vendor_row |
| F4 | refuse with exit 2 before any write: a missing or wrong argument, EDITION_DIR not empty or inside BASE_DIR, a place not found exactly once, not exactly one run_day row that fits | test_planted_refused_before_any_write (16 cases), test_real_refused_inside_the_release |
| F5 | editions 12 and 15: the second stand-in pool ends only after the stand-in engine's marker | test_known_changed_test_passes_on_the_right_program, test_real_delay_before_each_stand_in |
| F6 | edition 15: the first stand-in pool ends only after the second has started (D7) | the same two |
| F7 | edition 17 GO: GO 2 s after the wait line | test_known_go_is_written_after_its_event |
| F8 | edition 18, day sealed: GO after the line "the second pool ended rc 5 AFTER the seal" | the same |
| F9 | edition 18, day not sealed: no GO; the run stops by itself | the same |
| F10 | an event that never comes: the test fails, its FAIL line names the event, and the run ends | test_planted_missing_event_is_named, test_planted_silent_gate_waits_the_whole_limit_then_ends |
| F11 | a run that ended without the awaited line fails without sitting out wait_limit_s | test_planted_ended_run_fails_at_once |
| F12 | a gate that starts the engine without GO: the edition 17 GO test fails, the last line says SELFTEST FAIL, the job ends with code 4; the number of failed tests is only printed (ruling 1) | test_real_example_3_job_ends_with_code_4 |
| F13 | the same test names, in the same order, and the same count as the base | test_real_whole_selftest_passes, test_recount_names_of_the_gate_part |
| F14 | gate tests: the second stand-in pool ends only after the run has seen the first one end (change H) | test_known_first_pool_slow_to_exit |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | staging | under 300 s (design) | test_speed_stage_of_the_real_home passed at T3; the seconds themselves are in each STAGED line |
| N2 | one full self-test run | about 14 min at high load in J20274657 (design) | under 519 s beside 26 other jobs (all real tests together took 519 s at T3); base and edition alone on a quiet Mac: not measured |
| N3 | memory | one program text in memory (483,635 bytes, VENDOR.tsv row); files copied by shutil | not measured |
| N4 | disk written | one layer 0 home per edition | not measured |
| N5 | same output | the same base and wait_limit_s give the same files | test_property_any_wait_limit stages twice and compares |
### 3.3 Constraints
The lab's Mac; Python of testlab/.venv, standard library only. No heavy run from 07:00Z until that day's layer 0 log says SELFTEST PASS 117 of
117. The edition's run_day file keeps running under layer 0's own Python with no new package.
### 3.4 Owner laws that apply
The design names R1, R3, R6, R7, R9, R12, R13, R15, R16 and lessons TA168, TA171, TA177. "REAL DATA, ALWAYS" (testlab/keeper/RULES.md): the
stage reads the released home as it is; it reads no day.

## 4. Context
```
 BASE_DIR (a released layer 0 home)  == stage ==)  EDITION_DIR  == the TESTLAB seat's release steps ==)  the next layer 0
                                                       |
                                     run_day file --selftest (started by layer0.sh)  ==)  PASS and FAIL lines, the SELFTEST line
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| LAYER0_V1_2_4 | in | the whole home | each place to change found exactly once | TESTLAB (the LAYERS seat is not waited for) |
| layer0.sh of the edition, unchanged | out | runs the self-test; exit 1 becomes the job's code 4 (line 116) | exit 0 or 1 | TESTLAB |
| bin/home_v1.py of the edition, unchanged | out | check compares the files with VENDOR.tsv and with the RELEASE json | see section 19 | TESTLAB |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| the base home | --base | BASE_DIR | folder | 1,228 vendored files (the CHECK line of the request's log) | a folder with VENDOR.tsv | refuse, exit 2 |
| the run_day file | found by its VENDOR.tsv row | in BASE_DIR | Python source, UTF-8 | 483,635 bytes | every old text exactly once, after the line that opens the self-test part | refuse, exit 2 |
| VENDOR.tsv | - | BASE_DIR/VENDOR.tsv | tab text, 7 columns | about 1,230 lines | one fitting run_day row | refuse, exit 2 |
| the wait limit | --wait-limit-s | - | whole seconds | - | at least 1 | default 600 |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| the edition | EDITION_DIR | a folder as the base, every file and folder writable by its owner | - | the tester, the release steps |
| the STAGED line | printed | text for a person, name=value pairs | base_dir, edition_dir, program, base_sha16, edition_sha16, vendor_sha16, bytes, changes, files, wait_limit_s, copy_s, change_s, total_s | the tester, the seat |
| the self-test's lines | printed by the edition | text for a person | answers.toml output_row | the tester, Baker |
### 5.3 Time
Only elapsed seconds of the running machine. No stored time stamp is read, so nothing can look ahead.
### 5.4 Empty values and refusals
| case | word shown | never |
|---|---|---|
| a refused stage | REFUSED and the reason, exit 2 | a half edition |
| an event that never came | FAIL, the test's name, then "; never came: " and the event | a PASS, or a FAIL that does not name it |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L3 entry (src/layer0_selftest_events.py) | Parser, arguments, main: arguments, refusals, exit codes, the STAGED line | command line | printed line, exit code | a wrong argument is refused before anything is read |
| L2 stage (src/lse_stage.py) | check_folders, find_program, copy_writable, remove_unfinished, sha16, stage; RefusedError | BASE_DIR | EDITION_DIR | all changes or none |
| L1 changes (src/lse_changes.py) | CHANGES, the list of (old text, new text); OPENS, the line that opens the self-test part; line, which builds the changes of test lines; apply, which puts the list into a text | the program's text, wait_limit_s | the new text, or the places that do not fit | pure text, no file |
### 6.2 Components: what changes in the edition's run_day file
CHANGES holds 30 places: 19 pieces of code and 11 test lines. Their exact old and new texts stand only in src/lse_changes.py, under the names in
the second column; to make a small input that fits, take the old texts from there. In the new texts, @WAIT_LIMIT_S@ stands for wait_limit_s.
| change | name in src/lse_changes.py | place in LAYER0_V1_2_4 | new behaviour |
|---|---|---|---|
| A | ENGINE_MARK | FAKE_ENG8, after line 4529 | writes the marker file that the variable FAKE_ENGINE_MARK names, if set (D2) |
| F | ENGINE_LIMIT | FAKE_ENG8, line 4531 | 60 becomes wait_limit_s (D5) |
| B | POOL_2, first part | FAKE_DB, lines 4005 to 4007 | with FAKE_ENGINE_MARK set, the second pool waits for that file; else it sleeps FAKE_POOL2_SLOW as before (D3) |
| H | POOL_2, second part | the same place, before the FAKE_POOL2_RC return | with FAKE_POOL2_LOG set, the second pool then also waits for "SPLIT LAYER 0 " in that log: the run has seen the first pool end (ruling 2, point 4) |
| D7 | POOL_1 | FAKE_DB, lines 4002 to 4004 | with FAKE_POOL1_WAIT set, the first pool waits until ARGS_second_early.txt is there and not empty (condition b); else it sleeps FAKE_POOL1_SLOW as before |
| the waits of the pools | POOL_WAIT | FAKE_DB, before its main | wait_event polls every 0.1 s, at the limit writes the note and goes on; filled says whether a file is there, not empty and holds a text |
| the notes | HEARD | before v8_units | heard builds one test line: a note, or a marker that is missing, makes the test fail and adds the event to its name |
| test 12 | E12_SET, E12_POP | lines 4689 to 4703 | sets FAKE_ENGINE_MARK in place of FAKE_POOL2_SLOW |
| test 15, first | E15_SET, E15_POP | lines 4730 to 4751 | sets FAKE_POOL1_WAIT and FAKE_ENGINE_MARK; FAKE_POOL1_SLOW stays set, because only then does the first pool write its record early (condition a) |
| C | GATE_RUN, GATE_RUN_END, E17_GO | gate_run and its GO test, lines 4811 to 4829 | go_when writes GO 2 s after the wait line (D4); FAKE_POOL2_LOG is set (H) |
| D | GATE_RUN18, GATE_RUN18_ARGS, GATE_RUN18_END, E18_SEALED | gate_run18 and the sealed test, lines 4855 to 4867 and 4912 to 4916 | go_when writes GO at the "AFTER the seal" line; a new argument gate_s; FAKE_POOL2_LOG is set (H) |
| E | E18_NO_GO, E18_NOT_SEALED | the not sealed test, lines 4917 to 4920 | no GO; --l05-gate-s is wait_limit_s; a STOP only because that limit ran out leaves a note |
| 11 test lines | LINES | the tests of editions 12, 15 (first), 17 (3), 18 (4) and 22 (2) that use the waits | each is built by heard, which reads the notes of its own run |

A wait that gives up writes a note beside the file it waited on, named that file plus ".never", holding the event. Edition 22's GO case and the
cases with a gate file written beforehand keep their GO as it was; they only gain change H and the notes.
```
 stage:     check the two folders, read VENDOR.tsv, find the run_day row, read its text
            apply the list in memory: any misfit ends here, REFUSED, nothing written
            copy BASE_DIR to a folder beside EDITION_DIR, write the two changed files, rename to EDITION_DIR, print STAGED

 edition 17 and 18:   main thread:    the run ... the gate waits ................ GO read, the engine starts
                      go_when thread: polls RUN.log ... line seen, 2 s or 0 s, writes GO
                                      run ended: note.   limit: note, and STOP in the gate file
```
### 6.3 The quantity register
| quantity | defined in | unit | inputs | name |
|---|---|---|---|---|
| wait limit | the entry's argument | s | - | wait_limit_s |
| sha16 | lse_stage.sha16 | first 16 hex signs of sha256 | file bytes | base_sha16, edition_sha16, home_sha16 |
| places changed | the length of lse_changes.CHANGES | count | - | changes (30) |
| files in the edition | lse_stage.copy_writable | count | the copy | files |
### 6.4 Processes, threads and limits
stage: one process, no thread. In the edition: the go_when thread lives only during its test. It ends at the line, at the end of the run, or at
wait_limit_s, and the test joins it before it reads the result. It polls the log every 0.2 s, the stand-in pools poll every 0.1 s and end at
their event or at wait_limit_s. So no changed test waits for the gate's default of 7200 s.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| any case of F4 | refuses before any write | 2, REFUSED | printed |
| an unfinished folder of the same name is in the way | refuses and leaves it alone | 2, REFUSED | printed |
| a fault while reading or copying (OSError) | removes its own unfinished folder, EDITION_DIR is not made | 3, FAILED | printed |
| staged | - | 0, STAGED | printed |
| the edition's self-test | as the base: 0 all passed, else 1; layer0.sh makes that 4 | 0 / 1 | the job's log |
### 6.6 Speed and memory design
The base is copied once. The program's text is changed in memory and written once. A poll reads one small planted file or log. The seconds of the
check and change (change_s), the copy (copy_s) and the whole (total_s) are in the STAGED line (TA168).
### 6.7 Same output every time
The changes are applied in the order of their places in the text; no time or path goes into the edition. The STAGED line holds paths and seconds
and is not part of it.
### 6.8 Extension
Another test that should wait for an event: one more entry in CHANGES, using wait_event, go_when or the marker, and its test line in LINES. A later
run_day file with the same places needs no change; one whose places changed text is refused.

## 7. Interfaces
### 7.1 The one command
| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| stage | makes the edition | --base BASE_DIR --edition EDITION_DIR --wait-limit-s 600 | EDITION_DIR | 0 / 2 / 3 |

The card's command, word for word:

testlab/.venv/bin/python -B testlab/tools/layer0_selftest_events/src/layer0_selftest_events.py stage --base BASE_DIR --edition EDITION_DIR --wait-limit-s 600. stage copies the released layer 0 home BASE_DIR (read only) into the new or empty folder EDITION_DIR and changes there only the self-test part of its run_day file and that file's row in VENDOR.tsv. --wait-limit-s (int64, whole seconds, at least 1, default 600 when left out) is written into the edition as the longest wait for an event. The run_day file is found by the program, never typed in src (R7): it is the one run_day_v<number>.py row of BASE_DIR/VENDOR.tsv whose file holds every place to change exactly once. Exit 0: staged. Exit 2: REFUSED with the reason, before any write: a missing or wrong argument, BASE_DIR not a folder or without VENDOR.tsv, EDITION_DIR not empty or inside BASE_DIR, a place to change not found exactly once, or not exactly one such run_day row. Nothing is installed, released or started. The edition's self-tests then run as in the base: the run_day file with --selftest, started by layer0.sh of the edition

The full stop after 600 ends the sentence; it is not part of the argument. The folder that EDITION_DIR goes into must already be there.
### 7.2 Files and APIs other tools read
The edition's output lines keep the base's form; only a FAIL by a missing event is longer. VENDOR.tsv keeps its 7 columns.
### 7.3 TOOL.json
N/A: the lab's tools index gets its row from the keeper's B8 check.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | testlab/.venv (3.11.3 in the T3 run) for stage; layer 0's own Python for the edition | the lab, the settings of layer 0 | - |
| standard library: argparse, hashlib, os, pathlib, re, shutil, sys, time | - | the B4 row, which does not list re | - |
### 8.2 Code rules
R13 and docs/CODING.md; paths only as arguments; no version number of the run_day file in src; ruff and pyright clean at B7. The new text inside
the edition follows the style of the file it sits in.
### 8.3 Shared code and copies
| copy | source | role | changed |
|---|---|---|---|
| EDITION_DIR | BASE_DIR | the whole layer 0 home | the run_day file and its VENDOR.tsv row; the owner's write right is added to every file and folder, because a release is read-only |
| the pattern of stage | testlab/tools/recorder_book_conn_log/src/rbcl_stage.py | copy beside, change, rename | written anew: that module is tied to feed_book_twin |

## 9. Where everything is placed
### 9.1 The home
testlab/tools/layer0_selftest_events: ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml, src/layer0_selftest_events.py,
src/lse_stage.py, src/lse_changes.py, tests/ (the tester's), and proof/ (the builder's scripts):
| script | shows |
|---|---|
| proof/fault_while_copying.py | a fault during the copy gives exit 3 and leaves nothing |
| proof/long_folder_cuts_probe_line.py | a long test folder name also fails one test of the unchanged release (section 19) |
| proof/read_failed_lines.py | prints the failed lines of a real run's log |
### 9.2 Outside the home
| what | where |
|---|---|
| the edition | EDITION_DIR, chosen by the caller, never inside BASE_DIR |
| the unfinished copy, until the rename | beside EDITION_DIR, its name plus ".half_" and the process number |
| what the self-test plants | its own temp folder under TMPDIR, as in the base |

## 10. Settings
N/A: stage has no settings file; its three arguments are in 7.1. The edition uses layer 0's own settings file, unchanged.

## 11. Running it on the Mac
### 11.1 Runner job
The stage runs once per edition, by the caller. The real tests, with every whole self-test run side by side, took 519 s at T3; they never run in
the quiet time of section 3.3.
### 11.2 Live services
N/A: it starts and installs nothing.

## 12. Tests
### 12.1 Unit tests per layer
| layer | planted data | tests |
|---|---|---|
| entry | wrong, missing and shortened arguments; a planted fault | tests/test_extra_entry.py, tests/test_extra_lines.py |
| changes | a short text with places missing, twice, overlapping, in any order | tests/test_extra_lines.py |
| stage | a small planted home; the released home | F1 to F4, N1, N5 |
| the edition | the five changed cases alone, on the right program and on planted wrong ones | F5 to F11, F14 |

The keeper's T3 run at 12:19Z: 73 of 73 known and planted cases, 1 of 1 random, 2 of 2 recounts, 1 of 1 speed, 8 of 8 real. All 153 counted lines
of src/ were run by a test. Of 60 planted faults 58 were caught; the other two change no behaviour (reasons in .keeper/state.json,
survivor_reasons).
### 12.2 Proof of meaning
- Delay 0 s: the whole staged self-test in one run, 117 of 117, with the base's names in the base's order (test_real_whole_selftest_passes).
- Delays of 10 s and 3 s before each stand-in program: the runs are dealt out to shards that go side by side, because one line of about 370
  delayed starts takes over an hour. At 10 s every run is delayed in exactly one shard (test_real_delay_reaches_every_run), and every one of the
  base's tests passed in a shard where its own runs were late. So no single run printed SELFTEST PASS 117 of 117 under a delay.
- Control: the unchanged base under the same 10 s delay fails its edition 12 and 17 tests (test_real_same_delay_fails_the_base).
### 12.3 Guards
| guard | shows | test |
|---|---|---|
| one planted wrong program per changed test (design, Meanings decided 6) | the tests still catch a wrong program | test_planted_wrong_program_fails_its_test |
| Example 3 through layer0.sh of a planted copy | the code 4 comes from "units of run_day_v48: FAIL" (ruling 2, point 6) | test_real_example_3_job_ends_with_code_4 |
| a first pool that is slow to exit | change H is needed: the base fails, the edition passes | test_planted_slow_exit_fails_the_base, test_known_first_pool_slow_to_exit |
| the first part of the file unchanged | the day build and the gate are untouched | F2 |
| names and count | no test dropped | F13 |
### 12.4 Change and refactor gate
Base and edition run side by side in the real tests: the same names, order, count and result. Any later src change needs the real tests again.
### 12.5 Performance
N1 and N2 of section 3.2.

## 13. Release and install
| step | command | where | receipt |
|---|---|---|---|
| stage | 7.1 | EDITION_DIR | the STAGED line |
| hand over | the folder goes to the TESTLAB seat | - | theirs |

The release (bin/home_v1.py release makes a new RELEASE json), the install and the pins are the seat's locked steps, between two builds. The staged
files are writable; locking them again belongs to the release.

## 14. Operations
### 14.1 Watching it
After the release: the SELFTEST line of each build job.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| an event never comes | a FAIL line with "never came" and the event | code 4, the day is not built | read the run the line is about; it is a wrong program, or a wait over wait_limit_s |
| a base that does not fit | REFUSED with the place | no edition | compare that place with the list in src/lse_changes.py |
| a fault while copying | FAILED and the fault, exit 3 | no edition | mend the cause (disk, rights), stage again |
### 14.3 Runbook
Stage with the command of 7.1 into a new folder; a second try needs another new or empty folder. The way back is the seat's: the old release stays.

## 15. Safety
BASE_DIR is only read. Writes go to EDITION_DIR and, until the rename, to one unfinished folder beside it, the only thing the tool ever deletes.
No real day is built and no stored day is read.

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md, SCOPE.md | the request, the design, the rulings, the limits |
| ARCHITECTURE.md | this design |
| answers.toml, decisions.toml | the contract, the meanings and design decisions |
| testlab/rulings/layer0_selftest_events_1.md and _2.md | the two rulings |

## 17. Decisions
Every one is in decisions.toml with its source; the meaning decisions of B5 are there too.
| id | decision | options considered | why this one | consequence | source |
|---|---|---|---|---|---|
| D1 | a list of exact text changes on a full copy | a whole changed file | each change can be read; another base is refused | a moved place needs the list checked again | ASK.md step 1 |
| D2 | the marker comes after sealed_at_start is read | wait for the STEP line in the log | the STEP line comes before the read, so the pool could still seal first | one variable | ASK.md step 2 |
| D3 | at the limit the pool leaves a note and goes on | the pool stops with an error | the run ends in its normal way and the test can name the event | the test reads the note | ASK.md step 3 |
| D4 | one helper, go_when, for both GO cases; at the limit it writes STOP | two timers | a STOP ends the gate's wait at once, not after 7200 s | the helper is joined by the test | ASK.md Speed budget, third line |
| D5 | the stand-in engine's 60 s become wait_limit_s | keep 60 s | a slow pool could take longer | a gate that skips the wait makes a stand-in engine sit out wait_limit_s once | ASK.md step 7 |
| D6 | only two fields of one VENDOR.tsv row change | write VENDOR.tsv anew | nothing else in the home may change | the comment line keeps its old text | ASK.md step 8 |
| D7 | in the first edition 15 test the first pool waits for the second to start; FAKE_POOL1_SLOW stays set (condition a); the awaited file must not be empty (condition b) | keep its fixed 1.5 s | that test wants the second pool to start while the first runs; a start 10 s late misses 1.5 s | one more place than the design names | ruling 2, points 1 to 3 |
| H | in the gate tests of editions 17, 18 and 22 the second pool also waits for "SPLIT LAYER 0 " in its run's log | leave the fixed 3 s | a day sealed before the run has seen the first pool end stops the run | set only in gate_run and gate_run18 | ruling 2, point 4 |

## 18. Words used
| word | means |
|---|---|
| edition | a changed copy of a layer 0 home, or a numbered change inside run_day, as in "edition 17" |
| stand-in program | a small fake the self-test plants in place of a real pool or engine |
| the gate | the wait of layer 0.5's engine for a GO file |
| GO | the first word in the gate file that lets the engine start |
| sealed | the day's SEAL file is there |
| marker | the file that says the stand-in engine has started and has read whether the day is sealed |
| note | the file NAME.never, left by a wait that gave up; it holds the event that never came |
| shard | one of the side by side self-test runs of the real tests, with the delay on its own share of the runs |

## 19. Risks, open questions, what to revisit
| item | kind | state, or when it is decided | who |
|---|---|---|---|
| a real build that starts at a load over 40 (Accepted when, point 1) | open | not tested here; the first such build after the release | TESTLAB, Baker |
| D7 was not in the design's list of changes | closed | ruling 2, points 1 to 3: it stands, with conditions a and b | the lab owner |
| in editions 17 and 18 the second pool took a fixed 3 s beside a first pool of 1.5 s; layer 0 stops if the day is sealed before it has seen the first pool end (line 1333) | closed | ruling 2, point 4: change H; tested with a first pool 6 s slow to exit | the lab owner, Builder |
| the early stop test of edition 15 must end in under 25 s | revisit | passed under the 10 s delay, so left as it is. If a high load fails it, compare it with the pool's 30 s, as the design says | Builder |
| edition 11's test uses a close of 3 s beside a 2 s poll (lines 5030 and 1447) | revisit | passed under the delays; only if a high load fails it | Builder, the lab owner |
| a staged home fails bin/home_v1.py check until the seat makes the new RELEASE json, because the old json lists run_day and VENDOR.tsv. layer0.sh run and remake then end with code 4 before the self-test | known | the release step | TESTLAB |
| two names still say GO comes 4 s and 6 s after the start | known | ruling 2, point 5: they stay | the lab owner |
| run_day cuts its PACK PROBE line at 900 characters, so a long temp folder name fails the test "a pack that is not fresh"; the unchanged release does the same | known | not changed: the cut is before the self-test part. Keep the temp folder's path short | TESTLAB |
| a fresh reader cannot make a fitting small input from the documents alone (the X1 trial) | closed | 6.2 now gives the number of places and where their exact texts are | Builder |

## 20. Release checklist
- [x] Every section filled or N/A with its reason
- [x] Every requirement has a test that passed (F1 to F14, T3)
- [x] 117 of 117 with no delay; every test passed with its own runs 10 s and 3 s late, in shards (12.2)
- [x] Each of the five planted wrong programs makes its own test fail
- [x] Staging under 300 s
- [ ] The self-test's time beside the base's on a quiet Mac
- [ ] A real build that starts at a load over 40
- [ ] Handed to the TESTLAB seat with the STAGED line
