# yday_high_fix: tool card (YDAY_HIGH_FIX_V1_0)

## What it does
For a coin, find which price series and day end the producer of register C11.S06 (yesterday's high, % distance from the close) and its twins C11.S07, C11.S01 and C11.S02 uses, fix it so "yesterday" is the full previous UTC day including its last minute, and write a corrected register edition beside the REG files (ASK.md Job).

## Command
`python src/yday_high_fix.py --coin <COIN> [--days YYYY-MM-DD,...] --out <dir>   (writes <dir>/<COIN>.parquet; the run for the register is --out ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/REGFIX_C11_V0_1)`

## Inputs
parquet, the lab stores as they are, read only through guard_v9g: REG_<COIN>.parquet (${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers) columns t (int64, unix seconds UTC, the END of the minute) and C11.S01, C11.S02, C11.S06, C11.S07 (float64, % distance from the close, + = level above the close), only to keep the same minute rows; MID_<COIN>.parquet (same folder, named in the ask) columns t (int64 unix s, minute END) and mid (float64, USD), the close of each minute; prices from G.prices(coin, a, b): 3-second LOG prices of the Hyperliquid mid (np.exp gives USD), stamps int64 unix seconds, for the highs and lows. Days: guard_v9g ALLOWED_CD, day d0 owns minutes (d0, d0+86400].

## Outputs
parquet, one row per coin and minute end t of an allowed day: t (int64 unix s, minute END), coin (string), close (float64 USD, MID_<COIN> mid at the same t, as the ask names it), yday_high, yday_low (float64 USD, max/min of 3-second prices in the full previous UTC day (d0-86400, d0], last minute included), today_high, today_low (float64 USD, max/min in (d0, t]), C11.S06, C11.S07, C11.S01, C11.S02 (float64, % = (level - close) / close * 100, + = level above the close), why (string, empty when known; the reason when a value is NaN, e.g. previous day not allowed or no mid at t)  Key columns: coin, t. Receipt: coin, days_in, days_out, rows, nan_rows, nan_reasons, prices_read, cause (the producer and series the old C11 used, as found), out_path, secs.

## Limits
Real days: yes: every allowed day of the coin from guard_v9g ALLOWED_CD (any of guard_v9g.COINS), read through guard_v9g open_numbers and prices; the examples are HYPE 2026-02-16/17. Imports: pyarrow,numpy,${HOME_DIR}/volat_release/TestLab/day_guard/current/src/guard_v9g.py,${DATA_DRIVE}/LAB_DATA/ONE_PLACE/code/register_store_v0_2.py. Mutation survivors: yday_high_fix.x_build__mutmut_28 // yday_high_fix.x_main__mutmut_42 // yday_high_fix.x_one_day__mutmut_132 // yday_high_fix.x_one_day__mutmut_18 // yday_high_fix.x_one_day__mutmut_33 // yday_high_fix.x_one_day__mutmut_43 // yday_high_fix.x_one_day__mutmut_54 // yday_high_fix.x_one_day__mutmut_67 // yday_high_fix.x_read_minutes__mutmut_5 // yday_high_fix.x_today_levels__mutmut_22 // yday_high_fix.x_today_levels__mutmut_3 // yday_high_fix.x_write_out__mutmut_5 // yday_high_fix.x_write_receipt__mutmut_10 // yday_high_fix.x_write_receipt__mutmut_27 yday_high_fix.x_today_levels__mutmut_3: equivalent, np.fmax.accumulate of an empty float array returns the same empty array as the else branch // yday_high_fix.x_one_day__mutmut_67: equivalent, np.array of python floats or NaN is float64 already and an empty list gives float64 too

## Tests
tests/ (pytest). Pass lines: {"tests": "every test passes", "coverage": "every line of src/ is run by a test (100%)", "planted_faults": "every planted fault is caught, or named with its reason", "speed": "the tester's speed test passes", "chance": "on shuffled input the judge sits at its chance line (when the tool has one)", "real_days": "the verdict on real days passes in both halves; a FAIL stays a FAIL"}. Judge: tests.

## How to change
A change is a new edition through the test lab's keeper and release_testlab.py; never edit an installed edition.

## Owner
the owner (asked 7 Dec 2026). Built by builder4, tested by tester4,
kept by the TESTLAB seat.
