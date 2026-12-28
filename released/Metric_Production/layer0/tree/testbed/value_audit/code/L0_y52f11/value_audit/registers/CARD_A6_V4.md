# A6 liq_ladder: the card (edition 4)

Edition 3 = edition 2 with E80 (E2's NO_VALUE passing through, a reason no case of edition 2 gave: found by the checker's EG6). Edition 2 = edition 1 with three cases of the flags' states (E77 to E79: a repeated ticker row on a coin left out and beside an empty market, a bad print beside an empty market), which the checker's EG7 asks for, and E76 read on the market too.

Producer A6: 66 metrics in 49 settings (17 coin.m1_* metrics are the coin settings read at a fire, with their twins). Streams: the Binance open interest through E2 (built on E2: its S02), the Binance trades and liquidations of the USDT perpetual, through Tardis. Status: defined, built and tested in one pass (steps 1 to 3, the JUDGE lane, 5 Oct 2026). Written from registers/BRIEF_A6_V1.md (its section 6 ignored; its section 4, the record's M1 card, is what each metric was meant to be), registers/CARD_E2_V1.md, registers/SOURCE_SPEC_trades_V1.md, registers/SOURCE_SPEC_derivative_ticker_V2.md and the example of A1 (registers/CARD_A1_V3.md). No measured level is written here: the scale and the limits come from the test run (T6).

## 1. Purpose and meaning

**What it is.** An estimate of the leverage still open at each price around the price: for one coin, the open interest that would be force-closed if the price fell (longs) or rose (shorts) by 1, 2, 3 or 5 percent from the price at the minute end, in dollars and as a share of the open interest. It is made by a ladder per coin and side: every contract of new open interest is placed, when it is opened, at the liquidation price of each of four leverage bands; it leaves the ladder when a liquidation print takes it, when the price crosses its level, or pro rata when the open interest falls. Every contract is one long and one short (E2), so each side's ladder plus its unplaced units equal the open interest after every step. For the market: the sums and medians over the roster coins.

**What it is used for.** Is there fuel within reach: a wall of long leverage just below the price (a fall would force sales: a flush can run) or above it for shorts (a squeeze), or little (the flush has no fuel left). Built on it: none.

**How to read it.**
- 0 = no placed unit in the window. Empty = not known; the reason says why. Never read empty as 0.
- It is an estimate, not a count: the bands, their weights and the price grid are design choices (OPEN O1 to O5); nothing in the data says at which leverage a position was opened.
- The placed share tells how much of the open interest the ladder has placed: it starts at 0 (a cold start places nothing it did not see opened) and rises as the open interest turns over; a low placed share means the windows are a floor.
- Binance sends at most one liquidation per symbol per second (A1): the prints are a floor; the crossing rule removes what the feed does not show.
- The ladder steps once a minute: at a fire, every setting shows the last full minute end (up to 60 s old).

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)











