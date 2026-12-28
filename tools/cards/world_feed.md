# Card: world_feed.py

- level: B

## Purpose
The living made-up market of book chapter 63: 13 weeks hour by hour, the market read from 50 coins and 5 of them
traded, with planted events whose answers the owner keeps (late hours, an outage, quiet weeks, an exchange off its peg,
a crash, stale values, missing rows, a regime change). It serves one decision: whether the lab ran on its own and caught
what the world planted. A fault lets the test pass on a world that did not hold what its key says (a false pass), lets a
later hour reach the feed before its time (the future in), or puts the answers where the crew can read them. Proposed
level B (a world maker, like make_world.py; the paper ledger's check and the limits' recheck stand behind it); the owner
sets the level.

## Requirements
- R1: The tool shall take the traded coins and the market's coins from the lab's limits (tools/limits.py load: [coins] allowed and market), and refuse a limits file without both, a market list that repeats a coin, or one that leaves out a traded coin.
- R2: The tool shall make the same world from the same seed, byte for byte, and write the world, its key and its release cursor only to the owner's folder given.
- R3: The tool shall plant every event of EVENTS in the hours its key names, and only there: late hours released after the paper step, the outage's hours with no first-exchange row, the off-peg coin printed under its value with its low, the stale hours repeating the last price and its time, the missing coin with no row in any table, the crash's falls, the quiet and regime hours' moves; and the planted kind's rise after a drop only before the regime change.
- R4: The tool shall put an hour into the feed only through tools/paper.py's publish(), never before its release time, each hour once, in the order of release times; the history only into an empty feed, admitted once.
- R5: The tool's key shall list every sharp drop of a traded coin as the first exchange printed it, worked out from the released rows exactly as tools/paper.py finds drops (the move from exactly the hour before).
- R6: Given another made-up market's tables and its planted kind (--market with --kind, added 5 Dec 2026 with the owner's yes), the tool shall have the traded coins play that market's own hours (its price, low and readings, in its decimals) until the regime's day, events applied on top and each crash hour planting that kind; refuse --market without --kind, and a market missing a month the run needs; and name that kind in the key. Without the option the world is byte for byte as before.

## Design
- inputs: OPS/LIMITS.toml ([coins] allowed and market, through tools/limits.py load); the seed, the start, the weeks; optionally another market's prices_ and readings_ month tables and its kind (R6)
- outputs: OWNER/world/KEY.json, HISTORY_TABLE.csv, RELEASES.jsonl, CURSOR; in the feed, through paper.publish/admit: prices_, venueb_, readings_, market_MONTH.csv and paper's manifest
- reads: the lab's limits; the owner's folder (its own world)
- writes: the owner's folder; the feed folder, only through paper.publish and paper.admit
- clock: every row is stamped with the hour that ends at its time and released at its release_at (2 or 40 minutes after); release(upto) publishes only rows whose release_at is at or before upto
- reuses: tools/make_world.py (SIGMA, START, MARKET_P), tools/measures.py (MARKET_FACTS, in_kind, kind_text, hour_before), tools/paper.py (publish, admit), tools/limits.py (load)

## Hazards
- H1: publish an hour | too early or too late | an hour in the feed before its release time lets the paper step decide on the future | guard: R4
- H2: write the key | done when it should not be | the answers where the crew can read them | guard: R2
- H3: plant an event | not done when it should | the key names an event the world does not hold: a rule passes or fails on nothing | guard: R3, R5
- H4: choose the coins | done when it should not be | a world on coins the owner did not list, or trading one he did not allow | guard: R1

## Review
