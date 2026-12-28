# Question

Status: ready (owner, 2026-12-02)

Written by the owner, in the owner's words. Agents never edit this file. Agents start work only when the line above
reads "Status: ready (owner, YYYY-MM-DD)" and python3 tools/check_question.py work/<study> passes.

## The question
Is there a forecast of each shop's croissant sales whose skill, walked forward, is above the bar under What counts as success?

## Why I ask
If there is such a forecast, the referee walks it through the held-back months, and only then do I decide whether the shops bake by it. If there is none, the shops keep baking by the usual.

## What the words mean
- **usual**: for one shop and one day, the average number of croissants the shop sold on the same weekday in the `usual_weeks` weeks before.
- **forecast**: for every shop and day, the number of croissants to bake, made by a model from the files tools/walk_forward.py gives it and from nothing else.
- **cost of a forecast**: for a shop and day, `short_cost` for every croissant the shop sold above the forecast, plus `over_cost` for every croissant of the forecast it did not sell, on average over the shop-days.
- **floor**: the usual, used as the forecast.
- **skill**: one minus the forecast's cost divided by the floor's cost, in percent, over the months tools/walk_forward.py counts (tools/score.py).
- **effect worth finding**: the size of pattern the bar under What counts as success was set to see, as tools/check_score.py plants it in its made-up worlds: `effect_worth_finding`.
- **walked forward**: every month forecast by a model trained only on the months before it, as tools/walk_forward.py does; its first two months warm the model up and are not counted.

## Settings
| setting | value | unit |
|---|---|---|
| usual_weeks | 4 | count |
| short_cost | 0.8 | money |
| over_cost | 0.4 | money |
| effect_worth_finding | 20 | pct |

## The answer I want
- measure: the skill of one forecast per try, walked forward
- unit: pct
- split: all together
- compared with: floor

## What counts as success
- measure: skill_pct
- row: ALL
- pass if: above 23

## Data
- subjects: CENTRE, NORTH
- months: 2025-09 to 2026-05

## Not part of this question
- How much flour to buy. That comes later.
- Any fact the files of tools/walk_forward.py do not give the model.

## Answers to agents' questions
(The owner adds a dated line here for every "BLOCKED: question unclear". The next session reads them first.)
