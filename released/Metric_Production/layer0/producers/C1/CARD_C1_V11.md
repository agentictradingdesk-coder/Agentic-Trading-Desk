# C1 price_return: the card (edition 11)

**Edition 11 (CLK for the JUDGE, 7 Oct 2026; board spC; FOR CLK 12:31:06Z and 13:23:53Z SPEED: the same values from less memory)** = edition 10 (registers/CARD_C1_V10.md 077783317358d419) with only the producer edition and the day driver: code/prod_C1_v5.py 0164fa25868ba78e (= prod_C1_v4.py cea2f4525d925542 with (1) day(..., budget_mb) on code/pool_budget_v2.py 387efcfaa653891e: heaviest first, at most 3,000 MB of expected peaks at once, one coin per process; (2) day() making its rows with _rows_free, which lets each coin's own results go once their rows are made (the market's results kept for the market rows); _rows unchanged for C5 and C2) and the driver work_CLK/drivers/drive_l0b_C1_v5.py bef782f3ab07cb4e (= the driver in force drive_l0b_C1_v4.py a91ab87083f7c5ec with only the edition and budget_mb=3000; 8 workers as before). No rule, case, setting or value changes: the rows written are edition 10's, byte for byte. C2, which reads C1's parts by a list of editions, reads every installed edition from its edition 7 (installed with this one).


Edition 10 (CLK for the JUDGE, 6 Oct 2026, board p4; ruling 3 B, confirmed 17:10Z, 1j): rule 18, the clock: S01 and S08 every 5 s (S08, a 10 s window, at 5 s: the JUDGE, 5 Oct 2026, Q3), S02 and S09 every 30 s, each with its quotes variant, the rest at the minute ends as before (SETTINGS_C1_V3.tsv, column step_s; the list of record registers/METRIC_CLOCK_FIFTHS_V1.tsv b2fe2847661005db); the value at a step is the setting's value at that moment, the window ending there; the rows at the minute ends do not change; producer prod_C1_v4.py; the 12 cases E78 to E89. Editions 9 and before follow.

**Edition 9 (WIN, 5 Oct 2026)** = edition 8 (CARD_C1_V8.md 5da75bc05e549d81) with the start of runner job 6590 written right (13:43:46Z, its log's first line; edition 8 wrote 13:39Z); nothing else changed.

**Edition 8 (WIN, 5 Oct 2026)** = edition 7 (CARD_C1_V7.md c289e01e1fa79a70) with the results of edition 7's tests at the end of part 5; no rule, setting, case or answer changed.

**Edition 7 (WIN, the JUDGE lane, 5 Oct 2026)** = edition 6 (CARD_C1_V6.md, the P1A lane) on the owner's WORDS ruling of 5 Oct 2026 (OWNER_RULINGS_20261005_WORDS_V1.md 8f355683a386ff06, step 2, family 33 ALARM-KIND, ruled by the JUDGE 11:48Z; beside, switched off, "the engine's flow.ret_60s"; BURST when abs(g_ret_60s) >= 0.0025, the owner's number, read by WORDS). New: setting S25 (part 1; SETTINGS_C1_V2.tsv eaa2f915fdab6d22), its unit frac and the variant S25.engine_off (part 2), rules 16 and 17 (part 3), cases E67 to E77 and S25's answer in E1 and E28 (part 4), the edition 7 tests (part 5). No other rule, setting, case or answer changed. Producer code/prod_C1_v3.py, reading code/oracle_C1_v6.py, prover code/prove_C1_v4.py, planter code/plant_Q2_v3.py (plant_Q2_v2 and the engine's fire log, item eng), cases registers/EDGES_C1_V3.tsv (63 cases). The results of edition 7's tests are written by the test step into the next edition (CARD_C1_V8).

Producer C1: 23 metrics in 24 settings (S14 has no metric of its own: it serves C5's disp_24h). Stream: book_ticker (Binance USDT-margined futures, the top of the book through Tardis), with the quotes stream beside, switched off (the JUDGE's ruling, SOURCE_SPEC_book_ticker_V2 O1 A). Status: built and tested (steps 2 and 3, 5 Oct 2026; the results at the end of part 5). Edition 5 (5 Oct 2026, the P1A lane for the JUDGE) = edition 4 with the owner's ruling 5 of 5 Oct 2026 (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100; DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, rows 59 and 60, K): N.mid_slope_10s_bps and N.mid_slope_30s_bps are kept with the recommended definition, the mid's return over the last 10 s and the last 30 s in basis points (S08, S09, as O4 A applied it); no rule, setting, case or answer changes; the producer edition prod_C1_v2.py and the tests ran again (part 5). Edition 4 = edition 3 with its T2 line said exactly; edition 3 = edition 2 with the results; no rule and no case changed. Edition 2 (5 Oct 2026) = edition 1 with one sentence in part 4: the EDGES file writes an answer without its trailing zeros (the checker's self-test plants a wrong whole number); no rule and no answer changed. Written 4 to 5 Oct 2026 by the Q2 lane for the JUDGE. PAPER F258. Edition 6 (5 Oct 2026, the P1A lane for the JUDGE) = edition 5 with its results (part 5); no rule, setting, case or answer changed.

## 1. Purpose and meaning

**What it is.** How far a price moved: the return of a coin's mid price (the middle of the best bid and the best ask) over a window ending at a moment e, for one coin, for BTC, or for the market (the middle value over the week's roster coins), in percent (two settings in basis points). Plus is up, minus is down.

**What it is used for.** Where the price stands against a moment before: has the coin already run, is BTC moving, is the whole market drifting. Built on it: C2 relative_return (a coin against BTC or the basket) and C5 market_breadth (the share of coins moving one way).

**How to read it.**
- 0 = the mid at e equals the mid at the window's start (no move). Empty = a price at one end is not known; the reason says why. Never read empty as 0.
- 1 = the mid rose 1 percent over the window; -1 fell 1 percent. A bps setting: 100 = 1 percent.
- The day settings (S07, S21) start at 00:00 UTC: at the minute end 00:00 the window is empty and the value is 0.
- A coin's move is its own scale: compare it with BTC (S15 to S21) and the market (S22 to S24) at the same window, which C2 does.
- At a fire, a minute-end setting shows the last full minute (up to 60 s old); a fire-second setting shows the window ending at the fire.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)













