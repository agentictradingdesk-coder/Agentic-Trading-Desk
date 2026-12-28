# E3 basis: the card (edition 1)

Producer E3: 3 metrics in 3 settings. Stream: the Binance derivative ticker (USDT perpetuals), through Tardis. Status: defined, built and tested in one pass (steps 1 to 3, the JUDGE lane, 5 Oct 2026). Written from registers/BRIEF_E3_V1.md (its section 6 ignored), registers/SOURCE_SPEC_derivative_ticker_V2.md (F and Q ids below are its facts and quotes) and the example of A1 (registers/CARD_A1_V3.md); its reading rules are E2's (registers/CARD_E2_V1.md rules 1 to 6), for the mark and the index of one row. No measured level is written here: the scale and the limits come from the test run (T6).

## 1. Purpose and meaning

**What it is.** The basis of a coin's perpetual: how far its mark price stands above (premium) or below (discount) its index price, in basis points of the index (1 bp = 0.01 percent), at a moment e, as Binance reports both in one markPrice message (Q-B1, Q-M1). And for the market: how fast the basis moves, in bp per minute, over the last 60 s and the last 300 s, the median over the roster coins.

**What it is used for.** Are buyers of the perpetual paying up over spot (a premium growing) or is the perpetual sold below spot (a discount), on one coin, and is the whole market's premium expanding or collapsing now. Built on it: none.

**How to read it.**
- S01 = 0: mark equal to index. Positive: the perpetual above the index (longs paying up). Negative: below. Empty = not known; the reason says why. Never read empty as 0.
- S02 and S03: positive = the market's premium rising (expanding), negative = falling (collapsing); 0 = the middle coin's basis unchanged over the window.
- Binance pushes markPrice every second (Q-B1, F3: a row every 1.0 s at the middle coin-day): mark and index on a row are one moment, so the basis is never a mix of two moments (rule 1).
- The mark is the index plus a smoothed premium (Binance's construction, not quoted here): the basis is small, a few bp at most on a quiet coin; its scale is measured in T6.
- At a fire, S01 shows the last full minute end (up to 60 s old); S02 and S03 the windows ending at the fire.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)








**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)











**The settings.**

| Setting | Venue | Quantity | Window | Scope | Read at | Aggregate | Metrics |
|---|---|---|---|---|---|---|---|
| S01 | Binance | basis | at e | coin | minute end | 10,000 x (mark - index) / index, one row | CUBE.basis_bps |
| S02 | Binance | speed | 60 s | market | fire second | median over the coins of (basis at e - basis at e - 60 s) per minute | basis_vel_60s |
| S03 | Binance | speed | 300 s | market | fire second | median over the coins of (basis at e - basis at e - 300 s) / 5 per minute | basis_vel_300s |

**The scale and the limits:** filled by the test run (T6).

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | File | Days read |
|---|---|---|
| Binance derivative ticker: mark_price, index_price, local_timestamp | derivative_ticker_<SYM>_<day>.csv.gz (store binance-futures) | D; D-1 when a read finds no row of D carrying both by its moment (at 00:00) or the moment lies in D-1 (a window crossing 00:00) |
| roster | knowledge/roster/ROSTER_<monday>.csv | the week of D |
| the moment e | given by the caller (a fire second) | |

Store: Expansion disk, volat_archive/pulled_20260910_eramap/tardis/binance-futures. Read only through code/prod_reader_derivative_ticker_v2.py.

**Outputs**, per setting:
- For each coin (S01) or the market (S02, S03): a value at each of the 1,440 minute ends of D (00:00 to 23:59), and at any moment the caller names. A value is in bp (S01) or bp per minute (S02, S03), rounded once, half away from zero, to 4 decimals; or empty with its reason.
- With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | E3, its reader and the stamper, each with sha16 |
| source | every file read, each with sha16 |
| as_of | e |
| known_at | the arrival of the row the basis is read from; for a speed, that of the read at e; for the market, the latest over the coins counted; e when empty |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | the stream's one silence level, 61.0 s |
| stale | true when the value is empty because its row is older than max_staleness (STALE_VALUE), for the market when every coin's reason is |
| empty_reason | none, or the reason |

- Beside, switched off: S01 at the fire second when read at a fire (.fire_second_off); S01 at any age, never STALE_VALUE (.any_age_off); the coins counted (S02.coverage, S03.coverage).
- Empty reasons: NO_ROSTER, NO_FILE, BAD_INPUT, NO_VALUE, STALE_VALUE, ALL_COINS_EMPTY.
- Flags: DUPLICATE_ROW, BAD_INPUT.

