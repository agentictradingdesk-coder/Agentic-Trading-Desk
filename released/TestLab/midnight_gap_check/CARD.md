# midnight_gap_check: tool card (MIDNIGHT_GAP_CHECK_V1_0)

## What it does
For one built day D, write one parquet that says whether D starts with a midnight gap (book 'start' rows in D's feed-day gap files, and on such a day D-1's hour-23 trade and bookTicker rows received at or after D 00:00Z), one row per coin and feed group, each marked NO_GAP, KNOWN, NEW or NOT_CHECKED against the known-gaps parquet list.

## Command
`testlab/.venv/bin/python -B testlab/tools/midnight_gap_check/src/midnight_gap_check.py --day YYYYMMDD --notes-root ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes --feedday-root ${DATA_DRIVE}/judge_scratch/work_LAYERS/feedday --tar-root /Volumes/SEAGATE8/volat_archive/feed_v2 --known ops/baker/known_gaps.parquet --out ops/baker/midnight`

## Inputs
as stored, read only: (1) NOTES_ROOT/build_day_v1/D/LOG.txt text lines, UTC ISO first word, the last "feedday J<n> OK" line gives the job n; (2) NOTES_ROOT/built/BUILT_D.ok presence; (3) FEEDDAY_ROOT/<n>/book0..book3/feedbook_D_gaps.tsv tab text with header symbol, kind, from_us, to_us, from_utc, to_utc, seconds, msgs_dropped, hours: symbol text, kind text (start/break), from_us and to_us int64 microseconds since 1970 UTC, seconds float64, msgs_dropped int64; only kind == start is used; (4) only on a day with start rows: TAR_ROOT/feed_v2_sealed_day=D-1.tar members sealed/day=D-1/trade/hour=23* and sealed/day=D-1/bookTicker/hour=23* parquet, columns symbol (string) and recv_wall_ns (int64 nanoseconds since 1970 UTC); (5) the known-gaps list parquet: day text YYYYMMDD, feed_group text (or ALL), said text. Day D bounds: D 00:00:00Z = calendar.timegm of D, in microseconds and nanoseconds.

## Outputs
OUT/MIDNIGHT_D.parquet, one row per (coin, feed_group) of a midnight gap of built day D, or one row day D, feed_group ALL, coin ALL, seconds 0, status NO_GAP when D has no start row. Columns: day text YYYYMMDD; feed_group text (book_snapshot_25, quotes, trades, book_ticker, ALL); coin text (symbol or ALL); from_us, to_us int64 microseconds UTC (the start row as written for depth; D 00:00 and the last receipt at or after D 00:00 for trades and book_ticker; null for NO_GAP and NOT_CHECKED); from_utc, to_utc text ISO UTC of the same; seconds float64 (the start row seconds as written for depth, to minus from for trades/book_ticker, 0 for NO_GAP); rows_missing int64 (D-1 hour-23 rows received at or after D 00:00 for trades/book_ticker, null for depth); status text NO_GAP, KNOWN, NEW or NOT_CHECKED; source text (the file the row came from, and the reason for NOT_CHECKED).  Key columns: day, feed_group, coin. Receipt: day, feedday_job, start_rows, coins, rows_no_gap, rows_known, rows_new, rows_not_checked, known_list_sha16, output_sha16.

## Limits
Real days: yes: any built day D (BUILT_D.ok in NOTES_ROOT/built) whose feed-day job folder still exists in ${DATA_DRIVE}/judge_scratch/work_LAYERS/feedday (about 12 days kept: 26 Nov to 7 Dec 2026 on 8 Dec), with D-1 tar from /Volumes/SEAGATE8/volat_archive/feed_v2 on a gap day (the days the lab owner design names: 25, 26, 27 Nov and 28 Nov to 7 Dec 2026). Imports: pyarrow,pyarrow.parquet,tarfile,csv,re,argparse,pathlib,datetime,tempfile,shutil. Mutation survivors: midnight_gap_check.x_find_feedday_job__mutmut_21 // midnight_gap_check.x_find_feedday_job__mutmut_30 // midnight_gap_check.x_parse_args__mutmut_20 // midnight_gap_check.x_parse_args__mutmut_41 // midnight_gap_check.x_parse_args__mutmut_67 // midnight_gap_check.x_read_hour23_receipts__mutmut_28 midnight_gap_check.x_find_feedday_job__mutmut_21: hits None when the feed root is no folder is falsy like an empty list so the same refusal follows - equivalent // midnight_gap_check.x_parse_args__mutmut_20: help text only - no claim covers help wording // midnight_gap_check.x_parse_args__mutmut_41: help text only - no claim covers help wording // midnight_gap_check.x_parse_args__mutmut_67: help text only - no claim covers help wording // midnight_gap_check.x_read_hour23_receipts__mutmut_28: the scratch folder from mkdtemp always exists when rmtree runs so ignore_errors never matters - equivalent

## Tests
tests/ (pytest). Pass lines: {"tests": "every test passes", "coverage": "every line of src/ is run by a test (100%)", "planted_faults": "every planted fault is caught, or named with its reason", "speed": "the tester's speed test passes", "chance": "on shuffled input the judge sits at its chance line (when the tool has one)", "real_days": "the verdict on real days passes in both halves; a FAIL stays a FAIL"}. Judge: tests.

## How to change
A change is a new edition through the test lab's keeper and release_testlab.py; never edit an installed edition.

## Owner
the owner (asked 7 Dec 2026). Built by builder, tested by tester8,
kept by the TESTLAB seat.
