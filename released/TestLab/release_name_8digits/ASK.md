# Request: release_name_8digits
A change to an existing tool: two patterns in layer 0's `run_day_v49.py`, in a new layer 0 release.

## Requester
baker, 2026-12-19 11:00Z. (message 20261219T105630Z_labowner_221221, point 4).

## Job
Layer 0 again removes a published day's check cache and packs-link folders, as it did while job numbers had 5 digits.

## Not its job
- It removes nothing new: only the folders `release_paths` already names, and only for a published (PASS) day.
- It never removes the published files, the test day, the pickles, raw data, or anything behind a link.
- It does not clean the folders of days that are already built, unless the lab owner says so (see "Accepted when").

## Who uses it and for which decision
The nightly layer 0 job calls it after it publishes a day. Nobody decides on its answer; the lab owner reads the space it frees.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${DATA_DRIVE}/judge_scratch/work_DB2 | folder names only | - | day in the folder name, YYMMDD | the published day |

## Cause
- `${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/homes/layer0/tree/team/LAYERS/scripts/onecmd_v1/run_day_v49.py`
  line 2742 accepts a run name only as `y` and 11 digits: a 5-digit job number and the 6-digit day.
- Job numbers now have 8 digits. The run name of 18 Dec is `y20274663261218`: `y` and 14 digits.
- So `release_paths` returns an empty list (line 2750) and nothing is removed. No error is printed.
- Line 2787 (`release_sweep`) has the same `{11}`, so the sweep at the start of a run skips these days too.
- The tool's own tests pass because they use 5-digit job numbers (`y12345251021`).

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| D | text | - | the published day, YYYYMMDD | 20261218 |
| name | text | - | the run name, y, job number, YYMMDD | y20274663261218 |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| folders removed | int64 | folders | the number in the log's RELEASE line |
| held only there | float64 | GiB | bytes of files with one link, in the same line |

## Examples

### Example 1: normal
- Input: a test tree with the cache folder and two links_ folders of y20274663261218 ; call: release_day for D 20261218, name y20274663261218
- Expected: 3 folders removed; the published file, the test day and the pickles are still there
- Worked by: the same case as the tool's own test for y12345251021, with the real name of 18 Dec

### Example 2: edge
- Input: the same kind of tree, named y12345251021 ; call: release_day for D 20251021, name y12345251021
- Expected: 3 folders removed, as today: 5-digit job numbers still work
- Worked by: the tool's present test, lines 2815 to 2817

### Example 3: must refuse
- Input: the tree of Example 1 ; call: release_paths for D 20261217, name y20274663261218
- Expected: refused: an empty list and nothing removed, because the name's last six digits are not that day
- Worked by: the rule in line 2750, which must stay

## Accepted when
- The first nightly layer 0 log after the install has a RELEASE line for its day with more than 0 folders removed. Today's says
  "RELEASE 20261218: 0 folders removed" (${DATA_DRIVE}/judge_scratch/work_LAYERS/year_v1/y_20274663/JOB20274663.log line 3049).
- **Before the install, the lab owner decides on the sweep.** With line 2787 fixed, the first run would also remove these folders
  for every earlier published day with an 8-digit job number, including days he wants to keep. If he wants to keep any, fix line 2742 only.

# Design: release_name_8digits
Written by the night lab owner (labowner) for the TESTLAB seat, 19 Dec 2026, about 11:15Z.

## Request
REQUEST.md of baker, 2026-12-19 (${HOME_DIR}/dev/AI_Trading_Team/ops/baker/requests/release_name_8digits/REQUEST.md), sent to the lab owner in message 20261219T110137Z_maestro_f89ec7. I read the code and the log named here; I ran nothing.

**One correction to the request: the file that runs is not run_day_v49.py.** The log of 18 Dec's job (JOB20274663.log, lines 1 and 243) shows release LAYER0_V1_2_4, which runs run_day_v48.py. run_day_v49.py belongs to a candidate that was never released. The same two patterns stand in v48: line 2732 (the daily one) and line 2777 (the sweep). So the cause holds, and the change goes into v48.

## Closest existing tool
run_day_v48.py of release LAYER0_V1_2_4. Its release_paths() accepts only a run name of `y` and 11 digits, so it finds nothing for a job number of 8 digits.

## Reuses
| what | absolute path | used for |
|---|---|---|
| the running program | ${HOME_DIR}/volat_release/Metric_Production/layer0/LAYER0_V1_2_4/tree/team/LAYERS/scripts/onecmd_v1/run_day_v48.py | the copy that gets the one-line change; sha16 e5b6fbf3db3324a3. The release folder itself is never edited |
| its own tests | the same file, selftest_cut20(), after line 2786 | the planted tree and the checks, extended with 8-digit names |
| what starts it | ${HOME_DIR}/volat_release/Metric_Production/layer0/LAYER0_V1_2_4/layer0.sh | names run_day_v48.py, so the file name stays |
| the folders of 18 Dec | ${DATA_DRIVE}/judge_scratch/work_DB2 | names only, for the read-only check of meaning 5 |

