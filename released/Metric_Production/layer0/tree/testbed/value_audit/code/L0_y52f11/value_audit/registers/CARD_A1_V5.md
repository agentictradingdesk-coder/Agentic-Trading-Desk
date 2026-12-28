# A1 liq_dollars: the card (edition 5)

Producer A1: 23 metrics in 13 settings. Stream: liquidations (Binance USDT-margined futures, through Tardis). Status: edition 5 built (prod_A1_v3.py) and tested (part 5). Edition 5 (CLK for the JUDGE, 6 Oct 2026, board p4; ruling 3 B, confirmed 17:10Z, 1j): rule 17, the clock: S01 and S02 every 5 s, S03, S04 and S07 every 30 s, the rest at the minute ends as before (SETTINGS_A1_V4.tsv, column step_s; the list of record registers/METRIC_CLOCK_FIFTHS_V1.tsv b2fe2847661005db); the value at a step is the setting's value at that moment; the rows at the minute ends do not change; the 16 cases E66 to E81. Edition 4 (A1S for the JUDGE, 5 Oct 2026): rule 16, the whole market's liquidation stream silent longer than T makes every value stale; T = 960 s PROPOSED (SETTINGS_A1_V3.tsv, market_silence_s); the values, known_at, reasons and flags do not change; the 13 cases E53 to E65. Edition 3: S07 is empty unless the coin was seen through its whole 630 s span (owner, 4 Oct: B), rule 9 and case E52. Edition 2 added who reads it and by what rule, the five decisions, the scale and the measured limits (part 1), and the roster rule (part 3). Numbers from LEVELS_A1_V4.tsv (measured from raw, 3 standard days: 17 Sep normal, 28 Jul holes, 19 Aug busy).

## 1. Purpose and meaning

