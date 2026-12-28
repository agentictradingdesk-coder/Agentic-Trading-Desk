# C8 candle_anatomy: the card (edition 4)

**Edition 4 (CLK for the JUDGE, 7 Oct 2026; FOR CLK 13:48:05Z: C13's speed edition prod_C13_v3 50cb8805e367d376 in force since row 94, whose parts edition 3 refused: its list of C13's editions named prod_C13_v1 and prod_C13_v2 only)** = edition 3 (registers/CARD_C8_V3.md 280518ab49cc9aa6) with only the producer edition: code/prod_C8_v5.py 5980ca1bc6cfc6a3 (= prod_C8_v4.py f817cb95dbaf5642 with ONE change: the editions of C13 whose parts are read are the ones named and every edition of that producer with a row in registers/PRODUCER_EDITIONS.tsv (class _Editions), so no later installed edition of C13 is refused; nothing else). It is its own driver, as edition 3 (style parts, the same argv). No rule, case, setting or value changes: the rows written are edition 3's, byte for byte (C13 v3's parts are C13 v2's, T5 job 8999).


**Edition 3 of the card (LYD for the JUDGE, 6 Oct 2026, board gL; FOR LYD 21:42:06Z, FOR ALL 21:41:50Z and 21:53:22Z): AN IMPORT-ONLY EDITION, no rule changed.** The producer code/prod_C8_v4.py (f817cb95dbaf5642) is the in-force code/prod_C8_v2.py (e13f31b8fc809141, card edition 2) with only its imports changed: it wraps the core code/prod_C8_v3.py (b27205d5f2283d74), which is code/prod_C8_v1.py (60f419fcc995bf17) with ONE line changed, 'import prod_C13_v1 as C13' becomes 'C13 = EL.load("C13")' through code/edition_loader_v1.py (175ef84d1e97c41a), so C13 is the edition in force (prod_C13_v2.py, whose code is prod_C13_v1.py's), never prod_C13_v1.py. Its prover code/prove_C8_v2.py (45d2f52fc246ddcf) is code/prove_C8_v1.py (d559f5303e3fb04f) with only its two imports changed the same way. Why: DB2's import guard (day_build_v36 and v37) stops a member that imports another producer's file that is not its newest row (work_DB2/v36/t1/guard_pairs_1.txt). Proof, THE FAST PATH for an import-only edition (part 5): on 20 and 21 Jul the new wrapper's rows digest equals the in-force edition's on the same inputs, and itself run again (T5). Every other line of this card is card edition 2's.

**Edition 2 (DB2 for the JUDGE, 5 Oct 2026, board 4g, the owner's optimisation).** The producer code/prod_C8_v2.py (e13f31b8fc809141) is edition 1 (code/prod_C8_v1.py 60f419fcc995bf17) IMPORTED UNCHANGED (day(), at(), stamp_rows() and every rule line) with ONE change: where C13's rows come from (rule 17). Edition 1's driver computed C13 again inside the C8 job: 23.0 GB (member peak; 17.6 GB the job) and about 60 s for 1.5 s of C8's own compute. Edition 2 reads C13's built parts of D and D-1, the same way as C10 edition 2 (CARD_C10_V2.md rule 20). Its rows are the same: part 5. Every other line of this card is edition 1's.


Producer C8: 15 metrics in 6 settings. Built on C13 minute_price (CARD_C13_V1.md, proven 5 Oct 2026: T1 54 cases, T3 0 differences): it reads C13's rows, never a stream. Status: defined, built and tested in one pass (steps 1 to 3, the JUDGE lane, 5 Oct 2026). Built on it: none. No number in this card is measured: a number here is a window or a count that the brief, C13's card or A1's card gives.

## 1. Purpose and meaning

**What it is.** The anatomy of one coin's candle of the 60 s ending at a minute end e (C13's close, high and low of that window): where the close sits inside the range (the wick share), how far the close moved from the previous minute's close against the range (the body share), and the range as a percent of the close; and for the whole market the median of each over the roster coins that have one.

**What it is used for.** Did the minute close on its high or on its low, was a flush bought back inside the minute, how wide was the minute.

**How to read it.**
- S01 wick share = (close - low) / (high - low): 1 = closed on its high, 0 = closed on its low, 0.5 = in the middle. A high wick share after a fall is a lower wick: the selling was bought back inside the minute.
- S02 body share = (close - previous close) / (high - low): positive = the minute closed up from the previous minute's close, negative = down; its size against the range. It can be above 1 or below -1: the previous close can lie outside this minute's range (a gap).
- S03 range pct = 100 x (high - low) / close: the width of the minute in percent; 0 = every trade of the minute at one price.
- Empty is never 0. A wick or body share is empty NO_RANGE when the minute has one price (high = low: the share has no meaning), the range pct is then 0. A minute with no trade of its own (C13's no trade 1, the price carried) is empty NO_TRADE in all three. The body is empty NO_PREV_CLOSE when C13 has no close at e - 60 s.
- At a fire, every setting shows the last full minute (up to 60 s old); the candle of the 60 s ending at the fire is beside, switched off. The record's "@m0" names are the same setting read at the minute end after the fire (the fire minute's own candle, known only then).
- The market settings are medians: one coin cannot move them far; their coverage says how many coins they read.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)










