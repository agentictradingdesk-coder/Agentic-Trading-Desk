# yday_high_fix (YDAY_HIGH_FIX_V1_0)

Edition YDAY_HIGH_FIX_V1_0, released 2026-12-09T14:11:31Z by the TESTLAB seat. Every step of the test lab's fixed path (flow_one: scope, rules,
research, contract, architecture, judge, tests before code, owner's yes, build, every test level, verdict, a fresh
agent's trial, register) passed with an independent review; STATUS.md lists each step and its receipt.

What it does: For a coin, find which price series and day end the producer of register C11.S06 (yesterday's high, % distance from the close) and its twins C11.S07, C11.S01 and C11.S02 uses, fix it so "yesterday" is the full previous UTC day including its last minute, and write a corrected register edition beside the REG files (ASK.md Job).

Run: `python src/yday_high_fix.py --coin <COIN> [--days YYYY-MM-DD,...] --out <dir>   (writes <dir>/<COIN>.parquet; the run for the register is --out ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/REGFIX_C11_V0_1)` from this folder, with `${HOME_DIR}/dev/AI_Trading_Team/testlab/.venv/bin/python`.
Input: parquet, the lab stores as they are, read only through guard_v9g: REG_<COIN>.parquet (${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers) columns t (int64, unix seconds UTC, the END of the minute) and C11.S01, C11.S02, C11.S06, C11.S07 (float64, % distance from the close, + = level above the close), only to keep the same minute rows; MID_<COIN>.parquet (same folder, named in the ask) columns t (int64 unix s, minute END) and mid (float64, USD), the close of each minute; prices from G.prices(coin, a, b): 3-second LOG prices of the Hyperliquid mid (np.exp gives USD), stamps int64 unix seconds, for the highs and lows. Days: guard_v9g ALLOWED_CD, day d0 owns minutes (d0, d0+86400].
Output: parquet, one row per coin and minute end t of an allowed day: t (int64 unix s, minute END), coin (string), close (float64 USD, MID_<COIN> mid at the same t, as the ask names it), yday_high, yday_low (float64 USD, max/min of 3-second prices in the full previous UTC day (d0-86400, d0], last minute included), today_high, today_low (float64 USD, max/min in (d0, t]), C11.S06, C11.S07, C11.S01, C11.S02 (float64, % = (level - close) / close * 100, + = level above the close), why (string, empty when known; the reason when a value is NaN, e.g. previous day not allowed or no mid at t)
Real days: yes: every allowed day of the coin from guard_v9g ALLOWED_CD (any of guard_v9g.COINS), read through guard_v9g open_numbers and prices; the examples are HYPE 2026-02-16/17

## How to change
A change is a new edition, never an edit here: ask the test lab (testlab/k ask yday_high_fix <ask file>), the keeper takes the
tool through every step again, then `python3 -B testlab/keeper/release_testlab.py yday_high_fix --version <next>` releases it.
