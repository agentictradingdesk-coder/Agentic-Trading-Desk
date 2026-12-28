# C6 market_motion: the card (edition 2)

Producer C6: 8 metrics in 8 settings. Stream: book_ticker (Binance USDT-margined futures, Binance's own top of the book, through Tardis), read through code/prod_reader_book_ticker_v2.py; the quotes stream beside, switched off, through code/prod_reader_quotes_v2.py (the JUDGE's ruling on O1 of SOURCE_SPEC_book_ticker_V2.md: book_ticker is the top of the book for C6, quotes beside). Built on: C7 market_dial for S07 heat (not yet built: S07 is empty NO_INPUT until C7 passes its step 3). Status: defined, built and tested (the JUDGE lane, 5 Oct 2026; part 5). Edition 2 = edition 1 (f7806fd42fd84b08) with rule 6 said exactly as built and read (the exact quotient first, then 1.4826), the scale measured on 17 Sep (part 1) and the test results (part 5); no value changed. Written from registers/BRIEF_C6_V1.md (its section 6 ignored; registry PRODUCER_REGISTRY_V4.tsv@a89929017940c642), registers/SOURCE_SPEC_book_ticker_V2.md (F and Q ids), the example of A1 (registers/CARD_A1_V3.md) and C4's card (registers/CARD_C4_V2.md: its rules 1 to 5 of the top in force, the known rule and the files are C4's, cited as "C4 rule n"). The brief names heat and persist_h "by name only: to check": the record's one-line meanings are below; what they leave open is OPEN in part 3, ruled by the JUDGE (recommended option applied, the other beside where it is a number).

## 1. Purpose and meaning

