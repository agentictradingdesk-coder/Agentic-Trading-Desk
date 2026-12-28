# Scope of row_count_print

## Job
Print, on the screen, the rows per distinct value of one column of one parquet table (the same counts row_count V1_0 writes to counts.parquet), so a seat that cannot read parquet can see them.

## Not its job
- It does not change row_count V1_0's counts.parquet or receipt: the existing command and its outputs stay as they are.
- It counts one column only, no sums, means or shares (the share is read by hand from the printed counts).
- It does not write, change or delete the input table, and writes no file in any live folder.
- It does not judge pass or fail of anything.

## Who calls it
Scribe, in the hourly check of the fast_judge service: counts of rows per coin (--column coin) and per judged state (--column judged) on one hour's MINUTES.parquet. Scribe decides from them whether a coin has missing minutes or most rows are not judged, and then writes an incident or not.
