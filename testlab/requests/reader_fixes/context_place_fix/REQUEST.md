# Request: context_place_fix

## Requester
Lab owner for Sleuth (STRATEGY), 09 Dec 2026 13:02Z. Priority 1. Source of the fault and its examples: ${DATA_DRIVE}/LAB_DATA/SEATS/STRATEGY/READER_ISSUES_20261209.md (issue 3).

## Job
Make the CONTEXT price picture (numbers/CONTEXT_V0_1/<COIN>/price_picture.parquet and the CONTEXT table lines) describe the window
that ENDS at each minute_t (minute END, unix s), including that minute's close, instead of the window ending one minute earlier;
write it as a new edition CONTEXT_V0_2 for all 5 coins and every allowed day, and link the table to it.

## Not its job
- No change to the volatility, liquidity or events groups unless the same one-minute lag is proven there too (check and report).
- Never overwrites CONTEXT_V0_1 (kept for the before/after proof).
- No new readings, no new words.

## Who uses it and for which decision
The sequence reader (LEVELS_MIN place_1h copies coin_1h_place) and Sleuth's minute picture: where the price sits in its 1h/4h/24h/3d/7d
range at the minute being read.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/MID_BTC.parquet (and the other 4 coins) | t, mid | USD | minute END, unix s | guard_v9g ALLOWED_CD |
| ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/CONTEXT_V0_1/BTC/price_picture.parquet | t, coin_1h_place and all price_picture columns | % of range | minute END, unix s | guard_v9g ALLOWED_CD |
| ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/code/context_v0_1.py | path_stats(), numbers(): window ends at k-1 (lag(x, 1)) | - | - | - |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| coin | text | - | BTC ETH HYPE SOL ZEC | BTC |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| all price_picture columns of V0_1 | float64 | as V0_1 | same meaning, window ending AT minute t (close of minute t included) |

## Examples

### Example 1: normal
- Input: ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/MID_BTC.parquet ; call: CONTEXT_V0_2 BTC, minute 2026-01-02 12:05Z
- Expected: coin_1h_place = 30.9 (V0_1 printed 14.6); 12:04Z = 17.6; 12:06Z = 28.5
- Worked by: Sleuth, 3-second prices, place = (close - low) / (high - low) over the hour ending at the minute (${DATA_DRIVE}/LAB_DATA/SEATS/STRATEGY/READER_ISSUES_20261209.md, issue 3 table)

### Example 2: edge
- Input: ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/MID_BTC.parquet ; call: the first minute of a day, 2026-01-02 00:01Z
- Expected: the window crosses midnight and uses the previous day's last minutes (no gap, no NaN unless the previous day is not allowed)
- Worked by: the guard's day edge (d0, d0+86400]; recount by hand from MID

### Example 3: must refuse
- Input: a day not in ALLOWED_CD ; call: CONTEXT_V0_2 BTC on that day
- Expected: refused (NotAllowedDay from the guard), no row written
- Worked by: guard_v9g rule

## Accepted when
On Sleuth's 20-window check (600 minutes, ${DATA_DRIVE}/LAB_DATA/SEATS/STRATEGY/READER_ISSUES_20261209.md issue 3), coin_1h_place is within 1 point of the 3-second recount on every minute; the
183 minutes off by more than 10 points today are 0.
