# Design: yday_high_fix

## Request
REQUEST.md of the lab owner for Sleuth (STRATEGY), 09 Dec 2026 13:02Z.

## Closest existing tool
register_store_v0_2.py (${DATA_DRIVE}/LAB_DATA/ONE_PLACE/code/register_store_v0_2.py) builds the REG files from the lab day store; the C11 producer is upstream of it and is found from there.

## Reuses
| what | absolute path | used for |
|---|---|---|
| day guard | ${HOME_DIR}/volat_release/TestLab/day_guard/current/src/guard_v9g.py | every read of allowed days (open_numbers, prices, ALLOWED_CD) |
| register store | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/code/register_store_v0_2.py | how REG_<COIN>.parquet is assembled and from which producer C11 comes |
| 3-second prices | ${HOME_DIR}/volat_release/TestLab/day_guard/current/src/guard_v9g.py (G.prices) | the recount of the day high and low |

## Steps inside the tool
1. trace C11.S06 to its producer and find which series and which day end it uses -> a written cause (HYPE 16 Feb: 31.237 vs true 31.253)
2. fix the producer or, if it is a released LAB3 producer, write the corrected C11.S01 S02 S06 S07 as a new numbers edition REGFIX_C11_V0_1/<COIN>.parquet from 3-second prices, previous full UTC day -> numbers per coin
3. the reader's LEVELS read the fixed values (point it at the new edition in a new reader edition, or relink), REG files kept

## Generic
- Can vary: any coin of guard_v9g.COINS, any allowed day.
- Proven by: two coins and two days not in the examples, recounted from 3-second prices (G.prices).

## Never recompute
- the REG files as stored for every column other than C11.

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
| what is yesterday | the full previous UTC day (d0-86400, d0], last minute included | ${DATA_DRIVE}/LAB_DATA/SEATS/STRATEGY/READER_ISSUES_20261209.md issue 1 |
| which price makes the high | the 3-second mid of Hyperliquid as G.prices gives it | ${DATA_DRIVE}/LAB_DATA/SEATS/STRATEGY/READER_ISSUES_20261209.md issue 1 (Sleuth's recount) |
