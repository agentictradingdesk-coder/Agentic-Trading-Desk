# SCOPE: hl_book_merge
Written by the builder, 2026-12-23, from testlab/tools/hl_book_merge/ASK.md (Baker's request, repair item 1, and the lab owner's design)
and lab owner ruling 1 (testlab/rulings/hl_book_merge_1.md).

Details taken into this scope:
- The 16 days: 20251016 to 20251022 and 20251117 to 20251125, given by the caller in days; no day, coin or path has a default.
- A known minute: spread_bp is a finite number and book_age_s is a finite number from 0 to 60 s (MAX_AGE 60.0, p06_dim7_book.py).
- Minute rule, at each t of the day files (t = minute end, unix s, matched by equal value): the stored row stays when it knows the minute;
  else the day file's whole row is taken when the day file knows it; else the stored row stays. A row never mixes two sources.
- Ruling 1: the 13 Dec counts are per coin. Example 2 stands: receipt row BTC 20251016 has rows 1440, known_before 601, known_day_file 1440,
  rows_from_day_file 839, rows_equal_stored 601, known_after 1440, verdict OK; the one minute both know with another spread keeps the stored row.
  If the real count is not 601, that is a fact for the tester's report, not a fault of the tool.
- HYPE: the same rule on the 22 book columns of each line of a pinned HLMIN_HYPE_<D>.tsv that meets a t of the day files; the other columns and
  the first line stay as written; values from a day file are written with %.6g; every other pinned file is copied byte for byte.
- Refused before anything is written: out exists; a stored or minute pilot file not equal to its pin; a day file missing; a day file whose
  columns or types differ from the stored file; a day file's t not 1440 steps of 60 s.

## Job
Write, into a new out folder, new HLBOOK_<COIN>.parquet files (380,160 rows, the stored 23 columns and types) and new HLMIN_<COIN>_<D>.tsv minute pilot files in which the minutes of the given days that the stored book does not know are filled whole from the LAYERS day files by the minute rule, with PINS.json, HLMIN/HLMIN_INPUTS.tsv and the check receipt MERGE_RECEIPT.parquet.

## Not its job
- It never writes to the stored HLBOOK_<COIN>.parquet files, their pin file HLBOOK_INPUTS_V1.json, the folder words_days/HLBOOK, the HYPE
  minute pilot files or their pin file HLMIN_INPUTS_V7.tsv: it only reads them, and never writes into an existing folder.
- It never derives, rounds or averages a book value, never works out a book age again, never mixes columns of two sources in one row, and never
  changes a row outside the given days.
- It does not rebuild P06, P07 or P09 and changes no settings of the words build; that comes after, with its own command.
- It gives no verdict on the repair: Baker closes item 1 from the receipt.
- It writes no text report as its output: the receipt is parquet (the HYPE files stay text only because their reader HLMinInput takes that form).

## Who calls it
The tester runs it once on the real files (coins BTC,ETH,SOL,ZEC, hlmin-coins HYPE, the 16 days, out ${DATA_DRIVE}/words_days/HLBOOK_MERGED_20261223).
Baker reads MERGE_RECEIPT.parquet and decides whether repair item 1 may close; the words build then points P06 at the new folder and rebuilds
P06, P07 and P09 for the five coins.
