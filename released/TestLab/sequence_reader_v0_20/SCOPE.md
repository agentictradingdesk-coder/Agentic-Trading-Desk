# sequence_reader_v0_20: scope

## Job
For any allowed coin and minute (COIN DAY HH:MM LO HI, as v0_19 reads it), write the same tables and columns as v0_19 (v0_18's tables plus LEGS3 and TEXT3, with tool name and def hash of v0_20) from "v0_18's code copied with the swaps" plus "the v0_19 wrapper's LEGS3/TEXT3 on top", where LEVELS (TODAY_HIGH/LOW, YDAY_HIGH/LOW) come from numbers/REGFIX_C11_V0_1/COIN.parquet columns C11.S01, C11.S02, C11.S06, C11.S07 with sign +1 for all four, a NaN level is left out as not known, and CONTEXT comes from numbers/CONTEXT_V0_2/COIN/price_picture.parquet, SWINGS and every other source unchanged (the ask, Job and Output).

## Not its job
- Changing the reader's words or rules: "No change to words, sizes, chains or any rule of the reader" (the ask, Not its job).
- Changing or recomputing a number edition: "No change to the number editions"; "REGFIX, CONTEXT_V0_2 and every other number edition: read as stored" (the ask, Not its job and Never recompute).
- Fixing the swings: "SWINGS: unchanged (SWINGS_V0_1). The swings fix is still in its checks; it comes in the next reader edition" (the ask, Job 2).
- Filling a level that is not known: NaN in REGFIX "means the level is not known: it is left out, never filled", and for a search day whose previous day is not allowed there are "no YDAY_HIGH / YDAY_LOW lines at all (not known), never a value from the old REG" (the ask, Job 1 and Example 3; lab owner ruling for Sleuth Q1, Meanings decided).
- Changing v0_18 or v0_19: "v0_18 and v0_19 stay as they are" (the ask, Job).
- Reading days outside guard_v9g ALLOWED_CD: every read goes through the day guard, "open_numbers per allowed coin-day" (the ask, Data it reads and Reuses).

## Who calls it
- Sleuth (STRATEGY), through the lab owner's request: "Sleuth rebuilds the search-day pictures and words from it (45 + 2 minutes) for the strategy cases" (the ask, Who uses it and for which decision).
