# E2 open_interest: the card (edition 1)

Producer E2: 8 metrics in 7 settings. Streams: the derivative tickers of Binance (USDT perpetuals) and Hyperliquid, through Tardis. Status: defined, built and tested in one pass (steps 1 to 3, the JUDGE lane, 4 and 5 Oct 2026). Written from registers/BRIEF_E2_V1.md (its section 6 ignored), registers/SOURCE_SPEC_derivative_ticker_V2.md (F and Q ids below are its facts and quotes; "HL F" are those of registers/SOURCE_SPEC_hl_derivative_ticker_V2.md) and the example of A1 (registers/CARD_A1_V3.md). No measured level is written here: the scale and the limits come from the test run (T6).

## 1. Purpose and meaning

**What it is.** The open interest of one coin's perpetual contract: how many contracts are open (every contract is one long and one short position), as the venue reports it through Tardis, at a moment e; its change over a window ending at e, in percent of the value at the window's start; on Binance or on Hyperliquid. For the market: the mean, over the roster coins, of each coin's Binance change over the last minute. The level is in the contract's own unit (coins; thousands of coins for a 1000x symbol, kPEPE on Hyperliquid), as the file gives it.

**What it is used for.** Are positions being opened (open interest rising) or closed (falling), in one coin or across the market, now. Built on it: A7 oi_since_wave (the open interest change since a liquidation wave began).

**How to read it.**
- The level counts open contracts; empty = not known, and the reason says why. Never read empty as 0.
- A change of 0 = the same level at both ends. Positive = positions opened. Negative = positions closed, by choice or forced (A1 tells which part was forced).
- Binance sends the open interest as a snapshot about every 6 s (Q-D2; F3: 6.0 s at the middle coin-day): a 60 s change spans about 10 snapshots, a 600 s change about 100. Hyperliquid's changes every 10.3 s at the middle coin-day and a quiet coin holds it for minutes (HL F5).
- The levels of two coins are not comparable (each in its own unit); the percent changes are.
- Every row is the whole state of the contract (Q-D1, Q-M2): the value on a row is the last one known, so its age is the age of the row that carries it, not the time since it last changed.
- After a restart of Tardis's state the Binance open interest stays empty up to 45 s at the middle coin-day (6,348 s at most, F9): the last value stands with its age, up to the stream's silence level.
- At a fire, a minute-end setting shows the last full minute end (up to 60 s old); a fire-second setting shows the value at the fire.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)











**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)











**The settings.**

| Setting | Venue | Quantity | Window | Scope | Read at | Aggregate | Metrics |
|---|---|---|---|---|---|---|---|
| S01 | Binance | level | at e | coin | fire second | the value at e | EF.ef_oi_bn_level |
| S02 | Binance | level | at e | coin | minute end | the value at e | m1_oi, m5_oi |
| S03 | Binance | carried | 60 s | coin | minute end | 1 when no row carrying it arrived in the 60 s, else 0 | m1_oi_carried |
| S04 | Binance | change | 600 s | coin | fire second | percent of the value at e - 600 s | EF.ef_oi_bn_pct_10m |
| S05 | Hyperliquid | level | at e | coin | minute end | the value at e | CUBE.hl_oi |
| S06 | Hyperliquid | change | 600 s | coin | fire second | percent of the value at e - 600 s | EF.ef_oi_hl_pct_10m |
| S07 | Binance | change | 60 s | market | minute end | mean over the coins of the percent change | oi_vel |

