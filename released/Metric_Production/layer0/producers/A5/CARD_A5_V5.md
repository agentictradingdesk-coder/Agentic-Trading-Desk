# A5 liq_vs_flow: the card (edition 3)

**Edition 5 (A1E for the JUDGE, 6 Oct 2026, board gE; FOR ALL 21:41:50Z, FOR A1E 21:42:06Z and 21:52:59Z: an import-only edition)** = CARD_A5_V4.md (59a87bde6debb3c7) with this one line: A1 is loaded through the one loader, code/edition_loader_v1.py 175ef84d1e97c41a (A1 = EL.load('A1'): the newest row of A1 in registers/PRODUCER_EDITIONS.tsv), never by a fixed file name; producer code/prod_A5_v3.py 703f6b4de58e3994 (= code/prod_A5_v2.py 84ebe850e59570b1 with only that import); day driver work_A1E/build/drive_l0b_A5v3_day.py 55a90d700c2bfb27 (with code/prove_A5_v2.py 0e7807f3e0531bbd: prove_A5_v1 with only its A1 import in real() through the loader). Every rule, value, setting, name and case unchanged (registers/EDGES_A5_V2.tsv cb2c66a9b086b37f).

**Edition 4 (A1E for the JUDGE, 6 Oct 2026, board PLAN_v54 item 2f)** = CARD_A5_V3.md (af889d560a93c3fb) with this one line: A1 is computed through A1's edition in force, code/prod_A1_v2.py c9f813ba60f4ac20 (CARD_A1_V4.md rule 16: every A1 value at a moment when the whole market's liquidation stream has been silent over T = 960 s is stale), so the A1 rows A5 computes inside itself carry A1's own file's stale stamp (registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5); producer code/prod_A5_v2.py 84ebe850e59570b1; every rule, setting, case and answer unchanged.

Edition 3 = edition 2 (CARD_A5_V2.md, sha16 006c091afe3e466e) with one case added to part 4, E47 (a repeated trade beside an empty value: no flag; rule 13), which edges_check_v14.py EG7 found missing (the flag DUPLICATE_TRADE never seen empty); registers/EDGES_A5_V2.tsv holds it. No rule, setting or other case changed; part 5 holds the results of edition 2 (46 cases).

Edition 2 = edition 1 (CARD_A5_V1.md) with the test results written into part 5; no rule, case or setting changed.

Producer A5: 14 metrics in 10 settings. Built on A1 (liq_dollars, CARD_A1_V3.md) and the trades stream (Binance USDT-margined futures, through Tardis). Status: defined, built and tested in one run (the JUDGE, 4 Oct 2026). Every number here is a window, a count or a rule the brief, A1's card or the stream doc gives; no level is measured in step 1.

## 1. Purpose and meaning

**What it is.** In the 60 s ending at a moment e, A1's liquidation dollars set against the taker flow of the trades stream, for one coin or for the whole market (the coins A1 counts). Two kinds of number:
- the forced share: the dollars of longs forced out over the dollars of all taker selling (long), or the dollars of shorts forced out over all taker buying (short) (M9);
- the two sides of the liquidations against each other: shorts over longs, and shorts over both (M10).

**What it is used for.** Was a move forced. A long share near 0: the selling was real, nobody was carried out. Near 1: the selling was liquidations. Shorts over longs near 0: a one-sided long flush; near 1: both sides carried out; well over 1: the shorts are the ones flushed. These readings are the record's hypotheses for the test bed, not findings.

