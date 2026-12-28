# ARCHITECTURE: feed_cycle_packed_hours V1.0 (builder5, 2026-12-13; status: built and tested, not yet in place)

Sources, by their short names below: "ASK" is ASK.md (the request, then the design); "ruling 1" and "ruling 2" are testlab/rulings/feed_cycle_packed_hours_1.md and _2.md; "the program" is feed_v2_cycle_v1.py as DSK runs it today (the old edition); "line N" is a line of that old edition; "new line N" is a line of src/feed_v2_cycle_v1.py. The test results are those of step T3, in .keeper/state.json (runs of 13:45:02Z). DSK/scripts is ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/DSK/scripts. H is an hour as ten digits, D a day as eight digits, both UTC.

## 1. Identity
| field | value |
|---|---|
| tool | feed_cycle_packed_hours; its one file is src/feed_v2_cycle_v1.py (sha256 starts 450633056efa45e3) |
| version | V1.0, an edition of the program (sha256 starts 7948c9e09f713caa, ASK, Reuses; ruling 1) |
| area | TestLab |
| owner seat | TESTLAB (built by builder5, tested by tester4) |
| reviewers | the keeper's independent reviewer at each step |
| status | built (B7) and tested (T3); the TESTLAB seat has still to put it in DSK/scripts |
| asked by | the lab owner (TESTLAB seat), message 20261213T075158Z_testlab_816ea1 (ASK, Requester) |
| related | started by DSK's cycle job; it imports copy_feed_v2_day_v1.py, purge_feed_v2_hours_v1.py and purge_feed_v2_sealed_v1.py, all in DSK/scripts. The packing job feed_v2_packb_remove_v1.py removes the hour tars this edition is about |

## 2. Purpose and scope
### 2.1 The question it answers
Did a copy of the recorder's hours go wrong in this pass? Today "CYCLE END bad copies N" says 19 in every cycle and no copy is bad. After the edition N holds only copies that need a look.
### 2.2 What it does NOT do
- It copies, purges and deletes what it does today, apart from the tries of packed hours, which were refused every time.
- It does not judge whether the sealed-day tar is good: purge_feed_v2_sealed_v1.py does, before a day leaves the Mac.
- It does not pack or remove hour tars (feed_v2_packb_remove_v1.py does).
- The loop over the live hours stays as it is (ASK, Meanings decided 5).
- It does not touch the leftover days of 23 and 26 Nov on the Mac.
- It does not put itself in DSK/scripts: the TESTLAB seat does (ruling 1 point 6).
### 2.3 Users and how they use it
| user | how (runner job, page, chain, live service) | what they read |
|---|---|---|
| DSK's cycle job | starts it once for each pass, with the arguments of today | the exit code, as today |
| whoever watches the recorder's copies | reads the job's log | CYCLE END bad copies N, and the new line SEALED PACKED N hours |
### 2.4 Done means
- The three examples of ASK hold and the 6 old tests pass with only their path lines changed.
- On the real names planted as tiny files: new bad plus packed equals old bad, packed equals a separate count, and both archive folders end with the same names (ruling 1, tester4 point 4).
- After the swap, the first real cycle gives the same sum as the old edition would have: 0 bad and 19 packed while 23 and 26 Nov are still on the Mac (ASK, Accepted when 2). The TESTLAB seat reads this, not the tests.

