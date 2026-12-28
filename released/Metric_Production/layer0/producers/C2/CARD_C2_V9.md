# C2 relative_return: the card (edition 9)

**Edition 9 (CLK for the JUDGE, 7 Oct 2026; C1's speed edition prod_C1_v5 would be refused by edition 8's list of C1's editions)** = edition 8 (registers/CARD_C2_V8.md d73ac9963d36352f) with only the producer edition: code/prod_C2_v7.py 416a7ceb83d2d1fd (= prod_C2_v6.py 3c627b044115e4aa with ONE change: the editions of C1 whose parts are read are the ones named and every edition of C1 with a row in registers/PRODUCER_EDITIONS.tsv (class _Editions); nothing else). It is its own driver, as edition 8 (style parts; argv digest=prod_C2_v7). No rule, case, setting or value changes: the rows written are edition 8's, byte for byte.


**Edition 8 of the card (LYD for the JUDGE, 6 Oct 2026, board gL; FOR LYD 22:20:39Z): card edition 7 (registers/CARD_C2_V7.md 883e08f4ec85903a) with ONE proof added in part 5, the one the JUDGE asked before the seed for the wrapper's only line that is not an import (rule 16a also takes prod_C1_v4.py): job 8667. No code changed: the producer is still code/prod_C2_v6.py 3c627b044115e4aa.**

**Edition 7 of the card (LYD for the JUDGE, 6 Oct 2026, board gL; FOR LYD 21:42:06Z, FOR ALL 21:41:50Z and 21:53:22Z): AN IMPORT-ONLY EDITION, no computation changed; one line added to the list of C1 editions rule 16a accepts.** The producer code/prod_C2_v6.py (3c627b044115e4aa) is the in-force code/prod_C2_v4.py (18e2fee1567bcc6a, card edition 6) with only its imports changed: it wraps the core code/prod_C2_v5.py (63cd8350ba5cef9c), which is code/prod_C2_v3.py (da1607c49d784855) with ONE line changed, 'import prod_C1_v2 as C1' becomes 'C1 = EL.load("C1")' through code/edition_loader_v1.py (175ef84d1e97c41a), so C1 is the edition in force (prod_C1_v4.py), never prod_C1_v2.py. ONE line more in the wrapper: rule 16a's list of C1 editions (EDITIONS_C1) also takes prod_C1_v4.py, the C1 edition in force (PRODUCER_EDITIONS row 10), whose rows of the names C2 reads (S10, S12, S13, S15, S18 and their .quotes_off) are edition 3's at every minute end (CARD_C1_V10 rule 18; step 60 s in SETTINGS_C1_V3.tsv); without it the rebuild's C1 part, written by prod_C1_v4, would be refused. The finals' C1 parts are prod_C1_v3's, so the proof below reads edition 3 parts. Why: DB2's import guard (day_build_v36 and v37) stops a member that imports another producer's file that is not its newest row (work_DB2/v36/t1/guard_pairs_1.txt). Proof, THE FAST PATH for an import-only edition (part 5): on 20 and 21 Jul the new wrapper's rows digest equals the in-force edition's on the same inputs, the digest the final's manifest recorded, and itself run again (T5). Every other line of this card is card edition 6's.

**Edition 6 of this card (DB2 for the JUDGE, 5 Oct 2026, board 4g, the owner's optimisation).** The producer code/prod_C2_v4.py (18e2fee1567bcc6a) is edition 3 (code/prod_C2_v3.py da1607c49d784855) IMPORTED UNCHANGED (day(), at(), stamp_rows() and every rule line) with ONE change: where C1's rows come from (rule 16). Edition 3's driver (work_DB2/drivers_v1/drive_l0b_C2_v3_day.py d9f4d536d9e14bb4) computed C1 inside the C2 job (C1.day(D, workers=8): 250 s of C1 and 14 to 20 GB) before 48 s of C2's own compute. Edition 4 reads C1's built part of D. Its rows are the same: part 5. Every other line of this card is edition 5's (CARD_C2_V5.md).


Producer C2: 10 metrics in 10 settings. Built on C1 price_return (CARD_C1_V5.md, prod_C1_v2.py; editions 1 to 3: CARD_C1_V2.md, prod_C1_v1.py, the same rules): it reads no stream itself. Status: built and tested (steps 2 and 3, 5 Oct 2026; the results at the end of part 5). Edition 4 (5 Oct 2026, the P1A lane for the JUDGE) = edition 3 with the owner's ruling 5 of 5 Oct 2026 (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100; DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, row 61, K): EF.ef_ll_catchup is kept with the recommended definition, BTC's 60 s return less the coin's at the fire second (S01, as O1 A applied it; what was done used 900 s, old code and no source); no rule, setting, case or answer changes; the producer edition prod_C2_v3.py runs on C1's edition 2 (prod_C1_v2.py) and the tests ran again (part 5). Edition 3 = edition 2 with the results; no rule and no case changed. Edition 2 (5 Oct 2026) = edition 1 with rule 11 said exactly for a market value with no coin at all (not stale: nothing went quiet) and case E21; found while building C5, whose card has the same rule. Written 5 Oct 2026 by the Q2 lane for the JUDGE. PAPER F258. Edition 5 (5 Oct 2026, the P1A lane for the JUDGE) = edition 4 with its results (part 5); no rule, setting, case or answer changed.

## 1. Purpose and meaning

**What it is.** A coin's move set against a reference: against BTC (how far the coin is ahead of or behind BTC over the same window) or against the basket (the middle move of the week's roster coins), in percentage points of return, plus the shares of coins that sit near BTC, under BTC, or move the coin's way. Every number is a difference or a count of C1's returns, as C1 gives them.

**What it is used for.** Whose move is it: the coin's own, BTC's, or the whole market's.

**How to read it.**
- A difference in points: S01 1.5 = BTC rose 1.5 points more than the coin over 60 s (the coin has that much to catch up); S04 -2 = the coin fell 2 points more than the basket over 15 min; S08 0.4 = the typical coin beat BTC by 0.4 points over the hour.
- A share from 0 to 1: S09 0.9 = 9 of 10 coins sat within 0.5 points of BTC's hour (BTC led them); S10 0.8 = 8 of 10 coins did worse than BTC; S06 0.75 = 3 of 4 other coins moved the coin's way.
- 0 = no gap (a difference) or no coin (a share). Empty = an input C1 value was empty, or no coin had one; the reason says why. Never read empty as 0.
- A coin that did not move (its return exactly 0) has no direction: S06 and S07 are empty NO_DIRECTION, not 0.
- At a fire, the minute-end settings show the last full minute (up to 60 s old); S01 shows the window ending at the fire.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)