NO_ROSTER, NO_FILE, BAD_INPUT and ALL_COINS_EMPTY are A1's; NO_VALUE and STALE_VALUE are E2's. No new reason. A1's TRADES_HOLE, THIN_FEED, USDC_MISSING and NO_RATE_BASE do not pass through: E3 reads no trades and the ticker is the USDT perpetual only.

## 3. Where the information comes from, and how it is processed

**Source.** Tardis CSV files of the Binance derivative ticker (quoted word for word in the source spec): a row is the whole state of the contract when one of its values changed (Q-D1, Q-M2); mark_price is p "Mark price" and index_price i "Index price" of the markPrice message (Q-B1), set together on the state by one message (Q-M1: updateIndexPrice and updateMarkPrice of the same message), pushed every second (Q-B1, F3); local_timestamp is the arrival; an empty field is not known in this state (F7, F9). A price is above 0 on a good row (the reader's rule).

**Processing.** Each line is a requirement; its ruling is in brackets.
1. The basis at a moment tau is read from ONE row: the last good row received by tau (local_timestamp at or before tau) that carries both mark_price and index_price, in the file of the day of tau, else in the file of the day before (the readers' rulings; E2 rule 1 for the pair: mark and index of one markPrice message are one moment, Q-M1). Its known_at is that row's arrival; its age is tau less known_at.
2. The files a read touches: the file of the day of tau; and the file of the day before when the first has no good row carrying both received by tau. A touched file missing, or only a .part file: NO_FILE; a touched file that cannot be read whole: BAD_INPUT; a file with only its header, or a 20-byte empty gzip, is a file with no rows (E2 rule 2).
3. A bad row of a touched file that comes later in the file than the row the basis is read from, and is received by tau, makes the read BAD_INPUT; a bad row with no arrival of its own is received when the row before it in the file was (E2 rule 3).
4. No good row carrying both received by tau in the touched files: NO_VALUE (E2 rule 4).
5. The row's age over the stream's one silence level, 61.0 s (F6): STALE_VALUE, stale; an age of exactly the level is not over it (E2 rule 5). Beside, switched off: S01 at any age (.any_age_off).
6. A read carries the first reason that applies, in this order: NO_FILE, BAD_INPUT, NO_VALUE, STALE_VALUE (E2 rule 6).
7. Basis (S01): b = 10,000 x (mark - index) / index of the row of rule 1, exact; rounded once, half away from zero, to 4 decimals (OPEN O2).
8. Speed of a coin over W (60 s for S02, 300 s for S03): (b(e) - b(e - W)) x 60 s / W, in bp per minute, from the exact bases of the two reads (OPEN O1). Empty when a read is empty: the reason of the read at e first, then that of e - W. known_at = that of the read at e.
9. Market speed (S02, S03): over the coins of e's roster whose speed has a value, the median: the middle one, and for an even count the mean of the two middle ones, exact; then rounded once, half away from zero, to 4 decimals (A1 rule 2). Coverage beside: the coins counted (A1 O1). No coin counted: empty with their common reason, else ALL_COINS_EMPTY (A1 rule 8); stale when every coin's reason is STALE_VALUE. known_at = the latest over the coins counted.
10. Flags: DUPLICATE_ROW:<coin> when a row a value is read from is a repeated line (A1 R3); on the market, the flags of the coins counted, and BAD_INPUT:<coin> for a coin left out by BAD_INPUT while others count. An empty value carries no flag (A1 rule 10, O8).
11. At a fire: S01 (minute end) gives the last full minute end, with the value at the fire second beside (.fire_second_off); S02 and S03 (fire second) the windows ending at the fire second (A1 rule 12).
12. A read near 00:00 reads the file of D-1 (rule 1); a window crossing 00:00 reads its start in D-1 (rule 2).
13. The coins are those of the week's roster file, by their Binance symbols (1000PEPE stays 1000PEPE); a coin off the roster is ignored. Without a roster file every value is empty NO_ROSTER (A1 rules 8 and 14).
14. Every file is checked against its expected sha16; a changed file stops the run (REFUSED), and nothing is written (A1 rule 15).

**Open choices (OPEN: the recommended one first, applied).**
- O1 How fast the basis moves. (a) APPLIED: the change of the basis over the window, per minute: exact, every move inside the window counted once at its ends. (b) an EMA of the per-row speed with a 60 s or 300 s time constant (the record's description "EMA 60 s"): its exponential weights are not exact decimals and its start depends on how far back it is run.
- O2 The unit and rounding. (a) APPLIED: bp of the index, rounded once, half away from zero, to 4 decimals (the speed from the exact bases). (b) the exact fraction, unrounded.
- O3 The venue. (a) APPLIED: Binance (mark and index of one markPrice message, the spec's basis). (b) Hyperliquid mark against its oracle price (HL spec: "Basis on this venue is mark less oracle"), not set beside Binance here.
- O4 The pair. (a) APPLIED: mark and index of one row (one moment). (b) each field's own last row (the two may be of two moments after a restart that emptied one of them).

## 4. Edge cases

Each case is a small planted input and its exact answer (the plant grammar: code/plant_E_v2.py's docstring; the data: registers/EDGES_E3_V1.tsv). Roster BTC and ETH unless said otherwise; times are seconds before (-) or after the minute end m (12:00 of 21 Aug 2026 unless said); a coin-scope answer is BTC's. The background: every roster coin's Binance file has a row stamped at every whole second of D-1 and D, received 0.05 s later (the last by m at -0.95), mark and index 100. So a quiet minute gives S01, S02 and S03 = 0. A mark of 101 against an index of 100 is a basis of 100 bp; 100.01 is 1 bp.

**Shared with every producer that reads a stream (A1's stream cases, by A1's ids, planted on the derivative ticker):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | BTC's Binance file of D changed after its sha16 was taken | every setting refused, nothing written |
| E2 | arrival | mark 101 stamped at -1 s, received 5 s after m | S01 0 (known_at -0.95); S02 0 |
| E3 | arrival | the same row received exactly at m | S01 100, known_at 0; S02 50 (BTC 100, ETH 0); S03 10 |
| E7 | midnight | at 00:00: mark 101 at -30 s (23:59:30 of D-1) | S01 100, known_at -0.95 (the row of D-1); S02 50 |
| E8 | end of day | at 23:59: mark 101 at -30 s | S01 100; S02 50 |
| E9 | stamps | mark 101 at -29.5 s, then no row to m | S01 100, known_at -29.5, not stale; S02 50, known_at -0.95 (ETH's row) |
| E16 | bad row, one coin | roster BTC; open interest -1 at -0.5 s | S01 and S02 empty BAD_INPUT, no flag, not stale |
| E17 | bad row, two coins | the same on BTC; ETH quiet | S01 empty BAD_INPUT; S02 0, flagged BAD_INPUT:BTC, coverage 1 |
| E21 | roster | roster 1000PEPE and ETH; 1000PEPE mark 0.0101, index 0.01 at -10 s; SOL, off the roster, mark 200 | S01 100; S02 50; SOL ignored |
| E26 | files | BTC's file of D missing; ETH's a 20-byte empty gzip | S01 empty NO_FILE, not stale; S02 empty ALL_COINS_EMPTY (ETH reads D-1's last row, 12 h old: STALE_VALUE), not stale |
| E28 | quiet | no planted row | S01, S02, S03 0; coverage 2 |
| E30 | no roster | no roster file | every setting empty NO_ROSTER |
| E31 | partial | roster BTC, ETH, SOL; SOL's file of D missing; BTC mark 100.01 at -10 s | S02 0.5 (BTC 1, ETH 0), coverage 2 |
| E32 | repeated row | the last row by m written twice | S01 0, S02 0 and S03 0, flagged DUPLICATE_ROW:BTC |
| E36 | midnight file | at 00:00, BTC's file of D-1 missing | S01 empty NO_FILE; S02 0 (ETH), coverage 1 |
| E38 | order of reasons | BTC silent from -80 s, a bad row at -5 s | S01 empty BAD_INPUT (before STALE_VALUE), not stale |
| E39 | flags of a left-out coin | BTC silent from -80 s and its last row repeated | S01 empty STALE_VALUE; S02 0 (ETH), no flag, coverage 1 |
| E40 | flags of an empty value | the same, roster BTC | S01 and S02 empty STALE_VALUE, stale, no flag |
| E47 | known_at | silent from -21 s; mark 101 at -20 s, 102 at -9.5 s | S01 200, known_at -9.5 |
| E48 | stale | roster BTC; no row after -62 s | S01 and S02 empty STALE_VALUE, stale; any age beside: 0 |
| E49 | late rows | mark 101 stamped and received at +10 s | S01 0 at m |
| E50 | a full day | a whole day | 1,440 rows per coin (S01) and for the market (S02, S03) |

A1's other stream cases do not apply here: E4, E5, E6, E22 to E25, E37 and E51 are about the trades feed, E13, E14, E15 and E29 about a liquidation's dollars and side, E18 to E20 about the USDC contract, E12 and E27 are replaced by E3's own windows (E67, E68, E75) and roundings (E62 to E64, E72).

**E3's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E60 | a premium | mark 101 at -10 s | S01 100 |
| E61 | a discount | mark 99.5 at -10 s | S01 -50 |
| E62 | rounding, a half up | mark 100.0000005 at -10 s | S01 0.0001 (exactly 0.00005) |
| E63 | rounding, a half down | mark 99.9999995 at -10 s | S01 -0.0001 (exactly -0.00005: half away from zero) |
| E64 | rounding under a half | mark 100.0000004 at -10 s | S01 0 (exactly 0.00004) |
| E65 | one row, one moment | mark 101 at -40 s; the mark empty from -30 s (a restart); index 50 at -20 s | S01 100, known_at -30.95 (the last row carrying both); each field's own last row would give 10,200 |
| E66 | the speeds | mark 100.01 at -30 s | S02 0.5 (BTC 1, ETH 0); S03 0.1 (BTC 0.2) |
| E67 | the start of a speed received at e - 60 s | mark 100.01 received exactly at -60 s | S02 0 (the start is 1) |
| E68 | just after it | mark 100.01 received at -59.999999 s | S02 0.5 (the start is 0) |
| E69 | the median of three | roster BTC, ETH, SOL; BTC mark 100.02, ETH 100.01 at -30 s | S02 1 (2, 1, 0); S03 0.2 |
| E70 | a coin with no speed | no BTC row received between -130 and -50 s | S01 0; S02 0, coverage 1 (BTC's start 70.95 s old); S03 0, coverage 2 |
| E71 | a fire | mark 100.01 at +20 s; a fire at +30 s | S01 0, fire second beside 1; S02 0.5; S03 0.1 |
| E72 | the median rounded once | BTC mark 100.0000005, ETH 100.0000004 at -30 s | S02 0 (exactly 0.000045; rounding each coin first would give 0.0001); S01 0.0001 |
| E73 | the level, exactly | no background row after -61.05 s; mark 101 received at -61 s | S01 100, known_at -61, not stale |
| E74 | just over it | the same row at -61.000001 s | S01 empty STALE_VALUE, stale; any age beside: 100 |
| E75 | a window crossing 00:00 | m 00:02; mark 100.01 at -150 s (23:59:30 of D-1) | S03 0.1 (BTC 0.2: the start, 23:57 of D-1, is 0); S02 0 |
| E76 | a fire exactly at a minute end | mark 101 at -30 s; a fire at +0 s | S01 100, fire second beside 100; S02 50 |
| E77 | every coin out, two reasons | BTC no row after -62 s; ETH's file of D missing | S02 empty ALL_COINS_EMPTY, not stale |
| E78 | every coin out, one reason | no row of BTC or ETH after -62 s | S02 and S03 empty STALE_VALUE, stale |
| E79 | no value yet | at 00:00, BTC's file of D-1 has only its header | S01 empty NO_VALUE, not stale; S02 0 (ETH), coverage 1 |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as real files (code/plant_E_v2.py), run through code/prod_E3_v1.py: day() at m, at() at a fire (code/prove_E3_v1.py) | every setting the case is about gives its exact answer, flags, stated stamps and variants; a changed file stops the run (REFUSED) |
| T2 Two readings | each case through the independent reading (code/oracle_E3_v1.py), before building: code/edges_check_v14.py --card | it equals the hand answer; the checker's self-test holds |
| T3 Real day | 17 Sep 2026: S01 of 3 coins (BTC, PEPE as 1000PEPEUSDT, HYPE) and S02, S03 of the market, at every minute end | every value equals the independent reading run on the day's rows (parsed from the raw files apart from the reader); every difference explained to the row |
| T4 Stamps and empties | every value of the real day | the 8 stamps filled through stamp_rows; empty never 0; known_at never after as_of |
| T5 Same bytes | day() of 17 Sep run twice | the same hash |
| T6 Levels | from T3 | the per-coin and market scale written into part 1 (not in this pass) |

Breaks (step 3): one rule of the producer changed in memory, the cases it touches run; every break must fail.
