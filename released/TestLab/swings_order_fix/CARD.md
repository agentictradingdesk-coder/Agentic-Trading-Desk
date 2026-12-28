# swings_order_fix: tool card (SWINGS_ORDER_FIX_V1_0)

## What it does
For any coin and allowed day, find why SWINGS_V0_1 gives point lists (start, p1, p2, p3) that are not in time order and whose kinds are swapped, fix the producer six_layers_v0_1.swings_one so the points' times are strictly falling, their kinds alternate and each is a real extreme of its span, and write SWINGS_V0_2 numbers and table lines for all coins and allowed days, linked to the table (ASK.md Job, Output).

## Command
`python src/swings_order_fix.py --coin <COIN> [--days YYYYMMDD,...] --out <root> [--link]   (writes <root>/numbers/SWINGS_V0_2/<COIN>/SWINGS_NUM.parquet and <root>/SWINGS_V0_2/coin=<COIN>/day=<D>/SWINGS.parquet; the run for the lab is --out ${DATA_DRIVE}/LAB_DATA/ONE_PLACE --link, which links TABLE/coin=<COIN>/day=<D>/SWINGS.parquet to V0_2 with a receipt and leaves SWINGS_V0_1 as it is)`

## Inputs
parquet, the lab stores as they are, read only through guard_v9g (open_numbers, ALLOWED_CD): SWINGS_V0_1/<COIN>/SWINGS_NUM.parquet (${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers) columns t (int64, unix seconds UTC, the END of the minute), close, high, low (float64 USD, register C13.S01, C13.S02, C13.S03, the minute bars of Binance futures trades as V0_1 read them through lab_series), dir_<k>, age_<k>, size_<k>, back_<k> (float64, register C10 dials of size k = s, m, l: direction +1/-1, minutes since confirmed, size %, share given back) and the old start/p1/p2/p3 _px_<k> (float64 USD), _t_<k> (int64 unix s, -1 not known), the old points only to count the bad lists before the fix; MID_<COIN>.parquet (same folder, named in the ask) columns t (int64 unix s, minute END) and mid (float64 USD), only to check that the minute clock of each day matches; 3-second prices from guard_v9g G.prices only in the tests recount. Days: guard_v9g ALLOWED_CD, day d0 owns minutes (d0, d0+86400].

## Outputs
parquet, numbers: one row per minute end t of an allowed day of the coin (one file per coin, the same columns and types as SWINGS_V0_1): t (int64 unix s, minute END), close, high, low, dir_<k>, age_<k>, size_<k>, back_<k> copied as stored, start_px_<k>, p1_px_<k>, p2_px_<k>, p3_px_<k>, ext_px_<k> (float64 USD) and start_t_<k>, p1_t_<k>, p2_t_<k>, p3_t_<k>, ext_t_<k> (int64 unix s of the point minute END, -1 not known): the running leg start and the three points before it, times strictly falling, kinds alternating, each the extreme C13.S02 (high) or C13.S03 (low) minute bar of its span, a point whose minute is not found on a bar is NaN with t -1; lines: one row per minute and size in the table form of SWINGS_V0_1 (the 15 columns of MAIN, edition SWINGS_V0_2, column small, medium or large)  Key columns: t (numbers, one file per coin, the coin is its folder); minute_t, column (lines, one file per coin and day). Receipt: coin, days_in, days_out, minutes, lists_out_of_order_v0_1, lists_out_of_order_v0_2, points_not_known, cause (the line of six_layers_v0_1.swings_one that puts a later point after the start and swaps kinds, as found), clock_mismatch_days, numbers_path, lines_written, links_made, secs.

## Limits
Real days: yes: every allowed day of the coin from guard_v9g ALLOWED_CD (any of guard_v9g.COINS), read through guard_v9g open_numbers from SWINGS_V0_1/<COIN>/SWINGS_NUM.parquet and MID_<COIN>.parquet; the example is BTC 2026-01-02 12:07Z. Imports: argparse,datetime,importlib.util,os,sys,time,numpy,pyarrow,pyarrow.compute,pyarrow.parquet. Mutation survivors: swings_order_fix.x_extreme_points__mutmut_91 // swings_order_fix.x_extreme_points__mutmut_93 // swings_order_fix.x_load_guard__mutmut_26 swings_order_fix.x_load_guard__mutmut_26: equivalent on this disk, the lab volume and the project are case-insensitive APFS, so isfile of GUARD_V9G.PY finds guard_v9g.py and no test can tell the two apart // swings_order_fix.x_extreme_points__mutmut_91: equivalent, ext is only set to +1 when xs is empty, and then Out.put writes no ext (it needs ks) and the elif needs xs, and the next rebuild sets ext again, so no row can differ // swings_order_fix.x_extreme_points__mutmut_93: equivalent output, cur None rebuilds the points at every row instead of only at a new leg or a beaten start, and the rebuild gives the same points because Bars.best takes the first bar on a tie as the strict better() does, so only the time differs and the speed test on the real workload still passes

## Tests
tests/ (pytest). Pass lines: {"tests": "every test passes", "coverage": "every line of src/ is run by a test (100%)", "planted_faults": "every planted fault is caught, or named with its reason", "speed": "the tester's speed test passes", "chance": "on shuffled input the judge sits at its chance line (when the tool has one)", "real_days": "the verdict on real days passes in both halves; a FAIL stays a FAIL"}. Judge: tests.

## How to change
A change is a new edition through the test lab's keeper and release_testlab.py; never edit an installed edition.

## Owner
the owner (asked 7 Dec 2026). Built by builder3, tested by tester3,
kept by the TESTLAB seat.