**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.** Every setting is read at the minute end (the ladder steps once a minute); x is the distance from the price, 1, 2, 3 or 5 percent (the owner's windows).

| Setting | Side | Distance | Unit | Scope | Aggregate | Metrics |
|---|---|---|---|---|---|---|
| S01 | long | 1 percent | dollars | coin | the coin's ladder | m1_long_1pct_usd, coin.m1_long_1pct_usd |
| S02 | long | 1 percent | share of OI | coin | the coin's ladder | m1_long_1pct_share, coin.m1_long_1pct_share |
| S03 | long | 2 percent | dollars | coin | the coin's ladder | m1_long_2pct_usd, coin.m1_long_2pct_usd |
| S04 | long | 2 percent | share of OI | coin | the coin's ladder | m1_long_2pct_share, coin.m1_long_2pct_share |
| S05 | long | 3 percent | dollars | coin | the coin's ladder | m1_long_3pct_usd, coin.m1_long_3pct_usd |
| S06 | long | 3 percent | share of OI | coin | the coin's ladder | m1_long_3pct_share, coin.m1_long_3pct_share |
| S07 | long | 5 percent | dollars | coin | the coin's ladder | m1_long_5pct_usd, coin.m1_long_5pct_usd |
| S08 | long | 5 percent | share of OI | coin | the coin's ladder | m1_long_5pct_share, coin.m1_long_5pct_share |
| S09 | short | 1 percent | dollars | coin | the coin's ladder | m1_short_1pct_usd, coin.m1_short_1pct_usd |
| S10 | short | 1 percent | share of OI | coin | the coin's ladder | m1_short_1pct_share, coin.m1_short_1pct_share |
| S11 | short | 2 percent | dollars | coin | the coin's ladder | m1_short_2pct_usd, coin.m1_short_2pct_usd |
| S12 | short | 2 percent | share of OI | coin | the coin's ladder | m1_short_2pct_share, coin.m1_short_2pct_share |
| S13 | short | 3 percent | dollars | coin | the coin's ladder | m1_short_3pct_usd, coin.m1_short_3pct_usd |
| S14 | short | 3 percent | share of OI | coin | the coin's ladder | m1_short_3pct_share, coin.m1_short_3pct_share |
| S15 | short | 5 percent | dollars | coin | the coin's ladder | m1_short_5pct_usd, coin.m1_short_5pct_usd |
| S16 | short | 5 percent | share of OI | coin | the coin's ladder | m1_short_5pct_share, coin.m1_short_5pct_share |
| S17 | both |  | share of OI | coin | 1 - unplaced / (2 x OI) | m1_placed_share, coin.m1_placed_share |
| S18 | long |  | count | coin | the minute's step | m1_prints_long_n |
| S19 | short |  | count | coin | the minute's step | m1_prints_short_n |
| S20 | both |  | count | coin | the minute's step | m1_prints_matched_n |
| S21 | both |  | count | coin | the minute's step | m1_prints_level_reached_n |
| S22 | long |  | units | coin | the minute's step | m1_crossed_long_units |
| S23 | short |  | units | coin | the minute's step | m1_crossed_short_units |
| S24 | both |  | units | coin | the minute's step | m1_added_units |
| S25 | long | 1 percent | dollars | market | sum over the coins | m1_mkt_long_1pct_usd_sum |
| S26 | long | 1 percent | dollars | market | median over the coins | m1_mkt_long_1pct_usd_median |
| S27 | long | 1 percent | share of OI | market | median over the coins | m1_mkt_long_1pct_share_median |
| S28 | long | 2 percent | dollars | market | sum over the coins | m1_mkt_long_2pct_usd_sum |
| S29 | long | 2 percent | dollars | market | median over the coins | m1_mkt_long_2pct_usd_median |
| S30 | long | 2 percent | share of OI | market | median over the coins | m1_mkt_long_2pct_share_median |
| S31 | long | 3 percent | dollars | market | sum over the coins | m1_mkt_long_3pct_usd_sum |
| S32 | long | 3 percent | dollars | market | median over the coins | m1_mkt_long_3pct_usd_median |
| S33 | long | 3 percent | share of OI | market | median over the coins | m1_mkt_long_3pct_share_median |
| S34 | long | 5 percent | dollars | market | sum over the coins | m1_mkt_long_5pct_usd_sum |
| S35 | long | 5 percent | dollars | market | median over the coins | m1_mkt_long_5pct_usd_median |
| S36 | long | 5 percent | share of OI | market | median over the coins | m1_mkt_long_5pct_share_median |
| S37 | short | 1 percent | dollars | market | sum over the coins | m1_mkt_short_1pct_usd_sum |
| S38 | short | 1 percent | dollars | market | median over the coins | m1_mkt_short_1pct_usd_median |
| S39 | short | 1 percent | share of OI | market | median over the coins | m1_mkt_short_1pct_share_median |
| S40 | short | 2 percent | dollars | market | sum over the coins | m1_mkt_short_2pct_usd_sum |
| S41 | short | 2 percent | dollars | market | median over the coins | m1_mkt_short_2pct_usd_median |
| S42 | short | 2 percent | share of OI | market | median over the coins | m1_mkt_short_2pct_share_median |
| S43 | short | 3 percent | dollars | market | sum over the coins | m1_mkt_short_3pct_usd_sum |
| S44 | short | 3 percent | dollars | market | median over the coins | m1_mkt_short_3pct_usd_median |
| S45 | short | 3 percent | share of OI | market | median over the coins | m1_mkt_short_3pct_share_median |
| S46 | short | 5 percent | dollars | market | sum over the coins | m1_mkt_short_5pct_usd_sum |
| S47 | short | 5 percent | dollars | market | median over the coins | m1_mkt_short_5pct_usd_median |
| S48 | short | 5 percent | share of OI | market | median over the coins | m1_mkt_short_5pct_share_median |
| S49 | both |  | share of OI | market | median over the coins | m1_mkt_placed_share_median |

The coin.m1_* metrics are the same values read at a fire (the last full minute end): each goes with its twin in one setting (17 metrics). Every market metric of the brief is one setting (S25 to S49: each side, distance and aggregate, as the record's market store has them). 66 metrics in all: 16 + 16 twins + 2 (placed) + 7 diagnostics + 25 market.

**The scale and the limits:** filled by the test run (T6).

## 2. Inputs and outputs

**Inputs**, for a day D (the chain reads the days D - 14 to D, OPEN O6):

| Input | From | Days read |
|---|---|---|
| open interest at each minute end | E2's S02 rows (value, reason, known_at, flags), passed as arguments, else E2.day() | D - 14 to D |
| trades of the USDT perpetual: timestamp, local_timestamp, price | trades_<SYM>_<day>.csv.gz through code/prod_reader_trades_v1.py | D - 15 to D (a carried price reads the day before) |
| liquidations of the USDT perpetual: timestamp, local_timestamp, side, price, amount | liquidations_<SYM>_<day>.csv.gz through code/prod_reader_liquidations_v7.py | D - 14 to D |
| roster | knowledge/roster/ROSTER_<monday>.csv | the week of D (the market); each coin's chain runs whatever its week |

Store: Expansion disk, volat_archive/pulled_20260910_eramap/tardis/binance-futures.

**Outputs**, per setting: for each coin (S01 to S24) or the market (S25 to S49), a value at each of the 1,440 minute ends of D (00:00 to 23:59), and at any moment the caller names (the last full minute end). Dollars are whole, rounded once, half up; a share is rounded once, half away from zero, to 4 decimals; units to 6 decimals; counts are whole. Or empty with its reason. With every value the 8 stamps (A1's table) and the flags; here known_at is the latest arrival among the minute's inputs (the open interest's row, the trades and prints of the minute, the carried price's trade), max_staleness is E2's 61.0 s, stale is true when the value is empty because the open interest is STALE_VALUE.
- Beside, switched off: the coins counted (<market setting>.coverage). No fire-second variant: the ladder has a state only at minute ends (OPEN O8).
- Empty reasons: NO_ROSTER, NO_FILE, BAD_INPUT, NO_VALUE, STALE_VALUE, NO_PRICE, ZERO_BASE, ALL_COINS_EMPTY.
- Flags: DUPLICATE_ROW, BAD_INPUT.

NO_FILE, BAD_INPUT, NO_VALUE, STALE_VALUE and ZERO_BASE pass through from E2's S02 (ZERO_BASE here: the open interest is 0, a share has no base); NO_ROSTER and ALL_COINS_EMPTY are A1's. New: NO_PRICE (no trade of the coin received by the minute end in the days read: no price to place at).

## 3. Where the information comes from, and how it is processed

**Source.** E2's S02: the coin's Binance open interest at the minute end, in contracts (coins), with its reasons (CARD_E2_V1 rules 1 to 6). The trades (SOURCE_SPEC_trades_V1): one trade a row, timestamp the trade time, local_timestamp the arrival, price the trade's. The liquidations (A1's source): side sell = a long liquidated, buy = a short; price q, amount a (coins); at most one per symbol per second.

**Processing.** Each line is a requirement; its ruling is in brackets. P is a minute end, its minute the 60 s (P - 60 s, P].
1. The minute's trades: the coin's good trade rows stamped in (P - 60 s, P] and received by P (A1 rule 1). p = the price of the last of them (the latest stamp, then the last in the file), lo and hi their lowest and highest prices. No such trade: p = the price of the last good trade received by P (the latest stamp at or before P, in the files of the day of P and the day before), lo = hi = p (the record's NO-TRADE). No trade at all: the minute does not step, every coin value empty NO_PRICE.
2. The minute's prints: the coin's good USDT liquidation rows stamped in (P - 60 s, P] and received by P (A1 rules 1, 3), in the order of their stamps, then the file. A bad row there (A1 rule 4) makes every coin value at P empty BAD_INPUT; the step runs on the good rows.
3. The open interest OI = E2's S02 at P. Empty: the minute does not step and every coin value at P is empty with E2's reason (stale when STALE_VALUE); the state carries to the next minute.
4. The price grid: bin(x) = floor(ln x / ln 1.0005), price(b) = 1.0005^b (GRID 5 bp, OPEN O4), in IEEE double precision; a bin's price is its lower edge. Units are doubles; every sum over bins runs in increasing bin order.
5. The state per coin and side: a ladder (bin -> units) and an unplaced count. Cold start: at the first step of the chain each side holds OI unplaced and an empty ladder (nothing placed at a price nobody saw) (the record).
6. Prints, each in order: a long print (q, a) takes a units from the LONG ladder, from the bins with units whose price is within TOL = 1 percent of q (|price(b) / q - 1| <= 0.01, OPEN O5), nearest to q first (a tie: the lower bin first); what they cannot give comes from the unplaced count; what remains is nothing. The print is MATCHED when at least one bin within TOL held units; LEVEL_REACHED when the LONG ladder as of the previous minute end held units at a bin whose price is q or more. A short print mirrors it on the SHORT ladder (LEVEL_REACHED: a bin whose price is q or less).
7. Crossing: every LONG bin whose price is lo or more is liquidated by the price (its units leave: crossed_long_units); every SHORT bin whose price is hi or less likewise (crossed_short_units).
8. Reconcile each side to OI: total = its ladder's units + its unplaced. Under OI: d = OI - total is opened in this minute at p: d x 0.25 to the bin of each band's level, L = 10, 20, 50, 100 (OPEN O1, O2): LONG p x (1 - 1/L), SHORT p x (1 + 1/L) (maintenance margin 0, OPEN O3); added_units = the d of both sides. Over OI: every bin and the unplaced count times OI / total (closes come from every cohort alike).
9. Prune: a bin under 10^-12 x OI units is dropped (the record).
10. Read at P: for x = 1, 2, 3, 5 percent, long_x = the units of the LONG bins b with bin(p x (1 - x/100)) <= b < bin(p); short_x = the units of the SHORT bins b with bin(p) < b <= bin(p x (1 + x/100)) (the window edge's own bin counts, the price's own bin never does: a level placed at exactly p x (1 - 1/L) reads in the window of its own percent). Dollars = units x p; share = units / OI. Placed share = 1 - (unplaced long + unplaced short) / (2 x OI). OI = 0: shares and the placed share empty ZERO_BASE.
11. Diagnostics at P: prints_long_n, prints_short_n, prints_matched_n, prints_level_reached_n (rule 6), crossed_long_units, crossed_short_units (rule 7), added_units (rule 8).
12. Market (S25 to S49): over the coins of D's roster with a value at P: the sum of their dollars, the median of their dollars, the median of their shares (the middle one, for an even count the mean of the two middle ones), each from the unrounded values and rounded once (A1 rule 2); coverage beside. No coin counted: their common reason, else ALL_COINS_EMPTY (A1 rule 8); stale when every reason is STALE_VALUE.
13. Flags: DUPLICATE_ROW:<coin> when E2's S02 at P carries it or a print of the minute is a repeated row (A1 R3); on the market, the flags of the coins counted, and BAD_INPUT:<coin> for a coin left out by BAD_INPUT while others count. An empty value carries no flag (A1 rule 10).
14. The chain: each coin's state carries minute to minute and across midnight from its cold start at 00:00 of D - 14 (OPEN O6); day(D, ..., e2=None, state=None) takes E2's rows and the state at the end of D - 1 as arguments when the day builder has them (the step 2 skill), else computes them.
15. At a fire: every setting gives the last full minute end (the record: "a fire at minute m0 reads the row of m0 - 1").
16. The coins are those of the roster, by their Binance symbols (1000PEPE stays 1000PEPE); without a roster file every value is empty NO_ROSTER (A1 rules 8 and 14).
17. Every file is checked against its expected sha16; a changed file stops the run (REFUSED), and nothing is written (A1 rule 15).

**Open choices (OPEN: the recommended one first, applied; the record's dials, none measured).**
- O1 The leverage bands. (a) APPLIED: 10, 20, 50 and 100 (the record's draft, "OWNER'S WORD PENDING"). (b) the Binance leverage tiers of each coin, when the owner has a source.
- O2 The share of new open interest per band. (a) APPLIED: 0.25 each (the record: "nothing in the data tells the split"). (b) the tiers' shares.
- O3 The maintenance margin that moves a level toward the price. (a) APPLIED: 0 (the record's default, OFF). (b) 0.004 (Binance tier 1 BTC), a rate per tier per coin not in the data.
- O4 The price grid. (a) APPLIED: 5 bp (1.0005), finer than the 1 percent window by 20. (b) 1 bp.
- O5 A print's match distance. (a) APPLIED: 1 percent. (b) 0.5 percent.
- O6 The warm-up. (a) APPLIED: the chain starts cold at 00:00 of D - 14 (the record's production: "14 days leave a quarter of OI unplaced"). (b) 34 days (the record's proposal), or the chain carried day to day from its first day by the day builder (rule 14).
- O7 A minute with no trade. (a) APPLIED: the last price carried, lo = hi = p (the record's NO-TRADE). (b) empty TRADES_HOLE as A1 (the ladder would not step).
- O8 The read at a fire. (a) APPLIED: the last full minute end (the ladder steps once a minute). (b) a partial step to the fire second.
- O9 The prints. (a) APPLIED: the USDT contract's liquidations (the ladder is the USDT perpetual's open interest). (b) USDT and USDC, as A1.
- O10 added_units. (a) APPLIED: the units added on both sides. (b) the long side's alone.

## 4. Edge cases

Each case is a small planted input and its exact answer (the plant grammar: code/plant_E_v3.py's docstring; the data: registers/EDGES_A6_V1.tsv). Roster BTC and ETH unless said otherwise; times are seconds before (-) or after the minute end m (12:00 of 21 Aug 2026 unless said); a coin-scope answer is BTC's. The background: E2's Binance open interest 1,000 at every minute end of D-1 (from 00:01) and D, nothing before (no ticker file before D-1: E2's NO_FILE); a trade at 100 every second of D-2, D-1 and D (received 0.05 s later, so the last trade by m is stamped -1 s); no liquidation. So the chain starts cold at 00:01 of D-1 with 1,000 units unplaced on each side, nothing is placed, and every window is 0. The bins of the levels placed at 100: LONG 99 (bin 9192, price 98.973), 98 (9172, 97.989), 95 (9110), 90 (9001); SHORT 101 (9232, 100.972), 102 (9252, 101.987), 105 (9310), 110 (9403); the price's own bin 9212. "+100 at -30 s" is the open interest 1,100 from -30 s: 25 units placed at each level at m, on each side.

**Shared with every producer built on another (N cases) and A1's stream cases (by A1's ids):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | BTC's Binance ticker file of D changed | every setting refused, nothing written |
| E2 | arrival | open interest 1,100 stamped -1 s, received 5 s after m | S01 0; S24 0 (E2's S02 is 1,000 at m) |
| E3 | arrival | the same received exactly at m | S01 2,500; S24 200 |
| E7 | midnight | m 00:00; +100 at -30 s (23:59:30 of D-1) | S01 2,500 (the minute's trades of D-1, p 100) |
| E28 | quiet | no planted row | every coin setting 0 (S17 0); every market setting 0, coverage 2 |
| E30 | no roster | no roster file | every setting empty NO_ROSTER |
| E36 | midnight file | m 00:00; BTC's Binance ticker file of D-1 missing | S01 empty NO_FILE (E2's reason) |
| E49 | late rows | open interest 1,100 stamped and received at +10 s | S01 0 at m |
| E50 | a full day | a whole day | 1,440 rows per coin (S01, S24) and for the market (S25, S49) |
| N1 | the input empty | no BTC ticker row after -62 s | S01 empty STALE_VALUE, stale (E2's reason); S25 0, coverage 1 |
| N2 | the input 0 | BTC's open interest 0 from the start of D-1 | S01 0; S02 and S17 empty ZERO_BASE |
| N4 | a state crossing 00:00 | m 00:01; +100 at -90 s (23:59:30 of D-1) | S01 2,500 (placed at 00:00, carried) |
| N5 | the read at a fire | +100 at +20 s; a fire at +30 s | S01 0 and S24 0 (the last full minute end) |
| N6 | too little history | BTC no trade from 00:00 of D-2 | S01 empty NO_PRICE, not stale; S25 0, coverage 1 |
| N8 | an input after e | the case of N5 | the value at m unchanged |

N3 (a floor) does not apply: A6 uses no floor. N7 (a market input with coins unseen) is N1 and N6 (coverage 1).

**A6's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E60 | placement | +100 at -30 s | S01 2,500, S02 0.0227 (25 of 1,100), S03 5,000, S04 0.0455, S05 5,000, S06 0.0455, S07 7,500 (the 10x level outside 5 percent), S08 0.0682; S09 to S16 the same on the short side; S17 0.0909; S24 200; S25 2,500, S26 1,250, S27 0.0114, S49 0.0455 (ETH 0) |
| E61 | pro rata | 1,100 from -90 s (placed at m - 60 s), 990 from -30 s | S01 2,250 (22.5 units, times 0.9), S02 0.0227; S17 0.0909; S24 0 |
| E62 | crossed by the price | 1,100 from -90 s; one trade at 98.9 at -30 s | S22 25 (the 99 level, price 98.973, at or above lo 98.9); S01 625 (the 25 re-opened at p 100: 6.25 a level); S03 3,750; S07 6,875; S09 2,500 (hi 100 crosses no short level); S24 25 |
| E63 | touched, not crossed | the same trade at 99 | S22 0; S01 2,500 (98.973 is under lo 99) |
| E64 | a long print matched | 1,100 from -90 s; a long print of 10 at 99 at -30 s; 1,090 from -20 s | S18 1; S20 1 (bin 9192 within 1 percent); S21 0 (98.973 under 99); S01 1,500, S02 0.0138; S09 2,477 (24.77 units: the short side times 1,090 / 1,100), S10 0.0227; S17 0.0867 |
| E65 | a print with no level near | 1,100 from -90 s; a long print of 10 at 93 at -30 s | S20 0 (95 is 2.15 percent away); S21 1 (the 95, 98 and 99 levels at or above 93); S01 2,750 (the 10 taken from the unplaced, re-opened: 2.5 a level); S17 0.0955; S24 10 |
| E66 | nearest first | 1,100 from -90 s; a long print of 30 at 98.5 at -30 s; 1,070 from -20 s | S01 0 (bin 9192 emptied first); S03 2,000 (20 left at 98); S07 4,500; S20 1; S21 1 |
| E67 | a short print | 1,100 from -90 s; a short print of 10 at 101 at -30 s; 1,090 from -20 s | S19 1; S20 1; S21 1 (100.972 at or under 101); S09 1,500 |
| E68 | no trade in the minute | +100 at -30 s; BTC's trades stop at -61 s | S01 2,500 (p 100 carried, lo = hi) |
| E69 | every coin out, one reason | no ticker row of BTC or ETH after -62 s | S25 and S49 empty STALE_VALUE, stale |
| E70 | every coin out, two reasons | BTC no ticker row after -62 s; ETH no trade from 00:00 of D-2 | S25 empty ALL_COINS_EMPTY, not stale |
| E71 | the state through an empty minute | 1,100 from -150 s (placed at m - 120 s); no BTC ticker row received between -125 and -20 s | S01 2,500 (m - 60 s did not step) |
| E72 | a bad print | a print of unknown side at -30 s | S01 empty BAD_INPUT, no flag, not stale; S25 0, flagged BAD_INPUT:BTC, coverage 1 |
| E73 | a print received after m | a long print at 99 at -30 s, received at +5 s | S18 0 |
| E74 | rounding | 1,000.5 from -30 s | S01 13 (0.125 units x 100 = 12.5, half up); S02 0.0001; S24 1 |
| E75 | the price's own bin | 1,100 from -90 s; every trade from -60 s at 99 | S01 2,475 (the 98 level in [9172, 9192): 25 x 99); S03 2,475; S07 4,950; S09 0; S11 2,475 (the 101 level in (9192, 9232]); S13 2,475; S15 4,950 |
| E76 | a repeated ticker row | BTC's last ticker row by m written twice | S01 0 and S25 0, flagged DUPLICATE_ROW:BTC (E2's flag) |
| E77 | a bad print on the only coin | roster BTC; a print of unknown side at -30 s | S01 and S25 empty BAD_INPUT, no flag |
| E78 | a repeated row on a coin left out | BTC's last ticker row repeated; BTC no trade from 00:00 of D-2 | S25 0 (ETH), no flag, coverage 1 |
| E79 | a repeated row beside an empty market | the same, roster BTC | S25 empty NO_PRICE, no flag |
| E80 | no value yet | m 00:00; BTC's Binance ticker file of D-1 has only its header | S01 empty NO_VALUE, not stale (E2's reason); S25 0, coverage 1 |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as real files (code/plant_E_v3.py), run through code/prod_A6_v1.py: day() at m, at() at a fire (code/prove_A6_v1.py) | every setting the case is about gives its exact answer, flags, stated stamps and variants; a changed file stops the run (REFUSED) |
| T2 Two readings | each case through the independent reading (code/oracle_A6_v1.py, its own ladder on oracle_E2_v1's reading of the open interest), before building: code/edges_check_v14.py --card | it equals the hand answer; the checker's self-test holds |
| T3 Real day | 17 Sep 2026: every setting of 3 coins (BTC, PEPE as 1000PEPEUSDT, HYPE) and the market, at every minute end, the chain from 3 Sep | every value equals the independent ladder (oracle_A6) run on the same E2 rows and on the trades and liquidations read apart; every difference explained to the row |
| T4 Stamps and empties | every value of the real day | the 8 stamps filled through stamp_rows; empty never 0; known_at never after as_of |
| T5 Same bytes | day() of 17 Sep run twice | the same hash |
| T6 Levels | from T3 | the per-coin and market scale written into part 1 (not in this pass) |

Breaks (step 3): one rule of the producer changed in memory, the cases it touches run; every break must fail.

## 5b. Edition 4 (code/prod_A6_v3.py 5163a44563bc5f15; E1R for the JUDGE, 7 Oct 2026, board spR, SPEED): two rules added, no rule changed

Edition 4 = edition 3 (every line above unchanged, its line numbers too) with two rules on WHERE the inputs come from and HOW LONG a worker
keeps them; the rows are the same rows.
- Rule 18 (prod_A6_v2.py's, DB2 5 Oct 2026, its text unchanged): E2's S02 rows of D-14 to D come from E2's built parts when given
  (run_day(D, packs, workers, e2_0 .. e2_14), e2_k = the part of D-k): 18a a part is used only when its banner names producer E2 and
  prod_E2_v1.py and the day, and the sha256 of its whole text equals the text_sha16 of the manifest part beside it, else PartError
  (refused); 18b S02's rows restored exactly (value Decimal, as_of and known_at int, stale True for '1', the empty reason or None, the
  flags string); 18c a day with no part is computed as edition 3 did; the manifest names the parts read.
- Rule 19: in coin_job, after each day dd of a coin's chain, the readers' cached packs of the days before dd are dropped (day dd reads the
  packs of dd-1 and dd only): one worker holds two days of packs, not sixteen.
The T5 digest of the build: code/digest_A6_v1.py e0ac3d0dffa1938d (code/prove_A6_v3.py's canon() and digest(), copied, no producer
imported).

| Test | What runs | Result |
|---|---|---|
| T1 Edge cases | edition 3's (the rules of edition 3 are lines of edition 4 unchanged; rules 18 and 19 change no value) | edition 3's PASS stands |
| T2 Two readings | edition 3's (the same) | edition 3's PASS stands |
| T3 Real days | every row of 20 Jul (final r7) and 19 Jul (final r6) of edition 4's run_day, as day_build's member_parts runs it (the pool's VOLAT_FOR, 37 coins, packs_l0b_fill), against the built day file of edition 3 (job 9005; work_E1R/spA6/t3/t3_t5c.py 785171f3c69f6551) | 20 Jul 1,350,720 rows, body d49e354926b5618b = the built; 19 Jul 1,350,720 rows, body bc78a01e872dcc5e = the built; 20 Jul with 4 workers the same body |
| T4 Stamps and empties | the rows are edition 3's rows (T3), so their stamps are edition 3's | edition 3's PASS stands |
| T5 Same bytes | the day file of edition 4 against edition 3's built file, every line after the banner (job 9005); one coin's chain (BTC, 21 Jul) of edition 3 and of rule 19 in two processes, minute by minute and its sources (job 8968) | 20 and 19 Jul: SAME; BTC: 1,440 minutes EQUAL, 48 sources EQUAL |
| Speed | 20 Jul r7, 8 workers, the group's peak sampled each 0.5 s (job 9005); 21 Jul r7 pool 8834 for edition 3 | wall 49.4 s (was 90.8), cpu 243.6 s (was 352.0), peak 16,574 MB (was 22,785); E2's 15 days read in 2.2 s (was computed); with 4 workers: wall 75.3 s, cpu 240.5 s, peak 12,878 MB; BTC's chain alone: 4,769 MB (edition 3) to 2,520 MB |

INSTALL PASS A6 prod_A6_v3.py 5163a44563bc5f15 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 8968,9005
