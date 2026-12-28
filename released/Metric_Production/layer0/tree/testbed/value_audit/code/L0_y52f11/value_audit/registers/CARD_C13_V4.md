# C13 minute_price: the card (edition 4)

**Edition 4 (CLK for the JUDGE, 7 Oct 2026; board spC; FOR CLK 11:41:44Z and 12:31:06Z, SPEED (2): the same values from less memory and less CPU)** = edition 3 (registers/CARD_C13_V3.md 31397049ec05cd5a) with only the producer edition and the day driver: code/prod_C13_v3.py 50cb8805e367d376 (= prod_C13_v2.py 391178e37f7f9c76) on code/pool_budget_v2.py 387efcfaa653891e, and the driver work_CLK/drivers/drive_l0b_C13_v3_day.py f1abd958a34c7fb1 (= the driver in force work_DB2/drivers_v1/drive_l0b_C13_v2_day.py 109a89a0ef430a51 with only the edition and day(..., budget_mb=5000), workers 8 as before). (1) book_at() reads D's pack, keeps of it only the rows standing at the points (t, arr, bid_px, ask_px there) and lets it go before D-1's is read (edition 3 of the producer held both); the columns the book rule never reads (bid_qty, ask_qty, why, dup) are dropped at read; (2) the trade arrays are let go once the trade rows are made; (3) the last row standing at each point is found without sorting the day: the least key from each row to the end of the file does not decrease, so the last row with its key at or before P is the last place where that least key is at or before P (the same row as the sort and running maximum of edition 2); (4) the coins run through pool_budget_v2 (heaviest first, at most 5,000 MB of expected peaks at once, one coin per process). No rule, case, setting or value changes: the rows written are edition 3's, byte for byte (part 5, edition 4's tests).

Producer C13: 7 metrics in 5 settings. Streams: trades (the price of the minute), book_ticker (the top of the book; quotes beside, switched off), through their proven readers. Status: defined, built and tested in one pass (steps 1 to 3, the JUDGE lane, 4 to 5 Oct 2026). Edition 2 (5 Oct 2026, the P1A lane for the JUDGE) = edition 1 with the owner's ruling 5 of 5 Oct 2026 (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100; DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, row 69, K): CUBE.tick_mid is kept with its recommended definition, the mid of the top in force at the minute end (S05, as O2 A applied it); no rule, setting, case or answer changes; the producer edition prod_C13_v2.py and the tests ran again (part 5). Built on it: C8 candle_anatomy, C9 range_register, C10 price_legs, C11 level_distance. No number in this card is measured: a number here is a window, a floor or a count that the brief, the stream specs or A1's card gives. Edition 3 (5 Oct 2026, the P1A lane for the JUDGE) = edition 2 with its results (part 5); no rule, setting, case or answer changed.

## 1. Purpose and meaning

**What it is.** The price level of one coin at a minute end e: the last, the highest and the lowest trade price of the 60 s ending at e (exchange time, received by e), whether that minute had no trade, and the middle of the best bid and the best ask in force at e. A price in USDT, exact as the file writes it.

**What it is used for.** Where the coin's price is at e, and how far it went inside the minute. It is the input every price producer reads: C8 the close, high and low of the minute and the close before (the candle); C9 the highs, lows and closes of the last 60, 120 and 240 minutes (the range); C10 the closes, highs and lows for the swings (the legs); C11 the day's and the prior day's highs and lows (the levels). The mid is the price of the book, known even in a minute without a trade.

**How to read it.**
- A price is never 0: a row whose price is 0 or below is a bad row. Empty = the coin was not seen at e; the reason says why. Never read empty as a price.
- high >= close >= low always (the close is one of the window's prices); high = low = close when the window holds one price.
- no trade 1: the coin was seen at e but the 60 s window holds no trade; close, high and low are then the last trade price before the window (carried). Since a coin is seen only with a trade stamped in [e - 60 s, e] (A1 rule 5), this happens only when that trade sits exactly at e - 60 s; a longer silence is empty TRADES_HOLE.
- The mid can differ from the close: a trade prints at the bid or at the ask, the mid lies between them.
- At a fire, every setting shows the last full minute (up to 60 s old); the window ending at the fire is beside, switched off.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)








