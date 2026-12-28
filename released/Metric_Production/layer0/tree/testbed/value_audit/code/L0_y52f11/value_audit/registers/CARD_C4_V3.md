# C4 volatility: the card (edition 2)

Producer C4: 11 metrics in 11 settings. Stream: book_ticker (Binance USDT-margined futures, Binance's own top of the book, through Tardis), read through code/prod_reader_book_ticker_v2.py; the quotes stream beside, switched off, through code/prod_reader_quotes_v2.py (the JUDGE's ruling on O1 of SOURCE_SPEC_book_ticker_V2.md: book_ticker is the top of the book for C4, quotes beside). Status: defined, built and tested (the JUDGE lane, 4 and 5 Oct 2026; part 5). Edition 2 = edition 1 (1b8b39b328d5a332) with the test results in part 5 and the scale measured on 17 Sep in part 1; no rule changed. Written from registers/BRIEF_C4_V1.md (its section 6 ignored; registry PRODUCER_REGISTRY_V4.tsv@a89929017940c642), registers/SOURCE_SPEC_book_ticker_V2.md (F and Q ids below are its facts and quotes) and the example of A1 (registers/CARD_A1_V3.md). The choices no record decides are OPEN in part 3, the recommended option applied, the other carried beside where it is a number.

## 1. Purpose and meaning

**What it is.** How much, and how straight, a price moved in a window ending at a moment e. The price is the mid of the top of the book, (best bid + best ask) / 2, as it stood at each whole second. Three kinds: the realized volatility of a coin's price in percent over 5 minutes, 1 hour and 24 hours, and two of their ratios (S01 to S05, every roster coin); BTC's efficiency ratio, the net move over the path walked, over 30 minutes, 2 hours and 3 hours, and the 3-hour one signed (S06 to S09); BTC's last 30 minutes of volatility over its 6 hours (S10). S11 is Deribit's BTC implied-volatility index: not built, its stream has no proven reader.

**What it is used for.** Is BTC moving in a straight leg or chopping, and is it wilder or calmer than its own recent pace; the same pace questions for each coin. Nothing is built on it yet.

**How to read it.**
- rv (S01 to S03) is how far the price moved in percent over the window: 100 x the root of the sum of the squared 1 s log returns. 0 = the top did not move the whole window: a value, not empty. Empty = the top was not known through the whole window, or a file is missing; the reason says why. Never read empty as 0.
- S04, S05 and S10 compare paces per unit of time: 1 = the short window moved at the long window's pace; above 1 wilder than that norm, below 1 calmer.
- ER (S06 to S08): 0 = the price came back to where it started (pure chop), 1 = every 1-minute step went the same way (a straight line). S09 carries the sign of the net move: + a clean rise, - a clean fall.
- A flat window has no ratio: ER, S04, S05 and S10 are empty NO_MOVE when their base did not move, never 0 and never 1.
- At a fire, a fire-second setting's window ends at the fire; S08 and S09 (minute end) show the last full minute, up to 60 s old.
- Thin: S01 rests on 300 one-second returns; a coin whose top did not change for 5 minutes has rv 0 and S04 0. A move that comes back before the next whole second is not seen (case E61's step60 twin shows the same for 60 s). S03 and S05 are empty for 24 hours after any silence over 30 s of the top (O4).
- Values are rounded once to 6 decimals and written without trailing zeros (0.5, 0, 3.464102).

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)

















**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.** Every metric of the brief is in exactly one setting.

| Setting | Kind | Window | Base | Scope | Read at | Step | Metrics |
|---|---|---|---|---|---|---|---|
| S01 | rv | 300 s | | coin | fire second | 1 s | R.rv5_pct |
| S02 | rv | 3,600 s | | coin | fire second | 1 s | R.rv60_pct |
| S03 | rv | 86,400 s | | coin | fire second | 1 s | R.rv24h_pct |
| S04 | rv ratio | 300 s | 3,600 s | coin | fire second | 1 s | R.rv5_over_rv60 |
| S05 | rv ratio | 3,600 s | 86,400 s | coin | fire second | 1 s | R.rv60_over_rv24h |
| S06 | ER | 1,800 s | | BTC | fire second | 60 s | er_30m |
| S07 | ER | 7,200 s | | BTC | fire second | 60 s | er_2h |
| S08 | ER | 10,800 s | | BTC | minute end | 60 s | er_3h |
| S09 | ER signed | 10,800 s | | BTC | minute end | 60 s | er_3h_signed |
| S10 | vol ratio | 1,800 s | 21,600 s | BTC | fire second | 1 s | volx |
| S11 | implied vol | last closed hour | | BTC | fire second | | dvol |

