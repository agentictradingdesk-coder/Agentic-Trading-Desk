# A1 liq_dollars: the card (edition 3)

Producer A1: 23 metrics in 13 settings. Stream: liquidations (Binance USDT-margined futures, through Tardis). Status: defined; build and test next. Edition 3: S07 is empty unless the coin was seen through its whole 630 s span (owner, 4 Oct: B), rule 9 and case E52. Edition 2 added who reads it and by what rule, the five decisions, the scale and the measured limits (part 1), and the roster rule (part 3). Numbers from LEVELS_A1_V4.tsv (measured from raw, 3 standard days: 17 Sep normal, 28 Jul holes, 19 Aug busy).

## 1. Purpose and meaning

**What it is.** The US dollars of forced closes of one side, in a window ending at a moment e, for one coin or for the whole market (the sum over the week's roster), as Binance reports them through Tardis. Long = longs forced out (forced selling). Short = shorts forced out (forced buying).

**What it is used for.** Is forced selling or forced buying happening now, where (one coin or the market) and how hard. Built on it: A2 liq_breadth, A4 liq_wave, A5 liq_vs_flow, A7 oi_since_wave.

**How to read it.**
- 0 = the coin was seen and nobody of that side was forced out. Empty = the coin was not seen; the reason says why. Never read empty as 0.
- It is a floor: Binance sends at most one liquidation per symbol per second, so the true amount can be larger.
- "Big" is per coin. A coin's big minute (the top 12% of its non-zero minutes, long, 60 s) runs from 125 dollars (ATOM) to 61,179 dollars (BTC) on 17 Sep. Compare a coin with its own scale, never with one fixed number.
- The market sum is mostly BTC and ETH: 63.5%, 66.8% and 68.9% of the long dollars on the 3 days.
- At a fire, a minute-end setting shows the last full minute (up to 60 s old); a fire-second setting shows the window ending at the fire.
- The 5 s and 30 s windows are too thin for a scale at minute ends (5 s long: 45 of 48 coins with too few non-zero minutes on 17 Sep); their scale is measured at every second (owner, O11).

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)













**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)











**The scale (measured from raw).**

| | 17 Sep | 28 Jul | 19 Aug |
|---|---|---|---|
| market long: minutes at 0 | 699 of 1,440 | 737 of 1,302 | 734 of 1,440 |
| market long: middle non-zero minute | 1,618 | 2,529 | 2,680 |
| market long: minutes at 50,000 / 100,000 / 250,000 or more | 62 / 35 / 11 | 89 / 66 / 34 | 102 / 62 / 32 |
| market short: the same | 141 / 91 / 48 | 58 / 37 / 14 | 226 / 157 / 102 |
| a coin's big minute, long, lowest to highest coin | 125 (ATOM) to 61,179 (BTC) | 1,535 (VVV) to 115,069 (ETH) | 532 (XPL) to 132,724 (ETH) |
| a coin's big minute, short | 197 (TRX) to 129,354 (ETH) | 247 (NEAR) to 66,348 (ETH) | 612 (XPL) to 780,749 (BTC) |
| coins reaching 50,000 in a minute, long / short | 11 / 18 | 25 / 8 | 18 / 29 |

**Limits (measured).**
- Late rows: 0.47%, 0.16% and 0.83% of the long dollars arrive after their minute ends and count in no minute; 0 to 3 minutes a day cross a floor because of them.
- 28 Jul: no coin was seen for 138 minutes (a trades outage). Those minutes are empty, not 0.
- At a fire, a minute-end read is a median of 32.9 s old (17 Sep). It missed a long flush of 50,000 dollars or more in the 60 s before the fire at 2 of 109, 9 of 64 and 10 of 123 fires, and a short squeeze at 22 of 109, 3 of 64 and 10 of 123. The fire-second settings S05 and S06 see them.

**The settings.**