**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.** The registry's blank is the scope (coin or market); the quantity is the candle part.

| Setting | Quantity | Scope | Read at | Aggregate | Metrics |
|---|---|---|---|---|---|
| S01 | wick share | coin | minute end | (close - low) / (high - low) | m3_wick_share, coin.m3_wick_share, coin.m3_wick_share@m0 |
| S02 | body share | coin | minute end | (close - previous close) / (high - low) | m3_body_share, coin.m3_body_share, coin.m3_body_share@m0 |
| S03 | range pct | coin | minute end | 100 x (high - low) / close | m3_range_pct, coin.m3_range_pct, coin.m3_range_pct@m0 |
| S04 | wick share | market | minute end | the median of S01 over the roster coins with a value | m3_mkt_wick_share_median, m3_mkt_wick_share_median@m0 |
| S05 | body share | market | minute end | the median of S02 over the roster coins with a value | m3_mkt_body_share_median, m3_mkt_body_share_median@m0 |
| S06 | range pct | market | minute end | the median of S03 over the roster coins with a value | m3_mkt_range_pct_median, m3_mkt_range_pct_median@m0 |

Notes: coin.m3_* is the same value read at a fire (as-of the last full minute), as A1's coin.m9_* (SETTINGS_A1 S08); the "@m0" names are the same value read at the minute end after the fire (the brief: the fire minute's own candle, NOT-A-READING-AT-THE-FIRE, for the re-read at the next clock).

**The scale and the limits.** Filled by the test run (T6): no measured number is written in step 1.

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | From | Days read |
|---|---|---|
| C13 S01 close, S02 high, S03 low, S04 no trade of every roster coin | prod_C13_v1.day() rows, passed as arguments (inputs={'C13': {D: rows, D-1: rows}}) | D; D-1 for the previous close of 00:00 |
| at a fire e: C13's rows at e and e - 60 s with their windows ending there | prod_C13_v1.at(e) and at(e - 60 s), the .fire_second_off rows | the day of e |
| roster | knowledge/roster/ROSTER_<monday>.csv (through C13) | the week of D |

C13 reads the streams (trades through prod_reader_trades_v1.py, alive and thin through prod_reader_liquidations_v7.py); C8 reads no file of its own.