## 3. Requirements
### 3.1 Functional (numbered; each one tested, section 12)
"old test N" is test_N of tests/test_feed_v2_cycle_v1.py, the 6 tests of the old edition. The other tests are in tests/test_packed_hours.py; those named test_extra_ are in tests/test_extra_as_today.py.
| id | the tool must | test |
|---|---|---|
| F1 | hour tar missing, its receipt, the sealed-day tar and its receipt there: count the hour as packed, copy nothing, not in bad copies | test_known_example_1_packed_hour; test_property_every_hour_goes_by_the_table |
| F2 | hour tar missing, its receipt there, the sealed-day tar or its receipt missing: tried, REFUSED EXISTS, counted bad, as today | test_planted_example_2_a_receipt_alone_stays_bad (4 cases); test_planted_bad_hour_is_seen_beside_packed_hours |
| F3 | hour tar and its receipt both missing: copied, GOOD, also when the sealed-day tar is there | test_known_example_3_hour_without_tar_and_receipt_is_copied; old test 1 |
| F4 | hour tar there: nothing is done or said | test_known_hour_tar_there_gives_nothing; old test 3 |
| F5 | print SEALED PACKED N hours: in the sealed-day tar, once, only when N is above 0; the line never holds the word COPY | the tests of F1 and F2; old test 3 |
| F6 | CYCLE END bad copies N purge rc R keeps its form and the exit code stays 0 | the tests of F1 to F3; test_known_the_command_itself |
| F7 | live hours, second copy, sealed days and both purges as today | old tests 1, 2, 4, 5 and 6; test_recount_whole_pass_with_purges_equals_the_old_edition; the four test_extra_ tests, run on both editions |
| F8 | the same sum as the old program on the recorder's real names | test_real_names_give_the_old_number_split_in_packed_and_bad |
### 3.2 Non-functional (each with a number and how it is measured)
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | for an hour whose tar is missing, at most three more looks whether a file exists; no tar is opened for a packed hour, and its try is gone (ASK, Speed budget) | test_speed_packed_hours_are_only_looked_for: 240 packed hours, at most 4 looks each, no tar opened |
| N2 | memory peak | one more whole number; otherwise as today, not measured | by design |
| N3 | disk written per run | as today; nothing for a packed hour | F1: the archive folder is unchanged |
| N4 | cores | 1, as now | by design |
| N5 | same output every time | a second pass over the same folders prints the same packed and bad numbers | F1, run twice |
| N6 | availability (live services only) | N/A: no service, a job that ends | N/A |
| N7 | same interface | no new argument, no new exit code, one new printed line | F5, F6 |
### 3.3 Constraints
- The Mac mini; the recorder's folder is on the Mac, the archive on SEAGATE8.
- It runs with the Python of DSK's job. Which version that is was not looked up, so the new lines use only plain syntax.
- It finds the three programs it imports in its own folder first (line 18), then in PYTHONPATH. In the lab's home they are not beside it, so the command names DSK/scripts in PYTHONPATH (ruling 1 point 3).
- Without --no-purge the program removes live hours from --src. No builder or tester gives it the real --src or --dst (ruling 1).
### 3.4 Owner laws that apply (quote each with its date)
- "the lab owner defines, the abilities implement" (the owner, 8 Dec 2026 06:50Z, as ruling 1 cites it).
- Clean up after yourself (the owner, 7 Dec 2026, AGENTS.md): tests write only in pytest's tmp_path.
- Lab rules that hold: R1 R2 R6 R7 R9 R10 R11 R12 R13 R14 R16 (step B2). R7, R13 and R16 hold for every new line.
- Lab rules that do not apply, by ruling 1 point 2: R3, R4, R5, R15 (read once) and R15b.
- R12 (no data from 1 June 2026 on): only names of files are looked at. No row, price or coin is opened (ruling 1, real_days).

## 4. Context
```
 recorder: sealed/day=D/SEALED_H.ok  --->  [ feed_v2_cycle_v1.py ]  --->  printed lines: SEALED PACKED, CYCLE END
 archive: the four names of hour H   --->        |
                                                 +--- copy_feed_v2_day_v1.py, the two purges (as today)
```
| neighbour | direction | what passes | contract (file, schema, sha16) | owner seat |
|---|---|---|---|---|
| the recorder's folder feed_v2 | in | the names SEALED_H.ok; the rest as today | answers.toml, input | the recorder; not looked up which seat |
| the archive folder | in and out | whether four files exist; the tars, as today | answers.toml, input | DSK |
| copy_feed_v2_day_v1.py | calls | names(dst, day, hour, sealed_only, sealed_day) gives a tar and its receipt; copy() returns 0 for good | not changed here. Its own edition feed_hour_copy_parts_only keeps both functions as they are | DSK |
| the two purges | calls | main() with the arguments of today | not changed | DSK |
| feed_v2_packb_remove_v1.py | before it | it removes a sealed-hour tar and leaves the receipt | its function sealed_ok | DSK |

