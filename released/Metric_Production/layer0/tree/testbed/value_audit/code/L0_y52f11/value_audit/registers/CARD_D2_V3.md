# D2 top_of_book: the card (edition 3)

**Edition 3 (CLK for the JUDGE, 7 Oct 2026; = edition 2 (registers/CARD_D2_V2.md 09053c9569a40c74, landed by job 9111, refused at install: its pass line named job 9083, which ended rc 3 when its third planted break proved too weak; job 9093 ran T1 and T2 again with a stronger one) with the pass line's jobs 9093, 9084, 9107 only; board spC; FOR CLK 12:31:06Z and 13:23:53Z SPEED: the same values from less memory and CPU)** = edition 1 (registers/CARD_D2_V1.md 98f320720cef7de3) with only the producer edition and the day driver: code/prod_D2_v2.py c497655d54510ff0 (= prod_D2_v1.py cba24c4137322f2b with (1) coin_tops keeping of D-1's pack, once D-1's own moments are read, only its tail's columns (copied) and letting the pack go before D's is read; (2) _inforce copying the stamps only when a row must take the one before's and sorting the keys only when they are not already in order (a stable sort of keys in order is the identity: the same row in force, the same running maxima); (3) day(..., budget_mb) on code/pool_budget_v2.py 387efcfaa653891e: heaviest first, at most 4,000 MB of expected peaks at once, one coin per process) and the driver work_CLK/drivers/drive_l0b_D2_v2_day.py eb03cb25d0e0e0cc (= the driver in force work_DB2/drivers_v1/drive_l0b_D2_day.py 42bed3561bd9af5f with only the edition and budget_mb=4000; 8 workers as before). No rule, case, setting or value changes: the rows written are edition 1's, byte for byte.


Producer D2: 5 metrics in 5 settings. Stream: book_ticker (Binance USDT-margined futures, its bookTicker channel, through Tardis), with quotes beside, switched off (the JUDGE's ruling: book_ticker is the top of the book for C1, C3, C4, C6, C12, C13, D1, D2 and Y1, quotes beside; SOURCE_SPEC_book_ticker_V2 O1 A); the brief names the stream quotes: the ruling replaces it. A row stands for a moment when it is stamped by it and received by it (the readers' in_force rule). Status: defined; build and test next. Written from BRIEF_D2_V1.md (its section 6 ignored), SOURCE_SPEC_book_ticker_V2.md and SOURCE_SPEC_quotes_V2.md, nothing else; the example is A1 (CARD_A1_V3.md), the stream rules follow D1 (CARD_D1_V1.md).

## 1. Purpose and meaning

**What it is.** The top of the book at a moment e. Per coin, from the row in force at e: the microprice (the ask weighted by the amount resting at the bid and the bid weighted by the amount at the ask: where the next trade leans), its distance from the mid in basis points, and the imbalance of the dollars resting at the best bid and the best ask. For the market: the spread of the median roster coin in basis points, and how far it is from its last 24 hours, as a robust z.

**What it is used for.** Is a coin's top leaning to the buyers or the sellers right now; is the market's book tight or stressed now against its own day. Built on it: D5 liquidity_latch (spread_z: set at 3 or more, released when the spread and depth z have stayed under 1 for 30 min).

**How to read it.**
- microprice: a price in USDT; equal to the mid when the bid and ask amounts are equal.
- micro_dev: + = the microprice above the mid (more resting at the bid than at the ask: a lean to the buyers), - = below; at most half the spread either way.
- ob_imb: +1 = every dollar at the top rests on the bid, -1 = on the ask, 0 = equal dollars.
- spread: the median coin's best ask less best bid, over the mid, in basis points.
- spread_z: 0 = the market spread is at its 24 h median; +3 = three robust deviations wider than usual (stress); negative = tighter than usual.
- Empty = the coin's book was not seen at e, its top could not be read, or (spread_z) its 24 h are too thin or flat; the reason says why. Never read empty as 0.
- The scale (what a wide spread is) is filled by the test run (T6): no measured number is written in step 1.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)







**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.** Every metric of the brief is in exactly one setting.

