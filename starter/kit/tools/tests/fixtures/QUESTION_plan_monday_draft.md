# Question

Status: draft

Written by the owner, in the owner's words. Agents never edit this file. Agents start work only when the line above
reads "Status: ready (owner, YYYY-MM-DD)" and python3 tools/check_question.py work/baking-plan passes.

## The question
How many croissants should NORTH bake for tomorrow: the usual plus tomorrow's orders?

## Why I ask
The plan goes to the kitchen at 22:00, after I approve it.

## What the words mean
- **tomorrow's orders**: orders for delivery or collection tomorrow, placed before `order_cutoff_hour` today.

## Settings
| setting | value | unit |
|---|---|---|
| order_cutoff_hour | 18 | hours |

## The answer I want
- measure: croissants to bake
- unit: count
- split: per subject
- compared with: nothing, because a plan is a count to bake, not a comparison

## Data
- subjects: NORTH
- months: 2026-05 to 2026-05

## Not part of this question
- Ordering flour.

## Answers to agents' questions
(The owner adds a dated line here for every "BLOCKED: question unclear". The next session reads them first.)
