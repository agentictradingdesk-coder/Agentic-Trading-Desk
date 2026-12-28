# Design: context_place_fix

## Request
REQUEST.md of the lab owner for Sleuth (STRATEGY), 09 Dec 2026 13:02Z.

## Closest existing tool
context_v0_1.py (${DATA_DRIVE}/LAB_DATA/ONE_PLACE/code/context_v0_1.py) is the producer itself: it ends every window at minute k-1 by design (lag 1), which is the fault.

## Reuses
| what | absolute path | used for |
|---|---|---|
| day guard | ${HOME_DIR}/volat_release/TestLab/day_guard/current/src/guard_v9g.py | every read of allowed days (open_numbers, prices, ALLOWED_CD) |
| context producer V0_1 | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/code/context_v0_1.py | the code to copy into V0_2 with the window ending at k |
| 3-second prices | ${HOME_DIR}/volat_release/TestLab/day_guard/current/src/guard_v9g.py (G.prices) | the independent recount in the tests |

## Steps inside the tool
1. copy context_v0_1.py to context_v0_2.py, edition CONTEXT_V0_2: path_stats and numbers() take the window ending at minute k (x[k-W..k]), net = x[k] - x[k-W] -> numbers/CONTEXT_V0_2/<COIN>/price_picture.parquet
2. check the other groups (volatility, liquidity, events) for the same lag and report: lag found -> fixed the same way
3. lines: CONTEXT_V0_2/coin=<C>/day=<D>/CONTEXT.parquet, same schema, then link TABLE/coin=<C>/day=<D>/CONTEXT.parquet to V0_2 (receipt), V0_1 kept

## Generic
- Can vary: any coin of guard_v9g.COINS, any allowed day.
- Proven by: two coins and two days not in the examples, recounted from 3-second prices (G.prices).

## Never recompute
- the mid prices MID_<COIN>.parquet as stored; the market path and BTC path as V0_1 reads them.

## Rules that apply
R3 R6 R7 R9 R12 R15 R15b.

## Speed budget
Read and write as fast as possible; read the data once; parquet only (rules R15, R15b).
- Reads: each source parquet once per coin, only the columns named in REQUEST.md.
- Kept and reused: the new edition's numbers file per coin; new days only on a rerun.
- Shared work computed once: the per-coin minute series, used for every window.
- Writes: one numbers parquet per coin and one table file per coin-day, each written once.
- One unit (one coin, all days): measured by the builder at B3 on BTC before the full run. Full run (5 coins): the sum. Limit: 300 s per coin, else redesign first.

## Meanings decided
| question | decision | source |
|---|---|---|
| which minute is the last in the window | minute t itself (t = minute END, its close is known at t) | ${DATA_DRIVE}/LAB_DATA/SEATS/STRATEGY/READER_ISSUES_20261209.md issue 3: the true value is the hour ending this minute |
| rank columns (FR) | recomputed from the new values, same days as V0_1 | same method as V0_1 |
