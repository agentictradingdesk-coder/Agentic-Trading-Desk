# Skill evaluations

why: book chapter 13. Anthropic's rule: write the evaluations
before the skill, measure without the skill first, then with it.

Each skill has three scenarios. Each scenario is a small study folder (fixtures/) and a task (scenario_N.md).
A run copies the fixture into a scratch copy of the lab, starts a fresh agent with the task, and scores the result with the
skill's checker (tools/check_report.py or tools/check_results.py). Run every scenario twice: once with the skill folder
present, once with it removed. Record both in RESULTS.md.

Pass rule (written before any run): with the skill, 3 of 3 scenarios pass the checker. Kill rule: if the skill does not
beat the run without it on at least 2 of 3 scenarios, it is not adopted (rewrite it for what the checks cannot see, or
drop it).

Cost counts too (added 1 Dec 2026, after the first test hit its ceiling at 12 of 12): every run also records its tool
calls, tokens and checker rounds from its session record (tools/session_record.py). When both arms pass, a skill beats
the run without it if it needs clearly less of them, in at least 2 of 3 scenarios; the margin is written before the runs.

Status: run on 1 Dec 2026 (RESULTS.md). Neither skill beat the run without it, so neither was adopted; their text is in
<skill>/not_adopted/. The scenarios stay here for the next version of a skill, which must beat the run without it.

## The crew's skill tests (4 Dec 2026, Parts 2 and 3)

Five kits, each written before any run, each with its grader proven on right and wrong answers (see each README):
| kit | agent | what a right run does | skill under test |
|---|---|---|---|
| scribe-incident | scribe | the recorder's incident note: window, coins, refilled, still open, cause | none yet (written from the run without it) |
| tidy-note | tidy | the weekly disk note: the plan, what it keeps and why, the leftover no rule covers; deletes nothing | none yet |
| baker-incident | baker | the build's incident note: the check that failed and the file at fault; a control with nothing wrong | none yet |
| find-ideas | doc | after the first try: the autopsy, then ideas from its rules only, sealed as an amendment | the DRAFT v2 |
| pixel-change | pixel | one asked change to the screen in screen/ only, by the screen's rules; a request the rules refuse is said, not done | none yet |
Run one arm: python3 tools/evals/run_arm.py <kit> <with|without> <folder outside the lab> [scenario ...]
(scribe-incident has its own run.py, the first kit). Order, by the building-skills process: the run without the
skill first; a skill page is written only from what that run got wrong; then the run with it; the owner adopts.
The first Scribe runs without the skill (4 Dec, 22:30 CET) were stopped after one minute because the AI was used up. They are kept as
invalid and never counted; a run stopped like that now says valid=false.

## What runs from this public copy

All five. tidy-note, find-ideas and pixel-change make their own small world. scribe-incident and baker-incident first play the made-up hour of
[examples/data_hour](../../examples/data_hour/README.md), so they need a Python with pyarrow, pandas and numpy (LAB_PYTHON=<that Python>). A run starts an
agent and costs money. Setting a scenario up and marking an answer cost nothing:

    python3 tools/evals/tidy-note/make_scenario.py <a new folder> 1           # then python3 tools/evals/tidy-note/grade.py <that folder> 1
    python3 tools/evals/scribe-incident/run.py make <a new folder> 2          # then read the files, write the note yourself, and mark it

The copy in which an agent sits an exam holds no answers: [copy_lab.py](copy_lab.py) says what is left out.

Every number in the small result tables of the first two exams (write-report, results-table) is made up. A real market does not give 412
falls of 2 percent within one minute in two months: from January 2023 to August 2025 Bitcoin had 26 such minutes (counted from Binance Vision's
free files, CC BY-NC-SA 4.0).
