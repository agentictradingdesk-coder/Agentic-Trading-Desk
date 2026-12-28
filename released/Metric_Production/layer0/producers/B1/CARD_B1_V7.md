# B1 taker_flow: the card (edition 7)

Producer B1: 22 of the brief's 24 metrics in 19 settings (9 coin, 10 market). Stream: trades (Binance USDT-margined futures, through Tardis), read by the producer itself. Built on it: A5 liq_vs_flow (S02 and S11 are its taker selling). Status: defined, built and tested in the three-step workflow (4 and 5 Oct 2026; part 5). Edition 7 (CLK for the JUDGE, 6 Oct 2026, board p4; ruling 3 B, confirmed 17:10Z, 1j): rule 23, the clock: S09 every 5 s, the rest at the minute ends as before (SETTINGS_B1_V2.tsv, column step_s; the list of record registers/METRIC_CLOCK_FIFTHS_V1.tsv b2fe2847661005db); the value at a step is the setting's value at that moment; the rows at the minute ends do not change; producer prod_B1_v3.py; the 10 cases E332 to E341. Edition 6 = edition 5 with the edges file of part 5 named right (EDGES_B1_V3.tsv); nothing else. Edition 5 = edition 4 with the tests of its 59 cases (part 5); no rule, case or answer changed. Edition 4 = edition 3 with 3 more cases (part 4, E329 to E331: S12 with one coin out and the other seen without a taker sell; S13 at 01:00 reading the minute ends of D-1; S06, S07 and the market of S06 at 00:00 from the rows of D-1), two lines of the limits said exactly (part 1) and the dates of part 5 said right; their tests are in edition 5. Edition 3 = edition 2 with the test results (part 5) and the scale measured on 17 Sep (part 1, T6); no rule, case or answer changed. Edition 2 = edition 1 with 7 boundary cases it lacked (part 4, E322 to E328: a small trades file of D-1, the 300 s edges and the window of S07, exactly 1,000 and 999 rows for S06, the 120 minute ends of S13, 10 coins for S18, the fire-second settings read at a fire) and the D-1 input said exactly (part 2). E322 caught the producer of edition 1 keeping only the last 7,500 s of a D-1 file of 3,000 rows or fewer; prod_B1_v2.py keeps what part 2 says. No rule and no answer of edition 1 changed. The JUDGE ruled every choice no record decides (part 3, O-B1-1 to O-B1-9); each is applied as recommended, the other option carried beside where it is a number, and listed for the owner.

## 1. Purpose and meaning

**What it is.** Who is taking liquidity on a coin, and how hard: the dollars bought and sold by takers (a trade's taker side, Q-T3) in a window ending at e, signed (+ buy, - sell: the record's taker convention, quoted in the M9 docstring "sgn = +1 where side == buy, else -1"), split by size: a whale trade is one of 25,000 dollars or more, a retail trade one under (the names' "25k"). For the coin: the minute's taker buying and selling (S01, S02), the 300 s net flow in total, whale and retail (S03 to S05), the whale net flow of the last 1,000 trades on aggregated trades (S06), its 300 s change (S07), the buy/sell ratio (S08) and the 5 s flow rate (S09). For the market: the sums of S01 and S02 (S10, S11), the median ratio (S12, taker) and its drift and shift against the last 2 hours (S13, S14), the whale breadth (S15 to S17), the 10th percentile and the sold share of S06 (S18, S19).

**What it is used for.** Is the selling or buying aggressive, and is it the whales: the side and the why of a move. A5 sets A1's forced selling against S02 and S11.

**How to read it.**
- Dollars are whole dollars; + is net taker buying, - net taker selling. 0 = the coin was seen and the window's buying equals its selling (or it holds no row). Empty = not seen, the reason says why; never read empty as 0.
- S03 = S04 + S05 exactly: every trade is whale or retail.
- S06 counts a taker order as one: fills of one stamp, side and price add up (B3 rule 3), so a 30,000 dollar order filled 10 times is a whale in S06 and 10 retail trades in S04.
- S08 and S12 are ratios of dollars: 1 = as much bought as sold; over 1 buyers lead. S08 is empty NO_TAKER_SELL when the window holds no taker sell.
- S13 is a z score (the drift of the last 5 minute ends against the last 120 in robust spreads); S14 is its square (always 0 or more).
- S15 to S17 run from -1 (every coin's whales selling) to +1 (every coin's whales buying); S19 from 0 to 1.
- At a fire, the minute-end settings (S01, S02, S10, S11, S13, S14, S18, S19) give the last full minute, the fire-second read beside; the others give the window ending at the fire.
- A window longer than 60 s is empty unless the coin was seen through it (as A1's S07 and B3's S04).

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)
















**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.** W in seconds; a trade's dollars = price x amount; whale = 25,000 dollars or more.

| Setting | Quantity | Window | Scope | Read at | Aggregate | Metrics |
|---|---|---|---|---|---|---|
| S01 | taker buy dollars | 60 s | coin | minute end | sum | m9_taker_buy_usd, coin.m9_taker_buy_usd |
| S02 | taker sell dollars | 60 s | coin | minute end | sum | m9_taker_sell_usd, coin.m9_taker_sell_usd |
| S03 | net taker dollars, all trades | 300 s | coin | fire second | sum of + buy - sell | EF.ef_total_cvd |
| S04 | net taker dollars, trades of 25,000 or more | 300 s | coin | fire second | sum | EF.ef_cvd_whale_usd_300s_25k_trades, EF.ef_whale_cvd |
| S05 | net taker dollars, trades under 25,000 | 300 s | coin | fire second | sum | EF.ef_retail_cvd |
| S06 | net taker dollars, aggregated trades of 25,000 or more | the last 1,000 trades | coin | fire second | sum over blocks | EF.ef_cvd_whale_usd_1000t_25k_aggapprox |
| S07 | the change of S04 | S04 at e less S04 at e - 300 s | coin | fire second | difference | EF.ef_whale_cvd_d |
| S08 | taker buy over taker sell dollars | 300 s | coin | fire second | ratio | (the coin input of S12) |
| S09 | net taker dollars a second | 5 s | coin | fire second | sum / 5 | EF.ef_flow_rate_5s |
| S10 | S01 of the coins | 60 s | market | minute end | sum | m9_mkt_taker_buy_usd |
| S11 | S02 of the coins | 60 s | market | minute end | sum | m9_mkt_taker_sell_usd |
| S12 | S08 of the coins | 300 s | market | fire second | median | taker |
| S13 | S12 at the last 5 and the last 120 minute ends | 2 h | market | minute end | (mean of 5 - mean of 120) / robust spread | taker_drift |
| S14 | the same | 2 h | market | minute end | S13 squared | taker_shift |
| S15 | S04 of the coins | 300 s | market | fire second | share with S04 over 0 less share under 0 | whale_net |
| S16 | S06 of the coins | the last 1,000 trades | market | fire second | the same share on S06 | whale_net_1000t |
| S17 | S07 of the coins | 600 s | market | fire second | the same share on S07 | whale_flow, whale_flow_1000t |
| S18 | S06 of the coins | the last 1,000 trades | market | minute end | the 10th percentile (nearest rank) | EF.ef_dl_whale_p10 |
| S19 | S06 of the coins | the last 1,000 trades | market | minute end | share with S06 under 0 | EF.ef_dl_whale_sold_share |

