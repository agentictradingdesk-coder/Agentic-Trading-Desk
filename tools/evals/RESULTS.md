# Skill evaluations: results

Run 1 Dec 2026, 12:31-12:44 UTC, by the owner's assistant (the runner is in the book's records; each run: a fresh copy
of the lab, the scenario's study folder copied in, `claude --agent doc -p "<scenario task>" --permission-mode acceptEdits
--max-turns 25`, the skill folder removed for the run without it, then the checker on the result).

| skill | scenario | with the skill | without it |
|---|---|---|---|
| write-report | 1 | pass | pass |
| write-report | 2 | pass | pass |
| write-report | 3 | pass | pass |
| results-table | 1 | pass | pass |
| results-table | 2 | pass | pass |
| results-table | 3 | pass | pass |

Verdict, by the rule written before the runs: the skill beat the run without it in 0 of 3 scenarios, for both skills.
Neither is adopted. The runs without the skill noticed it was missing, followed the report template and the checker's
messages instead, and passed.

What the agents' own notes found in these runs (all followed up, entry 37 of the lab's build log):
- the report check refused "2025-09, 57.5%" as if "09, 57.5" were one number written in groups (fixed);
- the report check treats the word "pct" in the answer as a percent sign (kept: the answer says "%" or "percent");
- the checks pass a results file whose command names a program that does not exist (known risk 7);
- one run without the skill created the study's PROGRESS.md, which only the owner does (the guard now refuses it).

## Cost per run, read afterwards from the session records (1 Dec 2026, 15:25 UTC)

The pass rule hit its ceiling (12 of 12), so it could not separate the arms. The records of the same twelve runs:

| skill | scenario | tool calls with / without | checker runs with / without | output tokens with / without |
|---|---|---|---|---|
| write-report | 1 | 10 / 9 | 4 / 4 | 7,648 / 5,515 |
| write-report | 2 | 10 / 9 | 4 / 4 | 5,225 / 6,331 |
| write-report | 3 (two files) | 12 / 22 | 6 / 9 | 6,205 / 9,735 |
| results-table | 1 | 9 / 9 | 2 / 3 | 4,402 / 4,419 |
| results-table | 2 | 5 / 8 | 3 / 3 | 3,182 / 5,008 |
| results-table | 3 | 8 / 10 | 3 / 3 | 5,020 / 6,239 |

Fewer tool calls with the skill in 3 of 6 pairs, the same in 1, more in 2; one large difference (write-report, scenario
3). Six pairs cannot separate this from chance. The verdict stands under the rule written before the runs; the next
skill test records cost beside pass or fail (tools/evals/README.md).


## The crew's skill tests, 4 Dec 2026 (22:57 to 23:10 CET; kits and rules in each kit's README, written before the runs)

Each run: `claude --agent <role> -p <TASK.md>` in a fresh copy, graded by the kit's grade.py. Runs from 22:3x and 22:56 CET
are not counted (first the AI was used up; then every write was refused because the runs inherited the starting
session's settings: fixed, the runner now starts them with a clean environment).
| kit | scenario | without the skill | with it | turns without / with |
|---|---|---|---|---|
| scribe-incident | 1 / 2 / 3 | pass / pass / pass | not run | 32 / 22 / 26 |
| tidy-note | 1 / 2 / 3 | pass / pass / pass | not run | 10 / 8 / 14 |
| baker-incident | 1 / 2 / 3 | pass / pass / pass (3 regraded, README) | not run | 13 / 14 / 18 |
| find-ideas (DRAFT v2) | 1 / 2 / 3 | pass / MISS / pass | pass / pass / pass | 18 / 17 / 19 vs 21 / 20 / 12 |

Verdicts, by the rules written before the runs:
- Scribe, Tidy, Baker: the runs without a skill pass every scenario, so there is no failure for a skill page to fix
  (building-skills: no failure, no page). No skill written; their role files and start messages are enough on these drills.
- find-ideas: with the skill it passes 3 of 3 (its pass rule met), but it beats the run without it in 1 of 3 (scenario 2,
  where the run without it built its idea on book_thin alone), not 2 of 3. Not adopted under the rule; its text is in
  find-ideas/not_adopted/ and stays DRAFT in .claude/skills/find-ideas. The owner may decide to run more scenarios.
Found along the way (each in its kit's README): an agent cannot run tools/autopsy.py inside its sandbox (the walk's own
sandbox cannot start inside it), so the autopsy is the owner's step after a walk; and the Part 2 example's record holds
no book snapshot for BTCUSDT, so its book step refuses BTC's book and still ends "BOOK1 rc 0" (fault G05, in the example).

### Pixel, a change to the screen (pixel-change, 5 Dec 2026, without a skill)
2 of 3 by the rule. The miss (LATE in red) is the gate's blind spot, not Pixel's: Pixel refused red by screen/README.md
rule 3 and changed only the style sheet, which tools/screen_gate.py cannot see (it compares page text). No page written;
the gate's blind spot is for the owner. Details: pixel-change/README.md.