**What it is.** The US dollars of forced closes of one side, in a window ending at a moment e, for one coin or for the whole market (the sum over the week's roster), as Binance reports them through Tardis. Long = longs forced out (forced selling). Short = shorts forced out (forced buying).

**What it is used for.** Is forced selling or forced buying happening now, where (one coin or the market) and how hard. Built on it: A2 liq_breadth, A4 liq_wave, A5 liq_vs_flow, A7 oi_since_wave.

**How to read it.**
- 0 = the coin was seen and nobody of that side was forced out. Empty = the coin was not seen; the reason says why. Never read empty as 0.
- It is a floor: Binance sends at most one liquidation per symbol per second, so the true amount can be larger.
- "Big" is per coin. A coin's big minute (the top 12% of its non-zero minutes, long, 60 s) runs from 125 dollars (ATOM) to 61,179 dollars (BTC) on 17 Sep. Compare a coin with its own scale, never with one fixed number.
- The market sum is mostly BTC and ETH: 63.5%, 66.8% and 68.9% of the long dollars on the 3 days.
- At a fire, a minute-end setting shows the last full minute (up to 60 s old); a fire-second setting shows the window ending at the fire.
- Stale 1 also says the whole market's liquidation stream has been silent longer than T (960 s, PROPOSED) at the value's moment (rule 16): a 0 then may be a dead feed, not a quiet market. Binance sends a row only when someone is forced out, so until edition 3 a dead feed with live trades gave a 0 with stale 0.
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
- The market's liquidation silence (job 6296, measure_liq_silence_v1.py 00201f79b1d5359a, the 44 recorded days 22 Jun to 20 Jul and 3 to 17 Sep 2026, every roster coin, USDT and USDC, both sides): the longest normal silence 924.9 s (9 Jul 20:35:26 to 20:50:51, BTC moved 0.111%); the next 902.1 s (4 Jul 23:45:11 to 5 Jul 00:00:13) and 885.8 s (10 Sep 08:33:47 to 08:48:33); one outage, 1,573.4 s (14 Jul 12:30:15 to 12:56:29: BTC trades arrived in bursts every 5.3, 10.3 then 15.3 s from 12:30:02 to 12:57:49, and BTC moved 0.951% with no liquidation in 50 coins). 17 Sep's longest silence 330.9 s and 20 Jul's 701.6 s: with T 960 s no minute of the two built days is stale by rule 16.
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

Rule 16's T, one for every setting: market_silence_s = 960 s, PROPOSED (OPEN 1).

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
- For each coin (scope coin) or the market: a value at each step of the setting's clock in D (rule 17: S01 and S02 every 5 s, 17,280 a day; S03, S04 and S07 every 30 s, 2,880 a day; every other setting at the 1,440 minute ends, 00:00 to 23:59), and at any moment the caller names. A value is a whole number of dollars, or empty with its reason.
- With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | A1, its reader and stamper, each with sha16 |
| source | every file read, each with sha16 |
| as_of | e |
| known_at | the latest arrival of the rows counted, else e |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 60 s (the trade gap of rule 5); rule 16's T (960 s) beside it as the setting market_silence_s |
| stale | true when the value is empty because the coin's trades went quiet or thin (rule 7), or when the whole market's liquidation stream has been silent longer than T at as_of (rule 16, every value) |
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
16. Market silence (edition 4; the fix agreed on the JUDGE's recommendation). At the moment P a value describes (its as_of: a minute end; at a fire, the last full minute for a minute-end setting and the fire for a fire-second setting, rule 12), L(P) is the latest exchange time t of any row of the liquidation files A1 reads for the week's roster: every roster coin, the USDT and the USDC contract, the files of D-1 and D, either side, any price or amount (a bad row and a repeated row included), with t <= P and received by P (local_timestamp <= P). A row whose timestamp or local_timestamp is not a number has no time and does not count. When there is no such row, or P - L(P) > T, every value A1 gives at P carries stale = 1: every setting, every coin and the market, the empty values too, every variant and the coverage. Otherwise stale is what rules 7 and 8 set. The values, known_at, the empty reasons and the flags do not change. The rows of a coin not seen count (the rule is about the stream, not the coin). Without a roster file the rule does not apply (rule 8: NO_ROSTER, stale 0). T = 960 s, the setting market_silence_s of SETTINGS_A1_V3.tsv (PROPOSED: the longest normal silence of the 44 recorded days, 924.9 s on 9 Jul 2026, rounded up to the whole minute; the JUDGE puts it to the owner).

17. The clock (edition 5; ruling 3 B, confirmed 17:10Z, 1j; the list of record registers/METRIC_CLOCK_FIFTHS_V1.tsv b2fe2847661005db). day(D) gives each setting at every step of its own clock (SETTINGS_A1_V4.tsv, step_s): S01 and S02 every 5 s, the 17,280 moments 00:00:00, 00:00:05, ..., 23:59:55 of D; S03, S04 and S07 every 30 s, the 2,880 moments 00:00:00, 00:00:30, ..., 23:59:30; every other setting at the 1,440 minute ends. At a step P the value is the setting's value with e = P: rules 1 to 11 and 13 to 16 read at P (the window ends at P; the coin seen at P; the thin state of the last full minute before P; rule 16 measured at P). Its stamps are those of a minute-end row: as_of P, known_at the latest arrival counted, else P; stale by rules 7 and 16 at P. S07's two variants beside (seen only at e, the 3 s grid) follow S07's clock (the JUDGE, 5 Oct 2026, Q4: a variant at its base's clock). Every minute end is a step of every clock: the row there is the row of edition 4, field for field. The read at a moment (rule 12) does not change; at a step it gives the day row of a fire-second setting (E81). A setting gives no row between its own steps (E75).

**Open choices (each with its recommendation first; the JUDGE rules or puts them to the owner).**
- OPEN 1, T: A) 960 s (recommended: the longest normal silence, 924.9 s, rounded up to the whole minute; no normal silence of the 44 days is stamped stale; the 14 Jul outage is stale for its last 613 s, from 12:46:15). B) 925 s (the longest normal silence rounded up to the second; stale for the last 648 s of the outage). For the record: 900 s would also stamp two normal silences (9 Jul for 25 s, 5 Jul for 2 s).
- OPEN 2, a bad row: A) it counts as a row of the stream (recommended: the feed sent it; case E58). B) it does not.
- OPEN 3, the moment at a fire: A) each value at its own as_of (recommended: a minute-end value read at a fire is the day's row of that minute, so day() and at() agree, case E46; the fire-second values see the silence at the fire, case E63). B) every value at(e) gives measured at e.

## 4. Edge cases

Each case is a small planted input and its exact answer. Roster BTC and ETH unless said otherwise; times are seconds before or after the minute end m.

**Shared by every producer that reads liquidations (the stream cases):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | a file whose sha16 differs | every setting refused, nothing written |
| E2 | arrival | a row in the window, received 5 s after m | 0; stale (rule 16: no row received by m) |
| E3 | arrival | received exactly at m | 1,000 |
| E4 | coin not seen | BTC's trades stopped 61 s before m | BTC empty TRADES_HOLE, stale; market 0 (ETH alone), not stale (BTC's row keeps the stream alive, rule 16) |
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
| E26 | files | BTC's USDT file missing; ETH's file 20 bytes, no rows | BTC empty NO_FILE; market 0; both stale (no row: the stream silent, rule 16) |
| E27 | rounding | long 1.40 + 1.40; short 2.50 | market long 3; BTC long 1; short 3 |
| E28 | quiet | no rows | 0 everywhere, stale (rule 16) |
| E29 | other side | BTC seen with one buy row, ETH out | market long 0, short 1,000 |
| E30 | no roster | no roster file | empty NO_ROSTER, not stale (rule 16 does not apply) |
| E31 | partial | SOL out | market 1,000 long and 2,000 short, coverage 2 |
| E32 | repeated row | the same row twice | 2,000, flagged DUPLICATE_ROW |
| E36 | midnight file | at 00:00, BTC's D-1 file missing | BTC empty NO_FILE, not stale; market = ETH |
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
| E53 | silence just over T | the only row 960.000001 s before m | S01, S07, S08, S12: 0, stale |
| E54 | silence exactly T | the only row 960 s before m | 0, not stale |
| E55 | received by e | a row 1,000 s before m; a row at -10 s received 5 s after m | 0, stale |
| E56 | a USDC row | BTC's USDC row 100 s before m; ETH's USDT row 2,000 s before | S08, S10, S12: 0, not stale |
| E57 | off the roster | SOL's row 10 s before m; BTC's row 2,000 s before | 0, stale |
| E58 | a bad row | BTC's row of unknown side 10 s before m; ETH's row 2,000 s before | BTC empty BAD_INPUT, not stale; market 0, flagged BAD_INPUT:BTC, not stale |
| E59 | midnight inside T | at 00:00, the only row 900 s before (D-1) | 0, not stale |
| E60 | midnight past T | at 00:00, the only row 961 s before (D-1) | 0, stale |
| E61 | D-1 file missing | at 00:10, roster BTC, BTC's D-1 file missing, no row | 0, stale |
| E62 | a coin not seen | BTC's trades stopped 61 s before m, its row at -30 s; ETH's row 2,000 s before | BTC empty TRADES_HOLE, stale; market 0, not stale, coverage 1 |
| E63 | at a fire | the only row 940 s before m; a fire 30 s after m | S08 and S12 (as of m): 0, not stale; S05 (as of the fire): 0, stale |
| E64 | stamped after e | a row stamped 5 s after m, received 1 s before m | 0, stale |
| E65 | a late row | a row stamped 1,000 s before m, received 5 s before m | 0, stale; the arrival variant 1,000 |


