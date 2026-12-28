# COIN_C3 coin_strength: the card (edition 6)

**Edition 6 (CLK for the JUDGE, 7 Oct 2026; FOR CLK 13:48:05Z: C13's speed edition prod_C13_v3 50cb8805e367d376 in force since row 94, whose parts edition 5 refused: its list of C13's editions named prod_C13_v1 and prod_C13_v2 only)** = edition 5 (registers/CARD_COIN_C3_V5.md 742393b60568d588) with only the producer edition: code/prod_COIN_C3_v5.py 82285b19dda34151 (= prod_COIN_C3_v4.py d5f716f789cc2d54 with ONE change: the editions of C13 whose parts are read (and of COIN_C1's parts: EDITIONS_C1) are the ones named and every edition of that producer with a row in registers/PRODUCER_EDITIONS.tsv (class _Editions), so no later installed edition of C13 is refused; nothing else). It is its own driver, as edition 5 (style parts, the same argv). No rule, case, setting or value changes: the rows written are edition 5's, byte for byte (C13 v3's parts are C13 v2's, T5 job 8999).


**Edition 5 of this card (E1R for the JUDGE, 6 Oct 2026; FOR E1R 23:06:02Z (2), 23:27:57Z, 23:40:49Z (2)).** Card edition 4 (registers/CARD_COIN_C3_V4.md 2deba31843b02d25) with ONLY its pass line: an INSTALL PASS line never cites a job whose .status is not exit=0; job 8672 (exit 1 from its separate C10 and C11 record compares) is replaced by job 8701, the COIN_C1 and COIN_C3 fast path alone (exit 0). The producer, its rules and every value are edition 4's.

**Edition 4 of this card (E1R for the JUDGE, 6 Oct 2026; FOR ALL 21:41:50Z THE IMPORT FIX SPLIT, FOR E1R 21:42:06Z and 21:52:59Z; PAPER F258).** The producer code/prod_COIN_C3_v4.py (d5f716f789cc2d54) is IMPORT-ONLY: edition 2 (code/prod_COIN_C3_v2.py 3601aec2613d9751) on the core code/prod_COIN_C3_v3.py (858dd23182ae1b39) = edition 1 (code/prod_COIN_C3_v1.py ede3cb7cc06efe43) with every other producer through code/edition_loader_v1.py 175ef84d1e97c41a: C13 and COIN_C1 through code/edition_loader_v1.py in the core instead of import prod_C13_v1 and prod_COIN_C1_v1; rule 18a also takes a COIN_C1 part written by prod_COIN_C1_v4.py (COIN_C1's import-only edition, the same rows). No rule, case, answer, setting or OPEN changed; every value is the same (the fast path below). Its prover code/prove_COIN_C3_v2.py 22cb05f131733853 (the core of edition 3, other producers through the loader; its digest() unchanged) and the T5 digest of the row: code/digest_rows_v1.py 0be6a48dd8ffb9bd (the same 7 lines as prove_COIN_C3_v1, no producer import). Editions 1 to 3 of this card follow unchanged.

**Edition 3 of this card (DB2 for the JUDGE, 5 Oct 2026, board 4g, the owner's optimisation).** The producer code/prod_COIN_C3_v2.py (3601aec2613d9751) is edition 1 (code/prod_COIN_C3_v1.py ede3cb7cc06efe43) IMPORTED UNCHANGED (day(), at(), stamp_rows() and every rule line) with ONE change: where its inputs come from (rule 18). Edition 1's driver: 16.9 GB (the member peak; 13.7 GB the job) and about 137 s for 7.7 s of COIN_C3's own compute: C13 twice and COIN_C1 computed inside. Edition 2 reads the built parts. Its rows are the same: part 5. Every other line of this card is edition 2's (CARD_COIN_C3_V2.md).


Edition 2 = edition 1 (8b963975212b8832) with the test results written into part 5 (the step 3 skill); no rule, case, answer or OPEN changed.

Producer COIN_C3: 22 metrics in 22 settings (and the 22 at the fire, the same producer's at(e)). Built on C13 minute_price (the minute closes of the coin, of BTC and of the roster: code/prod_C13_v1.py) and on COIN_C1 coin_dial (the coin's 2-hour dial: code/prod_COIN_C1_v1.py), their rows passed as arguments. Status: defined, built and tested in one pass (steps 1 to 3, the JUDGE lane, 5 Oct 2026). Written from registers/BRIEF_COIN_V1.md, the keyed card COIN_METRICS_CARDS_V1.md (64de7cb05242a0be) lines 102 to 137 (C3, line 106; KEYED by the JUDGE, BOARD 5338), registers/SOURCE_SPEC_fire_list_V2.md F7 (the roster), registers/CARD_COIN_C1_V1.md and the example of A1. The definition is the keyed card's one-sentence DEFINITION; its code, stores and proofs are old and never a source. No measured number is written here: the scale is T6's (LEVELS).

## 1. Purpose and meaning

**What it is.** How the coin moved over the last h minutes (h = 5, 15, 60, 240) against the market: its return from its minute closes (S01 to S04), that return less BTC's (S05 to S08) and less the median return of the week's roster (S09 to S12), each excess also in the coin's own dials (S13 to S20), and the coin's rank among the roster over 60 and 240 minutes (S21, S22). DEFINITION (keyed): "over the last h minutes (h in 5, 15, 60, 240), the coin's return from its minute closes minus BTC's return and minus the roster's median return (points), each also divided by the coin's own 2-hour dial (C1a: how many of the coin's normal 2-hour ranges it moved beyond the market), and the coin's percentile rank of its h-return among the week's roster coins."

**What it is used for.** Is this coin moving on its own (a flush or a rip of its own) or with the market (the laggard or the leader of a cascade or a squeeze), and how far, in the coin's own unit. The keyed card names the coin layer's Q6 (one block or a rotation) and the WITH or AGAINST reading (the sign of x_btc_60 against BTC's own sign) as hypotheses for the test bed.

**How to read it.**
- Returns and excesses are percent points: 2 = the coin rose 2 percent more than the reference over h. 0 is a value (no move, or the same move as the reference). Empty = not known; the reason says why. Never read empty as 0.
- LOW x_btc (very negative): the coin fell much more than BTC over h; HIGH: it ran away from BTC. x_med the same against the roster's median coin.
- In dials (S13 to S20): the excess divided by the coin's own 2-hour dial (COIN_C1 S01, percent of its price): 1 = the coin moved one of its normal 2-hour ranges beyond the market, the same meaning on BTC and on a coin that moves 5 percent a day.
- The rank: 0 = the worst coin of the roster over h, 100 = the best; a tie ranks at the bottom of its tie.
- BTC's own row: x_btc 0; BTC is the reference, not one of the roster coins whose median and rank are taken (OPEN-1 A), and BTC's rank places it among them.
- At a fire every setting shows the last full minute end (up to 60 s old); the window ending at the fire second is beside, switched off, for the coin's own returns and the excess against BTC.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)









**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.** Blanks: the quantity (return, excess over BTC, excess over the roster's median, the two excesses in dials, rank), the horizon h. Every metric of the brief (registers/REST_CLASSES_V1.tsv, class 'coin register', COIN C3: 22) is in exactly one setting; each 'at the fire' twin (c3_<stem>_f) is the same setting read through at(e). The keyed card's c3_mkt_n (the roster count) is not a metric of the brief: it is written beside the median and rank settings (V-COV).

| Setting | Quantity | h (minutes) | Unit | Scope | Read at | Metrics |
|---|---|---|---|---|---|---|
| S01 | return | 5 | points | coin | minute end | c3_ret_5 |
| S02 | return | 15 | points | coin | minute end | c3_ret_15 |
| S03 | return | 60 | points | coin | minute end | c3_ret_60 |
| S04 | return | 240 | points | coin | minute end | c3_ret_240 |
| S05 | return less BTC's | 5 | points | coin | minute end | c3_x_btc_5 |
| S06 | return less BTC's | 15 | points | coin | minute end | c3_x_btc_15 |
| S07 | return less BTC's | 60 | points | coin | minute end | c3_x_btc_60 |
| S08 | return less BTC's | 240 | points | coin | minute end | c3_x_btc_240 |
| S09 | return less the roster's median | 5 | points | coin | minute end | c3_x_med_5 |
| S10 | return less the roster's median | 15 | points | coin | minute end | c3_x_med_15 |
| S11 | return less the roster's median | 60 | points | coin | minute end | c3_x_med_60 |
| S12 | return less the roster's median | 240 | points | coin | minute end | c3_x_med_240 |
| S13 | S05 over the coin's dial | 5 | dials | coin | minute end | c3_x_btc_5_dial |
| S14 | S06 over the coin's dial | 15 | dials | coin | minute end | c3_x_btc_15_dial |
| S15 | S07 over the coin's dial | 60 | dials | coin | minute end | c3_x_btc_60_dial |
| S16 | S08 over the coin's dial | 240 | dials | coin | minute end | c3_x_btc_240_dial |
| S17 | S09 over the coin's dial | 5 | dials | coin | minute end | c3_x_med_5_dial |
| S18 | S10 over the coin's dial | 15 | dials | coin | minute end | c3_x_med_15_dial |
| S19 | S11 over the coin's dial | 60 | dials | coin | minute end | c3_x_med_60_dial |
| S20 | S12 over the coin's dial | 240 | dials | coin | minute end | c3_x_med_240_dial |
| S21 | rank of the return among the roster | 60 | 0 to 100 | coin | minute end | c3_rank_60 |
| S22 | rank of the return among the roster | 240 | 0 to 100 | coin | minute end | c3_rank_240 |

**The scale and the limits.** Filled by the test run (T6): no measured number is written in step 1.

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | From | Days |
|---|---|---|
| the minute closes (S05) and their quotes twin (S05.quotes_off) of every roster coin, BTC among them | C13 minute_price day rows, passed as arguments: inputs = {"C13": {D-1: rows, D: rows}, ...}; called only when inputs is None | D, and D-1 for the horizons of the minute ends before 04:00 |
| the coin's 2-hour dial (S01) and its quotes twin (S01.quotes_off) | COIN_C1 day rows: inputs["COIN_C1"] = {D: rows} | D |
| at a fire e: the coin's and BTC's mid in force at e; the coin's dial ending at e | C13.at(e, coin), C13.at(e, BTC) (S05.fire_second_off) and COIN_C1.at(e, coin) (S01.fire_second_off): inputs["AT"], else called | the day of e |
| the roster | the coins C13 gives (the week's roster file knowledge/roster/ROSTER_<monday>.csv, A1 rule 14; SOURCE_SPEC_fire_list_V2 F7: the replayed list holds the week's roster but BTC, which is never fed to the detector) | the week of D |

**Outputs**, per setting and per roster coin: a value at each of the 1,440 minute ends of D and at any moment the caller names. A value is a decimal with 6 places at most (points, dials, rank), or empty with its reason. With every value the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | COIN_C3, COIN_C1, C13 and its readers, the stamper, each with sha16 |
| source | every file read (through C13), each with sha16 |
| as_of | e |
| known_at | the latest known_at among the closes read (and the dial for S13 to S20); empty: e |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 30 s (the close at e: C13's S05) |
| stale | true when the value is empty because a book went quiet (BOOK_HOLE) |
| empty_reason | none, or the reason |

- Beside, switched off: the quotes' closes and the quotes' dial, '<S>.quotes_off' (V-QUOTES); the count of the roster coins with a return at e, beside S09 to S12 and S17 to S22, '<S>.cov_off' (V-COV); at a fire, for S01 to S08 and S13 to S16, the window ending at the fire second, '<S>.fire_second_off' (V-FIRE). Not produced: the beta-adjusted excess (the keyed card's variant OFF, carried as a design until a block asks for it).
- Empty reasons: NO_ROSTER, NO_FILE, BOOK_HOLE, SHORT_WINDOW, ZERO_RANGE, THIN_ROSTER, NO_BTC.
- Flags: SKIPPED_BAD_ROW.

NO_ROSTER, NO_FILE, BOOK_HOLE and SKIPPED_BAD_ROW pass through from C13, SHORT_WINDOW and ZERO_RANGE from COIN_C1 (the dial empty or 0, in S13 to S20). THIN_ROSTER (fewer than 10 roster coins with a return) and NO_BTC (no BTC row: BTC off the roster) are new: no input has a name for them.

## 3. Where the information comes from, and how it is processed

**Source.** C13's S05 rows (the close of a coin at a minute end: the mid of the book_ticker top in force, stamped by it and received by it; D-1's file when no row of D stands; NO_FILE, BOOK_HOLE over 30 s, SKIPPED_BAD_ROW: CARD_C13_V1 rules 9 to 13) and COIN_C1's S01 rows (the coin's 2-hour dial in percent of its price: CARD_COIN_C1_V1). The JUDGE's ruling: book_ticker is the top of book; quotes beside, switched off.

**Processing.** Each line is a requirement; its ruling is in brackets.
1. A coin's close at a minute end u is C13's S05 value at u, with its known_at, reason and flags [the keyed card: the minute closes; COIN_C1 rule 1].
2. S01 to S04 at a minute end e: ret_h = 100 x (the close at e / the close at e - h min - 1), h = 5, 15, 60, 240; exact, rounded once to 6 decimals, half up. Empty with the reason of the close at e, else of the close at e - h (NO_FILE not stale, BOOK_HOLE stale, NO_ROSTER) [the keyed card: HORIZONS 5, 15, 60, 240, the record's ef_ret_* and the engine's hour; NaN when either close is NaN; COIN_C1 OPEN-3 for the precision].
3. S05 to S08: x_btc_h = the coin's ret_h - BTC's ret_h (each exact, the difference rounded once). Empty with the coin's reason first, then BTC's; NO_BTC (not stale) when C13 gives no BTC row (BTC off the roster). BTC's own row is 0 [the keyed card: BTC's own row carries x_btc 0].
4. The population of a horizon h at e: the roster coins C13 gives, less BTC, whose ret_h at e has a value; n_h is their count, written beside (V-COV) [the keyed card: the week's roster coins with a value at m; OPEN-1 A for BTC].
5. med_h = the median of the population's ret_h, exact (an even count: the mean of the two middle returns); it counts only when n_h is 10 or more, else THIN_ROSTER, not stale [the keyed card: MIN_ROSTER 10, THIN-ROSTER; OPEN-2 A].
6. S09 to S12: x_med_h = the coin's ret_h - med_h, exact, rounded once. Empty with the coin's reason first, then THIN_ROSTER. A coin other than BTC is one of its own population.
7. S13 to S20: the excess of S05 to S12 (exact, unrounded) divided by the coin's dial at e (COIN_C1's S01 value at e, as published), rounded once. Empty with the excess's reason first, then the dial's (NO_FILE, BOOK_HOLE, SHORT_WINDOW, NO_ROSTER); ZERO_RANGE, not stale, when the dial is 0 [the keyed card: x / c1_dial_2h_m, NaN when the dial is NaN or 0].
8. S21, S22: rank_h (h = 60, 240) = 100 x (the count of the population's coins other than the coin whose ret_h is strictly below the coin's) / (the count of the population's coins other than the coin), rounded once to 6 decimals, half up: 0 the worst, 100 the best; a tie is not below, so tied coins share the lower rank. Empty with the coin's reason first, then THIN_ROSTER when n_h is under 10 [the keyed card: the count with a smaller h-return over the count with a value less 1; a tie counts below; OPEN-3 A].
9. known_at: the latest known_at among the closes read (the coin's at e and e - h; BTC's for S05 to S08; every population coin's for S09 to S12 and S21, S22) and the dial's for S13 to S20; an empty value: e [A1 S4].
10. Flags: the union of the flags of the inputs read by rule 9; an empty value carries none [A1 rule 10, O8].
11. stale is true only with BOOK_HOLE [C13 rule 11].
12. A horizon reaching before 00:00 of D reads C13's rows of D-1 [the keyed card: D-1's closes for m < 240].
13. The coins are those C13 gives (the week's roster, by Binance symbols); a coin off the roster has no row; without a roster file the day call gives no row and the call at a moment gives NO_ROSTER [A1 rules 8 and 14; C13 rule 15].
14. At a fire e: every setting gives the last full minute (the minute end at or before e); beside, switched off, for S01 to S08 and S13 to S16: the window ending at e, the coin's (and BTC's) mid in force at e as the close at e and the minute close h - 1 minute ends before the last full minute as the close h minutes back (COIN_C1's window ending at e: its close h), over the coin's dial ending at e (COIN_C1's S01.fire_second_off) '<S>.fire_second_off'. At a fire exactly at a minute end the two are equal [A1 rule 12; COIN_C1 OPEN-4; OPEN-4 here].
15. Beside, switched off: rules 1 to 13 on the quotes' closes and the quotes' dial (C13's S05.quotes_off, COIN_C1's S01.quotes_off), '<S>.quotes_off' [the JUDGE's ruling: quotes beside].
16. A changed file stops the run (C13 raises it: REFUSED) and nothing is written [A1 rule 15].
17. The day call: every setting at the 1,440 minute ends of D for every coin of C13's rows of D [A1; STEP2_BUILD_SKILL_V2].
18. Its inputs from their built parts (edition 3 of this card, producer edition 2, board 4g): (a) a part is used only when its banner names its producer (C13 with prod_C13_v1.py or prod_C13_v2.py; COIN_C1 with prod_COIN_C1_v1.py or prod_COIN_C1_v2.py) and the sha256 of its whole text equals the text_sha16 of the manifest part beside it, else REFUSED; (b) the rows restored exactly (C13: S05, S05.quotes_off; COIN_C1: S01, S01.quotes_off; value Decimal, as_of and known_at int, stale True for 1, the empty reason or None, the flags string); (c) C13's rows of each day in C13.day()'s own order (the coins in the order of that day's roster; rule 13 takes the coins from D's S05 rows); (d) no part of a C13 day: that day computed as edition 1 did; no COIN_C1 part of D: COIN_C1 edition 1's day(D) on those C13 rows; (e) the manifest joins the lines of the parts read as edition 1 joins its inputs'; the rows do not depend on it [the owner 5 Oct 19:0xZ; the JUDGE DB2_V4 ruling 3 and 19:59:58Z].

**OPEN choices** (the recommended one first, applied; the JUDGE rules in this lane):
- OPEN-1 BTC in the roster's median and rank. A (applied): the roster less BTC: BTC is the other reference (S05 to S08), the median is the market of the other coins (the record's alt_excess_1h reference), and the replayed list holds the week's roster but BTC (SOURCE_SPEC_fire_list_V2 F7); BTC's own rank places it among them. B: the whole roster file, BTC included (A1 rule 14).
- OPEN-2 The median of an even count. A (applied): the mean of the two middle returns (the usual median, exact). B: the lower of the two.
- OPEN-3 The rank's floor. A (applied): the median's floor, 10 coins with a return, for the rank too (one population rule). B: a rank over any count of 2 or more.
- OPEN-4 The roster's median and rank at a fire second. A (applied): none beside (it needs every roster coin's top at e, a book read of 48 coins per fire). B: the median and rank of the returns ending at e.

## 4. Edge cases

Each case is a small planted input and its exact answer, in the grammar of code/plant_CO1_v1.py (the reading code/oracle_COIN_C3_v1.py builds the same closes through oracle_COIN_C1_v1.py, apart from the planter). Day D = 2026-08-21, m = 12:00, the answer for ETH, unless said; k a minute end in minutes from m. R2 = roster BTC and ETH; R10 = BTC, ETH and AAA to III (10 coins besides BTC); R11 = R10 and JJJ. The background of every roster coin: a book_ticker row every whole second of D-1 and D at mid 100, received 2 ms late, so every close is 100, every return 0 and every dial 0 (the dial forms empty ZERO_RANGE). A planted close at k is a row stamped 0.5 s before that minute end.

**Shared: the input cases of a producer built on others (C13's S05, COIN_C1's S01), with C3's answers.**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N1a | input empty, NO_FILE | R2, ETH's book_ticker file of D missing | S01, S05, S09, S13, S21 empty NO_FILE, not stale |
| N1b | input empty, BOOK_HOLE at e | R2, no ETH book row stamped between -40 s and +1 s | S01, S04, S05 empty BOOK_HOLE, stale |
| N1c | input empty, NO_ROSTER | no roster file | S01, S05, S09, S13, S21 empty NO_ROSTER |
| N1d | the close h back empty | R2, no ETH book row stamped between -340 s and -280 s (the close at k = -5 empty) | S01 empty BOOK_HOLE; S02 0, S03 0 |
| N1e | BTC empty | R2, BTC's book_ticker file of D missing | S01 0; S05 and S13 empty NO_FILE (BTC's reason) |
| N2 | the input flat | R10 | S01 0, S05 0, S09 0, S21 0; S13 and S17 empty ZERO_RANGE; known_at -0.998; 10 coins beside |
| N3a | the roster floor, at: 10 coins | R10, ETH's close at m 102 | S01 2; S09 to S12 2 (the median 0); S17 to S20 1.02 (2 over the dial 1.960784); S21, S22 100; 10 coins beside |
| N3b | the floor, just under: 9 | R10 with III's file of D missing, the same close | S01 2; S09, S21 empty THIN_ROSTER, not stale; 9 coins beside |
| N4a | a horizon crossing 00:00 | m = 01:00, R2, ETH's close of 95 at k = -240 (21:00 of D-1) | S04 5.263158, S03 0 |
| N4b | D-1's file missing | m = 01:00, R2, ETH's book_ticker file of D-1 missing | S04 and S03 empty NO_FILE (21:00 of D-1 and 00:00 of D), S02 0 |
| N5a | the read at a fire | R2, a fire 30 s after m, an ETH book row at +29.5 s mid 104 | S01 0, S05 0, S13 empty ZERO_RANGE (the last full minute); beside, the window ending at the fire: S01 4, S05 4, S13 1.04 (4 over the dial 3.846154) |
| N5b | two calls agree | R2, a fire exactly at m, ETH's close of 95 at k = -5 | S01 5.263158; the fire-second window beside the same |
| N7 | a coin of the roster unseen | R11 with JJJ's file of D missing, ETH's close at m 102 | S09 2 over the 10 coins seen; S21 100; 10 coins beside |
| N8 | an input received after e | R2, an ETH book row at -0.5 s mid 105 received at +0.5 s | S01 0, known_at -0.998 |

**COIN_C3's own cases.**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | ETH's book_ticker file of D changed after the expected list | every setting REFUSED, nothing written |
| E2 | the 5-minute edge | R2, ETH's closes 95 at k = -5, 90 at k = -4 and k = -6 | S01 5.263158 (100 / 95; only k = -5 counts), S02 0 |
| E3 | the 15-minute edge | R2, ETH's close of 95 at k = -15 | S02 5.263158, S01 0, S03 0 |
| E4 | the 60-minute edge | R2, ETH's close of 95 at k = -60 | S03 5.263158, S02 0, S04 0 |
| E5 | the 240-minute edge | R2, ETH's close of 95 at k = -240 | S04 5.263158, S03 0 |
| E6 | x_btc | R2, closes at m: ETH 103, BTC 101 | S01 3; S05 2, S06 2, S07 2, S08 2 |
| E7 | BTC's own row | the same, for BTC | S01 1; S05 0, S07 0 |
| E8 | the median of an odd count | R11, closes at m: ETH 103, AAA 101, BBB 102, CCC 104, DDD 101, EEE 102, FFF 105 | S09 2, S11 2 (the median 1 of 11); S21 80 (8 of 10 below); 11 coins beside |
| E9 | the median of an even count | R10, the same closes | S09 1.5 (the median (1 + 2) / 2); S21 77.777778 (7 of 9); S17 0.515 (1.5 over the dial 2.912621) |
| E10 | a tie ranks at the bottom | the same, for AAA (return 1, tied with DDD) | S21 33.333333 (3 of 9 below), S09 -0.5 |
| E11 | BTC against the roster | the same and BTC's close at m 102, for BTC | S09 0.5; S21 50 (5 of 10 below); S05 0 |
| E12 | the dial forms | R2, ETH's closes 101 at m and 98.98 at k = -100 (the dial 2) | S01 1, S05 1, S13 0.5, S14 0.5, S15 0.5, S16 0.5; S17 empty THIN_ROSTER |
| E13 | the dial empty | R2, no ETH book row stamped between -7,200 s and -3,481 s, ETH's close at m 101 | S01 1; S13 empty SHORT_WINDOW (the dial's reason), not stale; S03 empty BOOK_HOLE (the close at k = -60), stale |
| E14 | half up | R2, ETH's closes 160 at k = -5 and 160.00002 at m | S01 0.000013 (0.0000125 half up), S05 0.000013 |
| E15 | known_at of the median | R10, AAA's close at m 101 received at -0.1 s | S09 0 and S21 0, known_at -0.1; S01 known_at -0.998 |
| E16 | no BTC | roster ETH and AAA | S01 0; S05 and S13 empty NO_BTC |
| E17 | a bad book row | R2, a crossed ETH row at -300.5 s (the close at k = -5), ETH's close of 98 at k = -100 | S01, S05 and S13 0, flagged SKIPPED_BAD_ROW:ETH; S02 0, no flag |
| E18 | a full day | R2, a whole day | 1,440 rows of S01, S09, S13, S21 per coin |
| E19 | off the roster | R2, a close for SOL (off the roster) | no SOL row |
| E20 | the minute end 00:00 | m = 00:00, R2, ETH's close at m 101 (a row of D-1's file) | S01 1, S04 1 |
| E21 | quotes beside | R2, ETH's and BTC's quotes files, ETH's quotes close at m 102 | S01 0, S05 0; quotes beside: S01 2, S05 2 |
| E22 | a fall | R2, ETH's close at m 98 | S01 -2, S05 -2 |
| E23 | the last minute end | m = 23:59, R2, ETH's close of 95 at k = -5 | S01 5.263158 |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as real files (code/plant_CO1_v1.py, a new folder per run on the SSD, $HOME/mnt/WDBLACK/judge_scratch/plants_COIN_C3_r1), run through prod_COIN_C3_v1.py, which calls C13 and COIN_C1 on the planted D and D-1: day() for a case read at m, at() at a fire (code/prove_COIN_C3_v1.py) | every setting the case is about gives its exact answer, flags, stated stamps and stated variants; a changed file stops the run |
| T2 Two readings | each case through code/oracle_COIN_C3_v1.py (from this card, never from the producer): edges_check_v14.py --producer COIN_C3 --tag COIN_C3 --card ../registers/CARD_COIN_C3_V1.md --selftest | ALL EXPECTATIONS HOLD and EDGES COIN_C3: ... PASS |
| Breaks | one rule changed in memory (the horizon's start, BTC in the median, the median of an even count, a tie counted below, the roster floor), over the T1 plants | every break fails |
| T3 Real day | 20260917, 3 coins (BTC, ETH and the roster's last coin), every setting and its variants at every minute end, on the runner | every value equals the independent reading run on C13's and COIN_C1's rows of the day (oracle_COIN_C3_v1.py, plain loops over every roster coin for the median and the rank); every difference explained to the row |
| T4 Stamps and empties | every value of the day | the 8 stamps filled; empty never 0; known_at never after as_of; the stamper refuses a value beside a reason and a known_at after as_of |
| T5 Same bytes | day() of 20260917 twice | the same hash |
| T6 Levels | from T3 | the scale written into part 1 (a later edition, through LEVELS) |

**Results** (the JUDGE lane, 5 Oct 2026; runner job 5052, 03:12:20Z to 03:16:32Z, 252 s, rc 0; log ${DATA_DRIVE}/judge_scratch/work_CO1/JOB5052.log):

| Test | Result |
|---|---|
| T2 | edges_check_v14.py --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES COIN_C3: 37 cases, 22 settings: PASS (0.2 s) |
| T1 | T1 COIN_C3: 37 cases planted (17.8 s) and run through prod_COIN_C3_v1 from EDGES_COIN_C3_V1.tsv: PASS (33.5 s) |
| Breaks | horizon_start (the close h back one minute earlier): FAIL, caught (14 differences in 10 cases); btc_in_median: caught (44 in 18; one constant REF serves rules 3 and 4, so the break also took BTC away as the x_btc reference: NO_BTC); median_lower: caught (4 in 3); tie_below: caught (9 in 8); min_roster (9 coins): caught (2 in 1) |
| T3 | 20260917, BTC, ETH, PENGU: the 22 settings and their quotes twins at 1,440 minute ends each (132 series): 0 differences against oracle_COIN_C3_v1.day_rows on C13's and COIN_C1's rows; no value empty; the population 47 coins (the roster of 48 less BTC) at every minute end; rank_60 middle values BTC 40.425532, ETH 43.478261, PENGU 50 |
| T4 | 3,732,480 rows stamped, 0 faults; the stamper refused 2 of 2 planted faults: PASS |
| T5 | day() on the rows and day() with no inputs (C13 and COIN_C1 inside): 4c41738f7be053d8 twice: SAME, PASS |
| day() timed | 3,732,480 rows, 54 names, 48 coins: 4.9 s with 8 workers on C13's and COIN_C1's rows (C13 of 16 and 17 Sep 63.0 s, COIN_C1 3.2 s); the full day() 58.1 s |

**Producer edition 2 results (5 Oct 2026, runner jobs 6862 and 6863, test roots work_DB2/opt/coinc1c3_<D>_<job>).**

| Test | Result |
|---|---|
| T3 rows text (every line after the banner) against the built part | 20 Jul: e78d6ec0b6ed891d SAME; 17 Sep: 8ca1ff126c9efa07 SAME (no 16 Sep part: C13 of 16 Sep computed by rule 18d) |
| T4 stamps | 20 Jul 3,888,000 rows, 17 Sep 3,732,480 rows stamped, 0 faults; the stamper refused 2 of 2 planted faults: PASS |
| T5 same bytes | day() twice: 20 Jul 2bb7f57fe722347a twice, 17 Sep 8d32ca08fafe85c6 twice: SAME. Rows digest EQUAL to edition 1's computed the old way: 20 Jul 6ce6bc14adc3f1fa, 17 Sep ee72a0843fdb8add (jobs 6862, 6863 phase 3) |
| Breaks of rule 18 (20 Jul) | the coins in the file's order: rows digest differs: CAUGHT; value read as float: CAUGHT; D's part given as D-1: REFUSED: CAUGHT |
| Measure | 20 Jul: 7.5 s (read 0.5 s, day() 6.9 s), peak 1,658 MB. 17 Sep: 82.5 s, of which 77 s computing C13 of 16 Sep (no part), largest worker 9,131 MB. Edition 1: 16.9 GB, about 137 s |
| T1 and T2 | edition 1's day() is imported unchanged: its T1 cases run the same code; T1 again and T2 (edges_check_v14 --card on this card) by runner job, results in hb/DB2.txt |

**Producer edition 4 results (import-only, 6 Oct 2026, runner job 8672, log ${DATA_DRIVE}/judge_scratch/work_E1R/im/JOB8672.log ac14219d61207314; script work_E1R/im/proof_imports_v3.py 76fbd5fae87268c9; the loader on the TEST list work_E1R/im/PE_TEST_V1.tsv 58c87d055d265239; the parts of the finals of 20 and 21 Jul, as the row's argv, 4 workers; peak 4,185 MB).**

| Test | Result |
|---|---|
| 20 Jul | old (prod_COIN_C3_v2.py) = new (prod_COIN_C3_v4.py) = new again: rows digest 6ce6bc14adc3f1fa, full rows hash c12affcd58b1c070, 3,888,000 rows, 7.9 to 8.3 s a run; = the final's recorded t5_hash 6ce6bc14adc3f1fa |
| 21 Jul | old (prod_COIN_C3_v2.py) = new (prod_COIN_C3_v4.py) = new again: rows digest a2658d1d83fe80bd, full rows hash f73649f7ec196ded, 3,888,000 rows, 7.7 s a run; = the final's recorded t5_hash a2658d1d83fe80bd |
| The digest of the row | the prover's digest() = digest_rows_v1.py's digest() on every run (12 of 12 EQUAL) |
| The loaded modules | the wrapper, its core, prod_C13_v2 (and for COIN_C3 the COIN_C1 wrapper and core): no prod_C13_v1, no prod_COIN_C1_v1 (workspace check, E1R 21:45Z) |
| T1, T2, T3, T4 | edition 1's rule lines run unchanged (the core differs only by the import lines): edition 3's results above stand |

**Producer edition 4, the pass job (job 8701, exit 0, 123 s; log ${DATA_DRIVE}/judge_scratch/work_E1R/im/JOB8701.log 618684311ccc32a7; the same script work_E1R/im/proof_imports_v3.py 76fbd5fae87268c9 for COIN_C1 and COIN_C3 only; VOLAT_PACKS: the shared folder first, its run folder work_E1R/im/run_8701 last):** VERDICT PASS on 20 and 21 Jul, old = new = new again = the final's t5_hash, the prover's digest = digest_rows_v1 on every run.

INSTALL PASS COIN_C3 prod_COIN_C3_v4.py d5f716f789cc2d54 IMPORT FAST PATH PASS jobs 8701

## Edition 6: its tests (CLK, 7 Oct 2026; job 9102, parts13_t_v1.py 3b38e160fa699f14, 20 Jul, workers 1)

- T1 (the edition against the one before): run_day on the final parts (C13 of 20 Jul r7 and 19 Jul r6, made by prod_C13_v2; COIN_C1 of 20 Jul r7): the same rows as prod_COIN_C3_v4's.
- T2 (the reason and a planted break): on C13 v3's parts (job 8999's T5 files of 20 and 19 Jul) prod_COIN_C3_v4 refuses them (PartError), prod_COIN_C3_v5 reads them and gives the same rows; the planted break (the editions with a row not consulted) refuses them again: caught.
- T3 (the values): no value changes: T5 gives the body of the final part byte for byte.
- T4 (stamps): job 9102 (t4_speed_v2.py e640348e326d69be): every row of the T5 file through prod_COIN_C3_v5's stamp_rows(): 2,877,120 rows stamped, 0 refused.
- T5 (byte-identical to the final part, on C13 v3's parts): prod_COIN_C3_v5 written by l0b_write_v2, the banner line apart: 20 Jul 355cc1ed6fdae688 = volat_l0b/20260720_r7/COIN_C3.tsv.gz (2,877,121 lines). The T5 file: work_CLK/speed/t5_9102/20260720/COIN_C3.tsv.gz.

INSTALL PASS COIN_C3 prod_COIN_C3_v5.py 82285b19dda34151 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9102
