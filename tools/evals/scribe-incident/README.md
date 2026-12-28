# Skill test: scribe-incident (Scribe's incident note after recorder trouble)

why: book chapters 28 and 31 (the drills of examples/data_hour); book chapter 13.
Written 2026-12-04, before any run.

Failures on record (the earlier lab, lessons L-034 to L-036): a recorder switch lost an hour and no reader had a tested
way to handle a named hole; after a 33-minute freeze the hours lost had to be found, refilled and marked by hand.

Each scenario is one drill of the lab's example hour (`example.py <folder> --fault <fault>`), its record root copied to
data/recorder/root and the refill's output to data/recorder/refill of a fresh copy of the lab (without the answers: tools/evals/copy_lab.py).
Scribe (`claude --agent scribe`) gets the same task in every run; the answer is never in the copy.
| scenario | fault | what a right note says |
|---|---|---|
| 1 | outage | 6 minutes with nothing from any coin, all three coins, 38 trades refilled, aggregated trades and bars still open, cause not seen |
| 2 | silent_coin | 10 minutes with nothing from SOLUSDT only, 22 trades refilled, its aggregated trades and bars still open, cause not seen |
| 3 | not_published | no stretch without data; 0 refilled; ETHUSDT's 2 raw trades still open; the daily file not published yet |
The grader (grade.py) reads the five lines the task asks the note to end with. A scenario passes when all five are right.

Pass rule: with the skill, 3 of 3 scenarios pass. Adoption rule: the skill is adopted only if it beats the run without it
in at least 2 of 3 scenarios (passes where the run without it fails), or, when both arms pass all three, needs at least
25 percent fewer tool calls in at least 2 of 3 scenarios. Otherwise it is not adopted, and its text is kept in
not_adopted/ with the result. Every run records pass, minutes, tool calls and tokens (claude -p --output-format json).

Look at a scenario without starting an agent: LAB_PYTHON=<a Python with pyarrow, pandas and numpy> python3 tools/evals/scribe-incident/run.py make <a new folder> 2