**The clock (edition 5, rule 17; at "step+s" = the day row s seconds after m):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E66 | a 5 s step that is not a minute end | BTC long rows of 1,000 dollars at -2 s and 2,000 at +3 s, a short row of 300 at +5 s; read at step+5 | S01 2,000 (known_at +3 s), S02 300 (the row exactly at the step counts), not stale |
| E67 | the same rows at m | read at m | S01 1,000 (known_at -2 s), S02 0: the row of edition 4 |
| E68 | the start of a step window | rows of 1,000 at exactly m and of 100 at 1 microsecond after m; read at step+5 | S01 100: the window is (m, m + 5 s] |
| E69 | the same rows at m | read at m | S01 1,000 (known_at 0) |
| E70 | received after the step | a BTC row stamped +3 s, received +7 s; ETH's row 100 s before m; read at step+5 | S01 0, not stale |
| E71 | the same row at the 30 s step | read at step+30 | S01 0 (its window (m + 25 s, m + 30 s]); S03 1,000 (known_at +7 s) |
| E72 | the first step of D | at 00:00, BTC's D-1 file missing, a row of 500 at +4 s; read at step+5 | S01 500: (00:00:00, 00:00:05] touches only D |
| E73 | the same at 00:00:00 | read at m | S01 empty NO_FILE (its window reaches D-1) |
| E74 | rows a day | any plant | per coin: S01, S02 17,280; S03, S04, S07 2,880; S05, S08 1,440; the market S12 1,440 |
| E75 | between a setting's steps | read at step+5 | S03, S05, S07, S08, S12: no row (NO_ROW) |
| E76 | seen at m, not at a later step | BTC's trades stop 50 s before m; read at step+15 | S01 empty TRADES_HOLE, stale |
| E77 | the stream silent at a step | the only row 958 s before m; read at step+5 | S01 0, stale (963 s over T 960 s) |
| E78 | the same at m | read at m | S01 0, not stale (958 s) |
| E79 | S07 at a 30 s step | rows of 5,000 at -610 s and 2,000 at +10 s; read at step+30 | S07 2,000 (the 30 s sums known in the 600 s ending at m + 30 s read back to m - 600 s: -610 s is out); both variants 2,000 |
| E80 | the same at m | read at m | S07 5,000 |
| E81 | the two calls agree at a step | E66's rows; the read at a fire m + 5 s | S01 2,000, as E66's day row |

