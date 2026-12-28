# D3 book_depth: the card (edition 4)

Edition 4 (P1B for the JUDGE lane, 5 Oct 2026) = edition 3 (CARD_D3_V3.md e05b6cecf284412c) with the owner's ruling of D3's one kept row in the definitions file (ruling 5, OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100; DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52 row 4, K): cube_market.mkt_depth is the median across roster coins of the top-of-book USD, the twin of S16 depth, the same setting (O1 RULED A; rule 12); case E50 (the twin's roster coins: an off-roster coin is not counted) in EDGES_D3_V4.tsv; SETTINGS_D3_V2.tsv (S16's note); the producer edition 3, prod_D3_v3.py (edition 2 imported whole: no rule and no value changed); the results of editions 2 and 3 in part 5.

Edition 3 (5 Oct 2026, before any use) = edition 2 (CARD_D3_V2.md) with case E14 rewritten: a book row changes the book in force (the plant grammar), so edition 2's E14 summed both of its rows (6,030 against its 4,010); the new E14 sets each row whole and tells the file order from the latest stamp.

Edition 2 (5 Oct 2026, before any use) = edition 1 (CARD_D3_V1.md) with two hand answers set right by their computation: E31's median is 988 (not 1,000; S11 3.0364 unchanged) and E35's S12 is 1.0118 (1,033 over the median 1,021; edition 1 wrote 1.0108).

Producer D3: 18 metrics in 17 settings (cube_market.mkt_depth is depth's twin, O1). Stream: book_snapshot_25 (the top 25 levels a side of Binance USDT-margined futures, rebuilt by Tardis from the depth stream), read through prod_reader_book_snapshot_25_v1.py; the top of the book from the same book row as its levels, one row one moment, with the quotes stream beside, switched off, through prod_reader_quotes_v2.py (the JUDGE's ruling; SOURCE_SPEC_book_snapshot_25_V2 OPEN B4 a). A row stands for a moment when it is stamped by it and received by it (the readers' in_force rule, OPEN B1 a). Status: defined, built and tested (edition 2 passed: jobs 5049 and 5058; edition 3 by P1B, part 5). Written from BRIEF_D3_V1.md (its section 6 ignored; its "NO STREAM DOC" is answered by SOURCE_SPEC_book_snapshot_25_V2.md), that spec and SOURCE_SPEC_quotes_V2.md, nothing else; the example is A1, the state rules follow D2 (CARD_D2_V1.md) on a book row.

## 1. Purpose and meaning

**What it is.** The depth of the book of one coin at a moment e, read from the book row in force at e: the dollars at the best bid and ask, how the dollars of the bids and the asks balance over the whole 25 levels, the first 5, and the levels within 10, 30 and 50 bps of the mid, a mid weighted by the depth, the biggest level of each side (the wall: how far from the mid, how big against its side, how it changed in the last minute), and the coin's top against the market's. For the market: the median coin's top-of-book dollars, and how thin it is against its last 24 hours, as a robust z.

**What it is used for.** Is the book thick or thin, leaning to the bids or the asks, with a wall near; is the whole market's book thinner than usual. Built on it: D5 liquidity_latch (depth_thin_z: set at 3 or more, released when the depth and spread z have stayed under 1 for 30 min).

**How to read it.**
- Dollars: price x amount at each level, whole dollars for S01 and S16.
- An imbalance: +1 = every dollar on the bid, -1 = on the ask, 0 = equal.
- A wall: the side's level of the most dollars; its distance in bps from the mid; x = its dollars over the median level of its side (1 = no wall); trend +0.5 = half again as big as a minute before.
- S15: 2 = twice the median coin's top. S17: + = the market's books thinner than over the last 24 h, - = thicker.
- Empty = the book was not seen at e, its row could not be read, no level lies in a band (NO_LEVELS), or (S17) its 24 h are too thin or flat; never read empty as 0.
- The scale is filled by the test run (T6): no measured number is written in step 1.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)









**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.** Every metric of the brief is in exactly one setting.