## 5. Data (research-tool-design 0c)
### 5.1 Inputs (every one; data is never copied into the home, H8)
| input | setting key | path (relative to its root) | format, edition | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| the seals | --src | sealed/day=D/SEALED_H.ok | the name only | up to 24 names a day | no sealed folder: nothing to do, as today | the recorder |
| the hour tar and its receipt | --dst | feed_v2_sealed_hour=H.tar and the same name with .sha256.tsv | presence only | - | none | copy_feed_v2_day_v1.py |
| the sealed-day tar and its receipt | --dst | feed_v2_sealed_day=D.tar and the same name with .sha256.tsv | presence only | - | none | copy_feed_v2_day_v1.py |
| live hours, second copy, marks | --src, --second, --marks | as today | as today | as today | as today | as today |
### 5.2 Outputs
| output | where (OUT, never inside the home or volat_release) | format | fields (DATA_DICTIONARY.tsv) | who reads it |
|---|---|---|---|---|
| SEALED PACKED N hours: in the sealed-day tar | stdout, the job's log | one line of text, not parquet (ruling 1 point 2) | N: hours | whoever reads the log |
| CYCLE END bad copies N purge rc R | stdout, the job's log | the line of today | N: copies, packed hours no longer in it; R: the purge's number | the same |
| tars, receipts and removed hours | --dst, --second, --src | as today | as today | as today |
### 5.3 Time
H is taken from the name SEALED_H.ok, and D is its first eight digits. The current hour comes from the UTC clock (line 47), as today. The tool tells nothing about the market, so there is no lookahead to prevent.
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| no packed hour | no SEALED PACKED line | "SEALED PACKED 0 hours" |
| a receipt without any tar that holds the hour | REFUSED EXISTS, counted bad, as today | counted as packed |
| no sealed folder | nothing is said, as today | an error |

## 6. Design
### 6.1 Layers (calls go down only; each layer one job)
One file, its functions as today. Only the marked row changes.
| layer | holds | input | output | contract (each a test, section 12.3) |
|---|---|---|---|---|
| L1 settings | main(): the arguments | argv | folders and switches | unchanged |
| L2 readers | quiet(), day_copy_due() | a folder; a day and the hour now | yes or no | unchanged, old tests 2 and 6 |
| L3 compute (if any) | main(), the loop over the sealed hours. CHANGED: a packed hour is counted apart | the names and the four files | packed, bad | F1 to F5 |
| L4 writers / builders | the copy program and the two purges, imported | as today | as today | F7 |
| L5 entry | main() called by the command | argv | the exit code | unchanged |
### 6.2 Components
```
 main() --+--> purge of live hours (first)
          +--> loop over SEALED_H.ok --> cp.names() for the hour, then for the day --> packed, or cp.copy()
          +--> SEALED PACKED line, when packed is above 0
          +--> live hours, second copy, sealed days, both purges
          \--> CYCLE END line
```
The change, and nothing else (ASK, The change; ruling 1, builder5 point 5):
1. **The loop, lines 61 to 63, now new lines 65 to 72.** The tar and the receipt of the hour come from cp.names(a.dst, day, h, True), the sealed-day pair from cp.names(a.dst, day, None, False, True).
   - Tar missing and the other three there: packed goes up by one.
   - Tar missing otherwise: lines 62 and 63 as they are, at the same depth, so that their text stays equal to the old program's.
   - Tar there: nothing.
   - The counter packed starts at 0 in one new line right before the loop (new line 59). It belongs to this change.
2. **After the loop, before line 64 (new lines 73 and 74).** When packed is above 0, the SEALED PACKED line is printed.
3. **The text at the top, point 1 (new lines 5 to 7).** The new rule, with the reason and "13 Dec 2026, TESTLAB". No date in digits (ruling 1 point 4).

proof/old_against_new.py compares the two files line by line: they differ only in these places (B7).

What each hour gives, for the four files (ASK, What happens for each SEALED_(H).ok):
| hour tar | its receipt | sealed-day tar and receipt | result |
|---|---|---|---|
| there | any | any | nothing |
| missing | there | both there | packed |
| missing | there | one or both missing | tried, REFUSED EXISTS, bad |
| missing | missing | any | copied |

