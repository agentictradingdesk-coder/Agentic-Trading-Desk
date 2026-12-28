# ARCHITECTURE: release_name_8digits V0.1 (BUILDER4, 2026-12-19; status: built and tested, as the code stands at step B8)

Sources: ASK.md (baker's request of 11:00Z, the night lab owner's design of about 11:15Z, lab owner rulings 1 and 2), SCOPE.md, answers.toml (the
contract), decisions.toml, and these files of LAYER0_V1_2_4: run_day_v48.py (sha16 e5b6fbf3db3324a3 in the design), layer0.sh,
remake_aside_v1.py, day_build_v58.py, VENDOR.tsv; and src/lse_stage.py and src/lse_changes.py of LAYER0_SELFTEST_EVENTS_V1_0. Line numbers are those
of that run_day_v48.py unless another file is named. Names in capitals stand for a value. Test results are those of step T3, 2026-12-19
(.keeper/t3_outside.json: 105 of 105 tests passed, every line of src/ run) unless another file is named.

## 1. Identity
| field | value |
|---|---|
| tool | release_name_8digits (testlab/tools/release_name_8digits) |
| version | V0.1; it makes the next edition of a layer 0 home |
| area | Metric_Production (layer 0) |
| owner seat | BUILDER4 (build), TESTER2 (tests), the lab owner TESTLAB (design, rulings, release), baker (request) |
| reviewers | the step keeper's independent reviewer; the tester |
| status | built and tested; not installed: the next layer 0 release is the TESTLAB seat's |
| asked by | baker, 19 Dec 2026 11:00Z |
| related | LAYER0_V1_2_4 (a base, read only); layer0_selftest_events (changes the same file in other places; its src/lse_stage.py is imported) |

