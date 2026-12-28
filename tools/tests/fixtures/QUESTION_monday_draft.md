# Question

Status: draft

Written by the owner, in the owner's words. Agents never edit this file. Agents start work only when the line above
reads "Status: ready (owner, YYYY-MM-DD)" and python3 tools/check_question.py work/bounce-study passes.

## The question
Does the price bounce back after a sharp drop?

## Why I ask
If drops bounce back, I will study buying after drops.

## What the words mean
- **sharp drop**: the price falls by at least `drop_size_pct` within `drop_window_minutes`.

## Settings
| setting | value | unit |
|---|---|---|
| drop_size_pct | 2.0 | pct |
| drop_window_minutes | 1 | minutes |

## The answer I want
- measure: the share of sharp drops that bounce back
- unit: pct
- split: per coin and month
- compared with: nothing, because I only want to know how often it happens

## Data
- coins: BTC, ETH, SOL
- months: 2025-09 to 2026-05

## Not part of this question
- Whether buying after a drop makes money after costs.

## Answers to agents' questions
(The owner adds a dated line here for every "BLOCKED: question unclear". The next session reads them first.)
