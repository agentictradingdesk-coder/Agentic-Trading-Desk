# feed_cycle_packed_hours: tool card (FEED_CYCLE_PACKED_HOURS_V1_0)

## What it does
Run the recorder's hourly upkeep exactly as feed_v2_cycle_v1.py does today, by a small edition of that program in which a sealed hour whose own tar is missing, while its receipt, the sealed-day tar and the sealed-day receipt are all there, is counted as packed and named in one printed line, instead of being tried again and counted as a bad copy.

## Command
`PYTHONPATH=${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/DSK/scripts python3 src/feed_v2_cycle_v1.py --src FEED_ROOT --dst ARCHIVE_DIR [--keep-hours 12] [--no-purge] [--second DIR] [--marks DIR]. The arguments are those of today, none is new. PYTHONPATH names the folder of the three programs it imports unchanged (copy_feed_v2_day_v1, purge_feed_v2_hours_v1, purge_feed_v2_sealed_v1); once the TESTLAB seat has put the file in that folder it finds them beside it, as today. Exit code as today: 0 at the end of a pass, also when bad copies is above 0. Without --no-purge it deletes hours from FEED_ROOT, so no builder or tester runs it on the real FEED_ROOT or ARCHIVE_DIR (ruling 1)`

## Inputs
names of files and printed lines, not parquet (ruling 1 point 2): the new condition opens no file and reads no row, column, price or coin. FEED_ROOT/sealed/day=YYYYMMDD/SEALED_H.ok: the names only, H is ten digits, the UTC hour. For each such H, whether four files exist in ARCHIVE_DIR: feed_v2_sealed_hour=H.tar, its receipt (the same name and .sha256.tsv), feed_v2_sealed_day=YYYYMMDD.tar, its receipt. All four names come from names() in copy_feed_v2_day_v1.py. The day is the first eight digits of H. Everything else the pass reads (FEED_ROOT/live, the second copy, the marks, what the copy program and the two purges read) is as today. Units: hours and copies, counted. Clock: UTC, from the names; the current hour from the system clock, as today

## Outputs
names of files and printed lines, not parquet (ruling 1 point 2). One printed line is one event of the pass, as today. One line is new: SEALED PACKED N hours: in the sealed-day tar. It is printed once, after the sealed hours and before the live hours, only when N is above 0. N is the number of SEALED_H.ok names whose hour tar is missing while the hour receipt, the sealed-day tar and the sealed-day receipt are all there. For such an hour no SEALED COPY and no REFUSED EXISTS line is printed, nothing is copied and it is not in bad copies. Last line, same form as today: CYCLE END bad copies N purge rc R. The files written in ARCHIVE_DIR and in the --second folder, and the files removed from FEED_ROOT, are as today. The other cases of a sealed hour are as today: hour tar there, nothing; hour tar and its receipt both missing, copied; only the hour receipt there and the sealed-day tar or its receipt missing, tried again, REFUSED EXISTS, counted bad  Key columns: the sealed hour H (ten digits, UTC), once per SEALED_H.ok name; the SEALED PACKED line and the CYCLE END line come at most once per pass. Receipt: no receipt of its own, as today (ruling 1 point 2): the printed lines are the record of the pass, N packed hours and N bad copies and the purge rc. The tsv receipts beside the tars are written by copy_feed_v2_day_v1.py, unchanged.

## Limits
Real days: no: it looks only whether files exist and opens no row, price or coin. Imports: argparse,datetime,os,shutil,sys,time,${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/DSK/scripts/copy_feed_v2_day_v1.py,${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/DSK/scripts/purge_feed_v2_hours_v1.py,${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/DSK/scripts/purge_feed_v2_sealed_v1.py. Mutation survivors:  feed_v2_cycle_v1.x_main__mutmut_139: no change in behaviour. It turns sealed_only from False to True in a call of names with sealed_day True. names in copy_feed_v2_day_v1.py lines 100 to 106 returns the sealed-day names at once when sealed_day is True and never reads sealed_only, so both calls give the same two names and no test can tell them apart

## Tests
tests/ (pytest). Pass lines: {"tests": "every test passes", "coverage": "every line of src/ is run by a test (100%)", "planted_faults": "every planted fault is caught, or named with its reason", "speed": "the tester's speed test passes", "chance": "on shuffled input the judge sits at its chance line (when the tool has one)", "real_days": "the verdict on real days passes in both halves; a FAIL stays a FAIL"}. Judge: tests.

## How to change
A change is a new edition through the test lab's keeper and release_testlab.py; never edit an installed edition.

## Owner
the owner (asked 7 Dec 2026). Built by builder5, tested by tester4,
kept by the TESTLAB seat.