## 2. Purpose and scope
### 2.1 The question it answers
Does layer 0 remove a published day's check cache and packs-link folders again, now that job numbers have 8 digits? In the base, release_paths()
accepts only 5-digit job numbers, so it finds nothing and says nothing.
### 2.2 What it does NOT do
| expected thing | who does it instead |
|---|---|
| clean days that are already built (the sweep, line 2777) | Tidy, with a yes file for each list |
| release or install the edition, move the fingerprints, change the dev copies | the TESTLAB seat |
| prove the first real night | baker, from that night's RELEASE line |
| steadier self-tests under load | layer0_selftest_events |
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| the TESTLAB seat | stages the edition it releases, beside layer0_selftest_events in either order | the STAGED line |
| the tester | stages editions and plants wrong programs in copies of them | the OK, FAIL and SELFTEST lines, exit codes |
| the nightly job | calls release_day() in the edition, as today | nothing; it prints the RELEASE line |
| baker, the lab owner | read the job's log | the RELEASE line |
### 2.4 Done means
Examples 1 to 3 of ASK.md hold in the edition; its whole self-test passes with the base's number of lines (117 in LAYER0_V1_2_4); on the real
work_DB2, release_paths() names the folders of 18 Dec (19 in the design's listing) and nothing is removed; both orders with
layer0_selftest_events give the same bytes.

## 3. Requirements
### 3.1 Functional
All the tests named here passed at T3.
| id | the tool must | test |
|---|---|---|
| F1 | copy BASE_DIR into a new or empty EDITION_DIR; only the run_day file and VENDOR.tsv differ, no file added or missing | test_known_stage_changes_two_files_only, test_real_stage_changes_two_files |
| F2 | give the run_day row of VENDOR.tsv the new home_sha16 and bytes, and change nothing else there | test_recount_vendor_row |
| F3 | refuse with exit 2 before any write in every case of section 6.5 | test_planted_refused_before_any_write, test_extra_folder_refusals_word_for_word, test_extra_unfinished_folder_in_the_way |
| F4 | release_paths(): a name with a 5 or 8 digit job number and the right day gives its folders | test_known_three_folders_removed, test_property_accepted_only_with_5_or_8_digits_of_that_day |
| F5 | release_paths(): any other job number length, or another day, gives an empty list although such folders exist | test_planted_other_job_number_lengths (1 to 4, 6, 7, 9 to 12 digits), test_known_example_3_another_day, test_planted_names_of_another_form |
| F6 | release_day() removes exactly those folders; published file, test day, pickles and anything behind a link stay | test_known_three_folders_removed, test_planted_links_are_never_followed, test_planted_link_inside_a_removed_folder, test_recount_bytes_held_only_there |
| F7 | release_sweep() goes on seeing 5-digit names only | test_known_sweep_sees_5_digit_names_only |
| F8 | the self-test prints as many lines as the base's, and all pass | test_real_whole_selftest_passes (with the limit said in 12.2), test_known_self_test_part_passes_with_the_lines_of_the_base |
| F9 | the extended self-test fails on a wrong pattern: 11 digits only, or any length | test_planted_wrong_program_fails_the_self_test, test_real_wrong_patterns_fail_the_whole_selftest |
| F10 | work on LAYER0_V1_2_4 and on the edition of layer0_selftest_events; both orders give the same run_day file and VENDOR.tsv | test_known_both_orders_give_the_same_bytes, test_real_both_orders_give_the_same_bytes |
| F11 | on the real work_DB2, only through release_paths(), name the folders of a built day | test_real_release_paths_of_the_built_day, test_real_every_run_folder_of_work_db2 |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | staging | under 300 s (design) | total_s of the STAGED line; the whole speed test on the real home took 0.57 s at T3 |
| N2 | memory | one program text and one VENDOR.tsv in memory | not measured |
| N3 | disk written | one layer 0 home per edition | files of the STAGED line |
| N4 | cores | 1 | one process, no thread |
| N5 | same output every time | the same base gives the same files | stage twice and compare |
| N6 | the nightly cleaning | once a night, under 300 s (design) | the times in the job's log; on a planted day the speed test took 0.23 s at T3 |
### 3.3 Constraints
The lab's Mac. testlab/.venv Python, standard library, and one released lab module. The edition's run_day file runs under layer 0's own Python with
no new package. Whole self-test runs are heavy: none while layer 0 builds.
### 3.4 Owner laws that apply
The design names R1, R2, R6, R7, R9, R10, R12 (set aside for folder names in work_DB2 only), R13, R15, R16. "REAL DATA, ALWAYS"
(testlab/keeper/RULES.md): the released home is staged as it is, and the real work_DB2 is listed as it is.

## 4. Context
```
 BASE_DIR (a layer 0 home)  == stage ==)  EDITION_DIR  == the TESTLAB seat's release steps ==)  the next layer 0
                                                                                                     |
                              the nightly job, after it publishes day D:  release_day()  ==)  folders removed, the RELEASE line
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| a layer 0 home | in | the whole folder | each place to change is there exactly once | TESTLAB |
| layer0_selftest_events | before or after | its edition is a base for this tool, and the other way round | it leaves lines 1 to 3926 alone; this tool stays inside them | TESTLAB |
| lse_stage.py of LAYER0_SELFTEST_EVENTS_V1_0 | in (code) | check_folders, copy_writable, remove_unfinished, sha16, RefusedError, VENDOR, PROGRAM | that exact released edition | TESTLAB |
| layer0.sh of the edition, unchanged | out | runs the self-test (line 116) and the build (line 149) | exit 0 or 1 | TESTLAB |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format, edition | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| the base home | --base | BASE_DIR | folder | not measured | a folder with VENDOR.tsv | refused, exit 2 |
| the run_day file | found by its VENDOR.tsv row | in BASE_DIR | Python source, UTF-8 | 5,949 lines or more in LAYER0_V1_2_4 | every old text exactly once | refused, exit 2 |
| VENDOR.tsv | - | BASE_DIR/VENDOR.tsv | tab text, 7 columns: home_path, dev_path, dev_sha16, home_sha16, bytes, change, role | one row per file | exactly one fitting run_day row | refused, exit 2 |
| folders of a published day (in the edition, not in stage) | layer 0's SCRATCH | S_/work_DB2 | folder names, file sizes, link counts | about 19 folders a day (design) | the name and day checks of release_paths() | nothing: an empty list |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| the edition | EDITION_DIR | a folder as the base, writable by its owner | - | the tester, the release steps |
| the STAGED line | printed | name=value pairs | base_dir, edition_dir, program, base_sha16, edition_sha16, vendor_sha16, bytes, changes, files, copy_s, change_s, total_s | the tester, the seat |
| the RELEASE line of the nightly job | the job's log | unchanged (line 3297) | folders removed, GiB held only there | baker, the lab owner |

The STAGED line, one printed line, here cut in two (the paths are printed in full, with links in them resolved):
STAGED base_dir=BASE_DIR edition_dir=EDITION_DIR program=tree/team/LAYERS/scripts/onecmd_v1/run_day_v48.py base_sha16=SHA16 edition_sha16=SHA16
vendor_sha16=SHA16 bytes=BYTES changes=10 files=FILES copy_s=SECONDS change_s=SECONDS total_s=SECONDS
### 5.3 Time
A day is only the date in a name: D is YYYYMMDD, the run name ends in YYMMDD. No stored time stamp is read, so nothing can look ahead.
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| a refused stage | REFUSED and the reason, exit 2 | a half edition |
| a run name that is not accepted | an empty list, as today; the job's line says 0 folders removed | a guess of the name from folder names |

## 6. Design
### 6.1 Layers (calls go down only)
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L3 entry (src/release_name_8digits.py) | Parser, arguments, main: the arguments, the exit codes, the STAGED, REFUSED and FAILED lines | command line | printed line, exit code | a wrong argument is refused before anything is read |
| L2 stage (src/rn8_stage.py) | LSE_SRC, RefusedError, load_lse (loads the released lse_stage), find_program, stage | BASE_DIR | EDITION_DIR | all changes or none |
| L1 changes (src/rn8_changes.py) | P1 to P10, each (old text, new text); CHANGES, the list of them; apply | the program's text | the new text, or the places that do not fit | pure text, no file |
### 6.2 Components: what changes in the edition's run_day file
CHANGES holds 10 places, all between lines 2732 and 2821. Each old text must be in the whole file exactly once. One place is behaviour (P1); the others are
inside selftest_cut20().
| place | line | change |
|---|---|---|
| P1 | 2732 | RELEASE_NAME_RE: y, then exactly 5 or exactly 8 digits, then 6 digits, and nothing else; with a comment that says so and that the sweep below still takes 5-digit names only |
| P2 | before 2805 | plants the 8-digit day (below) and adds its PASS row to the planted YEAR_DAYS.tsv |
| P3, P4 | 2806, 2808 | first line: its words say both lengths; it also wants exactly the 3 folders of the 8-digit day, in order |
| P5, P6 | 2809, 2810 | the line of names that give nothing: also the 8-digit name with another day, and job numbers of 4, 6, 7 and 9 digits on their own day |
| P7, P8 | 2813 | the sweep line: still 2 PASS rows, 3 folders, 300 bytes; and afterwards all 3 folders of the 8-digit day are there |
| P9, P10 | 2821 | the release_day line: the 8-digit day then gives 3 folders and 300 bytes; its published file, test day and pickles stay; a second look finds nothing |

The old texts a base must hold, each exactly once in the whole file (P4, P8 and P10 end with their line end):
| place | old text |
|---|---|
| P1 | RELEASE_NAME_RE = re.compile(r'^y[0-9]{11}$') |
| P2 | pths = release_paths(S_,  (with the 4 spaces before it and the space after it) |
| P3 | release_paths: the cache and the two links_ folders of the day, nothing else (no pickles, no test day) |
| P4 | /links_C1_12345_r2'])) |
| P5 | release_paths: a name that is not the day y<job><yymmdd> gives nothing |
| P6 | 'y123') == [] |
| P7 | 300 bytes held only there (the hard-linked pack not counted) |
| P8 | (k, n, b) == (2, 3, 300))) |
| P9 | release_day: a second time removes nothing and says nothing |
| P10 | == (0, 0) and said == []))  (with the space before it) |

The inserted text uses these names of selftest_cut20() and its file: rows, shift, mk, W, S_, Y, t, said, os, release_paths, release_day. It sets D8,
j8, other, j, gone8, stay8 and yd there. j is also the loop name of lines 2792 and 2804; nothing after line 2804 reads it, so nothing is
overwritten that is still needed. A base whose later test lines read j would fail its own self-test after staging (seen by the fresh agent of
step X1 on a small home it had made itself).

What P2 plants, all under the self-test's own temp folder:
- D8 is the day after the last planted day, made with the file's own shift(), and the name is y, 12345678 and D8's last six digits. So no date is
  typed in src (R7).
- For that name: one cache folder (100 bytes), links_A1 (200 bytes), links_C1 with a hard link to the planted pack (not counted), the test day's file, a pickle,
  and the published file as a hard link in Y/l0b. This is the tree the self-test plants today for its 5-digit day.
- For job numbers of 4, 6, 7 and 9 digits on D8: a cache folder each. Without them a pattern that accepts any length would also give an empty list, because
  nothing would be there, and the test would prove nothing.

release_paths() and release_day() keep their code; so does release_sweep(), its own pattern in line 2777 included.
```
 stage:   check the two folders, read VENDOR.tsv, find the run_day row, read its text
          apply the list in memory: any misfit ends here, REFUSED, nothing written
          copy BASE_DIR to a folder beside EDITION_DIR, write the two changed files, rename to EDITION_DIR, print STAGED
```
The order of the two tools does not matter: neither changes the other's old texts, and neither adds one of the other's old texts. The VENDOR.tsv row
depends only on the final bytes of the run_day file.
### 6.3 The quantity register
| quantity | defined in (function) | unit | inputs | name |
|---|---|---|---|---|
| sha16 | lse_stage.sha16 (imported) | first 16 hex signs of sha256 | file bytes | base_sha16, edition_sha16, home_sha16 |
| places changed | the length of rn8_changes.CHANGES | count | - | changes |
| files in the edition | lse_stage.copy_writable (imported) | count | the copy | files |
| folders removed, bytes held only there | release_day() of the run_day file, unchanged | count, bytes | one day's folders | the RELEASE line |
### 6.4 Processes, threads and limits
stage is one process without threads; it starts no other program. In the edition nothing new runs: release_day() is called where it is today.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| a missing, wrong or shortened argument | refuses before anything is read (--help prints the usage, exit 0) | 2, REFUSED | printed |
| BASE_DIR not a folder, or without VENDOR.tsv | refuses before any write | 2, REFUSED | printed |
| EDITION_DIR not empty, inside BASE_DIR, or in a folder that is not there | refuses before any write | 2, REFUSED | printed |
| a place missing or there twice; no fitting run_day row, or more than one | refuses before any write, names the place | 2, REFUSED | printed |
| an unfinished folder of the same name is in the way | refuses and leaves it alone | 2, REFUSED | printed |
| a fault while reading or copying (OSError) | removes its own unfinished folder; no edition is left | 3, FAILED | printed |
| the released lse_stage.py is not there (looked for before the folders are checked) | stops, nothing written | 3, FAILED | printed |
| another program fills EDITION_DIR while the copy is made | removes its own unfinished folder, leaves the other's files | 3, FAILED | printed |
| staged | - | 0, STAGED | printed |
### 6.6 Speed and memory design
The base is copied once, the program's text is changed in memory and written once. copy_s, change_s and total_s are in the STAGED line.
### 6.7 Same output every time
The changes go in by their places in the text. No time and no path goes into the edition.
### 6.8 Extension
Another job number length is one more number in P1 and in the self-test's lengths, on a new ruling. A later run_day file with the same places needs no
change here; one whose places changed is refused.
### 6.9 Does a later step read what is removed (design, meaning 7)
Read for this in LAYER0_V1_2_4: run_day_v48.py lines 1 to 130 and 2690 to 3929, layer0.sh and remake_aside_v1.py whole, day_build_v58.py lines 1 to 2380. No
reader was found:
| step | what it reads | code lines |
|---|---|---|
| the next day's build, also its early part that runs beside day D | D's test day (drivers_NAME/r2_l0b/D), not the cache and not the links_ folders; the code says so itself | run_day_v48.py 3449 to 3454 |
| a member that needs the day before | the part in its own test root, then the published day | day_build_v58.py part_path, 2015 to 2027 |
| a member's links_ folder | made new for each member, job and run name; used by that member only | day_build_v58.py 1554 and 1566 |
| the year's fill | linked from the pickles before the release; the pickles stay | run_day_v48.py 3289 to 3296 |
| the remake command | a new job number, so a new run name and new folders; it compares with the published day | layer0.sh 105 to 107 and 149; run_day_v48.py 3262 to 3264 |
| what the remake sets aside first | the year's raw copies and packs, the stage, the lab days; nothing in work_DB2 | remake_aside_v1.py 50 to 108 |
| later builds that look through work_DB2 | only JOB logs, for times and memory | day_build_v58.py 1197 and 2110 |

## 7. Interfaces
### 7.1 The one command
| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| stage | makes the edition | --base BASE_DIR --edition EDITION_DIR, both required | EDITION_DIR | 0 / 2 / 3 |

testlab/.venv/bin/python -B testlab/tools/release_name_8digits/src/release_name_8digits.py stage --base BASE_DIR --edition EDITION_DIR. stage copies the layer 0 home BASE_DIR (any layer 0 home, only read) into the new or empty folder EDITION_DIR and changes there only the run_day file and that file's row in VENDOR.tsv. The run_day file is found by the program, never typed in src: it is the one run_day_v<number>.py row of BASE_DIR/VENDOR.tsv whose file holds every place to change exactly once. It works on LAYER0_V1_2_4 and on the edition that the released layer0_selftest_events makes from it; the two tools run one after the other, in either order, give the same run_day file and the same VENDOR.tsv byte for byte. Exit 0: STAGED. Exit 2: REFUSED with the reason, before any write: a missing or wrong argument, BASE_DIR not a folder or without VENDOR.tsv, EDITION_DIR not empty, inside BASE_DIR, or in a folder that is not there, a place to change missing or there twice, or no such run_day row or more than one (so a home that already has the change is refused). Exit 3: FAILED, a fault while copying; no edition is left. Nothing is installed, released or started, and no folder of work_DB2 is touched by stage. In the edition the changed function is called as today: the nightly job calls release_day(say, S_, D, name) after it publishes day D, and the run_day file with --selftest runs its own tests

That paragraph is the contract's command, word for word (answers.toml); the command line itself ends at EDITION_DIR, without the full stop. The
folder EDITION_DIR goes into must already be there. For the released home, from the project's folder, with OUT a folder that is there:
testlab/.venv/bin/python -B testlab/tools/release_name_8digits/src/release_name_8digits.py stage --base ${HOME_DIR}/volat_release/Metric_Production/layer0/LAYER0_V1_2_4 --edition OUT/edition
### 7.2 Files and APIs other tools read
release_paths(S_, D, name), release_day(say, S_, D, name) and release_sweep(say, S_, Y) keep their arguments and results. VENDOR.tsv keeps its 7 columns.
### 7.3 TOOL.json
N/A: the lab's tools index gets its row from the keeper's B8 check.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | testlab/.venv for stage; layer 0's own Python for the edition | the lab; layer 0's settings | - |
| standard library: argparse, importlib, os, pathlib, sys, time | - | the B4 row | - |
| lse_stage.py | LAYER0_SELFTEST_EVENTS_V1_0 | its release folder under the home folder's volat_release/TestLab | - |
### 8.2 Code rules
R13 and docs/CODING.md. The release is found from Path.home(), not from a typed machine path. No run_day version number and no date in src. The new text
inside the edition follows the style of the file it sits in. This tool's own modules are not called lse_stage or lse_changes.
### 8.3 Shared code and copies
| copy in the home | source | role | sha16 | changed |
|---|---|---|---|---|
| EDITION_DIR | BASE_DIR | the whole layer 0 home | in the STAGED line | the run_day file and its VENDOR.tsv row; the owner's write right is added |
| none | lse_stage.py, imported from its release | the folder checks, the copy, the fingerprint | - | no |

lse_stage.py itself imports lse_changes, so its src folder is put on sys.path while it is loaded, and no bytecode is written beside it. Its find_program and stage are not used: they apply
the other tool's list of changes. This tool has its own small version of those two.

## 9. Where everything is placed
### 9.1 The home
testlab/tools/release_name_8digits: ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml, src/ (the three modules of 6.1), tests/ (the
tester's).
### 9.2 Outside the home
| what | where |
|---|---|
| the edition | EDITION_DIR, chosen by the caller, never inside BASE_DIR |
| the unfinished copy, until the rename | beside EDITION_DIR, its name plus ".half_" and the process number |
| what the self-test plants | its own temp folder, as in the base |

## 10. Settings
N/A: stage has no settings file, only its two arguments. The edition uses layer 0's own settings file, unchanged.

## 11. Running it on the Mac
### 11.1 Runner job
Once per edition, by the caller. No queue.
### 11.2 Live services
N/A: it starts and installs nothing. The nightly job runs the edition only after the TESTLAB seat installed it.

## 12. Tests
### 12.1 Unit tests per layer
| layer | planted data | checks |
|---|---|---|
| L1 changes | short texts with each place missing, twice, in order | all or nothing; the misfit is named |
| L2 stage | a small planted home whose run_day file holds the places | F1, F2, F3, N5 |
| L3 entry | wrong and missing arguments, a planted fault | exit codes and words |
| the edition | planted trees with other days and job numbers than the examples | F4 to F7 |

To call the edition's functions, load its run_day file with the environment of layer0.sh lines 51 to 53, its folders pointed at a temp folder.
### 12.2 Proof of meaning
The real home LAYER0_V1_2_4 is staged into a temp folder and its whole self-test is run (F8). With both tools staged, 117 of 117 lines must pass, and
they did. With this tool alone the test lets four timing lines fail under load (editions 12, 15, 17 and 18, the ones layer0_selftest_events
mends; they can fail in the base too); every other line must pass. Whether one of the four failed in the T3 run is not in its log. Then release_paths() for 20261218 and y20274663261218 on
the real work_DB2: 19 paths, the cache and 18 links_ folders, as listed by the design. If they are gone, the newest built day, its folders counted by
the test itself. The test passed; its log does not say which of the two days it used. A second test compares every run folder of work_DB2 with its own
listing.
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| the old pattern under the new self-test | the 8-digit cases are really tested | the self-test fails (F9) |
| a pattern of any length under the new self-test | other lengths are really refused | the self-test fails (F9) |
| a widened sweep under the new self-test | meaning 3 is guarded | the sweep line fails |
| the rest of the file | nothing else moved | base and edition are the same outside the places of 6.2 |
| release_day() on real folders | R6 | never called there |
| planted faults in src/ | the tests see a changed program | 60 of 297 tried at T3, 59 caught; the one left (x_arguments__mutmut_19) changes nothing that can be seen |
### 12.4 Change and refactor gate
F10: both orders with layer0_selftest_events, byte for byte.
### 12.5 Performance
N1, from the STAGED line of the real home.

## 13. Release and install
| step | command | where | proof |
|---|---|---|---|
| stage | 7.1, and the stage of layer0_selftest_events if it is not in the base yet | EDITION_DIR | the STAGED line |
| hand over | the folder goes to the TESTLAB seat | - | theirs |

The new RELEASE json, the install, the fingerprints and the same change in the dev copies of run_day_v48.py and run_day_v49.py are the seat's, between
two builds (design, meaning 9).

## 14. Operations
### 14.1 Watching it
baker reads the RELEASE line of the first night after the install: more than 0 folders removed.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| job numbers get another length again | RELEASE line with 0 folders removed | nothing is removed, the disk fills | a new ruling, then 6.8 |
| a folder cannot be removed | "not removed" in the log, as today | the day goes on | read the reason in that line |
| a base that does not fit | REFUSED with the place | no edition | compare the place with src/rn8_changes.py |
| a fault while copying | FAILED, exit 3 | no edition | mend the cause, stage again |
### 14.3 Runbook
Stage with 7.1 into a new folder. A second try needs a new or empty folder. The way back is the seat's: the old release stays. Folders that were removed
do not come back; no later reader of them was found (6.9).

## 15. Safety
BASE_DIR is only read. stage writes only EDITION_DIR and, until the rename, one unfinished folder beside it, the only thing stage ever deletes. In the
edition the widened pattern lets release_day() delete more than before: only folders of the published day the job has just built, under its own run name,
and never through a link. Job numbers of other lengths (test runs with 9 digits) stay. Tests that remove anything run on planted trees only.

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md, SCOPE.md | the request, the design, the rulings, the limits |
| ARCHITECTURE.md | this design |
| answers.toml, decisions.toml | the contract; the meaning and design decisions |
| testlab/rulings/release_name_8digits_1.md and _2.md | the two rulings |

## 17. Decisions
Each is in decisions.toml with its source; the meaning decisions of B5 are there too.
| id | decision | options considered | why this one | consequence | source |
|---|---|---|---|---|---|
| D1 | exactly 5 or 8 digits | 5 to 8; any length | 9-digit test runs must stay | a new length needs a new ruling | design, meaning 2 |
| D2 | the sweep keeps its own pattern | one pattern for both | days kept on purpose would be cleared | older days go through Tidy | design, meaning 3 |
| D3 | a list of exact text changes on a full copy of any base | a whole changed file | works with the other tool in either order | a moved place is refused | ruling 2, point 1 |
| D4 | import lse_stage from its release for folders, copy and fingerprint | copy its code | one copy of that code | the release must stay where it is | ruling 2, point 1 |
| D5 | the 8-digit cases go inside the lines there are | new lines | the count stays the base's | longer lines | ruling 2, point 2 |
| D6 | the self-test plants folders for the lengths that must be refused | only call the function | without folders a wrong pattern would pass | four more planted folders | ruling 2, tester's point; design, meaning 2 |
| D7 | the planted 8-digit day is made from the last planted day | type the real name of 18 Dec | no typed date in src | the real name is tested by the tester | rule R7 in the design |

## 18. Words used
| word | means |
|---|---|
| run name | y, the job number, the day as YYMMDD |
| edition | a changed copy of a layer 0 home |
| check cache | the folder work_XDAY/cache that the day check leaves in a day's drivers_ folder |
| packs-link folder | a links_ folder: hard links to packs, made for one member of one day's build |
| held only there | bytes of files with one link: what removing the folder really frees |
| sweep | release_sweep(), the cleaning of older published days at the start of a run |
| place | one old text that a change replaces |

## 19. Risks, open questions, what to revisit
| item | kind | state, or when it is decided | who |
|---|---|---|---|
| does a later step read what is removed (design, meaning 7) | closed, with a rest | no reader found in the files read (6.9); the members' own drivers and the day check's program were not read | BUILDER4; the lab owner if a reader turns up |
| an old text that is not there exactly once in the real file | closed for LAYER0_V1_2_4 | it stages (test_real_stage_changes_two_files); a later file that does not fit is refused | BUILDER4 |
| another self-test of run_day counts words in its own source; a new text could change such a count | closed for LAYER0_V1_2_4 | the whole self-test with both tools passes 117 of 117 (F8) | BUILDER4, the tester |
| one of the four timing lines fails under load when only this tool is staged | known | stage layer0_selftest_events too, as ruling 2 says for the install | TESTLAB |
| the released lse_stage.py moves or goes | risk | stage then says FAILED and writes nothing | TESTLAB |
| a staged home fails bin/home_v1.py check until the seat makes the new RELEASE json | known | the release step | TESTLAB |
| the first real night | open | after the install | baker |

## 20. Release checklist
- [x] Every section filled or N/A with its reason
- [x] Every requirement has a test that passed (T3, .keeper/t3_outside.json)
- [x] The whole self-test of the edition of both tools passes, with the base's number of lines (T3; this tool alone: see 12.2)
- [x] The planted wrong programs make the self-test fail (T3)
- [x] Both orders with layer0_selftest_events give the same bytes (T3)
- [x] release_paths() names the real folders of a built day (T3)
- [x] Staging under 300 s (T3)
- [ ] Handed to the TESTLAB seat with the STAGED line