| Setting | Measure | Scope | Read at | Metrics |
|---|---|---|---|---|
| S01 | top-of-book dollars: best bid + best ask, whole dollars | coin | fire second | CUBE.top_depth_usd |
| S02 | imbalance of the 25 levels, 6 decimals | coin | fire second | CUBE.depth_imb |
| S03 | imbalance of the first 5 levels | coin | fire second | EF.ef_near_imb |
| S04 | imbalance of the levels within 10 bps of the mid | coin | fire second | EF.ef_imb_010 |
| S05 | imbalance within 30 bps | coin | fire second | EF.ef_imb_030 |
| S06 | imbalance within 50 bps | coin | fire second | EF.ef_imb_050 |
| S07 | the mid weighted by the first 5 levels, USDT, 10 decimals | coin | fire second | EF.ef_mp_depth |
| S08 | S07 from the mid, bps, 4 decimals | coin | fire second | EF.ef_micro_dev_d |
| S09 | bid wall distance from the mid, bps, 4 decimals | coin | fire second | EF.ef_bid_wall_dist |
| S10 | ask wall distance | coin | fire second | EF.ef_ask_wall_dist |
| S11 | bid wall over its side's median level, 4 decimals | coin | fire second | EF.ef_bid_wall_x |
| S12 | ask wall over its side's median level | coin | fire second | EF.ef_ask_wall_x |
| S13 | bid wall's dollars, change over 60 s, 4 decimals | coin | fire second | EF.ef_bid_wall_trend |
| S14 | ask wall's change over 60 s | coin | fire second | EF.ef_ask_wall_trend |
| S15 | the coin's S01 over S16, 4 decimals | coin | fire second | EF.ef_xs_depth_usd |
| S16 | the median roster coin's S01, whole dollars | market | fire second | depth, cube_market.mkt_depth (the twin, O1) |
| S17 | minus the robust z of S16 against the last 24 h, 4 decimals | market | fire second | depth_thin_z |

**The scale and the limits.** Filled by the test run (T6).

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | File | Days read |
|---|---|---|
| book_snapshot_25, USDT perpetual | book_snapshot_25_<SYMBOL>_<YYYY-MM-DD>.csv.gz, through prod_reader_book_snapshot_25_v1.py | D; D-1 (needed at u when u - 15 s is before 00:00 of D; read for the 24 h of S17 and the minute before 00:00 of S13, S14) |
| quotes, USDT perpetual (beside, switched off, for S01, S15, S16, S17) | quotes_<SYMBOL>_<YYYY-MM-DD>.csv.gz, through prod_reader_quotes_v2.py | the same, with its normal gap of 30 s |
| roster | knowledge/roster/ROSTER_<monday>.csv | the week of D |
| the moment e | each minute end of D, or a moment the caller names (a fire) | |

