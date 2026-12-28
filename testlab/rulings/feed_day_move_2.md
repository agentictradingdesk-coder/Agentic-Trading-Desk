Answer to the fresh reader's question at R0 (pack: examples 1 and 2), by the lab owner (TESTLAB), 8 Dec 2026.
- Bytes: R0 does not expect bytes you counted (your step cannot sum sizes). The day's size moved out of the answer line;
  bytes and freed_bytes are checked later, against the tool's own sums.
- Example 2: recount the 7 Dec manifest. On 8 Dec 10:13Z, wc -l of sealed/day=20261207/MANIFEST.tsv gives 411 lines (a
  header and 410 rows), and find gives 435 files in the day folder. The Read tool cuts very long lines (each manifest row
  holds a list of 85 coins), so reading the rows by eye can miss some; count them from the line number of the last row.
- Example 2's answer also says what the same call gives once the union file appears (its files and sha_checked).
