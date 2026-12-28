# Request: yday_high_fix

## Requester
Lab owner for Sleuth (STRATEGY), 09 Dec 2026 13:02Z. Priority 1. Source of the fault and its examples: ${DATA_DRIVE}/LAB_DATA/SEATS/STRATEGY/READER_ISSUES_20261209.md (issue 1).

## Job
Find which price series and day end the producer of register C11.S06 (yesterday's high, % distance from the close) and its twins
C11.S07 (yesterday's low), C11.S01/S02 (today's high/low) uses, fix it so "yesterday" is the full previous UTC day including its
last minute, and write a corrected register edition; the reader's LEVELS (YDAY_HIGH/LOW, TODAY_HIGH/LOW) then read the fixed values.

## Not its job
- No change to the reader's LEVELS logic (it only copies the register).
- Never overwrites the current REG files; a new edition beside them.

## Who uses it and for which decision
The sequence reader's LEVELS and Sleuth's minute picture: is the price above or below yesterday's and today's high and low.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/REG_HYPE.parquet | t, C11.S01, C11.S02, C11.S06, C11.S07 | % from close | minute END, unix s | guard_v9g ALLOWED_CD |
| ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/MID_HYPE.parquet | t, mid | USD | minute END | guard_v9g ALLOWED_CD |
| ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/code/register_store_v0_2.py | how REG files are built (the C11 producer is found from here) | - | - | - |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| coin | text | - | coin | HYPE |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| C11.S06 (and S01 S02 S07) | float64 | % | distance from the close to the level; + = level above the close |

## Examples

### Example 1: normal
- Input: ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/REG_HYPE.parquet ; call: HYPE, 2026-02-17 01:05Z
- Expected: yesterday's high = 31.253 (16 Feb 23:59:39Z); close 31.245; C11.S06 = +0.0256 (today -0.0256, high 31.237)
- Worked by: Sleuth, 3-second prices (${DATA_DRIVE}/LAB_DATA/SEATS/STRATEGY/READER_ISSUES_20261209.md issue 1)

### Example 2: edge
- Input: same ; call: HYPE 2026-02-17 00:30-01:40Z (7 minutes)
- Expected: one constant yesterday-high of 31.253 at every minute
- Worked by: recount from 3-second prices of 16 Feb

### Example 3: must refuse
- Input: a day whose previous day is not allowed ; call: C11.S06 there
- Expected: not known (NaN) with the reason, never a value from a partial day
- Worked by: guard_v9g rule

## Accepted when
On all 5 coins and 30 random allowed days, yesterday's and today's high and low equal the 3-second recount to the tick.