## 5. Test cases (edition 5, CLK, 6 Oct 2026: prod_A1_v3.py 98349a4fa1c99f12, SETTINGS_A1_V4.tsv 5814b51211138ae5, EDGES_A1_V3.tsv; run 6 Oct 2026)

| Test | What runs | Passes when | Result |
|---|---|---|---|
| T1 Edge cases | the 81 cases planted as files (plant_A1_v1.py), through prod_A1_v3.py by prove_A1_v4.py (a step+s case: the day row s seconds after m) | every answer, flag, stamp and variant exact | PASS: 81 of 81 (job 8314, 92.5 s, 2 workers; work_CLK/t1_A1_r1) |
| T2 Two readings | edges_check_v14.py --card with oracle_A1_v3.py | SELFTEST ALL EXPECTATIONS HOLD; EDGES A1 PASS | PASS on the installed files (registers/CARD_A1_V5.md, EDGES_A1_V3.tsv): SELFTEST ALL EXPECTATIONS HOLD; EDGES A1: 81 cases, 13 settings: PASS |
| Breaks | prove_A1_v4.py --break: (1) the fast settings at the minute ends only; (2) the steps shifted by one step; (3) S07's variants at the minute ends; (4) rule 16 measured at the minute end before the step | every break fails a case | CAUGHT (job 8314): minute_only 17 failures, variants_minute 2, silence_minute 1, value_minute 12 (the value at the minute end before the step); shift: the producer crashed (KeyError, a moment that is no longer a step): caught by the crash, not counted case by case |
| T3 Real days | 17 Sep and 20 Jul: every row at a minute end against the final l0b file (edition 4), field for field; every row at the other steps against edition 4's own value function (prod_A1_v2.Coin.ev, rule 16 by prod_A1_v2.market_last) at that step, every coin | 0 differences | PASS, 0 differences not explained (jobs 8369 and 8375, test work_CLK/tests/clk1_A1_v3.py 38f79213496f4a09). 17 Sep: 910,080 minute-end rows equal to the final file and to edition 4 run on the same packs; 2,350,080 rows at the other steps equal to edition 4 at that step; 1,320,000 values at 3,000 random seconds (the time law) equal to the raw rows. 20 Jul: 947,520 minute-end rows equal to edition 4 run on the same packs; 50 differ from the sealed file, all at 00:00:00 for AERO, CRV, DASH, ETC and the market (flag NO_RATE_BASE only; their raw files of 13 to 18 Jul landed on 6 Oct 11:00Z, after the seal), the same 50 rows edition 4 gives today; 2,448,000 other steps equal; 1,373,776 random-second values equal. The one-clock checks: 0 rows off the 5 s grid or their step; the identity across steps (12 x 5 s, 6 x 5 s, 2 x 30 s, S08 = S05) 0 unexplained, every difference the half-up rounding or a row received after its 5 s step (work_CLK/clk1_A1_8375_<D>_diff.tsv); 0 rows known after their as_of (lah_lookahead_v2 census, work_CLK/lah_A1_8369) |
| T4 Stamps and empties | every row of T3 through stamp_rows | the 8 stamps filled; empty never 0; known_at never after as_of | PASS: 2,776,320 (17 Sep) and 2,891,520 (20 Jul) rows stamped, 0 faults |
| T5 Same bytes | day() twice | identical | PASS: a345ad11f1c95291 twice (17 Sep), 5d834085fc3a7142 twice (20 Jul); the test files byte-equal across jobs 8369 and 8375 (bb7639a41d028692, 41baac757586a0d1) |

