# hl_book_merge: tool card (HL_BOOK_MERGE_V1_0)

## What it does
Write, into a new out folder, new HLBOOK_<COIN>.parquet files (380,160 rows, the stored 23 columns and types) and new HLMIN_<COIN>_<D>.tsv minute pilot files in which the minutes of the given days that the stored book does not know are filled whole from the LAYERS day files by the minute rule, with PINS.json, HLMIN/HLMIN_INPUTS.tsv and the check receipt MERGE_RECEIPT.parquet.

## Command
`python3 -B testlab/tools/hl_book_merge/src/hl_book_merge.py --stored-dir ${DATA_DRIVE}/playground/ONE_PLACE/numbers --stored-pins ${DATA_DRIVE}/playground/ONE_PLACE/editions/DIM7_BOOK_V0_9_1/params/HLBOOK_INPUTS_V1.json --days-dir ${DATA_DRIVE}/judge_scratch/work_LAYERS/playground/hl_book_seller_20261205/days --coins BTC,ETH,SOL,ZEC --hlmin-dir ${DATA_DRIVE}/judge_scratch/work_LAYERS/playground/hl_minute_20261110 --hlmin-pins ${HOME_DIR}/volat_release/Strategy/dim7_book/DIM7_BOOK_V0_9/params/HLMIN_INPUTS_V7.tsv --hlmin-coins HYPE --days 20251016,20251017,20251018,20251019,20251020,20251021,20251022,20251117,20251118,20251119,20251120,20251121,20251122,20251123,20251124,20251125 --out ${DATA_DRIVE}/words_days/HLBOOK_MERGED_20261223`

## Inputs
parquet, read as stored: stored-dir/HLBOOK_COIN.parquet, 380160 rows, and days-dir/HLBOOK_COIN_YYYYMMDD.parquet, 1440 rows, both with the same 23 columns in this order: t int64 unix seconds, the minute END, a multiple of 60, steps of 60, first 1757462460; then 22 float64 book columns book_age_s s, bid_px ask_px mid price, spread_bp bp, bid_usd_0.1 ask_usd_0.1 tilt_0.1 bid_usd_0.3 ask_usd_0.3 tilt_0.3 bid_usd_0.5 ask_usd_0.5 tilt_0.5 USD and ratio, bid_wall_dist_pct bid_wall_usd bid_wall_x ask_wall_dist_pct ask_wall_usd ask_wall_x bid_reach_pct ask_reach_pct pct USD and ratio; an unknown value is NaN or null, never 0. Pins: stored-pins JSON with files sha256 bytes rows first_t last_t. Text, read because its reader HLMinInput takes that form: hlmin-dir/COIN/HLMIN_COIN_YYYYMMDD.tsv, tab separated, a first line then a header, as_of_utc YYYY-MM-DDTHH:MMZ the minute end, the file of D holds minute ends D 00:01 to D+1 00:00, and hlmin-pins TSV file sha16. Day edges as the guard: day D is t in d0, d0+86400 with d0 excluded and d0+86400 included

## Outputs
In out/HLBOOK_COIN.parquet one row is one minute of one coin, keyed by t, the minute end: the stored row as it was, or, on a minute of the given days that the stored row does not know and the day file knows, the day file row taken whole; same 23 columns and types as the stored file, 380160 rows. In out/MERGE_RECEIPT.parquet one row is one coin and one day of days, or day ALL_OTHER for every row outside them: its counts and verdict. The HYPE rows of the receipt have file HLMIN_HYPE.  Key columns: HLBOOK files: t, unique, sorted, as stored. Receipt: coin, file, day.. Receipt: MERGE_RECEIPT.parquet, one row per coin and day plus one ALL_OTHER row per coin, written last: coin text; file text, the new file name or HLMIN_HYPE; day text YYYYMMDD or ALL_OTHER; rows int64 minutes of that day in the new file; known_before int64 known minutes in the stored file or the old minute pilot file; known_day_file int64 known minutes in the day file, 0 on ALL_OTHER; known_after int64 known minutes in the new file; rows_from_day_file int64 rows taken whole from the day file; rows_equal_stored int64 rows equal value by value to the stored row, NaN equal to NaN; verdict text OK or the first rule broken of ROWS, OUTSIDE_CHANGED, MIXED_ROW, KNOWN_LOST. Beside it: PINS.json with files sha256 bytes rows first_t last_t of the new HLBOOK files, and HLMIN/HLMIN_INPUTS.tsv with header file and sha16, one row per HLMIN file written..

## Limits
Real days: yes: the 16 days 20251016 to 20251022 and 20251117 to 20251125, given by the caller in days, from the stored HLBOOK files in ONE_PLACE/numbers, the LAYERS day files in work_LAYERS/playground/hl_book_seller_20261205/days and the HYPE minute pilot files in work_LAYERS/playground/hl_minute_20261110; every day is before 1 Jun 2026. Imports: pyarrow,pyarrow.parquet,pyarrow.compute,hashlib. Mutation survivors:  

## Tests
tests/ (pytest). Pass lines: {"tests": "every test passes", "coverage": "every line of src/ is run by a test (100%)", "planted_faults": "every planted fault is caught, or named with its reason", "speed": "the tester's speed test passes", "chance": "on shuffled input the judge sits at its chance line (when the tool has one)", "real_days": "the verdict on real days passes in both halves; a FAIL stays a FAIL"}. Judge: tests.

## How to change
A change is a new edition through the test lab's keeper and release_testlab.py; never edit an installed edition.

## Owner
the owner (asked 7 Dec 2026). Built by builder, tested by tester,
kept by the TESTLAB seat.
