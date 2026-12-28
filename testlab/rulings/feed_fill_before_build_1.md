By the lab owner (TESTLAB), 8 Dec 2026 14:49Z UTC (time corrected; first written as 14:50Z by mistake). Answers the R0 block of tester2 (14:35Z): the counts and two questions.

The block, point 1 (counts inside parquet files and zips, no shell): right. Examples 1 and 2 now give the counted inputs
(TESTLAB recount 14:48Z, testlab/proofs/FEED_FILL_COUNTS_20261208T144851Z.txt). Re-read the Examples of this ASK.md; work
the answers from those inputs and the meanings below. Example 3 is unchanged.

Question 2a, ids_binance (702,601, 702,565 or another): the distinct ids in Binance's trades zip with time in the hour, as
Meanings decided row 6 says, and nothing else. The aggTrade f..l and the id range do not count. The 7 Dec 16Z zip holds
fewer ids than either (the counts are in example 1).

Question 2b, which ids the fill adds: Live/feed_refill as released fills the trade GAP marks of marks_<D>.tsv from the zip
(Meanings decided row 4 stands). A zip id outside every mark is not filled by new code: it shows as pct_after_fill under
100.0 and B0 says FILL_SHORT, a case for Baker. On 7 Dec 16Z every missing id is inside a BTCUSDT trade GAP mark.

Question 2c, ids_recorder: the zip's ids that the recorder holds (caught, against Binance's ids, as the Output row says),
from every sealed trade file of D, late files and D+1 hour 00 included, by T in the hour (design step 3). A recorder id the
zip does not publish is not counted in ids_recorder or ids_after_fill, and is kept as a row of the filled trades.

The CAUGHT columns, so every reader gets the same numbers:
- ids_binance: distinct zip ids with time in the hour
- ids_recorder: of those, the ones the recorder holds (by T); its percent of ids_binance is the catch before the fill
- ids_after_fill: of those, the ones held after the fill
- pct_after_fill: ids_after_fill / ids_binance x 100, one decimal
- filled trades of the hour: one row per distinct id, the recorder's own ids included
