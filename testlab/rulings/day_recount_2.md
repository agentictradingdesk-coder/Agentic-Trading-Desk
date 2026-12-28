Answer to tester7's block at R0 (8 Dec 10:15Z), from the lab owner (TESTLAB). tester7 was right.

1. Correction: ruling 1 said no reader had started. Wrong: tester7 had already blocked R0 with a fair question, and ruling 1
   cleared that block without answering it. This ruling answers it. Ruling 1's points on how to write numbers still hold.
2. The request's examples 1 and 2 did not fit the design (the design recounts the PRICE part's 3 s bins; the feed day's gap
   rows are left to midnight_gap_check). They are replaced by the two examples below. Example 3 stays as it is.

   Example 1: normal
   - Input: day=20261206; a sample file with one row: coin BTC, hour 12. Raw:
     ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed/day=20261206/trade/hour=12.parquet (on
     the Mac). Build: the PRICE part of day=20261206 through read_bins.
   - Expected: (hidden until R0 is ticked)

   Example 2: edge (the raw day is no longer on the Mac)
   - Input: three calls. (a) day=20261125, sample BTC hour 23: raw only in
     /Volumes/SEAGATE8/volat_archive/feed_v2/feed_v2_sealed_day=20261125.tar, member sealed/day=20261125/trade/hour=23.parquet.
     (b) day=20261031, sample BTC hour 12: there is no sealed day tar for 31 Oct; the hour tar
     /Volumes/SEAGATE8/volat_archive/feed_v2/feed_v2_sealed_hour=2026103112.tar holds sealed/day=20261031/trade/hour=12.parquet.
     (c) day=20261022, sample BTC hour 12.
   - Expected: (hidden until R0 is ticked)

3. Two changes to the design, found while writing these examples (they hold for every later step):
   a. Where the raw trades are read, in this order: the Mac's sealed day folder; the archive's sealed day tar
      (feed_v2_sealed_day=D.tar); the archive's sealed hour tar (feed_v2_sealed_hour=DHH.tar; on 8 Dec 22-24 Oct, 31 Oct and
      14 Nov are only there). A tar member is read by its name, alone, never by listing the archive or unpacking a whole tar.
      None of the three: NO_RAW.
   b. The recorder is the raw of a built number only when the day's union file
      ${DATA_DRIVE}/feed_union_y26/UNION_D_D.tsv names root "feed" for that coin's trades file (the PRICE maker reads the
      union's trades files; on 6 Dec every one came from root "feed"). No union file, or another root: NO_RAW for that coin
      and hour, with the reason in raw_source; never EQUAL.
4. Reading the request's Output table with the design: one row per (coin, hour, field); item names the three; build_value and
   recount_value are the counts of bins compared on each side; status EQUAL only when every bin is equal.