## 5. Test cases (edition 4, run 5 Oct 2026 by A1S: prod_A1_v2.py c9f813ba60f4ac20, SETTINGS_A1_V3.tsv 7c323d98e25e1b4e, EDGES_A1_V2.tsv 05eef653e921ac40)

| Test | What runs | Passes when | Result |
|---|---|---|---|
| T1 Edge cases | each case planted as files (plant_A1_v1.py), run through the producer (prove_A1_v3.py 7e2bde6df4b453d7) | every setting the case is about gives its exact answer, flags and stamps | PASS, 65 of 65 cases (job 6325: planted in 26.0 s, run in 45.4 s) |
| T2 Two readings | each case through the independent reading (oracle_A1_v2.py 9bb5a25e5da79fe3) with edges_check_v14.py --card | it equals the hand answer | PASS: SELFTEST ALL EXPECTATIONS HOLD; EDGES A1: 65 cases, 13 settings: PASS |
| Breaks | breaks_A1_v1.py 97fdc28c6100c28e: 13 breaks of rule 16, each recompiled in every pool worker, on the 20 cases of the rule | every break fails a case; no break, no failure | ALL CAUGHT (job 6325, 87.9 s): B1 silent at exactly T (E54); B2 received-by dropped (E2, E55); B3 USDC rows dropped (E56); B4 D-1 rows dropped (E36, E59); B5 a row stamped after e counted (E64); B6 arrival time for exchange time (E65); B7 only the coins seen (E4, E58, E62); B8 a minute-end value measured at the fire (E63); B9 the rule off (11 cases); B10 the market rows unstamped (10); B11 the rule on without a roster (E30); B12 the coin values unstamped (9); B13 the coin empties unstamped (E26) |
| T3 Real days | t3_A1_v2.py e1ad44afaa33cd8b: every row of day(D) against edition 3 (17 Sep and 20 Jul: their l0b files; 14 Jul: prod_A1_v1.day run in the job) and rule 16 recomputed apart from the raw files (measure_liq_silence_v1.py 00201f79b1d5359a, its own csv reading) | every field but stale equal to edition 3's text; stale = edition 3's stale or the recomputed silence | PASS, 0 faults. 17 Sep (job 6327): 910,080 rows equal but stale; T 960 s: 0 rows turn stale (the recompute: 0); test T 120 s: 38,546 rows in 61 minute ends (the recompute: 38,546). 20 Jul (job 6328): 947,520 rows; T 960 s: 0 (0); test T 120 s: 140,800 in 214 minute ends (140,800). 14 Jul, the outage day (job 6329): 947,520 rows; T 960 s: 804 rows turn stale, exactly the 10 minute ends 12:47 to 12:56 (the recompute: 804); edition 3 had already stamped the other 5,776 rows of those minutes stale (coins whose trades went thin or quiet); the 804 are the coins still seen and the market, which said 0 with stale 0 |
| T4 Stamps and empties | every value of T3 through stamp_rows | the 8 stamps filled; empty never 0; known_at never after as_of | PASS: 910,080 (17 Sep), 947,520 (20 Jul), 947,520 (14 Jul) rows stamped, 0 faults |
| T5 Same bytes | day() twice | identical | SAME: 17 Sep 8826bcf5eaa2ebb0, 20 Jul 6f8e39d1b4fd9a4f, each equal to edition 3's recorded hash (with T 960 s the rows of the two days are edition 3's, stale included) |
| T6 Levels | from T3 | the per-coin and market scale written | unchanged: the values do not change (part 1) |

T5 hashes recorded for the l0b builds of edition 4: 20260917 8826bcf5eaa2ebb0; 20260720 6f8e39d1b4fd9a4f.