| Setting | Side | Window | Scope | Read at | Aggregate | Contracts | Metrics |
|---|---|---|---|---|---|---|---|
| S01 | long | 5 s | coin | fire second | sum | USDT+USDC | EF.ef_liq_long_5s |
| S02 | short | 5 s | coin | fire second | sum | USDT+USDC | EF.ef_liq_short_5s |
| S03 | long | 30 s | coin | fire second | sum | USDT+USDC | EF.ef_liq_long_30s |
| S04 | short | 30 s | coin | fire second | sum | USDT+USDC | EF.ef_liq_short_30s |
| S05 | long | 60 s | coin | fire second | sum | USDT+USDC | EF.ef_liq_long_60s |
| S06 | short | 60 s | coin | fire second | sum | USDT+USDC | EF.ef_liq_short_60s |
| S07 | long | 30 s | coin | fire second | largest 30 s sum of the last 600 s | USDT+USDC | EF.ef_liq_long_usd_30s_max_600s |
| S08 | long | 60 s | coin | minute end | sum | USDT+USDC | m9_long_liq_usd, coin.m9_long_liq_usd, CUBE.liq_long_60s |
| S09 | short | 60 s | coin | minute end | sum | USDT+USDC | m9_short_liq_usd, coin.m9_short_liq_usd, CUBE.liq_short_60s |
| S10 | long | 60 s | coin | minute end | sum | USDC only | m9_long_liq_usdc_usd |
| S11 | short | 60 s | coin | minute end | sum | USDC only | m9_short_liq_usdc_usd |
| S12 | long | 60 s | market | minute end | sum of the coins | USDT+USDC | long_liq_60s, m9_mkt_long_liq_usd, m5_liq_long_usd, m10_mkt_long_liq_usd |
| S13 | short | 60 s | market | minute end | sum of the coins | USDT+USDC | short_liq_60s, m9_mkt_short_liq_usd, m5_liq_short_usd, m10_mkt_short_liq_usd |

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | File | Days read |
|---|---|---|
| liquidations, USDT contract | liquidations_<COIN>USDT_<day>.csv.gz | D; D-1 when a window crosses 00:00 |
| liquidations, USDC contract | liquidations_<COIN>USDC_<day>.csv.gz, when the coin has one | same |
| trades, USDT contract | trades_<COIN>USDT_<day>.csv.gz | D, D-1, D-2 (is the coin seen) |
| roster | knowledge/roster/ROSTER_<monday>.csv | the week of D |
| the moment e | given by the caller (a fire second) | |

Store: Expansion disk, volat_archive/pulled_20260910_eramap/tardis/binance-futures.

**Outputs**, per setting:
- For each coin (scope coin) or the market: a value at each of the 1,440 minute ends of D (00:00 to 23:59), and at any moment the caller names. A value is a whole number of dollars, or empty with its reason.
- With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | A1, its reader and stamper, each with sha16 |
| source | every file read, each with sha16 |
| as_of | e |
| known_at | the latest arrival of the rows counted, else e |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 60 s |
| stale | true when the value is empty because the feed went quiet or thin |
| empty_reason | none, or the reason |

- Beside, switched off: the fire-second window at a fire (minute-end settings), the strict market (empty unless every roster coin is seen), the arrival market (rows counted by arrival time), S07 seen only at e (A) and S07 on a 3 s grid, and the market's coverage (coins seen).
- Empty reasons: NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT, ALL_COINS_EMPTY.
- Flags: USDC_MISSING, DUPLICATE_ROW, NO_RATE_BASE, BAD_INPUT.

## 3. Where the information comes from, and how it is processed

**Source.** Tardis CSV files of Binance USDT-margined futures (quoted word for word in SOURCE_SPEC_liquidations_V3.md):
- a row's timestamp (exchange time, microseconds) and local_timestamp (arrival at Tardis);
- side: sell = a long liquidated, buy = a short liquidated;
- price = Binance's order price p; amount = its filled quantity z;
- only FILLED orders, at most one per symbol per second.

The files are read only through prod_reader_liquidations_v6.py; trades through prod_reader_trades_v1.py.

**Processing.** Each line is a requirement; its ruling is in brackets.
1. Window: the rows stamped after e - W and up to e, in exchange time, and received by e (owner R1).
2. A row's dollars = price x amount, exact; the sum is rounded once, to the whole dollar, half up (R2).
3. Side: sell counts for long, buy for short.
4. A bad row takes its coin out on both sides, BAD_INPUT, once received by e (R4). A bad row has a side other than buy or sell; a price or amount missing, not a number, or 0 or below; or a missing stamp.
   - For S07 a bad row counts from 630 s before e: the span its 30 s sums read.
   - With USDC only, only USDC rows count.
