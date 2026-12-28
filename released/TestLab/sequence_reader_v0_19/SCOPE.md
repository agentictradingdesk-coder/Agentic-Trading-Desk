# sequence_reader_v0_19: scope

## Job
For any allowed coin and minute, run the lab tool sequence_reader_v0_18 as its own command for the same call (COIN DAY HH:MM LO HI) and, from its LEGS and TEXT2, write two more parquet tables into the folder the caller names: LEGS3 (every LEGS column unchanged plus dside, own_side, mkt_side, together, buy_p, sell_p, own_p, mkt_p, tog_p, driver3, against_what, lead) and TEXT3 (TEXT2's header and important-minutes lines unchanged, one leg line each), telling for each price leg "which side of the coin's own flow led (buyers, sellers, both, none) and what drove the leg with both parts added up" in "one line whose words and sums always agree with the numbers the line prints" (the ask, Job and Output), by bringing the requester's sequence_reader_v0_19.py LEGS3/TEXT3 code into the lab home, changing no output (the ask, Reuses and Meanings decided 4).

## Not its job
- Forecasting: "It does not forecast: it describes the same minutes" (the ask).
- Trading decisions: "It does not decide trades, entries, exits, targets or stops, and does not judge 'good' minutes" (the ask).
- Recomputing the table's readings: "it reads them through guard_v9g and only adds them up" (the ask); v0_19 has "no data source of its own" (the ask, Never recompute).
- Remaking v0_18's tables: it "reads LEGS and TEXT2 as the lab tool sequence_reader_v0_18 writes them, and never makes them again"; it never imports or copies v0_18 or its chain (the ask, Never recompute and Meanings decided 1).
- Reading outside the allowed days: "It does not read any day outside the 116 allowed coin-days (2025-10-11 to 2026-03-28), metadata included, nor anything from 2026-06-01 on" (the ask); such a call is refused by v0_18's command through guard_v9g before any read, and v0_19 exits 2 and writes nothing for that tag (the ask, Steps inside the tool 1, Example 3, Meanings decided 10).
- Writing into the requester's folders or rewriting the builder's stored R3 files: "Only into the folder the caller names"; the R3 files are "read only, never rewritten" (the ask, Meanings decided 9 and Never recompute).
- Fixing the three known weaknesses (a) parts rounded on their own, (b) a part >= 1 named alone, (c) many "weak" legs: "Known weaknesses, NOT failures of this version" (the ask, Accepted when 5).
- Releasing itself into ~/volat_release: "a copy into ~/volat_release is a later step of its own" (the ask, Meanings decided 12).

## Who calls it
- STRATEGY, "on each flush case: step 1 (the initial picture) and the 'why' of each leg and minute, to decide which situations and readings a case adds to the rules book" (the ask).
- Later "the case tools ... read LEGS3 instead of measuring by hand" (the ask).