Notes on the sorting:
- Two metrics sorted here by their old names do not belong here, and are left out of the settings: EF.ef_xs_ls_ratio reads the stream ticker_oi (the brief), so it belongs to E2 open_interest (the registry: raw tickers, Binance and Hyperliquid); one_sided_flow is "The share of roster coins whose VPIN is 0.60 or more" (E1 definition), so it belongs to B2 vpin, where it is produced as B2's S03 (CARD_B2_V4.md).
- whale_flow_1000t: dropped by the owner as an exact duplicate of whale_flow (1 Oct 13:34Z, the brief); it goes with its twin, S17.
- EF.ef_whale_cvd: in the same group as EF.ef_cvd_whale_usd_300s_25k_trades (words.py:cvd_whale_usd), which names the window and the floor; taken as its twin (S04).
- coin.m9_taker_buy_usd and coin.m9_taker_sell_usd: the minute's values read at a fire, as A1's coin.m9_long_liq_usd (S01, S02).
- m9_taker_*: the M9 module summed [m, m + 60 s) by exchange time; the owner's ruling 1 for a taker window (SOURCE_SPEC_trades_V1) gives (e - 60 s, e] received by e, so the edges and the late rows differ from the old module.
- S13, S14, S15 to S17 are engine readings at the fire second in the record; S13 and S14 are made at minute ends from S12's minute-end values (O-B1-6), S15 to S17 at the fire second.

**The scale and the limits (measured, 17 Sep 2026, T6).** Lowest / middle / highest of the 1,440 minute ends; the middle of an even count is the mean of the two middle minutes, rounded as the values are (half up, a tie away from 0).

| | BTC | ETH | ATOM |
|---|---|---|---|
| S01 taker buying, dollars a minute | 6,748 / 1,614,899 / 99,453,719 | 33,866 / 1,336,098 / 70,866,171 | 0 / 2,108 / 170,452 |
| S02 taker selling, dollars a minute | 18,896 / 1,719,331 / 47,106,808 | 39,000 / 1,389,449 / 36,827,044 | 0 / 2,102 / 125,659 |
| S03 net taker dollars, 300 s | -56,476,137 / -354,684 / 65,836,943 | -24,945,263 / -322,548 / 68,098,265 | -134,689 / -1,080 / 199,369 |
| S04 whale net dollars, 300 s | -38,993,528 / -398,998 / 57,772,010 | -14,344,568 / -118,015 / 44,893,469 | -36,994 / 0 / 66,729 |
| S05 retail net dollars, 300 s | -17,482,608 / 121,937 / 15,427,711 | -16,829,580 / -131,266 / 23,204,796 | -134,689 / -1,272 / 199,369 |
| S06 whale blocks of the last 1,000 rows, dollars | -13,176,169 / -43,022 / 13,102,483 | -6,294,830 / -16,115 / 3,155,703 | -86,713 / 0 / 117,470 |
| S07 the change of S04, dollars | -87,205,993 / -146,965 / 63,165,579 | -51,186,372 / -15,796 / 40,726,455 | -66,729 / 0 / 66,729 |
| S08 buy over sell, 300 s | 0.1521 / 0.9539 / 6.1911 | 0.2529 / 0.9623 / 3.7014 | 0.0176 / 0.9596 / 38.3602 |
| S09 net dollars a second, 5 s | -2,356,876 / -238 / 2,552,134 | -937,708 / -663 / 3,714,433 | -13,825 / 0 / 9,556 |

| Market | lowest / middle / highest |
|---|---|
| S10 taker buying of the coins, dollars a minute | 763,000 / 6,658,224 / 150,911,241 |
| S11 taker selling of the coins, dollars a minute | 837,675 / 6,840,592 / 82,328,429 |
| S12 taker, the median ratio | 0.3929 / 0.9799 / 2.3072 |
| S13 taker_drift | -2.006 / -0.0857 / 3.725 |
| S14 taker_shift | 0 / 0.3543 / 13.8753 |
| S15 whale_net | -0.3333 / -0.0208 / 0.3333 |
| S16 whale_net_1000t | -0.25 / -0.0208 / 0.25 |
| S17 whale_flow | -0.3958 / 0 / 0.3542 |
| S18 the 10th percentile of S06, dollars | -372,861 / -29,202 / 0 |
| S19 the sold share of S06 | 0 / 0.125 / 0.3125 |

- Empty values on 17 Sep: 50 of the 1,065,600 rows, all ATOM's and all TRADES_HOLE: its feed had a stretch of more than 60 s without a trade between 21:30 and 21:31, so the windows longer than 60 s that hold it are empty (S03 to S05 and S08: the 5 minute ends 21:31 to 21:35; S07, which needs 600 s: 10, to 21:40; S06, whose 1,000 rows reach further back on ATOM: 20, to 21:50). Seen at e only (seen_at_e_off), each of them has a value.
- No flag in the rows of BTC, ETH, ATOM and the market on the day (no repeated row; every thin base present).
- S10 and S11 counted all 48 coins at every minute end; S12 counted 48, and 47 at the 5 minute ends where ATOM was out.
- One scale per coin: ATOM's middle minute of taker buying (2,108 dollars) is 1/766 of BTC's (1,614,899 dollars); on ATOM, S04 is 0 at 1,420 of its 1,435 valued minute ends (5 below 0, 10 above) and S06 at 1,194 of 1,420: a whale trade (25,000 dollars or more) is rare on a thin coin.

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | File | Days read |
|---|---|---|
| trades, USDT contract | trades_<COIN>USDT_<day>.csv.gz | D; the rows of D-1 stamped in its last 2 h 10 min and its last 3,000 rows (all of D-1 when it has 3,000 rows or fewer; S13 at the start of D reads 2 h back, S06 1,000 rows back); D-1 and D-2 for the thin state |
| roster | knowledge/roster/ROSTER_<monday>.csv | the week of D |
| the moment e | given by the caller (a fire second) | |