| Setting | Measure | Scope | Read at | Stream | Metrics |
|---|---|---|---|---|---|
| S01 | microprice, USDT, 10 decimals | coin | fire second | book_ticker | EF.ef_microprice |
| S02 | micro_dev, bps, 4 decimals | coin | fire second | book_ticker | EF.ef_micro_dev |
| S03 | ob_imb, -1 to +1, 6 decimals | coin | fire second | book_ticker | EF.ef_ob_imb |
| S04 | spread of the median coin, bps, 4 decimals | market | fire second | book_ticker | spread |
| S05 | spread_z, the robust z against the last 24 h, 4 decimals | market | fire second | book_ticker | spread_z |

**The scale and the limits.** Filled by the test run (T6).

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | File | Days read |
|---|---|---|
| book_ticker, USDT perpetual | book_ticker_<SYMBOL>_<YYYY-MM-DD>.csv.gz, through prod_reader_book_ticker_v2.py | D; D-1 (needed at e when e - 30 s is before 00:00 of D, rule 5; read for the 24 h of S05) |
| quotes, USDT perpetual (beside, switched off) | quotes_<SYMBOL>_<YYYY-MM-DD>.csv.gz, through prod_reader_quotes_v2.py | the same |
| roster | knowledge/roster/ROSTER_<monday>.csv | the week of D |
| the moment e | each minute end of D, or a moment the caller names (a fire) | |

