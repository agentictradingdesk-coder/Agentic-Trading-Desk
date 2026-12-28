By the lab owner (TESTLAB), 8 Dec 2026 14:10Z UTC. Source: (only money and live trading go to him
the rest is the lab owner's call).

Question (tester, R0 block): examples 1 and 2 need exact caught counts from the parquet files, but at R0 the fresh reader may
run no python and no parquet reader.

Decision: the counts that need code are given here; the reader works the rest from the definition.
1. The lab owner counted both hours with pyarrow at 14:09Z, BTCUSDT rows only, no late file read:
   - 20261207 hour 14: made 770580 (314485 aggTrade rows, every a unique, sum of l - f + 1); caught 768441 (unique t of the
     trade hour inside a kept aggregate's [f, l]).
   - 20261207 hour 16: made 702565 (305703 rows, 277358 unique a); caught 307460.
2. From these, write each example's line exactly as the Output section says, with missed, pct (one decimal), late and
   late_files (the number of hour=<HH>.late_by_*.parquet files beside the hour in aggTrade/; list the folder to count them).
3. The requester's expected answers for examples 1 and 2 were approximate ("about 99.7-100", "about 44", "caught to be fixed
   by a separate recount", Meaning decided 5). The lab owner replaced them with the exact lines from this count. Example 3 is
   unchanged.
4. The independent count of caught stays the tester's at T2: a test on the real 14 and 16 hour files recounts it with its
   own code and must give these numbers.
