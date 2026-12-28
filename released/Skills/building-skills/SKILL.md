---
name: building-skills
description: Builds or changes a skill in the volat-agent lab by the lab's protocol - the failure first, the test before the text, a program for whatever a program can enforce, one short page, and the owner as the only one who adopts. Use when someone wants a new skill, wants a skill fixed, shortened or split, says agents keep forgetting a step or do a job differently each time, or whenever you are about to edit any SKILL.md.
---
# Building a skill

A skill is a short procedure an agent opens when a task matches. It earns its place only if agents do the job better with it than without it, on a test
written first. Most of what a skill wants to say is better enforced by a program. The page is for what no program can see.
Code home: `${DATA_DRIVE}/LAB_DATA/ONE_PLACE/code/` (python: `/Library/Frameworks/Python.framework/Versions/3.11/bin/python3 -B`).

## Required
1. **Start from failures, not from ideas.** Collect what went wrong without the skill, or with the old one: the runs, what the agent did, what it cost.
   No failure on record, no skill. Work in drafts, in a folder of their own: an adopted page (ADOPTED.md beside it) changes only on the owner's own words.
2. **Ask what a program can enforce.** Fragile or repeated work becomes a command with tested defaults. The shape of the result becomes a check that fails
   with the exact missing piece. Build these first, and run them on one REAL case before any made-up one.
3. **Write the test before any text:** at least three scenarios with a known right answer, a grader that is a program, and the ADOPTION RULE in the test's
   README.md, in a folder `scenarios`. Prove the grader on a right answer and on a wrong one: the answers of the failures on record must fail it. Keep the
   truth and your proof beside the test folder, not in it. A test that every configuration passes says nothing.
4. **Run the baseline:** fresh agents, which have not seen your conversation, on every scenario, with the commands only, and with the old skill if there is
   one. Record for each run: passed or not, minutes, tokens, what it had to write itself and what was unclear. Those notes are the list of defects.
5. **Write the smallest page that fixes what the baseline showed.** Required steps first. Then "If": where a step does not apply, and the fast path. Then one
   pointer to an example. Long material goes to `references/`, one level deep.
6. **Run the same scenarios with the page**, fresh agents again, and apply the adoption rule as written. If the commands alone pass, propose the commands and
   the shortest page that names them.
7. **Run the shape check and fix every FAIL:** `skill_check_v0_2.py <skill folder> --tests <test folder>`.
8. **Bring the owner the table, the draft, and the list of what the draft drops from the adopted page. He adopts.** Only then is it installed (the release steps for a skill are in the skill `volat-release`), with
   ADOPTED.md beside the page: his words, the date, the test result.

## If
- the owner dictates a change himself ("change that step to ..."): make exactly that change and no other, in the adopted page itself: his words are its adoption.
  Log them in the skill's changelog reference, and tell him which test the change has not passed, or that the skill has none.
- The fix is only a typo, a moved path or a renamed command: it needs no test, but it is still his to accept. Propose the one line.
- You find a fault in an adopted skill while doing another job, even a small one: do not edit it. Write the proposal ("the skill says X; on this job X was wrong because Y; here
  is the run") in your report, and go on with your job.
- You cannot start fresh agents, or runs were not allowed: do steps 1, 2, 3 and 5, and report "draft ready, runs owed". Do not write a results file.
- A skill would only describe one tool: write that tool's own header instead.
- The job is not a recurring one: no skill.

## The test runs
- Made-up cases must behave like the real ones in what matters. On 1 Dec 2026 a test with outcomes thrown case by case could not see that a command counted
  luck with the wrong unit; the rerun on the real model did.
- Folder and file names say nothing about the answer. The truth and your own proof runs stay outside the test folder.
- Test agents run on Opus (`model: "opus"`), a few at a time. Say the model and the tokens in the table. One run per scenario says little about time.
- A fresh agent inherits the memory index: keep answers out of its lines.

## The page itself
- One job per skill. Two jobs make two skills that fit together.
- The description says what the skill does and when to use it, in the third person, with the words a request would contain. It is the only part every session sees.
- Aim for one page, under about 100 lines. In SkillsBench (2026) compact skills gained 19 to 21 points, the longest and most complete 0.7.
- Say why a step matters instead of writing MUST. Keep the required steps apart from the example: agents take a sample value for a rule.
- Do not make optional checks compulsory. Most of the waste a skill causes is verification nobody needed.

## Example
The autopsy skill was rebuilt this way on 1 Dec 2026: the plan `${HOME_DIR}/volat_lab/ONE_PLACE/plans/PLAN_AUTOPSY_SKILL_REBUILD_PRO_PRACTICE_20261201.md`
and the test `${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/autopsy_skill_tests/` (README.md with the adoption rule, RESULTS.md of round 1 and what it could not
see, round2/). Read them only if a step above is unclear.

## Reference, opened only when needed
- The mechanics of test runs, grading and a review page: Anthropic's skill `skill-creator`.
- Where each rule above comes from: references/sources.md.
