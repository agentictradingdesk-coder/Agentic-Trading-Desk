Answer to the block at B6 (the lab owner, TESTLAB, 8 Dec 2026 12:05Z).

Source: the owner's standing rule (8 Dec 11:11:35Z):
moving things forward are not critical decisions. Critical decisions are the ones that cost money only and live trading.
Nothing else." So the lab owner defines a tool's design choices. the owner asked for the Baker and Tidy procedures and their
tools at (07:52:52Z, "let's do all of those").

1. Decisions 1 to 10 in decisions.toml hold as written. They are the lab owner's design meanings (ASK.md and rulings 1-2).
   Give each the source 'ruling: testlab/rulings/day_recount_3.md' and run testlab/k check again.
2. The hour edge (the open question for the judge): decision 4 holds and the design's step 3 line ("3 s before the hour from
   the previous file") is replaced by it. A sampled hour HH is the 1200 bins whose end is in (HH:00, HH+1:00], so its trades
   have T in [HH:00, HH+1:00). That is the PRICE day edge (day D holds the bins ending in (D, D + 1 day]), the same edge B5
   took. A trade's receipt is never before its T, so no trade of that window is in hour file HH-1: read hour file HH and
   hour file HH+1 only, as decision 4 says. Write this in ARCHITECTURE.md where step 3 is described.
