# Question

Status: ready (owner, 2026-12-01)

Written by the owner, in the owner's words. Agents never edit this file. Agents start work only when the line above
reads "Status: ready (owner, YYYY-MM-DD)" and python3 tools/check_question.py work/late-deliveries passes.

## The question
After a late delivery, how often does the customer order again, compared with deliveries on time?

## Why I ask
If customers order again clearly less often after a late delivery, I will pay for a second van. If not, I will not.

## What the words mean
- **late delivery**: an order delivered more than `late_minutes` after the time promised to the customer. A delivery counts only if the `return_window_days` after it lie inside the months under Data.
- **deliveries on time**: deliveries made no later than `on_time_grace_minutes` after the time promised to the customer.
- **order again**: the same customer places another order within `return_window_days` after the delivery.
- **how often**: the share of late deliveries whose customer orders again; for deliveries on time, the same share.

## Settings
| setting | value | unit |
|---|---|---|
| late_minutes | 30 | minutes |
| on_time_grace_minutes | 5 | minutes |
| return_window_days | 30 | days |

## The answer I want
- measure: the share of late deliveries whose customer orders again, and the same share for deliveries on time
- unit: pct
- split: per subject and month
- compared with: deliveries on time, as defined above

## Data
- subjects: CENTRE, NORTH
- months: 2025-09 to 2026-05

## Not part of this question
- Why customers order again or not. This study only counts.
- Orders placed by staff to test the shop.

## Answers to agents' questions
(The owner adds a dated line here for every "BLOCKED: question unclear". The next session reads them first.)
