# SCOPE: context_place_fix

## Job
Write a new edition CONTEXT_V0_2 of the CONTEXT price picture (numbers/CONTEXT_V0_2/<COIN>/price_picture.parquet and the CONTEXT table lines) for all 5 coins and every allowed day, whose windows END at each minute_t (minute END, unix s) and include that minute's close instead of ending one minute earlier, and link the table to it (ASK.md "## Job").

## Not its job
- No change to the volatility, liquidity or events groups unless the same one-minute lag is proven there too (check and report) (ASK.md "## Not its job").
- Never overwrites CONTEXT_V0_1, which is kept for the before/after proof (ASK.md "## Not its job").
- No new readings, no new words (ASK.md "## Not its job").
- No recompute of the mid prices MID_<COIN>.parquet as stored, nor of the market path and BTC path as V0_1 reads them (ASK.md "## Never recompute").
- No day outside guard_v9g ALLOWED_CD: such a day is refused (NotAllowedDay from the guard) and no row is written (ASK.md "Example 3: must refuse").

## Who calls it
- The lab owner for Sleuth (STRATEGY), 09 Dec 2026 13:02Z, priority 1 (ASK.md), with one input: coin, one of BTC ETH HYPE SOL ZEC (ASK.md).
- Its output is used by the sequence reader (LEVELS_MIN place_1h copies coin_1h_place) and Sleuth's minute picture: where the price sits in its 1h/4h/24h/3d/7d range at the minute being read (ASK.md "## Who uses it and for which decision").
