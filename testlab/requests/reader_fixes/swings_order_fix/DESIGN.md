# Design: swings_order_fix

## Request
REQUEST.md of the lab owner for Sleuth (STRATEGY), 09 Dec 2026 13:02Z.

## Closest existing tool
six_layers_v0_1.swings_one (${DATA_DRIVE}/LAB_DATA/ONE_PLACE/code/six_layers_v0_1.py) is the producer itself; no released tool rebuilds swing points.

## Reuses
| what | absolute path | used for |
|---|---|---|
| day guard | ${HOME_DIR}/volat_release/TestLab/day_guard/current/src/guard_v9g.py | every read of allowed days (open_numbers, prices, ALLOWED_CD) |
| swing producer V0_1 | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/code/six_layers_v0_1.py | the code to fix (swings_one, swing_texts) |
| 3-second prices | ${HOME_DIR}/volat_release/TestLab/day_guard/current/src/guard_v9g.py (G.prices) | the recount of each point in the tests |

## Steps inside the tool
1. reproduce BTC 2026-01-02 12:07Z size large from SWINGS_V0_1 and trace which leg mapping (lmap / L - k / pt search) puts a later point after the start and swaps kinds -> a written cause with the line
2. fix in six_layers_v0_2.py, edition SWINGS_V0_2: points strictly falling in time, kinds alternating, each the extreme bar of its span -> numbers/SWINGS_V0_2/<COIN>/SWINGS_NUM.parquet
3. lines SWINGS_V0_2 per coin-day, link TABLE/.../SWINGS.parquet to V0_2 (receipt), V0_1 kept

## Generic
- Can vary: any coin of guard_v9g.COINS, any allowed day.
- Proven by: two coins and two days not in the examples, recounted from 3-second prices (G.prices).

## Never recompute
- the register dials C13 as stored (direction, age, size, back), read through lab_series as V0_1 does.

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
| a point whose minute cannot be found on a bar | not known (NaN, t -1), never a guessed minute | ${DATA_DRIVE}/LAB_DATA/SEATS/STRATEGY/READER_ISSUES_20261209.md issue 2: list_ok check |
| what counts as out of order | a point time not strictly before the one after it, or a high below a neighbouring low | ${DATA_DRIVE}/LAB_DATA/SEATS/STRATEGY/READER_ISSUES_20261209.md issue 2 |
