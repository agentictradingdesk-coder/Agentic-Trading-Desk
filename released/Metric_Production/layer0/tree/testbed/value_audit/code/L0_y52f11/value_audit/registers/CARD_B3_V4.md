# B3 trade_count: the card (edition 4)

Producer B3: 5 metrics in 4 settings (edition 3: CUBE.tick_n dropped). Stream: trades (Binance USDT-margined futures, through Tardis), read by the producer itself. Status: defined, built and tested in the three-step workflow (4 Oct 2026): every test passes (part 5). Edition 2 = edition 1 with the test results (part 5) and the scale measured on 17 Sep (part 1, T6); no rule, case or answer changed. The JUDGE ruled every choice no record decides (part 3, O-B3-1 to O-B3-4): each is applied as recommended, the other option carried beside, switched off, where it is a number, and listed for the owner. Edition 3 (5 Oct 2026, the P1A lane for the JUDGE) = edition 2 with the owner's ruling 5 of 5 Oct 2026 (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100; DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, row 58, D): CUBE.tick_n is dropped and leaves B3: gone from S02, from the settings (SETTINGS_B3_V2.tsv) and from this card. It was a name only, the twin of S02 (O-B3-1 A), so no value, rule, case or answer changes; the producer edition prod_B3_v2.py reads SETTINGS_B3_V2.tsv and the tests ran again on it (part 5). The other 5 metrics keep their definitions (no row of DEFINITIONS_OWED names them). Edition 4 (5 Oct 2026, the P1A lane for the JUDGE) = edition 3 with its results (part 5); no rule, setting, case or answer changed.

## 1. Purpose and meaning

**What it is.** How busy a coin's tape is: the number of trades in the 60 s ending at a moment e (S01 at the fire second, S02 at the minute end), the number of aggregated trades in the same 60 s (S03), and the dollars traded per minute over the 30 minutes ending at the minute end (S04, the volume base). A trade is one row of the trades stream: one execution of Binance's trade channel, the taker side named (part 3).

**What it is used for.** Is the coin trading now, and how much against its last half hour: S02 and S03 say how many prints and how many taker orders (an aggregated trade is the fills of one taker order at one price), S04 is the base a minute's volume is compared with. Nobody reads them today (the brief: no reader found for any of the 6); built on it: none.

**How to read it.**
- 0 = the coin was seen and no trade of the window was received by e. Empty = the coin was not seen; the reason says why. Never read empty as 0. A coin seen at e always has a trade in [e - 60 s, e]; S01 and S02 are 0 only when that trade sits exactly at e - 60 s.
- S02 counts prints, S03 counts taker orders: a market order sweeping 5 fills at one price is 5 prints and 1 aggregated trade. S03 is never above S02.
- S04 is a mean of 30 minutes: one minute of 300,000 dollars moves it by 10,000 dollars.
- At a fire, S02, S03 and S04 give the last full minute (up to 60 s old); S01 gives the 60 s ending at the fire second; the window ending at the fire is beside S02, S03 and S04, switched off.
- Thin: on a thin feed (the coin under 1% of its usual trade count) the counts are missing trades, so the value is empty THIN_FEED, not a small number.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)






**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.**

| Setting | Unit | Window | Scope | Read at | Aggregate | Metrics |
|---|---|---|---|---|---|---|
| S01 | trades | 60 s | coin | fire second | count of rows | EF.ef_trades_n_1m |
| S02 | trades | 60 s | coin | minute end | count of rows | m9_trades_n, CUBE_EXTRA.trades_n_kline_1m |
| S03 | aggregated trades | 60 s | coin | minute end | count of blocks (rule 3) | CUBE_EXTRA.aggtrades_n_1m |
| S04 | dollars | 1,800 s | coin | minute end | sum / 30 (the mean dollars a minute) | EF.ef_volbase |