Why presence is enough (ruling 1 point 1): the packing job compared every member of the hour tar with the sealed-day tar before it removed the hour tar (only MANIFEST.tsv may differ), and the purge reads the sealed-day tar back before the day leaves the Mac. The design's words "in the same cycle" are replaced by this: the purge returns earlier while the BUILT mark of D or of the next day is missing.
### 6.3 The quantity register (one definition each)
No market quantity. Two counts and one code:
| quantity | defined in (function) | unit | inputs | card / catalog name |
|---|---|---|---|---|
| packed | main(), the sealed loop | hours | the four files of each SEALED_H.ok | none |
| bad | main() | copies | sealed and live copies that return a number other than 0, second copies that differ, sealed-day copies that return 5, all as today, without the packed hours | none |
| purge rc | main() | code | what the live-hour purge returns at the end; 0 with --no-purge | none |
### 6.4 Processes, threads and limits
One process, one thread, as now. The limit of time is the job's (4 hours, the comment at line 50). A pass that is stopped is simply followed by the next one.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| wrong arguments | argparse's message | 2 | stderr |
| a copy is refused or bad | counts it and goes on | 0; the number in CYCLE END | stdout |
| a packed hour | counts it apart and goes on | 0; SEALED PACKED | stdout |
| an error of the disk, or no live folder | Python's own message, as today | 1 | stderr |
| done | CYCLE END | 0 | stdout |
### 6.6 Speed and memory design
For an hour whose tar is there the work is as today, one look. For an hour whose tar is missing there are at most three more. No cache, no file is opened.
### 6.7 Same output every time
Days and names are sorted, as today. The new line holds a count and no time.
### 6.8 Extension
Any day and any number of hours work without a change. The same rule for the live hour tars would be a new request (ASK, Meanings decided 5).

## 7. Interfaces
### 7.1 The one command
The command of answers.toml, word for word:

```
PYTHONPATH=${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/DSK/scripts python3 src/feed_v2_cycle_v1.py --src FEED_ROOT --dst ARCHIVE_DIR [--keep-hours 12] [--no-purge] [--second DIR] [--marks DIR]. The arguments are those of today, none is new. PYTHONPATH names the folder of the three programs it imports unchanged (copy_feed_v2_day_v1, purge_feed_v2_hours_v1, purge_feed_v2_sealed_v1); once the TESTLAB seat has put the file in that folder it finds them beside it, as today. Exit code as today: 0 at the end of a pass, also when bad copies is above 0. Without --no-purge it deletes hours from FEED_ROOT, so no builder or tester runs it on the real FEED_ROOT or ARCHIVE_DIR (ruling 1)
```
Where the three imported programs lie beside the file, PYTHONPATH is not needed: in DSK/scripts after the swap, and in the fresh agent's trial of X1 (ruling 2 point 2).
| subcommand | does | arguments (each with its rule) | writes | exit codes |
|---|---|---|---|---|
| none, one pass | the hourly upkeep | --src FEED_ROOT --dst ARCHIVE_DIR [--keep-hours 12] [--no-purge] [--second DIR] [--marks DIR] | tars and receipts, as today | 0, 1, 2 |
The template's check, units, read and submit are N/A: the request allows no new argument.
### 7.2 Files and APIs other tools read
The printed lines. ASK (Not checked) found no program that reads the CYCLE END line: hourly_line_v1.py takes the job's own "== END rc" line.
### 7.3 TOOL.json
N/A: the register entry is the row the keeper writes at B8.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | testlab/.venv for the tests; DSK's job Python in use (3.3) | the keeper's environment | PSF |
| argparse, datetime, os, shutil, sys, time | Python's own | none needed | PSF |
| the three programs of DSK/scripts | as they stand there | imported, not copied (ruling 1 point 3) | the lab's own |
| pytest (tests only) | 7.3.1 (step B3) | testlab/.venv | MIT |
### 8.2 Code rules
- Start from a byte copy of the program. If its sha256 does not start with 7948c9e09f713caa, stop and write to labowner.
- Change only what 6.2 lists. Every other line stays as it is, its leading blanks too.
- A new line has no machine path, no date in digits and no coin name (R7, R13).
### 8.3 Shared code and copies (H1-H3, H17, 0d)
| copy in the home | source (dev tree) | role | sha16 | patched (PATCHES_V1.0.json) |
|---|---|---|---|---|
| src/feed_v2_cycle_v1.py | DSK/scripts/feed_v2_cycle_v1.py | the program | 7948c9e09f713caa before the change, 450633056efa45e3 after it | yes, as 6.2 lists; no patch file |
The copy does not stay a second one: it takes the old file's place when the TESTLAB seat puts it in.

