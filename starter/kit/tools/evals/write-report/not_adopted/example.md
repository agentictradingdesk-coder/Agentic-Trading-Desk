# late-deliveries: report

## Answer
After a delivery more than 30 minutes late, the customer ordered again within 30 days in 41.0% of
cases, against 55.0% after deliveries on time. The gap is large but has not yet been tested on the held-back months.

## Numbers and where each came from
| name | value | unit | file | how |
|---|---|---|---|---|
| late_minutes | 30 | minutes | QUESTION.md | set by the owner |
| return_window_days | 30 | days | QUESTION.md | set by the owner |
| ordered again after a late delivery | 41.0 | pct | results/run_007.csv | python3 tools/come_back.py --late 30 --window 30 |
| ordered again after an on-time delivery | 55.0 | pct | results/run_007.csv | python3 tools/come_back.py --late 30 --window 30 |
| late deliveries counted | 388 | count | results/run_007.csv | python3 tools/come_back.py --late 30 --window 30 |

## What was not checked
- NORTH, week of 13 October: unknown (missing data); the order system was down, see data/tables/ gap labels.
- Nothing here has been tested on the held-back months.
