# SCOPE: hl_download (Daily_Build V1.0)

**Answers:** does the archive hold day D's Hyperliquid node files (and D+1's so far), complete, byte for byte Hyperliquid's own?

**In scope:** one day D a run (D and D+1 synced in turn); the owner's HL gate; the day's manifest; one line per day; a run folder.

**Not in scope:** reading or parsing the files (QUANT's hl_live_day_tool does); deciding when to run (the nightly's HL step, after D is
BUILT); keys or AWS accounts (the owner's setup); STRATEGY's backfill of the past (the sync waits for its END line).

**Success:** from the install, the sync of a day whose files are there downloads nothing and writes the same manifest bytes as the
archive's; the units pass with no network; ISOLATION OK.