**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.** Price: the mid of the top of the book. Window: the return from e - W to e (day: from 00:00 UTC of the day of e). Unit: pct = percent, rounded to 6 decimals; bps = basis points, rounded to 4 decimals (both 10^-8 of the price, rule 8).

| Setting | Scope | Window | Read at | Unit | Metrics |
|---|---|---|---|---|---|
| S01 | coin | 5 s | fire second | pct | EF.ef_ret_5s |
| S02 | coin | 30 s | fire second | pct | EF.ef_ret_30s |
| S03 | coin | 120 s | fire second | pct | EF.ef_ret_120s |
| S04 | coin | 15 min | fire second | pct | EF.ef_ret_15m |
| S05 | coin | 30 min | fire second | pct | EF.ef_ret_30m |
| S06 | coin | 60 min | fire second | pct | EF.ef_ret_60m |
| S07 | coin | day (from 00:00 UTC) | fire second | pct | EF.ef_day_chg (O5) |
| S08 | coin | 10 s | minute end | bps | N.mid_slope_10s_bps (O4, ruled K) |
| S09 | coin | 30 s | minute end | bps | N.mid_slope_30s_bps (O4, ruled K) |
| S10 | coin | 60 s | minute end | pct | CUBE.ret_60s |
| S11 | coin | 300 s | minute end | pct | CUBE.ret_300s; serves C5 (5 min) |
| S12 | coin | 15 min | minute end | pct | F.own_ret15_pct; serves C2, C5 |
| S13 | coin | 60 min | minute end | pct | F.own_ret60_pct; serves C2, C5 |
| S14 | coin | 24 h | minute end | pct | none: serves C5 (disp_24h) |
| S15 | BTC | 60 s | fire second | pct | EF.ef_btc_lead60 (O6) |
| S16 | BTC | 15 min | minute end | pct | btc_15m |
| S17 | BTC | 30 min | minute end | pct | btc_30m |
| S18 | BTC | 1 h | minute end | pct | btc_1h; serves C2 |
| S19 | BTC | 3 h | minute end | pct | btc_3h |
| S20 | BTC | 6 h | minute end | pct | btc_6h |
| S21 | BTC | day (from 00:00 UTC) | minute end | pct | btc_day |
| S22 | market median | 300 s | fire second | pct | EF.ef_drift_5m |
| S23 | market median | 15 min | fire second | pct | EF.ef_drift_15m |
| S24 | market median | 30 min | fire second | pct | EF.ef_drift_30m |
| S25 | coin | 60 s | fire second | frac | g_ret_60s (WORDS ALARM-KIND; edition 7) |

Read at: the EF metrics are the engine's fire-second readings, as A1's EF metrics; the CUBE, F and N metrics and the BTC words are minute-end readings, as A1's minute columns and the BTC words' own definitions ("read at the last minute boundary"); O9.

**The scale (measured from raw).** Filled by the test run (T6): no measured number is written in step 1.

**Limits (measured).** Filled by the test run (T6). Known from the stream doc: on 28 Jul the book_ticker stream has 35 outages, 5,908 s in all (SOURCE_SPEC_book_ticker_V2 F8): the minutes inside them are empty BOOK_HOLE, not 0.

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | File | Days read |
|---|---|---|
| book_ticker, the top of the book | book_ticker_<SYMBOL>_<YYYY-MM-DD>.csv.gz, through code/prod_reader_book_ticker_v2.py | D; D-1 when a window starts before 00:00 of D or a read in the first 30 s of D finds no row of D in force; D-2 when rule 2 falls back from a moment of D-1 (in practice only S14 at the minute end 00:00: its start is 00:00:00 of D-1, rule 3) |
| quotes (the variant beside, switched off) | quotes_<SYMBOL>_<YYYY-MM-DD>.csv.gz, through code/prod_reader_quotes_v2.py | the same days |
| roster | knowledge/roster/ROSTER_<monday>.csv | the week of D (coin and market settings; the BTC settings read BTCUSDT whatever the roster, rule 10) |
| the moment e | given by the caller (a fire second) | |

Store: Expansion disk, volat_archive/pulled_20260910_eramap/tardis/binance-futures. Packs: the readers' own (packs/book_ticker_v2, packs/quotes_v2); a store that is not the archive keeps its packs inside itself (<store>/_packs), so planted files never touch the archive's packs.

**Outputs**, per setting:
- For each roster coin (scope coin), for BTC (scope BTC) or for the market (scope market median): a value at each step of the setting's clock in D (rule 18: S01 and S08 every 5 s, 17,280 a day; S02 and S09 every 30 s, 2,880 a day; every other setting at the 1,440 minute ends, 00:00 to 23:59), and at any moment the caller names. A value is a decimal number (pct: 6 decimals; bps: 4 decimals), or empty with its reason.
- A row is (coin, BTC or MARKET; as_of; value or None; known_at; stale; empty_reason; flags).
- With every value, the 8 stamps:

| Stamp | Content |
|---|---|
| producer | C1, its two readers and the stamper, each with sha16 |
| source | every file read, each with sha16 |
| as_of | e |
| known_at | the later arrival of the two rows the value uses (the top at e and the top at the window's start); the market: the latest over the coins counted; empty: e |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 30 s (the stream's normal gap, rule 4) |
| stale | true when the value is empty BOOK_HOLE (the feed went quiet); the market: when every coin left out is BOOK_HOLE |
| empty_reason | none, or the reason |

