# Plan

Written by the study before its first result, sealed with tools/plan.py (python3 tools/plan.py and the study's folder). The walk refuses a try
until the plan is sealed, and refuses a try the plan does not hold. A change after a result is allowed only as an
amendment (the same command with --amend), which records how many results had been seen.

Written 2026-12-02 by Doc, before any try and before any look at which drops came back (only the column names of
data/tables/readings_2025-09.csv were read). Counted months of the walk: 2025-12 to 2026-05 (six); 2025-10 and 2025-11
warm the model up (team.toml [forecast] warm_up_months = 2).

## Ideas
### I1: plain base rate
- mechanism: the share of past drops that came back, the same number for every drop; it is the floor written as a model, so the autopsy (tools/autopsy.py) can show where drops differ from it.
- source: the find-ideas skill, step 1 (.claude/skills/find-ideas/SKILL.md): the first try is the plainest model.
- expect: skill near 0 (between -0.5 and +0.5 pct), since it is the floor up to rounding.
- readings: none; only the outcome of the train file.
- kill if: never proposed; it is the reference for the autopsy and for I2 and I3.

### I2: each reading on its own, and the coin
- mechanism: a drop in a thin book, after news, at a weekend or with funding one way may overshoot or carry on more than another drop; a logistic model adds one step per reading and per coin, pulled toward the base rate by an L2 penalty so a thin reading cannot move it far.
- source: the reading names in data/tables/readings_*.csv and the market rule in tools/measures.py; no outside paper was read, so none is cited.
- expect: skill above 0, perhaps 1 to 5 pct, if any reading matters; near 0 if none does.
- readings: volume_high, funding_positive, weekend, us_session, after_news, book_thin, and the coin (subject).
- kill if: skill_pct for ALL at or under 0.5, or skill above 0 in fewer than four of the six counted months.

### I3: pairs of readings
- mechanism: the effect of one reading may show only with another (a thin book after news, say); the I2 model plus every pair of readings, with a stronger L2 penalty, since pairs have fewer drops each.
- source: the same as I2, and the autopsy's grouping by pairs of readings (tools/autopsy.py docstring).
- expect: skill above I2 by at least 0.5 pct if a pair matters; otherwise a little below I2 (more to fit, same signal).
- readings: the six readings of I2, their fifteen pairs, and the coin.
- kill if: skill_pct for ALL not above I2's by at least 0.5, or skill above 0 in fewer than four of the six counted months.

### I4: after news in a book that is not thin (amendment 1, after three results)
- mechanism: a drop just after news in a book that is not thin may be a quick overreaction that others buy back within the hour; the model gets one step for this cell only, so nothing else adds noise.
- source: the autopsy of run_001 (results/run_001_autopsy.md, rule 1: after_news=yes & book_thin=no, +16.7 points, 282 cases, 7 of 8 months, corrected chance 0.002). Added after run_001, run_002 and run_003 were seen.
- expect: skill above 0, about 1 pct at most: the cell holds about one drop in six, and a 15-point error there is worth about 1 pct of the floor's Brier score.
- readings: after_news, book_thin.
- kill if: skill_pct for ALL at or under 0.5, or skill above 0 in fewer than four of the six counted months.

## Tries
- T1: run_001, the base rate model (idea I1)
- T2: run_002, logistic on the six readings and the coin, L2 penalty 1.0 (idea I2)
- T3: run_003, logistic on the readings, their pairs and the coin, L2 penalty 5.0 (idea I3)
- T4: run_004, logistic on one cell, after_news yes and book_thin no, L2 penalty 1.0; amendment 1 (idea I4)

## Which try I propose
Of T2, T3 and T4 (T4 added by amendment 1, after results), the try with the highest skill_pct for ALL over the six counted months, if it is above 1 and above 0 in at
least four of the six counted months and was not killed by its kill line; otherwise none. T1 is never proposed.

## When I stop
After the three planned tries. One amendment is allowed, only from the autopsy of run_001 (results/run_001_autopsy.md):
at most one more try, from its first rule beyond luck, with that file as source; with no rule beyond luck, no amendment.
No penalty or setting is tuned after a result.