Store: Expansion disk, volat_archive/pulled_20260910_eramap/tardis/binance-futures. No liquidation file is read for a value; the liquidation reader v6 gives its alive and thin rule on the same trades files.

**Outputs**, per setting: for each coin (S01 to S09) or the market (S10 to S19), a value at each step of the setting's clock in D (rule 23: S09 every 5 s, 17,280 a day; every other setting at the 1,440 minute ends) and at a moment the caller names: whole dollars (S01 to S07, S09 to S11, S18), or a number rounded to 4 decimals and written without trailing zeros (S08, S12 to S17, S19); or empty with its reason. With every value the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | B1, its readers and stamper, each with sha16 |
| source | every file read, each with sha16 |
| as_of | e |
| known_at | the latest arrival of the rows counted (a market value: the latest of the coins counted; S13 and S14: S12's at the last minute end), else e |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 60 s |
| stale | true when the value is empty because the feed went quiet or thin (a market value: every coin's reason is) |
| empty_reason | none, or the reason |

- Beside, switched off: at a fire, the fire-second read beside every minute-end setting (fire_second_off); S03 to S08 empty only when the coin is not seen at e (seen_at_e_off, O-B1-1); the coverage of every market setting (coverage: the coins counted).
- Empty reasons: NO_ROSTER, NO_FILE, SHORT_HISTORY, TRADES_HOLE, THIN_FEED, BAD_INPUT, NO_TAKER_SELL, NO_SPREAD, ALL_COINS_EMPTY
- Flags: DUPLICATE_ROW, NO_RATE_BASE, BAD_INPUT
- New: NO_TAKER_SELL (a ratio with no taker sell in its window; the M9 card's NO-TAKER-SELL), NO_SPREAD (S13 with a robust spread of 0); SHORT_HISTORY as B2's (fewer than 1,000 rows), and for S13 a 2 h with a minute end not valued. BAD_INPUT as a flag names a coin taken out by a bad row while others count (A1 rule 10).

## 3. Where the information comes from, and how it is processed

**Source.** The trades stream, quoted word for word in SOURCE_SPEC_trades_V1.md:
- timestamp: "timestamp provided by exchange in microseconds since epoch - if exchange does not provide one local_timestamp value is used as a fallback" (Q-T3); local_timestamp: "message arrival timestamp in microseconds since epoch" (Q-T3);
- side: "liquidity taker side (aggressor), possible values: buy - liquidity taker was buying, sell - liquidity taker was selling, unknown - exchange did not provide that information" (Q-T3), mapped "side: binanceTrade.m ? 'sell' : 'buy'," (Q-N2): a sell row is a taker selling;
- price: "trade price as provided by exchange" (Q-T3), "price: Number(binanceTrade.p)," (Q-N2); amount: "trade amount as provided by exchange" (Q-T3), "amount: Number(binanceTrade.q)," (Q-N2); id: "trade id as provided by exchange" (Q-T3);
- one row is one trade of the trade channel, "return message.stream.endsWith('@trade')" (Q-N2), not of "aggTrade: Aggregated futures trade executions stream" (Q-T4); off-book trades are not rows: "const isOffBookTrade = binanceTrade.X === 'INSURANCE_FUND' || binanceTrade.X === 'ADL' || binanceTrade.X === 'NA'" (Q-N3).

Rows only through prod_reader_trades_v1.py (exact dollars as integer units); alive and thin through prod_reader_liquidations_v6.py.

**Processing.** Each line is a requirement; its ruling is in brackets.
1. A time window: the rows stamped after e - W and up to e, in exchange time, and received by e [A1 rule 1; SOURCE_SPEC_trades_V1, ruling 1 of 3 Oct].
2. A row's dollars = price x amount, exact; a sum is rounded once, to the whole dollar, half up (a tie goes away from 0: -2.5 gives -3) [A1 rule 2].
3. Side: a buy row counts +, a sell row - [Q-T3, Q-N2; the record's taker convention]. S01 sums the buy dollars, S02 the sell dollars.
4. Size: a row of 25,000 dollars or more is a whale trade (S04), one under is retail (S05); S03 counts every row, so S03 = S04 + S05 [the names' 25k].
5. S06: the last 1,000 rows stamped at or before e and received by e, in order of stamp and file line [B2 rule 1]; cut into blocks of consecutive rows with the same stamp, side and price [B3 rule 3]; a block of 25,000 dollars or more is a whale; S06 = the signed dollars of the whale blocks [the name aggapprox; O-B1-2]. Fewer than 1,000 rows in D-1 and D: empty SHORT_HISTORY [B2 rule 6].
6. S07 = S04 at e less S04 at e - 300 s; empty when either is empty, with S04 at e's reason first [O-B1-3].
7. S08 = the buy dollars over the sell dollars of the 300 s, exact, rounded once to 4 decimals, half up; empty NO_TAKER_SELL when the coin is seen and the window has no sell row [the M9 card: "NaN when the taker sell USD of the minute is 0 (state 0, reason NO-TAKER-SELL)"; O-B1-4].
8. S09 = the net dollars of the 5 s window divided by 5, rounded once to the whole dollar, half up [O-B1-5].
9. A coin is seen at e by A1 rule 5 on its trades files (the file of every day the window reaches; a trade in [e - 60 s, e] received by e; the thin state at e off; no bad row in the window); a window of 60 s or less needs only that (S01, S02, S09). A longer window (S03 to S05, S08) and S06's 1,000 rows need the coin seen at every moment of [the window's start, e] and no thin minute in it (B3 rule 6, B2 rule 7) [O-B1-1, ruled B]; S07 needs [e - 600 s, e]. The order of the reasons: NO_FILE, SHORT_HISTORY, TRADES_HOLE, THIN_FEED, BAD_INPUT [O4].
10. A coin value: empty with its reason when the coin is not seen; else the sum (0 when no row counts), the ratio or the rate.
11. S10, S11: the sum of S01 (S02) over the roster coins with a value, the coverage beside (the coins counted). When no coin has a value: empty with their common reason, else ALL_COINS_EMPTY; without a roster file every value is empty NO_ROSTER [A1 rule 8].
12. S12: the median of S08 over the coins with a ratio: the middle value, or the mean of the two middle values, exact, rounded once to 4 decimals, half up. Coins seen but none with a ratio: empty NO_TAKER_SELL; no coin seen: as rule 11. The coverage beside is the coins with a ratio.
13. S13 at a minute end m: x_j = S12 at the minute end m - j x 60 s, for j = 0 to 119 (2 h; the exact medians, before rounding); x_0 empty: S13 empty with x_0's reason; another x_j empty: SHORT_HISTORY. mean5 = the mean of x_0 to x_4, mean120 = the mean of the 120; spread = 1.4826 x the median of |x_j - the median of the x_j|; spread 0: empty NO_SPREAD; S13 = (mean5 - mean120) / spread, rounded once to 4 decimals, half up (a tie away from 0) [taker_drift's definition; O-B1-6, O-B1-7].
14. S14 = the exact S13 squared, rounded once to 4 decimals, half up; empty as S13 [taker_shift's definition; O-B1-8].
15. S15 (S16, S17): over the roster coins with a value of S04 (S06, S07): (the number above 0 less the number below 0) / the number with a value, exact, rounded once to 4 decimals, half up; a coin at 0 counts in the number with a value only [whale_net's definition, "The share of roster coins with whales net buying minus the share with whales net selling (-1 to +1)"; whale_flow "The same on the whale flow delta"; whale_net_1000t "the same on the 1000-trade window"].
16. S18: the 10th percentile of S06 over the coins with a value, nearest rank: the k-th smallest of the n values, k = n / 10 rounded up [the census name cvd_whale_usd_1000t_mkt_p10; O-B1-9]. S19: the number of coins with S06 under 0 over the number with a value, 4 decimals [the census name cvd_whale_neg_share_mkt].
17. A repeated row (an id seen before in its file) counts each time, flagged DUPLICATE_ROW [A1 rule 10].
18. Flags of a market value: the flags of the coins counted, and BAD_INPUT:<coin> for a coin taken out by a bad row while others count; an empty value carries no flag [A1 rule 10, O8].
19. The thin state of D's minutes carries D-1's end; no trades file on D-1: thin taken as off, flagged NO_RATE_BASE [B3 rule 8]. A window crossing 00:00 reads D-1, and S13 at the start of D reads S12 of D-1's last 2 hours [A1 rule 13].
20. At a fire, the minute-end settings (S01, S02, S10, S11, S13, S14, S18, S19) give the last full minute, the read at the fire second beside (fire_second_off); the fire-second settings give the window ending at the fire [A1 rule 12].
21. The roster coins by their Binance symbols, a coin off the roster ignored [A1 rule 14]; every file checked against its expected sha16, a changed file stops the run [A1 rule 15].
22. known_at = the latest arrival of the rows counted (a market value: the latest of the coins counted; S13, S14: x_0's), else e; stale = true for TRADES_HOLE or THIN_FEED (a market value: when every coin's reason is one of them).
23. The clock (edition 7; ruling 3 B, confirmed 17:10Z, 1j; the list of record registers/METRIC_CLOCK_FIFTHS_V1.tsv b2fe2847661005db). day(D) gives each setting at every step of its own clock (SETTINGS_B1_V2.tsv, step_s): S09 every 5 s, the 17,280 moments 00:00:00, 00:00:05, ..., 23:59:55 of D; every other setting at the 1,440 minute ends. At a step P the value is the setting's value with e = P: rules 1 to 19 and 22 read at P (the window (P - 5 s, P] received by P; the coin seen at P; the thin state of the last full minute before P). Its stamps are those of a minute-end row (as_of P, known_at the latest arrival counted, else P; stale by rule 10 at P). Every minute end is a step of the clock: the row there is the row of edition 6. The read at a moment (rule 20) does not change; at a step it gives the day row (E341). A setting gives no row between its own steps (E339).

**Open choices, ruled by the JUDGE (applied; for the owner).**
- O-B1-1 a window longer than 60 s with a dead stretch inside. B (applied): empty unless seen through it, as the owner ruled for A1's S07. A: seen at e only, beside as seen_at_e_off (S03 to S08).
- O-B1-2 S06. A (applied): the last 1,000 rows, cut into blocks inside them (a block across the window's start keeps only its rows inside). B: the last 1,000 blocks.
- O-B1-3 S07, the change. A (applied): against the 300 s before (the two windows do not overlap). B: against S04 60 s before.
- O-B1-4 S08 with no taker sell. A (applied): empty NO_TAKER_SELL, as M9. B: a cap, which no record gives.
- O-B1-5 S09, the record gives only the name EF.ef_flow_rate_5s (a v6 rule set it null). A (applied): the net taker dollars of the 5 s, a second. B: the 5 s sum.
- O-B1-6 S13 and S14 from S12 at the minute ends (A, applied), reproducible at every minute; B: from S12 at the fire seconds of earlier fires.
- O-B1-7 the robust spread. A (applied): 1.4826 x the median absolute deviation (the spread of a standard deviation for a normal sample). B: the interquartile range / 1.349.
- O-B1-8 S14. A (applied): S13 squared. B: the likelihood ratio of a shift of the last 5 of 120, 5 x S13 squared / 2: the same order, the same fifths.
- O-B1-9 S18. A (applied): nearest rank (a value one coin had). B: linear between the two ranks.

## 4. Edge cases

Each case is a small planted input and its exact answer, written as data in EDGES_B1_V3.tsv (the grammar of oracle_A1_v1.py with plant_B_v2.py's items trade, tfile and tspread). Roster BTC and ETH unless said otherwise; times in seconds from the minute end m (12:00 unless m: is given); a coin answer is for BTC unless a coin is named. The background: each roster coin trades one buy of 100 dollars at every whole second of D-2, D-1 and D, received 50 ms later. So at a minute end: S01 = 5,900 (59 buys), S03 = S05 = 29,900 (299 buys), S09 = 80 (4 buys in 5 s), S02 = S04 = S06 = 0, and S08 and S12 have no taker sell. Dollars are whole; a ratio or share is rounded to 4 decimals and written without trailing zeros.

**Shared: the stream cases of A1's card, by A1's id, with B1's answers.** A1's E8, E10, E11, E13, E17 to E20, E24, E25, E27, E34, E35, E37, E41 to E45, E47 to E49 and E52 are about A1's windows, contracts and S07, or add nothing a case below does not hold.

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a trades file whose sha16 differs from the expected list | roster:BTC,ETH; tfile:BTC:D:changed | S01=REFUSED; S02=REFUSED; S03=REFUSED; S04=REFUSED; S05=REFUSED; S06=REFUSED; S07=REFUSED; S08=REFUSED; S09=REFUSED; S10=REFUSED; S11=REFUSED; S12=REFUSED; S13=REFUSED; S14=REFUSED; S15=REFUSED; S16=REFUSED; S17=REFUSED; S18=REFUSED; S19=REFUSED |
| E2 | a row of the window received 5 s after e | roster:BTC,ETH; trade:r1:BTC:-1.5:sell:30000:1:5 | S02=0; S04=0; S10=11800; S11=0; beside S10:V-COV=2; stamps S02:known_at=0 |
| E3 | a row received exactly at e | roster:BTC,ETH; trade:r1:BTC:-0.5:sell:30000:1:0 | S02=30000; S03=-100; S04=-30000; S11=30000; stamps S02:known_at=0 |
| E4 | the trades stopped 61 s before e | roster:BTC,ETH; trades:BTC:stop:-61 | S01=empty TRADES_HOLE; S04=empty TRADES_HOLE; S10=5900; beside S10:V-COV=1; stamps S01:stale=true |
| E5 | every coin thin | roster:BTC,ETH; trades:BTC:thin; trades:ETH:thin | S01=empty THIN_FEED; S04=empty TRADES_HOLE; S10=empty THIN_FEED; beside S04:V-SEEN_AT_E=EMPTY:THIN_FEED; stamps S10:stale=true |
| E6 | coins out for different reasons | roster:BTC,ETH; trades:BTC:none:D; trades:ETH:stop:-61 | S10=empty ALL_COINS_EMPTY; S12=empty ALL_COINS_EMPTY; stamps S10:stale=false |
| E7 | 00:00: the windows in D-1 | m:00:00; roster:BTC,ETH; trade:r1:BTC:-30.5:sell:30000:1 | S02=30000; S04=-30000 |
| E9 | known_at: the latest arrival counted | roster:BTC,ETH; trade:r1:BTC:-10.5:sell:1000:1:-0.5 | S02=1000; S11=1000; stamps S02:known_at=-0.5,stale=false; S11:known_at=-0.5 |
| E12 | the 60 s edges: sells at e - 60 s, just after, and at e | roster:BTC,ETH; trade:r1:BTC:-60:sell:1000:1; trade:r2:BTC:-59.999999:sell:1000:1; trade:r3:BTC:0:sell:1000:1 | S02=2000 |
| E14 | a buy row only | roster:BTC,ETH; trade:r1:BTC:-4.5:buy:30000:1 | S01=35900; S02=0; S03=59900; S04=30000; S05=29900; S09=6080 |
| E15 | a row of unknown side, the other coin selling | roster:BTC,ETH; trade:r1:BTC:-4.5:unknown:1000:1; trade:r2:ETH:-4.5:sell:1000:1 | S02=empty BAD_INPUT; S11=1000; flags S11=BAD_INPUT:BTC; beside S11:V-COV=1; stamps S02:stale=false |
| E16 | a row with no price on the only coin | roster:BTC; trade:r1:BTC:-4.5:sell::1 | S02=empty BAD_INPUT; S11=empty BAD_INPUT; stamps S11:stale=false |
| E21 | a 1000-symbol coin and a coin off the roster | roster:1000PEPE,ETH; trade:r1:1000PEPE:-10.5:sell:0.01:3000000; trade:r2:SOL:-10.5:sell:30000:1; coin 1000PEPE | S04=-30000 |
| E22 | trades stopped exactly 60 s before e | roster:BTC,ETH; trades:BTC:stop:-61; trades:ETH:stop:-60; coin ETH | S01=0; S03=24000; S04=0; S10=0; beside S10:V-COV=1; stamps S01:known_at=0 |
| E23 | a coin thin | roster:BTC,ETH; trades:BTC:thin | S01=empty THIN_FEED; S04=empty TRADES_HOLE; beside S04:V-SEEN_AT_E=EMPTY:THIN_FEED; stamps S04:stale=true |
| E26 | a trades file of 20 bytes | roster:BTC,ETH; tfile:BTC:D:empty20 | S01=empty TRADES_HOLE; stamps S01:stale=true |
| E28 | a quiet window: the background only | roster:BTC,ETH | S01=5900; S02=0; S03=29900; S04=0; S05=29900; S06=0; S07=0; S08=empty NO_TAKER_SELL; S09=80; S10=11800; S11=0; S12=empty NO_TAKER_SELL; S13=empty NO_TAKER_SELL; S14=empty NO_TAKER_SELL; S15=0; S16=0; S17=0; S18=0; S19=0; beside S15:V-COV=2; stamps S01:known_at=-0.95; S02:known_at=0; S08:stale=false |
| E29 | a coin seen with only buys, the other out | roster:BTC,ETH; trades:ETH:stop:-61; trade:r1:BTC:-4.5:buy:1000:1 | S10=6900; S11=0; beside S10:V-COV=1 |
| E30 | no roster file | roster:none; trade:r1:BTC:-4.5:sell:1000:1 | S01=empty NO_ROSTER; S04=empty NO_ROSTER; S10=empty NO_ROSTER; S12=empty NO_ROSTER; S13=empty NO_ROSTER |
| E31 | some coins seen, one out | roster:BTC,ETH,SOL; trades:SOL:stop:-61 | S10=11800; S11=0; beside S10:V-COV=2 |
| E32 | a repeated row | roster:BTC,ETH; trade:d1:BTC:-10.5:sell:30000:1; trade:d1:BTC:-10.5:sell:30000:1 | S02=60000; S04=-60000; S11=60000; flags S02=DUPLICATE_ROW:BTC; S04=DUPLICATE_ROW:BTC; S11=DUPLICATE_ROW:BTC |
| E33 | the coverage at a fire | roster:BTC,ETH; trades:ETH:stop:-61; at fire+30 | S10=5900; beside S10:V-COV=1; S10:V-FIRE=5900 |
| E36 | 00:00 with the trades file of D-1 missing | m:00:00; roster:BTC,ETH; trades:BTC:none:D-1 | S01=empty NO_FILE; S04=empty NO_FILE; stamps S01:stale=false |
| E38 | no trades file of D | roster:BTC,ETH; trades:BTC:none:D | S01=empty NO_FILE |
| E39 | flag conditions on a coin left out | roster:BTC,ETH; trades:BTC:lag:70; trade:d1:BTC:-10.5:sell:200:5:59; trade:d1:BTC:-10.5:sell:200:5:59 | S10=5900; beside S10:V-COV=1 |
| E40 | flag conditions beside an empty value | roster:BTC; trades:BTC:lag:70 | S01=empty TRADES_HOLE; S10=empty TRADES_HOLE; stamps S10:stale=true |
| E46 | a fire exactly at a minute end | roster:BTC,ETH; trade:r1:BTC:-30.5:sell:1000:1; at fire+0 | S02=1000; beside S02:V-FIRE=1000 |
| E50 | a full day | roster:BTC,ETH; day:full | S01=rows=1440; S04=rows=1440; S10=rows=1440; S13=rows=1440 |
| E51 | no trades file on D-1: no rate base | roster:BTC,ETH; trades:BTC:none:D-1 | S01=5900; S10=11800; flags S01=NO_RATE_BASE:BTC; S10=NO_RATE_BASE:BTC |

**B1's own cases: every boundary of rules 1 to 22.**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E301 | a sell of exactly 25,000 dollars, a whale | roster:BTC,ETH; trade:w1:BTC:-10.5:sell:25000:1 | S01=5900; S02=25000; S03=4900; S04=-25000; S05=29900; S06=-25000; S07=-25000; S08=1.196; S09=80; S10=11800; S11=25000; S12=1.196; S13=empty SHORT_HISTORY; S14=empty SHORT_HISTORY; S15=-0.5; S16=-0.5; S17=-0.5; S18=-25000; S19=0.5; beside S12:V-COV=1; S15:V-COV=2; stamps S04:known_at=-10.5; S06:known_at=-10.5 |
| E302 | a sell of 24,999.99 dollars: retail | roster:BTC,ETH; trade:w1:BTC:-10.5:sell:24999.99:1 | S03=4900; S04=0; S05=4900; S06=0 |
| E303 | two fills of 12,500 at one stamp, side and price | roster:BTC,ETH; trade:a1:BTC:-10.5:sell:12500:1; trade:a2:BTC:-10.5:sell:12500:1 | S04=0; S05=4900; S06=-25000 |
| E304 | a sweep: the same stamp and side, two prices | roster:BTC,ETH; trade:a1:BTC:-10.5:sell:12500:1; trade:a2:BTC:-10.5:sell:12501:1 | S05=4899; S06=0 |
| E305 | a block across the start of the 1,000 rows | roster:BTC,ETH; trade:p1:BTC:-999.5:sell:15000:1; trade:p2:BTC:-999.5:sell:15000:1 | S04=0; S06=0 |
| E306 | S07: a whale sell in the 300 s before | roster:BTC,ETH; trade:w1:BTC:-310.5:sell:30000:1 | S04=0; S07=30000; S17=0.5 |
| E307 | S08 rounded once, half up; S12 the mean of the two middle ratios | roster:BTC,ETH; trade:s1:BTC:-100.5:sell:30000:1; trade:s2:ETH:-100.5:sell:10000:1 | S08=0.9967; S12=1.9933; beside S12:V-COV=2 |
| E308 | S12 the middle of three ratios | roster:BTC,ETH,SOL; trade:s1:BTC:-100.5:sell:10000:1; trade:s2:ETH:-100.5:sell:30000:1; trade:s3:SOL:-100.5:sell:20000:1 | S12=1.495; beside S12:V-COV=3 |
| E310 | S09: the 5 s edges and a tie | roster:BTC,ETH; trade:b1:BTC:-5:buy:1000:1; trade:b2:BTC:-4.999999:buy:2.5:1 | S09=81 |
| E311 | a negative tie rounds away from 0 | roster:BTC,ETH; trade:s1:BTC:-100.5:sell:29900.5:1 | S03=-1; S04=-29901; S05=29900 |
| E312 | S13 and S14: S12 alternating over the 2 h | roster:BTC; tspread:BTC:-7320.5:-0.5:120:sell:10000:1 | S12=0.9967; S13=-0.1349; S14=0.0182 |
| E313 | S13 with a robust spread of 0 | roster:BTC; tspread:BTC:-7380.5:-0.5:60:sell:10000:1 | S12=0.598; S13=empty NO_SPREAD; S14=empty NO_SPREAD; stamps S13:stale=false |
| E314 | S13 with the 2 h not whole | m:01:00; roster:BTC; trades:BTC:none:D-1; tspread:BTC:-299.5:-0.5:60:sell:10000:1 | S12=0.598; S13=empty SHORT_HISTORY; flags S12=NO_RATE_BASE:BTC |
| E315 | S18 the 10th percentile of 11 coins, S19 the sold share | roster:BTC,ETH,SOL,XRP,BNB,DOGE,ADA,TRX,LINK,LTC,AVAX; trade:w1:BTC:-10.5:sell:50000:1; trade:w2:ETH:-10.5:sell:30000:1 | S16=-0.1818; S18=-30000; S19=0.1818; beside S18:V-COV=11 |
| E316 | S15 and S16: one whale buying, one selling, one at 0 | roster:BTC,ETH,SOL; trade:w1:BTC:-10.5:buy:30000:1; trade:w2:ETH:-10.5:sell:30000:1 | S15=0; S16=0; beside S15:V-COV=3 |
| E317 | S04 with a dead stretch inside the 300 s | roster:BTC,ETH; trades:BTC:gap:-280:-200 | S01=5900; S04=empty TRADES_HOLE; beside S04:V-SEEN_AT_E=0; stamps S04:stale=true |
| E318 | S06 with fewer than 1,000 rows | m:00:10; roster:BTC,ETH; tfile:BTC:D-1:empty20 | S04=0; S06=empty SHORT_HISTORY; S16=0; flags S04=NO_RATE_BASE:BTC; beside S16:V-COV=1; stamps S06:stale=false |
| E319 | S07 with a dead stretch in the 300 s before | roster:BTC,ETH; trades:BTC:gap:-580:-500 | S04=0; S07=empty TRADES_HOLE; stamps S07:stale=true |
| E320 | S13 at a fire gives the last full minute | roster:BTC; tspread:BTC:-7320.5:-0.5:120:sell:10000:1; at fire+30 | S13=-0.1349 |
| E321 | S11 at a fire, the read at the fire beside | roster:BTC,ETH; trade:s1:BTC:-30.5:sell:1000:1; trade:s2:BTC:10.5:sell:2000:1; at fire+30 | S11=1000; beside S11:V-FIRE=2000 |
| E322 | S06 at 00:10 with a trades file of D-1 of 1,001 rows, all in its first 1,000 s | m:00:10; roster:BTC,ETH; trades:BTC:gap:-86000:-300 | S01=5900; S04=empty TRADES_HOLE; S06=empty TRADES_HOLE; S16=0; flags S01=NO_RATE_BASE:BTC; beside S04:V-SEEN_AT_E=0; S06:V-SEEN_AT_E=0; S16:V-COV=1; stamps S04:stale=true; S06:stale=true |
| E323 | the 300 s edges and the window of S07: rows at exactly e - 300 s and e - 600 s, and just after each | roster:BTC,ETH; trade:w1:BTC:-300:sell:30000:1; trade:w2:BTC:-299.999999:sell:30000:1; trade:w3:BTC:-600:buy:30000:1; trade:w4:BTC:-599.999999:buy:40000:1 | S03=-100; S04=-30000; S05=29900; S07=-40000; S08=0.9967; S17=-0.5; beside S17:V-COV=2; stamps S03:known_at=-0.95 |
| E324 | S06 with exactly 1,000 rows | m:00:17; roster:BTC,ETH; tfile:BTC:D-1:empty20; trades:BTC:gap:-1020.5:-1000.5 | S06=empty TRADES_HOLE (the oldest of the 1,000 is the first trade of the tape: not seen at its moment); beside S06:V-SEEN_AT_E=0; stamps S06:stale=true |
| E325 | S06 with 999 rows | m:00:17; roster:BTC,ETH; tfile:BTC:D-1:empty20; trades:BTC:gap:-1020.5:-999.5 | S06=empty SHORT_HISTORY; beside S06:V-SEEN_AT_E=EMPTY:SHORT_HISTORY; stamps S06:stale=false |
| E326 | S13 and S14 with every one of the 120 minute ends valued, the one before not | roster:BTC; tspread:BTC:-7140.5:-0.5:120:sell:10000:1 | S12=1.495; S13=0.045; S14=0.002 (x_119 = 2.99; a 121st point would be empty) |
| E327 | S18 the 10th percentile of 10 coins | roster:BTC,ETH,SOL,XRP,BNB,DOGE,ADA,TRX,LINK,LTC; trade:w1:BTC:-10.5:sell:50000:1; trade:w2:ETH:-10.5:sell:30000:1 | S16=-0.2; S18=-50000; S19=0.2; beside S18:V-COV=10 |
| E328 | the fire-second settings read at a fire | roster:BTC,ETH; trade:w1:BTC:10.5:sell:30000:1; at fire+30 | S02=0; S03=-100; S04=-30000; S06=-30000; S09=80; S12=0.9967; S15=-0.5; S16=-0.5; beside S02:V-FIRE=30000; S12:V-COV=1; S15:V-COV=2; stamps S04:known_at=10.5 |
| E329 | S12 with one coin out and the other seen without a taker sell | roster:BTC,ETH; trades:ETH:stop:-61 | S12=empty NO_TAKER_SELL (not the reason of the coin out); S13=empty NO_TAKER_SELL; beside S12:V-COV=0; stamps S12:stale=false; S13:stale=false |
| E330 | S13 at 01:00: the minute ends of its 2 h in D-1 | m:01:00; roster:BTC; tspread:BTC:-7320.5:-0.5:120:sell:10000:1 | S12=0.9967; S13=-0.1349; S14=0.0182 (as E312, one hour after 00:00) |
| E331 | S06, S07 and the market of S06 at 00:00, from the rows of D-1 | m:00:00; roster:BTC,ETH; trade:w1:BTC:-100.5:sell:30000:1 | S04=-30000; S06=-30000; S07=-30000; S16=-0.5; S18=-30000; S19=0.5; beside S18:V-COV=2; stamps S06:known_at=-100.5 |


**The clock (edition 7, rule 23; at "step+s" = the day row s seconds after m):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E332 | S09 at a 5 s step that is not a minute end | roster:BTC,ETH; trade:r1:BTC:3:sell:1000:1; at step+5 | S09=-120 ((400 - 1,000) / 5; the background buy at +5 s is received after the step); stamps S09:known_at=4.05, stale=false |
| E333 | the same plant at m | roster:BTC,ETH; trade:r1:BTC:3:sell:1000:1 | S09=80 (the row of edition 6); stamps S09:known_at=-0.95 |
| E334 | the start and the end of a step window | roster:BTC,ETH; trade:r1:BTC:0:sell:1000:1; trade:r2:BTC:5:sell:500:1; at step+5 | S09=-20 (the sell at m out, the sell at m + 5 s in) |
| E335 | the same rows at m | as E334, at m | S09=-120 |
| E336 | the first step of D, no D-1 trades file | m:00:00; roster:BTC,ETH; trades:BTC:none:D-1; at step+5 | S09=80, flagged NO_RATE_BASE:BTC; stamps S09:stale=false |
| E337 | the same at 00:00:00 | as E336, at m | S09=empty NO_FILE (its window reaches D-1); stamps S09:stale=false |
| E338 | rows a day | roster:BTC,ETH | S09=rows=17280; S01, S08 and the market S10: rows=1440 |
| E339 | between a setting's steps | roster:BTC,ETH; at step+5 | S01, S08, S10: NO_ROW; S09=80 |
| E340 | seen at m, not at the next step | roster:BTC,ETH; trades:BTC:stop:-56; at step+5 | S09=empty TRADES_HOLE; stamps S09:stale=true |
| E341 | the two calls agree at a step | as E332, at fire+5 | S09=-120; stamps S09:known_at=4.05 |

## 5. Test cases (edition 7, CLK, 6 Oct 2026: prod_B1_v3.py efc2bc5223eb88e8, SETTINGS_B1_V2.tsv b408ba789fbe9674, EDGES_B1_V4.tsv; run 6 Oct 2026)

| Test | What runs | Passes when | Result |
|---|---|---|---|
| T1 Edge cases | the 69 cases planted as files (plant_B_v2.py), through prod_B1_v3.py by prove_B1_v3.py (a step+s case: the day row s seconds after m) | every answer, flag, stamp and variant exact | PASS: 69 of 69 (job 8332, 135.5 s, 2 workers; work_CLK/t1_B1_r1) |
| T2 Two readings | edges_check_v14.py --card with oracle_B1_v2.py | SELFTEST ALL EXPECTATIONS HOLD; EDGES B1 PASS | PASS on the installed files (registers/CARD_B1_V7.md, EDGES_B1_V4.tsv): SELFTEST ALL EXPECTATIONS HOLD; EDGES B1: 69 cases, 19 settings: PASS |
| Breaks | prove_B1_v3.py --break: (1) S09 at the minute ends only; (2) a step's value read at the minute end before it; (3) the steps one step late | every break fails a case | CAUGHT (job 8332): minute_only 6 failures, value_minute 7, shift 1 (this shift only moves the first and last step of D; prove_C1_v6 has the stronger form, a value written one step late) |
| T3 Real days | 17 Sep and 20 Jul: every row at a minute end against the final l0b file (edition 6), field for field; S09 at the other steps for BTC, ETH and PENGU against the independent reading on the day's raw rows (oracle_B1_v2 on oracle_B3_v1.real_tape) | 0 differences | PASS, 0 differences not explained (test work_CLK/tests/clk1_B1_v1.py 51a43af6a13fdf8b, job 8379; 20 Jul again on KF, the packs root of its seal, clk1_B1_v4.py 0d52eb82ccbc4990, job 8389). 17 Sep: 1,065,600 minute-end rows equal to the final file and to edition 6 run on the same packs; S09 at every 5 s step equal to edition 6 at that step (829,440 rows); 432,000 values at 3,000 random seconds (the time law) equal; the raw-row reading (oracle_B1_v2.coin on a tape read from the raw trades files) BTC, ETH, PENGU: 20,160 values each, 0 differ. 20 Jul: 1,108,800 minute-end rows equal to edition 6 run on the same packs; 64 differ from the sealed file, all at 00:00 for AERO, CRV, DASH, ETC and the market (flag NO_RATE_BASE only; their raw files of 13 to 18 Jul landed on 6 Oct 11:00Z, after the seal); 864,000 S09 rows equal; 449,916 random-second values equal; raw rows BTC 20,112, ETH 20,095, PENGU 20,126 values, 0 differ (48, 65 and 34 left out: windows touching a minute TRF filled). The one-clock checks: 0 rows off the 5 s grid or their step; the identity S01 - S02 = 5 x the 12 S09 of the minute 0 unexplained (17 Sep: 69,071 coin-minutes, 5,198 exact, 58,079 the rounding of S09, 5,794 trades received after their 5 s step; 20 Jul: 71,931, 5,646, 61,763, 4,522; work_CLK/clk1_B1_<job>_<D>_diff.tsv); 0 rows known after their as_of (lah_lookahead_v2 census, work_CLK/lah_B1_8379, lah_B1_8389) |
| T4 Stamps and empties | every row of T3 through stamp_rows | the 8 stamps filled; empty never 0; known_at never after as_of | PASS: 1,825,920 (17 Sep) and 1,900,800 (20 Jul) rows stamped, 0 faults |
| T5 Same bytes | day() twice | identical | PASS: cf46dccdb2ac7803 twice (17 Sep), dff3cfebc446cbfa twice (20 Jul on KF) |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case of EDGES_B1_V3.tsv planted as real files (plant_B_v2.py) and run through prod_B1_v2.py (prove_B1_v2.py): day() at m, at() at a fire | every target gives its exact answer, flags, stated stamps and variants; a changed file stops the run (REFUSED) |
| T2 Two readings | each case through oracle_B1_v1.py (edges_check_v10.py --selftest) | it equals the hand answer |
| T3 Real day | 17 Sep 2026: S01 to S09 and their variants for BTC, ETH and ATOM at every minute end, against a recompute on the raw rows; the market settings recomputed from every coin's exact values | every value equal, every difference explained |
| T4 Stamps and empties | every value of the day through stamp_rows | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | the day built twice | the same hash |
| T6 Scale | from T3 | the scale written into part 1 (the next edition) |

Breaks (step 3): rules of the producer broken in memory, each caught by T1.

**Results (4 and 5 Oct 2026, from code/).** The first agent wrote parts 1 to 5, the data files, the reading and edition 1 of the producer (4 Oct, 21:57 to 22:20 UTC) and was stopped by a machine restart during the tests; the tests were run again from the files by the third agent (4 Oct 23:31 UTC to 5 Oct 00:54 UTC).

| Test | Result |
|---|---|
| T2 | edges_check_v10.py and edges_check_v14.py --card CARD_B1_V4.md (and CARD_B1_V5.md) --selftest: ALL EXPECTATIONS HOLD; EDGES B1: 59 cases, 19 settings: PASS (26.8 s and 27.1 s; 28.3 s and 28.4 s); before, edition 2's 56 cases PASS (25.0 s and 23.8 s) and edition 1's 49 cases PASS (19.6 s and 18.4 s) |
| T1 | prove_B1_v2.py --root plants_B1_r3 --workers 3: the 59 cases of EDGES_B1_V3.tsv planted (24.3 s), PASS (71.3 s); before, the 56 cases of EDGES_B1_V2.tsv PASS (65.7 s, plants_B1_r2). Edition 1 of the producer: prove_B1_v1.py --root plants_B1_r1: the 49 cases of EDGES_B1_V1.tsv PASS (57.3 s); of the 10 later cases it fails E322 alone (3 failures: S06 SHORT_HISTORY for TRADES_HOLE, its stale, its seen-at-e variant) |
| Breaks | 11 of 11 caught (prod_B1_v2): rule 4 the whale floor strictly over 25,000 (6 failures, E301); rule 12 the even median the upper middle (1, E307); rule 13 the spread without 1.4826 (4, E312 and E326); rule 13 the mean of 6 for 5 (4, E312 and E326); rule 6 S07 against S04 60 s before (2, E323; E306 alone does not catch it); rule 1 received by e dropped (4, E2); rule 5 the D-1 rows of edition 1 (3, E322); rule 16 the rank n / 10 + 1 (1, E327; E315 alone does not catch it); rule 20 a fire-second setting read at the last full minute (4, E328); rule 12 S12 given the reason of the coins out when the coins seen have no ratio (2, E329; E28 alone does not catch it); rule 19 the rows of D-1 of its last hour only (2, E330). 11 of 11 on EDGES_B1_V3.tsv |
| T3 | 17 Sep: S01 to S09 and the six seen_at_e_off of BTC, ETH and ATOM at every minute end against t3_B1.py (the raw rows read apart with pandas, the dollars exact from the strings; alive and thin by oracle_B3_v1.Tape): 64,800 coin-minutes, 0 differences (value, reason, flags, known_at). S10 to S19 and their coverage against the market recomputed from every coin's exact values (t3_B1_mkt_r4.py: the 48 coins read apart, ZEC in chunks by real_tape_lean2.py, equal to the whole reading on BTC and ATOM at all 1,559 points): 14,400 market-minutes, 0 differences (value, flags, known_at, coverage, stale). Edition 1 of the producer gives the same day (hash 02d7a6c0d728acc8): every coin's D-1 holds more than 3,000 rows, so the fix of edition 2 changes no real value of 17 Sep |
| T4 | 1,065,600 rows stamped, 50 empty, 0 faults; the stamper refuses a value beside a reason, an empty value without one and a known_at after as_of |
| T5 | day() twice: 02d7a6c0d728acc8 and 02d7a6c0d728acc8: the same |
| Time | day(20260917): 1,065,600 rows in 17.6 s with 3 workers (48 coins, 145 source files) |
| T6 | part 1, the scale |
