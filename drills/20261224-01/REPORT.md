# bake-less-days: report

## Answer
No. In 2025-09 to 2026-05, no kind of day tried has a NORTH croissant shortfall below the sealed bar. There were 13 tries, one for each one-fact kind of day: every value of weather, market day, school holiday, street event, roadworks and payday week. Temperature was left out, as the owner's answer says. The highest shortfall is on rainy days: 1.67% over 58 days (results/run_002.csv). The lowest is on school holidays: -3.01% over 50 days (results/run_006.csv), so NORTH sells a little more than the usual on those days. No try is named for the final test, so this study gives no reason to open the held-back months. On this data, the answer to "Why I ask" is to keep baking the usual in NORTH. Two-fact kinds were not tried (see below).

## Numbers and where each came from
| name | value | unit | file | how |
|---|---|---|---|---|
| usual_weeks | 4 | count | QUESTION.md | set by the owner |
| min_days | 8 | count | QUESTION.md | set by the owner |
| shortfall_pct weather=cloud | -0.20 | pct | results/run_001.csv | python3 work/bake-less-days/shortfall.py --run 001 weather=cloud |
| shortfall_pct weather=rain | 1.67 | pct | results/run_002.csv | python3 work/bake-less-days/shortfall.py --run 002 weather=rain |
| days used, weather=rain | 58 | count | results/run_002.csv | python3 work/bake-less-days/shortfall.py --run 002 weather=rain |
| days left out without a full usual, weather=rain | 6 | count | results/run_002.csv | python3 work/bake-less-days/shortfall.py --run 002 weather=rain |
| shortfall_pct weather=sun | -2.25 | pct | results/run_003.csv | python3 work/bake-less-days/shortfall.py --run 003 weather=sun |
| shortfall_pct market_day=yes | -1.77 | pct | results/run_004.csv | python3 work/bake-less-days/shortfall.py --run 004 market_day=yes |
| shortfall_pct market_day=no | 0.18 | pct | results/run_005.csv | python3 work/bake-less-days/shortfall.py --run 005 market_day=no |
| shortfall_pct school_holiday=yes | -3.01 | pct | results/run_006.csv | python3 work/bake-less-days/shortfall.py --run 006 school_holiday=yes |
| days used, school_holiday=yes | 50 | count | results/run_006.csv | python3 work/bake-less-days/shortfall.py --run 006 school_holiday=yes |
| shortfall_pct school_holiday=no | 0.38 | pct | results/run_007.csv | python3 work/bake-less-days/shortfall.py --run 007 school_holiday=no |
| shortfall_pct street_event=yes | 0.46 | pct | results/run_008.csv | python3 work/bake-less-days/shortfall.py --run 008 street_event=yes |
| shortfall_pct street_event=no | -0.48 | pct | results/run_009.csv | python3 work/bake-less-days/shortfall.py --run 009 street_event=no |
| shortfall_pct roadworks=yes | 0.24 | pct | results/run_010.csv | python3 work/bake-less-days/shortfall.py --run 010 roadworks=yes |
| shortfall_pct roadworks=no | -0.47 | pct | results/run_011.csv | python3 work/bake-less-days/shortfall.py --run 011 roadworks=no |
| shortfall_pct payday_week=yes | 0.67 | pct | results/run_012.csv | python3 work/bake-less-days/shortfall.py --run 012 payday_week=yes |
| shortfall_pct payday_week=no | -0.70 | pct | results/run_013.csv | python3 work/bake-less-days/shortfall.py --run 013 payday_week=no |
| days left out without a full usual, weather=cloud | 16 | count | results/run_001.csv | python3 work/bake-less-days/shortfall.py --run 001 weather=cloud |
| days left out without a full usual, weather=sun | 6 | count | results/run_003.csv | python3 work/bake-less-days/shortfall.py --run 003 weather=sun |

## What was not checked
- Two-fact kinds of day (for example rainy market days) were not tried. Before seeing any number, I chose to try only the one-fact kinds (PROGRESS.md, NOW of 2026-12-01 14:50). There are 70 two-fact kinds; trying them all would mostly turn up winners by chance. One of them could still be above the bar. Whether to try a short list of them, and which ones, is the owner's call.
- No spread or uncertainty was worked out for any shortfall. The table gives averages only, with no test of whether a kind differs from zero.
- Days in the first four weeks of 2025-09 have no full usual. They are left out of every kind (CONVENTIONS.md item 5): the three weather kinds together leave out 28 days (results/run_001.csv, run_002.csv and run_003.csv). Every day has one sales row and one day-facts row, so no day was left out for missing data.
- The usual follows the last four same weekdays. A rise or fall in sales over the season therefore shows up as shortfall in every kind alike; this was not separated out.
- Counter sales may sit below demand on days the shop sold out. The tables do not say when that happened, so this was not checked.
- The held-back months were not opened (only the owner opens them, with tools/final_test.py). CENTRE and other products were not read; they are not part of this question.
- The program was tested on made-up tables (work/bake-less-days/test_shortfall.py, all PASS), not against any independent count on the real data. Tally's recount reruns the saved commands.