m5_oi is the same value as m1_oi (M5 reads M1's open interest, the brief): it goes with its twin in S02.

**The scale and the limits:** filled by the test run (T6).

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | File | Days read |
|---|---|---|
| Binance derivative ticker: open_interest, local_timestamp | derivative_ticker_<SYM>_<day>.csv.gz (store binance-futures) | D; D-1 when a read at tau finds no row of D carrying the value by tau (at 00:00) or tau lies in D-1 (a window crossing 00:00) |
| Hyperliquid derivative ticker: the same fields | derivative_ticker_<NAME>_<day>.csv.gz (store hyperliquid; NAME = the coin, k<coin> for a 1000x symbol) | the same |
| roster | knowledge/roster/ROSTER_<monday>.csv | the week of D |
| the moment e | given by the caller (a fire second) | |

Store: Expansion disk, volat_archive/pulled_20260910_eramap/tardis/binance-futures and tardis/hyperliquid. Read only through code/prod_reader_derivative_ticker_v2.py and code/prod_reader_hl_derivative_ticker_v1.py.

**Outputs**, per setting:
- For each coin (S01 to S06) or the market (S07): a value at each of the 1,440 minute ends of D (00:00 to 23:59), and at any moment the caller names. A value is the level as the file gives it, exact (S01, S02, S05); 0 or 1 (S03); a percent rounded to 4 decimals (S04, S06, S07); or empty with its reason.
- With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | E2, its two readers and the stamper, each with sha16 |
| source | every file read, each with sha16 |
| as_of | e |
| known_at | the arrival of the row the value is read from; for a change, the later of its two rows (the read at e); for the market, the latest over the coins counted; e when empty |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | the stream's one silence level: 61.0 s (Binance settings) or 261.3 s (Hyperliquid settings) |
| stale | true when the value is empty because its row is older than max_staleness (STALE_VALUE) |
| empty_reason | none, or the reason |

- Beside, switched off: the value at the fire second for a minute-end setting read at a fire (.fire_second_off); the value at any age, never STALE_VALUE (.any_age_off: S01, S02, S04, S05, S06); the market's coverage, the coins counted (S07.coverage).
- Empty reasons: NO_ROSTER, NO_FILE, BAD_INPUT, NO_VALUE, STALE_VALUE, ZERO_BASE, ALL_COINS_EMPTY.
- Flags: DUPLICATE_ROW, BAD_INPUT.

NO_ROSTER, NO_FILE, BAD_INPUT and ALL_COINS_EMPTY are A1's. New, for cases A1 has no name for: NO_VALUE (no row carrying the open interest received yet, in D or D-1), STALE_VALUE (the value's row older than the stream's silence level), ZERO_BASE (a change whose start value is 0: no base). A1's TRADES_HOLE, THIN_FEED, USDC_MISSING and NO_RATE_BASE do not pass through: E2 reads no trades and the tickers are USDT perpetuals only.

## 3. Where the information comes from, and how it is processed

**Source.** Tardis CSV files of the derivative ticker (quoted word for word in the two source specs):
- a row is the whole state of the contract as Tardis held it when one of its values changed (Q-D1, Q-M2); open_interest is Binance's REST snapshot "about every 6 seconds per instrument" (Q-D2, Q-B3) and Hyperliquid's ctx.openInterest (HL Q-M4), in contracts of the symbol (the unit is assumed, the docs give none);
- local_timestamp is the arrival at Tardis; on Hyperliquid timestamp equals it (HL F2); on Binance timestamp is an earlier message's on an open interest row (F9);
- empty = not known in this state (the start of a day's file, after a restart), never 0 (F7, F9).

**Processing.** Each line is a requirement; its ruling is in brackets. "The readers' rulings" are those of the two specs as applied in the readers (Binance O1 to O4, Hyperliquid O1 to O3).
1. The value of a field at a moment tau: the field on the last good row received by tau (local_timestamp at or before tau) that carries it, in the file of the day of tau, else in the file of the day before (the readers' rulings: a value's time is its arrival; the value at a moment is the last row received by then). Its known_at is that row's arrival; its age is tau less known_at. A row the readers mark bad never carries a value.
2. The files a read at tau touches: the file of the day of tau; and the file of the day before when the first has no good row carrying the field received by tau. A touched file missing, or only a .part file: NO_FILE. A touched file that cannot be read whole (the reader's BROKEN): BAD_INPUT. A file with only its header, or a 20-byte empty gzip, is a file with no rows.
3. A bad row (the reader's bad: not 11 fields, a stamp missing or not a whole number, exchange or symbol not the file's, a value not a finite number or out of its range, no value at all) of a touched file that comes later in the file than the row the value is read from, and is received by tau, makes the read BAD_INPUT (A1 rule 4 in its ticker form). A bad row with no arrival of its own is received when the row before it in the file was.
4. No good row carrying the field received by tau in the touched files: NO_VALUE.
5. The value's age over the stream's one silence level, 61.0 s on Binance (F6), 261.3 s on Hyperliquid (HL F6): STALE_VALUE, stale (the readers' rulings: after a restart the last known value stands with its age; one silence level per stream). An age of exactly the level is not over it. Beside, switched off: the value at any age (.any_age_off) (OPEN O1).
6. A read carries the first reason that applies, in this order: NO_FILE, BAD_INPUT, NO_VALUE, STALE_VALUE.
7. Level (S01, S02, S05): the open interest at e by rule 1, exact as the file gives it (no rounding; trailing zeros dropped).
8. Change (S04, S06, and each coin of S07): 100 x (OI(e) - OI(e - W)) / OI(e - W), W = 600 s (S04, S06) or 60 s (S07), both values by rule 1 on the same venue. Empty when a read is empty: the reason of the read at e first, then that of e - W. OI(e - W) = 0: empty ZERO_BASE. Exact, then rounded once, half away from zero, to 4 decimals of a percent (OPEN O2). known_at = that of the read at e.
9. Carried (S03): 1 when the row the value at e is read from arrived at or before e - 60 s (no good row carrying the open interest arrived in the 60 s ending at e), else 0. Empty only by rules 2 to 4 (NO_FILE, BAD_INPUT, NO_VALUE), never STALE_VALUE: an old value is what it reports (1).
10. Market (S07): the mean, over the roster coins whose 60 s change (rule 8, Binance) has a value, of those changes, exact, then rounded once, half away from zero, to 4 decimals (A1 rule 2: rounded once), with the coverage (the coins counted) beside (A1 O1). No coin counted: empty with their common reason, else ALL_COINS_EMPTY (A1 rule 8); that empty value is stale when every coin's reason is STALE_VALUE. The coins' own units are never averaged (OPEN O3).
11. Flags: DUPLICATE_ROW:<coin> when a row a value is read from is a repeated line (the reader's dup) (A1 R3); on the market, the flags of the coins counted, and BAD_INPUT:<coin> for a coin left out by BAD_INPUT while others count. An empty value carries no flag (A1 rule 10, O8).
12. At a fire: a minute-end setting gives the last full minute end, with the value at the fire second beside (.fire_second_off); a fire-second setting gives the value at the fire second (A1 rule 12).
13. A read near 00:00 reads the file of D-1 (rule 1); a window crossing 00:00 reads its start in D-1.
14. The coins are those of the week's roster file, by their Binance symbols (1000PEPE stays 1000PEPE; its Hyperliquid file is kPEPE); a coin off the roster is ignored. Without a roster file every value is empty NO_ROSTER (A1 rules 8 and 14).
15. Every file is checked against its expected sha16; a changed file stops the run (REFUSED), and nothing is written (A1 rule 15).

**Open choices (OPEN: the recommended one first, applied).**
- O1 A value older than the stream's silence level. (a) APPLIED: empty STALE_VALUE, stale: the stamper's max_staleness is "the oldest input still allowed", as A1 empties a coin whose feed went quiet. (b) beside, switched off (.any_age_off): the value stands at any age.
- O2 The unit and rounding of a change. (a) APPLIED: percent, rounded once, half away from zero, to 4 decimals. (b) the exact share, unrounded.
- O3 oi_vel's unit (the record says "raw"). (a) APPLIED: the mean of the coins' percent changes, unit free, every coin alike. (b) the change of the roster's open interest in dollars (the level times the mark price, summed), where BTC and ETH weigh most. The coins' own units cannot be averaged.
- O4 The silence of every coin at once (6.6 s Binance, F7; 4.0 s Hyperliquid, HL F7). (a) APPLIED: not used by a value; each coin's value is judged by its own age against the one-coin level. (b) every coin empty once all have been silent longer than it.
- O5 The start of a change. (a) APPLIED: the value at e - W by rule 1 (the last row received by then). (b) the first row received after e - W (the record's old window "(now - 600, now]").

## 4. Edge cases

Each case is a small planted input and its exact answer (the plant grammar: code/plant_E_v1.py's docstring; the data: registers/EDGES_E2_V1.tsv). Roster BTC and ETH unless said otherwise; times are seconds before (-) or after the minute end m (12:00 of 21 Aug 2026 unless said); a coin-scope answer is BTC's. The background: every roster coin's Binance file has a row stamped at every whole second of D-1 and D, received 0.05 s later (so the last row by m arrived at -0.95), open interest 1,000; its Hyperliquid file a row every 3 s (the last by m at -2), open interest 1,000. So a quiet minute gives S01, S02 and S05 = 1,000, S03 = 0, S04, S06 and S07 = 0.

**Shared with every producer that reads a stream (A1's stream cases, by A1's ids, planted on the derivative ticker):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | BTC's Binance file of D changed after its sha16 was taken | every setting refused, nothing written |
| E2 | arrival | a row stamped at -1 s with open interest 1,100, received 5 s after m | S01 and S02 1,000 (known_at -0.95); S07 0 |
| E3 | arrival | the same row received exactly at m | S01 and S02 1,100, known_at 0; S07 5 (BTC 10, ETH 0) |
| E7 | midnight | at 00:00: 1,200 at -30 s (23:59:30 of D-1), Hyperliquid 1,500 at -30 s | S01 and S02 1,200, known_at -0.95 (the row of D-1); S04 20; S05 1,500, known_at -2; S06 50; S07 10 |
| E8 | end of day | at 23:59: 1,100 at -30 s | S02 1,100; S07 5: the day runs to 24:00 |
| E9 | stamps | 1,100 at -29.5 s, then no row to m | S01 and S02 1,100, known_at -29.5, not stale; S03 0; S05 known_at -2; S07 5, known_at -0.95 (ETH's row) |
| E16 | bad row, one coin | roster BTC; a row with open interest -1 at -0.5 s | S01, S02 and S07 empty BAD_INPUT, no flag, not stale |
| E17 | bad row, two coins | the same on BTC; ETH quiet | S01 empty BAD_INPUT; S07 0, flagged BAD_INPUT:BTC, coverage 1 |
| E21 | roster | roster 1000PEPE and ETH; 1000PEPE 2,000 at -10 s (Hyperliquid kPEPE 3,000); SOL, off the roster, 5,000 | S01 2,000; S05 3,000 (kPEPE); S07 50 (1000PEPE 100, ETH 0); SOL ignored |
| E26 | files | BTC's Binance file of D missing; ETH's a 20-byte empty gzip | S01 empty NO_FILE, not stale; S07 empty ALL_COINS_EMPTY (ETH reads D-1's last row, 12 h old: STALE_VALUE), not stale |
| E28 | quiet | no planted row | S01, S02, S05 1,000; S03 0; S04, S06, S07 0 |
| E30 | no roster | no roster file | every setting empty NO_ROSTER |
| E31 | partial | roster BTC, ETH, SOL; SOL's Binance file of D missing; BTC 1,100 at -10 s | S07 5 (BTC 10, ETH 0), coverage 2 |
| E32 | repeated row | the last row by m written twice | S01, S02, S03, S04, S07 flagged DUPLICATE_ROW:BTC (values 1,000, 1,000, 0, 0, 0) |
| E36 | midnight file | at 00:00, BTC's Binance file of D-1 missing | S01 empty NO_FILE; S07 0 (ETH), coverage 1 |
| E38 | order of reasons | BTC silent from -80 s, a bad row at -5 s | S01, S02, S03 empty BAD_INPUT (before STALE_VALUE), not stale |
| E39 | flags of a left-out coin | BTC silent from -80 s and its last row repeated | S01 empty STALE_VALUE, no flag; S07 0 (ETH), no flag, coverage 1 |
| E40 | flags of an empty value | the same, roster BTC | S01 and S07 empty STALE_VALUE, stale, no flag |
| E47 | known_at | silent from -21 s; 1,100 at -20 s, 1,200 at -9.5 s | S01 and S02 1,200, known_at -9.5; S07 10 |
| E48 | stale | roster BTC; no row after -62 s | S01, S02, S07 empty STALE_VALUE, stale; S03 1; any age beside: 1,000 |
| E49 | late rows | 1,100 stamped and received at +10 s | S01 and S02 1,000 at m |
| E50 | a full day | a whole day | 1,440 rows per coin (S02, S05) and for the market (S07) |

A1's other stream cases do not apply here: E4, E5, E6, E22 to E25, E37 and E51 are about the trades feed, E13, E14, E15 and E29 about a liquidation's dollars and side, E18 to E20 about the USDC contract, E12 and E27 are replaced by E2's own windows (E69, E70, E76, E77) and rounding (E73 to E75, E79).

**E2's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E60 | the Binance level, exactly | no background row after -61.05 s; 1,100 received at -61 s | S01 and S02 1,100, known_at -61, not stale (61.0 s is not over the level); S03 1 |
| E61 | just over it | the same row at -61.000001 s | S01 and S02 empty STALE_VALUE, stale; any age beside: 1,100; S03 1 |
| E62 | the Hyperliquid level, exactly | no Hyperliquid background row after -262 s; 1,100 at -261.3 s | S05 1,100, known_at -261.3 |
| E63 | just over it | the same row at -261.300001 s | S05 empty STALE_VALUE, stale; any age beside: 1,100 |
| E64 | a restart, the value stands | the open interest empty on every row from -30 s | S01 and S02 1,000, known_at -30.95 (the last row carrying it), not stale; S03 0 |
| E65 | a restart past the level | the open interest empty from -70 s | S01 empty STALE_VALUE, any age beside 1,000; S03 1; S07 0 (ETH), coverage 1 |
| E66 | the value back after a restart | empty from -70 s; 1,300 at -10 s | S01 1,300, known_at -0.95; S07 15 (BTC 30 from 1,000 at -60 s, 10.95 s old then; ETH 0) |
| E67 | no value yet | at 00:00, BTC's Binance file of D-1 has only its header | S01 and S03 empty NO_VALUE, not stale; S07 0 (ETH), coverage 1 |
| E68 | D's file without rows | BTC's Binance file of D has only its header | S01 empty STALE_VALUE (D-1's last row, 12 h old), any age beside 1,000; S03 1 |
| E69 | the start of a change, received at e - 600 s | 1,100 received exactly at -600 s | S04 0 (the start is 1,100) |
| E70 | just after it | 1,100 received at -599.999999 s | S04 10 (the start is 1,000) |
| E71 | a fall | 900 at -300 s | S01 900; S04 -10 |
| E72 | a start of 0 | BTC's open interest 0 all day, 500 at -30 s | S01 500; S04 empty ZERO_BASE, not stale; S07 0 (BTC empty ZERO_BASE, ETH 0), coverage 1 |
| E73 | rounding, a half up | 1,000.0005 at -300 s | S04 0.0001 (exactly 0.00005) |
| E74 | rounding, a half down | 999.9995 at -300 s | S04 -0.0001 (exactly -0.00005: half away from zero) |
| E75 | rounding under a half | 1,000.0004 at -300 s | S04 0 (exactly 0.00004) |
| E76 | carried, exactly 60 s | no background row after -61 s; a row received at -60 s | S01 1,000, known_at -60; S03 1 |
| E77 | not carried | the same row at -59.999999 s | S03 0 |
| E78 | the market mean | BTC 1,100 and ETH 980 at -30 s | S07 4 (BTC 10, ETH -2), coverage 2 |
| E79 | the market rounded once | BTC 1,000.0016 and ETH 1,000.0006 at -30 s | S07 0.0001 (exactly 0.00011; the mean of the rounded coins would be 0.0002) |
| E80 | every coin out, one reason | no row of BTC or ETH after -62 s | S07 empty STALE_VALUE, stale |
| E81 | every coin out, two reasons | BTC no row after -62 s; ETH's Binance file of D missing | S07 empty ALL_COINS_EMPTY, not stale |
| E82 | a minute-end setting at a fire | 1,200 received at +20 s; a fire at +30 s | S02 1,000, fire second beside 1,200; S01 1,200, known_at +29.05; S04 20; S07 0, fire second beside 10 |
| E83 | a fire exactly at a minute end | 1,100 at -30 s; a fire at +0 s | S01 1,100 = S02 1,100; fire second beside 1,100 |
| E84 | a broken file | BTC's Binance file of D not a gzip | S01 empty BAD_INPUT, not stale; S07 0, flagged BAD_INPUT:BTC, coverage 1 |
| E85 | only a .part file | BTC's Binance file of D only as .part | S01 empty NO_FILE |
| E86 | a bad row with no arrival | a row with an empty local_timestamp placed at +29.5 s; a fire at +29.2 s | S01 empty BAD_INPUT: it is received with the row before it (+29.05 s) |
| E87 | a bad row not yet received | a row with open interest -1 at +29.5 s; a fire at +29.2 s | S01 1,000 |
| E88 | the Hyperliquid change | Hyperliquid 1,050 at -100 s | S05 1,050; S06 5 |
| E89 | a change crossing 00:00 | at 00:05: 1,100 at -180 s (00:02 of D) | S04 10 (the start, 23:55 of D-1, is 1,000) |
| E90 | the start of a change stale | no background row between -700 and -500 s; 1,100 at -300 s | S04 empty STALE_VALUE, stale; any age beside 10 |
| E91 | a Hyperliquid file missing | BTC's Hyperliquid file of D missing | S05 and S06 empty NO_FILE; S01 1,000 (Binance unchanged) |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as real files (code/plant_E_v1.py), run through code/prod_E2_v1.py: day() at m, at() at a fire (code/prove_E2_v1.py) | every setting the case is about gives its exact answer, flags, stated stamps and variants; a changed file stops the run (REFUSED) |
| T2 Two readings | each case through the independent reading (code/oracle_E2_v1.py), before building: code/edges_check_v14.py --card | it equals the hand answer; the checker's self-test holds |
| T3 Real day | 17 Sep 2026: every setting of 3 coins (BTC, 1000PEPE, HYPE: a large, a 1000x and a 4 h funding coin) and the market, at every minute end | every value equals the independent reading run on the day's rows (parsed from the raw files apart from the readers); every difference explained to the row |
| T4 Stamps and empties | every value of the real day | the 8 stamps filled through stamp_rows; empty never 0; known_at never after as_of |
| T5 Same bytes | day() of 17 Sep run twice | the same hash |
| T6 Levels | from T3 | the per-coin and market scale written into part 1 (not in this pass) |

Breaks (step 3): one rule of the producer changed in memory, the cases it touches run; every break must fail.