## 9. Where everything is placed
### 9.1 The home (dev tree: testlab/tools/feed_cycle_packed_hours)
```
feed_cycle_packed_hours/
  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/feed_v2_cycle_v1.py       the one file
  tests/                        the tester's: test_feed_v2_cycle_v1.py, test_packed_hours.py, test_extra_as_today.py, conftest.py
  proof/                        old_against_new.py (the line by line comparison of B7), wait_real_run.py
  receipts/                     the keeper's
```
### 9.2 Outside the home
| what | where |
|---|---|
| the file in use | DSK/scripts/feed_v2_cycle_v1.py, the old one kept beside it with its date; placed by the TESTLAB seat |
| tars and receipts | --dst; in use the archive folder on SEAGATE8 |
| a test's files | pytest's tmp_path |
| caches, run folders, ledger | N/A: none |

## 10. Settings
N/A: no settings file. Every folder comes in as an argument. The constants of the program stay: 12 hours kept unless --keep-hours says otherwise, 600 s of quiet for a live hour, 03:00Z of the next day for a sealed-day copy.

## 11. Running it on the Mac
### 11.1 Runner job
N/A for this tool: DSK's cycle job starts it, and that job does not change.
### 11.2 Live services (if any)
N/A: no service. A cycle that is running has the old file loaded and finishes with it; the next one loads the new file.

## 12. Tests (written first; small, planted, seconds; run by the keeper)
### 12.1 Unit tests per layer
The tests are the tester's, written at T2 by ruling 1's list and added to at T3. Results of T3:
- known answers and planted inputs 26 of 26 passed, random inputs 1 of 1, separate recount 1 of 1, speed 1 of 1, in 0.82 s;
- every line of src/ is run by a test (92 of 92);
- 60 faults planted in the code: 59 caught, 1 survived. That one is named in answers.toml (survivor_reasons): it changes an argument that names() never reads for a sealed-day tar, so no test can tell it apart;
- the real names test, run by the keeper outside the sandbox: 1 passed in 1.25 s (.keeper/real_run.json, 13:41:50Z).

| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| L2 | tests/test_feed_v2_cycle_v1.py (old tests 2 and 6), tests/test_extra_as_today.py | a live hour with a fresh file; fixed hours | F7 | under 1 s, all together |
| L3 the sealed loop | tests/test_packed_hours.py; old tests 1 and 3 | day 20261020 with one seal, its archive in a scratch folder; random hours of two days | F1 to F6 | the same |
| L4 | old tests 1, 4 and 5; the recount and test_extra_ tests | the same | F7 | the same |
| real | test_real_names_give_the_old_number_split_in_packed_and_bad | the real names, planted as tiny files in tmp_path | F8 | 1.25 s |
### 12.2 Proof of meaning
- Counted by hand: the three examples of ASK, one sealed hour each.
- Old against new: both programs on the same planted real names, with --no-purge. New bad plus packed equals old bad.
- Separate code: the packed hours counted from the list of names, without the program.
- With no packed hour left in the real names the test still passes on the two equalities and prints the count (ruling 1 point 5c). The log of a passing run does not show that print, so how many packed hours the real names held is not known here.
- The packed case itself is proven by Example 1 (proven at T3, receipt receipts/receipts.parquet).
- A fresh agent ran the tool from its documents on a planted feed at X1: the second pass printed SEALED PACKED 1 hours and bad copies 0 (.keeper/x1_trial_20261213T135525Z.json). A first trial at 13:45Z failed because its permissions refused the command (ruling 2).
### 12.3 Guards (each contract of section 6 as a test)
| guard | proves | how |
|---|---|---|
| the right file | the tests import src/ and not DSK's file of the same name | the tests check the imported module's file (ruling 1, tester4 point 1) |
| paths | no machine path in src/ | the keeper's check |
| direction | calls go down only | unchanged calls (6.2) |
| nothing unused | no function without a caller | no new function |
| one definition | the four names come from cp.names only | read of the code; F1 to F3 |
| type check | zero errors on new lines | pyright in testlab/k check. It reports 3 errors, all on unchanged import lines (the three programs of DSK/scripts are not beside the file); ruff reports 1, the unused name today on an unchanged line. Lines copied unchanged are excused by ruling 1 |
| schemas | the two printed lines have their form | F5, F6 |
| same output | a second pass gives the same numbers | N5 |
| isolation | no tar is opened for a packed hour | test_speed_packed_hours_are_only_looked_for (N1) |
| home unchanged | the tool writes only in the folders given to it | by design; tests run in tmp_path |
| mutants | planted faults are caught | the keeper's, at T3: 59 of 60, the last one named (12.1) |
### 12.4 Change and refactor gate
The comparison of 12.2, old against new on the same names: the sum is equal and both archive folders end with the same names.
### 12.5 Performance
The speed test passed at T3: 240 packed hours, at most 4 looks whether a file exists for each, no tar opened, under its bar of 20 s. A real pass was not timed. The 19 refused tries of each pass go away.

