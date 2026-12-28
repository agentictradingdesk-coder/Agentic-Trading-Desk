# Question

Status: draft

Written by the owner, in the owner's words. Agents never edit this file. Agents start work only when the line above
reads "Status: ready (owner, YYYY-MM-DD)" and python3 tools/check_question.py work/late-deliveries passes.

## The question
Do customers often come back after a late delivery?

## Why I ask
If late deliveries lose customers, I will pay for a second van.

## What the words mean
- **late delivery**: an order delivered more than `late_minutes` after the time promised to the customer.

## Settings
| setting | value | unit |
|---|---|---|
| late_minutes | 30 | minutes |

## The answer I want
- measure: the share of late deliveries whose customer orders again
- unit: pct
- split: per subject and month
- compared with: nothing, because I only want to know how often it happens

## Data
- subjects: CENTRE, NORTH
- months: 2025-09 to 2026-05

## Not part of this question
- Why customers come back or not.

## Answers to agents' questions
(The owner adds a dated line here for every "BLOCKED: question unclear". The next session reads them first.)