Notes on the sorting:
- CUBE.tick_n: DROPPED by the owner's ruling 5 of 5 Oct 2026 (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100; DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, row 58, D): A made it a twin of S02 (the minute's trades) while its census old names (quotes_n_1m) say a count of quotes; no reader. It is no longer a metric of B3 (edition 3) and no other producer takes it.
- CUBE_EXTRA.trades_n_kline_1m: Binance's 1-minute kline counts the minute's trades; our stream has no kline, so it is the minute's trade rows, S02 (O-B3-2, ruled A).
- m9_trades_n: the M9 module counted [m, m + 60 s) by exchange time) gives (e - 60 s, e] received by e, so the two differ only at the two edges and in arrival (part 3, rule 1).
- EF.ef_volbase: its group is words.py:volume_quote_1m_mean_30m: the quote volume (dollars) of 1 minute, the mean over 30 minutes.
- No metric of the brief is sorted here wrongly; none reads another stream; no market number (the registry: 0).

**The scale and the limits (measured, 17 Sep 2026, T6).**

| | BTC | ETH | ATOM |
|---|---|---|---|
| S02 trades a minute: lowest / middle / highest | 80 / 1,329 / 20,482 | 179 / 2,282 / 35,062 | 2 / 55 / 687 |
| S03 aggregated trades a minute: middle (beside, by stamp and side: middle) | 555 (268) | 636 (365) | 22 (21) |
| S04 dollars a minute over 30 minutes: lowest / middle / highest | 1,002,150 / 4,372,576 / 26,897,348 | 675,562 / 3,676,752 / 22,751,613 | 3,579 / 9,707 / 39,863 |

- S01 equals S02 at every minute end (the same window); they differ only at a fire.
- Empty values on 17 Sep: 30 of 414,720 rows, all ATOM S04 from 21:31 to 22:00: a stretch of more than 60 s without a trade between 21:30 and 21:31 (ATOM was seen at both minute ends); S04.seen_at_e_off has a value at all 30. No flag was raised on the day.
- One scale per coin: ATOM's busy minute (687 trades) is half of BTC's quietest middle hour.

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | File | Days read |
|---|---|---|
| trades, USDT contract | trades_<COIN>USDT_<day>.csv.gz | D; D-1 when a window crosses 00:00 (S04 until 00:29); D-1 and D-2 for the thin state's base and carry |
| roster | knowledge/roster/ROSTER_<monday>.csv | the week of D |
| the moment e | given by the caller (a fire second) | |

Store: Expansion disk, volat_archive/pulled_20260910_eramap/tardis/binance-futures. No liquidation file is read for a value; the liquidation reader v6 is used only for its alive and thin rule on the same trades files (SOURCE_SPEC_trades_V1: "The liquidation stream's alive and thin rules (rulings 6 and 8 of 3 Oct) read these same files").

**Outputs**, per setting:
- For each coin of the roster: a value at each of the 1,440 minute ends of D (00:00 to 23:59), and at any moment the caller names. S01 to S03: a whole number of trades; S04: a whole number of dollars. Or empty with its reason.
- With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | B3, its readers and stamper, each with sha16 |
| source | every file read, each with sha16 |
| as_of | e |
| known_at | the latest arrival (local_timestamp) of the rows counted, else e |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 60 s |
| stale | true when the value is empty because the feed went quiet or thin (TRADES_HOLE, THIN_FEED) |
| empty_reason | none, or the reason |

- Beside, switched off: at a fire, the window ending at the fire second for S02, S03 and S04 (S02.fire_second_off ...); S03 with blocks of the same stamp and side at any price (S03.order_off, O-B3-3); S04 empty only when the coin is not seen at e (S04.seen_at_e_off, O-B3-4).
- Empty reasons: NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT
- Flags: DUPLICATE_ROW, NO_RATE_BASE
- A1's USDC flag does not pass through: the trades are read from the USDT file only (the record's taker read, the M9 docstring: "the USDT file, as the record reads its taker"). ALL_COINS_EMPTY and the market flag of a bad row do not pass through: B3 has no market setting. No new reason or flag.

## 3. Where the information comes from, and how it is processed

