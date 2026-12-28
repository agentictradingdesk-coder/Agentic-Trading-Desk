# Request: approval_checks
Written for the STRATEGY seat by the lab owner, 11 Dec 2026.

## Requester
STRATEGY (the research seat): ${HOME_DIR}/volat_lab/example/APPROVAL_CHECKS_V1.md, the exact definitions.

## Job
Four hard checks on a rule before it is approved: nothing from later, the same at other seconds, late, no cliff. One FAIL or one CANNOT TELL = not approved.

## Not its job
- It chooses no rule and no number, finds no moments and writes no result page.
- It reads no day from 1 June 2026 on and opens no sealed key folder.

## Who uses it and for which decision
- The keeper: may a concept (steps 5, 9) or a strategy (steps 6, 14) be approved. Scout and Nitpick run it before they hand in.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${HOME_DIR}/volat_lab/example/PICKS.parquet (the form of a picks table) | coin, t, size_rank, other_rank, r | r in costs after the fee | t = the decision, unix s | 10 Oct 2025 to 31 May 2026 |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| command | text | - | later, clocks, late or cliff | clocks |
| table | text | - | the run's table of that check | clocks.parquet |
| rule | text | - | later only: a program that says yes or no, with its readings, for one coin and second, reading only under a given cut | pick.py |
| out | text | - | the folder of the receipt | out |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| check, line, value, limit, result | text, text, double, double, text | - | a row a pass line; result PASS, FAIL or CANNOT TELL |
The last line printed: PASS, FAIL (the lines) or CANNOT TELL (why).

## Examples
### Example 1: normal
- Input: clocks, a planted table: clock 0 pays 3.0 a trade in both halves; each of the clocks 5, 10 ... 55 pays 2.4 in the first half and 1.8 in the second, 10 trades in each; every reading 2 s old.
- Expected: PASS. The 11 clocks' mean 2.1, both halves above zero, 11 of 11 above zero, share of the minute's end 0.7. The number to report, the mean of the 12 clocks: 2.175.
- Worked by: (2.4 + 1.8) / 2 = 2.1; 2.1 / 3.0 = 0.7, over two thirds; (3.0 + 11 x 2.1) / 12 = 2.175.
### Example 2: edge
- Input: the same table, but one reading of one row is 31 s old.
- Expected: CANNOT TELL, naming the reading; no PASS.
- Worked by: older than 5 s at the read.
### Example 3: must refuse
- Input: later, a rule whose rank base holds one moment after the decision.
- Expected: FAIL, with the count of moments that differ.
- Worked by: one difference is a FAIL.

## Accepted when
1. An older base, made with hindsight (${DATA_DRIVE}/example/OLD_BASE.parquet, size_rank) FAILS check 1 and the honest picks pass it.
2. Every pass line of the page is met exactly at its limit, just under and just over, as the page says.

# Design: approval_checks
Written by the lab owner (TESTLAB seat), 11 Dec 2026.

## Request
The four hard checks of APPROVAL_CHECKS_V1.md, as a program the keeper runs.