**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.** The registry's blank is the scope; every metric is a coin's (the market values of C8 to C11 are made from these coin rows).

| Setting | Quantity | Stream | Window | Scope | Read at | Aggregate | Metrics |
|---|---|---|---|---|---|---|---|
| S01 | close | trades | 60 s | coin | minute end | the price of the window's last trade | m1_px, m5_px |
| S02 | high | trades | 60 s | coin | minute end | the highest price of the window | m1_hi |
| S03 | low | trades | 60 s | coin | minute end | the lowest price of the window | m1_lo |
| S04 | no trade | trades | 60 s | coin | minute end | 1 when the window holds no trade, 0 when it holds one | m1_no_trade |
| S05 | mid | book_ticker (quotes beside, off) | the row in force | coin | minute end | (best bid + best ask) / 2 | CUBE.mid, CUBE.tick_mid |

Notes: m5_px is M5's p_m, read from M1's store with no second computation (the brief): the same value as m1_px, so S01 holds both. CUBE.mid and CUBE.tick_mid: the brief gives them the same group, stream and cadence and no words that tell them apart: one setting (O2, RULED by the owner on 5 Oct 2026: CUBE.tick_mid kept, the mid of the top in force at the minute end, S05).

**The scale and the limits.** Filled by the test run (T6): no measured number is written in step 1.

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | File, read through | Days read |
|---|---|---|
| trades, USDT contract | trades_<COIN>USDT_<day>.csv.gz through prod_reader_trades_v1.py | D; D-1 for the window of 00:00 |
| the trades' seen rules (alive, thin) | the same trades files through prod_reader_liquidations_v7.py alive() and thin() (the trades reader's own note: the liquidation reader's proven rule) | D, D-1, D-2 (the thin base and its carry over midnight) |
| book_ticker | book_ticker_<COIN>USDT_<day>.csv.gz through prod_reader_book_ticker_v2.py | D; D-1 when no row of D stands at e (00:00) |
| quotes (the variant) | quotes_<COIN>USDT_<day>.csv.gz through prod_reader_quotes_v2.py | as book_ticker |
| roster | knowledge/roster/ROSTER_<monday>.csv | the week of D |
| the moment e | given by the caller (a fire second) | |

Store: Expansion disk, volat_archive/pulled_20260910_eramap/tardis/binance-futures. A BTC book_ticker day is 1.6 to 2.0 GB in memory: a real day runs on the runner, one coin per worker, D-1's book pack dropped before D's is loaded.