**Outputs**, per setting: for each roster coin (S01 to S03) or the market (S04 to S06), a value at each of the 1,440 minute ends of D (00:00 to 23:59) and at any moment the caller names. A value is an exact decimal rounded once to 12 decimal places, or empty with its reason. With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | C8, C13, their readers and the stamper, each with sha16 |
| source | every file C13 read, each with sha16 |
| as_of | e |
| known_at | the latest known_at of the C13 rows the value reads (e's close, high and low; for S02 also the close of e - 60 s); the market: the latest of the coins counted; empty: e |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 60 s |
| stale | true when the value is empty because a feed went quiet or thin (C13's TRADES_HOLE or THIN_FEED; the market when every coin's reason is one of them) |
| empty_reason | none, or the reason |

- Beside, switched off: at a fire, every setting's candle of the 60 s ending at the fire (<setting>.fire_second_off); the market's coverage (<setting>.coverage: the count of coins with a value).
- Empty reasons: NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT, ALL_COINS_EMPTY, NO_TRADE, NO_RANGE, NO_PREV_CLOSE.
- Flags: DUPLICATE_ROW, NO_RATE_BASE, BAD_INPUT.

C13's reasons and flags pass through with C13's meaning (A1's on the trades); BAD_INPUT is also a market flag naming a coin taken out while others count (A1 rule 10). NO_TRADE, NO_RANGE and NO_PREV_CLOSE are new: A1 and C13 have no name for a candle with no trade of its own, one price, or no close before it.

## 3. Where the information comes from, and how it is processed

**Source.** C13's rows (CARD_C13_V1.md): close = the price of the last trade of the 60 s ending at e, received by e; high and low = the largest and smallest price of those trades; no trade = 1 when the coin is seen and the window holds no trade (the price carried). Each row carries C13's known_at, stale, reason and flags. C8 takes them as arguments (STEP2_BUILD_SKILL_V2: inputs = {"C13": {day: rows}}) and calls C13 itself only when none are given.

**Processing.** Each line is a requirement; its ruling is in brackets.
1. The candle of e: close, high, low = C13's S01, S02, S03 of the coin at e [the brief: m1_px, m1_hi, m1_lo of the minute].
2. The previous close = C13's S01 of the coin at e - 60 s: the minute end before; for 00:00 the 23:59 row of D-1 [the brief: prev_close = m1_px of minute m - 1, D-1's last minute for m = 0].
3. S01 wick share = (close - low) / (high - low) [the brief's UNIT line].
4. S02 body share = (close - previous close) / (high - low) [the brief].
5. S03 range pct = 100 x (high - low) / close [the brief].
6. Each quotient is exact (Decimal) and rounded once to 12 decimal places, half up; a market median is taken over the exact coin quotients and rounded once [A1 R2: rounded once, half up; OPEN O1].
7. A coin's value is empty, in this order: C13's reason at e (NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT, stale as C13's); NO_TRADE when C13's no trade at e is 1 (all three settings); NO_RANGE when high = low (S01 and S02; S03 is then 0); NO_PREV_CLOSE when C13's close at e - 60 s is empty (S02 only); never stale for the three new reasons [the brief: "NaN: no range (high = low) or no trade"; OPEN O2].
8. Flags of a coin value: the flags of every C13 row it reads (DUPLICATE_ROW, NO_RATE_BASE), each naming the coin; an empty value carries no flag [A1 rule 10, O8].
9. known_at: the latest known_at of the C13 rows the value reads; empty: e [A1 S4].
10. A market value (S04 to S06) is the median of the coin values of its setting over the roster coins with a value: with an odd count the middle one, with an even count the mean of the two middle ones; the coverage beside [the brief: the roster's median of each, the count of coins read].
11. A market value with no coin valued is empty with the coins' common reason, else ALL_COINS_EMPTY; stale when every coin's reason is stale; without a roster every value is empty NO_ROSTER [A1 rule 8].
12. Flags of a market value: the flags of the coins counted, and BAD_INPUT:<coin> for a coin taken out by a bad row while others count; an empty value carries no flag [A1 rule 10].
13. At a fire e, every setting gives the last full minute; beside, switched off, the candle of the 60 s ending at e (close, high and low of C13's window ending at e, the previous close of C13's window ending at e - 60 s) [A1 rule 12].
14. The coins are the week's roster's, by their Binance symbols; a coin off the roster is ignored [A1 rule 14].
15. A changed file stops the run, nothing written (C13 rule 17).
16. The day call: every setting at each of the 1,440 minute ends of D; the inputs are C13's day rows of D and D-1 [A1].
17. C13's rows from its built parts (edition 2, board 4g): (a) a part is used only when its banner names producer C13 and prod_C13_v1.py or prod_C13_v2.py and the sha256 of its whole text equals the text_sha16 of the manifest part beside it, else REFUSED; (b) the rows of the names index() reads (S01, S02, S03, S04) are restored exactly as C13 gave them: as_of and known_at int, value Decimal (S04 an int, 0 or 1), stale True for 1, the empty reason or None, the flags string; (c) D: every such row of D's part; D-1: the rows of D-1's part at 23:59 of D-1 of every coin of D's roster; (d) a coin of D's roster without all those rows in D-1's part, another symbol in D-1's roster, or no D-1 part: its D-1 rows computed as edition 1 did (prove_C8_v1.c13_prev on the packs of D-1); (e) the manifest names each part read (file and text sha16, C13's edition) and the files (d) read; the rows of day() do not depend on it [the owner 5 Oct 19:0xZ; the JUDGE DB2_V4 ruling 3 and 19:59:58Z: T5 EQUAL of a cut].

**OPEN choices** (the recommended one first, applied; the JUDGE rules in this lane):
- O1 The precision. A (applied): 12 decimal places, half up, rounded once (a share at 1e-12; a market median from the exact quotients). B: 6 decimal places. Neither changes a fifth on real minutes; A keeps the exact value of every planted case readable.
- O2 The empty candle. A (applied): NO_TRADE (all three) when the minute has no trade of its own; NO_RANGE for the wick and body when high = low, the range pct then 0 (a flat minute is a true 0, not unknown); NO_PREV_CLOSE for the body alone. B: the record's rule, every setting empty when high = low or no trade (its range pct a NaN where 0 is known).

## 4. Edge cases

Each case is a small planted input and its exact answer, in the grammar of code/plant_Q1_v1.py (C13's planter: trades, book_ticker and quotes files), read through C13 and then C8. Roster BTC and ETH, m = 12:00 of 21 Aug 2026, the answer for BTC, unless said otherwise; times are seconds before (-) or after the minute end m. The background of every coin: a trade every whole second at 100, received 50 ms late, so a minute with nothing planted has one price: S01 and S02 empty NO_RANGE, S03 0. The candle K of a coin: trades at -40 s at 104, -30 s at 96 and -0.5 s at 100, so high 104, low 96, close 100, the previous close 100: S01 0.5, S02 0, S03 8. The candle U: trades at -40 s at 96 and -0.5 s at 104: S01 1, S02 0.5, S03 7.692307692308. The candle L: -40 s at 104, -0.5 s at 96: S01 0, S02 -0.5, S03 8.333333333333.

**Shared: the input cases of a producer built on another (C13 is the input), with C8's answers** (C8 uses no floor: no N3 case):

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N1a | input empty: NO_FILE | BTC's trades file of D missing; ETH K | BTC S01 to S03 empty NO_FILE, not stale; S04 0.5 (coverage 1), S05 0, S06 8 |
| N1b | input empty: TRADES_HOLE | BTC's trades stop at -61; ETH K | BTC S01 empty TRADES_HOLE, stale; S04 0.5 |
| N1c | input empty: THIN_FEED | BTC thin; ETH K | BTC S01 empty THIN_FEED, stale; S04 0.5 |
| N1d | input empty: BAD_INPUT | a BTC trade of unknown side at -30; ETH K | BTC S01 empty BAD_INPUT, not stale; S04 0.5 and S06 8, each flagged BAD_INPUT:BTC |
| N1e | input empty: ALL_COINS_EMPTY | BTC's trades stop at -61, ETH thin | S04, S05, S06 empty ALL_COINS_EMPTY, stale |
| N1f | input empty: NO_ROSTER | no roster file | every setting empty NO_ROSTER |
| N2 | the input with no range (C13 has no price 0) | nothing planted | S01, S02 empty NO_RANGE, S03 0; S04, S05 empty NO_RANGE, not stale; S06 0, coverage 2 |
| N4a | 00:00 | m = 00:00; BTC K in D-1's last minute; a trade at -60.5 s at 98 | S01 0.5, S02 0.25 (the previous close is D-1's 23:59 close, 98), S03 8 |
| N4b | D-1's file at 00:00 | m = 00:00; BTC's trades file of D-1 missing | S01 to S03 empty NO_FILE |
| N5 | the read at a fire | BTC K; trades at +10 s at 106, +20 s at 94, +29.5 s at 100; a fire at +30 | the last full minute: S01 0.5, S02 0, S03 8, S04 0.5, S06 4; beside, the 60 s ending at the fire: S01 0.5, S02 0.333333333333 (the close 96 of the 60 s ending at -30 s), S03 12, S04 0.5, S06 6 |
| N5b | a fire exactly at m | BTC K; a fire at +0 | S01 0.5; beside 0.5 |
| N6 | too little history | BTC K; a trade of unknown side at -90 (C13 at m - 60 s empty BAD_INPUT) | S02 empty NO_PREV_CLOSE, not stale; S01 0.5, S03 8 |
| N7a | a coin unseen | ETH's trades stop at -61; BTC K | S04 0.5, coverage 1; S06 8 |
| N7b | the median of three | roster BTC, ETH, SOL: BTC K, ETH U, SOL L | S04 0.5, S05 0, S06 8 |
| N7c | the median of two | BTC K, ETH U | S04 0.75, S05 0.25, S06 7.846153846154 (the mean of 8 and 7.6923076923..., rounded once) |
| N8 | an input after e | BTC K; a trade at -0.5 s at 110 received at +5 s | S01 0.5, S03 8: unchanged |

**C8's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | BTC's trades file of D changed after the expected list | every setting REFUSED, nothing written |
| E101 | the candle | BTC K | S01 0.5, S02 0, S03 8, known_at -0.5; S04 0.5 (ETH has no range), S06 4 (the median of 8 and 0) |
| E102 | closed on its high | BTC U | S01 1, S02 0.5, S03 7.692307692308 |
| E103 | closed on its low | BTC L | S01 0, S02 -0.5, S03 8.333333333333 |
| E104 | the 12th decimal | BTC trades at -40 s at 100.8192 and -0.5 s at 100.0001 (low 100) | S01 0.000122070313 (exact 0.0001220703125, half up), S02 0.000122070313, S03 0.819199180801 |
| E105 | no trade | ETH's trades stop exactly 60 s before m (C13: seen, no trade 1) | ETH S01, S02, S03 empty NO_TRADE, not stale |
| E106 | a gap | BTC K; a trade at -60.5 s at 90 (the previous close 90) | S02 1.25, beyond 1; S01 0.5, S03 8 |
| E107 | the previous close carried | BTC: no trade stamped between -120 s and -60 s, a trade at -120 s at 97; K | C13 at m - 60 s has no trade 1 and close 97: S02 0.375 |
| E108 | a flat coin in the range median | BTC K, ETH flat | S06 4 (the median of 8 and 0), coverage 2; S04 0.5, coverage 1 |
| E109 | different reasons | BTC flat, ETH's trades stop exactly 60 s before m | S04 empty ALL_COINS_EMPTY (NO_RANGE and NO_TRADE), not stale; S06 0, coverage 1 |
| E110 | rounded once | BTC trades at -40 s at 20001, -30 s at 1, -0.5 s at 1.00000001; ETH at -40 s at 25001, -30 s at 1, -0.5 s at 1.00000001 | BTC S01 0.000000000001 (exact 5e-13), ETH S01 0 (exact 4e-13); S04 0 (the exact median 4.5e-13; the rounded coin values would give 0.000000000001); BTC S02 -0.00495 (exact -0.0049499999995: a tie rounds away from zero); BTC S03 1999999.9800000002 |
| E111 | a flag counted | BTC K with its -30 s trade written twice (one id) | S01 0.5, S04 0.5, S06 4, each flagged DUPLICATE_ROW:BTC |
| E112 | flags of a coin left out | BTC: a repeated row and a trade of unknown side at -20 s; ETH K | S04 0.5 flagged BAD_INPUT:BTC only |
| E113 | flags beside an empty value | roster BTC: a repeated row and a trade of unknown side at -20 s | S04 empty BAD_INPUT, no flag |
| E114 | no rate base, counted | BTC's trades file of D-1 missing; BTC K | S01 0.5 and S04 0.5, flagged NO_RATE_BASE:BTC |
| E115 | no rate base, left out | BTC's trades file of D-1 missing (BTC flat); ETH K | S04 0.5, no flag (BTC has no range); S06 4 flagged NO_RATE_BASE:BTC (BTC's 0 counts) |
| E116 | no rate base, empty | roster BTC: its trades file of D-1 missing, flat | S04 empty NO_RANGE, no flag |
| E119 | off the roster | a SOL trade at -0.5 s | no SOL row |
| E120 | a full day | a whole day | 1,440 rows of S01 per coin and of S04 |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as real files (code/plant_Q1_v1.py, a new folder per run on the SSD), read through prod_C13_v1.py and then prod_C8_v1.py (C13's rows as its inputs): day() for a case read at m, at() for a case read at a fire | every setting the case is about gives its exact answer, flags, stated stamps and stated variants; a changed file stops the run |
| T2 Two readings | each case through the independent reading code/oracle_C8_v1.py (C13's reading oracle_C13_v2.py, then C8's rules; edges_check_v14.py --card, before building) | it equals the hand answer |
| T3 Real day | 17 Sep 2026: every setting at every minute end, the coin settings for BTC, ETH and PENGU, the market settings over the whole roster | every value equals the independent reading run on the day's rows (oracle_C8_v1.py on oracle_C13_v2's trades reading of every roster coin, from packs of its own, on the runner); every difference explained to the row |
| T4 Stamps and empties | every value of T3's day() | the 8 stamps filled; empty never 0; known_at never after as_of; the stamper refuses a value beside a reason and a known_at after as_of |
| T5 Same bytes | day() of 17 Sep run twice | the same hash |
| T6 Levels | from T3 | the scale written into part 1 (a later edition) |

**Edition 2 results (5 Oct 2026, runner jobs 6857 and 6858, test roots work_DB2/opt/c13cons_<D>_<job>).**

| Test | Result |
|---|---|
| T3 rows text (every line after the banner) against the built part | 20 Jul: edition 2 9fca672bc41198af, the built part 9fca672bc41198af: SAME (4 coins of 20 Jul's roster not in 19 Jul's part computed by rule 17d). 17 Sep: a42b04f1a0f582c7 SAME (no 16 Sep part: the 48 coins' D-1 rows computed by rule 17d) |
| T4 stamps | 20 Jul: 224,640 rows stamped, 0 faults; 17 Sep: 216,000 rows, 0 faults; the stamper refused 2 of 2 planted faults: PASS |
| T5 same bytes | day() twice: 20 Jul f59759b1795037cb twice, 17 Sep 8ba9b3661304dbc9 twice: SAME. Rows digest (the manifest left out): 20 Jul a05665ba35ff8760, 17 Sep cfba0dae456e2e03; set beside edition 1's rows digest computed the old way (jobs 6859, 6860: hb/DB2.txt) |
| Breaks of rule 17 (20 Jul) | value read as float: CAUGHT (a crash, AttributeError: not counted case by case); stale inverted: CAUGHT; no D-1 minute end: CAUGHT |
| Measure | 20 Jul: 1.2 s (read 0.6 s, day() 0.6 s), peak 396 MB. 17 Sep: 94.8 s, of which 93.2 s computing the 48 coins' 23:59 rows of 16 Sep from cold packs, largest worker 4,629 MB. Edition 1: 23.0 GB (member peak; 17.6 GB the job) and about 60 s for 1.5 s of C8's own compute |
| T1 and T2 | edition 1's day() is imported unchanged: its T1 cases run the same code; T1 again through edition 2 and T2 (edges_check_v14 --card on this card) by runner job, results in hb/DB2.txt |

**Card edition 3 results: THE FAST PATH for an import-only edition (6 Oct 2026; runner jobs 8667 (20 Jul) and 8651 (21 Jul), both exit 0; first runs 8623, 8649, 8657).** Recipe, each run in its own process, workers 1, on the finals' inputs (volat_l0b/<D>/C13.tsv.gz and the day before's, and the packs of the final's own job: work_DB2/20260720/links_C8_7028, work_DB2/20260721/links_C8_7030_r2; on 20 Jul 4 coins' D-1 rows are computed from packs, rule 17d): run_day of the in-force edition, of the new wrapper, and of the new wrapper again; the rows digest is the build's T5 (the digest of run_day's rows, the manifest left out, day_build_v35 line 1719).

| Day | in-force | new | new again | rows | the final's recorded t5_hash | record |
|---|---|---|---|---|---|---|
| 20 Jul (job 8667) | dd4a4591e1e07c20 | dd4a4591e1e07c20 | dd4a4591e1e07c20 | 224,640 | dd4a4591e1e07c20 | EQUAL |
| 21 Jul (job 8651) | 057173aee162ba49 | 057173aee162ba49 | 057173aee162ba49 | 224,640 | 057173aee162ba49 | EQUAL |

Modules loaded by the new wrapper: prod_C8_v4, prod_C8_v3, prove_C8_v2 (when rule 17d computes) and prod_C13_v2 only. Measure (job 8667, 20 Jul): 1.5 s, peak 468 MB, as the in-force edition.
T1, T2, T3 and T4 are card edition 2's: every rule line is the same code.

INSTALL PASS C8 prod_C8_v4.py f817cb95dbaf5642 IMPORT FAST PATH PASS jobs 8667,8651

## Edition 4: its tests (CLK, 7 Oct 2026; job 9102, parts13_t_v1.py 3b38e160fa699f14, 20 Jul, workers 1)

- T1 (the edition against the one before): run_day on the final parts (C13 of 20 Jul r7 and 19 Jul r6, made by prod_C13_v2): the same rows as prod_C8_v4's.
- T2 (the reason and a planted break): on C13 v3's parts (job 8999's T5 files of 20 and 19 Jul) prod_C8_v4 refuses them (PartError), prod_C8_v5 reads them and gives the same rows; the planted break (the editions with a row not consulted) refuses them again: caught.
- T3 (the values): no value changes: T5 gives the body of the final part byte for byte.
- T4 (stamps): job 9102 (t4_speed_v2.py e640348e326d69be): every row of the T5 file through prod_C8_v5's stamp_rows(): 168,480 rows stamped, 0 refused.
- T5 (byte-identical to the final part, on C13 v3's parts): prod_C8_v5 written by l0b_write_v2, the banner line apart: 20 Jul eafc231a33bf9c53 = volat_l0b/20260720_r7/C8.tsv.gz (168,481 lines). The T5 file: work_CLK/speed/t5_9102/20260720/C8.tsv.gz.

INSTALL PASS C8 prod_C8_v5.py 5980ca1bc6cfc6a3 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9102