**How to read it.**
- 0 = A1 saw the coin and no dollars of that side were forced out (or A1's value rounds to 0 dollars), while the taker side traded. Empty = no reading; the reason says why. Never read empty as 0.
- A share can pass 1: the numerator counts the USDT and USDC liquidations (A1 S08, S09), the denominator the USDT taker trades only, and a liquidation may not print as a USDT trade of the same 60 s. It is written as it is, never clipped (the record's OVER_ONE dial).
- The market share (S03, S04) is the share of the sums, mostly BTC and ETH; the median (S05, S06) is the middle coin, mostly 0 (a coin rarely has a liquidation in a given minute).
- Shorts over longs is empty whenever the long side is 0; shorts over both (S09, S10) has a value whenever either side has one.
- At a fire, a setting shows the last full minute (up to 60 s old); the 60 s ending at the fire is beside, switched off.
- It is thin where A1 is thin (a floor: Binance sends at most one liquidation per symbol per second, A1 part 1).

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)





**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.** Every setting is the 60 s window ending at each minute end m (rows stamped after m - 60 s and up to m, received by m: A1 rule 1).

| Setting | Side | Scope | Measure | Aggregate | Metrics |
|---|---|---|---|---|---|
| S01 | long | coin | forced share | the coin | m9_long_liq_share, coin.m9_long_liq_share |
| S02 | short | coin | forced share | the coin | m9_short_liq_share, coin.m9_short_liq_share |
| S03 | long | market | forced share | share of the sums | m9_mkt_long_liq_share |
| S04 | short | market | forced share | share of the sums | m9_mkt_short_liq_share |
| S05 | long | market | forced share | median of the coins | m9_mkt_long_liq_share_median |
| S06 | short | market | forced share | median of the coins | m9_mkt_short_liq_share_median |
| S07 | both | market | short over long | the sums | m10_short_over_long |
| S08 | both | coin | short over long | the coin | m10_coin_short_over_long, coin.m10_coin_short_over_long |
| S09 | both | market | two-sided share | the sums | m10_two_sided_share |
| S10 | both | coin | two-sided share | the coin | m10_coin_two_sided_share, coin.m10_coin_two_sided_share |

The coin.* names are the same minute value read at a fire (the last full minute). m10_two_sided_share was the record's variant beside m10_short_over_long, switched off; here it is a setting of its own (S09, S10), since it is a metric of the brief.

**The scale and the limits.** Filled by the test run (T6).

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | From | Days read |
|---|---|---|
| A1 S08, S09: a coin's long and short dollars, 60 s, minute end, USDT+USDC | prod_A1_v1.day(D) at each minute end; prod_A1_v1.at(e, coin) at a fire (S08, S09 and their .fire_second_off) | as A1: D, D-1 and D-2 |
| A1 S12, S13: the market's long and short dollars (the sum of the coins A1 counts) | the same calls | as A1 |
| taker trades, USDT contract | trades_<COIN>USDT_<day>.csv.gz through prod_reader_trades_v1.py | D; D-1 when the window crosses 00:00 |
| roster | knowledge/roster/ROSTER_<monday>.csv, through A1 | the week of D |
| the moment e | given by the caller (a fire second) | |

B1 (taker_flow) has no card yet: A5 reads the taker dollars itself, through the trades reader, the rows B1 will read. A5 never reads the old record or old code.

**Outputs**, per setting:
- For each coin (S01, S02, S08, S10) or the market (S03 to S07, S09): a value at each of the 1,440 minute ends of D (00:00 to 23:59), and at any moment the caller names. A value is a share or a ratio, an exact decimal rounded once to 6 significant digits, or empty with its reason.
- With every value, the 8 stamps and the flags (A1's table):

| Stamp | Content |
|---|---|
| producer | A5, A1's producer files, the trades reader and the stamper, each with sha16 |
| source | every file read (A1's and the trades files), each with sha16 |
| as_of | e |
| known_at | the latest of A1's known_at of the values read and the latest arrival of the taker rows counted; A1 gives e when it counted no row; an empty value: e |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 60 s (A1's) |
| stale | true when the value is empty because the feed went quiet or thin (TRADES_HOLE, THIN_FEED, or ALL_COINS_EMPTY of those alone) |
| empty_reason | none, or the reason |

- Beside, switched off: '<setting>.fire_second_off' at a fire (every setting, the 60 s ending at the fire); 'S05.coverage' and 'S06.coverage', the number of coins in the median.
- Empty reasons: NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT, ALL_COINS_EMPTY, NO_TAKER_SELL, NO_TAKER_BUY, NO_LONG_LIQ, NO_LIQ
- Flags: USDC_MISSING, DUPLICATE_ROW, NO_RATE_BASE, BAD_INPUT, DUPLICATE_TRADE

A1's reasons and flags pass through as A1 gives them. A5's own: NO_FILE and BAD_INPUT also for the trades file and rows (A1's names, a second stream); NO_TAKER_SELL, NO_TAKER_BUY (the record's M9: NO-TAKER-SELL, mirrored); NO_LONG_LIQ (the record's M10: NO-LONG-LIQ); NO_LIQ (neither side, for the two-sided share); the flag DUPLICATE_TRADE (a repeated trade row, which A1 has no name for).

## 3. Where the information comes from, and how it is processed

**Source.** A1's values (CARD_A1_V3.md: the liquidation stream through prod_reader_liquidations_v6.py) and the Tardis trades files of Binance USDT-margined futures, read only through prod_reader_trades_v1.py. The fields, word for word (SOURCE_SPEC_trades_V1.md, Q-T3 the Tardis data types, Q-N2 and Q-N3 Tardis's normalizer):
- timestamp: "timestamp provided by exchange in microseconds since epoch - if exchange does not provide one local_timestamp value is used as a fallback" (Q-T3); Binance's trade time: "timestamp: fromMicroSecondsToDate(binanceTrade.T)," (Q-N2).
- local_timestamp: "message arrival timestamp in microseconds since epoch" (Q-T3).
- id: "trade id as provided by exchange, empty if exchange does not provide one" (Q-T3); "id: String(binanceTrade.t)," (Q-N2).
- side: "liquidity taker side (aggressor), possible values: buy - liquidity taker was buying, sell - liquidity taker was selling, unknown - exchange did not provide that information" (Q-T3); "side: binanceTrade.m ? 'sell' : 'buy'," (Q-N2).
- price: "trade price as provided by exchange" (Q-T3); "price: Number(binanceTrade.p)," (Q-N2).
- amount: "trade amount as provided by exchange" (Q-T3); "amount: Number(binanceTrade.q)," (Q-N2).
- A row is one trade of Binance's trade channel: "return message.stream.endsWith('@trade')" (Q-N2). Off-book trades are not rows: "const isOffBookTrade = binanceTrade.X === 'INSURANCE_FUND' || binanceTrade.X === 'ADL' || binanceTrade.X === 'NA'" (Q-N3; that our files come from this mapping is assumed, not proven).
- On the 6 days the spec measured, no bad row and no repeated id (its F2); the reader still marks both.

**Processing.** Each line is a requirement; its ruling is in brackets.
1. Inputs from A1: at each minute end m, the rows of prod_A1_v1.day(D) for S08 and S09 (each roster coin) and S12 and S13 (the market); at a fire e, the rows of prod_A1_v1.at(e, coin) for every roster coin. A value is A1's as A1 gives it: whole dollars, or empty with A1's reason, with A1's stale, known_at and flags [built on A1; A1 rules 1 to 15].
2. A coin's taker dollars at e: the sum of price x amount of its USDT trade rows stamped after e - 60 s and up to e (exchange time) and received by e (local_timestamp at or before e); side sell (the taker sold) for the long settings, buy (the taker bought) for the short ones [A1 rule 1 and R1 on the trades stream; the record's M9: side sell on both streams, mirrored].
3. A row's dollars are exact: the reader's integer units, 10^-(pp+qp) dollars, pp and qp the most decimals in the file; a window crossing 00:00 adds the rows of the D-1 file and the D file, each converted by its own units [A1 rule 13; the reader].
4. The trades file of every day the window touches must be there: D-1 and D when e - 60 s is before 00:00 of D, else D. A missing one leaves the coin's taker dollars unknown: NO_FILE [A1 rule 5, for the liquidation file, carried to the trades file].
5. A bad trade row (side not buy or sell; price or amount missing, not a number, 0 or below; a stamp missing: the reader's mark) stamped in the window and received by e leaves the coin's taker dollars unknown on both sides: BAD_INPUT [OPEN O5].
6. A repeated trade row (an id seen before in the day's file: the reader's mark) is not counted; when it is stamped in the window, received by e and of the setting's side, the value is flagged DUPLICATE_TRADE:<coin> [OPEN O3].
7. A share or a ratio is computed exact and rounded once, half up, to 6 significant digits, written without trailing zeros (0.25, 1, 0.0000000333333) [OPEN O1; R2: round once, half up].
8. S01 (S02) of a coin = its A1 S08 (S09) over its taker sell (buy) dollars. Empty, the first that applies: A1's reason; NO_FILE (rule 4); BAD_INPUT (rule 5); NO_TAKER_SELL (NO_TAKER_BUY) when the taker dollars are 0 [the record's M9]. Else the share, never clipped: it can pass 1.
9. S03 (S04) = A1's S12 (S13) over the sum of the taker sell (buy) dollars of the coins A1 counts at e (the roster coins whose S08 has a value). Empty, the first that applies: A1's market reason (NO_ROSTER, the coins' common reason, ALL_COINS_EMPTY); NO_FILE, then BAD_INPUT, when a coin A1 counts has it by rule 4 or 5 [OPEN O2]; NO_TAKER_SELL (NO_TAKER_BUY) when the sum is 0.
10. S05 (S06) = the median of the exact S01 (S02) shares of the roster coins that have one (an odd count: the middle one; an even count: the mean of the two middle ones), rounded once (rule 7). When no coin has one: their common reason, else ALL_COINS_EMPTY; NO_ROSTER without a roster [A1 rule 8, for the coins of the median]. Beside: the number of coins in the median.
11. S07 = A1's S13 over A1's S12; S08 = the coin's A1 S09 over its A1 S08. Empty: A1's reason (the two sides of a coin or of the market always share it: A1 rules 4, 5 and 8); NO_LONG_LIQ when the long dollars are 0, shorts forced out or not [the record's M10; OPEN O4].
12. S09 = A1's S13 over S12 plus S13; S10 the same for the coin. Empty: A1's reason; NO_LIQ when both are 0.
13. Flags: A1's flags of the values read pass through (S01: S08's; S02: S09's; S03: S12's; S04: S13's; S07, S09: S12's and S13's; S08, S10: the coin's S08's and S09's); DUPLICATE_TRADE names a coin counted in the value; S05 (S06) carries the flags of the coins in the median and BAD_INPUT:<coin> for each roster coin out with BAD_INPUT (A1's or rule 5's). An empty value carries no flag [A1 rule 10, O8].
14. known_at: the latest of A1's known_at of the values read and the latest arrival of the taker rows counted (S05, S06: of the coins in the median); an empty value: e. stale: true when the value is empty and every reason behind it is TRADES_HOLE or THIN_FEED (A1's stale passes through); A5's own reasons are not stale.
15. At a fire: every setting gives the last full minute (A1 rule 12); beside, switched off, '<setting>.fire_second_off': the same rules on A1's 60 s ending at the fire (A1's .fire_second_off rows) and the taker rows of the 60 s ending at the fire.
16. Every file is checked against its expected sha16 (the trades reader and A1's readers: A1 rule 15): a changed file stops the run, and nothing is written.
17. No clock, no randomness, no file written: the same inputs give the same rows.

**Open choices** (no record decides them; recommended first, A applied in edition 1, for the owner to rule):
- O1 rounding a share or a ratio. A: once, half up, to 6 significant digits: a share of a non-zero numerator never reads 0, so 0 keeps its meaning (no forced dollars), and the precision is the same at every size. B: to 6 decimal places: a market share under 0.0000005 reads 0 while liquidations happened.
- O2 the market share of sums when a coin A1 counts has no taker dollars (rule 4 or 5). A: empty with that coin's reason: the numerator is A1's market, which counts the coin, so the denominator must count it too, and A1 publishes no market without it. B: the coin taken out of both sums, the numerator becoming the sum of the other coins' A1 values, each rounded by itself (not A1's rounding once).
- O3 a repeated trade row. A: counted once, flagged DUPLICATE_TRADE: a trade carries an id, so the repeat is the same trade printed twice (R3 counted repeated liquidation rows twice because those rows carry no id). B: counted each time, flagged, as R3.
- O4 shorts over longs when neither side has a liquidation. A: NO_LONG_LIQ, as any minute with no long liquidation: the reason names what the division lacks, the record's M10 names only NO-LONG-LIQ, and S09 tells that minute apart (NO_LIQ). B: NO_LIQ.
- O5 a bad trade row in the window. A: the coin's shares empty BAD_INPUT, both sides: R4 of 3 Oct for liquidation rows, carried to the trades stream, since the window's taker dollars are not known. B: the row skipped, the value flagged.

