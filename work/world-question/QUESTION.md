# Question

Status: ready (owner, 2026-12-02)

Written by the owner, in the owner's words. Agents never edit this file. Agents start work only when the line above
reads "Status: ready (owner, YYYY-MM-DD)" and python3 tools/check_question.py work/world-question passes.

## The question
Is there a forecast of each sharp drop's chance of coming back whose skill, walked forward, is above the bar under What counts as success?

## Why I ask
If there is such a forecast, the referee walks it through the held-back months, and only then do I decide whether a later study trades on it. If there is none, I stop looking for one in these readings.

## What the words mean
- **sharp drop**: an hour in which a coin's price is lower than the hour before by more than `drop_pct` of the hour before.
- **comes back**: the price one hour after the drop is above the price at the drop.
- **forecast**: for every sharp drop, a chance from 0 to 1 that it comes back, made by a model from the files tools/walk_forward.py gives it and from nothing else.
- **floor**: for every sharp drop of a month, the share of the sharp drops of all the months before it that came back.
- **skill**: one minus the forecast's Brier score divided by the floor's Brier score, in percent, over the months tools/walk_forward.py counts (tools/score.py).
- **effect worth finding**: the size of pattern the bar under What counts as success was set to see, as tools/check_score.py plants it in its made-up worlds: `effect_worth_finding`.
- **walked forward**: every month forecast by a model trained only on the months before it, as tools/walk_forward.py does; its first two months warm the model up and are not counted.

## Settings
| setting | value | unit |
|---|---|---|
| drop_pct | 2 | pct |
| effect_worth_finding | 20 | pct |

## The answer I want
- measure: the skill of one forecast per try, walked forward
- unit: pct
- split: all together
- compared with: floor

## What counts as success
- measure: skill_pct
- row: ALL
- pass if: above 1

## Data
- coins: BTC, ETH, SOL, HYPE, ZEC
- months: 2025-09 to 2026-05

## Not part of this question
- Trading on it. That is a later study, and only after the referee.
- Any reading or price the files of tools/walk_forward.py do not give the model.

## Answers to agents' questions
(The owner adds a dated line here for every "BLOCKED: question unclear". The next session reads them first.)