## Closest existing tool
- step_recount (the keeper's own recount of steps 5 and 6): same form of bars, receipt and last line; other bars.

## Reuses
| what | absolute path | used for |
|---|---|---|
| the one format reader | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/CANDIDATES_ONEFMT_20261210/onefmt_open.py | what a rule reads through |
| PROVENANCE_V1_0 stamp | ${HOME_DIR}/volat_release/TestLab/provenance/PROVENANCE_V1_0 | the receipt's stamp |

## Steps inside the tool
1. `approval_checks later --picks T.parquet --rule PICK.py --bases DIR --out DIR`. T: coin, t, picked (bool), and any reading and rank columns. The sample is every picked row and as many refused ones, drawn by a seed in the settings. For each, a child process runs `PICK.py --coin C --t T --bases DIR2 --out F` where DIR2 holds copies of every table of DIR with only the rows known before T (column known_t, else t; a table with neither is refused), and where the environment holds LAB_CUT_S = T and a path first in PYTHONPATH with a module onefmt_open that hands on the real reader's values and replaces every value stamped after LAB_CUT_S by nothing. F has one row: picked and the readings. Every column of F is compared with T's: equal within 1e-9, or both empty. PASS at 100 %.
2. First of all a control: a planted rule that asks the reader and the bases for a value after T must get nothing; when it gets one, the whole check is a fault (exit 3), never a PASS. A rule that opens a file outside DIR2 and the reader's folders (seen by an audit hook in the child) is FAIL: it names the file.
3. Also FAIL: a column of T or of a base whose name holds hindsight; a row of a base marked live = false.
4. `approval_checks clocks --table`: columns clock (0, 5 ... 55), coin, t, day, r, oldest_reading_s, oldest_reading. Halves: days up to HALF_DAY and after. CANNOT TELL when a clock is missing, a half of a clock has no row, or any oldest_reading_s is over 5. Lines a, b, c of the page; a clock's mean is over all its rows; the mean of the 11 is the mean of their 11 means. Concept form (column third: 1, 2, 3): the mean over the clocks of third 3 is above that of third 1 in both halves.
5. `approval_checks late --table`: delay (0, 3, 9, 30, 60), coin, t, day, r. Above zero at 3, 9, 30, 60 in both halves; the mean at 60 at least half that at 0. A delay with other moments than delay 0: CANNOT TELL.
6. `approval_checks cliff --table`: cut (name), step (-1, 0, 1), coin, t, day, r. For each cut both steps: above zero in both halves and at least two thirds of step 0; the step's row count must differ from step 0's by one twentieth, give or take one row, else CANNOT TELL.
7. A receipt parquet of the rows, then the stamp; exit 0 PASS, 1 FAIL or CANNOT TELL, 2 a refused call, 3 a fault.

## Generic
- No idea's, coin's or reading's name in the code; every limit in settings/settings.parquet.

## Never recompute
r is read as stored; no reading is made here.

## Rules that apply
R1 R2 R3 R4 R5 R6 R7 R9 R10 R11 R12 R13 R14 R15.

## Speed budget
clocks, late, cliff under 2 s; later under 10 minutes for 300 moments, four children at a time.

## Settings (placed by the lab owner before B7)
- settings.parquet (key, value): HALF_DAY 2026-02-02, SEED 7, AGE_MAX_S 5, SHARE_CLOCKS 0.6666666667, CLOCKS_OVER_ZERO 9, SHARE_LATE 0.5, SHARE_CLIFF 0.6666666667, CLIFF_STEP 0.05, CHILDREN 4, and the two paths of the Reuses.

## Meanings decided
| question | decision | source |
|---|---|---|
| 1. Above zero | more than 0, zero is not | the page |
| 2. At least two thirds | at the limit counts | the page |
| 3. The minute's end pays nothing or less | line c fails | no share of it can be told |

## Hazards
- A cut that is not really made gives a false PASS: the control of step 2 is the test that matters most.


## Lab owner ruling 1 (2026-12-11T08:32:28Z; testlab/rulings/approval_checks_1.md)
# Ruling on approval_checks: the page's lines, in words (lab owner)
By the lab owner (TESTLAB seat), 2026-12-11T08:32Z. Newest ruling of this tool read: none (ruling 1). Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
The block at R0: lines a, b, c of the page APPROVAL_CHECKS_V1.md, which the reader may not open.

## Decision
The page's lines:
1. LATER. The same reading, rank and pick on 100 % of the moments, picked and refused; one difference is FAIL.
2. CLOCKS. Any reading older than 5 s: CANNOT TELL. PASS needs all of: (a) the mean of the 11 other clocks is above zero after the fee in both halves of the days; (b) at least 9 of the 11 are above zero over all days; (c) that mean is at least two thirds of the minute's end (clock 0). The number to report is the mean of the 12 clocks.
3. LATE. Bought 3, 9, 30 and 60 s late: above zero after the fee each time, in both halves; at 60 s at least half is left.
4. CLIFF. Each cut one step looser and one step tighter, a step = one twentieth of the moments: above zero in both halves and at least two thirds kept.

## What to do
The reader works the examples from these lines. Scope and tests take them word for word.

(This ruling answers the block: R0: pack: ASK.md step 4 says lines a, b, c of the page for clocks, but the page APPROVAL_CHECKS_V1.md is outside the project so I may not read it. Please put the exact words of lines a, b and c in ASK.md, without the expected answers, and say which numbers and what number format the Expected lines of examples 1, 2 and 3 should hold. My reading, not yet an answer: a counts the clocks above zero in both halves against 9 of 11, b wants the mean of the 11 above zero in both halves, c wants the mean of the 11 at least two thirds of clock 0. For example 3, is the result word FAIL because the pick di)


## Lab owner ruling 2 (2026-12-11T08:34:27Z; testlab/rulings/approval_checks_2.md)
# Ruling on approval_checks: the form of the three answers (lab owner)
By the lab owner (TESTLAB seat), 2026-12-11T08:34Z. Newest ruling of this tool read: testlab/rulings/approval_checks_1.md (ruling 1). Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
The block at R0: which facts the Expected lines hold.

## Decision
The reader compares the numbers and the words in capitals. Example 1: the result word; the mean of the 11; how many of the 11 are above zero; the share of the minute's end; the mean of the 12, as "the mean of the 12 clocks". Example 2: the words CANNOT TELL, and that there is no PASS. Example 3: the word FAIL.

## What to do
The reader writes READ_BACK.md in that form.

(This ruling answers the block: R0: pack: example 2: the request does not say which facts the Expected line must hold when the answer is CANNOT TELL. Mine says CANNOT TELL, 31 s old, limit 5 s, and the check says one of the requester's 3 facts is missing. Which kind of fact must it name besides these: the count of old readings, the clock or column, the mean of the 12 clocks although nothing can be told, or the exit code. Please put that in ASK.md)


## Lab owner ruling 3 (2026-12-11T08:46:11Z; testlab/rulings/approval_checks_3.md)
# Ruling on approval_checks: five meanings (lab owner)
By the lab owner (TESTLAB seat), 2026-12-11T08:46Z. Newest ruling of this tool read: testlab/rulings/approval_checks_2.md (ruling 2). Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
The block at B5: five meanings.

## Decision
All five as proposed: 1 the concept's line stands in place of a, b and c, ages and missing clocks as before; 2 the share line fails when delay 0 or step 0 pays nothing or less; 3 one step holds more rows and the other fewer, else CANNOT TELL; 4 no picked or no refused row = CANNOT TELL, all the refused when fewer; 5 the last line is CANNOT TELL, except that in later a FAIL found is said first.

## What to do
The builder goes on.

(This ruling answers the block: B5: pack: B5 contract written in answers.toml and decisions.toml, five meanings left that change a result. 1 Clocks, concept form with the column third: does its line stand in place of lines a, b and c, or beside them. Proposed: in place of them, over all 12 clocks, the age and missing clock rules still hold, and a third with no row in a half of a clock is CANNOT TELL. 2 Late and cliff, when delay 0 or step 0 pays nothing or less: proposed the share line fails, as ruled for clocks. 3 Cliff: must one of the steps -1 and 1 hold more rows than step 0 and the other fewer, as one looser and one tig)


## Lab owner ruling 4 (2026-12-11T08:53:33Z; testlab/rulings/approval_checks_4.md)
# Ruling on approval_checks: the twelve decisions (lab owner)
By the lab owner (TESTLAB seat), 2026-12-11T08:53Z. Newest ruling of this tool read: testlab/rulings/approval_checks_3.md (ruling 3). Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
The block at B6: a source for decisions 1 to 5, 7 to 10 and 16 to 18 of decisions.toml, and the two path keys.

## Decision
All twelve are taken as written there, number 17 among them (a reader call that cannot be cut is CANNOT TELL, never PASS). The settings keys are READER_PATH (the file onefmt_open.py) and PROVENANCE_PATH (the src folder of PROVENANCE_V1_0).

## What to do
The builder sets their source to ruling: testlab/rulings/approval_checks_4.md.

(This ruling answers the block: B6: pack: B6 ARCHITECTURE.md is written, only the sources are missing. The tool reads real days in later, so the check takes no ask line as a source and refuses decisions 1 to 5, 7 to 10 and 16 to 18 of decisions.toml. Please give one ruling that takes these twelve as written there. Eleven are the words of the design or of B5. Number 17 is new: a reader call with no time stamp to cut by, such as pct, words, liqmap and liqmap_steps, or a file of the reader opened past it, is CANNOT TELL and never PASS. Please also rule the two path keys of the settings, proposed READER_PATH for the file onefmt_)


## Lab owner ruling 5 (2026-12-11T09:38:47Z; testlab/rulings/approval_checks_5.md)
# Ruling on approval_checks: readers whose opens cannot be seen (lab owner)
By the lab owner (TESTLAB seat), 2026-12-11T09:38Z. Newest ruling of this tool read: testlab/rulings/approval_checks_4.md (ruling 4). Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
The block at T3: a strategy program that opens a file outside its inputs through polars or an arrow file system is not seen: five tests fail, rightly.

## Decision
What cannot be seen is not allowed. In the child that runs the strategy program:
1. polars, duckdb, ctypes, cffi and subprocess may not be imported by the strategy program or what it imports of its own: the run FAILS, with the line "outside files: cannot be seen: <name>" (ctypes that numpy or pandas import for themselves is let be: what counts is an import whose caller lies in the strategy's folder).
2. pyarrow.fs.LocalFileSystem, pyarrow.fs.FileSystem and a filesystem argument of the arrow readers are replaced before the program runs by ones that FAIL the same way.
This is no wall against an ill-meaning program; it finds the careless one. The page of the tool says so in one sentence.

## What to do
builder: the code (B7). The five tests stay as they are: exit 1 with that line.


## Lab owner ruling 6 (2026-12-11T10:10:30Z; testlab/rulings/approval_checks_6.md)
# Ruling on approval_checks: T3 again (lab owner)
By the lab owner (TESTLAB seat), 2026-12-11T10:10Z. Newest ruling of this tool read: testlab/rulings/approval_checks_5.md (ruling 5). Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
The block at T3: no fault was planted, because the keeper did not leave out the cases of a test.

## Decision
The tester was right; the keeper is mended (it compares the name before the bracket). The old outside run was put aside.

## What to do
tester: check again, the run starts anew.

(This ruling answers the block: T3: keeper: T3 planted 0 of 60 faults because of leave_out in testlab/keeper/keeper.py. In the copy a test with cases is named with its case in square brackets, but leave_out compares the whole it.name with the bare name, so test_extra_child_with_no_answer is named as left out and still runs, and the clean run stops on it. See .keeper/mut_last_out.txt. It fails there because the mutated src/child/sitecustomize.py stops in the child process, so its list has no mark. Please compare the part of it.name before the bracket, clear .keeper/t3_outside.json and rerun T3. All 569 tests pass and lines ru)
