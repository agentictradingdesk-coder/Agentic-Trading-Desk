# Request: swings_order_fix

## Requester
Lab owner for Sleuth (STRATEGY), 09 Dec 2026 13:02Z. Priority 1. Source of the fault and its examples: ${DATA_DRIVE}/LAB_DATA/SEATS/STRATEGY/READER_ISSUES_20261209.md (issue 2).

## Job
Find why SWINGS_V0_1 gives point lists (start, p1, p2, p3) that are not in time order and whose kinds are swapped, fix the producer
(six_layers_v0_1.swings_one), and write SWINGS_V0_2 numbers and table lines for all coins and allowed days, linked to the table.

## Not its job
- No new swing sizes or definitions; the dials (register C13) stay the source.
- Never overwrites SWINGS_V0_1.

## Who uses it and for which decision
The sequence reader (levels) and Sleuth's minute picture: the last swing highs and lows before the minute (location only).

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/SWINGS_V0_1/BTC/SWINGS_NUM.parquet | t, close, start/p1/p2/p3 _px_l, _t_l (and _s, _m) | USD, unix s | minute END, unix s | guard_v9g ALLOWED_CD |
| ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/code/six_layers_v0_1.py | swings_one() | - | - | - |
| ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/MID_BTC.parquet | t, mid | USD | minute END | guard_v9g ALLOWED_CD |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| coin | text | - | coin | BTC |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| start/p1/p2/p3 _px_<s|m|l>, _t_<s|m|l> | float64 / int64 | USD / unix s | the running leg's start and the three points before, times strictly falling, kinds alternating, each a real extreme of its span |

## Examples

### Example 1: normal
- Input: ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/SWINGS_V0_1/BTC/SWINGS_NUM.parquet ; call: SWINGS_V0_2 BTC, minute 2026-01-02 12:07Z, size large
- Expected: times falling; the 31 Dec 14:09-14:10Z point is a HIGH near 89,152.1 (the top of 31 Dec 12:00-17:30Z), not a low
- Worked by: Sleuth, 3-second prices (${DATA_DRIVE}/LAB_DATA/SEATS/STRATEGY/READER_ISSUES_20261209.md issue 2)

### Example 2: edge
- Input: same file ; call: every minute-size of the 10 flush cases and 100 random windows
- Expected: 0 lists out of order (282 today)
- Worked by: Sleuth's list_ok check in minute_states_v0_7

### Example 3: must refuse
- Input: a day not in ALLOWED_CD ; call: SWINGS_V0_2 BTC on that day
- Expected: refused by the guard, no row
- Worked by: guard_v9g rule

## Accepted when
282 bad minute-sizes become 0, and every point in a sample of 50 random minutes is the extreme bar of its span on 3-second prices.