- Beside, switched off: the same setting read from the quotes stream ('.quotes_off', the JUDGE's ruling); at a fire, the window ending at the fire for a minute-end setting ('.fire_second_off'); for the market, the strict median ('.strict_off', empty unless every roster coin has a value) and the coverage ('.coverage', the coins counted).
- Edition 7: S25 is a fraction (unit frac: 1 = the mid doubled, 0.01 = up 1 percent), 8 decimals (10^-8 of the price, as 6 of a percent); a fire-second setting like S01 to S07: in day() at the 1,440 minute ends (the 60 s ending at each), in at() the 60 s ending at e; S25.quotes_off beside as every setting. Beside, switched off, in at() only (a read at a fire): S25.engine_off, the engine's own flow.ret_60s of the coin's fire at e, as the engine file writes it, unrounded (rule 17). Its empty reasons, S25.engine_off only: NO_FILE (no engine file for e's day), NO_FIRE (no CUSUM EXHAUSTION row of the coin at e), NO_FIELD (no such row carries flow.ret_60s: the W30 and W40 rows carry no flow block); never stale; known_at e.
- Empty reasons: NO_ROSTER, NO_FILE, BOOK_HOLE, ALL_COINS_EMPTY.
- Flags: none. (A1's flags name liquidation rows; no rule of C1 counts a row a flag could name: a bad row never stands, rule 2, and a repeated row is the same top.)

## 3. Where the information comes from, and how it is processed

**Source.** Tardis CSV files of Binance USDT-margined futures, book_ticker_<SYMBOL>_<YYYY-MM-DD>.csv.gz (quoted word for word in SOURCE_SPEC_book_ticker_V2.md):
- a row is one message of Binance's bookTicker channel: the best bid and the best ask, each a price in USDT and the amount resting at it (Q-B1, Q-T2, Q-N1);
- timestamp = the message's event time E, in microseconds; local_timestamp = its arrival at Tardis (Q-T2, Q-N1);
- many rows share a millisecond; inside one, the file order is the only order (F1); the file of a day reads as cut by arrival (F4).

The files are read only through prod_reader_book_ticker_v2.py (the quotes variant through prod_reader_quotes_v2.py, the same columns and rules). The roster as A1 (knowledge/roster/ROSTER_<monday>.csv).

**Processing.** Each line is a requirement; its ruling is in brackets.
1. The price at a moment tau is the mid of the top standing at tau: (best bid + best ask) / 2, exact [the brief: price mid; the JUDGE's ruling O1 A of SOURCE_SPEC_book_ticker_V2: book_ticker is the top of book for C1].
2. The row standing at tau is the last good row, in file order, of the file of tau's day that is stamped at or before tau and received by tau; when no row of that file stands, the last good row of the file of the day before that is stamped at or before tau and received by tau. A bad row (the reader's why 1 to 6: fields, stamp, not a number, not positive, an empty side, crossed) never stands; no flag is written for it (O8) [the readers' in_force rule: a row stands for a moment when it is stamped by it and received by it; SOURCE_SPEC_book_ticker_V2 F4, O4 A, O5 A].
3. The window of a setting ending at e starts at s = e - W. A day window (S07, S21) starts at 00:00:00 UTC of e's day: at the minute end 00:00, s = e. S14 starts at e - 86,400 s: at the minute end 00:00 of D that is 00:00:00 of D-1, whose top rule 2 reads from D-2's file when no row of D-1's file stands then (O5).
4. A top is known at tau when the row standing at tau was stamped no more than 30 s before tau (tau - stamp at most 30 s); else, or when no row stands, it is unknown: BOOK_HOLE, stale. The last top is never carried across a silence over 30 s [SOURCE_SPEC_book_ticker_V2 O2 A, F7, F8: a silence over 30 s is a feed hole, never a quiet market] (O3).
5. A file rule 2 must read that is missing (no file, or only a .part file) makes the end it serves NO_FILE. The value's reason is the first, in the order NO_FILE, BOOK_HOLE, that holds at e or at s.
6. The return: (mid(s) to mid(e)) = (mid(e) / mid(s) - 1) x 100 percent, or x 10,000 basis points (S08, S09), exact. Plus is up, minus is down.
7. A coin value: the return when the tops at s and at e are both known; else empty with rule 5's reason, never 0.
8. Rounding: once, at the end: percent to 6 decimals, basis points to 4 decimals (both 10^-8 of the price), a tie away from 0 (half up); a value that rounds to 0 is 0, never -0 (O10).
9. The market (S22 to S24): the median of the exact coin returns of the roster coins with a value (the middle one of the sorted returns; with an even count, the mean of the two middle ones), rounded once (rule 8); the coverage beside (the coins counted). When no coin has a value: empty with their common reason, else ALL_COINS_EMPTY; stale when every coin left out is BOOK_HOLE. BTC counts like any roster coin (O2, O7) [A1 rule 8].
10. Scope BTC (S15 to S21): the symbol BTCUSDT, whatever the roster (on it or not, with or without a roster file) (O11).
11. The coins of the coin and market settings: the week's roster, read by their Binance symbols (1000PEPE stays 1000PEPE); a coin off the roster is ignored. Without a roster file every coin and market setting is empty NO_ROSTER, not stale [A1 rules 8, 14].
12. At a fire: a minute-end setting gives the last full minute (the minute end at or before the fire), with the window ending at the fire beside (<setting>.fire_second_off); a fire-second setting's window ends at the fire second [A1 rule 12].
13. known_at: the later arrival of the two rows the value uses (the rows standing at s and at e); the market: the latest over the coins counted; an empty value: e. as_of = e; at a fire, age_at_entry = the fire less as_of.
14. Beside, switched off: <setting>.quotes_off (rules 1 to 13 on the quotes files, the JUDGE's ruling); the market's .strict_off (empty unless every roster coin has a value: then their common reason, else ALL_COINS_EMPTY) and .coverage [A1 O1].
15. Every file is checked against its expected sha16; a changed file stops the run, and nothing is written [A1 rule 15].
16. S25 (g_ret_60s, edition 7): the coin's return over the 60 s ending at e as a fraction, mid(e) / mid(e - 60 s) - 1, exact (rule 6 with x 1), rounded once to 8 decimals, a tie away from 0, never -0 (rule 8); the mid, its standing row, its age and its reasons by rules 1 to 5 and 7; a fire-second setting (rule 12): at a fire its window ends at the fire second; in day() at each minute end (as S01 to S07); known_at by rule 13; S25.quotes_off by rule 14. [the JUDGE, ruled by the owner 5 Oct 2026 11:48Z and 11:51Z, WORDS family 33 ALARM-KIND]
17. Beside, switched off, S25.engine_off, given by at() only: the engine's flow.ret_60s of the coin's fire at e, the number as the engine file writes it (unrounded). The engine rows of e's UTC day are read only through code/prod_reader_fire_list_v1.py (its pack 'engine': layer2_fires_<D>.jsonl, else .jsonl.gz, checked against the expected sha16, rule 15); the rows counted: trigger_type CUSUM, CUSUM_W30 or CUSUM_W40, mode EXHAUSTION, neither bad nor repeated, of the coin, stamped exactly at e (and of the fid the caller names, when it names one); the value is the flow.ret_60s of the first of them in file order whose flow block holds it. No engine file for e's day: empty NO_FILE; no row counted: empty NO_FIRE; none of them carries flow.ret_60s: empty NO_FIELD (the engine writes the flow block on its base CUSUM rows only: 52 of 52 base rows of 20 Jul hold it, 0 of 63 W30 and W40 rows). known_at = e (a trigger is known at its t: the fire list spec A1); never stale. [ beside, switched off]
18. The clock (edition 10; ruling 3 B, confirmed 17:10Z, 1j; the list of record registers/METRIC_CLOCK_FIFTHS_V1.tsv b2fe2847661005db). day(D) gives each setting at every step of its own clock (SETTINGS_C1_V3.tsv, step_s): S01 and S08 every 5 s, the 17,280 moments 00:00:00, 00:00:05, ..., 23:59:55 of D; S02 and S09 every 30 s, the 2,880 moments 00:00:00, 00:00:30, ..., 23:59:30; every other setting at the 1,440 minute ends. At a step P the value is the setting's value with the window ending at P (rules 1 to 8 and 13 with e = P), for the minute-end settings S08 and S09 too; its stamps are those of a minute-end row (as_of P, known_at the later arrival of the two tops, stale by rule 4 at P). Each quotes variant follows its base's clock (the JUDGE, 5 Oct 2026, Q4). Every minute end is a step of every clock: the row there is the row of edition 9. The read at a moment (rule 12) does not change; at a step it gives the day row of a fire-second setting (E89). A setting gives no row between its own steps (E85).

BOOK_HOLE is new: A1 has no name for a top of book silent over 30 s (C13's card uses the same name for the same condition).

**OPEN choices** (the recommended one first, applied; for the JUDGE). O1 is ruled: book_ticker, quotes beside (the JUDGE, SOURCE_SPEC_book_ticker_V2 O1 A).
- O2 The median of an even count. A (applied): the mean of the two middle returns. B: the lower of the two.
- O3 A top's age. A (applied): known when stamped no more than 30 s before tau (rule 4). B: no limit, the last top carried (it would carry a top through the 957 s outage of 28 Jul, F8).
- O4 N.mid_slope_10s_bps and N.mid_slope_30s_bps (the record has no words for them). RULED by the owner, 5 Oct 2026 (ruling 5, DEFINITIONS_OWED_20261005 rows 59 and 60): K, both kept with the recommended definition, the mid's return over the last 10 s and the last 30 s in basis points (S08, S09). Before the ruling: A (applied): the return over 10 s and 30 s in basis points (S08, S09). B: a least-squares slope of the mid over the window.
- O5 The day. A (applied): from 00:00:00 UTC of e's day for EF.ef_day_chg and btc_day (btc_day's own words: "since 00:00 UTC"). B: the last 24 h (that is S14, kept for C5's disp_24h).
- O6 EF.ef_btc_lead60. A (applied): BTC's own 60 s return at the fire second (S15). B: BTC's 60 s return less the coin's.
- O7 The market's coins. A (applied): every roster coin, BTC included (A1's market). B: BTC out (C5's up_share_15m says "BTC out" of itself).
- O8 A bad row. A (applied): it never stands, no flag. B: flagged SKIPPED_BAD_ROW:<coin> when a bad row received by e comes after the row standing (C13's choice). No bad row on the 6 days (F3).
- O9 Read at. A (applied): the EF metrics at the fire second; the CUBE, F and N metrics and the BTC words at the minute end ("read at the last minute boundary"). B: every setting at both, the other beside.
- O10 Rounding. A (applied): 6 decimals of a percent, 4 of a basis point. B: exact fractions.
- O11 BTC without a roster. A (applied): BTCUSDT is always read (the BTC words are about BTC, not the roster). B: empty NO_ROSTER like the coin settings.

## 4. Edge cases

Each case is a small planted input and its exact answer (the grammar of code/plant_Q2_v1.py and oracle_C1_v1.py). Roster BTC and ETH unless said; times are seconds before or after the minute end m (12:00 unless said). The background: every coin's book_ticker and quotes files on D-2, D-1 and D hold a row every 10 s, received at its stamp, repeating the top that stands among the planted rows (bid 99.99, ask 100.01, mid 100, until one stands). A planted top "101" is bid 100.99, ask 101.01 (mid 101); a top "102" is bid 101.99, ask 102.01, and so on; 1.000000 = 1 percent. A1 reads no book_ticker, so C1 writes its stream cases itself, numbered as A1's where the edge is the same. The EDGES file writes each answer without its trailing zeros: 1.000000 as 1, 0.500000 as 0.5, 100.0000 as 100 (the same number).

**The stream cases (book_ticker):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | BTC's book file of D changed after the expected list | every setting refused, nothing written |
| E2 | arrival after e | 101 stamped -1 s, received +5 s | S01, S10, S16, S22: 0.000000 |
| E3 | received exactly at e | 101 stamped -1 s, received at m | S01, S10, S16: 1.000000; known_at 0 |
| E7 | midnight | m 00:00, 101 at 23:59:30 of D-1 | S10 1.000000; S14 1.000000; S16 1.000000; S07 and S21 0.000000 (the day starts at e) |
| E8 | end of day | m 23:59, 101 at -30 s | S10 and S21 1.000000 |
| E9 | known_at | quiet BTC and ETH from -15 to +1 s; BTC 101 stamped -12 s received -9.5 s; ETH 102 stamped -11 s received -9 s | S10 1.000000 and S16 1.000000, known_at -9.5; S22 1.500000, known_at -9 |
| E10 | the 5 s start | 101 at -5 s | S01 0.000000 (the row at s stands at s); S08 100.0000; S10 1.000000 |
| E11 | just after the start | 101 at -4.999999 s | S01 1.000000; S08 100.0000; S10 1.000000 |
| E12 | the 60 s start | 101 at -60 s | S10 0.000000; S11 1.000000 |
| E39 | just after it | 101 at -59.999999 s | S10 1.000000 |
| E13 | exact | 300 at -65 s, 100 at -5 s | S10 -66.666667; S08 and S09 -6666.6667; S11 and S01 0.000000 |
| E14 | a tie, up | mid 100.0000005 at -5 s | S10 0.000001; S08 0.0001 |
| E15 | a tie, down | mid 99.9999995 at -5 s | S10 -0.000001; S08 -0.0001 |
| E16 | rounds to 0 from below | mid 99.99999996 at -5 s | S10 0.000000 (never -0); S08 0.0000 |
| E17 | a crossed row | quiet -15 to +1 s; 101 at -12 s; bid 102.01 ask 101.99 at -5 s | S10 1.000000; S08 0.0000 (the bad row never stands) |
| E18 | an empty side | as E17, the bid side empty at -5 s | S10 1.000000; S08 0.0000 |
| E19 | a price 0 | as E17, bid 0 at -5 s | S10 1.000000; S08 0.0000 |
| E20 | not a number | as E17, bid x at -5 s | S10 1.000000; S08 0.0000 |
| E51 | one millisecond | quiet -15 to +1 s; 101 then 102, both at -5 s | S10 2.000000 (the later in the file) |
| E52 | file order | quiet -15 to +1 s; 102 stamped -8 s received -2 s; 101 stamped -6 s received -4 s | S10 2.000000 (the last in the file stands); S08 200.0000 |
| E40 | 30 s old | quiet -45 to +1 s; 101 at -30 s | S10 1.000000; S09 0.0000 |
| E41 | just over 30 s | quiet -45 to +1 s; 101 at -30.000001 s | S10 and S01 empty BOOK_HOLE, stale |
| E42 | a hole at the start only | quiet -100 to -59 s | S10 empty BOOK_HOLE; S11 0.000000; S08 0.0000 |
| E26 | file missing | BTC's book file of D missing | S10 and S16 empty NO_FILE, not stale; S22 0.000000 (ETH alone), coverage 1, strict empty NO_FILE |
| E63 | only a .part file | BTC's book file of D a .part | S10 empty NO_FILE |
| E27 | file empty | BTC's book file of D with only its header | S10 and S16 empty BOOK_HOLE, stale (D-1's last row is 12 h old); S22 0.000000, coverage 1 |
| E36 | midnight, D-2 | m 00:00; no row of D-1 at 00:00:00 of D-1; D-2's file missing | S14 empty NO_FILE; S10 0.000000 |
| E37 | midnight, D-2 read | m 00:00; no row of D-1 at 00:00:00 of D-1; 101 at 23:59:30 of D-1 | S14 1.000000 (its start from D-2's last row, 10 s old) |
| E43 | the day's first moment | m 00:00; no row of D at 00:00:00; 101 at 23:59:30 of D-1 | S21 0.000000 (the top from D-1's file); S10 1.000000 |
| E44 | the same, D-1 missing | as E43, D-1's book file missing | S21 and S10 empty NO_FILE |
| E45 | stamped the day before | m 00:00, a fire at +1 s; 101 stamped -0.002 s, received +0.022 s (in D's file) | S01 1.000000, known_at 0.022; S02 1.000000; S10 0.000000, the window ending at the fire beside 1.000000 |
| E38 | order of reasons | D-1's book file missing; quiet -45 to +1 s | S14 empty NO_FILE; S10, S16, S20 empty BOOK_HOLE |

**C1's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E28 | quiet | no planted row | every setting 0.000000 (S08, S09 0.0000) |
| E53 | the day | 101 at -30 s | S07, S19, S20, S21 1.000000 |
| E54 | 24 h | 99 at -86,400 s (12:00 of D-1), 101 at -5 s | S14, S13, S10, S20, S21 2.020202; S01 0.000000 |
| E65 | fire-second windows at m | 101 at -100 s | S01, S02 0.000000; S03 to S07 1.000000 |
| E66 | BTC windows | 101 at -1,000 s | S16 and S12 0.000000; S13, S17 to S21 1.000000 |
| E62 | another coin | ETH 102 at -5 s; the case's coin ETH | S10, S12, S13, S14 2.000000; S16 0.000000 |
| E21 | roster symbols | roster 1000PEPE and ETH; 1000PEPE 101 at -5 s; SOL (off the roster) 110 at -5 s | S10 of 1000PEPE 1.000000; S22 0.500000, coverage 2 (SOL ignored) |
| E30 | no roster | no roster file; BTC 101 at -5 s | S10 and S22 empty NO_ROSTER, not stale; S16 and S21 1.000000 (rule 10) |
| E61 | BTC off the roster | roster ETH and SOL; BTC 101 at -5 s | S16 1.000000; S10 (ETH) 0.000000; S22 0.000000, coverage 2 |
| E31 | partial market | roster BTC, ETH, SOL; SOL's book file of D missing; BTC 101, ETH 103 at -5 s | S22 2.000000 (the mean of the two), coverage 2; strict beside empty NO_FILE |
| E56 | odd median | roster BTC, ETH, SOL; 101, 103, 110 at -5 s | S22, S23, S24 3.000000, coverage 3 |
| E57 | mixed reasons | BTC's book file of D missing, ETH's empty | S22 empty ALL_COINS_EMPTY, not stale; strict beside the same |
| E58 | every coin a hole | BTC and ETH quiet -45 to +1 s | S22 empty BOOK_HOLE, stale |
| E33 | minute end at a fire | a fire at +30 s; BTC 101 at +20 s | S10 and S16 0.000000, the window ending at the fire beside 1.000000; S01 0.000000; S02 and S15 1.000000 |
| E34 | the market at a fire | a fire at +30 s; BTC 101, ETH 103 at +20 s | S22, S23, S24 2.000000, coverage 2 |
| E59 | coverage at a fire | a fire at +30 s; ETH quiet -45 to +40 s; BTC 101 at +20 s | S22 1.000000, coverage 1; strict beside empty BOOK_HOLE |
| E46 | two calls | a fire exactly at m; 101 at -5 s | S10 1.000000 and the window ending at the fire beside 1.000000 |
| E35 | quotes beside | book 101, quotes 102 at -5 s | S10 and S16 1.000000, quotes beside 2.000000; S22 0.500000, quotes beside 1.000000 |
| E47 | quotes file missing | BTC's quotes file of D missing; book 101 at -5 s | S10 1.000000; quotes beside empty NO_FILE |
| E50 | a full day | a whole day | 1,440 rows for a coin, BTC and the market |

**Edition 7's cases (S25 and S25.engine_off; roster BTC and ETH, the case's coin ETH; an engine row eng:<COIN>:<t>:<window>:<ret|none>):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E67 | S25 at a fire, the engine beside | a fire at +20 s; ETH 101 at -30 s; the engine's base row of ETH at +20 s with ret_60s 0.0123 | S25 0.01, known_at 20, not stale; the engine beside 0.0123; S01 0; S10 1 (the last full minute) |
| E68 | S25's rounding, a tie up; no engine file | a fire at +20 s; ETH 99.9900005 / 100.0100005 (mid 100.0000005) at -30 s; no engine row | S25 0.00000001 (5 x 10^-9, the tie away from 0); S10 0.000001; the engine beside empty NO_FILE |
| E69 | S25's rounding, a tie down | a fire at +20 s; ETH 99.9899995 / 100.0099995 (mid 99.9999995) at -30 s | S25 -0.00000001 |
| E70 | S25 at a hole; a W30 row | a fire at +5 s; ETH quiet -100 to 0 s (the window's start 45 s after the last row); the engine's W30 row of ETH at +5 s, no flow block | S25 empty BOOK_HOLE, stale; the engine beside empty NO_FIELD |
| E71 | no fire at e | a fire read at +20 s; ETH 101 at -30 s; the engine's base row of ETH at +21 s | S25 0.01; the engine beside empty NO_FIRE |
| E72 | two engine rows at one second (the W40 row first) | a fire at +20 s; ETH 101 at -30 s; ETH's W40 row (no flow) then its base row with ret_60s -0.004, both at +20 s | S25 0.01; the engine beside -0.004 |
| E73 | S25 at the minute end (day()) | ETH 101 at -30 s | S25 0.01, quotes beside 0; S10 1 |
| E74 | S25 across midnight | m 00:00; ETH 101 at -30 s (23:59:30 of D-1) | S25 0.01 |
| E75 | the same, D-1's book file missing | as E74, ETH's book file of D-1 missing | S25 empty NO_FILE, not stale |
| E76 | a fire at a non-whole second | a fire at +20.5 s; ETH 101 at -30 s; the engine's base row at +20.5 s with ret_60s 0.0099 | S25 0.01, known_at 20; the engine beside 0.0099 |
| E77 | the engine's number unrounded | a fire at +20 s; ETH 101 at -30 s; the engine's base row at +20 s with ret_60s 0.00123456789 | S25 0.01; the engine beside 0.00123456789 |

E1 and E28 (every setting) now hold S25 too: E1 refused; E28 0.


**The clock (edition 10, rule 18; at "step+s" = the day row s seconds after m):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E78 | S01 and S08 at a 5 s step that is not a minute end | BTC's book top mid 200 from +2 s (the background mid 100); read at step+5 | S01 100 (known_at +2 s), S08 10,000 bps (its 10 s window ends at the step); the quotes beside S01: 0 |
| E79 | the same at m | read at m | S01 0, S08 0: the rows of edition 9 |
| E80 | S02 and S09 at a 30 s step | BTC's top mid 150 from +12 s; read at step+30 | S02 50, S09 5,000 bps (known_at +30 s: the background row there repeats the top) |
| E81 | the same at m | read at m | S02 0, S09 0 |
| E82 | the first step of D | at 00:00, BTC's D-1 book file missing, mid 200 from +3 s; read at step+5 | S01 100: (00:00:00, 00:00:05] reads only D |
| E83 | the same at 00:00:00 | read at m | S01 empty NO_FILE (the top at 23:59:55 is D-1's) |
| E84 | rows a day | any plant | per coin S01, S08 17,280; S02, S09 2,880; S03 1,440; BTC's S16 and the market S22 1,440 |
| E85 | between a setting's steps | read at step+5 | S02, S03, S09, S16, S22: no row (NO_ROW); S01 0 |
| E86 | a book hole at a step | no BTC book row stamped between -25 s and +40 s; read at step+5 | S01 empty BOOK_HOLE, stale (the top is 35 s old) |
| E87 | the same at m | read at m | S01 0, not stale (the top is exactly 30 s old) |
| E88 | the quotes variant at a step | BTC's quotes mid 200 from +2 s; read at step+5 | S01 0; the quotes beside 100 |
| E89 | the two calls agree at a step | E78's plant; the read at a fire m + 5 s | S01 100, as E78's day row |

## 5. Test cases (edition 10, CLK, 6 Oct 2026: prod_C1_v4.py cea2f4525d925542, SETTINGS_C1_V3.tsv 64e7ca8d275c7363, EDGES_C1_V4.tsv; run 6 Oct 2026)

| Test | What runs | Passes when | Result |
|---|---|---|---|
| T1 Edge cases | the 75 cases planted as files (plant_Q2_v3.py), through prod_C1_v4.py by prove_C1_v5.py (a step+s case: the day row s seconds after m) | every answer, flag, stamp and variant exact | PASS: 75 of 75 (job 8400, 34.2 s, 2 workers), run by prove_C1_v6.py 8e83b729f292ba65 (= prove_C1_v5 with a real shift break; prove_C1_v5 was not used) |
| T2 Two readings | edges_check_v14.py --card with oracle_C1_v7.py | SELFTEST ALL EXPECTATIONS HOLD; EDGES C1 PASS | PASS on the installed files (registers/CARD_C1_V10.md, EDGES_C1_V4.tsv): SELFTEST ALL EXPECTATIONS HOLD; EDGES C1: 75 cases, 25 settings: PASS |
| Breaks | prove_C1_v5.py --break: (1) every setting at the minute ends; (2) a step's value read at the minute end before it; (3) the quotes variants at the minute ends | every break fails a case | CAUGHT (job 8400, prove_C1_v6.py): minute_only 14 failures, value_minute 13, shift (each value written one step after its moment) 99; the planned third break (the quotes variants at the minute ends) was replaced by shift, which breaks every name at once |
| T3 Real days | 17 Sep and 20 Jul, BTC, ETH and PENGU: every coin and BTC setting at each step of its clock, book and quotes, against the independent reading on the day's rows (oracle_C1_v7.reading_coin at the minute ends, reading_coin_at at the other steps); the market at the minute ends against the reading's median of every roster coin | 0 differences | PASS, 0 differences (jobs 8412 and 8413, test work_CLK/tests/clk1_C1_v1.py cd7fff1d95e500c5). As run: S01, S08, S02, S09 and their quotes variants at every step of their clocks against oracle_C1_v7.reading_coin_at for BTC, ETH and PENGU (80,640 values each, each day); every minute-end row of every name (the coin, BTC and market settings) against the sealed file and against edition 9 run on the same packs, edition 9 having passed this T3 against oracle_C1 (17 Sep 2,111,040 rows, 20 Jul 2,197,440, 0 differ); every fast row of every coin against edition 9's own reading at that step (3,870,720 and 4,032,000, 0 differ); 2,000 random seconds read by the time law, every fast name and coin (768,000 and 800,000 rows in force, each at its own step and equal). The one-clock checks: 0 rows off the 5 s grid or their step; S09 = 100 x S02 exact at every 30 s step; S08, S02, S10 as products of S01 and S02 within the rounding bound, 0 over (the largest gap 4.2e-8 of the price ratio); 0 rows known after their as_of (lah_lookahead_v2 census, work_CLK/lah_C1_8412, lah_C1_8413) |
| T4, T5 | prove_C1_v5.py --t45: every row stamped; day() twice | 0 faults; the same hash | PASS (by the T3 test, not prove_C1_v5): 5,428,800 (17 Sep) and 5,653,440 (20 Jul) rows stamped, 0 faults; day() twice 0e2d330b91e22c2e (17 Sep), 960db1c6440a70a4 (20 Jul), the same both times |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as files (plant_Q2_v1.py), run through the producer (prove_C1_v3.py on prod_C1_v2.py; edition 4: prove_C1_v1.py and v2 on prod_C1_v1.py) | every setting the case is about gives its exact answer, flags, stamps and variants |
| T2 Two readings | each case through the independent reading (oracle_C1_v5.py; edition 4: oracle_C1_v1.py to v4), with edges_check_v14.py --card | it equals the hand answer |
| T3 Real days | 17 Sep (then 28 Jul, 19 Aug): every setting for 3 coins at every minute end, against the independent reading run on the day's rows (on the runner) | every value equal, or the difference explained to the row |
| T4 Stamps and empties | every row of a day | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | day() run twice | the same hash |
| T6 Levels | from T3 | the scale written into part 1 |

**Edition 7's tests** (the table above on the new files): T1 through code/prod_C1_v3.py with code/prove_C1_v4.py (63 cases of registers/EDGES_C1_V3.tsv, planted by code/plant_Q2_v3.py; the variant V-ENGINE as '.engine_off'); T2 edges_check_v14.py --producer C1 --tag C1 --card ../registers/CARD_C1_V7.md --selftest against code/oracle_C1_v6.py; the breaks of edition 5 and FRAC8 (rule 16: S25 rounded to 6 decimals), FRACPCT (rule 16: S25 in percent), ENGMODE (rule 17: an IGNITION row counted), ENGFIRST (rule 17: the last row in file order, not the first), ENGROUND (rule 17: the engine's number rounded to 8 decimals); T3 on 20260917 (a runner job): S25 and S25.quotes_off of BTC, ETH and PENGU at the 1,440 minute ends against oracle_C1_v6.reading_coin(), S25 at every engine CUSUM EXHAUSTION fire of D (the fire's coin, the fire's t) against oracle_C1_v6.reading_coin_at(), and S25.engine_off at every fire against oracle_C1_v6.engine_real() on the raw engine file; T4 and T5 on 20260917 as edition 5; the l0b days 20260917 and 20260720 built after.

**Results of edition 4 (5 Oct 2026, the Q2 lane; runner jobs 5011 and 5014; prod_C1_v1.py).**
- T2: edges_check_v14.py --producer C1 --tag C1 --card CARD_C1_V2.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES C1: 52 cases, 24 settings: PASS with oracle_C1_v3.py and again with oracle_C1_v4.py (edition 1 wrote trailing zeros, so the self-test found no whole-number answer to plant a wrong one in; edition 2 read the plant's times as absolute; edition 3 passed; edition 4 reads a real coin by its roster symbol, for T3).
- T1: T1 C1: 52 cases planted and run through prod_C1_v1 from EDGES_C1_V2.tsv: PASS (9.2 s, 8 workers).
- Breaks, each caught: the tie to even 4 failures; the window start 1 microsecond later 2; a row standing once stamped, received or not, 6; no age limit 20; the lower middle for the median 8; a bad row standing 8.
- T3 17 Sep: BTC, ETH, PENGU, every coin and BTC setting at the 1,440 minute ends, book and quotes: 141,120 of 141,120 values equal to the independent reading on the day's rows; the market (S22 to S24 over the 48 roster coins): 4,320 of 4,320 equal. The first market run differed at 2,603 of 4,320: the test gave the reading SHIBUSDT and PEPEUSDT for SHIB and PEPE (their roster symbols are 1000SHIBUSDT and 1000PEPEUSDT), so the reading's median left those two coins out; a fault of the test, fixed (prove_C1_v2, oracle_C1_v4), not of the producer. 28 Jul (the outages): 141,120 and 4,320 equal.
- T4: 1,972,800 rows of 17 Sep stamped, the 8 stamps each; the stamper refused a value beside a reason and a known_at after as_of (2 of 2): PASS.
- T5: day() of 17 Sep twice: 65b02dd7687f8d70 both times: PASS.
- day() of 17 Sep: 1,972,800 rows in 97.7 s with 8 workers (the first run, which built the readers' packs of 15 Sep); 62.3 s and 48.6 s later; 28 Jul 56.2 s.
- T6: not run (the scale and limits of part 1 are still to be measured).

**Results of edition 5 (5 Oct 2026, the P1A lane; runner job 6016; prod_C1_v2.py 886a2386d3473095, oracle_C1_v5.py 732d52a1cdc33a5e, prove_C1_v3.py c10f02f0d76d5857, EDGES_C1_V2.tsv and SETTINGS_C1_V1.tsv unchanged).**
- T2: edges_check_v14.py --producer C1 --tag C1 --card ../registers/CARD_C1_V5.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES C1: 52 cases, 24 settings: PASS (26.9 s).
- T1: 52 cases planted and run through prod_C1_v2 from EDGES_C1_V2.tsv: PASS (35.6 s, 8 workers).
- Breaks (prove_C1_v3 --break, applied in each worker with its case): 6 of 6 caught: round_half_even 4 failures; start_plus_1us 2; stamped_only 6; no_age_limit 20; median_lower 8; bad_rows_stand 8.
- T3 17 Sep: BTC, ETH, PENGU, every coin and BTC setting at the 1,440 minute ends, book and quotes: 141,120 values equal to oracle_C1_v5 on the day's rows, 0 differ; the market over the 48 roster coins: 4,320 equal, 0 differ.
- T4: 1,972,800 rows stamped, the 8 stamps each; the stamper refused 2 of 2 planted faults: PASS.
- T5: day() twice: 65b02dd7687f8d70 both times, the manifests equal (353cb3442285c763): the same as prod_C1_v1's T5 (no value changed); day() 113.9 s (8 workers).
- Built: 20260917 by job 6055, EQUAL to the T5 (file b0bd3af1429116a6); 20260720 by job 6056, NO_T5 (hash e668f085ab0b33a4; 2,053,440 rows, 54 names, 51 coins; file 8ccb3c787339c596; a second run gave the same text, b8e3c01ca4b570a6). The prod_C1_v1 files are in <D>/_superseded.

**Results of edition 7 (WIN, the JUDGE lane, 5 Oct 2026; prod_C1_v3.py 9e8be90c7710975f, oracle_C1_v6.py 292866179fc44187, prove_C1_v4.py 582f9ac73cd543a5, plant_Q2_v3.py bb182c79985eade0, EDGES_C1_V3.tsv aa2e02503f4974a7, SETTINGS_C1_V2.tsv eaa2f915fdab6d22; CARD_C1_V8 = CARD_C1_V7 c289e01e1fa79a70 with these lines, nothing else changed).**
- T2: edges_check_v14.py --producer C1 --tag C1 --card ../registers/CARD_C1_V7.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES C1: 63 cases, 25 settings: PASS (12.4 s in the workspace; 8.8 s again in runner job 6590); the draft oracle checked first in a scratch copy (work_WIN/scr2).
- T1: prove_C1_v4.py --root plants_C1_WIN_r1 --workers 3 (the workspace): 63 cases planted (21.1 s) and run through prod_C1_v3: PASS (48.1 s).
- Breaks (runner job 6590, each applied in the worker with its case; plants_C1_WIN_r1_b_<name>): round_half_even 7 failures; start_plus_1us 2; stamped_only 6; no_age_limit 22; median_lower 8; bad_rows_stand 8; frac8 (rule 16) 2; fracpct (rule 16) 9; eng_round (rule 17) 1; eng_near (rule 17) 1: 10 of 10 caught.
- T3 17 Sep (runner job 6590, 13:43:46Z to 13:53:08Z, rc 0, log ${DATA_DRIVE}/judge_scratch/work_WIN/JOB6590.log): BTC, ETH and PENGU, every coin and BTC setting with S25 at the 1,440 minute ends, book and quotes: 149,760 values equal to oracle_C1_v6 on the day's rows, 0 differ; the market over the 48 roster coins: 4,320 equal, 0 differ; S25 at the engine's CUSUM EXHAUSTION fires of the day (the fire's coin and t, through coin_job, the call at() makes) against oracle_C1_v6.reading_coin_at(): 182 fire moments of 26 roster coins, 182 equal, 0 differ (30 of the 213 fires are on 5 coins off the week's roster, OP 8, ALGO 4, TIA 4, STX 8, FET 6: rule 11 gives them no coin setting); S25.engine_off at the 213 fires against oracle_C1_v6.engine_real() on the raw engine file: 213 equal (99 values: every base row; 114 NO_FIELD: every W30 and W40 row), 0 differ.
- T4 17 Sep: 2,111,040 rows stamped, the 8 stamps each; the stamper refused 2 of 2 planted faults: PASS.
- T5 17 Sep: day() twice: ac4588a156984e32 and ac4588a156984e32, the manifests 353cb3442285c763 both: PASS. 20 Jul: day() twice (build job 6609): c4dea253a6f26b3f and c4dea253a6f26b3f, the two files fb3fb4b48ca95506 both: SAME.
- Built: l0b 20260917 by job 6608 (14:08:45Z, 159 s, day() 147.6 s with 8 workers, largest worker 5.6 GB): 2,111,040 rows, 56 names, 49 coins, file 4b7efa73e89f86a6, verdict EQUAL; l0b 20260720 by job 6609 (14:14:24Z, 396 s with the second run): 2,197,440 rows, 56 names, 51 coins, file fb3fb4b48ca95506, verdict NO_T5 (July has no recorded T5). Driver work_WIN/drive_l0b_C1_v3.py 1762d7a91c8dbe03; the prod_C1_v2 files moved to _superseded as C1.tsv.gz.prod_C1_v2_<file sha16>.
- An open choice found by T3 (for the owner): S25 at a fire of a coin off the week's roster (rule 11: no value; 30 of 213 fires on 17 Sep, 0 of 115 on 20 Jul). A: read the fire's coin whatever the roster (as rule 10 reads BTC), its symbol <COIN>USDT; B: as rule 11, no value.
- T6: not run in this edition.

## Edition 11: its tests (CLK, 7 Oct 2026)

- T1 (the edition against the one before): job 9076 (c1_t1_v1.py 57eb3874196ef171): day(20 Jul) with the roster cut to TRX and SOL (and BTC): 262,080 rows, 56 names, prod_C1_v5 = prod_C1_v4 (workers 1).
- T2 (planted breaks caught): job 9076: the market's results let go before the market rows; a coin's results let go before its rows: 2 of 2.
- T3 (the values): no value changes: T5 gives the bodies of the final parts byte for byte (19 Jul r6 and 20 Jul r7, built by prod_C1_v4).
- T4 (stamps): job 9107: every row of both T5 files through prod_C1_v5's stamp_rows(): 4,193,280 rows stamped, 0 refused, each day.
- T5 (byte-identical to the final parts): job 9077 (t5_speed_v5.py c7b91b10c75d5159, day(D, workers=8, budget_mb=3000), l0b_write_v2, the banner line apart): 19 Jul 5541713692c06d5a = volat_l0b/20260719_r6/C1.tsv.gz (4,193,281 lines), cpu 85.7 s, day() 76.7 s, peak 5,762 MB; 20 Jul b4d121eff09c1f27 = volat_l0b/20260720_r7/C1.tsv.gz, cpu 76.9 s, day() 62.0 s, peak 5,080 MB (pool 8834: 52 s cpu, 16.4 GB). The T5 files: work_CLK/speed/t5_9077/20260719/C1.tsv.gz and 20260720/C1.tsv.gz.

INSTALL PASS C1 prod_C1_v5.py 0164fa25868ba78e T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9076,9077,9107