**Outputs**, per setting and per roster coin: a value at each of the 1,440 minute ends of D (00:00 to 23:59) and at any moment the caller names. A value is an exact decimal price (S01, S02, S03, S05) or 0 or 1 (S04), or empty with its reason. With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | C13, its readers and the stamper, each with sha16 |
| source | every file read, each with sha16 |
| as_of | e |
| known_at | S01 to S04: the latest arrival among the window's trades; with no trade in the window, the carried trade's arrival. S05: the arrival of the row in force. Empty: e |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 60 s (S01 to S04, the window); 30 s (S05, the readers' normal gap) |
| stale | true when the value is empty because a feed went quiet or thin (TRADES_HOLE, THIN_FEED, BOOK_HOLE) |
| empty_reason | none, or the reason |

- Beside, switched off: S05.quotes_off (the same rules on the quotes file, the JUDGE's ruling: book_ticker is the top of book for C13, quotes beside); at a fire, every setting's window ending at e (<setting>.fire_second_off; for S05 the row in force at e).
- Empty reasons: NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT, BOOK_HOLE.
- Flags: DUPLICATE_ROW, NO_RATE_BASE, SKIPPED_BAD_ROW.

A1's reasons and flags pass through with A1's meaning on the trades; BOOK_HOLE (the top of book silent over 30 s) and SKIPPED_BAD_ROW (a bad book row passed over) are new: A1 has no name for them.

## 3. Where the information comes from, and how it is processed

**Source.**
- trades (SOURCE_SPEC_trades_V1.md, Q-T3, Q-N2, Q-N3): one row is one trade of Binance's trade channel; timestamp = the trade time (exchange, microseconds), local_timestamp = the arrival at Tardis; price as the exchange gives it; side = the taker's (buy or sell). Off-book trades are not rows.
- book_ticker (SOURCE_SPEC_book_ticker_V2.md, Q-T2, Q-N1, Q-B1): one row is one message of Binance's bookTicker channel, the best bid and best ask, pushed on any change; timestamp = the message's event time E, local_timestamp = the arrival. A row is a state from its stamp to the next row's.
- quotes (SOURCE_SPEC_quotes_V2.md, the variant): the top of the book Tardis rebuilds from the depth stream, the same columns.
- The files are read only through prod_reader_trades_v1.py, prod_reader_liquidations_v7.py (alive and thin of the trades), prod_reader_book_ticker_v2.py and prod_reader_quotes_v2.py.

**Processing.** Each line is a requirement; its ruling is in brackets.
1. The trades window of e: the rows stamped after e - 60 s and up to e, in exchange time, and received by e [A1 rule 1, owner R1].
2. A trade's price is the file's decimal, exact (the reader's integer over 10^pp); nothing is rounded [the trades reader: exact].
3. S01 close: the price of the window's last row: the latest stamp; among rows of the same stamp, the later line of the file [SOURCE_SPEC_book_ticker_V2: inside one millisecond the file order is the only order; the same rule for trades].
4. S02 high and S03 low: the largest and the smallest price of the window's rows [the brief: m1_hi, m1_lo, the highest and lowest trade price inside the minute].
5. S04 no trade: 0 when the window holds a row; 1 when it holds none and the coin is seen (rule 6); then S01, S02 and S03 are the price of the last row stamped at or before e and received by e (rule 3's order) [the brief: M1's NO-TRADE, the price carried, low = high = close; OPEN O1].
6. A coin is seen at e when all four hold; else every trades setting is empty with the first failing reason, in this order [A1 rules 5 and 13, O4]:
   - NO_FILE: its trades file is there for D, and for D-1 when the window starts before 00:00 of D;
   - TRADES_HOLE: a trade stamped in [e - 60 s, e] was received by e (the liquidation reader's alive(); A1 R6, O3);
   - THIN_FEED: the thin state of the last full minute before e is off (the liquidation reader's thin(): it starts under 1% of the coin's usual minute count, the median of D-1, and ends after 5 minutes in a row at 20% or more; it carries over midnight; A1 R8);
   - BAD_INPUT: no bad row (side not buy or sell; price or amount missing, not a number, or 0 or below; a stamp missing) is stamped in the window and received by e (the trades reader's bad; A1 rule 4).
7. Flags of a trades value: DUPLICATE_ROW:<coin> when a row of the window has an id seen before in the file (the trades reader's dup; the price is unchanged by a repeat) [A1 R3]; NO_RATE_BASE:<coin> when the thin rule has no base (D-1's trades missing) [A1]. An empty value carries no flag [A1 O8].
8. known_at of S01 to S04: the latest arrival among the window's rows; with no row in the window, the carried row's arrival; an empty value: e [A1 S4].
9. S05 mid: the top in force at e is the last good row of the book_ticker file, in file order, stamped at or before e and received by e (the readers' in_force rule, the ruling that a row stands for a moment when it is stamped by it and received by it); the file of D, and the file of D-1 when no row of D stands at e (the day split is Tardis's: SOURCE_SPEC_book_snapshot_25_V2 OPEN B3 (a)) [the JUDGE's ruling O1 A of SOURCE_SPEC_book_ticker_V2].
10. mid = (best bid + best ask) / 2, exact (half a price unit is kept: 100.1 and 100.2 give 100.15).
11. S05 is empty with the first reason, in this order: NO_FILE (the book_ticker file of D is missing, or D-1's when rule 9 needs it); BOOK_HOLE (stale): no row stands at e, or the row in force was stamped more than 30 s before e (a silence over 30 s is a feed hole, never a quiet market: the readers' normal gap of 30 s, O2 A of both specs; the last top is never carried across it).
12. A bad book row (the reader's why 1 to 6: fields, stamp, not a number, not positive, an empty side, crossed) never stands; when a bad row stamped and received by e comes after the row in force in the file, the value is flagged SKIPPED_BAD_ROW:<coin> [SOURCE_SPEC_book_ticker_V2: the top at a moment is the last good row; O4 A].
13. known_at of S05: the arrival of the row in force; empty: e.
14. Beside, switched off: S05.quotes_off, rules 9 to 13 on the quotes file [the JUDGE's ruling: quotes beside, switched off].
15. The coins are those of the week's roster, read by their Binance symbols (1000PEPE stays 1000PEPE); a coin off the roster is ignored; without a roster file every value is empty NO_ROSTER [A1 rules 8, 14].
16. At a fire, every setting gives the last full minute; the window ending at the fire second is beside, switched off (<setting>.fire_second_off; for S05 the row in force at e) [A1 rule 12].
17. Every file is checked against its expected sha16; a changed file stops the run, and nothing is written [A1 rule 15].
18. The day call: every setting at each of the 1,440 minute ends of D, 00:00 to 23:59; the day runs to 24:00 [A1].

**OPEN choices** (the recommended one first, applied; the JUDGE rules in this lane):
- O1 A window with no trade. A (applied): the coin's seen state is A1's rule 5; seen with no trade in the window gives no trade 1 and the price carried from the last trade (M1's NO-TRADE), which can happen only for a trade stamped exactly at e - 60 s; any longer silence is empty TRADES_HOLE, stale (the trades spec: 81 s is the longest quiet silence on 5 days, 2,033 s the outage of 28 Jul: a carried price would cross it). B: M1's carry with no limit (the last trade price however old, no trade 1), which carries a price through the outage of 28 Jul.
- O2 CUBE.mid and CUBE.tick_mid. RULED by the owner, 5 Oct 2026 (ruling 5, DEFINITIONS_OWED_20261005 row 69): K, CUBE.tick_mid kept with the recommended definition, the mid of the top in force at the minute end (S05; its census old name mid_last_1m says the same). Before the ruling: A (applied): one setting, S05, the mid of the top in force; the brief gives both the same group, stream and cadence and no words that tell them apart, and the ruling makes book_ticker the one top for C13. B: tick_mid its own setting read at the fire second (the row in force at e); that is S05's fire_second_off beside, so no number is lost.
- O3 A bad book row. A (applied): the last good row stands, flagged SKIPPED_BAD_ROW (the stream spec's rule). B: the coin empty BAD_INPUT, as A1's rule 4 does for a window of rows. On the 6 scanned days no book row was bad (F3): the choice changes no value on them.

## 4. Edge cases

Each case is a small planted input and its exact answer (the grammar of code/plant_Q1_v1.py and code/oracle_C13_v1.py). Roster BTC and ETH, m = 12:00 of 21 Aug 2026, the answer for BTC, unless said otherwise; times are seconds before (-) or after the minute end m. The background of every roster coin: a trade every whole second at 100, received 50 ms late (the trade stamped at m is received after m and counts in no window); a book_ticker row and a quotes row every whole second, bid 99.95 and ask 100.05 (mid 100), received 2 ms late. So with nothing planted the window ending at m holds the 59 trades of -59 s to -1 s.

**Shared: the trades stream cases of A1's card, by id, with C13's answers** (A1's market cases E5, E6, E29, E31, E33, E44, its dollar and side cases E13, E14, E27, its USDC cases E18 to E20 and its S07 cases E41 to E43, E52 have no C13 setting):

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | BTC's trades file of D changed after the expected list | every setting REFUSED, nothing written |
| E2 | arrival | a trade at -0.5 s at 105, received 5 s after m | S01 100, S02 100 |
| E3 | arrival | the same trade received exactly at m | S01 105, S02 105, known_at 0 |
| E4 | coin not seen | BTC's trades stopped 61 s before m | S01 to S04 empty TRADES_HOLE, stale; S05 100 |
| E7 | midnight | at 00:00, a trade at 23:59:59.5 of D-1 at 105 | S01 105, S02 105, S03 100 |
| E8 | end of day | at 23:59 | S01 100: the day runs to 24:00 |
| E9 | known_at | a trade at -2 s at 100 received at -0.5 s | S01 100, known_at -0.5 |
| E12 | 60 s edges | trades at m - 60 s (90), just after (95) and at m (110, received at m) | S01 110, S02 110, S03 95: the first is out |
| E15 | unknown side | a trade of unknown side at -30 s | S01 empty BAD_INPUT, not stale |
| E16 | no price | a trade with no price at -30 s | S01 empty BAD_INPUT |
| E17 | negative amount | a trade of amount -1 at -30 s | S01 empty BAD_INPUT |
| E21 | roster | roster 1000PEPE and ETH; a 1000PEPE trade at -0.5 s at 0.01; a SOL trade (off the roster) | 1000PEPE S01 0.01, S02 100, S03 0.01; SOL ignored |
| E22 | last trade | ETH's trades stopped exactly 60 s before m | ETH S01 100, S04 1 (seen, no trade in the window, the price carried), known_at -59.95 |
| E23 | thin | BTC thin | S01 empty THIN_FEED, stale |
| E24 | thin ends | 5 minutes in a row at 20% or more | S01 100 |
| E25 | thin goes on | 4 minutes at 20% or more | S01 empty THIN_FEED |
| E26 | files | BTC's trades file of D missing | S01 to S04 empty NO_FILE, not stale; S05 100 |
| E26a | files | ETH's trades file of D a 20-byte empty gzip | ETH S01 empty TRADES_HOLE |
| E28 | quiet | nothing planted | S01 100, S02 100, S03 100, S04 0, S05 100; known_at -0.95 (S01) and -0.998 (S05) |
| E30 | no roster | no roster file | every setting empty NO_ROSTER |
| E32 | repeated row | the same trade (one id) twice at -30 s at 101 | S01 100, S02 101, S03 100, S04 0, each flagged DUPLICATE_ROW:BTC |
| E36 | midnight file | at 00:00, BTC's trades file of D-1 missing | S01 empty NO_FILE |
| E37 | thin over midnight | thin from 23:56 of D-1 | S01 still empty THIN_FEED at 00:00 |
| E38 | order of reasons | no trade in the last minute while thin | S01 empty TRADES_HOLE |
| E40 | flags of an empty value | a repeated row and a bad row in the window | S01 empty BAD_INPUT, no flag |
| E48 | stale | BTC's trades stopped 120 s before m | S01 empty TRADES_HOLE, stale true |
| E50 | a full day | a whole day | 1,440 rows of S01 and of S05 |
| E51 | no rate base | no trades file on D-1 | S01 100, flagged NO_RATE_BASE:BTC |

**C13's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E61 | close, high, low | trades at -40 s (103), -30 s (99), -0.5 s (101) | S01 101, S02 103, S03 99, S04 0 |
| E62 | one stamp | two trades at -0.5 s, 101 then 102 | S01 102: the later line |
| E63 | both sides | a taker sell at -0.5 s at 98 | S01 98, S03 98 |
| E64 | exact | a trade at -0.5 s at 100.0001 | S01 100.0001, S02 100.0001 |
| E65 | one trade | no trade stamped between -60 s and -0.5 s but one at -30 s at 102 | S01 102, S02 102, S03 102 |
| E66 | bad row before the window | a trade of unknown side at -61 s | S01 100 |
| E67 | bad row received late | a trade of unknown side at -30 s received at +5 s | S01 100 |
| E68 | order of reasons | thin and a bad row in the window | S01 empty THIN_FEED |
| E69 | off the roster | a SOL trade at -0.5 s | no SOL row |
| E70 | the mid | a book row at -0.5 s, bid 101, ask 101.1 | S05 101.05, known_at -0.5 |
| E71 | book arrival | the same row received at +0.5 s | S05 100 |
| E72 | book arrival | the same row received exactly at m | S05 101.05, known_at 0 |
| E73 | 30 s edge | book rows stop at -31 s; a row at -30 s | S05 101.05 |
| E74 | 30 s edge | book rows stop at -31 s; a row at -30.000001 s | S05 empty BOOK_HOLE, stale |
| E75 | book file | BTC's book_ticker file of D missing | S05 empty NO_FILE, not stale; S01 100 |
| E76 | book at 00:00 | at 00:00, a book row at 23:59:59.5 of D-1, bid 101, ask 101.1 | S05 101.05 (D-1's file) |
| E77 | book at 00:00 | at 00:00, BTC's book_ticker file of D-1 missing | S05 empty NO_FILE |
| E78 | stamped D-1, received D | at 00:00, a book row stamped 2 ms before 00:00, received 22 ms after | S05 100 (not received by 00:00), known_at -0.998 |
| E79 | the same at a fire | the same row, a fire 30 ms after 00:00 | S05 100; the row in force at the fire, beside: 101.05 |
| E80 | bad book row | a crossed row at -0.5 s (bid 101, ask 100) | S05 100, flagged SKIPPED_BAD_ROW:BTC |
| E81 | empty book file | BTC's book_ticker file of D a 20-byte empty gzip | S05 empty BOOK_HOLE |
| E82 | half unit | a book row at -0.5 s, bid 100.1, ask 100.2 | S05 100.15 |
| E83 | quotes beside | a quotes row at -0.5 s, bid 101, ask 101.1 | S05 100; quotes beside 101.05 |
| E84 | quotes missing | BTC's quotes file of D missing | S05 100; quotes beside empty NO_FILE |
| E85 | at a fire | a fire 30 s after m; a trade at +29.5 s at 104 and a book row at +29.5 s (104, 104.1) | S01 100, S02 100, S05 100; beside, the window ending at the fire: S01 104, S02 104, S05 104.05 |
| E86 | two calls | a fire exactly at m | S01 100; beside 100 |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as real files (code/plant_Q1_v1.py, a new folder per run on the SSD), run through prod_C13_v2.py (edition 1: prod_C13_v1.py): day() for a case read at m, at() for a case read at a fire | every setting the case is about gives its exact answer, flags, stated stamps and stated variants; a changed file stops the run |
| T2 Two readings | each case through the independent reading code/oracle_C13_v4.py (edition 1: oracle_C13_v1.py to v3; edges_check_v14.py --card, before building) | it equals the hand answer |
| T3 Real day | 17 Sep 2026, 3 coins (BTC, ETH and the roster's last coin), every setting and S05.quotes_off at every minute end | every value equals the independent reading run on the day's rows (oracle_C13_v4.py, the same coin_day as oracle_C13_v2.py, plain loops over the readers' packs, on the runner); every difference explained to the row |
| T4 Stamps and empties | every value of T3 | the 8 stamps filled; empty never 0; known_at never after as_of; the stamper refuses a value beside a reason and a known_at after as_of |
| T5 Same bytes | day() of 17 Sep run twice | the same hash |
| T6 Levels | from T3 | the scale written into part 1 (a later edition) |

**Results of edition 1 (the JUDGE lane, 5 Oct 2026; NIGHT_LOG_20261004.md 03:25, jobs 5008 and 5054):** EDGES 54 cases PASS with the self-test, T1 PASS, breaks each failing, T3 17 Sep BTC, ETH, PENGU 0 differences, T4 0 faults, T5 142625ef4079a3fe twice (the l0b 17 Sep build EQUAL to it, job 5092).

**Results of edition 2 (5 Oct 2026, the P1A lane; runner job 5984; prod_C13_v2.py 391178e37f7f9c76, oracle_C13_v4.py 3c094c8f9c50ff4a, prove_C13_v3.py 9453d0fd962be7a8, SETTINGS_C13_V1.tsv and EDGES_C13_V1.tsv unchanged).**
- T2: edges_check_v14.py --producer C13 --tag C13 --card ../registers/CARD_C13_V2.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES C13: 54 cases, 5 settings: PASS (127.3 s).
- T1: 54 cases planted (27.5 s) and run through prod_C13_v2 from EDGES_C13_V1.tsv: PASS (49.4 s, 8 workers).
- Breaks (prove_C13_v3 --reuse --break, in the parent and in every worker through the pool initializer): 5 of 5 caught: window_start 3 differences in 3 cases; received_by 18 in 14; book_30s 3 in 1; book_stamped 16 in 12; reason_order 7 in 4.
- T3 17 Sep: BTC, ETH, PENGU, every setting and S05.quotes_off at the 1,440 minute ends against oracle_C13_v4.coin_day: 25,920 values, 0 differences.
- T4: 414,720 rows stamped, 0 faults; the stamper refused 2 of 2 planted faults.
- T5: day() twice: 142625ef4079a3fe and 142625ef4079a3fe: the same, and the same as prod_C13_v1's T5 (no value changed); day() 84.0 s, the second run 59.3 s (8 workers).
- Built: 20260917 by job 6005, EQUAL to the T5 (file a1fecbd6fd5b2f78); 20260720 by job 6006, NO_T5 (hash 5991b56fca340080; 432,000 rows, 50 coins; file e93a5e1862461d19; a second run gave the same text, 093f4ce6c9d922ef). The prod_C13_v1 files are in <D>/_superseded.

## Edition 4: its tests (CLK, 7 Oct 2026)

- T1 (the edition against the one before, the same rows): job 8958 (c13_t1_v4.py 270cb42e04f397cf): book_at() on 9 planted pairs of days (D only; D-1 needed; D-1 missing; D missing; a bad row after the row in force; a bad row of D only while D-1 is read; a row over 30 s old; D's pack empty; two price scales) and coin_job() of TRX and SOL on 21 Jul (1,440 trade and 1,440 book rows each): prod_C13_v3 = prod_C13_v2; BTC 21 Jul: outputs equal (jobs 8940, 8951), one-coin peak 6,016 -> 3,400 MB, 7.6 -> 5.0 s.
- T2 (planted breaks caught): job 8958: D-1's values read from D's rows; the bad row of D left out of D-1's skipped; the row at the point's own moment left out: 3 of 3.
- T3 (the values): no value changes: T5 below gives the bodies of the final parts byte for byte (19 Jul r6 and 20 Jul r7, built by prod_C13_v2, whose T3 passed: 17 Sep, BTC, ETH, PENGU, 25,920 values, 0 differences, job 5984).
- T4 (stamps): job 9008: every row of both T5 files through prod_C13_v3's stamp_rows(): 319,680 rows stamped, 0 refused, each day.
- T5 (byte-identical to the final parts): job 8999 (t5_speed_v3.py f2dd6fea63685414: day(D, workers=8, budget_mb=5000), the build's packs (trades_v1 from packs_l0b_fill), written by l0b_write_v2, the banner line apart): 19 Jul f6419791fbf9d4c2 = volat_l0b/20260719_r6/C13.tsv.gz (319,681 lines), cpu 38.2 s, day() 18.1 s, peak of the process and its children 3,177 MB; 20 Jul 26fd9e45c5e22f0c = volat_l0b/20260720_r7/C13.tsv.gz, cpu 50.4 s, day() 38.0 s, peak 4,033 MB (pool 8834 on 21 Jul: 20.3 GB). The T5 files: work_CLK/speed/t5_8999/20260719/C13.tsv.gz and 20260720/C13.tsv.gz.

INSTALL PASS C13 prod_C13_v3.py 50cb8805e367d376 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 8958,8999,9008