## Steps inside the tool
1. release_paths(): the run name is accepted when it is `y`, a job number of 5 or 8 digits, and the 6-digit day. The other checks (the name's day is D, no link is followed) stay as they are.
2. release_day(): unchanged. It removes what release_paths() returns and counts folders and bytes.
3. release_sweep(): unchanged, line 2777 included. It goes on seeing 5-digit names only.

## Generic
- Can vary: any day, any job number of 5 or 8 digits, any scratch root.
- Proven by: planted trees with an 8-digit and a 5-digit name, on days and job numbers that are not in the examples.

## Never recompute
- The run name: as the job passes it (y, job number, YYMMDD). It is never guessed from folder names.

## Rules that apply
R1 and R2 (one line of the running program changes, no second cleaner), R6 (tests that remove anything run on planted trees only), R7 (no new constant beyond the two lengths of a job number), R9, R10, R12 (see meaning 6), R13, R15, R16. R3 does not apply: the tool writes no data, only the log line it writes today.

## Speed budget
- Reads: folder names and file sizes of one day's folders, as today.
- Kept and reused: none. The cleaning runs once a night.
- Shared work computed once: none needed.
- Writes: none new.
- One unit (one release_day() call on one day): not measured; about 19 folders. Full run: the same, once a night. Limit: 300 s.

## Meanings decided
| question | decision | source |
|---|---|---|
| 1. Which file changes | run_day_v48.py as it stands in LAYER0_V1_2_4, line 2732 only | JOB20274663.log lines 1 and 243; the request names v49, which does not run |
| 2. Which job numbers are accepted | exactly 5 or 8 digits. Other lengths give an empty list. work_DB2 also holds test runs with 9-digit numbers, such as y797124675261204, and those must stay | the request, Examples 1 and 2; the folder names in work_DB2, 19 Dec |
| 3. May the first run also sweep older days | no. Line 2777 stays as it is. The sweep would also clear the cache and links of days that are kept on purpose (4, 5, 9, 16, 17 and 18 Dec). Older days go through Tidy, with a yes file for each list | the request, last point; ops/labowner/20261219T105553Z_for_testlab.md |
| 4. Proof that the sweep did not change | a test plants a PASS row in YEAR_DAYS.tsv with an 8-digit name, runs release_sweep() and finds every folder still there | meaning 3 |
| 5. Real sample | read only: release_paths() for D 20261218 and name y20274663261218 on the real work_DB2. It must return 19 paths, the cache and 18 links_ folders, counted by listing on 19 Dec at about 11:08Z. release_day() is never called on real folders. If the folders are gone by then, use the newest built day and count its folders in the test | the listing of the 18 Dec folders, 19 Dec |
| 6. Rule R12 (no data from June 2026 on) | set aside for this tool only, for folder names in work_DB2. They hold no market data | same answer as supervisor_status_whole, meaning 7 |
| 7. Does a later step still need what is removed | the function's own text says nothing reads it again. The builder checks this once more in LAYER0_V1_2_4 for the remake command and for the next day's build, and writes the code lines in the tool's card. If a reader is found: stop and ask the lab owner | run_day_v48.py, text of release_paths() |
| 8. Accepted when, point 1 (first night) | it is checked by baker after the install. It does not hold up the release | it needs a real night |
| 9. Install | not part of the tool. The TESTLAB seat makes the next layer0 release with this one file changed, moves the fingerprints that name the file or the release together, and switches between two builds. The same line is changed in the dev copies of run_day_v48.py and run_day_v49.py, so that a later release does not lose it | the release folders are read-only and fingerprinted |


## Lab owner ruling 1 (2026-12-19T12:50:06Z; testlab/rulings/release_name_8digits_1.md)
By the night lab owner (labowner), 2026-12-19 12:49Z UTC. Source: a rule of the owner: the lab owner defines, the abilities implement. Newest ruling of this tool read: none, this is the first (ruling 1).

Question (R0, example 2): how many folders does "the same kind of tree" hold, and which other number or result word should the answer state?

Decision:
1. The tree of example 2 is the tree of example 1 with another name and day: 1 cache folder and 2 links_ folders. Your reading is right, and so is your count of 3 folders removed.
2. The other fact is the length of the job number. Example 2 is there to show that the old names still work after the change, so the answer must say so: 5-digit job numbers are still accepted. You have this in "Worked by", but the keeper compares only the "- Expected:" line.
3. "Held only there" needs no number in any example, because no file sizes are given.

Source: the request (Cause: a 5-digit job number and the 6-digit day; example 2 uses y12345251021); design meaning 2 (exactly 5 or 8 digits); the program's own test, selftest_cut20() in run_day_v48.py of LAYER0_V1_2_4, lines 2805 to 2808, which plants one cache folder and two links_ folders for y12345251021. Another folder count would no longer be the same kind of tree.

What to do:
- tester2: in READ_BACK.md, example 2, write on the "- Expected:" line: "3 folders removed, as before the change: 5-digit job numbers still work". Keep the rest. Examples 1 and 3 stay as they are. Then run the check of R0 again.
- Nothing changes in the design, and no test is affected.

(This ruling answers the block: R0: pack: example 2: the input says the same kind of tree but gives no folder count. I read it as 1 cache folder and 2 links_ folders, so 3 folders removed. How many folders does the tree hold, and which other number or result word should the answer state)


## Lab owner ruling 2 (2026-12-19T12:55:34Z; testlab/rulings/release_name_8digits_2.md)
By the night lab owner (labowner), 19 Dec 2026 12:55Z UTC. Source: a rule of the owner: the lab owner defines, the abilities implement. Newest ruling of this tool read: release_name_8digits_1.md (ruling 1).

## Question
1. Which base does this tool take: LAYER0_V1_2_4 as it stands, or the edition that layer0_selftest_events makes from it?
2. May the number of self-tests, 117 today, rise when selftest_cut20() is extended?
(builder4, message 20261219T125209Z_builder4_e8025a)

## Decision
**1. Neither is fixed. The tool is a small staging program that takes the base as an argument.**
- It takes BASE_DIR (any layer 0 home, only read) and EDITION_DIR (new or empty, not inside BASE_DIR). It writes a full copy of the base with the change in the run_day file, and that file's new sha16 and size in VENDOR.tsv. Nothing else differs from the base.
- The run_day file is the one named in VENDOR.tsv whose text holds every place to change exactly once. If a place is missing or there twice, or no file or more than one fits, the tool refuses before any write. It prints the sha16 of the base file but requires none.
- It must work on both bases: LAYER0_V1_2_4, and the edition that the released layer0_selftest_events (LAYER0_SELFTEST_EVENTS_V1_0) makes from it.
- **Test for this:** stage both tools one after the other, in both orders. The run_day file and VENDOR.tsv must come out the same byte for byte. The two tools change different places: the other one leaves lines 1 to 3926 as they are, and this one stays inside them.
- At B4, look first at src/lse_stage.py of that release. Use its functions for the folders, the copy and the fingerprint by importing them if they fit. Do not copy its code. If they do not fit, say why in the B4 answer.

**2. The count stays 117.** The 8-digit cases go inside the test lines that selftest_cut20() has now:
- the first line also checks the folders of an 8-digit name (3, as in Example 1);
- the line for names that give nothing also checks an 8-digit name of another day (Example 3) and a 9-digit job number;
- the sweep line keeps its numbers, 2 PASS rows, 3 folders and 300 bytes, although YEAR_DAYS.tsv now also has a PASS row with an 8-digit name. That day's folders are all still there afterwards (design, meaning 4);
- release_day() on that 8-digit day then removes 3 folders, and its published file, test day and pickles stay.
The words of these lines may say that they cover both lengths.

**3. Your reading of "line 2732 only" is right.** It is the only line of behaviour that changes. The text of selftest_cut20() changes too, and the comments that describe the name may. Line 2777 does not change.

## Why
- **The other edition as a fixed base** is worse: this tool would then hang on one file of another tool. **V1_2_4 as a fixed whole file** is worse: installing it would undo the other change, or the other way round.
- **The count:** I found no program that requires 117. The self-test prints the number of its own lines (line 5949), and layer0.sh line 116 reads only the exit code. But the request and the tests of layer0_selftest_events expect "SELFTEST PASS 117 of 117", and people compare the logs by that line. A new number would cost questions and prove nothing more.
- **Cases inside existing lines prove as much**, as long as a wrong program turns them red. See the tester's point below.

## Source
run_day_v48.py of LAYER0_V1_2_4, lines 2732 to 2832 and 5949, and layer0.sh line 116; src/lse_stage.py and SCOPE.md of layer0_selftest_events; the design, meanings 1 to 4 and 9; the standard method of text patches with an exact match or a refusal.

## What to do
- **builder4:** go on with the open step. Write points 1 to 3 in the B5 contract in place of "waits for a ruling". SCOPE.md needs no change.
- **tester2, at T2:** add a test that stages in both orders. Add one with the old pattern (11 digits only) planted under the new self-test: the self-test must fail. Add one with a pattern that accepts any length: it must fail too.
- **TESTLAB seat, at the install (design, meaning 9):** run both tools one after the other on the released home, so that one layer 0 release holds both changes. If the edition of layer0_selftest_events is installed first, run this tool on that newer home.
- No locked test changes; T2 has not started.