## 4. Edge cases

Each case is a small planted input and its exact answer (registers/EDGES_A5_V2.tsv holds them as data, in the plant grammar of oracle_A5_v1.py). Roster BTC and ETH unless the plant names one; times in seconds from the minute end m (12:00 of 21 Aug 2026 unless m: names another); a case is read at m unless it says "read at fire+<s>". The planted background: every roster coin trades a taker buy of 100 dollars at each whole second, received 50 ms later, so a 60 s window ending at a whole second holds 5,900 dollars of taker buying (59 trades: the one at the window start is out, the one at its end arrives late) and no taker selling but what a case plants. Answers name the settings: S01, S02, S08 and S10 for the coin named (else the first of the roster), the others for the market; V-FIRE is the 60 s ending at the fire, V-COV the number of coins in the median.

**Shared: the inputs of a producer built on A1.** Each case names the skill's item it serves (N1 to N8). The skill's N3 (an input just under and at a floor) has no case: A5 uses no dollar floor; its zero boundaries are the own cases E8 to E10.

| Case | Edge | Planted | Expected | Why |
|---|---|---|---|---|
| N1 | A1 empty NO_FILE (skill N1): the coin empty, the market of the others | file:BTC:T:D:none; liq:r1:ETH:T:-4:sell:100:10; trade:t1:ETH:-10:sell:100:40 | S01=EMPTY:NO_FILE; S03=0.25; S05=0.25; S07=0; S08=EMPTY:NO_FILE; S10=EMPTY:NO_FILE; stamps: S01:stale=false; S03:known_at=-4; variants: S05:V-COV=1 | A1 reason passes (rule 8); the market is ETH: 1,000 over 4,000 (rule 9) |
| N2 | A1 empty TRADES_HOLE (skill N1) | trades:BTC:stop:-61; liq:r1:BTC:T:-30:sell:100:10; liq:r2:ETH:T:-4:sell:100:5; trade:t1:ETH:-10:sell:100:10 | S01=EMPTY:TRADES_HOLE; S02=EMPTY:TRADES_HOLE; S03=0.5; S04=0; S08=EMPTY:TRADES_HOLE; stamps: S01:stale=true; S08:stale=true | BTC out, stale; ETH: 500 over 1,000; ETH short 0 over its 5,900 background buys |
| N3 | A1 empty THIN_FEED on every coin (skill N1) | trades:BTC:thin; trades:ETH:thin; liq:r1:BTC:T:-30:sell:100:10 | S01=EMPTY:THIN_FEED; S03=EMPTY:THIN_FEED; S05=EMPTY:THIN_FEED; S07=EMPTY:THIN_FEED; S09=EMPTY:THIN_FEED; stamps: S01:stale=true; S03:stale=true; S05:stale=true | the common reason of the coins (A1 rule 8, rule 10) |
| N4 | A1 empty BAD_INPUT on one coin (skill N1) | liq:r1:BTC:T:-4:unknown:100:10; liq:r2:ETH:T:-4:sell:100:10; trade:t1:ETH:-10:sell:100:20 | S01=EMPTY:BAD_INPUT; S03=0.5; S05=0.5; S07=0; S08=EMPTY:BAD_INPUT; S09=0; flags: S03=BAD_INPUT:BTC; S05=BAD_INPUT:BTC; S07=BAD_INPUT:BTC; S09=BAD_INPUT:BTC; stamps: S01:stale=false; variants: S05:V-COV=1 | A1 flags the coin it took out; the flag passes (rule 13) |
| N5 | A1 empty ALL_COINS_EMPTY (skill N1) | trades:BTC:stop:-61; trades:ETH:thin | S03=EMPTY:ALL_COINS_EMPTY; S04=EMPTY:ALL_COINS_EMPTY; S05=EMPTY:ALL_COINS_EMPTY; S06=EMPTY:ALL_COINS_EMPTY; S07=EMPTY:ALL_COINS_EMPTY; S09=EMPTY:ALL_COINS_EMPTY; stamps: S03:stale=true; S05:stale=true | two stale reasons: ALL_COINS_EMPTY, stale |
| N6 | no roster file (skill N1) | roster:none; liq:r1:BTC:T:-4:sell:100:10; trade:t1:BTC:-10:sell:100:10 | S01=EMPTY:NO_ROSTER; S03=EMPTY:NO_ROSTER; S05=EMPTY:NO_ROSTER; S07=EMPTY:NO_ROSTER; S08=EMPTY:NO_ROSTER; stamps: S03:stale=false | A1 rule 8 |
| N7 | A1 values 0 (skill N2) | trade:t1:BTC:-10:sell:100:10 | S01=0; S02=0; S03=0; S04=0; S05=0; S06=0; S07=EMPTY:NO_LONG_LIQ; S08=EMPTY:NO_LONG_LIQ; S09=EMPTY:NO_LIQ; S10=EMPTY:NO_LIQ; stamps: S01:known_at=0; S07:stale=false; variants: S05:V-COV=1; S06:V-COV=2 | 0 over a taker side that traded is 0; ETH has no taker sell (no value in S05); no liquidation: the ratios are empty (O4 A) |
| N8 | a window crossing 00:00, two files of different decimals (skill N4) | m:00:00; liq:r1:BTC:T:-30:sell:100:10; trade:t1:BTC:-20:sell:100.5:20; trade:t2:BTC:0:sell:100.25:4:0 | S01=0.414766; S02=0; S03=0.414766; S05=0.414766; stamps: S01:known_at=0; variants: S05:V-COV=1 | taker sell 2,010 (D-1 file, price to 1 decimal) + 401 (D file, 2 decimals) = 2,411; 1,000 / 2,411 = 0.4147656 (rules 3, 4) |
| N9 | the read at a fire (skill N5) | liq:r1:BTC:T:-30:sell:100:10; liq:r2:BTC:T:20:sell:100:5:21; liq:r3:BTC:T:25:buy:100:3; trade:t1:BTC:-10:sell:100:40; trade:t2:BTC:10:sell:100:10; read at fire+30 | S01=0.25; S02=0; S03=0.25; S07=0; S09=0; variants: S01:V-FIRE=0.1; S02:V-FIRE=0.0508475; S03:V-FIRE=0.1; S07:V-FIRE=0.6; S09:V-FIRE=0.375 | the last full minute: 1,000 over 4,000; the 60 s ending at the fire: 500 over 5,000, 300 over 5,900, 300 over 500, 300 over 800 (rule 15) |
| N10 | too little history: no trades file the day before (skill N6) | trades:BTC:none:D-1; liq:r1:BTC:T:-4:sell:100:10; trade:t1:BTC:-10:sell:100:20 | S01=0.5; S03=0.5; S05=0.5; S08=0; flags: S01=NO_RATE_BASE:BTC; S03=NO_RATE_BASE:BTC; S05=NO_RATE_BASE:BTC; S08=NO_RATE_BASE:BTC; variants: S05:V-COV=1 | A5 reads no history; A1 flags the missing rate base and the flag passes |
| N11 | a market input with a coin unseen (skill N7) | file:ETH:T:D:none; liq:r1:BTC:T:-4:sell:100:10; trade:t1:BTC:-10:sell:100:40; trade:t2:ETH:-10:sell:100:60 | S03=0.25; S04=0; S05=0.25; S06=0; variants: S05:V-COV=1; S06:V-COV=1 | ETH is out: its 6,000 of taker selling is not in the sum (rule 9) |
| N12 | inputs that arrive after e (skill N8) | liq:r1:BTC:T:-20:sell:100:10; liq:r2:BTC:T:-10:sell:100:5:30; trade:t1:BTC:-15:sell:100:20; trade:t2:BTC:-5:sell:100:30:2 | S01=0.5; S03=0.5; stamps: S01:known_at=-15 | a liquidation and a trade received after m change nothing at m |
| N13 | a changed liquidation file (A1 E1) | liq:r1:BTC:T:-30:sell:100:10; trade:t1:BTC:-10:sell:100:10; file:BTC:T:D:changed | S01=REFUSED; S02=REFUSED; S03=REFUSED; S04=REFUSED; S05=REFUSED; S06=REFUSED; S07=REFUSED; S08=REFUSED; S09=REFUSED; S10=REFUSED | A1 stops the run (A1 rule 15, rule 16) |

