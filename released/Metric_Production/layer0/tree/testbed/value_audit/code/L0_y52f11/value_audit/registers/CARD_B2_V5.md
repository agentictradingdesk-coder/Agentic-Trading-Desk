# B2 vpin: the card (edition 5)

Producer B2: 3 metrics in 3 settings (the 2 of its brief and one_sided_flow, sorted into B1 by its name, which reads this VPIN). Stream: trades (Binance USDT-margined futures, through Tardis), read by the producer itself. Status: defined, built and tested in the three-step workflow (4 Oct 2026): every test passes (part 5). Edition 5 = edition 4 with the tests run again from the files by the third agent after two machine restarts (4 Oct 23:18 UTC to 5 Oct 01:08 UTC): T1 in one call, the breaks, T3 with S03 recomputed from every coin's VPIN read apart, T4, T5 (part 5); no rule, case or answer changed. Edition 4 = edition 3 with the test results (part 5) and the scale measured on 17 Sep (part 1, T6). Edition 3 = edition 2 with case E212 (THIN_FEED inside the span, the feed alive). Edition 2 = edition 1 with a share written without trailing zeros (edges_check_v10.py plants its wrong answer on a whole-number answer); no rule, case or answer changed. The JUDGE ruled every choice no record decides (part 3, O-B2-1 to O-B2-5): each is applied as recommended, the other option carried beside where it is a number, and listed for the owner.

## 1. Purpose and meaning

**What it is.** VPIN, the volume-synchronized probability of informed trading: how one-sided the taker flow of a coin's last 1,000 trades is. The 1,000 trades are cut into 20 buckets of 50; in each bucket the taker-buy dollars B and the taker-sell dollars S; VPIN = the sum of |B - S| over the 20 buckets divided by the sum of B + S. 0 = every bucket balanced, 1 = every bucket all one side. S01 reads it at the fire second, S02 at the minute end; S03 is the share of the roster coins whose S02 is 0.60 or more (one_sided_flow).

**What it is used for.** Is the order flow toxic, one-sided, on this coin (S01, S02), and on how much of the market (S03). Built on it: none.