## 13. Release and install (H20-H22, the seven steps of H21)
| step | command | where | proof |
|---|---|---|---|
| 1 change | build at B7 until the tests pass | testlab/tools/feed_cycle_packed_hours | testlab/k check |
| 2 edition | the keeper's steps after T3 | the home | the keeper's receipts |
| 3 install | the TESTLAB seat runs the tests of the copy and the two purges in DSK/scripts, then puts the file there between two cycle jobs, the old one kept beside it with its date | DSK/scripts | sha256 of the file placed equals the home's |
| 4 test from the install | the first cycle after the swap | the job's log | bad plus packed equals what the old edition would have given |
| 5 current | N/A: the file name is the same, so the job needs no change | | |
| 6 records, GitHub | the register entry (B8) | the lab | the keeper's row |
| 7 commit | by the seats' own steps | | |
Rollback: put the old file back. Nothing the edition wrote has to be undone.

## 14. Operations
### 14.1 Watching it
The last line of each pass: bad copies should be 0. SEALED PACKED says how many hours on the Mac are held only by a sealed-day tar.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| a receipt is left and no sealed-day pair holds the hour | REFUSED EXISTS and bad copies above 0 | nothing is copied, as today | look in the archive for the hour; no copy can be shown |
| the sealed-day tar goes bad after the packing job removed the hour tars | not in bad copies, neither today nor after the edition. The purge prints KEPT sealed/day=D with "not GOOD" once the next day is built | the day stays on the Mac | make the day tar again from the Mac's day, only when that day never left the Mac. WARNING: not for a day that left and came back (23 and 26 Nov): its folder on the Mac is incomplete (ASK, Why the 19 are there), and a tar made from it would lose data |
| the sealed-day tar or its receipt is removed by hand | the packed hours become bad copies again | REFUSED EXISTS in each pass | find the day tar |
| a packed day never leaves the Mac | SEALED PACKED stays above 0 for days | the purge says why in its KEPT line | read that line |
### 14.3 Runbook
- A normal run is the job's. By hand only on scratch folders and with --no-purge.
- A re-run: the next pass; it takes up what is missing.
- A rollback: section 13.

## 15. Safety
The program starts the purges of the recorder's hours, so level C was proposed (ASK, Rules that apply). What keeps the change safe:
- The packed count goes into one printed line and nowhere else. No purge and no copy reads it.
- The purges make their own checks on the tars right before they remove anything. None of this changes.
- The only copy that is no longer tried is one that copy_feed_v2_day_v1.py refuses, because the receipt is there.
- No real --src or --dst in a build or a test; DSK/scripts is written by no builder.
- No secret is read or written.

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | the request, the design, rulings 1 and 2 |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml, decisions.toml | the contract; the decisions with their sources |
| the text at the top of src/feed_v2_cycle_v1.py | how to use it |
| README.md, CHANGELOG.md, TOOL_CARD.md | whatever the keeper's later steps ask for |

