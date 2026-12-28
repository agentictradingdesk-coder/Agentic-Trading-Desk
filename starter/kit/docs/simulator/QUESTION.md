# Question

Status: ready (owner, 2026-12-02)

Written by the owner, in the owner's words. Agents never edit this file. Agents start work only when the line above
reads "Status: ready (owner, YYYY-MM-DD)" and python3 tools/check_question.py work/<study> passes.

## The question
Is there a kind of day whose uplift is above the bar under What counts as success? If there is, which one?

## Why I ask
If there is such a kind of day, the referee counts it on the held-back months, and only then do I decide whether the shops bake more on those days. If there is none, the shops keep baking by the usual.

## What the words mean
- **usual**: for one shop and one day, the average number of croissants the shop sold on the same weekday in the `usual_weeks` weeks before.
- **above usual**: how far a shop's croissant sales on a day are above its usual, in percent of the usual; a day below its usual counts as a negative number.
- **kind of day**: the days that share one or two day facts (at most `max_readings`) in the days tables (days_YYYY-MM.csv), each fact taken with one of its values, for example rainy market days. Temperature is not one of the day facts here.
- **uplift**: a kind of day's average above usual, over the days of both shops, minus the average above usual of all days of both shops, in percentage points. A kind with fewer than `min_days` shop-days is not measured.

## Settings
| setting | value | unit |
|---|---|---|
| usual_weeks | 4 | count |
| min_days | 10 | count |
| max_readings | 2 | count |

## The answer I want
- measure: the uplift of one kind of day per try
- unit: pct
- split: all together
- compared with: nothing, because the bar under What counts as success is the comparison

## What counts as success
- measure: uplift_pct
- row: ALL
- pass if: above 5

## Data
- subjects: CENTRE, NORTH
- months: 2025-09 to 2026-05

## Not part of this question
- How much to bake. That comes later, and only after the referee.
- Kinds of three day facts or more.

## Answers to agents' questions
(The owner adds a dated line here for every "BLOCKED: question unclear". The next session reads them first.)
