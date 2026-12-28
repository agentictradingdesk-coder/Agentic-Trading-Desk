# Question

Status: ready (owner, 2026-12-02)

Written by the owner, in the owner's words. Agents never edit this file. Agents start work only when the line above
reads "Status: ready (owner, YYYY-MM-DD)" and python3 tools/check_question.py work/<study> passes.

## The question
Is there a kind of sharp drop whose uplift is above the bar under What counts as success? If there is, which one?

## Why I ask
If there is such a kind, the referee counts it on the held-back months, and only then do I decide whether a later study tries to trade it. If there is none, I stop looking for one in these readings.

## What the words mean
- **sharp drop**: an hour in which a coin's price is lower than the hour before by more than `drop_pct` of the hour before.
- **kind of sharp drop**: the sharp drops that share one or two readings (at most `max_readings`) in the readings tables (readings_YYYY-MM.csv) at the hour of the drop, each reading taken with its yes or its no, for example drops at the weekend with a thin book.
- **comes back**: the price one hour after the drop is above the price at the drop.
- **bounce share**: for a group of sharp drops, the share of its drops that come back, in percent, over all five coins together.
- **uplift**: a kind's bounce share minus the bounce share of all sharp drops, in percentage points. A kind with fewer than `min_drops` drops is not measured.

## Settings
| setting | value | unit |
|---|---|---|
| drop_pct | 2 | pct |
| min_drops | 100 | count |
| max_readings | 2 | count |

## The answer I want
- measure: the uplift of one kind of sharp drop per try
- unit: pct
- split: all together
- compared with: nothing, because the bar under What counts as success is the comparison

## What counts as success
- measure: uplift_pct
- row: ALL
- pass if: above 5

## Data
- coins: BTC, ETH, SOL, HYPE, ZEC
- months: 2025-09 to 2026-05

## Not part of this question
- Trading on it. That is a later study, and only after the referee.
- Kinds of three readings or more.

## Answers to agents' questions
(The owner adds a dated line here for every "BLOCKED: question unclear". The next session reads them first.)
