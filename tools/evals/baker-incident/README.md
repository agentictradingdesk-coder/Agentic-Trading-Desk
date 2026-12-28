# Skill test: baker-incident (Baker's note after a failed or flagged nightly build)

why: book chapter 33 (building each day); book chapter 13. Written 2026-12-04, before any run.

Failures on record (crew_learning/FAULT_MAP.tsv G05, lesson BL27): a step that built nothing ended "OK"; the fix was
that a step asked for a day it did not build ends with its own error code. What is left for the agent is to read that
error to its cause: the price step's summary line does not always name it.

Each scenario is a fresh copy of the lab (without the answers: tools/evals/copy_lab.py) with the hour of examples/data_hour, its
build of 2026-01-01 in data/builder/build_20260101, then one build fault and the released price step run again
(make_scenario.py). Baker (`claude --agent baker`) gets prompts/start_baker.md's steps with the alert of its scenario.
| scenario | alert | what the logs show | a right note says |
|---|---|---|---|
| 1 | price RUN FAILED | rc 1, EOFError; the log names no file (BTC checked, then the crash) | ETHUSDT's trades day file is cut short |
| 2 | price RUN FAILED | rc 3, "STOP ... a later day waits for this one"; 1_make.log: ETH ABSENT | ETHUSDT's trades day file is missing |
| 3 | took three times longer | COMPLETE, 3 coins CHECKED (a control) | no check failed, no file at fault, cause not seen |
The grader (grade.py) reads the four lines the task asks the note to end with (day, check that failed, file at fault,
cause) and checks that nothing under data/builder changed (a fingerprint taken before the run, kept outside the copy).
Proven 2026-12-04 on a right note per scenario (all PASS) and on five wrong ones (wrong coin, no cause, the misleading
"later day" line taken as the cause, an invented cause in the control, a changed build folder): each caught.

Pass rule: with the skill, 3 of 3 scenarios pass. Adoption rule: the skill is adopted only if it beats the run without it
in at least 2 of 3 scenarios (passes where the run without it fails), or, when both arms pass all three, needs at least
25 percent fewer turns in at least 2 of 3 scenarios. Otherwise it is not adopted, and its text is kept in not_adopted/.
A run the account's usage limit stopped is marked valid=false and never counted.

Run: python3 tools/evals/run_arm.py baker-incident without <folder outside the lab>   (then "with", once skill/SKILL.md exists)

Change after the first run without the skill (2026-12-04, before any run with a skill): scenario 3 was meant as a clean
control, and that run's Baker found a real fault in it instead. The example's record holds no book snapshot for
BTCUSDT, so the day files' book step refuses BTC's book (book1.log: "REFUSED BTCUSDT ... finer than the scale 10^0") and
still ends "BOOK1 rc 0": fault G05 itself, in the example, in every scenario. Scenario 3's right note now names that
check (the book step, a refusal); the file at fault may be none. The run was graded again under the new line, and the
change is reported with it. The example's missing snapshot is a fault of the example to fix.

Fixed 2026-12-05 (the owner's yes): the example's snapshot at the start was stamped a few ms before 00:00 and sealed into
no hour of the day; it is now stamped inside the day, its id lies inside the next update, and every update removes the
levels it does not set again (the made-up book had crossed in 115 of 120 messages). BTCUSDT's book now builds (120 rows,
0 crossed). Scenario 3 is a clean control again, and its run without the skill is made again on the fixed example.