**Source.** Tardis CSV files of Binance USDT-margined futures, the trades stream (SOURCE_SPEC_trades_V1.md, quoted word for word there):
- timestamp: "timestamp provided by exchange in microseconds since epoch - if exchange does not provide one local_timestamp value is used as a fallback" (Q-T3); local_timestamp: "message arrival timestamp in microseconds since epoch" (Q-T3);
- side: "liquidity taker side (aggressor), possible values: buy - liquidity taker was buying, sell - liquidity taker was selling, unknown - exchange did not provide that information" (Q-T3); Tardis maps it "side: binanceTrade.m ? 'sell' : 'buy'," (Q-N2);
- price: "trade price as provided by exchange" (Q-T3), "price: Number(binanceTrade.p)," (Q-N2); amount: "trade amount as provided by exchange" (Q-T3), "amount: Number(binanceTrade.q)," (Q-N2);
- id: "trade id as provided by exchange" (Q-T3), "id: String(binanceTrade.t)," (Q-N2);
- one row is one trade of Binance's trade channel: "return message.stream.endsWith('@trade')" (Q-N2), not the aggregated stream "aggTrade: Aggregated futures trade executions stream" (Q-T4); off-book trades are left out: "const isOffBookTrade = binanceTrade.X === 'INSURANCE_FUND' || binanceTrade.X === 'ADL' || binanceTrade.X === 'NA'" (Q-N3).

The rows are read only through prod_reader_trades_v1.py (exact dollars as integer units); whether a coin is alive or thin is the rule of prod_reader_liquidations_v6.py on the same trades files.

