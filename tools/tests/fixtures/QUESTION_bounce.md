# Question

Status: ready (owner, 2026-12-01)

Written by the owner, in the owner's words. Agents never edit this file. Agents start work only when the line above
reads "Status: ready (owner, YYYY-MM-DD)" and python3 tools/check_question.py work/bounce-study passes.

## The question
After a sharp drop, how often does the price bounce back, compared with ordinary moments?

## Why I ask
If drops bounce back clearly more often than ordinary moments do, I will study buying after drops. If not, I drop the idea.

## What the words mean
- **the price**: the last traded price of the coin's perpetual future, read every 10 seconds.
- **sharp drop**: the price is at least `drop_size_pct` below its highest price of the last `drop_window_minutes`. The drop is seen at the first moment this is true, and the price at that moment is the drop's low. After a drop is seen, the next one can be seen only when `bounce_window_minutes` have passed. A drop counts only if the `drop_window_minutes` before it and the `bounce_window_minutes` after it both lie inside the months under Data.
- **bounce back**: within `bounce_window_minutes` after the drop is seen, the price climbs back at least `bounce_back_pct_of_drop` of the way from the drop's low to the highest price before it (100 means all the way back).
- **how often**: the share of sharp drops that bounce back.
- **ordinary moments**: for each sharp drop, `ordinary_per_drop` moments drawn at random, with replacement and with random seed 20261202, from the eligible moments: the same coin and the same clock hour, outside every span that starts at the moment a sharp drop is seen and ends `bounce_window_minutes` later, both ends included, and with the next `bounce_window_minutes` inside the months under Data. If no moment in that hour is eligible, that drop has no ordinary moments. An ordinary moment bounces back if, within `bounce_window_minutes`, the price climbs as far, in percent, as that drop's low had to climb to get back to its high.

## Settings
| setting | value | unit |
|---|---|---|
| drop_size_pct | 2.0 | pct |
| drop_window_minutes | 1 | minutes |
| bounce_back_pct_of_drop | 100 | pct |
| bounce_window_minutes | 15 | minutes |
| ordinary_per_drop | 10 | count |

## The answer I want
- measure: the share of sharp drops that bounce back, and the same share for ordinary moments
- unit: pct
- split: per coin and month
- compared with: ordinary moments, as defined above

## Data
- coins: BTC, ETH, SOL
- months: 2025-09 to 2026-05

## Not part of this question
- Whether buying after a drop makes money after costs. That is a later study.
- Drops that start while an earlier drop is still open.

## Answers to agents' questions
(The owner adds a dated line here for every "BLOCKED: question unclear". The next session reads them first.)
- 2026-12-01: "the same clock hour" is the hour on the clock in which the drop is seen (from Nitpick's cold read).