**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.** Every input is a C1 value (a return of the mid of the top of book, rounded to 6 decimals by C1's rule 8). Points: percentage points of return. Share: 0 to 1, rounded to 6 decimals.

| Setting | Scope | Window | Read at | Reference | Value | Input (C1) | Metrics |
|---|---|---|---|---|---|---|---|
| S01 | coin | 60 s | fire second | BTC | BTC's return less the coin's (points) | S15 (BTC), S10 at e (the coin) | EF.ef_ll_catchup (O1, ruled K) |
| S02 | market | 15 min | minute end | basket | the median of the roster coins' returns (points) | S12 | F.basket_ret15_pct |
| S03 | market | 60 min | minute end | basket | the same over 60 min | S13 | F.basket_ret60_pct |
| S04 | coin | 15 min | minute end | basket | the coin's return less the basket's (points) | S12, S02 | F.resid15_pct |
| S05 | coin | 60 min | minute end | basket | the same over 60 min | S13, S03 | F.resid60_pct |
| S06 | coin | 15 min | minute end | basket | the share of the other roster coins moving the coin's way | S12 | F.same_dir_share15 |
| S07 | coin | 60 min | minute end | basket | the same over 60 min | S13 | F.same_dir_share60 |
| S08 | market | 1 h | minute end | BTC | the median over the roster coins but BTC of (coin less BTC) (points) | S13, S18 | alt_excess_1h |
| S09 | market | 1 h | minute end | BTC | the share of the roster coins but BTC within 0.5 points of BTC (under 0.5 apart) | S13, S18 | share_near_btc |
| S10 | market | 1 h | minute end | BTC | the share of the roster coins but BTC under BTC | S13, S18 | share_under_btc |

**The scale (measured from raw).** Filled by the test run (T6): no measured number is written in step 1.

**Limits (measured).** Filled by the test run (T6). Known from C1: on 28 Jul the book_ticker stream has 35 outages, 5,908 s in all; C1's values inside them are empty BOOK_HOLE, and so are C2's that need them.

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | From | Points |
|---|---|---|
| C1 S10, S12, S13 of every roster coin; S15 and S18 of BTC; each with its .quotes_off | C1's day(D) rows (the 1,440 minute ends), handed in as an argument; C1 is run only when none is handed in | the minute ends of D |
| the same at a moment e | C1's rows at the last full minute and at e, for every roster coin (C1's own rows at the two points) | m and e |
| roster | through C1 (its rule 11): the coins C1 gives rows for | the week of D |

