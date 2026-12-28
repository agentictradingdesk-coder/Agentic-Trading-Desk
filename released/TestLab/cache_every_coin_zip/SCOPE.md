# SCOPE: cache_every_coin_zip

## Job
For one UTC day D, check that every coin of the sealed feed day D has its Binance trades zip <SYM>-trades-<YYYY-MM-DD>.zip in CACHE_TRADES, checked against Binance's .CHECKSUM, fetch the missing ones, and say per coin ok / fetched / not_published / error in OUT/CACHE_CHECK_<D>.parquet, with exit 0 complete, 3 try later, 2 refused, 1 error (ask: "## Job"; "## Output"; "Meanings decided: Exit codes").

## Not its job
- No refill, no build, no fill (ask: "No refill, no build, no fill.").
- Never overwrites or deletes a zip already in the cache (ask: "Never overwrites or deletes a zip already in the cache.").
- Never judges a day before its last hour is sealed, SEALED_<D>23.ok (ask: "Never judges a day before its last hour is sealed (SEALED_<D>23.ok)."). On such a day it prints "CACHE WAIT <D> <n>" with n = the coins in the day's sealed hours so far, exits 3, writes nothing and makes no network call (ask: "Lab owner ruling 1", Decision).
- It does not choose the coin list from the cache: the list is the symbols of the sealed day only, and a day with no sealed folder is refused (ask: "Meanings decided: Coin list ... the sealed day"; Example 3).
- It does not compute its own checksum rule: the checksum is Binance's .CHECKSUM, read by the released fetch (ask: "## Never recompute").
- It writes no text document as output: one parquet per day, once, plus one stdout line (ask: "## Speed budget": "parquet, no text").

## Who calls it
Baker, in its morning step after feed_refill and before feed_fill_before_build: exit 0 means the day's zips are complete and the fill may run, and exit 3 means try later, the same as feed_refill rc 3 (ask: "## Who uses it and for which decision").