Store: Expansion disk, volat_archive/pulled_20260910_eramap/tardis/binance-futures (paths_v1.STORE); packs in packs/book_ticker_v2 and packs/quotes_v2 (the readers').

**Outputs**: per coin (S01 to S03) and for the market (S04, S05), a value at each of the 1,440 minute ends of D (00:00 to 23:59) and at any moment e the caller names, or empty with its reason. With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | D2, its readers and stamper, each with sha16 |
| source | every file read, each with sha16 |
| as_of | e |
| known_at | the arrival of the row in force at e (coin); the latest arrival of the rows of the coins counted at e (market); e for an empty value |
| age_at_entry | at a fire: the fire moment less as_of |
| max_staleness | 30 s (the stream's normal gap, SOURCE_SPEC_book_ticker_V2 O2) |
| stale | true exactly when the value is empty BOOK_HOLE (coin), or empty with every coin BOOK_HOLE (market) |
| empty_reason | none, or the reason |

- Beside, switched off: each setting on the quotes stream ('<setting>.quotes_off', the JUDGE's ruling; V-QUOTES in the edge cases); the market's coverage, the coins counted at e ('S04.coverage', 'S05.coverage'; V-COV).
- A1's empty reasons that pass through: NO_ROSTER, NO_FILE, BAD_INPUT, ALL_COINS_EMPTY. New, for cases A1 has no name for: BOOK_HOLE (the book not seen at e, as D1), THIN_HISTORY (fewer than 720 values in the 24 h of S05), FLAT_HISTORY (the 24 h of S05 have no spread: MAD 0).
- Empty reasons: NO_ROSTER, NO_FILE, BOOK_HOLE, BAD_INPUT, ALL_COINS_EMPTY, THIN_HISTORY, FLAT_HISTORY.
- Flags: BAD_INPUT (a coin's reason as a flag: the market names a coin left out by its bad row while others count, as A1).

## 3. Where the information comes from, and how it is processed

**Source.** As D1 (CARD_D1_V1.md part 3, SOURCE_SPEC_book_ticker_V2.md): a row is one bookTicker message, the best bid and ask after any change (Q-B1, Q-T2); timestamp = E (Q-N1), local_timestamp = the arrival (Q-T2); the file of a day is cut by arrival, in arrival order (F4); the reader keeps every value exact and marks bad rows (why 1 to 6; why 1 and 2 have no stamp) and repeats (dup). Read only through prod_reader_book_ticker_v2.py; the quotes beside only through prod_reader_quotes_v2.py.

**Processing.** Each line is a requirement; its ruling is in brackets. Times are whole microseconds; P^b, q^b, P^a, q^a are the best bid price and amount and the best ask price and amount of a row, exact.
1. Rows: the coin's rows of D-1 (when its file is there) and D, in file order, D-1's file first; the two days brought to one scale; a row is bad when the reader marks it; a row with no stamp stands at the stamp and arrival of the row before it [D1 rules 1 and O6, O7].
2. The row in force at e: the last row read, in file order, stamped at or before e and received by e (good or bad) [the readers' in_force rule, the JUDGE's ruling; O1 A].
3. Seen: the coin's book is seen at e when a row read (good or bad) is stamped in [e - 30 s, e] and received by e; else the coin's value is empty BOOK_HOLE [D1 rule 6 at e; SOURCE_SPEC_book_ticker_V2 O2 A].
4. The coin's value is empty BAD_INPUT when the row in force is bad [O1 A].
5. Files: D's file is always needed; D-1's when e - 30 s is before 00:00:00 of D. A needed file missing, or only a .part file, makes the coin's value empty NO_FILE; a file with only its header or an empty gzip has no rows [D1 rule 8].
6. The first failing reason, in this order: NO_FILE, BOOK_HOLE, BAD_INPUT [A1 O4].
7. S01 microprice = (P^a q^b + P^b q^a) / (q^b + q^a) of the row in force, exact, rounded once to 10 decimals, half up [O2 A, Stoikov's weighted mid].
8. S02 micro_dev = (microprice - mid) / mid x 10,000, mid = (P^a + P^b) / 2, from the exact microprice, rounded once to 4 decimals, half up (a tie away from 0), written with 4 decimals, never -0.0000.
9. S03 ob_imb = (P^b q^b - P^a q^a) / (P^b q^b + P^a q^a), dollars at each level's own price, exact, rounded once to 6 decimals, half up (a tie away from 0), never -0.000000 [O3 A].
10. A coin's spread = (P^a - P^b) / mid x 10,000 basis points of the row in force, exact.
11. S04: the median of the spreads of the roster coins with a value at e (rules 2 to 6): the middle one, or the mean of the two middle ones for an even count; exact, rounded once to 4 decimals, half up. When no coin has a value: empty with the coins' common reason, else ALL_COINS_EMPTY; a coin left out by BAD_INPUT while others count is flagged BAD_INPUT:<coin>; the coverage (coins counted) beside [A1 rule 8, R4, O1; O4 A].
12. S05: z = (x - med) / (1.4826 x MAD): x = the exact S04 at e; the history = the exact S04 at every minute end after e - 24 h and before e that has a value; med = their median, MAD = the median of their distances to med (rule 11's median); exact, rounded once to 4 decimals, half up (a tie away from 0), never -0.0000. Empty: x's reason when x is empty; THIN_HISTORY when the history holds fewer than 720 values; FLAT_HISTORY when MAD is 0 [O5 A, O6 A, O7 A].
13. Stamps: known_at = the arrival of the row in force (coin), the latest arrival of the rows in force of the coins counted (S04, S05), e for an empty value; stale = true exactly when the value is empty BOOK_HOLE, or a market value is empty with every coin BOOK_HOLE; max_staleness 30 s [A1 S4].
14. day(D) gives the 1,440 minute ends of D, 00:00 to 23:59; at(e): every setting reads at e [A1 rules 12, 13]. One function gives both.
15. Roster: the coins of the week's roster file, read by their Binance symbols (PEPE is read as 1000PEPEUSDT); a coin off the roster is ignored; without a roster file every value is empty NO_ROSTER [A1 rules 8, 14].
16. Every file is checked against its expected sha16; a changed file stops the run and nothing is returned [A1 rule 15].
17. Quotes beside, switched off: rules 1 to 16 on the quotes stream, '<setting>.quotes_off' [the JUDGE's ruling].

**OPEN choices** (the recommended one first, applied; the JUDGE's lane rules them and the ruling is the A):
- O1 The top at e. A: the row in force (the readers' rule), empty BAD_INPUT when it is bad. B: the last good row in force (SOURCE_SPEC_book_ticker_V2's sentence), a bad row skipped.
- O2 The microprice. A: the ask weighted by the bid amount and the bid by the ask amount (Stoikov). B: the mid.
- O3 ob_imb. A: dollars at each level's own price (as D1). B: coin amounts.
- O4 The market spread. A: the median coin (the brief's words). B: the mean.
- O5 The 24 h of S05. A: the minute ends after e - 24 h and before e (1,439 at a minute end; D-2 never read). B: [e - 24 h, e).
- O6 How many values the history needs. A: 720, half of the 1,440 minute ends of a day. B: 2.
- O7 The scale of the z. A: 1.4826 x MAD (a normal's standard deviation; D5's 3 and 1 are in these units). B: MAD alone.

## 4. Edge cases

Each case is a small planted input and its exact answer; EDGES_D2_V1.tsv holds them as data in the grammar of plant_Q4_v2.py (plant_Q4_v1.py's grammar with every: and hist3:, its docstring; oracle_D2_v1.py parses the same). The background is D1's: every roster coin has a book_ticker and a quotes row at every whole second of D-1 and D, received 0.05 s after its stamp, repeating the last good top before it in its file (bid 100 x 10, ask 101 x 10 unless a top: item says); planted rows replace the row of their second; files in arrival order. Roster BTC and ETH for the coin cases, BTC, ETH and SOL for the market cases, unless said; the answer is BTC's; times are seconds from the minute end m (12:00 of D unless said). The background top gives S01 100.5000000000, S02 0.0000, S03 -0.004975 (1,000 against 1,010 dollars) and a coin spread of 99.5025 bps. hist3 on a coin: at each minute end m - j min (j = 1 to 1439) its top in force has the ask 101.1 (j = 1, 4, ...: spread 109.3983), 101.2 (j = 2, 5, ...: 119.2843) or 101 (j = 3, 6, ...: 99.5025): with hist3 on every roster coin the history of S05 at m holds 479, 480 and 480 values of the three, its median 109.3983 and its MAD 9.885985 (the high distance).

**The stream cases (D2 reads book_ticker itself; each mirrors the A1 or D1 stream case named):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file (A1 E1) | BTC's book_ticker file of D changed after its sha16 was taken | every setting refused, nothing returned |
| E2 | arrival after e (A1 E2) | ask amount 30 stamped -0.5 s, received +5 s | the row of -1 s is in force: S01 100.5000000000, S03 -0.004975, known_at -0.95 |
| E3 | arrival exactly at e (A1 E3) | the same row received at 0 | S01 100.2500000000, S02 -24.8756, S03 -0.503722, known_at 0 |
| E4 | silent at e (A1 E48, D1 E5) | no row after -40 s | S01 to S03 empty BOOK_HOLE, stale; quotes beside: 100.5000000000 |
| E5 | seen exactly (D1 E45) | no row after -30 s | S01 100.5000000000 (the row of -30 s is exactly 30 s old), known_at -29.95 |
| E6 | one second older | no row after -31 s | empty BOOK_HOLE |
| E7 | midnight (A1 E7) | at 00:00, ask amount 30 at 23:59:50 of D-1 | the row in force is D-1's 23:59:59: S01 100.2500000000 |
| E8 | midnight file (A1 E36) | at 00:00, BTC's file of D-1 missing | empty NO_FILE |
| E9 | D-1 needed exactly (D1 E35) | at a fire 30 s after 00:00, BTC's file of D-1 missing | S01 100.5000000000 (e - 30 s is 00:00:00, not before it) |
| E10 | D-1 needed, one microsecond earlier | the same at a fire 29.999999 s after 00:00 | empty NO_FILE |
| E11 | end of day (A1 E8) | at 23:59, ask amount 30 at -10 s | S01 100.2500000000 |
| E12 | known_at (A1 E9) | ask amount 30 stamped -0.5 s, received -0.2 s | S01 100.2500000000, known_at -0.2 |
| E13 | two rows of one millisecond (rule 2) | ask amount 30 then bid amount 30 (ask back to 10), both stamped -0.5 s, received -0.3 s and -0.2 s | the later in file order: S01 100.7500000000, S02 24.8756, S03 0.496259 |
| E14 | the file order, not the stamp (rule 2) | ask amount 30 stamped -0.4 s received -0.1 s; bid amount 30 stamped -0.5 s received -0.2 s | the last received is in force: S01 100.2500000000 |
| E15 | a bad row in force (A1 E15, E17) | a crossed row (bid 101 = ask 101) at -0.5 s; market roster BTC, ETH, SOL | BTC empty BAD_INPUT, not stale; S04 99.5025 (ETH and SOL), flagged BAD_INPUT:BTC, coverage 2 |
| E16 | a bad row not in force (D1 E17) | a crossed row at -10 s | S01 100.5000000000 (the rows after it are good) |
| E17 | a line of another symbol after the last row (D1 E19) | a line of the symbol XXXUSDT between the rows of -1 s and 0 s | it stands at -1 s and is the row in force: empty BAD_INPUT |
| E18 | a 1000-symbol coin and a coin off the roster (A1 E21) | roster PEPE (1000PEPEUSDT) and ETH; PEPE's top bid 0.01 x 100,000, ask 0.0101 x 100,000; SOL off the roster with a row | PEPE: S01 0.0100500000, S02 0.0000, S03 -0.004975; SOL ignored |
| E19 | D's file missing (A1 E26) | BTC's book_ticker file of D not there | empty NO_FILE, not stale; quotes beside: 100.5000000000 |
| E20 | an empty gzip | BTC's file of D a 20-byte gzip | empty BOOK_HOLE, stale |
| E21 | a file with only its header | BTC's file of D: the header line | empty BOOK_HOLE |
| E22 | an unfinished download | only a .part file of D | empty NO_FILE |
| E23 | no roster (A1 E30) | no roster file | every setting empty NO_ROSTER |
| E24 | a full day (A1 E50) | a whole day | 1,440 rows per coin setting and coin, and for the market |
| E25 | two calls (A1 E46) | ask amount 30 at -10 s; a fire exactly at m | the fire read equals the minute-end read: S01 100.2500000000 |
| E26 | a read at a fire (A1 E35) | ask amount 30 at +20 s received +21 s; a fire 30 s after m | the row of +29 s is in force: S01 100.2500000000, known_at +29.05 |

**D2's own cases (every boundary of part 3):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E27 | the three values (rules 7 to 9) | the ask amount to 30 at -10 s | S01 100.2500000000, S02 -24.8756, S03 -0.503722 (1,000 against 3,030 dollars) |
| E28 | the microprice rounded once at its 11th decimal (rule 7) | bid 100 x 1, ask 101 x 2,047 at -10 s | S01 100.0004882813 (204,801 / 2,048 = 100.00048828125, half up); S02 -49.7027; S03 -0.999033 |
| E29 | micro_dev never -0.0000 (rule 8) | the ask amount to 10.000001 at -10 s | S02 0.0000 (-0.0000025 rounds to 0); S01 100.4999999750 |
| E30 | ob_imb half up (rule 9) | bid 100 x 10,000.005, ask 125 x 7,999.996 at -10 s | S03 0.000001 (1 over 2,000,000 dollars); S01 113.8888950617; S02 123.4573 |
| E31 | the median of an odd count (rule 11) | roster BTC, ETH, SOL; ETH's ask 101.2, SOL's ask 103 at -10 s | S04 119.2843 (ETH, between 99.5025 and 295.5665), coverage 3 |
| E32 | the median of an even count (rule 11) | ETH's ask 101.2 at -10 s; SOL silent after -40 s | S04 109.3934 (the mean of 99.5025 and 119.2843), coverage 2 |
| E33 | every coin out for one reason (rule 11) | roster BTC and ETH, both silent after -40 s | S04 and S05 empty BOOK_HOLE, stale |
| E34 | coins out for different reasons (A1 E6) | BTC silent after -40 s, ETH's file of D missing | S04 empty ALL_COINS_EMPTY, not stale |
| E35 | the market at a fire (A1 E33) | SOL's ask 103 at +20 s received +21 s; ETH's ask 101.2 at -10 s; a fire 30 s after m | S04 119.2843 at the fire (99.5025, 119.2843, 295.5665) |
| E36 | a flat history (rule 12) | the background only | S04 99.5025; S05 empty FLAT_HISTORY |
| E37 | spread_z, a wide market (rule 12) | hist3 on BTC, ETH and SOL; the ask 103 on all three at -30 s | S04 295.5665; S05 12.7017 ((295.5665 - 109.3983) / (1.4826 x 9.885985)) |
| E38 | spread_z at the median (rule 12) | hist3 on BTC, ETH and SOL | S04 109.3983 (the rows of -90 s in force); S05 0.0000 |
| E39 | spread_z below 0 (rule 12) | hist3 on the three; the ask 101 on all three at -30 s | S04 99.5025; S05 -0.6752 |
| E40 | a thin history (rule 12, O6) | hist3 on the three and the ask 103 at -30 s; the three files of D-1 missing | S04 295.5665; S05 empty THIN_HISTORY (719 values: 00:01 to 11:59 of D) |
| E41 | the history exactly 720 (rule 12, O6) | the same at m 12:01 | S05 12.7017 (720 values, 00:01 to 12:00: 240 of each level, the same median and MAD) |
| E42 | spread_z with the market empty at e (rule 12) | hist3 on the three; the three silent after -40 s | S05 empty BOOK_HOLE, stale |
| E43 | quotes beside (rule 17) | the ask amount 30 on book_ticker and the bid amount 15 on quotes at -10 s | S01 100.2500000000; quotes beside: 100.6000000000 |
| E44 | a coin off the market, one left (rule 11) | roster BTC, ETH, SOL: ETH and SOL silent after -40 s | S04 99.5025 (BTC alone), coverage 1 |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as files (plant_Q4_v2.py), run through the producer (prove_D2_v1.py): a case at m through day(), a case at a fire through at() | every setting the case is about gives its exact answer, flags, stated stamps and stated variants; E1 refused |
| T2 Two readings | each case through the independent reading (oracle_D2_v1.py): edges_check_v14.py --card | it equals the hand answer (EDGES D2 PASS, SELFTEST ALL EXPECTATIONS HOLD) |
| T3 Real days | 17 Sep (then 28 Jul and 19 Aug): every setting and the quotes beside, at every minute end, for 3 coins and the market | every value, reason and flag equals the independent reading on the day's raw rows (oracle_D2 real_day), or the difference is explained to the row |
| T4 Stamps and empties | every value of a day() run | the 8 stamps filled through the stamper; empty never 0; known_at never after as_of; the stamper refuses a value beside a reason and a known_at after as_of |
| T5 Same bytes | day() run twice on 17 Sep | the same hash |
| T6 Levels | from T3 | the per-coin and market scale written into part 1 (not run in this edition) |

## Edition 3 (= edition 2): its tests (CLK, 7 Oct 2026)

- T1 (the edition against the one before): job 9093 (d2_t1_v2.py 3713bb35b55c11d5; job 9083, d2_t1_v1.py, the same T1 PASS, ended rc 3 on its third break): _inforce on 3,000 planted cases (keys in and out of order, rows not their own); coin_tops of TRX, SOL and ETH of 20 Jul, both streams, at the day call's 2,880 moments (the minute ends of D-1 and D); coin_job of TRX and ETH: equal to prod_D2_v1's (ETH book_ticker: cpu 4.2 -> 3.1 s).
- T2 (planted breaks caught): job 9093: the keys never sorted; every row taken as its own; D-1's tail dropped: 3 of 3.
- T3 (the values): no value changes: T5 gives the bodies of the final parts byte for byte (19 Jul r6 and 20 Jul r7, built by prod_D2_v1).
- T4 (stamps): job 9107: every row of both T5 files through prod_D2_v2's stamp_rows(): 328,320 rows stamped, 0 refused, each day.
- T5 (byte-identical to the final parts): job 9084 (t5_speed_v5.py c7b91b10c75d5159, day(D, workers=8, budget_mb=4000), l0b_write_v2, the banner line apart): 19 Jul 44e9a06dca1da0d8 = volat_l0b/20260719_r6/D2.tsv.gz (328,321 lines), cpu 34.6 s, day() 26.6 s, peak 3,561 MB; 20 Jul 0c9a60f41b2ba423 = volat_l0b/20260720_r7/D2.tsv.gz, cpu 39.7 s, day() 25.7 s, peak 5,651 MB (pool 8834: 38 s cpu, 17.3 GB). The T5 files: work_CLK/speed/t5_9084/20260719/D2.tsv.gz and 20260720/D2.tsv.gz.

INSTALL PASS D2 prod_D2_v2.py c497655d54510ff0 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9093,9084,9107