**Processing.** Each line is a requirement; its ruling is in brackets. W = 60 s for S01 to S03, 1,800 s for S04.
1. Window: the trade rows stamped after e - W and up to e, in exchange time, and received by e (local_timestamp at or before e) [A1 rule 1; SOURCE_SPEC_trades_V1: a taker window counts as the liquidation stream does, ruling 1 of 3 Oct].
2. S01, S02: the number of rows of the window. A repeated row (an id seen before in the file) counts each time, flagged DUPLICATE_ROW [A1 rule 10, R3].
3. S03: the rows of the coin's files of D-1 and D, put in order of stamp and then of file line, are cut into blocks: a block is a run of consecutive rows with the same stamp, the same side and the same price. S03 = the number of blocks with at least one row in the window (a block split by arrival counts once) [O-B3-3, ruled A]. Beside, switched off: blocks of the same stamp and side at any price (S03.order_off).
4. S04: the dollars of the rows of the window, each row price x amount exact, summed, divided by 30 and rounded once to the whole dollar, half up [A1 rule 2; the group's name volume_quote_1m_mean_30m]. A quiet minute counts as 0 dollars in the mean.
5. A coin is seen at e when all four hold [A1 rule 5, on the trades files]:
   - its trades file is there for every day the window touches (a window touches D-1 when e - W is before 00:00 of D);
   - it has a trade stamped in [e - 60 s, e] and received by e [R6, O3];
   - its thin state at e is off: the state of the last minute ended at or before e, by rule C on the minute counts (a trade counted in the minute of its stamp when received by the minute's end): on at a minute under 1% of the median minute count of the day before, off after 5 minutes in a row at 20% or more [R8];
   - no bad row is stamped in the window and received by e. A bad row has a side other than buy or sell, a price or amount missing, not a number, or 0 or below [A1 rule 4].
   A coin not seen carries the first failing reason, in this order: NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT [O4]. A file of 20 bytes with no row is a file there with no trade: TRADES_HOLE, not NO_FILE.
6. S04 (a window longer than 60 s): empty unless the coin was seen at every moment of [e - W, e]: alive at every moment (a trade stamped in the 60 s before the moment and received by it; so no gap over 60 s), and the thin state off at every moment, that is in every minute from the last minute ended at or before e - W to the last minute ended at or before e (31 minutes at a minute end) [O-B3-4, ruled B, as A1 rule 9's B, owner 4 Oct]. The first failing reason is given in rule 5's order. Beside, switched off: empty only when the coin is not seen at e (S04.seen_at_e_off).
7. Coin value: empty with its reason when the coin is not seen; else the count or the dollars, 0 when no row is counted.
8. The thin state of D's minutes carries the state at the end of D-1; the minutes of D-1 are computed from the start of D-1, off [A1 rule 13, as the reader's thin(D) and thin(D-1, 0)]. No trades file on D-1: the base is missing, the thin state is taken as off, flagged NO_RATE_BASE [A1, E51].
9. A row received after e counts in no window ending at e (rule 1); the value at e never changes [O2].
10. At a fire, S02, S03 and S04 give the last full minute; S01's window ends at the fire second; the window ending at the fire is beside S02, S03 and S04 (fire_second_off) [A1 rule 12].
11. A window crossing 00:00 reads the file of D-1 [A1 rule 13].
12. The coins are those of the week's roster file, read by their Binance symbols (1000PEPE stays 1000PEPE); a coin off the roster is ignored. Without a roster file every value is empty NO_ROSTER [A1 rules 8, 14].
13. Every file is checked against its expected sha16; a changed file stops the run, and nothing is written [A1 rule 15].
14. An empty value carries no flag; a flag names the coin of the value (DUPLICATE_ROW:BTC) [A1 rule 10, O8].
15. known_at = the latest arrival of the rows counted, else e; stale = true when the reason is TRADES_HOLE or THIN_FEED.

**Open choices, ruled by the JUDGE (applied; for the owner).**
- O-B3-1 CUBE.tick_n. RULED by the owner, 5 Oct 2026 (ruling 5, DEFINITIONS_OWED_20261005 row 58): D, dropped; it leaves B3 in edition 3. Before the ruling: A (applied): the cube's count of the minute's trades, a twin of S02. B: a count of quote updates, moved to C12 or D2. Why A: sorted here on the cube's doc, beside two trade counts (the kline's and the aggregated one); the record names no stream for it.
- O-B3-2 CUBE_EXTRA.trades_n_kline_1m. A (applied): the minute's trade rows (S02). B: Binance's own kline count, a stream we do not hold.
- O-B3-3 the aggregated trade. A (applied): consecutive rows with the same stamp, side and price (Binance aggregates the fills of one taker order at one price; the aggregated stream itself is not in our files, Q-T4). B: the same stamp and side at any price (one taker order sweeping prices counts once), beside as S03.order_off.
- O-B3-4 a 30-minute window with a dead stretch inside. B (applied): empty unless seen through the whole window, as the owner ruled for A1's S07 (4 Oct). A: seen at e only, beside as S04.seen_at_e_off.

## 4. Edge cases

Each case is a small planted input and its exact answer, written as data in EDGES_B3_V1.tsv (the plant grammar of oracle_A1_v1.py with the items of plant_B_v1.py: trade:<id>:<COIN>:<t>:<side>:<price>:<amount>[:<arrival>] and tfile:<COIN>:<D|D-1>:<changed|empty20>). Roster BTC and ETH unless said otherwise; times are seconds before or after the minute end m (12:00 unless m: is given); the answer is for BTC unless a coin is named. Every case has the background: each roster coin trades one buy of 100 dollars (price 100, amount 1) at every whole second of D-2, D-1 and D, received 50 ms after its stamp, so a 60 s window ending at a minute end holds 59 background rows (the row at m arrives at m + 0.05 s) and the 1,800 s window 1,799 (179,900 dollars: S04 = 5,997).

**Shared: the stream cases of A1's card, by A1's id, with B3's answers.** A1's E5, E6, E29, E31, E33, E39 and E44 are market cases (B3 has no market); E10, E11, E13, E14, E18 to E20, E27, E34, E35, E41 to E43, E45 and E52 are about A1's windows, sides, contracts and S07 (B3's own cases below cover its windows, its dollars and its rounding); E48 is in E4 and E49 in E2.

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a trades file whose sha16 differs from the expected list | roster:BTC,ETH; tfile:BTC:D:changed | S01=REFUSED; S02=REFUSED; S03=REFUSED; S04=REFUSED |
| E2 | a row stamped in the window, received 5 s after e (also A1 E49: the value at m does not change) | roster:BTC,ETH; trade:r1:BTC:-1.5:sell:200:5:5 | S01=59; S02=59; S03=59; S04=5997; stamps S02:known_at=-0.95 |
| E3 | a row received exactly at e | roster:BTC,ETH; trade:r1:BTC:-0.5:sell:200:5:0 | S01=60; S02=60; S03=60; S04=6030; stamps S02:known_at=0; S04:known_at=0 |
| E4 | the trades stopped 61 s before e (also A1 E48: stale) | roster:BTC,ETH; trades:BTC:stop:-61 | S01=empty TRADES_HOLE; S02=empty TRADES_HOLE; S03=empty TRADES_HOLE; S04=empty TRADES_HOLE; stamps S02:stale=true; S04:stale=true |
| E7 | 00:00: the window reads the last 60 s of D-1 | m:00:00; roster:BTC,ETH; trade:r1:BTC:-30.5:sell:200:5 | S01=60; S02=60; S03=60; S04=6030 |
| E8 | 23:59, the last minute end of the day | m:23:59; roster:BTC,ETH; trade:r1:BTC:-30.5:sell:200:5 | S02=60; S04=6030 |
| E9 | known_at: the latest arrival counted | roster:BTC,ETH; trade:r1:BTC:-10.5:sell:200:5:-0.5 | S02=60; S04=6030; stamps S02:known_at=-0.5,stale=false; S04:known_at=-0.5 |
| E12 | the 60 s edges: rows at e - 60 s, just after, and at e | roster:BTC,ETH; trade:r1:BTC:-60:sell:200:5; trade:r2:BTC:-59.999999:sell:200:5; trade:r3:BTC:0:sell:200:5 | S01=61; S02=61; S03=61; S04=6097; stamps S02:known_at=0 |
| E15 | a row of unknown side | roster:BTC,ETH; trade:r1:BTC:-4.5:unknown:200:5 | S01=empty BAD_INPUT; S02=empty BAD_INPUT; S03=empty BAD_INPUT; S04=empty BAD_INPUT; stamps S02:stale=false |
| E16 | a row with no price | roster:BTC; trade:r1:BTC:-4.5:sell::5 | S02=empty BAD_INPUT; S04=empty BAD_INPUT; stamps S02:stale=false |
| E17 | a row with a negative amount | roster:BTC,ETH; trade:r1:BTC:-4.5:sell:200:-5 | S02=empty BAD_INPUT; S04=empty BAD_INPUT |
| E21 | a 1000-symbol coin and a coin off the roster | roster:1000PEPE,ETH; trade:r1:1000PEPE:-10.5:sell:0.01:100000; trade:r2:SOL:-10.5:sell:200:5; coin 1000PEPE | S02=60; S04=6030 |
| E22 | trades stopped exactly 60 s before e: seen, and 0 in the window | roster:BTC,ETH; trades:BTC:stop:-61; trades:ETH:stop:-60; coin ETH | S01=0; S02=0; S03=0; S04=5800; stamps S02:known_at=0,stale=false; S04:known_at=-59.95 |
| E23 | a coin thin | roster:BTC,ETH; trades:BTC:thin | S01=empty THIN_FEED; S02=empty THIN_FEED; S03=empty THIN_FEED; S04=empty TRADES_HOLE; beside S04:V-SEEN_AT_E=EMPTY:THIN_FEED; stamps S02:stale=true; S04:stale=true |
| E24 | thin, then 5 minutes in a row at 20% or more | roster:BTC,ETH; trades:BTC:ratios:0.005,0.3,0.3,0.3,0.3,0.3 | S01=59; S02=59; S03=59; S04=empty TRADES_HOLE; beside S04:V-SEEN_AT_E=5800; stamps S04:stale=true |
| E25 | thin, then 4 minutes at 20% or more | roster:BTC,ETH; trades:BTC:ratios:0.005,0.3,0.3,0.3,0.3 | S02=empty THIN_FEED; S04=empty TRADES_HOLE; beside S04:V-SEEN_AT_E=EMPTY:THIN_FEED; stamps S02:stale=true |
| E26 | a trades file of 20 bytes with no row | roster:BTC,ETH; tfile:BTC:D:empty20 | S01=empty TRADES_HOLE; S02=empty TRADES_HOLE; S03=empty TRADES_HOLE; S04=empty TRADES_HOLE; stamps S02:stale=true |
| E28 | a quiet window: the background only | roster:BTC,ETH | S01=59; S02=59; S03=59; S04=5997; stamps S02:known_at=-0.95,stale=false |
| E30 | no roster file | roster:none; trade:r1:BTC:-4.5:sell:200:5 | S01=empty NO_ROSTER; S02=empty NO_ROSTER; S03=empty NO_ROSTER; S04=empty NO_ROSTER |
| E32 | a repeated row in the 60 s window | roster:BTC,ETH; trade:d1:BTC:-10.5:sell:200:5; trade:d1:BTC:-10.5:sell:200:5 | S01=61; S02=61; S03=60; S04=6063; flags S01=DUPLICATE_ROW:BTC; S02=DUPLICATE_ROW:BTC; S03=DUPLICATE_ROW:BTC; S04=DUPLICATE_ROW:BTC |
| E36 | 00:00 with the trades file of D-1 missing | m:00:00; roster:BTC,ETH; trades:BTC:none:D-1 | S01=empty NO_FILE; S02=empty NO_FILE; S03=empty NO_FILE; S04=empty NO_FILE; stamps S02:stale=false |
| E37 | thin from 23:56 of D-1, read at 00:00 | m:00:00; roster:BTC,ETH; trades:BTC:ratios:0.005,0.3,0.3,0.3 | S02=empty THIN_FEED; S04=empty TRADES_HOLE; beside S04:V-SEEN_AT_E=EMPTY:THIN_FEED; stamps S02:stale=true |
| E38 | the order of the reasons: no trades file of D, so no trade | roster:BTC,ETH; trades:BTC:none:D | S01=empty NO_FILE; S02=empty NO_FILE; S03=empty NO_FILE; S04=empty NO_FILE; stamps S02:stale=false; S04:stale=false |
| E40 | flag conditions beside an empty value | roster:BTC; trades:BTC:lag:70; trade:d1:BTC:-10.5:sell:200:5:59; trade:d1:BTC:-10.5:sell:200:5:59 | S02=empty TRADES_HOLE; S04=empty TRADES_HOLE; stamps S02:stale=true |
| E46 | a fire exactly at a minute end | roster:BTC,ETH; trade:r1:BTC:-30.5:sell:200:5; at fire+0 | S01=60; S02=60; beside S02:V-FIRE=60 |
| E47 | known_at: the trades stopped at -30 s, a row received at -25 s | roster:BTC,ETH; trades:BTC:stop:-30; trade:r1:BTC:-40.5:sell:200:5:-25 | S02=31; S04=5933; stamps S02:known_at=-25; S04:known_at=-25 |
| E50 | a full day: 1,440 rows per coin | roster:BTC,ETH; day:full | S01=rows=1440; S02=rows=1440; S03=rows=1440; S04=rows=1440 |
| E51 | no trades file on D-1: no rate base | roster:BTC,ETH; trades:BTC:none:D-1 | S01=59; S02=59; S04=5997; flags S01=NO_RATE_BASE:BTC; S02=NO_RATE_BASE:BTC; S04=NO_RATE_BASE:BTC |

