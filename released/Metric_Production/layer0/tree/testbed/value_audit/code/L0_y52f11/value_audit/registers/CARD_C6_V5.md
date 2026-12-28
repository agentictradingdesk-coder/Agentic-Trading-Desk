# C6 market_motion: the card (edition 5)

**Edition 5 (CLK for the JUDGE, 7 Oct 2026; board spC; FOR CLK 13:23:53Z SPEED C6: the same values; C7 read, not computed again; FOR CLK 14:05:59Z: with its readers)** = edition 4 (registers/CARD_C6_V4.md 14e8e4f75b954c8c) with only the producer edition and the way it is run: code/prod_C6_v5.py c4ba277f91dd6372 (= work_CLK/speed/c6/prod_C6_v4.py 5a1774d9b7116f73, never installed, plus ONE line V1, V2, C7 = V3.V1, V3.V2, V3.C7: edition 3's names for its readers; fill_LV5_v10.py, PREP_LVF_C4C6, reads LOAD('C6').V1 and edition 4 alone would stop it), a cut edition (the build's style 'parts', as prod_C8_v4 reads C13's parts): prod_C6_v3.py imported whole, and rule 10's C7 rows (S04 dial_15m, S07 dial_2h and their .quotes_off) read from C7's BUILT PART of the day (a part counts only when its banner names producer C7 and an edition of C7 with a row of registers/PRODUCER_EDITIONS.tsv, and the sha256 of its text equals the text_sha16 of its manifest part; every field restored as C7 gave it: value Decimal of the text written); with no part, C7 computed as edition 4 did. Edition 4 computed C7 again inside the C6 job (prod_C6_v2 calls prod_C7_v1.day(D, workers=8) when no inputs are given: C7's whole pool beside C6's). run_day(D, part_C7, packs_new, workers) is its entry; needs C7. No rule, case, setting or value changes: the rows written are edition 4's, byte for byte; only the part's line in the manifest replaces C7's manifest text.


Edition 4 (P1B for the JUDGE lane, 5 Oct 2026) = edition 3 (02e699bd95109bbe) with the four label floors of the owner's ruling 7 (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100; DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52 rows 5 to 8, K): S09 pos_top and S10 pos_bottom, RULED 0.9 and 0.1 (E1_LABEL_DIALS_V2.json e869d81d911e965b), S11 hot_heat and S12 hot_dial_2h, the TOP 10 percent rules re-measured on the built days, the old values never carried (rules 19 to 21; O13 and O14 new; edition 3's line on the floors corrected: the record gives all four); 22 floor cases E100 to E121 and the floor answers of E1, E28 and E50 (EDGES_C6_V4.tsv), the producer prod_C6_v3.py, the reading oracle_C6_v5.py, the prover prove_C6_v4.py and the results (part 5). S01 to S08 unchanged.