## 17. Decisions (one row per decision; the reasoning kept)
All twelve stand in decisions.toml with their sources.
| id | decision | options considered | why this one (trade-off) | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1 | packed means: hour tar missing, its receipt and the sealed-day pair there | the receipt alone | a receipt alone shows no copy | four names are looked at | ASK, Steps inside the tool 2 |
| D2 | receipt there, sealed-day pair not whole: stays bad | count it as packed | no copy can be shown | as today | ASK, Meanings decided 2 |
| D3 | the sealed-day tar is not read back here | read it in every pass | the packing job and the purge check it; reading is about 10 GB a day and cycle | a tar that goes bad in between shows in the purge's line only | ruling 1 point 1, 13 Dec 2026 |
| D4 | the old hour receipt is kept | remove it | it is the proof of what the hour tar held | the case of D1 can be told from a missing copy | ASK, Meanings decided 4 |
| D5 | the live hour loop is not changed | the same rule there | a live hour leaves the Mac after hours, the packing comes days later | one loop changes | ASK, Meanings decided 5 |
| D6 | the three programs are imported from DSK/scripts by PYTHONPATH | copies in src/ | two of them start deletions and a second copy can fall behind | the tests set the path themselves | ruling 1, table point 1 |
| D7 | R3, R4, R5, R15 (read once) and R15b do not apply | a parquet output | the record of a pass is its printed lines | no receipt of its own | ruling 1, table point 2 |
| D8 | old lines stay; the old text stays and the new date is in words | dates in digits | the keeper refuses those | only new lines are held to R7, R13 and R16 | ruling 1, table points 3 and 4 |
| D9 | the real test plants the real names in a scratch folder | a run on the real folders | that would copy to SEAGATE8 and delete on the Mac | it needs the list of names on SEAGATE8 | ruling 1, table points 5a to 5c |
| D10 | one file, the name of today, put in place by the TESTLAB seat | a second name | the job calls it by name | no job changes | ruling 1, table point 6 |
| D11 | the packed line is printed only when N is above 0, without the word COPY | always print it | old test 3 looks for that word in a pass with nothing to do | a pass without packed hours prints what it prints today | ASK, The change 2 |
| D12 | no new argument; CYCLE END keeps its form | a switch; a third number in the line | its readers know the line | packed stands in its own line | ASK, Input and The change 5 |

## 18. Words used (one definition each)
| word | means |
|---|---|
| sealed hour | an hour with a SEALED_H.ok in sealed/day=D on the Mac |
| hour tar | here feed_v2_sealed_hour=H.tar; the live one is always called the live hour tar |
| sealed-day tar | feed_v2_sealed_day=D.tar |
| sealed-day pair | that tar and its receipt |
| receipt | the tsv beside a tar, with each member's name, bytes and sha256 |
| packed hour | a sealed hour as in D1 |
| bad copy | a copy that was tried and did not end well, counted as in 6.3 |
| packing job | feed_v2_packb_remove_v1.py, which removes hour tars that the sealed-day tar holds |
| purge | a DSK program that removes files from the Mac after their copies were checked |
| pass, cycle | one run of the program |

## 19. Risks, open questions, what to revisit
| item | kind (risk / question / revisit) | when it is decided | who |
|---|---|---|---|
| may the keeper's outside runner list the names on SEAGATE8? | answered: yes, the real names test passed there | B7, 13:35:23Z, and T3, 13:41:50Z (.keeper/real_run.json) | - |
| the program in DSK/scripts may change before the swap. At B7 it had not (sha256 starts 7948c9e09f713caa) | risk | at the swap, by its sha256 | TESTLAB seat |
| once 23 and 26 Nov have left the Mac, the real names may hold no packed hour, and the real test would still pass | risk | the first real cycle after the swap prints the number | TESTLAB seat |
| feed_hour_copy_parts_only changes copy_feed_v2_day_v1.py, which this program imports. names() and the sealed copies stay as they are there | risk | at the swap: the tests of both run again | TESTLAB seat |
| the Python version of DSK's job | question | before the swap | TESTLAB seat |

## 20. Release checklist (ticked with evidence before step 5 of section 13)
- [x] Every section filled or N/A with its reason; every fact with its source (this file, B8)
- [x] Every requirement of section 3 has a test that passed, or says why it has none (T3; N2, N4 and N6 say why)
- [x] The 6 old tests pass, only their path lines changed (T3)
- [x] The three examples of ASK hold (T3)
- [x] The real names: new bad plus packed equals old bad, and packed equals the separate count (T3, .keeper/real_run.json)
- [x] Planted faults caught, or named with a reason (T3: 59 caught, 1 named)
- [ ] The register entry written (by testlab/k check of B8)
- [ ] The file placed by the TESTLAB seat, the old one kept; the first cycle's sum read