**The scale and the limits** (T6, measured on 17 Sep 2026 by prod_C4_v1, every roster coin at every minute end, job 5018).

| Setting | Values | 5th / 50th / 95th percentile | Lowest to highest |
|---|---|---|---|
| S01 rv 5 min, percent | 69,120 (48 coins x 1,440) | 0.064 / 0.201 / 0.531 | 0 to 2.594 |
| S02 rv 1 h | 69,120 | 0.282 / 0.735 / 1.844 | 0.048 to 3.630 |
| S03 rv 24 h | 69,120 | 2.175 / 4.492 / 9.343 | 0.485 to 11.298 |
| S04 rv5 over rv60 | 69,120 | 0.561 / 0.916 / 1.486 | 0 to 3.223 |
| S05 rv60 over rv24h | 69,120 | 0.530 / 0.790 / 1.252 | 0.344 to 3.249 |
| S06 er_30m | 1,440 | 0.022 / 0.176 / 0.421 | 0.0002 to 0.601 |
| S07 er_2h | 1,440 | 0.004 / 0.045 / 0.190 | 0.00005 to 0.243 |
| S08 er_3h | 1,440 | 0.004 / 0.044 / 0.100 | 0.00001 to 0.203 |
| S09 er_3h_signed | 1,440 | -0.076 / 0.005 / 0.095 | -0.125 to 0.203 |
| S10 volx | 1,440 | 0.534 / 0.832 / 1.675 | 0.413 to 2.037 |
| S11 dvol | 0 | empty NO_READER at all 1,440 | |

- Per coin, the middle minute: S01 from 0.021 (TRX) to 0.477 (NEAR); S03 from 0.596 (TRX) to 10.387 (ARB). Compare a coin with its own scale.
- No book_ticker value of 17 Sep is empty (no silence over 30 s on 15 to 17 Sep, F7). The quotes beside are empty TOP_HOLE for S03 and S05 at 51,936 coin-minutes (its silences of 16 Sep, inside every 24 h window ending before about 18:00 of 17 Sep) and for S10 at 2 minutes: book_ticker is the live stream (the ruling on O1).
- ER is small on a normal day: er_3h's middle is 0.044, its 95th percentile 0.100; the chains read its fifths, not its level.

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | File | Days read |
|---|---|---|
| the top of the book | book_ticker_<SYMBOL>_<YYYY-MM-DD>.csv.gz, the coin's USDT perpetual | D and D-1; D-2 when no row of D-1's file is in force at a window's first moment (rule 5: the minute end 00:00 for S03 and S05) |
| beside: the top Tardis rebuilds from the depth stream | quotes_<SYMBOL>_<YYYY-MM-DD>.csv.gz | the same |
| roster | knowledge/roster/ROSTER_<monday>.csv | the week of D |
| the moment e | given by the caller (a fire second) | |

Store: Expansion disk, volat_archive/pulled_20260910_eramap/tardis/binance-futures (paths_v1.STORE). No trades, liquidation or book_snapshot_25 file is read, and no Deribit file (S11, rule 10).