5. A coin is seen at e when all four hold:
   - its USDT file is there for every day the window touches;
   - it has a USDT trade in [e - 60 s, e] received by e (R6, O3);
   - its thin state is off (R8: it starts under 1% of the coin's usual trade count and ends after 5 minutes in a row at 20% or more);
   - no bad row (line 4).

   A coin not seen carries the first failing reason, in this order: NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT (O4).
6. Contracts:
   - USDT+USDC: both contracts count. A USDC file expected and missing leaves USDT alone, flagged USDC_MISSING (R5).
   - USDC only: the USDC contract alone. A coin with no USDC file is empty NO_FILE (O10).
7. Coin value: empty with its reason when the coin is not seen; 0 when it is seen and has no row of the side.
8. Market value: the sum of the coins seen, with the coverage (O1). When no coin is seen it is empty with their common reason, else ALL_COINS_EMPTY. Without a roster file it is empty NO_ROSTER, and so is every coin value.
9. S07: the largest 30 s sum as known at any moment of the 600 s ending at e, exact over every step (O9). It is empty unless the coin was seen at every moment of the 630 s ending at e: no trade gap over 60 s and no thin minute (owner, 4 Oct 2026: B). Beside, switched off: the same sum empty only when the coin is not seen at e (A), and the 3 s grid, sampling e, e - 3 s, ... (200 samples).
10. A repeated row counts each time, flagged DUPLICATE_ROW (R3). A flag names only a coin counted in the value (BAD_INPUT: the coin taken out while others count). An empty value carries no flag (O8).
11. A row received after its minute ended counts in no earlier window (O2).
12. At a fire, a minute-end setting gives the last full minute; a fire-second setting's window ends at the fire second.
13. A window crossing 00:00 reads the files of D-1; the thin state carries over midnight.
14. The coins are those of the week's roster file, read by their Binance symbols (1000PEPE stays 1000PEPE); a coin off the roster is ignored.
15. Every file is checked against its expected sha16; a changed file stops the run, and nothing is written.

## 4. Edge cases

Each case is a small planted input and its exact answer. Roster BTC and ETH unless said otherwise; times are seconds before or after the minute end m.

**Shared by every producer that reads liquidations (the stream cases):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | a file whose sha16 differs | every setting refused, nothing written |
| E2 | arrival | a row in the window, received 5 s after m | 0 |
| E3 | arrival | received exactly at m | 1,000 |
| E4 | coin not seen | BTC's trades stopped 61 s before m | BTC empty TRADES_HOLE, stale; market 0 (ETH alone) |
| E5 | every coin thin | both thin | coin and market empty THIN_FEED, stale |
| E6 | mixed reasons | BTC stopped, ETH thin | market empty ALL_COINS_EMPTY |
| E7 | midnight | at 00:00, a row at 23:59:30 of D-1 | 60 s: 1,000; 30 s: 0 (the row sits exactly at e - 30 s) |
| E8 | end of day | at 23:59 | counted: the day runs to 24:00 |
| E9 | stamps | rows received at -29.5 s (long) and -9 s (short) | known_at -29.5 and -9; no row: known_at = m |
| E12 | 60 s edges | rows at m - 60 s, just after, and at m | 300: the first is out |
| E13 | dollars | price 2, amount 3 | 6 |
| E14 | side | one buy row | long 0, short 1,000 |
| E15 | unknown side | BTC row of unknown side; ETH sells 1,000 | BTC empty BAD_INPUT; market long 1,000, flagged BAD_INPUT:BTC |
| E16 | bad row, one coin | no price | coin and market empty BAD_INPUT, no flag |
| E17 | bad row, two coins | BTC negative amount; ETH 1,000 | market 1,000, flagged BAD_INPUT:BTC |
| E18 | two contracts | USDT 1,000 and USDC 500 | 1,500 (USDC only: 500) |
| E19 | USDC missing | expected, file missing | 1,000, flagged USDC_MISSING (USDC only: empty NO_FILE) |
| E21 | roster | 1000PEPE at 0.01 x 100,000; SOL off the roster | 1,000; SOL ignored |
| E22 | last trade | BTC 61 s before m, ETH exactly 60 s before | BTC empty TRADES_HOLE; market = ETH |
| E23 | thin | BTC thin | BTC empty THIN_FEED; market = ETH |
| E24 | thin ends | 5 minutes in a row at 20% or more | seen again |
| E25 | thin goes on | 4 minutes at 20% or more | still THIN_FEED |
| E26 | files | BTC's USDT file missing; ETH's file 20 bytes, no rows | BTC empty NO_FILE, not stale; market 0 |
| E27 | rounding | long 1.40 + 1.40; short 2.50 | market long 3; BTC long 1; short 3 |
| E28 | quiet | no rows | 0 everywhere |
| E29 | other side | BTC seen with one buy row, ETH out | market long 0, short 1,000 |
| E30 | no roster | no roster file | empty NO_ROSTER |
| E31 | partial | SOL out | market 1,000 long and 2,000 short, coverage 2 |
| E32 | repeated row | the same row twice | 2,000, flagged DUPLICATE_ROW |
| E36 | midnight file | at 00:00, BTC's D-1 file missing | BTC empty NO_FILE; market = ETH |
| E37 | thin over midnight | thin from 23:56 of D-1 | still THIN_FEED at 00:00 |
| E38 | order of reasons | file missing and trades stopped | NO_FILE |
| E39 | flags of a left-out coin | BTC out, with USDC missing, a repeated row, no rate base | market = ETH, no flag |
| E40 | flags of an empty value | the only coin out, same conditions | empty, no flag |
| E47 | known_at | rows received at -20 s and -9.5 s | known_at -9.5 |
| E48 | stale | the only coin's trades stopped | empty TRADES_HOLE, stale true |
| E49 | late rows | a row received after m | the value at m does not change |
| E50 | a full day | a whole day | 1,440 rows per coin and market |
| E51 | no rate base | no trades file on D-1 | counted, flagged NO_RATE_BASE |

**A1's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E10 | 5 s window | rows at m - 5 s and at m | 5 s: 100 (only the row at m); 30 s and 60 s: 1,100 |
| E11 | 30 s window | rows at m - 30 s and just after | 30 s: 100; 60 s: 1,100; 5 s: 0 |
| E20 | USDC only | a coin with no USDC file | empty NO_FILE |
| E33 | coverage at a fire | ETH out; a fire 30 s after m | market of the last full minute 1,000, coverage 1; fire-second window beside: 0 |
| E34 | minute end at a fire | a row 30 s before m, a row 20 s after | 1,000; fire-second window beside: 500 |
| E35 | fire second | the same rows, a fire 30 s after m | 60 s: 500; 30 s: 500; 5 s: 0 |
| E41 | S07 largest | two rows 10 s apart, a later row alone | 2,000: the two together |
| E42 | S07 between samples | two rows 29.5 s apart | 2,000; the 3 s grid beside: 1,000 |
| E43 | S07 late row | a row received after its 30 s had passed | 1,000: never counted with the other |
| E44 | strict | two coins out for different reasons | market 1,000; strict beside: empty ALL_COINS_EMPTY |
| E45 | arrival | a row stamped before the window, received inside it | 0; arrival beside: 1,000 |
| E46 | two calls | a fire exactly at a minute end | the fire-second and minute-end reads are equal: 1,000 |
| E52 | S07 with a dead stretch | BTC trades stopped from 400 s to 320 s before e, a burst later | S07 empty TRADES_HOLE; beside, seen only at e (A): the sum |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as files, run through the producer | every setting the case is about gives its exact answer, flags and stamps |
| T2 Two readings | each case through the independent reading (oracle_A1_v1.py), before building | it equals the hand answer |
| T3 Real days | 17 Sep, 28 Jul, 19 Aug: every setting, coin and market, at every minute end and every fire | every value equals an independent recompute from the raw files; S12 and S13 also equal the proven liq_minute numbers |
| T4 Stamps and empties | every value of T3 | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | each day built twice | identical files |
| T6 Levels | from T3 | the per-coin and market scale written (LEVELS) |