**A5's own: the boundaries of rules 2 to 17.**

| Case | Edge | Planted | Expected | Why |
|---|---|---|---|---|
| E1 | a changed trades file | liq:r1:BTC:T:-30:sell:100:10; trade:t1:BTC:-10:sell:100:10; tradefile:BTC:D:changed | S01=REFUSED; S02=REFUSED; S03=REFUSED; S04=REFUSED; S05=REFUSED; S06=REFUSED; S07=REFUSED; S08=REFUSED; S09=REFUSED; S10=REFUSED | rule 16 |
| E2 | the taker window: a trade at e - 60 s, just after, at e, and one stamped before but received inside | liq:r1:BTC:T:-4:sell:100:10; trade:t1:BTC:-60:sell:100:10; trade:t2:BTC:-59.999999:sell:100:20; trade:t3:BTC:0:sell:100:30:0; trade:t4:BTC:-65:sell:100:50:-30 | S01=0.2; S03=0.2 | counted: t2 and t3, 5,000; t1 sits at the window start, t4 is stamped before it (rule 2) |
| E3 | received by e: exactly at e counts, 1 microsecond after does not | liq:r1:BTC:T:-4:sell:100:10; trade:t1:BTC:-1:sell:100:10:0.000001; trade:t2:BTC:-2:sell:100:40:0 | S01=0.25; stamps: S01:known_at=0 | rule 2 |
| E4 | the taker side: sells for the long share, buys for the short share | liq:r1:BTC:T:-4:sell:100:10; liq:r2:BTC:T:-3:buy:59:10; trade:t1:BTC:-10:sell:100:20; trade:t2:BTC:-10:buy:100:41 | S01=0.5; S02=0.059; S08=0.59; S10=0.371069 | 1,000 / 2,000; 590 / (5,900 + 4,100); 590 / 1,000; 590 / 1,590 (rules 2, 11, 12) |
| E5 | rounding: half up at the 7th significant digit, just under the half rounds down | liq:r1:BTC:T:-4:sell:1234565:1; trade:t1:BTC:-10:sell:100000:100; liq:r2:ETH:T:-4:sell:1234565:1; trade:t2:ETH:-10:sell:100000:100; trade:t3:ETH:-9:sell:1:1 | S01=0.123457; S03=0.123456; S05=0.123456; variants: S05:V-COV=2 | BTC 0.1234565 exactly, half up; the market 2,469,130 / 20,000,001 = 0.1234564938; the median 0.1234564938 (rule 7) |
| E6 | a small share, a share over 1, a large ratio | liq:r1:BTC:T:-4:sell:1:1; trade:t1:BTC:-10:sell:300000:100; liq:r2:BTC:T:-4:buy:100:100 | S01=0.0000000333333; S02=1.69492; S08=10000; S10=0.9999 | 1 / 30,000,000; 10,000 / 5,900 (never clipped); 10,000 / 1; 10,000 / 10,001 = 0.999900 (rules 7, 8) |
| E7 | rounding carries into a new digit | liq:r1:BTC:T:-4:sell:9999995:1; trade:t1:BTC:-10:sell:100000:100 | S01=1; S03=1 | 0.9999995 rounds half up to 1.00000 (rule 7) |
| E8 | a coin seen with no taker buy: NO_TAKER_BUY | roster:BTC; trades:BTC:gap:-59.5:0; liq:r1:BTC:T:-4:sell:100:10; liq:r2:BTC:T:-4:buy:100:5; trade:t1:BTC:-10:sell:100:20 | S01=0.5; S02=EMPTY:NO_TAKER_BUY; S04=EMPTY:NO_TAKER_BUY; S06=EMPTY:NO_TAKER_BUY; stamps: S02:stale=false; S06:stale=false | the background trade at -60 s keeps BTC seen (A1 O3) but sits at the window start; the one at m arrives 50 ms late (rules 8, 9, 10) |
| E9 | no taker sell anywhere: NO_TAKER_SELL; longs only: the ratios 0 | liq:r1:BTC:T:-4:sell:100:10 | S01=EMPTY:NO_TAKER_SELL; S02=0; S03=EMPTY:NO_TAKER_SELL; S05=EMPTY:NO_TAKER_SELL; S07=0; S08=0; S09=0; S10=0; stamps: S01:stale=false; S05:stale=false | the planted background is taker buys only; A1 S12 is 1,000 but the sum of taker sells is 0 (rules 8 to 12) |
| E10 | the smallest taker sell gives a value, far over 1 | liq:r1:BTC:T:-4:sell:1:1; trade:t1:BTC:-10:sell:0.01:0.001 | S01=100000; S03=100000; S05=100000; variants: S05:V-COV=1 | 1 / 0.00001, exact (rules 3, 8) |
| E11 | a bad trade row takes its coin out of the shares, not of the ratios | liq:r1:BTC:T:-4:sell:100:10; liq:r2:ETH:T:-4:sell:100:10; trade:t1:BTC:-10:unknown:100:10; trade:t2:ETH:-10:sell:100:20 | S01=EMPTY:BAD_INPUT; S02=EMPTY:BAD_INPUT; S03=EMPTY:BAD_INPUT; S04=EMPTY:BAD_INPUT; S05=0.5; S06=0; S07=0; S08=0; flags: S05=BAD_INPUT:BTC; S06=BAD_INPUT:BTC; stamps: S01:stale=false; S03:stale=false; variants: S05:V-COV=1; S06:V-COV=1 | rule 5 (O5 A), rule 9 (O2 A), rule 13 |
| E12 | bad trade rows outside the window or received after e | liq:r1:BTC:T:-4:sell:100:10; trade:t1:BTC:-10:sell:100:20; trade:t2:BTC:-60:unknown:100:10; trade:t3:BTC:-5:sell::10:1 | S01=0.5; S03=0.5 | t2 sits at the window start, t3 (no price) arrives 1 s after m (rule 5) |
| E13 | a repeated trade row: counted once, flagged | liq:r1:BTC:T:-4:sell:100:10; trade:t1:BTC:-10:sell:100:20; trade:t1:BTC:-10:sell:100:20 | S01=0.5; S02=0; S03=0.5; S05=0.5; flags: S01=DUPLICATE_TRADE:BTC; S03=DUPLICATE_TRADE:BTC; S05=DUPLICATE_TRADE:BTC; variants: S05:V-COV=1 | rule 6 (O3 A): 1,000 / 2,000, not / 4,000; the repeat is a sell: the short share has no flag |
| E14 | a repeated trade row on a coin left out, and beside an empty value | file:BTC:T:D:none; trade:t1:BTC:-10:sell:100:20; trade:t1:BTC:-10:sell:100:20; liq:r2:ETH:T:-4:sell:100:10; trade:t2:ETH:-10:sell:100:20 | S01=EMPTY:NO_FILE; S03=0.5; S05=0.5; variants: S05:V-COV=1 | no flag names a coin not counted, an empty value has none (rule 13) |
| E15 | the median of an odd count | roster:BTC,ETH,SOL; liq:r1:BTC:T:-4:sell:100:10; liq:r2:ETH:T:-4:sell:100:10; trade:t1:BTC:-10:sell:100:20; trade:t2:ETH:-10:sell:100:40; trade:t3:SOL:-10:sell:100:10 | S03=0.285714; S05=0.25; variants: S05:V-COV=3 | shares 0.5, 0.25 and 0: the middle 0.25; the sums 2,000 / 7,000 (rules 9, 10) |
| E16 | the median of an even count, rounded once | liq:r1:BTC:T:-4:sell:100:20; trade:t1:BTC:-10:sell:100:30; trade:t2:ETH:-10:sell:100:10 | S01=0.666667; S03=0.5; S05=0.333333; variants: S05:V-COV=2 | the mean of 2/3 and 0 is 1/3: 0.333333; the mean of the rounded shares would be 0.3333335, half up 0.333334 (rules 7, 10) |
| E17 | the median with coins seen and none valued: ALL_COINS_EMPTY, not stale | trades:BTC:stop:-61; liq:r1:ETH:T:-4:sell:100:10 | S03=EMPTY:NO_TAKER_SELL; S05=EMPTY:ALL_COINS_EMPTY; S06=0; stamps: S05:stale=false; variants: S06:V-COV=1 | BTC TRADES_HOLE, ETH NO_TAKER_SELL: two reasons, one not stale (rules 10, 14) |
| E18 | only shorts liquidated | liq:r1:BTC:T:-4:buy:100:10 | S02=0.169492; S07=EMPTY:NO_LONG_LIQ; S08=EMPTY:NO_LONG_LIQ; S09=1; S10=1; stamps: S07:stale=false | 1,000 / 5,900; no long dollars: shorts over longs empty, shorts over both 1 (rules 11, 12) |
| E19 | both sides: the market sums and a coin | liq:r1:BTC:T:-4:sell:100:4; liq:r2:ETH:T:-4:buy:100:10; liq:r3:BTC:T:-3:buy:100:1 | S07=2.75; S08=0.25; S09=0.733333; S10=0.2 | 1,100 / 400; 100 / 400; 1,100 / 1,500; 100 / 500 (rules 11, 12) |
| E20 | the market numerator is A1 S12, rounded once over the coins | liq:r1:BTC:T:-4:sell:1.4:1; liq:r2:ETH:T:-4:sell:1.4:1; trade:t1:BTC:-10:sell:1:10; trade:t2:ETH:-10:sell:1:10 | S01=0.1; S03=0.15; S05=0.1; variants: S05:V-COV=2 | A1: each coin 1 (1.40), the market 3 (2.80): 3 / 20 and 1 / 10 (rules 1, 9) |
| E21 | known_at: the latest arrival of the liquidation and taker rows counted | liq:r1:BTC:T:-30:sell:100:10:-29.5; liq:r2:BTC:T:-50:buy:59:10; trade:t1:BTC:-20:sell:100:20:-19; trade:t2:BTC:-40:sell:100:10:-12.5 | S01=0.333333; S02=0.1; S03=0.333333; S07=0.59; S08=0.59; stamps: S01:known_at=-12.5,stale=false; S02:known_at=-0.95; S03:known_at=-12.5; S07:known_at=-29.5; S08:known_at=-29.5 | the background buy at -1 s arrives at -0.95 s (rule 14) |
| E22 | the only coin stopped: everything empty and stale | roster:BTC; trades:BTC:stop:-61; liq:r1:BTC:T:-4:sell:100:10 | S01=EMPTY:TRADES_HOLE; S03=EMPTY:TRADES_HOLE; S05=EMPTY:TRADES_HOLE; S07=EMPTY:TRADES_HOLE; S09=EMPTY:TRADES_HOLE; stamps: S01:stale=true; S03:stale=true; S05:stale=true; S07:stale=true | rule 14 |
| E23 | at 00:00, a coin seen but its trades file of the day before missing | m:00:00; trades:BTC:none:D-1; trade:t0:BTC:0:buy:100:1:0; liq:r1:ETH:T:-10:sell:100:5; trade:t1:ETH:-10:sell:100:10 | S01=EMPTY:NO_FILE; S02=EMPTY:NO_FILE; S03=EMPTY:NO_FILE; S05=0.5; S08=EMPTY:NO_LONG_LIQ; stamps: S01:stale=false; variants: S05:V-COV=1 | the trade at exactly 00:00 keeps BTC seen by A1; its window needs the D-1 file (rule 4, O2 A) |
| E24 | a 1000-symbol coin, and a coin off the roster | roster:1000PEPE,ETH; liq:r1:1000PEPE:T:-4:sell:0.01:100000; trade:t1:1000PEPE:-10:sell:0.01:200000; liq:r2:SOL:T:-4:sell:100:10; trade:t2:SOL:-10:sell:100:10 | S01=0.5; S03=0.5 | read by the Binance symbol; SOL ignored (A1 rule 14) |
| E25 | a full day: 1,440 rows per coin and for the market | day:full | S01=rows=1440; S03=rows=1440; S07=rows=1440; S08=rows=1440 | structure; the real day is compared at T3 |
| E26 | a fire exactly at a minute end: the two reads agree | liq:r1:BTC:T:-30:sell:100:10; trade:t1:BTC:-10:sell:100:20; read at fire+0 | S01=0.5; S03=0.5; variants: S01:V-FIRE=0.5; S03:V-FIRE=0.5 | rule 15 |
| E27 | USDC liquidations count, the taker is USDT: a share over 1 | usdc:BTC:expected; liq:r1:BTC:T:-4:sell:100:10; liq:r2:BTC:C:-6:sell:100:15; trade:t1:BTC:-10:sell:100:20 | S01=1.25; S03=1.25 | 2,500 / 2,000, never clipped (rule 8) |
| E28 | USDC missing: A1 flag passes | usdc:BTC:expected; file:BTC:C:D:none; liq:r1:BTC:T:-4:sell:100:10; trade:t1:BTC:-10:sell:100:20 | S01=0.5; S03=0.5; S05=0.5; S07=0; flags: S01=USDC_MISSING:BTC; S03=USDC_MISSING:BTC; S05=USDC_MISSING:BTC; S07=USDC_MISSING:BTC; variants: S05:V-COV=1 | rule 13 |
| E29 | a repeated liquidation row: A1 flag passes | liq:r1:BTC:T:-4:sell:100:10; liq:r2:BTC:T:-4:sell:100:10; trade:t1:BTC:-10:sell:100:40 | S01=0.5; S03=0.5; S07=0; S08=0; flags: S01=DUPLICATE_ROW:BTC; S03=DUPLICATE_ROW:BTC; S07=DUPLICATE_ROW:BTC; S08=DUPLICATE_ROW:BTC | A1 counts both (R3): 2,000 / 4,000 (rule 13) |
| E30 | flag conditions on a coin left out | usdc:BTC:expected; file:BTC:C:D:none; trades:BTC:lag:70; liq:r1:BTC:T:-4:sell:100:10; liq:r2:BTC:T:-4:sell:100:10; liq:r3:ETH:T:-4:sell:100:10; trade:t1:ETH:-10:sell:100:20 | S01=EMPTY:TRADES_HOLE; S03=0.5; S05=0.5; S07=0; variants: S05:V-COV=1 | USDC missing, no rate base, a repeated row on BTC, which is out: no flag (A1 E39, rule 13) |
| E31 | flag conditions beside an empty value | roster:BTC; usdc:BTC:expected; file:BTC:C:D:none; trades:BTC:lag:70; liq:r1:BTC:T:-4:sell:100:10; liq:r2:BTC:T:-4:sell:100:10 | S01=EMPTY:TRADES_HOLE; S03=EMPTY:TRADES_HOLE; S05=EMPTY:TRADES_HOLE; S07=EMPTY:TRADES_HOLE | A1 E40, rule 13 |
| E32 | the short side: the share of the sums and the median | liq:r1:BTC:T:-4:buy:118:10; liq:r2:ETH:T:-4:buy:59:10; trade:t1:ETH:-10:buy:100:41 | S02=0.2; S04=0.111321; S06=0.1295; variants: S06:V-COV=2 | 1,180 / 5,900; 1,770 / 15,900; the mean of 0.2 and 0.059 (rules 9, 10) |
| E33 | a fire: the coin seen at the minute end, not at the fire | trades:BTC:stop:-31; liq:r1:BTC:T:-40:sell:100:10; trade:t1:BTC:-40:sell:100:20; read at fire+30 | S01=0.5; S03=0.5; variants: S01:V-FIRE=EMPTY:TRADES_HOLE; S03:V-FIRE=EMPTY:NO_TAKER_SELL | at the fire BTC has no trade in the last 60 s; ETH alone has no taker sell (rule 15) |
| E47 | a repeated trade beside an empty value: no flag | file:BTC:T:D:none; trade:t1:BTC:-10:sell:100:20; trade:t1:BTC:-10:sell:100:20 | S01=EMPTY:NO_FILE; S03=EMPTY:NO_TAKER_SELL; S05=EMPTY:ALL_COINS_EMPTY | BTC empty NO_FILE (A1) with a repeated taker sell in the window: no flag on S01; A1 counts ETH alone (background buys only): 0 over 0 taker sells, NO_TAKER_SELL; the median: NO_FILE and NO_TAKER_SELL, ALL_COINS_EMPTY; an empty value carries no flag (rules 8, 9, 10, 13) |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as files (plant_A5_v1.py: A1's planter with the trade and tradefile items) and run through prod_A5_v1.py: day() at m, at() at a fire | every setting the case is about gives its exact answer, flags, stated stamps and variants; a changed file is REFUSED |
| T2 Two readings | each case through the independent reading oracle_A5_v1.py (edges_check_v10.py --card), before building | it equals the hand answer |
| T3 Real day | 17 Sep: every setting, coin and market, at every minute end | every value equals a recompute written apart (levels_A5_v2.py's readings of A1 and the taker, series_v2.py), every difference explained to the row |
| T4 Stamps and empties | every value of T3 through stamp_rows() | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | day() run twice | the same hash |
| T6 Levels | from T3 | the per-coin and market scale written into part 1 (a later edition) |

Breaks (the test step): one rule of the producer changed in memory at a time (the taker window received by e, the rounding, the units of two files, the repeated trade); every break must fail cases.

**Results (the JUDGE lane, 4 Oct 2026, 19:52 to 20:3x UTC).**

| Test | Result |
|---|---|
| T2 | edges_check_v10.py --card CARD_A5_V1.md --selftest: SELFTEST ALL EXPECTATIONS HOLD (8 planted faults caught); EDGES A5: 46 cases, 10 settings: PASS (0.9 s) |
| T1 | prove_A5_v1.py --root plants_A5_c1 --workers 3: 46 cases planted (15.3 s) and run through prod_A5_v1.py: PASS (43.4 s) |
| Breaks | received by e: 19 failures in 10 cases; rounding (down for half up): 11 in 8; the units of two files: 3 (N8); the repeated trade counted: 3 (E13); the upper median: 3 (E5, E16, E32); O2 removed: the producer stops (TypeError) on E11 and E23 |
| T3 | 17 Sep, 285,120 values against levels_A5_v2.py (series_v2.py: A1 through levels_liq_v8.py, the taker through the reader): 213,176 equal to 6 significant digits, 71,944 explained, 0 unexplained |
| T3 cause 1 | A1's whole dollars, 7,375 values (S01 1,970; S02 2,788; S03 695; S04 789; S05 1; S06 4; S07 404; S08 171; S09 380; S10 173): A5 divides A1's whole dollars, the levels code the unrounded sums (largest gap 0.5000 dollars; AAVE 01:26: 48 against 47.904 over 74,565.92 dollars gives 0.000643726 against 0.000642438); 12 coin-side-minutes where A1 rounds a liquidation under 0.5 dollars to 0 (ADA 17:01: 0.2015 dollars), so A5's ratio is empty where the levels code has one |
| T3 cause 2 | O4 A, 64,569 values (S08 64,342; S07 227): no liquidation on either side: A5 NO_LONG_LIQ, the levels code NO_LIQ |
| T3 denominators | the taker dollars of BTC, ETH and ATOM, both sides, equal the levels code's on all 1,440 minutes (largest relative difference 0) |
| T4 | 288,000 values stamped with the 8 stamps, 0 faults; 132,417 empty (NO_LONG_LIQ 67,796; NO_LIQ 64,580; NO_TAKER_BUY 21; NO_TAKER_SELL 20), none written as 0; the stamper refused both planted faults |
| T5 | day() twice: the same digest 030c683366e625c3, the same manifest (297 files) |
| day() | 288,000 rows (48 coins) in 11.4 s and 9.6 s with 4 workers |
| at() | 12:00:30 for BTC: 22 rows in 16.6 s (A1's at() once per roster coin); its 12 minute-end rows equal day()'s at 12:00 |
| T6 | not run yet |

### A1E, 6 Oct 2026: the tests of edition 4 (code/prod_A5_v2.py 84ebe850e59570b1; logs in ${DATA_DRIVE}/judge_scratch/work_A1E)

| test | how | result |
|---|---|---|
| T2 | edges_check_v14.py --producer A5 --tag A5 --card (this card) --selftest, job 8297 | SELFTEST: ALL EXPECTATIONS HOLD; EDGES A5: 47 cases, 10 settings: PASS (0.9 s) |
| T1 | code/prove_A5_v1.py 5293ad325cb82541 --prod prod_A5_v2.py --workers 2 (the prover takes the producer by name), in the workspace (its pool needs fork: the producer is loaded in main), plants work_A1E/plants_A5_w1 to w5 | 47 of 47 cases in 5 parts: PASS each |
| Breaks | prove_A5_v1.py --prod prod_A5_v2.py --break in the workspace (fork), each on the cases it touches | units (N8) FAIL; repeat (E13) FAIL; median (E5, E16, E32) FAIL; received (E1 to E8) FAIL, 7 in E3, E4, E6, E8; rounding (E1 to E10) FAIL, 4 in E5, E6, E7; O2 removed: the producer stops (TypeError) on E11 and E23, as in edition 3: all caught |
| T3 | the driver copy work_A1E/drive_l0b_A5v2_day.py into a test root, each day against its final volat_l0b/<D>/A5.tsv.gz (edition 3); on packs_l0b_fill, the root the finals of 14 to 21 Jul read (job 8313, test_F_8313), and on packs_l0b for 17 Sep (job 8298) | 14 Jul: rows a6105b02298eaafe and t5 b43a7ed91e879fbb EQUAL; 21 Jul: rows cff53b786f553da0 and t5 548e3945d1daa69d EQUAL; 17 Sep: rows 79c18e11589c8aba and t5 030c683366e625c3 EQUAL. 20 Jul: 299,508 of 299,520 rows equal; the 12 others are the rows of 00:00 (S01 and S02 of AERO, CRV, DASH, ETC; S03 to S06 of the market): values and stamps equal, only the flag NO_RATE_BASE of those 4 coins is gone, because their raw liquidation files of 17 and 18 Jul were added to the store at 11:01Z today, after the final was built; edition 3 on the same links gives the same digest a508c9fd786b2ed1 (job 8333: 299,520 rows, 0 differ): the inputs, not the edition. At the 10 minute ends 12:47 to 12:56 of 14 Jul: 108 values stale 0, 68 empties stale 0, 1,904 empties stale 1, as in the final: rule 14 stamps stale only an empty value |
| T4 | awk over every row of the 7 test files (job 8356) | 2,085,120 rows: 0 faults (8 fields, as_of and known_at filled, known_at never after as_of, stale 0 or 1, never a value beside a reason, never an empty without one) |
| T5 | day('20260720') twice in one process (job 8333) | a508c9fd786b2ed1 both times: SAME |

### A1E, 6 Oct 2026: the tests of edition 5 (code/prod_A5_v3.py 703f6b4de58e3994: an import-only edition, THE FAST PATH of FOR ALL 21:41:50Z; logs in ${DATA_DRIVE}/judge_scratch/work_A1E)

| test | how | result |
|---|---|---|
| T1, T2 | carried: the same rules, cases and reading as edition 4 (only the import line differs: diff of code/prod_A5_v2.py and code/prod_A5_v3.py) | edition 4: job 8432: prove_A5_v1 --prod prod_A5_v2 on EDGES_A5_V2 (fork), 47 of 47 PASS, the 6 breaks caught; T2 SELFTEST: ALL EXPECTATIONS HOLD (above) |
| day() byte-equal | job 8625 (exit 0, 316 s, peak 3,499 MB, 4 cores): day() of 20 and 21 Jul on the 37 coins (VOLAT_FOR work_BLD/root_phase1, packs from packs_l0b_fill), the edition in force (code/prod_A5_v2.py, A1 = prod_A1_v2 by name) against this edition (A1 = EL.load('A1') = code/prod_A1_v3.py 98349a4fa1c99f12, through DB2's test list work_DB2/v36/t1/PRODUCER_EDITIONS.tsv 36a4200b302a5277: the real list is not seeded yet) | 20 Jul: HASH 35f145377cf1036a, rows after the banner 7d5c94f09819ff90, 21 Jul: HASH 067fd7415407cc53, rows 6b380542e297f5a6: equal in force and new: PASS |
| T5 | job 8625: this edition's day() run twice per day | the same HASH and rows both times, each day: PASS |

INSTALL PASS A5 prod_A5_v3.py 703f6b4de58e3994 IMPORT FAST PATH PASS jobs 8625
