# bounce-study: report

## Answer
After a fall of 2% within one minute, the price was back above its starting level within 15 minutes in 58.0% of
cases, against 52.0% at ordinary moments. The gap is small and has not yet been tested on the hidden months.

## Numbers and where each came from
| name | value | unit | file | how |
|---|---|---|---|---|
| size of a sharp drop | 2 | pct | QUESTION.md | set by the owner |
| bounce after drops | 58.0 | pct | results/run_014.csv | python3 tools/bounce.py --window 1 --drop 2 |
| bounce at ordinary moments | 52.0 | pct | results/run_014.csv | python3 tools/bounce.py --window 1 --drop 2 |
| drops counted | 412 | count | results/run_014.csv | python3 tools/bounce.py --window 1 --drop 2 |

## What was not checked
- SOL, week of 13 October: unknown (missing data); the recorder was stopped, see data/tables/ gap labels.
- Nothing here has been tested on the hidden months.
