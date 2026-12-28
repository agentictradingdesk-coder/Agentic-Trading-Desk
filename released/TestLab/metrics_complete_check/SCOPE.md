# SCOPE: metrics_complete_check

## Job
For each coin and day asked (--root, --coins, --days), it checks, from names, index keys and counts only, that every list_id of ${HOME_DIR}/volat_lab/SEATS/TESTLAB/data_index/FULL_BUILD_LIST_V1.parquet (1,312 per coin-day: 1,235 table lines plus 77 model input / form / word items) has a value or an EMPTY with a reason in each of the day's 1,440 minutes (guard day edges (d0, d0+86400], minute-end UTC), and writes COMPLETE_<coin>_<first>_<last>.parquet with one row per (coin, day, list_id): state PRESENT / PARTIAL / MISSING / EMPTY_NO_REASON and minutes_present, exiting 0 when every row is PRESENT, 1 when any row is not, and 2 with no table for refused input (unknown coin, bad day range, missing root, unreadable list file).

## Not its job
- Computing any metric, or judging whether a value is right (that is the builder's line-for-line proof).
- Rebuilding or changing the full build list: it is read once, as a file, never recomputed.
- Writing into the words store, lab_days or any other store; its only output is the COMPLETE parquet.
- Reading the values themselves beyond what is needed to tell value / EMPTY with reason / EMPTY without reason.
- Fixing or filling a missing day; a failing day is reported, the caller decides not to use it.
- Choosing coins or days itself: they are arguments; it never picks months.
- Writing a text document as output (parquet out only; the printed lines on screen are a summary).

## Who calls it
- Every build that writes the words and metrics (words_parts, the daily build, live) runs it after writing; a day with exit 1 is not used.
- Baker runs it nightly over yesterday for all coins.
- The lab owner (TESTLAB) and any member that reads the words, to confirm a coin and range of days is complete before use.