**B3's own cases: every boundary of rules 1 to 15.**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E101 | a fire 30 s after m: the minute-end settings give the last full minute | roster:BTC,ETH; trade:r1:BTC:-40.5:sell:200:5; trade:r2:BTC:10.5:sell:200:5; trade:r3:BTC:20.5:sell:200:5:21; at fire+30 | S01=61; S02=60; S03=60; S04=6030; beside S02:V-FIRE=61; S03:V-FIRE=61; S04:V-FIRE=6097; stamps S01:known_at=29.05 |
| E102 | the 1,800 s edges: a row at e - 1,800 s and one just after | roster:BTC,ETH; trade:w1:BTC:-1800:sell:300:10; trade:w2:BTC:-1799.999999:sell:300:20 | S02=59; S04=6197 |
| E103 | S04 rounded once, half up | roster:BTC,ETH; trade:h1:BTC:-100.5:sell:5.5:10 | S04=5999 |
| E104 | S04 exact decimals at a half | roster:BTC,ETH; trade:x1:BTC:-100.5:sell:0.7:3; trade:x2:BTC:-90.5:sell:5.29:10 | S04=5999 |
| E105 | S04: a trade gap over 60 s inside the 1,800 s | roster:BTC,ETH; trades:BTC:gap:-400:-320 | S02=59; S04=empty TRADES_HOLE; beside S04:V-SEEN_AT_E=5733; stamps S04:stale=true |
| E106 | S04: a thin minute inside the 1,800 s, the feed alive throughout | roster:BTC,ETH; trades:BTC:ratios:0.005,0.3,0.3,0.3,0.3,0.3; trade:f1:BTC:-300:buy:100:1:-300 | S02=59; S04=empty THIN_FEED; beside S04:V-SEEN_AT_E=5803; stamps S04:stale=true |
| E107 | S04 at 00:10 with the trades file of D-1 missing | m:00:10; roster:BTC,ETH; trades:BTC:none:D-1 | S02=59; S04=empty NO_FILE; flags S02=NO_RATE_BASE:BTC; beside S04:V-SEEN_AT_E=EMPTY:NO_FILE; stamps S04:stale=false |
| E108 | S04 at 00:10 across midnight | m:00:10; roster:BTC,ETH; trade:r1:BTC:-1000.5:sell:200:5 | S04=6030 |
| E109 | S03: three fills at the same stamp, side and price | roster:BTC,ETH; trade:a1:BTC:-10.5:buy:200:1; trade:a2:BTC:-10.5:buy:200:1; trade:a3:BTC:-10.5:buy:200:1 | S02=62; S03=60 |
| E110 | S03: a sweep, the same stamp and side at two prices | roster:BTC,ETH; trade:b1:BTC:-10.5:buy:200:1; trade:b2:BTC:-10.5:buy:201:1 | S02=61; S03=61; beside S03:V-ORDER=60 |
| E111 | S03: the same stamp, sides buy, sell, buy | roster:BTC,ETH; trade:c1:BTC:-10.5:buy:200:1; trade:c2:BTC:-10.5:sell:200:1; trade:c3:BTC:-10.5:buy:200:1 | S03=62 |
| E112 | S03: the same side and price, stamps 1 us apart | roster:BTC,ETH; trade:c1:BTC:-10.5:buy:200:1; trade:c2:BTC:-10.499999:buy:200:1 | S03=61 |
| E113 | S03: a block split by arrival | roster:BTC,ETH; trade:s1:BTC:-10.5:buy:200:1:-10.5; trade:s2:BTC:-10.5:buy:200:1:5 | S02=60; S03=60 |
| E114 | a bad row inside the 1,800 s but outside the 60 s | roster:BTC,ETH; trade:x1:BTC:-100.5:sell::5 | S02=59; S04=empty BAD_INPUT; beside S04:V-SEEN_AT_E=EMPTY:BAD_INPUT; stamps S04:stale=false |
| E115 | a bad row received after e | roster:BTC,ETH; trade:x1:BTC:-10.5:sell::5:5 | S02=59; S04=5997 |
| E116 | the order of the reasons: no trade for 60 s and thin | roster:BTC,ETH; trades:BTC:ratios:0.005,0 | S02=empty TRADES_HOLE; stamps S02:stale=true |
| E117 | the order of the reasons: thin and a bad row | roster:BTC,ETH; trades:BTC:thin; trade:x1:BTC:-4.5:sell::5 | S02=empty THIN_FEED; stamps S02:stale=true |
| E119 | the trades stop 5 s after m, a fire at m + 50 s | roster:BTC,ETH; trades:BTC:stop:5; at fire+50 | S01=15; S02=59; S03=59; beside S02:V-FIRE=15; S03:V-FIRE=15 |
| E120 | a fire after the trades stopped: S01 empty, the last full minute valued | roster:BTC,ETH; trades:BTC:stop:-30; at fire+40 | S01=empty TRADES_HOLE; S02=30; beside S02:V-FIRE=EMPTY:TRADES_HOLE; stamps S01:stale=true |
| E121 | a repeated row outside the 60 s, inside the 1,800 s | roster:BTC,ETH; trade:d1:BTC:-100.5:sell:200:5; trade:d1:BTC:-100.5:sell:200:5 | S02=59; S04=6063; flags S04=DUPLICATE_ROW:BTC |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case of EDGES_B3_V1.tsv planted as real files (plant_B_v1.py) and run through prod_B3_v2.py (edition 3; prod_B3_v1.py for edition 2): day() at m, at() at a fire | every target gives its exact answer, flags, stated stamps and variants; a changed file stops the run (REFUSED) |
| T2 Two readings | each case through the independent reading oracle_B3_v1.py (edges_check_v10.py --selftest) | it equals the hand answer |
| T3 Real day | 17 Sep 2026: every setting at every minute end, BTC, ETH and a thin coin, against the independent reading run on the raw rows | every value equal, every difference explained |
| T4 Stamps and empties | every value of the day through stamp_rows | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | day() run twice | the same hash |
| T6 Scale | from T3 | the per-coin scale written into part 1 (the next edition) |