**Outputs**, per setting: for each roster coin (scope coin) or the market: a value at each of the 1,440 minute ends of D, and at any moment the caller names, or empty with its reason. A row is (coin or MARKET; as_of; value or None; known_at; stale; empty_reason; flags). The 8 stamps:

| Stamp | Content |
|---|---|
| producer | C2, C1 and their readers and the stamper, each with sha16 |
| source | every file C1 read, each with sha16 |
| as_of | e |
| known_at | the latest known_at of the C1 values used; empty: e |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 30 s (C1's) |
| stale | true when the value is empty because a C1 input it needs is empty BOOK_HOLE (a market value: when every coin left out is BOOK_HOLE) |
| empty_reason | none, or the reason |

- Beside, switched off: <setting>.quotes_off (the same rules on C1's quotes values); at a fire, <setting>.fire_second_off for a minute-end setting (its inputs at e); for the market, <setting>.strict_off (empty unless every coin it needs has a value) and <setting>.coverage (the coins counted).
- Empty reasons: NO_ROSTER, NO_FILE, BOOK_HOLE, ALL_COINS_EMPTY, NO_DIRECTION.
- Flags: none (C1 writes none, and no rule of C2 adds one).

C1's reasons pass through with C1's meaning. NO_DIRECTION is new: neither A1 nor C1 has a name for a coin whose return is exactly 0 when a share asks for its direction.

## 3. Where the information comes from, and how it is processed

**Source.** C1 price_return (CARD_C1_V2.md): the return of the mid of the top of book (book_ticker, quotes beside) over a window ending at e, per roster coin and for BTC, rounded to 6 decimals, or empty with NO_ROSTER, NO_FILE or BOOK_HOLE. C2 reads C1's rows as C1 gives them, handed in as an argument (STEP2_BUILD_SKILL_V2), and no stream.

**Processing.** Each line is a requirement; its ruling is in brackets.
1. Inputs: C1's values at the same point (the minute end, or e at a fire), as C1 gives them: S10, S12, S13 of each roster coin, S15 and S18 of BTC [STEP2_BUILD_SKILL_V2: a producer built on another takes its rows].
2. S01: BTC's 60 s return (C1 S15) less the coin's 60 s return over the window ending at the same point (C1 S10 at that point), exact. Plus = BTC ahead of the coin (O1).
3. The basket (S02, S03): the median of the C1 values (S12, S13) of the roster coins with a value, BTC counted like any roster coin: the middle one of the sorted values, with an even count the mean of the two middle ones; the coverage beside (C1 rule 9, O2).
4. The residual (S04, S05): the coin's C1 value less the basket's (S02, S03) at the same point, exact.
5. The same-direction share (S06, S07): over the other roster coins with a value (the coin itself out), the share whose C1 value has the coin's sign: both above 0 or both below 0; a coin at 0 is never the coin's way. The coin's own value exactly 0: empty NO_DIRECTION, not stale (O4).
6. The BTC reference (S08 to S10): BTC's 1 h return (C1 S18) against the 1 h returns (C1 S13) of the roster coins but BTC that have a value (BTC is the reference, never one of the coins) (O3).
7. S08: the median of (coin less BTC) over those coins; with an even count the mean of the two middle ones.
8. S09: the share of those coins whose distance to BTC (the size of coin less BTC) is under 0.5 points; exactly 0.5 is not near [share_near_btc's own words: "beats BTC by less than 0.5 points"; its floor's: "within 0.5 points"] (O5).
9. S10: the share of those coins whose return is under BTC's; equal is not under.
10. Rounding: once, at the end, to 6 decimals, a tie away from 0; a value that rounds to 0 is 0, never -0 [C1 rule 8]. A difference of two C1 values is exact at 6 decimals and needs none.
11. Empty: a coin value is empty when an input it needs is empty, with that input's reason, the coin's input first, then BTC's (S01) or the basket's (S04, S05). A market value (S02, S03, S08 to S10) leaves out the coins with no value; when none is left: their common reason, else ALL_COINS_EMPTY; S08 to S10 are empty with BTC's reason when BTC's S18 is empty. A share with no other coin (S06, S07): their common reason, else ALL_COINS_EMPTY. Stale exactly when the reason is BOOK_HOLE (a market value: some coin was left out and every one left out is BOOK_HOLE). Without a roster, every setting is empty NO_ROSTER, not stale [C1 rules 9, 11].
12. known_at: the latest known_at of the C1 values the value uses (every coin counted, BTC); empty: e.
13. At a fire: a minute-end setting gives the last full minute, with <setting>.fire_second_off beside (the same rules on C1's values at e); S01's window ends at the fire [C1 rule 12].
14. Beside, switched off: <setting>.quotes_off (the same rules on C1's .quotes_off values); the market's .strict_off (empty unless every coin it needs has a value: their common reason, else ALL_COINS_EMPTY) and .coverage.
15. A changed file stops C1, and so C2: nothing is written [C1 rule 15].
16. C1's rows from its built part (producer edition 4, board 4g): (a) a part is used only when its banner names producer C1 and prod_C1_v1.py, prod_C1_v2.py or prod_C1_v3.py (the names C2 reads keep C1 edition 1's rules in every one) and the sha256 of its whole text equals the text_sha16 of the manifest part beside it, else REFUSED; (b) the rows of S10, S12, S13, S15, S18 and each one's .quotes_off restored exactly (value Decimal, as C1 rounds once; as_of and known_at int; stale True for 1; the empty reason or None; the flags string); (c) no part of D: C1 computed as edition 3's driver did; (d) the manifest names the part read; the rows do not depend on it [the owner 5 Oct 19:0xZ; the JUDGE DB2_V4 ruling 3 and 19:59:58Z].

**OPEN choices** (the recommended one first, applied; for the JUDGE).
- O1 EF.ef_ll_catchup (the record has no words for it, only its name and an engine reading at the fire). RULED by the owner, 5 Oct 2026 (ruling 5, DEFINITIONS_OWED_20261005 row 61): K, kept with the recommended definition, BTC's 60 s return less the coin's at the fire second (S01). Before the ruling: A (applied): BTC's 60 s return less the coin's at the fire second, the catch-up the coin has left if it follows BTC (60 s as C1's EF.ef_btc_lead60). B: the coin's less BTC's.
- O2 The basket. A (applied): the median over every roster coin, the coin and BTC in (C1's market rule). B: the mean, or the coin itself left out.
- O3 BTC in the alt measures. A (applied): out, BTC is the reference. B: in, as one coin at 0 points.
- O4 A coin at 0 in S06, S07. A (applied): empty NO_DIRECTION. B: the share of the other coins also at 0.
- O5 Near BTC. A (applied): under 0.5 points apart, either side. B: at most 0.5; or coin less BTC under 0.5 (below BTC counted near).

## 4. Edge cases

Each case is a small planted input (the book grammar of code/plant_Q2_v1.py; C1's background: a top of mid 100 in every coin's book every 10 s) and its exact answer. Roster BTC and ETH unless said; m 12:00; times in seconds from m; a planted top "102" is bid 101.99, ask 102.01. C1's values follow from C1's card (a top 102 at -5 s gives every C1 window of 10 s or more 2 points). The EDGES file writes answers without trailing zeros.

**The input cases (C2 is built on C1):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N1a | input NO_FILE | BTC's book file of D missing; the case's coin BTC | S04, S06 empty NO_FILE; S02 0 (ETH alone), coverage 1, strict empty NO_FILE; S08 empty NO_FILE (BTC's reason) |
| N1b | input BOOK_HOLE | ETH quiet -45 to +1 s; coin ETH | S04 empty BOOK_HOLE, stale; S08 empty BOOK_HOLE, stale (no alt left) |
| N1c | no roster | no roster file | S01, S02, S04, S08 empty NO_ROSTER, not stale |
| N1d | input ALL_COINS_EMPTY | BTC's book file of D missing, ETH's empty | S02, S03 empty ALL_COINS_EMPTY, not stale |
| N2 | inputs 0 | nothing planted; coin BTC | S01 to S05, S08, S10: 0; S06, S07 empty NO_DIRECTION; S09 1 |
| N3a | the floor 0.5, above | roster BTC, ETH, SOL; ETH +0.499999, SOL +0.5 (1 h) | S09 0.5 (ETH near, SOL not); S10 0; S08 0.5 (0.4999995 rounded, a tie away from 0) |
| N3b | the floor 0.5, below | roster BTC, ETH, SOL; ETH -0.499999, SOL -0.5 | S09 0.5; S10 1; S08 -0.5 |
| N4 | midnight | m 00:00; ETH 101 at -30 s (23:59:30 of D-1); coin ETH | S01 -1; S02 0.5; S04 0.5; S08 1 |
| N5 | read at a fire | a fire at +30 s; ETH 102 at +20 s; coin ETH | S01 -2 (the window ending at the fire); S02 0, at the fire beside 1; S04 0, beside 1; S08 0, beside 2 |
| N6 | too little history | m 00:30; ETH's book file of D-1 missing; ETH 102 at -5 s; coin ETH | S05 empty NO_FILE (C1's 1 h window starts in D-1); S04 1; S03 0 (BTC alone), coverage 1; S08 empty NO_FILE |
| N7 | a coin unseen | roster BTC, ETH, SOL; SOL's book file of D missing; ETH 102 | S02 1, coverage 2, strict empty NO_FILE; S08 2, coverage 1, strict empty NO_FILE; S09 0; S10 0 |
| N8 | an input after e | ETH 102 stamped -1 s, received +5 s; coin ETH | S04, S08, S02: 0 (unchanged) |

**C2's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | BTC's book file of D changed | every setting refused |
| E2 | the catch-up | BTC 101, ETH 100.5 at -5 s; coin ETH | S01 0.5; quotes beside 0 |
| E3 | residual, odd basket | roster BTC, ETH, SOL; 101, 103, 110; coin SOL | S02, S03 3, coverage 3; S04, S05 7 |
| E4 | even basket | BTC 101, ETH 102; coin BTC | S02 1.5; S04 -0.5; S06 1 |
| E5 | same direction | roster BTC, ETH, SOL, XRP; BTC 101, ETH 102, SOL 99, XRP nothing; coin BTC | S06, S07 0.333333 (ETH of the 3 others) |
| E6 | same direction, falling | the same; coin SOL | S06, S07 0 |
| E7 | no direction | the same; coin XRP (return 0) | S06, S07 empty NO_DIRECTION, not stale |
| E8 | shares against BTC | roster BTC, ETH, SOL, XRP, DOGE; BTC 101, ETH 101.45, SOL 100.6, XRP 100.5, DOGE 103 | S08 0.025 (the mean of -0.4 and 0.45), coverage 4; S09 0.5 (ETH, SOL; XRP is exactly 0.5 apart); S10 0.5 (SOL, XRP) |
| E9 | BTC off the roster | roster ETH, SOL; BTC 101, ETH 102 | S08 0 (the mean of 1 and -1); S09 0; S10 0.5; S02 1 |
| E10 | equal to BTC | BTC 101, ETH 101 | S08 0; S09 1; S10 0 (equal is not under) |
| E11 | a tie in the median | roster BTC, ETH, SOL; ETH +0.000001, SOL +0.000002 | S08 0.000002 (0.0000015, away from 0) |
| E12 | a tie in the basket | ETH +0.000001 | S02 0.000001 (0.0000005, away from 0) |
| E14 | quotes beside | book ETH 102, quotes ETH 104 at -5 s; coin ETH | S04 1, quotes beside 2; S02 1, beside 2; S08 2, beside 4 |
| E15 | known_at | BTC and ETH quiet -15 to +1 s; ETH 102 stamped -12 s, received -9.5 s; coin ETH | S02 1, S04 1, S08 2, each known_at -9.5 |
| E16 | BTC missing for the catch-up | BTC's book file of D missing; coin ETH | S01 empty NO_FILE (BTC's), not stale; S08 empty NO_FILE; S02 0, coverage 1 |
| E17 | the coin's reason first | BTC's book file of D missing; ETH quiet -45 to +1 s; coin ETH | S01, S04 empty BOOK_HOLE, stale; S02 empty ALL_COINS_EMPTY, not stale |
| E18 | no other coin | roster ETH only; ETH 102; coin ETH | S06 empty ALL_COINS_EMPTY; S02 2; S08 2 (BTC read whatever the roster, C1 rule 10); S09 0; S10 0 |
| E19 | the others all holes | ETH quiet -45 to +1 s; BTC 101; coin BTC | S06 empty BOOK_HOLE, stale; S08 empty BOOK_HOLE, stale |
| E21 | no coin but BTC | roster BTC only; BTC 101 | S08 empty ALL_COINS_EMPTY, not stale (no alt, none left out); S02 1 |
| E20 | a full day | a whole day | 1,440 rows for a coin and the market |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as files (plant_Q2_v1.py), C1 then C2 run on them (prove_C2_v3.py on prod_C1_v2.py and prod_C2_v3.py; edition 3: prove_C2_v1.py and v2 on prod_C1_v1.py) | every setting the case is about gives its exact answer, stamps and variants |
| T2 Two readings | each case through the independent reading (oracle_C2_v3.py, on oracle_C1_v5's reading of C1; edition 3: oracle_C2_v1.py and v2), with edges_check_v14.py --card | it equals the hand answer |
| T3 Real days | 17 Sep: every setting for 3 coins and the market at every minute end, recomputed apart from C1's day rows by the reading's rules | every value equal, or the difference explained to the row |
| T4 Stamps and empties | every row of a day | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | day() run twice on the same C1 rows | the same hash |
| T6 Levels | from T3 | the scale written into part 1 |

**Results of editions 1 to 3 (5 Oct 2026, the Q2 lane; runner jobs 5024 for edition 1 and 5036 for edition 2; prod_C2_v2.py on prod_C1_v1.py).**
- T2: edges_check_v14.py --producer C2 --tag C2 --card CARD_C2_V2.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES C2: 32 cases, 10 settings: PASS (oracle_C2_v2.py; edition 1, 31 cases, passed with oracle_C2_v1.py).
- T1: T1 C2: 32 cases planted and run through prod_C1_v1 and prod_C2_v2 from EDGES_C2_V2.tsv: PASS (7.9 s, 8 workers); edition 1: 31 cases through prod_C2_v1: PASS. The first try in the workspace refused 2 cases: the planter hard-linked a cached background file that a 'changed' case then changed (plant_Q2_v1), fixed in plant_Q2_v2.
- Breaks, each caught (edition 2): the lower middle for the median 20 failures; 0.5 points apart counted near 3; BTC counted among the alts 24; the coin counted among the others 7; the tie to even 1.
- T3 17 Sep: BTC, ETH, PENGU (S01, S04 to S07) and the market (S02, S03, S08 to S10), the 1,440 minute ends, book and quotes: 57,600 of 57,600 values equal to the independent reading on the same C1 rows (both editions).
- T4: 720,000 rows of 17 Sep stamped, the 8 stamps each; the stamper refused a value beside a reason and a known_at after as_of (2 of 2): PASS.
- T5: C2.day() twice on the same C1 rows: 78c49eeb3ecbee1b both times, both editions (the edition 2 fix changes no real value: the roster has 48 coins).
- day() of 17 Sep: 720,000 rows in 37.7 s in one process on C1's day rows (C1.day() 37.7 s with 8 workers before it).
- T6: not run.

**Results of edition 4 (5 Oct 2026, the P1A lane; runner job 6017; prod_C2_v3.py da1607c49d784855 on prod_C1_v2.py 886a2386d3473095, oracle_C2_v3.py c17b9414c930d5f6 on oracle_C1_v5.py, prove_C2_v3.py 71152ef058ae0864, EDGES_C2_V2.tsv and SETTINGS_C2_V1.tsv unchanged).**
- T2: edges_check_v14.py --producer C2 --tag C2 --card ../registers/CARD_C2_V4.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES C2: 32 cases, 10 settings: PASS (15.1 s).
- T1: 32 cases planted and run through prod_C1_v2 and prod_C2_v3 from EDGES_C2_V2.tsv: PASS (23.2 s, 8 workers).
- Breaks (prove_C2_v3 --break, applied in each worker with its case): 5 of 5 caught: btc_in 24 failures; coin_in 7; median_lower 20; near_at_most 3; round_half_even 1.
- T3 17 Sep: BTC, ETH, PENGU and the market, every setting at the 1,440 minute ends, book and quotes: 57,600 values equal to oracle_C2_v3 on C1's day rows, 0 differ.
- T4: 720,000 rows stamped, the 8 stamps each; the stamper refused 2 of 2 planted faults: PASS.
- T5: C2.day() twice on the same C1 rows: 78c49eeb3ecbee1b both times: the same as prod_C2_v2's T5 on prod_C1_v1 (no value changed); C2.day() 56.2 s (C1.day() before it 97.4 s, 8 workers).
- Built: 20260917 by job 6057, EQUAL to the T5 (file cfa6474c197a0eda); 20260720 by job 6058, NO_T5 (hash 92ca2e5eee6e2030; 748,800 rows, 30 names, 51 coins; file 793637c3c513516f; a second run gave the same text, d5f435997a9529d6). The prod_C2_v2 files are in <D>/_superseded.

**Producer edition 4 results (5 Oct 2026, runner job 6882, test root work_DB2/opt/c2v4_6882).**

| Test | Result |
|---|---|
| T3 rows text (every line after the banner) against the built part | 20 Jul: 34d350d249bb2c29 SAME; 17 Sep: 44b6a2646c07c016 SAME |
| T4 stamps | 20 Jul 748,800 rows, 17 Sep 720,000 rows stamped, 0 faults: PASS |
| T5 same bytes | day() twice: 20 Jul 92ca2e5eee6e2030 twice, 17 Sep 78c49eeb3ecbee1b twice: SAME; that rows digest (edition 3's own T5, h45: the rows only) EQUALS the built parts' T5 on both days (17 Sep: the recorded T5) |
| Breaks of rule 16 (20 Jul) | value read as float: CAUGHT; S18 left out of the names read: CAUGHT; the day before's C1 part given as D's: REFUSED (rule 16a): CAUGHT |
| Measure | 20 Jul: 84.5 s (read 1.4 s, day() 83.1 s), peak 935 MB; 17 Sep: 44.7 s, 902 MB. Edition 3: 15,148 MB member peak, 172 s median wall |
| T1 and T2 | edition 3's day() is imported unchanged: its T1 cases run the same code; T1 again (prove_C2_v3) and T2 (edges_check_v14 --card on this card) by runner job, results in hb/DB2.txt |

**Card edition 7 results: THE FAST PATH for an import-only edition (6 Oct 2026; runner jobs 8651; first run 8623).** Recipe, each run in its own process, workers 1, on the finals' inputs (volat_l0b/<D>/C1.tsv.gz (C2 reads no packs when C1's part is given)): run_day of the in-force edition, of the new wrapper, and of the new wrapper again; the rows digest is the build's T5 (the digest of run_day's rows, the manifest left out, day_build_v35 line 1719).

| Day | recorded t5_hash (parts/C2.manifest.tsv) | in-force | new | new again | rows |
|---|---|---|---|---|---|
| 20 Jul | 92ca2e5eee6e2030 | 92ca2e5eee6e2030 | 92ca2e5eee6e2030 | 92ca2e5eee6e2030 | 748,800 |
| 21 Jul | 3a41e4a5bf275478 | 3a41e4a5bf275478 | 3a41e4a5bf275478 | 3a41e4a5bf275478 | 748,800 |

Modules loaded by the new wrapper: prod_C2_v6, prod_C2_v5 and prod_C1_v4 only (no other C1 module). Measure (job 8623, 20 Jul): 53.9 s, peak 1,018 MB, as the in-force edition.
T1, T2, T3 and T4 are card edition 6's: every rule line is the same code.

**C2 fed by a C1 edition 4 part (job 8667, exit 0, 6 Oct 2026, FOR LYD 22:20:39Z).** code/prod_C2_v6.py on the C1 part of 20 Jul written by prod_C1_v4.py (CLK's test root work_CLK/troot_C1_8413/20260720/C1.tsv.gz be9f92284eca4d3e, job 8413, 51 coins as the final), run twice: rows digest 92ca2e5eee6e2030 both times, EQUAL to the in-force code/prod_C2_v4.py on the final's C1 edition 3 part (92ca2e5eee6e2030, job 8651, = the final's recorded t5_hash); 748,800 rows; 50.5 s, peak 1,967 MB.

INSTALL PASS C2 prod_C2_v6.py 3c627b044115e4aa IMPORT FAST PATH PASS jobs 8651,8667

## Edition 9: its tests (CLK, 7 Oct 2026; job 9119, partsC1_t_v1.py f91a7fe74c8142bf, 20 Jul, workers 1)

- T1 (the edition against the one before): run_day on the final C1 part (20 Jul r7, made by prod_C1_v4): 561,600 rows, 30 names, the same rows as prod_C2_v6's.
- T2 (the reason and a planted break): on C1 v5's part (job 9077's T5 file of 20 Jul) prod_C2_v6 refuses it (PartError), prod_C2_v7 reads it (with a test register holding the row C1 v5's install adds: the editions with a row are what edition 9 reads) and gives the same rows; the planted break (the editions with a row not consulted) refuses it again: caught.
- T3 (the values): no value changes: T5 gives the body of the final part byte for byte.
- T4 (stamps): job 9119 (t4_speed_v2.py e640348e326d69be): every row of the T5 file through prod_C2_v7's stamp_rows(): 561,600 rows stamped, 0 refused.
- T5 (byte-identical to the final part, on C1 v5's part): prod_C2_v7 written by l0b_write_v2, the banner line apart: 20 Jul 19d4bf7c9a635abd = volat_l0b/20260720_r7/C2.tsv.gz (561,601 lines). The T5 file: work_CLK/speed/t5_9119/20260720/C2.tsv.gz.

INSTALL PASS C2 prod_C2_v7.py 416a7ceb83d2d1fd T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9119