**What it is.** How BTC is moving now, against its own last hours: its 30-minute move in units of its own volatility (vel), how that changed in 30 minutes (accel) and how unusual the change is (accel_z); how far its price is stretched from its 6-hour path (stretch_z), where it sits in its 6-hour range (pos_6h) and how long ago it made its 6-hour low (run_min); and two market readings: how hot the last 15 minutes are against the 2-hour swing (heat, from C7's dials) and how long a roster coin has stayed pinned at either end of the 24-hour ranking (persist_h). The price is the mid of BTC's top of the book, (best bid + best ask) / 2.

**What it is used for.** Is BTC's push speeding up or dying, is the price stretched or at an edge of its range, has the low just been made; is the market hot; is some coin pinned at an extreme. Nothing is built on it yet.

**How to read it.**
- vel (S01): the 30-minute log return over the 6-hour volatility scaled to 30 minutes: +1 = a rise of one typical 30-minute move. accel (S02) = vel now less vel 30 minutes ago: + = speeding up upward or slowing a fall.
- accel_z (S03) and stretch_z (S04) are robust z scores: (now less the median of the last 6 hours, sampled every minute) over 1.4826 x the median absolute deviation. 0 = at the 6-hour middle; +2 = unusually high.
- pos_6h (S05): 0 = at the 6-hour low, 1 = at the high. run_min (S06): minutes since the price was last at its 6-hour low; 0 = at the low now; 360 = the low is the window's first second.
- persist_h (S08): hours, at most 24: the longest any roster coin has stayed, minute end after minute end, among the top or the bottom tenth of the coins ranked by their 24-hour return.
- Empty is never 0: NO_MOVE when the base did not move (no volatility, no spread of the samples, no range), TOP_HOLE when the top was not known through the window, NO_FILE when a file is missing, FEW_COINS when fewer than 10 coins can be ranked, NO_INPUT for heat until C7 is built.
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

**The scale and the limits** (T6, measured on 17 Sep 2026 by prod_C6_v1 at every minute end, job 5031).

| Setting | Values | 5th / 50th / 95th percentile | Lowest to highest |
|---|---|---|---|
| S01 vel | 1,440 | -1.883 / -0.029 / 2.032 | -4.039 to 5.816 |
| S02 accel | 1,440 | -3.362 / -0.071 / 3.395 | -7.036 to 7.875 |
| S03 accel_z | 1,440 | -2.091 / 0 / 2.417 | -6.404 to 5.412 |
| S04 stretch_z | 1,440 | -1.785 / 0.220 / 2.376 | -3.428 to 4.546 |
| S05 pos_6h | 1,440 | 0.093 / 0.573 / 0.929 | 0 to 1 |
| S06 run_min | 1,440 | 9.45 / 248.93 / 358.5 | 0 to 360 |
| S07 heat | 0 | empty NO_INPUT at all 1,440 (C7 not wired yet) | |
| S08 persist_h, hours | 1,440 | 8.83 / 15.93 / 24 | 7.63 to 24 |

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
| C7's dial_15m and dial_2h | C7's day rows (an argument, STEP2_BUILD_SKILL_V2) | D; not built yet |
| the moment e | given by the caller (a fire second) | |

Store: Expansion disk, volat_archive/pulled_20260910_eramap/tardis/binance-futures (paths_v1.STORE). No trades, liquidation or book_snapshot_25 file is read.

**Outputs**, per setting:
- For BTC (S01 to S06) or the market (S07, S08): a value at each of the 1,440 minute ends of D (00:00 to 23:59) and at any moment the caller names: a decimal rounded once to 6 places and written without trailing zeros, or empty with its reason.
- With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | C6, its two readers, the stamper and the settings file, each with sha16 |
| source | every file read, each with sha16 (the day's manifest) |
| as_of | e |
| known_at | the latest arrival among the rows in force at the samples the value reads (rule 14); for an empty value, e |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 30 s: the oldest top a known sample allows (C4 rule 3) |
| stale | true when the value is empty because the top went silent (TOP_HOLE) |
| empty_reason | none, or the reason |

- Beside, switched off (the edge case names in brackets): the window ending at the fire for S07 and S08 read at a fire (.fire_second_off, V-FIRE); the same rules on the quotes stream for S01 to S06 and S08 (.quotes_off, V-QUOTES); the plain median absolute deviation, without 1.4826, for S03 and S04 (.mad_off, V-MAD); the first sample at the low for S06 (.first_off, V-FIRST); the tenth as ceil(n / 10) coins for S08 (.ceil_off, V-CEIL).
- Empty reasons: NO_ROSTER, NO_FILE, TOP_HOLE, NO_MOVE, FEW_COINS, NO_INPUT.
- Flags: BAD_ROW.
- NO_ROSTER and NO_FILE are A1's; TOP_HOLE, NO_MOVE and BAD_ROW are C4's. New: FEW_COINS (fewer than 10 coins ranked at e: no coin makes a tenth), NO_INPUT (the producer a setting is built on has not passed its tests).

## 3. Where the information comes from, and how it is processed

**Source.** The book_ticker stream, as C4's card part 3 says it (SOURCE_SPEC_book_ticker_V2.md: a row is one bookTicker message, timestamp = the event time E, local_timestamp = the arrival; a day's file reads as cut by arrival, F4; a silence over 30 s is a feed hole, F7; the reader marks bad rows and keeps them). The files are read only through prod_reader_book_ticker_v2.py (and prod_reader_quotes_v2.py beside). Moments are whole microseconds.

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
10. heat (S07): C7's dial_15m over C7's dial_2h at the same minute end (the record: "the 15-min dial over the 2-hour dial"), taken from C7's day rows as an argument; NO_MOVE when dial_2h is 0; C7's reason when either is empty. Until C7 passes its step 3, every S07 value is empty NO_INPUT, not stale (O7).
11. persist_h, the ranking (S08): at a minute end tau, a roster coin is ranked when its top is known at tau and at tau - 86,400 s (C4 rules 1, 3 and 5 at those two moments); its 24 h return is mid(tau) / mid(tau - 86,400 s), exact; the ranked coins are ordered by it, highest first, a tie in the roster file's order; with n ranked coins, the top tenth is the first floor(n / 10) of the order and the bottom tenth the last floor(n / 10) (O8).
12. persist_h, the stay (S08): a coin's stay at e is the number of consecutive minute ends e, e - 60 s, e - 120 s, ... (at most 1,440) at which it is in the same tenth; S08 = the largest stay of any coin in either tenth, in minutes over 60 (hours, at most 24), exact. FEW_COINS when floor(n / 10) is 0 at e (fewer than 10 coins ranked); no roster file: every S08 value empty NO_ROSTER (A1 rule 8); a coin off the roster is ignored, a coin is read by its Binance symbol (A1 rule 14).
13. At a moment e: S01 to S06's windows end at e; S07 and S08 give the last full minute (the minute end at or before e), with the read at e beside, switched off (C4 rule 14): for S08 the ranking at e and the stays counted at e, e - 60 s, ... The day call gives every setting at the 1,440 minute ends.
14. known_at: S01 to S06, the latest arrival among the rows in force at the samples of the window (C4 rule 13); S08, the latest arrival among the rows in force at e of the coins ranked at e; for an empty value, e.
15. Bad rows: S01 to S06 as C4 rule 12 (stamped in the window and received by e: skipped, flagged BAD_ROW:BTC; no flag beside an empty value). S08 skips them (rule 1) and carries no flag.
16. Every file is checked against its expected sha16; a changed file stops the run, and nothing is written (A1 rule 15).
17. Beside, switched off: the quotes stream by the same rules for S01 to S06 and S08 (.quotes_off); MAD without 1.4826 for S03 and S04 (.mad_off); the first sample at the low for S06 (.first_off); the tenth of ceil(n / 10) coins for S08 (.ceil_off). Rules 1, 14 and 15 hold for every variant.
18. The day D runs 00:00 to 24:00 UTC; its minute ends are 00:00 to 23:59 (C4 rule 17).

**OPEN choices** (no record decides them; the recommended one first, applied; the other beside where it can be computed; the JUDGE ruled each as recommended, 5 Oct 2026, for the owner to confirm).
- O1 vel's volatility. The record: "its EWMA volatility scaled to 30 min", no decay named. A (applied): equal weights over the last 6 hours of 1 s returns (the 6-hour norm of volx and of the robust z's), scaled to 30 minutes; no number invented. B: an EWMA with a half-life the owner names (not computable without it).
- O2 the 30-minute return. A (applied): the log return of the mid. B: the simple return.
- O3 the samples of the 6-hour distributions (S03, S04). A (applied): every 60 s, 361 samples. B: every 1 s. The record's grid-3s describes the old engine.
- O4 the robust z's scale. A (applied): 1.4826 x MAD (equal to a z on normal data). B: the MAD alone (.mad_off).
- O5 the range of S05 and S06. A (applied): the whole-second samples (C4 rule 4). B: every row (the tick high and low).
- O6 a low touched twice. A (applied): the last time at the low. B: the first (.first_off).
- O7 heat. A (applied): built on C7, empty NO_INPUT until C7 passes. B: C6 computes the two dials itself (a second copy of C7's rule).
- O8 persist_h's ranking ("the 24-hour ranking" names no quantity). A (applied): the 24 h return of the mid; the tenth floor(n / 10) coins; ties in the roster order; the stay in minute ends, at most 24 h. B: the tenth ceil(n / 10) (.ceil_off); another quantity is the owner's to name.
- O9 a hole: as C4 O4 (A: every sample known). O10 the price: as C4 O7 (A: the mid).

## 4. Edge cases

Each case is a small planted input and its exact answer, written as data in EDGES_C6_V1.tsv (the plant grammar: code/plant_Q3_v1.py's docstring, read the same way by code/oracle_C6_v1.py). The background is C4's (CARD_C4_V2 part 4): every roster coin, BTC and every coin a plant names has in both streams a row at second 5 of every 10 s of D-1 and D and from 23:59:05 to 23:59:55 of D-2, its mid 100 until a planted change, received at its stamp; day D = 2026-08-21, m = 12:00 unless said; roster BTC and ETH unless said; times are seconds from m. R10 is the roster BTC, ETH, SOL, XRP, BNB, DOGE, ADA, TRX, LINK, 1000PEPE (in that order); R11 is R10 and DOT. The persist_h cases are read at m = 23:59, so that the 1,440 minute ends they count are those of D and their 24 h returns start in D-1.

**Shared: A1's stream cases, by A1's ids, planted on BTC's book_ticker** (the others are about liquidations, the trades feed or A1's market):

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | BTC's book_ticker file of D changes after its sha16 is taken | every setting refused |
| E2 | arrival | a move to 101 at -0.5 s, received 5 s after m | S01 and S05 empty NO_MOVE; S06 0 (known_at -5) |
| E3 | arrival | the same move received exactly at m | S01 3.464102; S05 1; S06 0.016667 (known_at 0) |
| E4 | the feed silent | no BTC row between -105 and -55 s | S01, S04, S05 and S06 empty TOP_HOLE, stale |
| E7 | midnight | at 00:00, a move at -100.5 s | S01 3.464102; S05 1; S06 1.683333 |
| E8 | end of day | at 23:59, a move at -100.5 s | S05 1; S06 1.683333 |
| E9 | stamps | a move at -2 s received at -1 s | S05 1, known_at -1; S07 empty NO_INPUT, known_at 0, not stale |
| E16 | a bad row | a crossed row at -30 s | S06 0 flagged BAD_ROW:BTC; S05 empty NO_MOVE, no flag |
| E21 | roster | at 23:59, R10; 1000PEPE (read as 1000PEPEUSDT) to 101 at -3,600.5 s, TRX to 99 at -7,200.5 s | S08 2.016667 (TRX's 121 minute ends at the bottom) |
| E26 | files | BTC's book_ticker file of D missing | S01 and S05 empty NO_FILE, not stale; quotes beside S05 empty NO_MOVE |
| E28 | quiet | no planted row | S01 to S05 empty NO_MOVE; S06 0 (first beside 360); S07 empty NO_INPUT; S08 empty FEW_COINS |
| E30 | no roster | no roster file; BTC to 101 at -100.5 s | S05 1; S08 empty NO_ROSTER |
| E36 | midnight file | at 00:00, BTC's file of D-1 missing | S01 and S05 empty NO_FILE |
| E38 | order of reasons | BTC's file of D-1 missing and the silence of E4 | S03 empty NO_FILE (its 45,000 s reach D-1); S05 empty TOP_HOLE |
| E40 | flags of an empty value | a crossed row at -30 s and the silence of E4 | S06 empty TOP_HOLE, no flag |
| E47 | known_at | moves to 101 at -4 s (received -3 s) and to 102 at -2.5 s (received -2 s) | S05 1, known_at -2; S06 0.066667 |
| E48 | stale | no BTC row between -45 and +15 s | S05 and S06 empty TOP_HOLE, stale; S07 not stale |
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
| E75 | a fire | 101 at +20.5 s; a fire 30 s after m | S01 3.464102; S05 1; S06 0.166667; S07 empty NO_INPUT |
| E79 | quotes beside | BTC to 101 at -100.5 s in quotes only | S01 and S05 empty NO_MOVE; beside 3.464102 and 1 |
| E81 | ties | at 23:59, R10, no move | S08 24: BTC first and 1000PEPE last in the roster order at every minute end (the cap) |
| E82 | the stay | at 23:59, R10; ETH to 101 at -3,600.5 s, TRX to 99 at -7,200.5 s | S08 2.016667: ETH 61 minute ends at the top, TRX 121 at the bottom (known_at -5) |
| E83 | ceil beside | R11 with the moves of E82 | S08 2.016667; ceil beside 24 (BTC second, DOT second last, at every minute end) |
| E84 | a coin unranked | E82 with no ETH row between -1,805 and -1,695 s | S08 0.483333: at -1,740 s 9 coins are ranked, no tenth: every stay restarts (29 minute ends) |
| E85 | persist at a fire | at 23:59, R10; ETH to 101 at -3,600.5 s, TRX to 99 at -60.5 s, SOL to 102 at +10.5 s; a fire 30 s after m | S08 1.016667 (ETH, 61); at the fire beside 0.033333 (TRX, 2) |
| E86 | quotes beside | E82's moves in quotes only | S08 24 (the ties of E81); quotes beside 2.016667 |
| E87 | few coins | at 23:59, R10 with SOL's book_ticker file of D missing | S08 empty FEW_COINS (9 ranked) |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as real book_ticker and quotes files (plant_Q3_v1.py), run through the producer (prove_C6_v1.py): day() at m, at() at a fire | every setting the case is about gives its exact answer, flags, stated stamps and variants; the changed file is refused |
| T2 Two readings | each case through the independent reading (oracle_C6_v1.py, written from this card): edges_check_v14.py --card --selftest | it equals the hand answer; ALL EXPECTATIONS HOLD |
| Breaks | one rule of the producer changed in memory (the samples of the robust z, its 1.4826, the last time at the low, the tenth's size, the 30 minutes of accel) | every break fails a case |
| T3 Real day | 17 Sep: every setting and variant at every minute end against the reading's rules on the day's rows (oracle_C6_v2.real_day, on the runner) | equal; every difference explained to the row |
| T4 Stamps and empties | every value of T3 through stamp_rows | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | day() run twice on 17 Sep | the same hash |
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