Breaks (step 3): rules of the producer broken in memory, each caught by T1.

**Results of edition 2 (4 Oct 2026, prod_B3_v1.py, from code/).**

| Test | Result |
|---|---|
| T2 | edges_check_v10.py --selftest: ALL EXPECTATIONS HOLD; EDGES B3: 48 cases, 4 settings: PASS (4.7 s) |
| T1 | prove_B3_v1.py --root plants_B3_r1 --workers 3: 48 cases planted (15.3 s), PASS (40.1 s) |
| Breaks | 5 of 5 caught: rule 1 window start included (11 failures in 3 cases); rule 1 received by e dropped (9 in 4); rule 4 half to even (2 in 2); rule 3 blocks without the price (1 in 2); rule 6 span B dropped (5 in 3) |
| T3 | 17 Sep, BTC, ETH and ATOM, every setting and variant at every minute end against oracle_B3_v1.py run on the raw rows (read apart with pandas, dollars exact from the strings): 25,920 coin-minutes, 0 differences (value, reason, flags, known_at) |
| T4 | 414,720 rows stamped, 30 empty, 0 faults; the stamper refuses a value beside a reason, an empty value without one and a known_at after as_of |
| T5 | day() twice: 50d252ced8af8e5f and 50d252ced8af8e5f: the same |
| Time | day(20260917): 414,720 rows in 9.6 s with 3 workers (48 coins, 145 source files) |
| T6 | part 1, the scale |