Producer C6: 12 metrics in 12 settings (S09 to S12 since edition 4). Stream: book_ticker (Binance USDT-margined futures, Binance's own top of the book, through Tardis), read through code/prod_reader_book_ticker_v2.py; the quotes stream beside, switched off, through code/prod_reader_quotes_v2.py (the JUDGE's ruling on O1 of SOURCE_SPEC_book_ticker_V2.md: book_ticker is the top of the book for C6, quotes beside). Built on: C7 market_dial for S07 heat (code/prod_C7_v1.py, registers/CARD_C7_V2.md: passed its step 3 on 5 Oct 2026), C7's rows taken as an argument. Status: defined, built and tested (the JUDGE lane, 5 Oct 2026; edition 4 by P1B; part 5). Edition 3 = edition 2 (6c64b952d503c2d6) with S07 heat built on C7: rule 10 said in full (O7 A applied; O11 and O12 new, ruled by the JUDGE), the heat cases N1a to N8 and E90 to E95 and the S07 answers of E9, E28, E48 and E75 (part 4, EDGES_C6_V3.tsv), the producer prod_C6_v2.py, the scale of S07 and the test results (parts 1 and 5); S01 to S06 and S08 unchanged. Edition 2 = edition 1 (f7806fd42fd84b08) with rule 6 said exactly as built and read (the exact quotient first, then 1.4826), the scale measured on 17 Sep (part 1) and the test results (part 5); no value changed. Written from registers/BRIEF_C6_V1.md (its section 6 ignored; registry PRODUCER_REGISTRY_V4.tsv@a89929017940c642), registers/SOURCE_SPEC_book_ticker_V2.md (F and Q ids), the example of A1 (registers/CARD_A1_V3.md) and C4's card (registers/CARD_C4_V2.md: its rules 1 to 5 of the top in force, the known rule and the files are C4's, cited as "C4 rule n"). The brief names heat and persist_h "by name only: to check": the record's one-line meanings are below; what they leave open is OPEN in part 3, ruled by the JUDGE (recommended option applied, the other beside where it is a number).

## 1. Purpose and meaning

**What it is.** How BTC is moving now, against its own last hours: its 30-minute move in units of its own volatility (vel), how that changed in 30 minutes (accel) and how unusual the change is (accel_z); how far its price is stretched from its 6-hour path (stretch_z), where it sits in its 6-hour range (pos_6h) and how long ago it made its 6-hour low (run_min); and two market readings: how hot the last 15 minutes are against the 2-hour swing (heat, from C7's dials) and how long a roster coin has stayed pinned at either end of the 24-hour ranking (persist_h). The price is the mid of BTC's top of the book, (best bid + best ask) / 2.

**What it is used for.** Is BTC's push speeding up or dying, is the price stretched or at an edge of its range, has the low just been made; is the market hot; is some coin pinned at an extreme. Nothing is built on it yet.

**How to read it.**
- vel (S01): the 30-minute log return over the 6-hour volatility scaled to 30 minutes: +1 = a rise of one typical 30-minute move. accel (S02) = vel now less vel 30 minutes ago: + = speeding up upward or slowing a fall.
- accel_z (S03) and stretch_z (S04) are robust z scores: (now less the median of the last 6 hours, sampled every minute) over 1.4826 x the median absolute deviation. 0 = at the 6-hour middle; +2 = unusually high.
- pos_6h (S05): 0 = at the 6-hour low, 1 = at the high. run_min (S06): minutes since the price was last at its 6-hour low; 0 = at the low now; 360 = the low is the window's first second.
- persist_h (S08): hours, at most 24: the longest any roster coin has stayed, minute end after minute end, among the top or the bottom tenth of the coins ranked by their 24-hour return.
- heat (S07): C7's dial_15m over its dial_2h at the same minute end (percent over percent): 1 = the market's 15-minute range equals its 2-hour range (the whole 2-hour swing came in the last 15 minutes); 0.25 = a quarter of it; 0 = the last 15 minutes did not move while the 2 hours did. A coin's 15 minutes lie inside its 2 hours, so heat is at most 1 when the same coins are counted in both dials; it goes above 1 only when a coin counted in the 15 minutes is out of the 2 hours (C7 rule 1, case N7).
- Empty is never 0: NO_MOVE when the base did not move (no volatility, no spread of the samples, no range), TOP_HOLE when the top was not known through the window, NO_FILE when a file is missing, FEW_COINS when fewer than 10 coins can be ranked; heat takes C7's reason (NO_ROSTER, NO_FILE, TOP_HOLE, ALL_COINS_EMPTY) when a dial is empty, is NO_MOVE when dial_2h is 0 and NO_INPUT when C7 gives no row of a dial at the minute end.
- At a fire, S01 to S06 read the window ending at the fire; S07 and S08 show the last full minute, the fire second beside.
- Values are rounded once to 6 decimals and written without trailing zeros.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)





















**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.** Every metric of the brief is in exactly one setting.

| Setting | Kind | Window | Samples | Scope | Read at | Metrics |
|---|---|---|---|---|---|---|
| S01 | momentum z | 1,800 s return over the 21,600 s volatility | 1 s | BTC | fire second | vel |
| S02 | momentum change | S01 now less S01 1,800 s before (23,400 s) | 1 s | BTC | fire second | accel |
| S03 | robust z of S02 | S02 at 361 samples 60 s apart (45,000 s) | 60 s | BTC | fire second | accel_z |
| S04 | robust z of the mid | the mid at 361 samples 60 s apart (21,600 s) | 60 s | BTC | fire second | stretch_z |
| S05 | position in the range | the high and low of 21,601 samples (21,600 s) | 1 s | BTC | fire second | pos_6h |
| S06 | time since the low | the last sample at the low (21,600 s) | 1 s | BTC | fire second | run_min |
| S07 | dial ratio | C7 dial_15m over C7 dial_2h | minute | market | minute end | heat |
| S08 | longest stay at an extreme | the top and bottom tenth of the 24 h ranking, 1,440 minute ends | 60 s | roster coins | minute end | persist_h |
| S09 | label floor, RULED | none: 0.9 | none | market | minute end | pos_top |
| S10 | label floor, RULED | none: 0.1 | none | market | minute end | pos_bottom |
| S11 | label floor, TOP 10 percent | S07 heat at the minute ends of the 62 days before D (5,356,800 s), from the built days | 60 s | market | minute end | hot_heat |
| S12 | label floor, TOP 10 percent | C7's S07 dial_2h at the minute ends of the 62 days before D, from the built days | 60 s | market | minute end | hot_dial_2h |

**The scale and the limits** (T6, measured on 17 Sep 2026 by prod_C6_v1 at every minute end, job 5031).

| Setting | Values | 5th / 50th / 95th percentile | Lowest to highest |
|---|---|---|---|
| S01 vel | 1,440 | -1.883 / -0.029 / 2.032 | -4.039 to 5.816 |
| S02 accel | 1,440 | -3.362 / -0.071 / 3.395 | -7.036 to 7.875 |
| S03 accel_z | 1,440 | -2.091 / 0 / 2.417 | -6.404 to 5.412 |
| S04 stretch_z | 1,440 | -1.785 / 0.220 / 2.376 | -3.428 to 4.546 |
| S05 pos_6h | 1,440 | 0.093 / 0.573 / 0.929 | 0 to 1 |
| S06 run_min | 1,440 | 9.45 / 248.93 / 358.5 | 0 to 360 |
| S07 heat (prod_C6_v2 on prod_C7_v1's rows, job 5091) | 1,440 | 0.217 / 0.318 / 0.526 | 0.152 to 0.733 |
| S08 persist_h, hours | 1,440 | 8.83 / 15.93 / 24 | 7.63 to 24 |
| S09 pos_top (prod_C6_v3, job 6013) | 1,440 | 0.9 / 0.9 / 0.9 | 0.9 to 0.9 |
| S10 pos_bottom | 1,440 | 0.1 / 0.1 / 0.1 | 0.1 to 0.1 |
| S11 hot_heat, S12 hot_dial_2h | 0 | empty NO_HISTORY at 1,440 of 1,440 (1 of the 62 days before 17 Sep built) | |

- No book_ticker value of 17 Sep is empty. The quotes beside are empty TOP_HOLE at 2 to 392 minutes (S03's 45,000 s windows catch most of quotes' silences) and FEW_COINS at 1 minute (S08): book_ticker is the live stream.
- persist_h is high on a normal day: its middle is 15.9 hours, and at 5 percent of the minutes a coin had been pinned the whole 24 hours (the cap); the readers cut its fifths.

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | File | Days read |
|---|---|---|
| BTC's top of the book | book_ticker_BTCUSDT_<YYYY-MM-DD>.csv.gz | D and D-1 (D-2 when no row of D-1's file is in force at a window's first moment, C4 rule 5) |
| each roster coin's top (S08) | book_ticker_<SYMBOL>_<YYYY-MM-DD>.csv.gz | D, D-1 and D-2 (a 24 h return at a minute end of D-1) |
| beside: the top Tardis rebuilds from the depth stream | quotes_<SYMBOL>_<YYYY-MM-DD>.csv.gz | the same |
| roster | knowledge/roster/ROSTER_<monday>.csv | the week of D (S08) |
| C7's dial_15m (S04) and dial_2h (S07), each with its quotes beside (.quotes_off) and at a fire its window ending at e (.fire_second_off) | C7's day rows of D as an argument: day(D, inputs={'C7': {D: rows}, 'manifest': text}); at a fire C7's at(e) rows: at(e, coin, inputs={'C7at': rows, 'manifest': text}); prod_C7_v1 is called only when inputs is None (STEP2_BUILD_SKILL_V3) | D |
| the built days (S11, S12) | C6's S07 rows of <l0b>/<day>/C6.tsv.gz and C7's S07 rows of <l0b>/<day>/C7.tsv.gz, each with its parts/<P>.manifest.tsv (the one writer's files, l0b_write_v1.py 6f2f1dbd37ef68f7); l0b = inputs['l0b'], else VOLAT_L0B, else ${DATA_DRIVE}/volat_l0b | D-62 to D-1 |
| the moment e | given by the caller (a fire second) | |

Store: Expansion disk, volat_archive/pulled_20260910_eramap/tardis/binance-futures (paths_v1.STORE). The built days are read for S11 and S12 only (rule 21b). No trades, liquidation or book_snapshot_25 file is read.

**Outputs**, per setting:
- For BTC (S01 to S06) or the market (S07, S08): a value at each of the 1,440 minute ends of D (00:00 to 23:59) and at any moment the caller names: a decimal rounded once to 6 places and written without trailing zeros, or empty with its reason.
- With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | C6, its two readers, the stamper and the settings file, each with sha16 |
| source | every file read, each with sha16 (the day's manifest) |
| as_of | e |
| known_at | the latest arrival among the rows in force at the samples the value reads (rule 14); S09, S10: e; S11, S12: the latest known_at of the built rows counted (rule 21f); for an empty value, e |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 30 s: the oldest top a known sample allows (C4 rule 3) |
| stale | true when the value is empty because the top went silent (TOP_HOLE) |
| empty_reason | none, or the reason |

- Beside, switched off (the edge case names in brackets): the window ending at the fire for S07 and S08 read at a fire (.fire_second_off, V-FIRE); the same rules on the quotes stream for S01 to S08 (.quotes_off, V-QUOTES; S07 from C7's dials on the quotes stream); the plain median absolute deviation, without 1.4826, for S03 and S04 (.mad_off, V-MAD); the first sample at the low for S06 (.first_off, V-FIRST); the tenth as ceil(n / 10) coins for S08 (.ceil_off, V-CEIL); the linear interpolation at 0.9 for S11 and S12 (.interp_off, V-INTERP).
- Empty reasons: NO_ROSTER, NO_FILE, TOP_HOLE, NO_MOVE, FEW_COINS, NO_INPUT, ALL_COINS_EMPTY, NO_HISTORY, NO_VALUES.
- Flags: BAD_ROW.
- NO_ROSTER, NO_FILE and ALL_COINS_EMPTY are A1's (heat passes C7's through, rule 10b); TOP_HOLE, NO_MOVE and BAD_ROW are C4's. New: FEW_COINS (fewer than 10 coins ranked at e: no coin makes a tenth), NO_INPUT (the producer a setting is built on gives no row at the minute end: not passed, or its row missing, O12). Edition 4: NO_HISTORY is C7's (rule 9: a value that needs days not yet built; here any of the 62 days before D), NO_VALUES is new (the 62 days built, none of their values there).

## 3. Where the information comes from, and how it is processed

**Source.** The book_ticker stream, as C4's card part 3 says it (SOURCE_SPEC_book_ticker_V2.md: a row is one bookTicker message, timestamp = the event time E, local_timestamp = the arrival; a day's file reads as cut by arrival, F4; a silence over 30 s is a feed hole, F7; the reader marks bad rows and keeps them). The files are read only through prod_reader_book_ticker_v2.py (and prod_reader_quotes_v2.py beside). Moments are whole microseconds. Heat reads no file: it reads C7's rows (CARD_C7_V2.md; a dial row carries C7's value in percent, rounded once to 6 decimals, its known_at, stale, reason and flags).

**Processing.** Each line is a requirement; its ruling is in brackets.
1. The top in force at a moment, its mid, the 30 s known rule, the whole-second samples of a window and the files it needs are C4's rules 1 to 5, word for word: a value needs BTC's top known at every sample e, e - 1 s, ..., e - W of its window, else it is empty TOP_HOLE, stale; a needed file missing (no file, or only a .part) makes it empty NO_FILE, not stale, checked before TOP_HOLE. W: S01 21,600 s; S02 23,400 s; S03 45,000 s; S04, S05 and S06 21,600 s.
2. Returns: r(tau) = ln(mid(tau) / mid(tau - 1 s)) and Q(tau) = the sum of r squared over the 21,600 whole-second returns ending at tau (C4 rule 6: each quotient of two exact mids is the nearest double, then ln, the squares and math.fsum).
3. vel (S01): vel(tau) = ln(mid(tau) / mid(tau - 1,800 s)) / sqrt(Q(tau) x 1,800 / 21,600); S01 = vel(e); NO_MOVE when Q(e) = 0 (O1, O2).
4. accel (S02): accel(tau) = vel(tau) - vel(tau - 1,800 s); S02 = accel(e); NO_MOVE when either vel is empty NO_MOVE.
5. accel_z (S03): a_k = accel(e - 60 k s) for k = 0 to 360 (361 samples, the unrounded doubles); med = their median (the 181st smallest); MAD = the median of |a_k - med|; S03 = (a_0 - med) / (1.4826 x MAD); NO_MOVE when any a_k is empty or MAD = 0 (O3, O4).
6. stretch_z (S04): x_k = mid(e - 60 k s), k = 0 to 360; med and MAD as in rule 5, exact; q = the exact quotient (x_0 - med) / MAD to its nearest double; S04 = q / 1.4826 (the MAD beside: q); NO_MOVE when MAD = 0 (O3, O4). Only this order gives the same double whatever the price scale.
7. pos_6h (S05): high and low = the largest and smallest mid at the 21,601 samples e - j s, j = 0 to 21,600; S05 = (mid(e) - low) / (high - low), exact; NO_MOVE when high = low (O5).
8. run_min (S06): tau* = the last of those samples (the nearest to e) whose mid equals low; S06 = (e - tau*) / 60 s, exact: 0 when the mid is at its low at e (O5, O6).
9. Rounding: S01 to S04 in double precision, S05, S06 and S08 exact; each rounded once to 6 decimals, half up, written without trailing zeros (C4 O10).
10. heat (S07), at a minute end e, from C7's rows (the record: "the 15-min dial over the 2-hour dial"; O7 A), in this order:
    - 10a. d15 = C7's S04 dial_15m row and d2h = C7's S07 dial_2h row whose as_of is e; either missing: empty NO_INPUT, not stale (O12).
    - 10b. d2h empty: empty with d2h's reason; else d15 empty: empty with d15's reason (O11); stale when that reason is TOP_HOLE (C7 rule 4).
    - 10c. d2h = 0: empty NO_MOVE, not stale.
    - 10d. heat = d15 / d2h, the exact quotient of C7's two written decimals, rounded once to 6 decimals, half up, written without trailing zeros (rule 9).
    - 10e. flags: the flags of both rows, each once, sorted (an input's flags pass through: A4 rule 12, C8 rule 8); an empty heat carries no flag.
    - 10f. known_at: the later of the two rows' known_at (rule 14); for an empty value, e.
    - 10g. beside: S07.quotes_off by 10a to 10f from C7's S04.quotes_off and S07.quotes_off; at a fire, S07.fire_second_off from C7's S04.fire_second_off and S07.fire_second_off, the windows ending at e (rule 13).
11. persist_h, the ranking (S08): at a minute end tau, a roster coin is ranked when its top is known at tau and at tau - 86,400 s (C4 rules 1, 3 and 5 at those two moments); its 24 h return is mid(tau) / mid(tau - 86,400 s), exact; the ranked coins are ordered by it, highest first, a tie in the roster file's order; with n ranked coins, the top tenth is the first floor(n / 10) of the order and the bottom tenth the last floor(n / 10) (O8).
12. persist_h, the stay (S08): a coin's stay at e is the number of consecutive minute ends e, e - 60 s, e - 120 s, ... (at most 1,440) at which it is in the same tenth; S08 = the largest stay of any coin in either tenth, in minutes over 60 (hours, at most 24), exact. FEW_COINS when floor(n / 10) is 0 at e (fewer than 10 coins ranked); no roster file: every S08 value empty NO_ROSTER (A1 rule 8); a coin off the roster is ignored, a coin is read by its Binance symbol (A1 rule 14).
13. At a moment e: S01 to S06's windows end at e; S07 and S08 give the last full minute (the minute end at or before e), with the read at e beside, switched off (C4 rule 14): for S07 heat of C7's dials of the last full minute, and beside heat of C7's windows ending at e (C7 rule 6); for S08 the ranking at e and the stays counted at e, e - 60 s, ... The day call gives every setting at the 1,440 minute ends.
14. known_at: S01 to S06, the latest arrival among the rows in force at the samples of the window (C4 rule 13); S07, the later of the two dials' known_at (rule 10f); S08, the latest arrival among the rows in force at e of the coins ranked at e; for an empty value, e.
15. Bad rows: S01 to S06 as C4 rule 12 (stamped in the window and received by e: skipped, flagged BAD_ROW:BTC; no flag beside an empty value). S08 skips them (rule 1) and carries no flag. S07 carries the flags of C7's two rows (rule 10e).
16. Every file is checked against its expected sha16; a changed file stops the run, and nothing is written (A1 rule 15).
17. Beside, switched off: the quotes stream by the same rules for S01 to S08 (.quotes_off; S07 from C7's S04.quotes_off and S07.quotes_off); MAD without 1.4826 for S03 and S04 (.mad_off); the first sample at the low for S06 (.first_off); the tenth of ceil(n / 10) coins for S08 (.ceil_off). Rules 1, 14 and 15 hold for every variant.
18. The day D runs 00:00 to 24:00 UTC; its minute ends are 00:00 to 23:59 (C4 rule 17).
19. pos_top (S09): 0.9 at every minute end of D and at every moment (E1_LABEL_DIALS_V2 pos_top "target": "RULED 0.9"; the owner's ruling 7 A). known_at = as_of; not stale; no flag; never empty: it reads no file.
20. pos_bottom (S10): 0.1, as rule 19 (E1_LABEL_DIALS_V2 pos_bottom "target": "RULED 0.1"; ruling 7 A).
21. hot_heat (S11) and hot_dial_2h (S12), the TOP 10 percent rule (E1_LABEL_DIALS_V2 hot_heat and hot_dial_2h "target": "TOP 10%", "where": "minutes"; ruling 7 A: re-measured on the built days, never the old values; DEFINITIONS_OWED rows 7 and 8, K), in this order:
    - 21a. the window: the 62 days before D, D-62 to D-1, every minute end of each (E1_LABEL_DIALS_V2 "minutes of 62 days"; O13 A); D itself and every day before D-62 are not read.
    - 21b. the record: for each day of the window, the built day's file of the input (S11: C6's S07 heat, <l0b>/<day>/C6.tsv.gz; S12: C7's S07 dial_2h, <l0b>/<day>/C7.tsv.gz), its rows of name S07 and coin MARKET; a day is built when its file and its parts/<P>.manifest.tsv exist; a file whose sha16 differs from its manifest's file_sha16 stops the run, nothing is written (rule 16).
    - 21c. any day of the window not built: empty NO_HISTORY (C7 rule 9's reason), not stale, known_at e.
    - 21d. the values: the window's S07 values that are not empty (an empty row is left out whatever its reason; a 0 counts); n = their count; n = 0: empty NO_VALUES, not stale, known_at e.
    - 21e. the floor: k = ceil(n / 10), the smallest count that is at least 10 percent of n; the floor = the k-th highest value (O14 A), exact, written as rule 9 (6 decimals at most, without trailing zeros).
    - 21f. known_at: the latest known_at among the rows of the values counted; not stale; no flag (the floor reads values, not one moment's rows).
    - 21g. beside, switched off: the linear interpolation (O14 B): the values ordered from the lowest, x_0 to x_(n-1); p = 0.9 x (n - 1), i = the whole part of p; x_i + (p - i) x (x_(i+1) - x_i), or x_i when i = n - 1; exact, rounded once to 6 decimals, half up ('.interp_off').
    - 21h. The floors of D are the same at every minute end of D and at every moment of D; at a moment e the row is the last full minute's (rule 13), its floors those of that minute's day.

**OPEN choices** (no record decides them; the recommended one first, applied; the other beside where it can be computed; the JUDGE ruled each as recommended, 5 Oct 2026, for the owner to confirm).
- O1 vel's volatility. The record: "its EWMA volatility scaled to 30 min", no decay named. A (applied): equal weights over the last 6 hours of 1 s returns (the 6-hour norm of volx and of the robust z's), scaled to 30 minutes; no number invented. B: an EWMA with a half-life the owner names (not computable without it).
- O2 the 30-minute return. A (applied): the log return of the mid. B: the simple return.
- O3 the samples of the 6-hour distributions (S03, S04). A (applied): every 60 s, 361 samples. B: every 1 s. The record's grid-3s describes the old engine.
- O4 the robust z's scale. A (applied): 1.4826 x MAD (equal to a z on normal data). B: the MAD alone (.mad_off).
- O5 the range of S05 and S06. A (applied): the whole-second samples (C4 rule 4). B: every row (the tick high and low).
- O6 a low touched twice. A (applied): the last time at the low. B: the first (.first_off).
- O7 heat. A (applied): built on C7, C7's rows as an argument (C7 passed its step 3 on 5 Oct 2026: heat is computed, rule 10). B: C6 computes the two dials itself (a second copy of C7's rule).
- O8 persist_h's ranking ("the 24-hour ranking" names no quantity). A (applied): the 24 h return of the mid; the tenth floor(n / 10) coins; ties in the roster order; the stay in minute ends, at most 24 h. B: the tenth ceil(n / 10) (.ceil_off); another quantity is the owner's to name.
- O9 a hole: as C4 O4 (A: every sample known). O10 the price: as C4 O7 (A: the mid).
- O11 the reason of heat when both dials are empty with different reasons (the record says only "C7's reason"; case N1h: dial_15m TOP_HOLE, dial_2h NO_FILE). A (applied): dial_2h's reason first: its 2 hours hold dial_15m's 15 minutes, so its reason covers the whole reach heat reads, as C4 rule 1 checks a window's whole reach with NO_FILE first; dial_15m's when only it is empty. B: dial_15m's first (the order of the record's words). A reason is not a number: B is not carried beside.
- O12 a dial row missing at the minute end (rows handed to C6 short of a minute end; no record speaks of it). A (applied): heat empty NO_INPUT at that minute end, the rest of the day kept. B: the run refused, as a changed file (rule 16). Not carried beside.
- O13 the window of S11 and S12 (the record: "minutes of 62 days", measured once on its own 62 days, 20 Jul to 19 Sep; no record says which 62 days a minute of D reads; P1B, 5 Oct 2026: A applied, for the JUDGE to rule and the owner to confirm). A (applied): the 62 days before D, D-62 to D-1, as C7 rule 9 reads "the 30 days before": known before D begins, so no label of D reads a level measured on D or after it. It needs 62 built days before D: 17 Sep needs 17 Jul to 16 Sep (1 of them built: 20 Jul; 61 to build); 20 Jul needs 19 May to 19 Jul (none built; 62 to build). B: one floor over the record's 62 days, 20 Jul to 19 Sep, for every day: inside the record its known_at is after as_of (a level measured on later days; the stamper refuses it); it needs those 62 days built (2 built: 20 Jul and 17 Sep; 60 to build). C: every built day before D, whatever their count (C7 O4 B): not the record's 62 days. B and C are not carried beside.
- O14 the rank of TOP 10 percent (the record: "the value at that share of the record", no rank written). A (applied): the k-th highest of the n values, k = ceil(n / 10): a value of the record, with at least 10 percent of the minute ends at or above it. B: the linear interpolation at 0.9 (rule 21g), beside, switched off (.interp_off, V-INTERP).

## 4. Edge cases

Each case is a small planted input and its exact answer, written as data in EDGES_C6_V4.tsv (edition 3: EDGES_C6_V3.tsv) (the plant grammar: code/plant_Q3_v1.py's docstring, read the same way by code/oracle_C6_v1.py). The background is C4's (CARD_C4_V2 part 4): every roster coin, BTC and every coin a plant names has in both streams a row at second 5 of every 10 s of D-1 and D and from 23:59:05 to 23:59:55 of D-2, its mid 100 until a planted change, received at its stamp; day D = 2026-08-21, m = 12:00 unless said; roster BTC and ETH unless said; times are seconds from m. R10 is the roster BTC, ETH, SOL, XRP, BNB, DOGE, ADA, TRX, LINK, 1000PEPE (in that order); R11 is R10 and DOT. The persist_h cases are read at m = 23:59, so that the 1,440 minute ends they count are those of D and their 24 h returns start in D-1. The heat cases (S07) read C7's rows computed by prod_C7_v1 from the same planted files and handed to C6 as the argument: with roster BTC and ETH a dial is the mean of the two coins' ranges, and a coin moved from 100 to 101 has a range of 1 percent. A c7: item of the plant changes C7's row at m before it is handed on: c7:<S04|S07>:value:<v> (C7's known_at and flags kept), c7:<S04|S07>:empty:<REASON> (empty, known_at m, stale when TOP_HOLE, no flag), c7:<S04|S07>:none (the row taken out); it is not a file (plant_Q3_v1 plants the rest).

**Shared: A1's stream cases, by A1's ids, planted on BTC's book_ticker** (the others are about liquidations, the trades feed or A1's market):

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | BTC's book_ticker file of D changes after its sha16 is taken | every setting refused |
| E2 | arrival | a move to 101 at -0.5 s, received 5 s after m | S01 and S05 empty NO_MOVE; S06 0 (known_at -5) |
| E3 | arrival | the same move received exactly at m | S01 3.464102; S05 1; S06 0.016667 (known_at 0) |
| E4 | the feed silent | no BTC row between -105 and -55 s | S01, S04, S05 and S06 empty TOP_HOLE, stale |
| E7 | midnight | at 00:00, a move at -100.5 s | S01 3.464102; S05 1; S06 1.683333 |
| E8 | end of day | at 23:59, a move at -100.5 s | S05 1; S06 1.683333 |
| E9 | stamps | a move at -2 s received at -1 s | S05 1, known_at -1; S07 1 (both dials 0.5), known_at -1, not stale |
| E16 | a bad row | a crossed row at -30 s | S06 0 flagged BAD_ROW:BTC; S05 empty NO_MOVE, no flag |
| E21 | roster | at 23:59, R10; 1000PEPE (read as 1000PEPEUSDT) to 101 at -3,600.5 s, TRX to 99 at -7,200.5 s | S08 2.016667 (TRX's 121 minute ends at the bottom) |
| E26 | files | BTC's book_ticker file of D missing | S01 and S05 empty NO_FILE, not stale; quotes beside S05 empty NO_MOVE |
| E28 | quiet | no planted row | S01 to S05 empty NO_MOVE; S06 0 (first beside 360); S07 empty NO_MOVE (dial_2h 0); S08 empty FEW_COINS |
| E30 | no roster | no roster file; BTC to 101 at -100.5 s | S05 1; S08 empty NO_ROSTER |
| E36 | midnight file | at 00:00, BTC's file of D-1 missing | S01 and S05 empty NO_FILE |
| E38 | order of reasons | BTC's file of D-1 missing and the silence of E4 | S03 empty NO_FILE (its 45,000 s reach D-1); S05 empty TOP_HOLE |
| E40 | flags of an empty value | a crossed row at -30 s and the silence of E4 | S06 empty TOP_HOLE, no flag |
| E47 | known_at | moves to 101 at -4 s (received -3 s) and to 102 at -2.5 s (received -2 s) | S05 1, known_at -2; S06 0.066667 |
| E48 | stale | no BTC row between -45 and +15 s | S05 and S06 empty TOP_HOLE, stale; S07 empty NO_MOVE, not stale (BTC out of both dials, ETH alone 0) |
| E49 | late rows | a move stamped 0.5 s after m | S05 empty NO_MOVE; S06 0 |
| E50 | a full day | a whole day | 1,440 rows each for S01, S05, S07 and S08 |

**C6's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E60 | one step up | BTC to 101 at -100.5 s | S01 3.464102 (the root of 12); S02, S03 and S04 empty NO_MOVE; S05 1; S06 1.683333 (101 s), first beside 360 |
| E61 | one step down | BTC to 99 at -100.5 s | S01 -3.464102; S05 0; S06 0 |
| E62 | speeding up | 101 at -20,000.5 s, 102 at -100.5 s | S01 and S02 2.437333 (vel 30 minutes ago 0); S06 333.35 |
| E63 | slowing | 101 at -20,000.5 s, 102 at -1,900.5 s | S01 0; S02 -2.437333 |
| E64 | a ramp | +0.1 every 60 s from -45,000.5 to -60.5 s (100 to 175) | S01 4.766608; S02 -0.147133; S03 -65.4964 (MAD beside -97.104963); S04 1.341487 (MAD beside 1.988889); S05 1; S06 359.016667 (first beside 360) |
| E67 | mid range | 102 at -1,000.5 s, 101 at -500.5 s | S01 1.558403; S05 0.5; S06 16.683333 |
| E68 | the low at the first sample | 101 at -21,599.5 s | S01 0; S02 0; S05 1; S06 360 |
| E68a | a change at the first sample | 101 exactly at -21,600 s | S05 empty NO_MOVE; S06 0 |
| E69 | a low touched twice | 99 at -1,000.5 s, 100 at -900.5 s, 99 at -500.5 s, 100 at -400.5 s | S05 1; S06 6.683333 (the last time); first beside 16.666667 |
| E70 | known: 30 s | the silence of E4 with one row at -74.5 s | S06 0, not stale |
| E71 | known: 31 s | the same with the row at -73.5 s | S06 empty TOP_HOLE, stale |
| E72 | a hole only S03 reads | no BTC row between -30,005 and -29,935 s; 101 at -100.5 s | S02 empty NO_MOVE; S03 empty TOP_HOLE; S05 1 |
| E75 | a fire | 101 at +20.5 s; a fire 30 s after m | S01 3.464102; S05 1; S06 0.166667; S07 empty NO_MOVE (the last full minute quiet), the fire second beside 1 |
| E79 | quotes beside | BTC to 101 at -100.5 s in quotes only | S01 and S05 empty NO_MOVE; beside 3.464102 and 1 |
| E81 | ties | at 23:59, R10, no move | S08 24: BTC first and 1000PEPE last in the roster order at every minute end (the cap) |
| E82 | the stay | at 23:59, R10; ETH to 101 at -3,600.5 s, TRX to 99 at -7,200.5 s | S08 2.016667: ETH 61 minute ends at the top, TRX 121 at the bottom (known_at -5) |
| E83 | ceil beside | R11 with the moves of E82 | S08 2.016667; ceil beside 24 (BTC second, DOT second last, at every minute end) |
| E84 | a coin unranked | E82 with no ETH row between -1,805 and -1,695 s | S08 0.483333: at -1,740 s 9 coins are ranked, no tenth: every stay restarts (29 minute ends) |
| E85 | persist at a fire | at 23:59, R10; ETH to 101 at -3,600.5 s, TRX to 99 at -60.5 s, SOL to 102 at +10.5 s; a fire 30 s after m | S08 1.016667 (ETH, 61); at the fire beside 0.033333 (TRX, 2) |
| E86 | quotes beside | E82's moves in quotes only | S08 24 (the ties of E81); quotes beside 2.016667 |
| E87 | few coins | at 23:59, R10 with SOL's book_ticker file of D missing | S08 empty FEW_COINS (9 ranked) |

**Heat (S07), built on C7: the input cases (N, STEP1_LEAN_SKILL_V3 part 4) and its own (E).** Roster BTC and ETH, m = 12:00 unless said.

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N1a | input empty: NO_ROSTER | no roster file | S07 empty NO_ROSTER, known_at 0, not stale |
| N1b | input empty: NO_FILE | BTC's and ETH's book_ticker files of D missing | S07 empty NO_FILE, not stale |
| N1c | input empty: TOP_HOLE | no BTC or ETH row between -100 and -60 s | S07 empty TOP_HOLE, stale |
| N1d | input empty: ALL_COINS_EMPTY | the silence of N1c on BTC; ETH's file of D missing | S07 empty ALL_COINS_EMPTY, not stale |
| N1e | dial_2h alone empty: NO_FILE (too little history, N6) | at 01:00, BTC's and ETH's files of D-1 missing; BTC to 101 at -30.5 s | S07 empty NO_FILE (dial_15m 0.5), not stale |
| N1f | dial_2h alone empty: TOP_HOLE | no BTC or ETH row between -3,000 and -2,900 s; BTC to 101 at -30.5 s | S07 empty TOP_HOLE (dial_15m 0.5), stale |
| N1g | dial_2h alone empty: ALL_COINS_EMPTY | at 01:00, the silence of N1f on BTC and ETH's file of D-1 missing; BTC to 101 at -30.5 s | S07 empty ALL_COINS_EMPTY (dial_15m 0.5), not stale |
| N1h | both empty, different reasons | at 01:00, BTC's and ETH's files of D-1 missing and the silence of N1c on both | S07 empty NO_FILE: dial_2h's first (O11; dial_15m TOP_HOLE), not stale |
| N1i | dial_15m alone empty: NO_FILE | BTC to 101 at -1,000.5 s; c7:S04:empty:NO_FILE | S07 empty NO_FILE (dial_2h 0.5), not stale |
| N1j | dial_15m alone empty: TOP_HOLE | the same with c7:S04:empty:TOP_HOLE | S07 empty TOP_HOLE, stale |
| N1k | dial_15m alone empty: ALL_COINS_EMPTY | the same with c7:S04:empty:ALL_COINS_EMPTY | S07 empty ALL_COINS_EMPTY, not stale |
| N1l | dial_15m alone empty: NO_ROSTER | the same with c7:S04:empty:NO_ROSTER | S07 empty NO_ROSTER, not stale |
| N2a | input 0: dial_2h 0 | the silence of N1f on BTC only; BTC to 101 at -30.5 s | S07 empty NO_MOVE (dial_15m 0.5: BTC 1, ETH 0; dial_2h 0: ETH alone), not stale |
| N2b | input 0: dial_15m 0 | BTC to 101 at -1,000.5 s | S07 0 (0 over 0.5), known_at -5 |
| N3a | the base just above its edge 0 | BTC to 101 at -30.5 s; c7:S07:value:0.000001 | S07 500000 (0.5 over 0.000001) |
| N3b | the rounding edge | c7:S04:value:0.000001; c7:S07:value:2 | S07 0.000001 (0.0000005, half up) |
| N3c | a repeating quotient | c7:S04:value:2; c7:S07:value:3 | S07 0.666667 |
| N3d | the dials at their readers' floors | c7:S04:value:0.3 (big_normal); c7:S07:value:0.7 (the band rb0 to rb1) | S07 0.428571 (heat has no floor; the dials' floors pass through as values) |
| N4 | midnight | at 00:00, BTC to 101 at -30.5 s (in D-1) | S07 1 (both dials 0.5) |
| N5 | the read at a fire | ETH to 101 at -1,000.5 s; BTC to 101 at +20.5 s; a fire 30 s after m | S07 0 (the last full minute: 0 over 0.5); the fire second beside 0.5 (0.5 over 1) |
| N7 | coins counted differ: heat above 1 | the silence of N1f on BTC only; BTC to 101 at -2 s received at -1 s; ETH to 100.2 at -1,000.5 s | S07 2.5 (dial_15m 0.5 over dial_2h 0.2, ETH alone), known_at -1 (dial_15m's) |
| N8 | an input arriving after e | ETH to 101 at -1,000.5 s; BTC to 101 at -0.5 s received 5 s after m | S07 0 (BTC's move not seen: 0 over 0.5), known_at -5 |
| E90 | flags of both dials | a crossed BTC row at -30 s; ETH to 101 at -1,000.5 s | S07 0 flagged BAD_ROW:BTC (once) |
| E91 | a flag of dial_2h only | a crossed BTC row at -1,000 s; ETH to 101 at -1,000.5 s | S07 0 flagged BAD_ROW:BTC |
| E92 | no flag beside an empty heat | a crossed BTC row at -30 s | S07 empty NO_MOVE, no flag |
| E93 | dial_15m's row missing | BTC to 101 at -30.5 s; c7:S04:none | S07 empty NO_INPUT, known_at 0, not stale (O12) |
| E94 | dial_2h's row missing | BTC to 101 at -30.5 s; c7:S07:none | S07 empty NO_INPUT, not stale |
| E95 | quotes beside | BTC to 101 at -30.5 s in quotes only | S07 empty NO_MOVE; quotes beside 1 |

**The label floors (S09 to S12), edition 4.** S09 and S10 read nothing. S11 and S12 read built days: a plant item rec:<heat|dial_2h>:<a>..<b>=<spec> writes the built days D+a to D+b of C6's S07 (heat) or C7's S07 (dial_2h) as files of the one writer (l0b_write_v1.write_day_file, its parts manifest beside), every minute end j = 0 to 1439: spec <v> (the value v), EMPTY:<R> (empty, reason R) or ramp:<v0>:<step>[:<count>] (v0 + j x step for j < count, the rest empty NO_MOVE); recm:<heat|dial_2h>:<a>:<j>=<v>|EMPTY:<R> one minute end of a planted day; rec:changed:<heat|dial_2h>:<a> the planted file of D+a changed after its manifest was written. A planted row's known_at is its minute end. The background of every case (C4's) is planted too; with no rec: item no day is built. E1 and E28 (targets ALL) answer S09 to S12 (E1: REFUSED; E28: 0.9, 0.1, NO_HISTORY, NO_HISTORY) and E50 counts their 1,440 rows each.

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E100 | the ruled floors, no built day | the background | S09 0.9, S10 0.1 (known_at 0, not stale); S11 and S12 empty NO_HISTORY, known_at 0, not stale |
| E101 | the floors at a fire | heat 0.5 on D-62 to D-1; a fire 30 s after m | S09 0.9, S10 0.1 (the last full minute); S11 0.5, known_at -43,260 (D-1 23:59) |
| E102 | the ruled floors with no roster and BTC's file missing | no roster; BTC's book_ticker file of D missing | S09 0.9, S10 0.1 |
| E103 | the window full, one value | heat 0.5 on D-62 to D-1 | S11 0.5 (interpolation 0.5), known_at -43,260; S12 empty NO_HISTORY |
| E104 | 61 days built (N - 1) and D-63 | heat 0.5 on D-63 and D-61 to D-1 | S11 empty NO_HISTORY |
| E105 | the window's last day not built, D built | heat 0.5 on D-62 to D-2 and on D | S11 empty NO_HISTORY |
| E106 | the window's edges | D-62 to D-1 empty; 7 at D-62 00:00, 3 at D-1 23:59 | S11 7 (n 2, k 1), interpolation 6.6, known_at -43,260 |
| E107 | outside the window | heat 0.5 on D-62 to D-1, 9 on D-63 and on D | S11 0.5 |
| E108 | the rank edge n = 10 | D-62 to D-2 empty; D-1: 1 to 10 at 00:00 to 00:09 | S11 10 (k 1), interpolation 9.1, known_at -129,060 |
| E109 | n = 11 | D-1: 1 to 11 | S11 10 (k 2), interpolation 10 |
| E110 | n = 20 | D-1: 1 to 20 | S11 19 (k 2), interpolation 18.1 |
| E111 | n = 21 | D-1: 1 to 21 | S11 19 (k 3), interpolation 19 |
| E112 | ties at the floor | D-1: 2 at 20 minute ends; 5 at D-2 00:00 | S11 2 (n 21, k 3: 5, 2, 2) |
| E113 | heat 0 counts | heat 0 on D-62 to D-1 | S11 0 |
| E114 | every value empty | D-62 to D-1 empty TOP_HOLE | S11 empty NO_VALUES, not stale |
| E115 | the ramp of 89,280 values | each day of D-62 to D-1: 0, 0.001, ..., 1.439 | S11 1.296 (k 8,928 = 144 x 62), interpolation 1.2951 |
| E116 | dial_2h's floor | the ramp of E115 in C7's files only | S12 1.296, interpolation 1.2951; S11 empty NO_HISTORY |
| E117 | the two floors apart | heat 0.5, dial_2h 2 on D-62 to D-1 | S11 0.5; S12 2 |
| E118 | one input's day missing | heat 0.5 on D-62 to D-1; dial_2h 2 on D-62 to D-2 | S11 0.5; S12 empty NO_HISTORY |
| E119 | midnight | at 00:00; D-62 to D-1 empty but 3 at D-1 23:59 | S11 3, known_at -60 |
| E120 | the day's last minute end | at 23:59; heat 0.5 on D-62 to D-1 | S09 0.9; S11 0.5, known_at -86,400 |
| E121 | a built day's file changed | heat 0.5 on D-62 to D-1; D-30's file changed | S11 refused |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as real book_ticker and quotes files (plant_Q3_v1.py), run through the producer (edition 3: prove_C6_v3.py through prod_C6_v2.py, C7's rows computed by prod_C7_v1 on the same planted files, a c7: item applied, handed on as the argument; --self lets C6 call C7 itself): day() at m, at() at a fire | every setting the case is about gives its exact answer, flags, stated stamps and variants; the changed file is refused |
| T2 Two readings | each case through the independent reading (edition 3: oracle_C6_v4.py, oracle_C6_v3 for S01 to S06 and S08, heat from the C7 reading oracle_C7_v2, in decimals): edges_check_v14.py --card --selftest | it equals the hand answer; ALL EXPECTATIONS HOLD |
| Breaks | one rule of the producer changed in memory (the samples of the robust z, its 1.4826, the last time at the low, the tenth's size, the 30 minutes of accel; edition 3: heat's order of reasons, its rounding, the flags of dial_2h, the known_at of dial_15m) | every break fails a case |
| T3 Real day | 17 Sep: every setting and variant at every minute end against the reading's rules on the day's rows (oracle_C6_v2.real_day, on the runner; edition 3: oracle_C6_v4.real_day, oracle_C6_v3's rows with S07 recomputed apart, in decimals, from oracle_C7_v2.real_day's dials and from prod_C7_v1's rows) | equal; every difference explained to the row |
| T4 Stamps and empties | every value of T3 through stamp_rows | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | day() run twice on 17 Sep (edition 3: once with C7's rows as the argument, once with C6 calling C7 itself) | the same hash, the manifests equal |
| T6 Levels | from T3 | the scale written into part 1 (a later edition) |

**Results (the JUDGE lane, 5 Oct 2026).**
- T2: edges_check_v14.py --producer C6 --tag C6 --card ../registers/CARD_C6_V1.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES C6: 40 cases, 8 settings: PASS (48.3 s with oracle_C6_v1; 18.8 s with oracle_C6_v2). The first run caught a fault in the data, not the card: EDGES_C6_V1's E64 planted the ramp up to -0.5 s (751 steps) while the card and the hand answers say -60.5 s (750 steps); EDGES_C6_V2 plants it as the card says.
- T1: prove_C6_v1.py: T1 C6: 40 cases planted (23.5 s) and run through prod_C6_v1 from EDGES_C6_V2.tsv: PASS (37.4 s, workspace, 4 workers).
- Breaks (prove_C6_v1.py --break): B1 the robust z without 1.4826: FAIL (2, E64); B2 run_min at the first time at the low: FAIL (17); B3 the tenth of ceil(n / 10): FAIL (2, E83, E84); B4 accel 1,740 s back: FAIL (3, E64); B5 pos_6h at the sample before e: FAIL (1, E3). Every break caught.
- Planted check of the real-day reading: oracle_C6_v3.real_day on the planted E82 and E64 against day(): 27,360 of 27,360 equal each.
- T3 (job 5031 on the runner): every setting and variant of BTC (S01 to S07) and of the market (S08 over the 48 roster coins) at every minute end of 17 Sep against oracle_C6_v3.real_day (the reading on the raw rows, written apart): 27,360 values compared, 0 differ: PASS.
- T4: 27,360 values stamped, 0 faults: PASS.
- T5: day(20260917) twice: a521d45ac86748fe both, manifests equal: PASS.
- day() timed on the runner (12 workers): 27,360 rows in 19 names in 39.1 s (54.9 s the second time, the runner busier).

**Results of edition 3 (the JUDGE lane, 5 Oct 2026).**
- T2: edges_check_v14.py --producer C6 --tag C6 --card ../registers/CARD_C6_V3.md --selftest (oracle_C6_v4.py 8c048cfe1b95e642, EDGES_C6_V3.tsv b4b67780f4796282): SELFTEST: ALL EXPECTATIONS HOLD; EDGES C6: 68 cases, 8 settings: PASS (25.2 s on the draft, 36.6 s in code/).
- T1 (job 5090 on the runner, 12 workers): prove_C6_v3.py planted the 68 cases of EDGES_C6_V3 under judge_scratch/plants_C6_r2 (39.6 s) and ran them through prod_C6_v2 with C7's rows from prod_C7_v1 on the same planted files as the argument, the c7: items applied: PASS (19.6 s); with C6 calling C7 itself (--self, the 58 cases without a c7: item): PASS (11.2 s).
- Breaks (the same job; each break applied in every worker by the pool's initializer, every case run): B1 the robust z without 1.4826: FAIL (2, E64); B2 run_min at the first time at the low: FAIL (17); B3 the tenth of ceil(n / 10): FAIL (2, E83, E84); B4 accel 1,740 s back: FAIL (3, E64); B5 pos_6h at the sample before e: FAIL (1, E3); B6 heat with dial_15m's reason first: FAIL (2, N1h); B7 heat rounded half even: FAIL (1, N3b); B8 heat with dial_15m's flags only: FAIL (1, E91); B9 heat with dial_2h's known_at only: FAIL (1, N7). Every break caught.
- T3 (job 5091 on the runner, 17 Sep, 12 workers): every setting and variant (20 names) at every minute end against oracle_C6_v4.real_day (S01 to S06 and S08 by oracle_C6_v3 on the raw rows; S07 and S07.quotes_off recomputed apart, in decimals, from oracle_C7_v2.real_day's dials): 28,800 values compared, 0 differ: PASS. T3b: S07 and S07.quotes_off against heat recomputed apart (oracle_C6_v4.real_heat) from prod_C7_v1's rows, the rows the producer took: 2,880 values, 0 differ: PASS.
- T4: 28,800 values stamped, 0 faults: PASS; the only empties are the quotes beside (TOP_HOLE at 2 to 392 minutes, FEW_COINS at 1); no S07 value is empty.
- T5: day(20260917) with C7's rows as the argument, and again with C6 calling C7 itself: d77391cd199da510 both, manifests equal: PASS.
- day() timed on the runner (12 workers, the Mac busy with other jobs): prod_C7_v1 day 53.0 s; prod_C6_v2 day with C7's rows given: 28,800 rows in 20 names in 69.4 s; with C6 calling C7 itself: 133.6 s. Job 5091: 465 s in all.
- T6: S07 heat on 17 Sep: 1,440 values, none empty; 5th / 50th / 95th percentile 0.217 / 0.318 / 0.526, lowest 0.152, highest 0.733 (part 1). Heat stayed under 1 all day: every coin was counted in both dials at every minute end (C7 part 1: no value of 17 Sep empty).

**Results of edition 4 (P1B for the JUDGE lane, 5 Oct 2026).**
- T2 (job 6011): edges_check_v14.py --producer C6 --tag C6 --card (this card's draft, CARD_C6_V4_draft1.md 0aa596234a7fd6e7: the same part 4 and the same Empty reasons and Flags lines) --selftest, with oracle_C6_v5.py 82754cda13c99af7, EDGES_C6_V4.tsv 734d8fc4b3eefd39, SETTINGS_C6_V2.tsv ca847d981b0838f6: SELFTEST: ALL EXPECTATIONS HOLD; EDGES C6: 90 cases, 12 settings: PASS (77.5 s). Every hand answer of the 22 floor cases equalled the reading on its first run.
- T1 (jobs 6011 and 6012, 12 workers): prove_C6_v4.py eb827a5f0647974e planted the 90 cases of EDGES_C6_V4 (118.0 s and 111.2 s, plants_C6_P1B_r1 and r2; the built days of each case written by l0b_write_v1 under <case>_l0b and handed on as inputs['l0b'], so no test read the real built days) and ran them through prod_C6_v3 5a720484f537ddf0 with C7's rows from prod_C7_v1 as the argument: PASS (46.5 s; 35.4 s); with C6 calling C7 itself (--self, the 80 cases without a c7: item): PASS (24.6 s).
- Breaks (each applied in every worker by the pool's initializer, every case run): B1 to B9 as edition 3: FAIL (2, E64), (17), (2, E83, E84), (3, E64), (1, E3), (2, N1h), (1, N3b), (1, E91), (1, N7); the floors: B10 the window one day late (D-61 to D): FAIL (41); B11 k = floor(n / 10): FAIL (2, E109, E111); B12 an empty value counted as 0: FAIL (19); B13 known_at of the earliest row: FAIL (8); B14 the two inputs swapped: FAIL (46); B15 the ruled floors swapped: FAIL (9: E28, E100, E101, E102, E120); B16 the interpolation at 0.1: FAIL (7); B17 a changed built file not checked: FAIL (1, E121). Every break caught.
- T3 (job 6013, 17 Sep, 8 workers): every setting and variant (26 names) at every minute end against oracle_C6_v5.real_day (S01 to S08 as edition 3: oracle_C6_v3 on the raw rows, S07 from oracle_C7_v2.real_day's dials; S09 to S12 recomputed apart from the built days' files, read with gzip and csv and checked against their manifests): 37,440 values compared, 0 differ: PASS (265.3 s). T3b: S07 and S07.quotes_off against heat recomputed apart from prod_C7_v1's rows: 2,880 values, 0 differ: PASS.
- T4: 37,440 values stamped, 0 faults: PASS; the empties: the quotes beside as edition 3 (TOP_HOLE at 2 to 392 minutes, FEW_COINS at 1), and S11, S12 and their interpolations NO_HISTORY at 1,440 each; no S01 to S10 value empty.
- T5: day(20260917) with C7's rows as the argument and again with C6 calling C7 itself: 0981aff029e86ec6 both, manifests equal: PASS. day() 71.8 s with C7's rows given (C7's day 44.3 s), 136.6 s calling C7 itself; job 6013 527 s in all.
- T6 (17 Sep): S09 0.9 and S10 0.1 at all 1,440 minute ends; S11 and S12 empty NO_HISTORY at all 1,440 (part 1): of the 62 days before 17 Sep (17 Jul to 16 Sep) one is built (20 Jul), so the floors need 61 more built days of C6 and C7 (O13 A).
- Built (after these tests; the edition 3 files moved into _superseded first): 17 Sep, job 6033 (drive_l0b_C6v3.py f0819a48a616f991): 37,440 rows, 26 names, T5 0981aff029e86ec6 EQUAL, file 8d67ebb627bfc0bf; 20 Jul: job 6032, filed with it (its verdict in P1B's return).

## Edition 5: its tests (CLK, 7 Oct 2026)

- T1, T2 (the part reading): job 9115 (work_CLK/speed/c6/c6_t1_v2.py cd34fb8d1a8546e4 on prod_C6_v4.py 5a1774d9b7116f73, whose code edition 5 is plus one line of names): T1 run_day(20 Jul) on C7's final part = edition 4's day() computing C7 (37,440 rows, 26 names); T2 two breaks caught (C7's known_at one microsecond late; D-1's C7 part read for D): ALL PASS. The rules, cases and code of the values: edition 4's, imported whole (prod_C6_v3.py).
- T1, T2 (the readers, FOR CLK 14:05:59Z): job 9132 (c6_readers_v1.py f6646ed43818c87a): under a TEST register naming the edition, fill_LV5_v10's own LOAD('C6') and every name it, prod_LEVELS_v13 (PRODUCER, at) and prod_HEALTH_v7 (PRODUCER) use: prod_C6_v4.py stops (no V1: T2 PASS), prod_C6_v5.py passes (V1 = prod_C6_v1.py: T1 PASS). FIFTHS reads C6's files only.
- T3 (the values): no value changes: T5 gives the bodies of the final parts byte for byte (19 Jul r6 and 20 Jul r7, built by prod_C6_v3 with C7 computed inside).
- T4 (stamps): job 9132 (t4_speed_v2.py e640348e326d69be, T4_MOD prod_C6_v5): every row of both T5 files through edition 5's stamp_rows() (edition 3's): 37,440 rows stamped, 0 refused, each day (job 9107 the same on edition 4).
- T5 (byte-identical to the final parts): job 9132 on prod_C6_v5.py (t5_parts_v1.py c01303bd9928ced6: run_day(D, part_C7=the final folder's C7 part, packs_new=None, workers=8), l0b_write_v2, the banner line apart): 19 Jul 9e65ce6345c00711 = volat_l0b/20260719_r6/C6.tsv.gz (37,441 lines; 5,760 C7 rows read, C7 not computed), cpu 42.8 s, 46.1 s, peak 10,109 MB; 20 Jul ec03c2d56f3840c6 = volat_l0b/20260720_r7/C6.tsv.gz, cpu 46.4 s, 57.9 s, peak 7,893 MB; job 9091 the same bodies on edition 4 (peak 10,556 MB) (V23: 136.4 s on 20 Jul; pool 8834: 16.2 GB). The T5 files: work_CLK/speed/t5_9132/20260719/C6.tsv.gz and 20260720/C6.tsv.gz.

INSTALL PASS C6 prod_C6_v5.py c4ba277f91dd6372 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9132,9115,9107,9091