**How to read it.**
- A value is a share in [0, 1], rounded to 4 decimals and written without trailing zeros (1, 0.5, 0.6667). VPIN has no side: 0.9 can be all buying or all selling (the side is B1's taker flow).
- Empty = the coin was not seen through its last 1,000 trades, or they are not all in the files; the reason says why. Never read empty as 0.
- The window is a count, not a time: 1,000 trades are 45 s of BTC and about 18 minutes of ATOM (55 trades a minute, B3's scale). A busy coin's VPIN moves faster.
- S03's floor 0.60 is the record's (one_sided_flow, E1 definition: "The share of roster coins whose VPIN is 0.60 or more"); a coin counts when its exact VPIN is 0.60 or more, before rounding. S03 counts the coins seen; the coverage is beside.
- At a fire, S02 and S03 give the last full minute; S01 the 1,000 trades as known at the fire second; the fire-second reads are beside S02 and S03, switched off.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)









**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.**

| Setting | Window | Buckets | Scope | Read at | Aggregate | Metrics |
|---|---|---|---|---|---|---|
| S01 | the last 1,000 trades | 20 of 50 | coin | fire second | sum of bucket imbalances / sum of bucket dollars | EF.ef_vpin_1000t_20b |
| S02 | the last 1,000 trades | 20 of 50 | coin | minute end | the same | CUBE.vpin |
| S03 | S02 of each coin | | market | minute end | share of the coins seen with VPIN 0.60 or more | one_sided_flow |

Notes on the sorting:
- EF.ef_vpin_1000t_20b: its name gives the window (1,000 trades) and the buckets (20).
- CUBE.vpin: the record gives no window; taken as the same VPIN read at the minute end (O-B2-1, ruled A).
- one_sided_flow: in B1's brief by its old group (market.py:xs_minute); it is a share over the roster of this VPIN, so it is produced here, with the market rule of A1 (rule 8), until the shared aggregator is written (registry: SHARED-AGGREGATOR, "share ... over the roster, with the coverage stamp").
- No metric of the brief reads another stream.

**The scale and the limits (measured, 17 Sep 2026, T6).**

| | BTC | ETH | ATOM | market (S03) |
|---|---|---|---|---|
| S02: lowest / middle / highest | 0.4158 / 0.791 / 0.9959 | 0.392 / 0.7807 / 0.9923 | 0.3723 / 0.6736 / 0.9115 | 0.5625 / 0.8333 / 1 |
| beside, the mean of the 20 shares: middle | 0.7869 | 0.7993 | 0.6186 | |
| S03 coverage: lowest / highest | | | | 47 / 48 coins |

- A limit for the owner: with buckets of 50 single fills, most buckets are one-sided (a taker order fills many rows on one side), so the record's floor 0.60 is passed by 83% of the coins at the middle minute (S03 middle 0.8333) and S03 never fell under 0.5625 on the day. The floor is the record's and is kept; its meaning on this VPIN is for the owner (part 3, O-B2-2 and O-B2-3; B3's aggregated trades, S03 there, would make buckets of taker orders).
- Empty values on 17 Sep: 80 of 417,600 rows, all ATOM, S01 and S02 and their mean beside, TRADES_HOLE for 20 minute ends after 21:30: a stretch of more than 60 s without a trade inside ATOM's 1,000 rows (about 18 minutes); seen_at_e_off has a value at all of them. No flag on the day.

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | File | Days read |
|---|---|---|
| trades, USDT contract | trades_<COIN>USDT_<day>.csv.gz | D; the last 3,000 rows of D-1 (a window of 1,000 trades early in D reaches into D-1); D-1 and D-2 for the thin state's base and carry |
| roster | knowledge/roster/ROSTER_<monday>.csv | the week of D |
| the moment e | given by the caller (a fire second) | |

Store: Expansion disk, volat_archive/pulled_20260910_eramap/tardis/binance-futures. No liquidation file is read for a value; the liquidation reader v6 gives only its alive and thin rule on the same trades files (SOURCE_SPEC_trades_V1).

**Outputs**, per setting:
- S01, S02: for each coin of the roster; S03: for the market. A value at each of the 1,440 minute ends of D (00:00 to 23:59) and at any moment the caller names: a share rounded to 4 decimals and written without trailing zeros, or empty with its reason.
- With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | B2, its readers and stamper, each with sha16 |
| source | every file read, each with sha16 |
| as_of | e |
| known_at | the latest arrival (local_timestamp) of the 1,000 trades counted; for S03 the latest of the coins counted; else e |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 60 s |
| stale | true when the value is empty because the feed went quiet or thin (TRADES_HOLE, THIN_FEED) |
| empty_reason | none, or the reason |

- Beside, switched off: at a fire, the fire-second read beside S02 and S03 (fire_second_off); S01 and S02 as the mean of the 20 bucket shares (mean_off, O-B2-2); S01 and S02 empty only when the coin is not seen at e (seen_at_e_off, O-B2-4); the coverage of S03 (coins seen).
- Empty reasons: NO_ROSTER, NO_FILE, SHORT_HISTORY, TRADES_HOLE, THIN_FEED, BAD_INPUT, ALL_COINS_EMPTY
- Flags: DUPLICATE_ROW, NO_RATE_BASE, BAD_INPUT
- New: SHORT_HISTORY, when D-1 and D hold fewer than 1,000 trades received by e (A1 has no window of trades). BAD_INPUT as a flag of S03 names a coin taken out by a bad row while others count (A1 rule 10). A1's USDC flag does not pass through (the trades are the USDT file's).

## 3. Where the information comes from, and how it is processed

**Source.** The trades stream, quoted word for word in SOURCE_SPEC_trades_V1.md:
- timestamp: "timestamp provided by exchange in microseconds since epoch - if exchange does not provide one local_timestamp value is used as a fallback" (Q-T3); local_timestamp: "message arrival timestamp in microseconds since epoch" (Q-T3);
- side: "liquidity taker side (aggressor), possible values: buy - liquidity taker was buying, sell - liquidity taker was selling, unknown - exchange did not provide that information" (Q-T3), mapped "side: binanceTrade.m ? 'sell' : 'buy'," (Q-N2);
- price: "trade price as provided by exchange" (Q-T3); amount: "trade amount as provided by exchange" (Q-T3), "amount: Number(binanceTrade.q)," (Q-N2); id: "trade id as provided by exchange" (Q-T3);
- a row is one trade of the trade channel, "return message.stream.endsWith('@trade')" (Q-N2); off-book trades are left out, "const isOffBookTrade = binanceTrade.X === 'INSURANCE_FUND' || binanceTrade.X === 'ADL' || binanceTrade.X === 'NA'" (Q-N3).

Rows only through prod_reader_trades_v1.py (exact dollars as integer units); alive and thin through prod_reader_liquidations_v6.py.

**Processing.** Each line is a requirement; its ruling is in brackets.
1. The window: the rows of D-1 and D stamped at or before e and received by e, in order of stamp and then of file line; the last 1,000 of them [the name 1000t; A1 rule 1, received by e]. A row received after e is not in it; the window then reaches one row further back [O2].
2. The buckets: the 1,000 rows in that order cut into 20 runs of 50 [the name 20b]. B = the dollars (price x amount, exact) of the buy rows of a bucket, S of the sell rows.
3. S01, S02 = (sum over the 20 buckets of |B - S|) / (sum of B + S), exact, rounded once to 4 decimals, half up [O-B2-2, ruled A]. Beside, switched off: the mean of the 20 shares |B - S| / (B + S) (mean_off).
4. A repeated row (an id seen before in its file) counts each time, flagged DUPLICATE_ROW [A1 rule 10].
5. A coin is seen at e when [A1 rule 5, on the trades files]: its trades file is there for every day the window reaches (D-1 when D holds fewer than 1,000 rows received by e, or the window's first row is stamped before 00:00); a trade stamped in [e - 60 s, e] and received by e [R6, O3]; its thin state at e off (the state of the last minute ended at or before e, rule C on the minute counts) [R8]; no bad row among the 1,000 rows [A1 rule 4]. A bad row has a side other than buy or sell, a price or amount missing, not a number, or 0 or below.
6. The window must be whole: when D-1 and D hold fewer than 1,000 rows received by e, the value is empty SHORT_HISTORY. The order of the reasons: NO_FILE, SHORT_HISTORY, TRADES_HOLE, THIN_FEED, BAD_INPUT [O4, O-B2-5].
7. The span: S01 and S02 are empty unless the coin was seen at every moment of [the first row's stamp, e]: alive at every moment and the thin state off in every minute from the last minute ended at or before the first stamp to the last minute ended at or before e [O-B2-4, ruled B, as A1 rule 9's B and B3 rule 6]. Beside, switched off: empty only when not seen at e (seen_at_e_off).
8. Coin value: empty with its reason when the coin is not seen; else the share (0 when every bucket is balanced).
9. S03 at e: over the roster coins whose S02 has a value, the number whose exact VPIN is 0.60 or more, divided by the number of those coins, rounded once to 4 decimals, half up [the record's one_sided_flow; A1 rule 8]. The coverage (the coins counted) is beside. When no coin has a value: empty with their common reason, else ALL_COINS_EMPTY; without a roster file every value is empty NO_ROSTER.
10. Flags of S03: the flags of the coins counted, and BAD_INPUT:<coin> for a coin taken out by a bad row while others count [A1 rule 10]. An empty value carries no flag [O8].
11. The thin state of D's minutes carries the state at the end of D-1; D-1's minutes are computed from D-1's start, off; no trades file on D-1: the base is missing, thin taken as off, flagged NO_RATE_BASE [A1 rules 5, 13; B3 rule 8].
12. At a fire, S02 and S03 give the last full minute; S01 the window as known at the fire second; the fire-second reads are beside S02 and S03 [A1 rule 12].
13. Roster and symbols as A1 rule 14; no roster file: NO_ROSTER [A1 rule 8].
14. Every file is checked against its expected sha16; a changed file stops the run [A1 rule 15].
15. known_at = the latest arrival of the rows counted (S03: the latest of the coins counted), else e; stale = true when the reason is TRADES_HOLE or THIN_FEED (S03: when every coin's reason is one of them).

**Open choices, ruled by the JUDGE (applied; for the owner).**
- O-B2-1 CUBE.vpin. A (applied): the same VPIN of 1,000 trades in 20 buckets, read at the minute end. B: another VPIN of the cube, whose window the record does not give.
- O-B2-2 the average over the buckets. A (applied): the dollars of the imbalances over the dollars of the buckets (the classic VPIN with buckets of equal volume reduces to it). B: the mean of the 20 bucket shares, beside as mean_off.
- O-B2-3 the unit of B and S. A (applied): dollars, the unit of every B producer. B: the coin amounts (not carried; over 1,000 trades the two differ by the price's move only).
- O-B2-4 a dead stretch inside the window. B (applied): empty unless seen through the window's span, as the owner ruled for A1's S07. A: seen at e only, beside as seen_at_e_off.
- O-B2-5 too few trades. A (applied): empty SHORT_HISTORY when D-1 and D hold fewer than 1,000. B: read D-2 and further back.

## 4. Edge cases

Each case is a small planted input and its exact answer, written as data in EDGES_B2_V3.tsv (the grammar of oracle_A1_v1.py with plant_B_v2.py's items: trade:<id>:<COIN>:<t>:<side>:<price>:<amount>[:<arrival>], tfile:<COIN>:<D|D-1>:<changed|empty20> and tspread:<COIN>:<from>:<to>:<every>:<side>:<price>:<amount>). Roster BTC and ETH unless said otherwise; times in seconds from the minute end m (12:00 unless m: is given); a coin answer is for BTC unless a coin is named. The background: each roster coin trades one buy of 100 dollars at every whole second of D-2, D-1 and D, received 50 ms later; so at a minute end the last 1,000 rows are the buys from -1,000 s to -1 s and VPIN is 1. A value is written rounded to 4 decimals, without trailing zeros (1, 0.5, 0.6667).

**Shared: the stream cases of A1's card, by A1's id, with B2's answers.** A1's E10 to E14, E18 to E20, E27, E34, E35, E41 to E45 and E52 are about A1's windows, sides, contracts and S07; B2's own cases below cover its window of trades, its buckets and its rounding. E8, E12, E17, E25, E29, E37 and E47 add nothing a case below does not hold for a count window.

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a trades file whose sha16 differs from the expected list | roster:BTC,ETH; tfile:BTC:D:changed | S01=REFUSED; S02=REFUSED; S03=REFUSED |
| E2 | a row of the window received 5 s after e | roster:BTC,ETH; trade:r1:BTC:-1.5:sell:200:5:5 | S01=1; S02=1; S03=1; beside S03:V-COV=2; stamps S02:known_at=-0.95 |
| E3 | a row received exactly at e | roster:BTC,ETH; trade:r1:BTC:-0.5:sell:200:5:0 | S02=0.9802; S03=1; beside S02:V-MEAN=0.9831; stamps S02:known_at=0 |
| E4 | the trades stopped 61 s before e | roster:BTC,ETH; trades:BTC:stop:-61 | S01=empty TRADES_HOLE; S02=empty TRADES_HOLE; S03=1; beside S03:V-COV=1; stamps S02:stale=true |
| E5 | every coin thin | roster:BTC,ETH; trades:BTC:thin; trades:ETH:thin | S02=empty TRADES_HOLE; S03=empty TRADES_HOLE; beside S02:V-SEEN_AT_E=EMPTY:THIN_FEED; stamps S03:stale=true |
| E6 | coins out for different reasons | roster:BTC,ETH; trades:BTC:none:D; trades:ETH:stop:-61 | S03=empty ALL_COINS_EMPTY; stamps S03:stale=false |
| E7 | 00:00: the 1,000 rows of D-1 | m:00:00; roster:BTC,ETH; trade:r1:BTC:-30.5:sell:200:5 | S02=0.9802 |
| E9 | known_at: the latest arrival counted | roster:BTC,ETH; trade:r1:BTC:-10.5:sell:200:5:-0.5 | S02=0.9802; stamps S02:known_at=-0.5,stale=false |
| E15 | a row of unknown side | roster:BTC,ETH; trade:r1:BTC:-4.5:unknown:200:5 | S02=empty BAD_INPUT; S03=1; flags S03=BAD_INPUT:BTC; beside S03:V-COV=1; stamps S02:stale=false |
| E16 | a row with no price on the only coin | roster:BTC; trade:r1:BTC:-4.5:sell::5 | S02=empty BAD_INPUT; S03=empty BAD_INPUT; stamps S03:stale=false |
| E21 | a 1000-symbol coin and a coin off the roster | roster:1000PEPE,ETH; trade:r1:1000PEPE:-10.5:sell:0.01:100000; trade:r2:SOL:-10.5:sell:200:5; coin 1000PEPE | S02=0.9802; stamps S02:known_at=-0.95 |
| E22 | trades stopped exactly 60 s before e | roster:BTC,ETH; trades:BTC:stop:-61; trades:ETH:stop:-60; coin ETH | S02=1; S03=1; beside S03:V-COV=1; stamps S02:known_at=-59.95 |
| E23 | a coin thin | roster:BTC,ETH; trades:BTC:thin | S02=empty TRADES_HOLE; beside S02:V-SEEN_AT_E=EMPTY:THIN_FEED; stamps S02:stale=true |
| E24 | thin, then 5 minutes in a row at 20% or more | roster:BTC,ETH; trades:BTC:ratios:0.005,0.3,0.3,0.3,0.3,0.3 | S01=empty TRADES_HOLE; S02=empty TRADES_HOLE; beside S02:V-SEEN_AT_E=1 |
| E26 | a trades file of 20 bytes on D | roster:BTC,ETH; tfile:BTC:D:empty20 | S02=empty TRADES_HOLE; stamps S02:stale=true |
| E28 | a quiet window: the background only | roster:BTC,ETH | S01=1; S02=1; S03=1; beside S02:V-MEAN=1 |
| E30 | no roster file | roster:none; trade:r1:BTC:-4.5:sell:200:5 | S01=empty NO_ROSTER; S02=empty NO_ROSTER; S03=empty NO_ROSTER |
| E31 | some coins seen, one out | roster:BTC,ETH,SOL; trades:SOL:stop:-61; tspread:ETH:-499.5:-0.5:1:sell:100:1 | S03=0.5; beside S03:V-COV=2 |
| E32 | a repeated row | roster:BTC,ETH; trade:d1:BTC:-10.5:sell:200:5; trade:d1:BTC:-10.5:sell:200:5 | S02=0.9607; S03=1; flags S02=DUPLICATE_ROW:BTC; S03=DUPLICATE_ROW:BTC |
| E33 | the coverage at a fire | roster:BTC,ETH; trades:ETH:stop:-61; at fire+30 | S03=1; beside S03:V-COV=1; S03:V-FIRE=1 |
| E36 | 00:00 with the trades file of D-1 missing | m:00:00; roster:BTC,ETH; trades:BTC:none:D-1 | S02=empty NO_FILE; stamps S02:stale=false |
| E38 | no trades file of D | roster:BTC,ETH; trades:BTC:none:D | S02=empty NO_FILE |
| E39 | flag conditions on a coin left out | roster:BTC,ETH; trades:BTC:lag:70; trade:d1:BTC:-10.5:sell:200:5:59; trade:d1:BTC:-10.5:sell:200:5:59 | S03=1; beside S03:V-COV=1 |
| E40 | flag conditions beside an empty value | roster:BTC; trades:BTC:lag:70 | S02=empty TRADES_HOLE; S03=empty TRADES_HOLE; stamps S03:stale=true |
| E46 | a fire exactly at a minute end | roster:BTC,ETH; trade:r1:BTC:-30.5:sell:200:5; at fire+0 | S01=0.9802; S02=0.9802; beside S02:V-FIRE=0.9802 |
| E50 | a full day | roster:BTC,ETH; day:full | S01=rows=1440; S02=rows=1440; S03=rows=1440 |
| E51 | no trades file on D-1: no rate base | roster:BTC,ETH; trades:BTC:none:D-1 | S02=1; S03=1; flags S02=NO_RATE_BASE:BTC; S03=NO_RATE_BASE:BTC |

**B2's own cases: every boundary of rules 1 to 15.**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E201 | alternating buys and sells of 100: balanced buckets | roster:BTC,ETH; tspread:BTC:-499.5:-0.5:1:sell:100:1 | S02=0; beside S02:V-MEAN=0 |
| E202 | sells of 300 between the buys | roster:BTC,ETH; tspread:BTC:-499.5:-0.5:1:sell:300:1 | S02=0.5 |
| E203 | the two averages differ | roster:BTC,ETH; tspread:BTC:-249.5:-0.5:1:sell:300:1 | S02=0.6667; beside S02:V-MEAN=0.75 |
| E204 | S03 at the floor: a VPIN of exactly 0.60 counts | roster:BTC,ETH,SOL; tspread:BTC:-499.5:-0.5:1:sell:400:1; tspread:ETH:-499.5:-0.5:1:sell:399:1 | S02=0.6; S03=0.6667; beside S03:V-COV=3 |
| E205 | just under the floor | roster:BTC,ETH,SOL; tspread:BTC:-499.5:-0.5:1:sell:400:1; tspread:ETH:-499.5:-0.5:1:sell:399:1; coin ETH | S02=0.5992 |
| E206 | fewer than 1,000 rows in D-1 and D | m:00:10; roster:BTC,ETH; tfile:BTC:D-1:empty20 | S02=empty SHORT_HISTORY; S03=1; beside S03:V-COV=1; stamps S02:stale=false |
| E207 | the window reaches a missing D-1 at 00:10 | m:00:10; roster:BTC,ETH; trades:BTC:none:D-1 | S02=empty NO_FILE |
| E208 | a dead stretch inside the 1,000 rows | roster:BTC,ETH; trades:BTC:gap:-400:-320 | S02=empty TRADES_HOLE; beside S02:V-SEEN_AT_E=1; stamps S02:stale=true |
| E209 | a bad row inside the 1,000, older than 60 s | roster:BTC,ETH; trade:x1:BTC:-500.5:sell::5 | S02=empty BAD_INPUT; beside S02:V-SEEN_AT_E=EMPTY:BAD_INPUT |
| E210 | a bad row just outside the 1,000 | roster:BTC,ETH; trade:x1:BTC:-1000.5:sell::5 | S02=1 |
| E211 | a fire 30 s after m with sells after m | roster:BTC,ETH; tspread:BTC:0.5:29.5:1:sell:100:1; at fire+30 | S01=0.94; S02=1; S03=1; beside S02:V-FIRE=0.94; S03:V-FIRE=1 |
| E212 | a thin minute inside the window, the feed alive throughout | roster:BTC; trades:BTC:ratios:0.005,0.3,0.3,0.3,0.3,0.3; trade:f1:BTC:-300:buy:100:1:-300 | S02=empty THIN_FEED; S03=empty THIN_FEED; beside S02:V-SEEN_AT_E=1; stamps S02:stale=true; S03:stale=true |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case of EDGES_B2_V3.tsv planted as real files (plant_B_v2.py) and run through prod_B2_v1.py: day() at m, at() at a fire | every target gives its exact answer, flags, stated stamps and variants; a changed file stops the run (REFUSED) |
| T2 Two readings | each case through oracle_B2_v2.py (edges_check_v10.py --selftest) | it equals the hand answer |
| T3 Real day | 17 Sep 2026: S01, S02 and their variants at every minute end for BTC, ETH and ATOM, against the independent reading run on the raw rows; S03 from those of every coin | every value equal, every difference explained |
| T4 Stamps and empties | every value of the day through stamp_rows | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | day() run twice | the same hash |
| T6 Scale | from T3 | the scale written into part 1 (the next edition) |

Breaks (step 3): rules of the producer broken in memory, each caught by T1.

**Results (4 Oct 2026, from code/).** The shell on the owner's computer stopped every call after about 20 s of work while other lanes loaded it (from 21:2x UTC), so T1, the breaks and the day were run in short calls (prove_chunk_B.py and day_chunk_B.py, work_Bt): the same planter, the same one() of prove_B2_v1.py and the producer's own day(), the coins run one call after another.

| Test | Result |
|---|---|
| T2 | edges_check_v10.py --selftest: ALL EXPECTATIONS HOLD; EDGES B2: 39 cases, 3 settings: PASS (5.5 s); again (4 Oct 23:18 UTC), edges_check_v10.py and edges_check_v14.py --card CARD_B2_V4.md --selftest: PASS (6.1 s and 5.5 s) |
| T1 | 39 cases planted and run through prod_B2_v1 (plants_B2/r1c, in short calls): PASS, 95.1 s of work; prove_B2_v1.py in one call was stopped by the shell. Again in one call (4 Oct 23:19 UTC): prove_B2_v1.py --root plants_B2_r2 --workers 3: 39 cases planted (14.4 s), PASS (33.0 s) |
| Breaks | 4 of 4 caught: rule 1 received by e dropped (3 failures, E2); rule 3 rounding cut instead of half up (3, E3 and E203); rule 9 the floor taken strictly (1, E204); rule 7 the span dropped (2, E208); the same counts again (4 Oct 23:20 UTC) |
| T3 | 17 Sep: S01, S02 and their variants of BTC, ETH and ATOM at every minute end against a recompute on the raw rows (t3_B2.py: real_tape_B.py, the window and buckets written apart): 25,920 coin-minutes, 0 differences; S03 and its coverage recomputed from the 48 coins' exact VPIN of the producer's coin results: 1,440 minutes, 0 differences. Again (4 Oct 23:23 UTC to 5 Oct 01:08 UTC): the 3 coins, 25,920 coin-minutes, 0 differences; S03 written apart from every coin's VPIN recomputed on its raw rows (t3_B2_mkt.py: the read() of t3_B2.py, one process per coin, ZEC through real_tape_lean2.py; the 1,000 rows at 00:00 checked to lie in the whole part of D-1, 9,206 rows or more for every coin): 1,440 market-minutes, 0 differences (value, flags, known_at, coverage, stale); S03 from 0.5625 to 1 |
| T4 | 417,600 rows stamped, 80 empty, 0 faults; the stamper refuses a value beside a reason, an empty value without one and a known_at after as_of (the same again, 4 Oct 23:21 UTC) |
| T5 | the day built twice (two folders of coin results): 018edb310ec5d9ab both; again, day() run twice in one call: 018edb310ec5d9ab and 018edb310ec5d9ab |
| Time | day(20260917): 417,600 rows; coin_job 17.9 to 22.7 s in one process over the 48 coins (summed over the calls); 145 source files; again in one call: 417,600 rows in 6.5 s with 3 workers |
| T6 | part 1, the scale |