**Outputs**, per setting:
- For each roster coin (S01 to S05) or for BTC (S06 to S11): a value at each of the 1,440 minute ends of D (00:00 to 23:59) and at any moment the caller names: a decimal rounded once to 6 places and written without trailing zeros, or empty with its reason.
- With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | C4, its two readers, the stamper and the settings file, each with sha16 |
| source | every file read, each with sha16 (the day's manifest) |
| as_of | e |
| known_at | the latest arrival among the rows in force at the window's samples (rule 13); for an empty value, e |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 30 s: the oldest top a known sample allows (rule 3) |
| stale | true when the value is empty because the top went silent (TOP_HOLE) |
| empty_reason | none, or the reason |

- Beside, switched off (the edge case names in brackets): the window ending at the fire for S08 and S09 read at a fire (.fire_second_off, V-FIRE); the same rules on the quotes stream for S01 to S10 (.quotes_off, V-QUOTES); 60 s returns for S01 to S05 and S10 (.step60_off, V-STEP60); the 1 s path for S06 to S09 (.step1_off, V-STEP1); the plain quotient, not per unit of time, for S04, S05 and S10 (.plain_off, V-PLAIN).
- Empty reasons: NO_ROSTER, NO_FILE, TOP_HOLE, NO_MOVE, NO_READER.
- Flags: BAD_ROW.
- NO_ROSTER and NO_FILE are A1's. New, for cases A1 has no name for: TOP_HOLE (the top of the book went silent over 30 s inside the window: A1's TRADES_HOLE is about the trades feed, which C4 does not read), NO_MOVE (the base of a ratio did not move: a division by 0), NO_READER (the stream exists in the store and has no proven reader), BAD_ROW (a bad row skipped, the value kept: A1's BAD_INPUT takes the coin out). C4 has no market sum, so a flag names the coin of the value it stands beside.

## 3. Where the information comes from, and how it is processed

**Source.** Tardis CSV files of Binance USDT-margined futures, quoted word for word in SOURCE_SPEC_book_ticker_V2.md:
- a row is one message of Binance's bookTicker channel: the best bid and the best ask, each a price and the amount resting at it (Q-T2, Q-B1, Q-N1); Binance pushes "any update to the best bid or ask's price or quantity in real-time" (Q-B1);
- timestamp = the message's event time E, local_timestamp = the arrival at Tardis, both in microseconds (Q-T2, Q-N1);
- many rows share a millisecond; inside one, the file order (the arrival order) is the only order (F1, F4); a day's file reads as cut by arrival: a row stamped in the last milliseconds of a day and received after midnight is at the head of the next day's file (F4);
- a silence over 30 s is a feed hole on the measured days, never a quiet market (F7); 28 Jul has 5,908 s of outages (F8);
- the reader marks a row bad (why 1 to 6: fields, stamp, not a number, 0 or below, an empty side, crossed) and keeps it; it decides no value.

The files are read only through prod_reader_book_ticker_v2.py (and prod_reader_quotes_v2.py beside). Moments are whole microseconds.

**Processing.** Each line is a requirement; its ruling is in brackets.
1. The top in force at a moment tau: among the good rows of the coin's files (the days in order, then each file's rows in order), the last one in that order that is stamped at or before tau and received by tau (the readers' in_force rule; the spec: a row is a state from its timestamp to the next row's). A row the reader marks bad is never in force (O5).
2. The price at tau: mid = (bid_price + ask_price) / 2 of the row in force, exact (O7).
3. Known: the top is known at tau when a row is in force at tau and tau less its timestamp is 30 s or less; otherwise tau is a hole (SOURCE_SPEC_book_ticker_V2 O2, applied: 30 s).
4. The samples of a window of length W ending at e are e, e - 1 s, ..., e - W (W + 1 moments). A value needs the top known at every sample of its window (for a ratio, of its base's window), else it is empty TOP_HOLE, stale (O4).
5. Files: a window ending at e needs the file of every day from the day of e - W to the day of e, and the file of the day before the day of e - W when no row of that day's own file is in force at e - W (the top at a day's first moments is the last row of the day before: F4, F5). A needed file that is missing (no file, or only a .part) makes the value empty NO_FILE, not stale; NO_FILE is checked before TOP_HOLE (A1 O4). A file with only its header, or a gzip with nothing in it, is there, with no row.
6. rv (S01 to S03): r_k = ln(mid(e - (k - 1) s) / mid(e - k s)), k = 1 to W (W returns from the W + 1 samples); Q_W = the sum of the r_k squared; rv = 100 x sqrt(Q_W), in percent. In double precision: each quotient of two exact mids is the double nearest to it, then ln, the squares and the sum (exactly rounded, math.fsum); the result is rounded once to 6 decimals, half up (O1, O10). A change stamped exactly at e - W is seen at the window's first sample and makes no return inside it (case E66).
7. The ratios: S04 = sqrt((Q_300 / 300) / (Q_3600 / 3600)); S05 = sqrt((Q_3600 / 3600) / (Q_86400 / 86400)), from the unrounded sums, rounded once to 6 decimals, half up (O3). A ratio's window is its base's: it is empty with the base window's reason (NO_FILE, TOP_HOLE), and NO_MOVE when the base sum is 0; a 0 over a base above 0 is 0.
8. ER (S06 to S09): the samples e, e - 60 s, ..., e - W (W / 60 + 1 of them); path = the sum over j = 1 to W / 60 of |mid(e - (j - 1) x 60 s) - mid(e - j x 60 s)|; net = mid(e) - mid(e - W). S06 to S08 = |net| / path, S09 = net / path; exact, rounded once to 6 decimals, half away from 0 (Decimal's ROUND_HALF_UP); a value that rounds to 0 is written 0, without a sign. path 0: empty NO_MOVE (O2).
9. volx (S10): sqrt((Q_1800 / 1800) / (Q_21600 / 21600)), the sums of rule 6 ending at e; its window is 21,600 s; NO_MOVE when Q_21600 is 0; rounded once to 6 decimals, half up (O3).
10. dvol (S11): Deribit's BTC implied-volatility index, its last closed hourly candle (the brief). Its files (tardis/deribit/deribit_dvol_BTC_<day>.csv.gz, beside the Binance store) have no source spec and no proven reader: every value is empty NO_READER, not stale (O8).
11. Scope: S01 to S05 for each coin of the week's roster file, read by its Binance symbol (1000PEPE stays 1000PEPEUSDT; A1 rule 14); a coin off the roster is ignored; without a roster file every S01 to S05 value is empty NO_ROSTER (A1 rule 8): the day call then has no coin to write, the call at a moment writes the coin named. S06 to S11 read BTCUSDT, with or without a roster (O6).
12. A bad row stamped from e - W to e (both included; the base's window for S04, S05 and S10) and received by e is skipped (rule 1), and the value is flagged BAD_ROW:<coin>. An empty value carries no flag (A1 O8) (O5).
13. known_at: the latest arrival among the rows in force at the window's samples (the base's window for a ratio); for an empty value, e.
14. At a moment e: a fire-second setting's window ends at e; a minute-end setting (S08, S09) gives the last full minute (the minute end at or before e), with the window ending at e beside, switched off (A1 rule 12). The day call gives every setting at the 1,440 minute ends (O9).
15. Every file is checked against its expected sha16; a changed file stops the run, and nothing is written (A1 rule 15).
16. Beside, switched off: the quotes stream by the same rules, reading quotes files only (.quotes_off, the JUDGE's ruling on O1); 60 s returns for S01 to S05 and S10 (.step60_off: rule 6 on the samples e, e - 60 s, ..., e - W, W / 60 returns, the ratios of rules 7 and 9 from these sums); the 1 s path for S06 to S09 (.step1_off: rule 8 on the samples e, e - 1 s, ..., e - W); the plain quotient for S04, S05 and S10 (.plain_off: sqrt(Q_300 / Q_3600), sqrt(Q_3600 / Q_86400), sqrt(Q_1800 / Q_21600)). Rules 3, 4, 5, 12 and 13 hold for every variant.
17. A row received after e counts in no value at e (rule 1). The day D runs 00:00 to 24:00 UTC; its minute ends are 00:00 to 23:59; the minute end 00:00 is the first moment of D.

**OPEN choices** (no record decides them; the recommended one first, applied; the other beside where it can be computed; the JUDGE ruled each as recommended, 4 Oct 2026, for the owner to confirm).
- O1 rv's step. A (applied): 1 s returns, the finest the 30 s known rule keeps exact on every coin (F2: 3.38 to 462.92 rows a second). B: 60 s returns (.step60_off): 5 returns for S01, too few for a 5-minute volatility. The record's cadence of volx (the brief: grid-3s) describes the old engine, not a definition.
- O2 ER's step and a flat path. A (applied): 1-minute steps (the efficiency of the minute-by-minute path: 0 chop, 1 a straight line), path 0 empty NO_MOVE. B: the 1 s path (.step1_off), which counts every second's jitter as path.
- O3 The ratios S04, S05 and S10. A (applied): per unit of time (the short window's sum per second over the long window's), so 1 means the same pace. B: the plain quotient (.plain_off).
- O4 A hole inside the window. A (applied): empty TOP_HOLE unless the top is known at every sample (the spec: a producer must not carry the last top across a hole). B: empty only when the top is not known at e, the sums taken over the known samples.
- O5 A bad row. A (applied): skipped (the spec: the top is the last good row), the value flagged BAD_ROW. B: the coin's value empty. No bad row on the 6 measured days (F3).
- O6 BTC's settings without a roster file. A (applied): computed; the record names BTC, not the roster. B: empty NO_ROSTER.
- O7 The price. A (applied): the mid of the top of the book (the producer's stream). B: the last trade price (the trades stream).
- O8 dvol. A (applied): empty NO_READER until its stream has a source spec and a proven reader. B: a step 0 for the Deribit dvol files first, then S11 read through it.
- O9 When the R family is read (the record names no read time for S01 to S05). A (applied): the fire second, like the other fire-time families. B: the minute end.
- O10 The rounding. A (applied): 6 decimals, half up (ER: half away from 0), once. B: the double unrounded.

## 4. Edge cases

Each case is a small planted input and its exact answer, written as data in EDGES_C4_V1.tsv (the plant grammar: code/plant_Q3_v1.py's docstring, read the same way by code/oracle_C4_v1.py). Day D = 2026-08-21 (a Friday, roster week 2026-08-17), m = 12:00 unless said; roster BTC and ETH unless said; times are seconds before (-) or after m; a coin answer is BTC's unless a coin is named. The background: every roster coin, BTC and every coin a plant names has, in book_ticker and in quotes alike, a row at second 5 of every 10 s of D-1 and D (..:..:05, ..:..:15, ...) and from 23:59:05 to 23:59:55 of D-2, each received at its stamp, its bid the mid less 0.01 and its ask the mid plus 0.01 (amounts 1); the mid is 100 until a planted change ("a move to 101 at t" writes a row at t and moves the mid from t on). So at m the row in force is the one stamped at -5 s (known_at -5), and a quiet window gives S01 to S03 = 0, S04 to S10 empty NO_MOVE and S11 empty NO_READER. One move from 100 to 101 gives rv 100 x ln(1.01) = 0.995033 (rounded).

**Shared: A1's stream cases, by A1's ids, planted on the book_ticker stream** (A1's E10 to E15, E17 to E20, E22 to E25, E27, E29, E31 to E35, E37, E39, E41 to E46, E51 and E52 are about liquidation sides, dollars, contracts, the trades feed or A1's market and S07, which C4 does not have):

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | BTC's book_ticker file of D changes after its sha16 is taken | every setting refused, nothing written |
| E2 | arrival | a move to 101 at -0.5 s, received 5 s after m | S01 0 (known_at -5); S06 empty NO_MOVE |
| E3 | arrival | the same move received exactly at m | S01 0.995033 (known_at 0); S06 1; S10 3.464102 |
| E4 | the feed silent | no BTC row between -105 and -55 s | S01, S04, S06 and S10 empty TOP_HOLE, stale |
| E7 | midnight | at 00:00, a move at -100.5 s (in D-1) | S01 and S03 0.995033 (S03 reads D-2's last row for 00:00:00 of D-1); S06 1 |
| E8 | end of day | at 23:59, a move at -100.5 s | S01 0.995033; S08 1 |
| E9 | stamps | a move at -2 s received at -1 s | S01 0.995033 and S08 1, known_at -1; S11 empty, known_at 0, not stale |
| E16 | a bad row | a crossed row at -30 s | skipped: S01 0 flagged BAD_ROW:BTC; S04 empty NO_MOVE, no flag |
| E21 | roster | roster 1000PEPE and ETH; 1000PEPE moves at -100.5 s | 1000PEPE (read as 1000PEPEUSDT): S01 and S02 0.995033 |
| E21a | a coin off the roster | SOL moves; SOL is not on the roster | no SOL row |
| E26 | files | BTC's book_ticker file of D missing | S01 and S06 empty NO_FILE, not stale; quotes beside: S01 0 |
| E26a | an empty file | ETH's book_ticker file of D-1 with only its header | ETH: S01 0; S03 and S05 empty TOP_HOLE (no top in D-1) |
| E26b | an empty gzip | the same with a 20-byte gzip holding nothing | the same |
| E28 | quiet | no planted row | S01 to S03 0; S04 to S10 empty NO_MOVE; S11 empty NO_READER |
| E30 | no roster | no roster file; BTC moves at -100.5 s; a fire 30 s after m | S01 empty NO_ROSTER; S06 1 and S08 1 (BTC needs no roster) |
| E36 | midnight file | at 00:00, BTC's file of D-1 missing | S01, S06 and S10 empty NO_FILE |
| E38 | order of reasons | BTC's file of D-1 missing and the silence of E4 | S03 and S05 empty NO_FILE, not stale; S01 empty TOP_HOLE, stale |
| E40 | flags of an empty value | a crossed row at -30 s and the silence of E4 | S01 and S06 empty TOP_HOLE, no flag |
| E47 | known_at | moves at -4 s (received -3 s) and -2.5 s (to 102, received -2 s) | S01 1.400274, known_at -2 |
| E48 | stale | no BTC row between -45 and +15 s | S01 and S08 empty TOP_HOLE, stale; S11 not stale |
| E49 | late rows | a move stamped 0.5 s after m | S01 0; S06 empty NO_MOVE |
| E50 | a full day | a whole day | 1,440 rows each for S01 (BTC), S06, S08 and S11 |

**C4's own cases** (every boundary of part 3's rules):

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E60 | one step | a move to 101 at -100.5 s | S01 to S03 0.995033; S04 3.464102 (the root of 12); S05 4.898979 (the root of 24); S06 to S09 1; S10 3.464102; S11 empty NO_READER; the plain quotients beside 1 |
| E61 | jitter | 101 at -2.5 s, back to 100 at -1.5 s | S01 and S02 1.407189; S10 3.464102; S06 and S08 empty NO_MOVE; beside: 60 s returns S01 0 and S10 empty NO_MOVE, the 1 s path S06 and S08 0 |
| E62 | chop | 30 alternating steps of 1 every 60 s from -1,799.5 s | S06 to S09 0 (path 30, net 0) |
| E63 | a ragged fall | 99, 98, 97 at -1,799.5, -1,739.5, -1,679.5 s, then 98 at -1,619.5 s | S06 and S08 0.5; S09 -0.5 |
| E64 | rounding down | 101, 102, 101 at -1,799.5, -1,739.5, -1,679.5 s | S06 and S09 0.333333 |
| E64a | rounding up, signed | 99, 97.5, 98 at the same times | S08 0.666667; S09 -0.666667 |
| E64b | a signed 0 | 179 alternating steps of 100 every 60 s from -10,799.5 s, then 99.995 at -59.5 s | S08 and S09 0 (net -0.005 over a path of 18,000.005 rounds to 0, written without a sign) |
| E65 | a tie | 100.645 at -1,799.5 s, 100.01 at -1,739.5 s (net 0.01 over a path of 1.28: 0.0078125) | S06, S08 and S09 0.007813 (half up) |
| E65a | a tie, falling | 99.355, then 99.99 | S08 0.007813; S09 -0.007813 (half away from 0) |
| E66 | rv window start | a move exactly at -300 s | S01 0 (seen at the first sample); S02 0.995033; S04 0 (0 over a base above 0) |
| E67 | just inside | a move at -299.5 s | S01 0.995033; S04 3.464102 |
| E68 | at e | a move exactly at m | S01 0.995033 (known_at 0); S06 1 |
| E69 | ER window start | a move exactly at -1,800 s | S06 empty NO_MOVE; S07 1 |
| E70 | known: 30 s | the silence of E4 with one row at -74.5 s | S01 0 (the oldest top at a sample is 30 s old, at -75) |
| E71 | known: 31 s | the same with the row at -73.5 s | S01 empty TOP_HOLE (31 s old at -74), stale |
| E72 | a hole before the window | no row between -405 and -345 s | S01 0; S02 and S04 empty TOP_HOLE |
| E73 | the first sample | no row between -345 and -299 s, a row at -299 s | S01 empty TOP_HOLE (unknown at -300) |
| E73a | before the first sample | no row between -345 and -300 s, a row at -300 s | S01 0; S02 empty TOP_HOLE |
| E75 | volx 0 | a move at -2,000.5 s | S06 empty NO_MOVE; S07 1; S10 0 |
| E76 | received by | a move at -310 s; the rows stamped -310 to -300 s received 20 s late | S01 0.995033 (seen from -295) |
| E77 | D-2's file | at 00:00, BTC's file of D-2 missing; a move at -100.5 s | S01 0.995033; S03 and S05 empty NO_FILE |
| E78 | a .part file | only a .part file for BTC's book_ticker of D | S01 and S06 empty NO_FILE |
| E79 | quotes beside | a move in quotes only | S01 0, beside 0.995033; S06 and S10 empty NO_MOVE, beside 1 and 3.464102 |
| E80 | a fire, minute end | 101 at -100.5 s, back to 100 at +10.5 s; a fire 30 s after m | S08 and S09 1 (the last full minute), beside at the fire 0; S01 1.407189; S06 0 |
| E81 | a fire, fire second | a move at +20.5 s; a fire at +30 s | S01 0.995033 (known_at 25); S06 1; S10 3.464102; S08 empty NO_MOVE, beside 1; S11 empty, known_at 30 |
| E82 | two calls | a move at -100.5 s; a fire exactly at m | S01 0.995033; S08 1, beside 1 |
| E84 | BTC off the roster | roster ETH and SOL; BTC moves at -100.5 s | S06 1; S10 3.464102 |
| E85 | bad rows outside | crossed rows at -301 s and at -10 s (received 5 s after m) | S01 0, no flag; S02 0 flagged BAD_ROW:BTC |
| E86 | file order | 101 at -4 s received at -1 s; 102 at -3 s received at -2 s | S01 1.980263 (100 to 102 at -2; the row of -4 comes before in the file and is never in force), known_at -2 |
| E86a | one stamp, two rows | 101 then 102, both at -2 s | S01 1.980263 |
| E88 | a row of D-1 in D's file | at 00:00, a move stamped 23:59:59.998 of D-1, received 00:00:00.022 (in D's file); a fire 1 s after m | S01 0.995033 (known_at 0.022); S08 empty NO_MOVE, beside at the fire 1 |

C4 has no market sum: its flag stands beside the value of its own coin, counted (E16, E85) or left off an empty value (E16's S04, E40).

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as real book_ticker and quotes files (plant_Q3_v1.py), run through the producer (prove_C4_v1.py): day() at m, at() at a fire | every setting the case is about gives its exact answer, flags, stated stamps and variants; the changed file is refused |
| T2 Two readings | each case through the independent reading (oracle_C4_v1.py, written from this card), before building: edges_check_v14.py --card --selftest | it equals the hand answer; ALL EXPECTATIONS HOLD |
| Breaks | one rule of the producer changed in memory (the 30 s known rule, the window start, received by, the rounding, the ER step) | every break fails a case |
| T3 Real day | 17 Sep (D-1 16 Sep): every setting and variant, every roster coin and BTC, at every minute end, against a recompute written apart (the reading's rules on the day's rows, 3 coins, on the runner) | equal; every difference explained to the row |
| T4 Stamps and empties | every value of T3 through stamp_rows | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | day() run twice on 17 Sep | the same hash |
| T6 Levels | from T3 | the scale and the limits written into part 1 (a later edition) |

**Results (the JUDGE lane, 5 Oct 2026).**
- T2: edges_check_v14.py --producer C4 --tag C4 --card ../registers/CARD_C4_V1.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES C4: 53 cases, 11 settings: PASS (9.4 s; again 10.0 s with oracle_C4_v2.py).
- T1: prove_C4_v1.py: T1 C4: 53 cases planted (19.9 s) and run through prod_C4_v1 from EDGES_C4_V1.tsv: PASS (33.0 s, workspace, 4 workers).
- Breaks (prove_C4_v1.py --break): B1 the known rule 31 s: FAIL (2, E71); B2 received by dropped: FAIL (12: E2, E3, E9, E47, E76, E86, E88); B3 ER half toward 0: FAIL (5: E65, E65a); B4 ER on the 1 s path: FAIL (2: E61); B5 no day before at the first moment: FAIL (2: E77). Every break caught.
- T3 (job 5018 on the runner): BTC, PEPE and ICP, every setting and variant at every minute end of 17 Sep, against oracle_C4_v2.real_day (the reading on the raw rows, written apart): 97,920 values compared, 0 differ: PASS. ICP alone also in the workspace: 24,480 of 24,480 equal.
- T4: 1,199,520 values stamped, 0 faults (8 stamps filled, empty never a value, known_at never after as_of): PASS.
- T5: day(20260917) twice: a881677027d96bef both, manifests equal: PASS.
- day() timed on the runner (12 workers): 1,199,520 rows in 34 names in 59.6 s with the packs built; 94.0 s the first time (it built the 96 packs of 15 Sep on the SSD).

## Edition 1, card V3: the FRESH POOL driver (CLK for the JUDGE, 7 Oct 2026 14:4xZ, PAPER F258; FOR CLK 14:05:59Z and 14:27:40Z: C4 17.6 GB to about 6 GB, byte-identical, the edition kept for r8)

CARD_C4_V3 = CARD_C4_V2 (c322434e68c83073, above, unchanged) with this section only. The edition is unchanged (code/prod_C4_v1.py 9540eb256ac9d200, its rules, settings and tests T1 to T4 above): no reader of C4 is touched (prod_C12_v4, prod_C7_v1 and prod_C6_v1 import prod_C4_v1 by name). Only the driver changes, as A1E's C7 driver (CARD_C7_V3, row 139): work_CLK/drivers/drive_l0b_C4_v1f1_day.py 7e3d38c20319b895 = work_DB2/drivers_v1/drive_l0b_C4_day.py cdd400dcdeda3398 with the edition's own pool path (workers 8) taking a FRESH POOL: one process at a time, each child serving ONE coin (maxtasksperchild=1) and then replaced, so a coin's packs and arrays leave memory with its process. The edition's jobs, its map (chunksize 1, results in order) and every value are unchanged.

Why: with workers 8 the pool held up to 8 coins' packs at once (the row's 17,600 MB: 15,992 MB measured on 16 Jul plus 10 percent); one coin alone peaks at 6,649 MB (ETH of 20 Jul, job 9049, in _apply).

T5 (job 9150: the driver as the build runs it, argv D PN, with --root into work_CLK/speed/t5_9150/out; the body, header and rows, banner apart, against the built days): 19 Jul r6 SAME 23ccaa64c648a47f (930,241 lines; 119.6 s wall, cpu 56.2 s; largest child 5,511 MB, parent 419 MB); 20 Jul r7 SAME 02b5b7cb856e0fb6 (930,241 lines; 110.8 s wall, cpu 62.0 s; largest child 4,128 MB, parent 397 MB).

Cost: one coin at a time, so the wall is longer than the row's 90.7 s with 8 workers (110.8 s on 20 Jul run alone); the next cut, prod_C4_v2 (no argsort in _apply), goes with new editions of its readers into 21 Jul's run.

INSTALL PASS C4 prod_C4_v1.py 9540eb256ac9d200 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9150
(T1 to T4: the edition's own, above, unchanged; T5: job 9150 on 19 Jul r6 and 20 Jul r7.)