Store: Expansion disk, volat_archive/pulled_20260910_eramap/tardis/binance-futures (paths_v1.STORE); packs in packs/book_snapshot_25_v1 and packs/quotes_v2 (the readers').

**Outputs**: per coin (S01 to S15) and for the market (S16, S17), a value at each of the 1,440 minute ends of D and at any moment e the caller names, or empty with its reason. With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | D3, its readers and stamper, each with sha16 |
| source | every file read, each with sha16 |
| as_of | e |
| known_at | the arrival of the row in force at e (coin; S13, S14: at e); the latest arrival of the rows of the coins counted at e (S15 with the coin's own, S16, S17); e for an empty value |
| age_at_entry | at a fire: the fire moment less as_of |
| max_staleness | 15 s (the book's normal gap, SOURCE_SPEC_book_snapshot_25_V2 OPEN B2 a); 30 s for the quotes beside |
| stale | true exactly when the value is empty BOOK_HOLE, or a market value is empty with every coin BOOK_HOLE |
| empty_reason | none, or the reason |

- Beside, switched off: S01, S15, S16 and S17 with the top from the quotes stream ('<setting>.quotes_off', the JUDGE's ruling; V-QUOTES); the market's coverage ('S16.coverage', 'S17.coverage'; V-COV).
- A1's empty reasons that pass through: NO_ROSTER, NO_FILE, BAD_INPUT, ALL_COINS_EMPTY; D1's BOOK_HOLE; D2's THIN_HISTORY and FLAT_HISTORY. New, for a case none of them names: NO_LEVELS (no level of either side lies inside the band of S04 to S06).
- Empty reasons: NO_ROSTER, NO_FILE, BOOK_HOLE, BAD_INPUT, ALL_COINS_EMPTY, NO_LEVELS, THIN_HISTORY, FLAT_HISTORY.
- Flags: BAD_INPUT (a coin's reason as a flag: the market names a coin left out by its bad row while others count, as A1).

## 3. Where the information comes from, and how it is processed

**Source.** As D4 (CARD_D4_V3.md part 3, SOURCE_SPEC_book_snapshot_25_V2): a row is the whole top 25 levels of each side, written every time one of them changed (Q-B1, Q-C1); timestamp = E of the last depth update applied, local_timestamp = the arrival (Q-N5, Q-C2, Q-B2); a level's dollars = price x amount, exact in the reader; the reader marks a bad row (why, bit by bit; why 1 has no stamp, why 64 another symbol keeps its stamps) and never drops one. The quotes beside as D2's (SOURCE_SPEC_quotes_V2). Read only through the readers.

**Processing.** Each line is a requirement; its ruling is in brackets. Times are whole microseconds. Of the row in force: P^b_k, q^b_k, P^a_k, q^a_k the price and amount of the bid and ask level k (k = 0 to 24, 0 the best), $^b_k = P^b_k q^b_k and $^a_k its dollars (0 for an empty level); mid = (P^a_0 + P^b_0) / 2.
1. Rows: the coin's book rows of D-1 (when its file is there) and D, in file order, D-1's file first (OPEN B3 a); the two days brought to one scale; a row is bad when the reader marks it; a row with no stamp stands at the stamp and arrival of the row before it [D4 rule 1].
2. The row in force at u: the last row read, in file order, stamped at or before u and received by u (good or bad) [the readers' in_force rule, OPEN B1 a; D2 rule 2].
3. Seen: a row read (good or bad) stamped in [u - 15 s, u] and received by u; else the coin's value is empty BOOK_HOLE [D2 rule 3 with the book's normal gap, OPEN B2 a].
4. The coin's value is empty BAD_INPUT when the row in force is bad [D2 rule 4; O2 A].
5. Files: the file of the day of u is always needed; the file of the day before when u - 15 s is before 00:00 of u's day, D-2 never (the 24 h of S17 and the minute of S13 stay inside D-1 and D). A needed file missing or a .part is NO_FILE; a file with only its header or an empty gzip has no rows [D2 rule 5].
6. The first failing reason, in this order: NO_FILE, BOOK_HOLE, BAD_INPUT [A1 O4].
7. S01 = $^b_0 + $^a_0, exact, rounded once to the whole dollar, half up.
8. An imbalance of a set of levels = (the bid dollars - the ask dollars) / (their sum), exact, rounded once to 6 decimals, half up (a tie away from 0), never -0.000000. S02: the 25 levels of each side; S03: levels 0 to 4 [O3 A]; S04, S05, S06: the bid levels with P^b_k >= mid x (1 - x / 10,000) and the ask levels with P^a_k <= mid x (1 + x / 10,000), x = 10, 30, 50 bps; empty NO_LEVELS when no level of either side is inside [O4 A].
9. S07 = (P^a_0 B5 + P^b_0 A5) / (B5 + A5), B5 and A5 the bid and ask dollars of levels 0 to 4, exact, rounded once to 10 decimals, half up (D2's microprice with the 5 levels' dollars for weights) [O5 A]. S08 = (S07 - mid) / mid x 10,000 from the exact S07, 4 decimals, half up, never -0.0000.
10. A side's wall: its level of the most dollars, the nearest to the mid among equals [O6 A]. S09 = (mid - P^b_wall) / mid x 10,000 and S10 = (P^a_wall - mid) / mid x 10,000, 4 decimals. S11, S12 = the wall's dollars over the median dollars of its side's filled levels (the middle one, or the mean of the two middle ones), 4 decimals.
11. S13, S14 = (W(e) - W(e - 60 s)) / W(e - 60 s), W(u) the side's wall dollars of the row in force at u, 4 decimals; empty with e's reason, else e - 60 s's [O7 A].
12. S16: the median of the exact S01 of the roster coins with a value at e (rules 2 to 7), the middle one or the mean of the two middle ones, rounded once to the whole dollar, half up; no coin with a value: the coins' common reason, else ALL_COINS_EMPTY; a coin left out by BAD_INPUT while others count is flagged BAD_INPUT:<coin>; the coverage beside [D2 rule 11]. cube_market.mkt_depth reads S16 [O1 A, RULED by the owner: ruling 5, 5 Oct 2026].
13. S15 = the coin's exact S01 over the exact S16 at e, 4 decimals; empty with the coin's reason, else the market's.
14. S17 = -(x - med) / (1.4826 x MAD): x = the exact S16 at e, the history = the exact S16 at every minute end after e - 24 h and before e that has a value, med its median, MAD the median of the distances to med; rounded once to 4 decimals, half up, never -0.0000; empty: x's reason, THIN_HISTORY when the history holds fewer than 720 values, FLAT_HISTORY when MAD is 0 [D2 rule 12 and its O5 to O7, with the sign: + = thinner].
15. Stamps: known_at = the arrival of the row in force at e (coin), the latest arrival of the rows of the coins counted (S16, S17; S15 the later of the coin's and the market's), e for an empty value; stale = true exactly when the value is empty BOOK_HOLE, or a market value is empty with every coin BOOK_HOLE; max_staleness 15 s.
16. day(D) gives the 1,440 minute ends of D; at(e): every setting reads at e [A1 rules 12, 13]. One function gives both.
17. Roster [A1 rules 8, 14]; checksums [A1 rule 15].
18. Quotes beside, switched off: S01 from the quotes row in force (D2's rules 2 to 6, its gap 30 s), and S15, S16, S17 from it, '<setting>.quotes_off' [the JUDGE's ruling].

**OPEN choices** (the recommended one first, applied; the JUDGE's lane rules them and the ruling is the A):
- O1 cube_market.mkt_depth, which the record gives no meaning of its own (sorted on its name only). A: depth's twin, the same setting S16. B: the sum of the coins' S01. RULED A by the owner (ruling 5, 5 Oct 2026 08:50Z; DEFINITIONS_OWED_20261005.md row 4, K: "the median across roster coins of the top-of-book USD, the twin of D3 S16", the words of E1_MEASURES_V2.tsv line 76 for depth).
- O2 A bad row in force. A: empty BAD_INPUT (D2 O1 A). B: the last good row.
- O3 "near". A: the first 5 levels. B: the levels within 10 bps (S04 already).
- O4 A band with no level. A: empty NO_LEVELS. B: 0.000000.
- O5 The depth mid. A: weights of the first 5 levels' dollars. B: of the 25.
- O6 The wall. A: the level of the most dollars, the nearest among equals. B: the most coins (amount).
- O7 The wall's trend. A: the change of its dollars over 60 s. B: over 300 s.

## 4. Edge cases

Each case is a small planted input and its exact answer; EDGES_D3_V4.tsv holds them as data (edition 1: EDGES_D3_V1.tsv) in the grammar of plant_Q4_v4.py (plant_Q4_v3.py's grammar with histd:, its docstring; oracle_D3_v1.py parses the same). The background is D4's: every roster coin has a book row stamped at every whole second of D-1 and D, received 0.05 s after its stamp, repeating the last good book before it in its file: bids at 100 - 0.1 k and asks at 101 + 0.1 k (k = 0 to 24), each of amount 10, unless a book: item says; and D1's quotes rows (bid 100 x 10, ask 101 x 10). Roster BTC and ETH for the coin cases, BTC, ETH and SOL for the market cases, unless said; the answer is BTC's; times are seconds from m (12:00 of D unless said). The background book gives S01 2,010 (1,000 + 1,010 dollars), S02 -0.016915 (24,700 against 25,550), S03 -0.006965 (4,990 against 5,060), S04 and S05 empty NO_LEVELS (no level within 10 or 30 bps of the mid 100.5), S06 -0.004975 (levels 0 only), S07 100.4965174129, S08 -0.3465, S09 49.7512 (the bid wall is level 0, 1,000 dollars), S10 288.5572 (the ask wall is level 24, 103.4 x 10), S11 1.0121 (1,000 over the median 988), S12 1.0117 (1,034 over 1,022), S13 and S14 0.0000, S15 1.0000, S16 2,010. histd on a coin: at each minute end m - j min (j = 1 to 1439) its book in force has level 0's amounts 11 (j = 1, 4, ...: S01 2,211), 12 (j = 2, 5, ...: 2,412) or 10 (j = 3, 6, ...: 2,010) on both sides; with histd on every roster coin the history of S17 at m holds 479, 480 and 480 values of 2,010, 2,211 and 2,412, its median 2,211 and its MAD 201.

**The stream cases (D3 reads book_snapshot_25 itself; each mirrors the A1, D2 or D4 stream case named):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file (A1 E1) | BTC's book file of D changed after its sha16 was taken | every setting refused, nothing returned |
| E2 | arrival after e (D2 E2) | level 0's bid amount 30 stamped -0.5 s, received +5 s | the row of -1 s in force: S01 2,010, known_at -0.95 |
| E3 | arrival exactly at e (D2 E3) | the same received at 0 | S01 4,010 (3,000 + 1,010), known_at 0 |
| E4 | silent at e (D2 E4) | no book row after -20 s | S01 and S02 empty BOOK_HOLE, stale; quotes beside: S01 2,010 |
| E5 | seen exactly 15 s (D2 E5) | no book row after -15 s | S01 2,010, known_at -14.95 |
| E6 | one second older (D2 E6) | no book row after -16 s | empty BOOK_HOLE |
| E7 | midnight (D2 E7) | at 00:00, level 0's bid amount 30 at 23:59:50 of D-1 | S01 4,010 (D-1's last row in force) |
| E8 | midnight file (D2 E8) | at 00:00, BTC's book file of D-1 missing | empty NO_FILE |
| E9 | D-1 needed exactly (D2 E9) | at a fire 15 s after 00:00, the file of D-1 missing | S01 2,010 (e - 15 s is 00:00:00) |
| E10 | one microsecond earlier (D2 E10) | the same at a fire 14.999999 s after 00:00 | empty NO_FILE |
| E11 | end of day (A1 E8) | at 23:59, level 0's bid amount 30 at -10 s | S01 4,010 |
| E12 | known_at (D2 E12) | level 0's bid amount 30 stamped -0.5 s, received -0.2 s | S01 4,010, known_at -0.2 |
| E13 | two rows of one millisecond (D2 E13) | bid amount 30, then ask amount 30 (bid back to 10), both stamped -0.5 s, received -0.3 s and -0.2 s | the later: S01 4,030 (1,000 + 3,030) |
| E14 | the file order, not the stamp (rule 2) | bid amount 30 stamped -0.4 s, received -0.3 s; then ask amount 30 with the bid back to 10, stamped -0.5 s, received -0.2 s | the later in file order (the earlier stamp) is in force: S01 4,030 (by the latest stamp it would be 4,010) |
| E15 | a bad row in force (D2 E15) | a crossed row (level 0's bid 101) at -0.5 s; market roster BTC, ETH, SOL | BTC empty BAD_INPUT, not stale; S16 2,010, flagged BAD_INPUT:BTC, coverage 2 |
| E16 | a bad row not in force (D2 E16) | a crossed row at -10 s | S01 2,010 |
| E17 | a line of another symbol after the last row (D4 E16) | a line of XXXUSDT stamped -0.5 s between the rows of -1 s and 0 s | it is the row in force (its own stamp): empty BAD_INPUT |
| E18 | a 1000-symbol coin and a coin off the roster (A1 E21) | roster PEPE (1000PEPEUSDT) and ETH; PEPE's book bids 0.01 - 0.00001 k, asks 0.0101 + 0.00001 k, amounts 100,000; SOL off the roster with a row | PEPE: S01 2,010 |
| E19 | D's file missing (A1 E26) | BTC's book file of D not there | empty NO_FILE, not stale; quotes beside: S01 2,010 |
| E20 | an empty gzip | the book file of D a 20-byte gzip | empty BOOK_HOLE, stale |
| E21 | a file with only its header | the header line | empty BOOK_HOLE |
| E22 | an unfinished download | only a .part file of D | empty NO_FILE |
| E23 | no roster (A1 E30) | no roster file | every setting empty NO_ROSTER |
| E24 | a full day (A1 E50) | a whole day | 1,440 rows per coin setting and coin, and for the market |
| E25 | two calls (A1 E46) | level 0's bid amount 30 at -10 s; a fire exactly at m | S01 4,010 |
| E26 | a read at a fire (D2 E26) | level 0's bid amount 30 at +20 s received +21 s; a fire 30 s after m | S01 4,010, known_at +29.05 |

**D3's own cases (every boundary of part 3):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E27 | the background values (rules 7 to 11) | the background only | S01 to S15 as listed above |
| E28 | the bands on a tight book (rule 8) | BTC's book bids 100 - 0.01 k, asks 100.01 + 0.01 k (mid 100.005) | S01 2,000; S04 -0.000500 (levels 0 to 9 of each side: 9,995.5 against 10,005.5); S05 and S06 -0.001250 (every level); S02 -0.001250 |
| E29 | a level exactly at the band's edge (rule 8) | the tight book with level 10's bid at 99.904995 (100.005 x 0.999) | S04 0.047098 (the level is inside) |
| E30 | a level just outside (rule 8) | the same at 99.904994 | S04 -0.000500 (outside) |
| E31 | the depth mid (rule 9) | the bid amounts of levels 0 to 4 at 30 | S07 100.7473789316; S08 24.6148; S03 0.494758; S11 3.0364 (3,000 over the median 988) |
| E32 | a deeper bid wall (rule 10) | level 5's bid amount 50 at 99.5 (4,975 dollars) | S09 99.5025; S11 5.0354 |
| E33 | two equal walls: the nearer (rule 10, O6) | level 3's bid 99.75 x 398 and level 5's 99.5 x 399 (39,700.5 dollars each) | S09 74.6269 (level 3); S11 40.1827 |
| E34 | a wall grows (rule 11) | level 0's bid amount 15 at -30 s | S13 0.5000 (1,500 against 1,000 at -60 s) |
| E35 | a wall moves (rule 11) | level 24's ask amount 5 at -30 s | S14 -0.0010 (the wall is level 23 now, 1,033 against 1,034); S12 1.0118 (1,033 over the median 1,021) |
| E36 | the minute before not seen (rule 11) | no book row stamped between -100 and -50 s | S13 empty BOOK_HOLE (at -60 s), stale; S01 2,010 |
| E37 | the coin against the market (rule 13) | roster BTC, ETH, SOL: BTC's bid amount 30, ETH's ask amount 30 at -10 s; the answer SOL's | S15 0.5012 (2,010 over the median 4,010) |
| E38 | the median of an odd count (rule 12) | the same | S16 4,010 (2,010, 4,010, 4,030), coverage 3 |
| E39 | the median of an even count (rule 12) | BTC's bid amount 30 at -10 s; SOL silent after -20 s | S16 3,010 (the mean of 2,010 and 4,010), coverage 2 |
| E40 | every coin out for one reason (rule 12) | roster BTC and ETH, both silent after -20 s | S16 and S17 empty BOOK_HOLE, stale |
| E41 | coins out for different reasons (rule 12) | BTC silent after -20 s, ETH's book file of D missing | S16 empty ALL_COINS_EMPTY, not stale |
| E42 | a flat history (rule 14) | the background only | S17 empty FLAT_HISTORY |
| E43 | thin books (rule 14) | histd on BTC, ETH and SOL; level 0's amounts 5 on both sides of all three at -30 s | S16 1,005; S17 4.0469 (-(1,005 - 2,211) / (1.4826 x 201)) |
| E44 | at the median (rule 14) | histd on the three | S16 2,211 (the rows of -90 s in force); S17 0.0000 |
| E45 | thick books (rule 14) | histd on the three; level 0's amounts 20 on all three at -30 s | S16 4,020; S17 -6.0704 |
| E46 | a thin history (rule 14) | the thin books of E43, the three book files of D-1 missing | S17 empty THIN_HISTORY (719 values) |
| E47 | the history exactly 720 (rule 14) | the same at m 12:01 | S17 4.0469 (240 of each level) |
| E48 | the market empty at e (rule 14) | histd on the three; the three silent after -20 s | S17 empty BOOK_HOLE, stale |
| E49 | quotes beside (rule 18) | level 0's bid amount 30 on the book and the bid amount 15 on quotes at -10 s | S01 4,010; quotes beside: S01 2,510 |
| E50 | the twin: roster coins only (rule 12, O1 RULED) | roster BTC, ETH, SOL; SOL's bid amount 30 at -10 s; XRP and DOGE, off the roster, bid amounts 300 at -10 s | S16 2,010 (the median of 2,010, 2,010 and 4,010), coverage 3, not stale: an off-roster coin is not counted (with XRP and DOGE, 31,010 each, the median of 5 would be 4,010) |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as files (plant_Q4_v4.py), run through the producer (prove_D3_v1.py) | every setting the case is about gives its exact answer, flags, stated stamps and stated variants; E1 refused |
| T2 Two readings | each case through the independent reading (oracle_D3_v1.py): edges_check_v14.py --card | it equals the hand answer (EDGES D3 PASS, SELFTEST ALL EXPECTATIONS HOLD) |
| T3 Real days | 17 Sep (then 28 Jul and 19 Aug): every setting and variant, at every minute end, for 3 coins and the market | every value, reason and flag equals the independent reading on the day's raw rows (oracle_D3 real_day), or the difference is explained to the row |
| T4 Stamps and empties | every value of a day() run | the 8 stamps filled; empty never 0; known_at never after as_of; the stamper refuses a value beside a reason and a known_at after as_of |
| T5 Same bytes | day() run twice on 17 Sep | the same hash |
| T6 Levels | from T3 | the per-coin and market scale written into part 1 (not run in this edition) |

**Results of edition 2 of the producer (the JUDGE lane, Q4 agent, 5 Oct 2026; NIGHT_LOG_20261004.md rows 03:24, 04:15 and 04:19).** T1 49 cases PASS and 6 breaks caught (job 5049); EDGES D3 49 cases PASS; T3 17 Sep BTC, PEPE, ICP and the market, 82,080 values, 0 differences; T4 1,183,680 rows, 0 faults (prod_D3_v1's T4 failed: its quotes beside stamped 15 s where part 2 says 30 s, fixed as prod_D3_v2); T5 0756ff7776b094e5 twice (job 5058).

**Results of edition 4 of the card, edition 3 of the producer (P1B for the JUDGE lane, 5 Oct 2026).**
- T2 (job 6030): edges_check_v14.py --producer D3 --tag D3 --card (this card's draft, CARD_D3_V4_draft1.md 01d7577d83578eef: the same part 4 and the same Empty reasons and Flags lines) --selftest, with oracle_D3_v3.py dc8a4db9a596ffe9, EDGES_D3_V4.tsv 6a1770fb5d719cc0, SETTINGS_D3_V2.tsv f9187967206f5310: SELFTEST: ALL EXPECTATIONS HOLD; EDGES D3: 50 cases, 17 settings: PASS (103.9 s). E50's hand answer equalled the reading on its first run.
- T1 (job 6030, 12 workers): prove_D3_v3.py 206e162549b28586 planted the 50 cases (47.5 s) and ran them through prod_D3_v3 adfde679019d2cf7: PASS (103.6 s); E50: S16 2,010, coverage 3 (XRP and DOGE, off the roster, not counted).
- Breaks (job 6030; each written into prod_D3_v1, the module whose rules edition 3 runs, in every worker by the pool's initializer, on the cases it touches): gap16 FAIL (2), band_exclusive FAIL (1), wall_far FAIL (1), trend_base_e FAIL (1), median_low FAIL (1), zsign FAIL (2). Every break caught.
- T3 (job 6031, 17 Sep, 8 workers, prove_D3_v2.py --producer prod_D3_v3 on a folder of links to the packs): BTC, PEPE, ICP and the market, 82,080 values (23 names) against oracle_D3_v2.real_day on the raw rows: 0 differences: PASS (the reading 93.5 s).
- T4: 1,183,680 rows stamped, 0 faults; the stamper refused 2 of 2 bad stamps: PASS.
- T5: day(20260917) twice: 0756ff7776b094e5 both: PASS; the same hash as edition 2's T5 (no value changed). day() 68.8 s with 8 workers.
- Built (after these tests; the edition 2 files moved into _superseded first): 17 Sep, job 6035 (drive_l0b_D3v3.py b733fe62bc7ed07b): 1,183,680 rows, T5 0756ff7776b094e5 EQUAL; 20 Jul: job 6034, filed with it (its verdict in P1B's return).