**Results of edition 3 (5 Oct 2026, the P1A lane; runner jobs 5961 and 5983; prod_B3_v2.py 20653ca19629f7b0, oracle_B3_v2.py b5e01101d9d7de59, prove_B3_v2.py 094eb72fa407fd12, SETTINGS_B3_V2.tsv 92b562944b63de03, EDGES_B3_V1.tsv unchanged).**
- T2: edges_check_v14.py --producer B3 --tag B3 --card ../registers/CARD_B3_V3.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES B3: 48 cases, 4 settings: PASS (6.5 s).
- T1: 48 cases planted (27.8 s) and run through prod_B3_v2 from EDGES_B3_V1.tsv: PASS (62.1 s, 6 workers).
- Breaks (work_P1A/breaks_B_P1A.py a7311999a3e3ac13 with breaks_B3_P1A.py cc9a2958290580d3: the rule's source replaced in the module, its cases run one by one in that process): 5 of 5 caught: rule 1 window start included 11 failures in 3 cases; rule 1 received by e dropped 9 in 4; rule 4 half to even 2 in 2; rule 3 blocks without the price 1 in 2; rule 6 span rule B dropped 5 in 3.
- T3 17 Sep: BTC, ETH, ATOM, every setting and variant at every minute end against oracle_B3_v2.py on the raw rows read apart (work_P1A/t3_B_P1A.py 236a8f69fcb879f9: pandas on the CSV, the dollars exact from the strings): 25,920 coin-minutes, 0 differences.
- T4: 414,720 rows stamped, 30 empty, 0 faults; the stamper refuses a value beside a reason, an empty value without one and a known_at after as_of (work_P1A/t345_B_P1A_v2.py ec20bd4e568a5e6e, the __main__ guard; the first run in job 5961 had no guard and hit the spawn error: stopped and re-run in job 5983).
- T5: day() twice: 50d252ced8af8e5f and 50d252ced8af8e5f: the same, and the same as prod_B3_v1's T5 (no value changed: CUBE.tick_n was a name only).
- day(20260917): 414,720 rows in 39.0 s with 3 workers (145 source files).
- Built: 20260917 by job 5994, EQUAL to the T5 (file d525bdd9969653a7); 20260720 by job 5995, NO_T5 (hash 9339a8a60a937a01, the same as prod_B3_v1's July file; file 009aaac2bc77eb96; a second run gave the same text, 2b41851476c8a341). The prod_B3_v1 files are in <D>/_superseded.
