# C3 price_range: the card (edition 7)

**Edition 7 (CLK for the JUDGE, 7 Oct 2026; board spC; FOR CLK 11:05:18Z and 12:31:06Z, SPEED: the same values from less memory and less CPU)** = edition 6 (registers/CARD_C3_V6.md 291290731beb38a3) with only the producer edition and the day driver: code/prod_C3_v5.py a0f73ce8efa78969 (= prod_C3_v3.py 8738d4506d4fbacc through the draft edition prod_C3_v4.py 0af1a8fc8a89f071, never installed) on code/pool_budget_v2.py 387efcfaa653891e, and the driver work_CLK/drivers/drive_l0b_C3_v5_day.py 2c7f18ca2491696f (= the driver in force drive_l0b_C3_v3_day.py 59e4d22f09e1ab76 with only the edition and day(..., budget_mb=4500), workers 8 as before). Memory (v4): the book line goes before the quotes line is read; each day's part is dropped once joined; Blocks without a padded copy; a line keeps the moments of its first day only from 10 minutes before the earliest window start the call can ask for (and the one moment before); the coins run through pool_budget_v2 (heaviest first, at most 4,500 MB of expected peaks at once, one coin per process). CPU (v5): a line keeps each window it has read by (s, e) (S09's 60 closed minutes at each minute end are 59 of the last one's), dropped whenever the line changes; day names, shifts and day starts kept; Blocks through the arrays' own methods. No rule, case, setting or value changes: the rows written are edition 6's, byte for byte (part 5, edition 7's tests).

Producer C3: 10 metrics in 10 settings. Stream: book_ticker (Binance USDT-margined futures, the top of the book through Tardis), with the quotes stream beside, switched off (the JUDGE's ruling, SOURCE_SPEC_book_ticker_V2 O1 A). It reads the top as C1 does (CARD_C1_V2 rules 1, 2, 4, 5). Status: built and tested (steps 2 and 3, 5 Oct 2026; edition 6, the clock, 6 Oct 2026; the results in part 5). Edition 4 (5 Oct 2026, the P1A lane for the JUDGE) = edition 3 with the owner's ruling 5 of 5 Oct 2026 (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100; DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, rows 62 to 64, K): CUBE.range_accel (S03: the 60 s range less the 60 s range of the minute before), R.range300s_over_atr300 (S08: the 300 s range over the mean range of its five one-minute windows) and S.atr60_pct (S09: the mean range of the last 60 one-minute windows over the mid, in percent) are kept with the recommended definitions, as O2 A and O3 A applied them; no rule, setting, case or answer changes; the producer edition prod_C3_v2.py and the tests ran again (part 5). Edition 3 = edition 2 with the results; no rule and no case changed. Edition 2 (5 Oct 2026) = edition 1 with cases E9 and E10 held to rule 4 as written (every microsecond: a gap of 30.000001 s leaves no moment over 30 s old; 30.000002 s does). Written 5 Oct 2026 by the Q2 lane for the JUDGE. PAPER F258. Edition 5 (5 Oct 2026, the P1A lane for the JUDGE) = edition 4 with its results (part 5); no rule, setting, case or answer changed. Edition 6 (CLK for the JUDGE, 6 Oct 2026, board p4; ruling 3 B, 1j; the list of record registers/METRIC_CLOCK_FIFTHS_V1.tsv b2fe2847661005db: S04 and S06 STEP_30S) = edition 5 with rule 16, the clock: S04 and S06 every 30 s, each with its quotes variant; the minute-end rows unchanged; at() unchanged; cases E24 to E30; settings registers/SETTINGS_C3_V2.tsv (the column step_s); producer code/prod_C3_v3.py, reading code/oracle_C3_v4.py, prover code/prove_C3_v3.py; part 5 holds its tests.

## 1. Purpose and meaning

**What it is.** How wide a coin's price swung over a window ending at e, and where the price now sits in that swing: the high less the low of the mid of the top of book over every moment of the window, set against the mid at e (in percent, a fraction or basis points), the ratio of a short window's range to a longer one's or to the average one-minute range, the average one-minute range of the last hour, and the place of the mid at e between the low (0) and the high (1) of the last 8 hours.

**What it is used for.** Is the coin moving hard now or quiet; is the range widening (a breakout) or narrowing; is the price at the top or the bottom of its recent swing. Nobody reads these metrics today (the brief: no reader found for any of the ten).

**How to read it.**
- A range is 0 when the mid did not move in the window; 0.5 (percent) = the high and the low were half a percent of the mid apart. It never goes below 0.
- S07 and S08 near 1: the short window holds most of the longer one's swing (the move is now); near 0: the swing is older.
- S03: plus = the last minute swung wider than the minute before.
- S10: 1 = at the 8 h high; 0 = at the 8 h low; 0.5 = in the middle.
- Empty = the top was not known at some moment of the window (a silence over 30 s, BOOK_HOLE), or a file is missing (NO_FILE), or a ratio has nothing to divide by (NO_SPREAD). Never read empty as 0.
- At a fire, a minute-end setting shows the last full minute; a fire-second setting the window ending at the fire.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)





**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.** The range of a window [s, e] (s = e - W): the highest less the lowest mid among the tops that stand at some moment of it (rule 3). Percent and ratios to 6 decimals, a fraction to 8, basis points to 4.

| Setting | Window | Read at | Value | Unit | Metrics |
|---|---|---|---|---|---|
| S01 | 60 s | minute end | the range over the mid at e | pct | CUBE.range_60s |
| S02 | 300 s | minute end | the same | pct | CUBE.range_300s |
| S03 | 60 s, and the 60 s before | minute end | S01 at e less S01 at e - 60 s | pct points | CUBE.range_accel (O2, ruled K) |
| S04 | 30 s | fire second | the range over the mid at e | fraction | EF.ef_range_30s |
| S05 | 120 s | fire second | the same | fraction | EF.ef_range_120s |
| S06 | 30 s | minute end | the same | bps | N.mid_range_30s_bps |
| S07 | 60 s and 300 s | minute end | the 60 s range over the 300 s range | ratio | R.range60s_over_range300s |
| S08 | 300 s, five 60 s bars | minute end | the 300 s range over the mean range of its five minutes | ratio | R.range300s_over_atr300 (O3, ruled K) |
| S09 | 60 bars of 60 s | minute end | the mean range of the last 60 minutes over the mid at e | pct | S.atr60_pct (O3, ruled K) |
| S10 | 8 h | fire second | (the mid at e less the 8 h low) over (the 8 h high less the low) | 0 to 1 | EF.ef_range_pos (O4) |

**The scale (measured from raw).** Filled by the test run (T6): no measured number is written in step 1.

**Limits (measured).** Filled by the test run (T6). From the stream doc: on 28 Jul the book_ticker stream has 35 outages, 5,908 s in all (F8); every window that touches one is empty BOOK_HOLE (an 8 h window touching any of them: the 8 h after it).

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | File | Days read |
|---|---|---|
| book_ticker, the top of the book | book_ticker_<SYMBOL>_<YYYY-MM-DD>.csv.gz, through code/prod_reader_book_ticker_v2.py | D; D-1 (an 8 h or 1 h window starting before 00:00, and the fallback of C1's rule 2); D-2 only when rule 2 falls back from a moment of D-1 |
| quotes (the variant beside, switched off) | quotes_<SYMBOL>_<YYYY-MM-DD>.csv.gz, through code/prod_reader_quotes_v2.py | the same days |
| roster | knowledge/roster/ROSTER_<monday>.csv | the week of D |
| the moment e | given by the caller (a fire second) | |

Store and packs as C1 (a planted store keeps its packs inside itself, <store>/_packs).

**Outputs**, per setting, for each roster coin: a value at each step of its setting's clock in D (rule 16: S04 and S06 the 2,880 moments 00:00:00, 00:00:30, ..., 23:59:30; every other setting the 1,440 minute ends; every minute end is a step of every clock), and at any moment the caller names, or empty with its reason. A row is (coin; as_of; value or None; known_at; stale; empty_reason; flags). The 8 stamps:

| Stamp | Content |
|---|---|
| producer | C3, its two readers and the stamper, each with sha16 |
| source | every file read, each with sha16 |
| as_of | e |
| known_at | the latest arrival of the rows that stand in the windows the value uses; empty: e |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 30 s (the stream's normal gap) |
| stale | true when the value is empty BOOK_HOLE |
| empty_reason | none, or the reason |

- Beside, switched off: <setting>.quotes_off (the same rules on the quotes files); at a fire, <setting>.fire_second_off for a minute-end setting.
- Empty reasons: NO_ROSTER, NO_FILE, BOOK_HOLE, NO_SPREAD.
- Flags: none (as C1: a bad row never stands).

C1's reasons pass through with C1's meaning; NO_SPREAD (C5's name) here: a ratio or a place whose divisor range is 0.

## 3. Where the information comes from, and how it is processed

**Source.** As C1 (CARD_C1_V2 part 3): Tardis book_ticker files read only through prod_reader_book_ticker_v2.py (quotes through prod_reader_quotes_v2.py), the week's roster.

**Processing.** Each line is a requirement; its ruling is in brackets.
1. The top standing at a moment tau, its mid, and whether it is known: C1's rules 1, 2, 4 and 5, word for word (the last good row of the file of tau's day stamped at or before tau and received by tau, else of the day before; known when stamped at most 30 s before tau; NO_FILE when a file it must read is missing) [CARD_C1_V2].
2. The window of a setting ending at e is [s, e] with s = e - W, both ends in.
3. The range of [s, e]: the highest mid less the lowest mid among the tops that stand at some moment of [s, e]: the top standing at s and every top that comes to stand at a moment of (s, e]. A row that never stands (a later row of the same moment and file is the one that stands, or a bad row) is not in it.
4. The range is known when the top is known at every moment (every microsecond) of [s, e]; else BOOK_HOLE (stale). NO_FILE first, when a file the window needs is missing (C1 rule 5's order).
5. S01, S02: the range over the mid at e, times 100; S04, S05: the range over the mid at e (a fraction); S06: times 10,000.
6. S03: S01 at e less S01 at e - 60 s (each rounded as rule 10), exact; empty when either is, e's reason first (O2).
7. S07: the 60 s range over the 300 s range ending at e (exact ranges); the 300 s range 0: empty NO_SPREAD, not stale.
8. S08: the 300 s range over the mean of the ranges of its five minutes ([e - 300 s, e - 240 s], ..., [e - 60 s, e]: each closed, so a minute's range holds the top it opened with, the true range); the mean 0: NO_SPREAD. S09: the mean of the ranges of the 60 minutes ending at e, over the mid at e, times 100 (O3).
9. S10: (the mid at e less the low of [e - 8 h, e]) over (the high less the low); the range 0: NO_SPREAD (O4).
10. Rounding: once, at the end, a tie away from 0, never -0: percent and ratios to 6 decimals, the fraction to 8, basis points to 4 [C1 rule 8].
11. known_at: the latest arrival of the rows that stand in the windows the value uses; empty: e.
12. The coins: the week's roster by its Binance symbols; without a roster file every setting is empty NO_ROSTER, not stale [C1 rule 11].
13. At a fire: a minute-end setting gives the last full minute, with <setting>.fire_second_off beside; a fire-second setting's windows end at the fire [C1 rule 12].
14. Beside, switched off: <setting>.quotes_off (rules 1 to 13 on the quotes files) [the JUDGE's ruling].
15. Every file is checked against its expected sha16; a changed file stops the run [C1 rule 15].
16. The clock (edition 6; ruling 3 B, confirmed 17:10Z, 1j; the list of record registers/METRIC_CLOCK_FIFTHS_V1.tsv b2fe2847661005db). day(D) gives each setting at every step of its own clock (SETTINGS_C3_V2.tsv, step_s): S04 and S06 every 30 s, the 2,880 moments 00:00:00, 00:00:30, ..., 23:59:30 of D; every other setting at the 1,440 minute ends. At a step P the value is the setting's value with e = P: rules 1 to 11 read at P (the window [P - W, P], for the minute-end setting S06 too). Its stamps are those of a minute-end row (as_of P; known_at by rule 11; stale by rule 4). The quotes variant follows its base's clock (the JUDGE, 5 Oct 2026, Q4: a variant at its base's clock). Every minute end is a step of every clock: the row there is the row of edition 5, field for field. The read at a moment (rule 13) does not change. A setting gives no row between its own steps (E26).

**OPEN choices** (the recommended one first, applied; for the JUDGE). O1 is ruled: book_ticker, quotes beside.
- O2 CUBE.range_accel (the record has no words for it). RULED by the owner, 5 Oct 2026 (ruling 5, DEFINITIONS_OWED_20261005 row 62): K, kept with the recommended definition, the 60 s range less the 60 s range of the minute before (S03). Before the ruling: A (applied): the 60 s range less the 60 s range of the minute before (points: widening plus). B: the 60 s range over a fifth of the 300 s range.
- O3 The ATR of R.range300s_over_atr300 and S.atr60_pct (no words but the names). RULED by the owner, 5 Oct 2026 (ruling 5, DEFINITIONS_OWED_20261005 rows 63 and 64): K, both kept with the recommended definitions: the 300 s range over the mean range of its five one-minute windows (S08) and the mean range of the last 60 one-minute windows over the mid, in percent (S09). Before the ruling: A (applied): the mean range of one-minute windows, each closed at both ends (it holds the minute's opening top, so it is the true range); atr300 = the five minutes of the 300 s, atr60 = the last 60 minutes. B: atr60 = the last 60 seconds' range.
- O4 EF.ef_range_pos (its group close_8h_ctx: the 8 h context). A (applied): the place of the mid at e in the 8 h high-low range. B: the place of the mid at e in the 300 s range.
- O5 A hole inside a window. A (applied): the range is empty BOOK_HOLE when the top is unknown at any moment of it. B: the range of the known moments only.
- O6 The scale of a range. A (applied): over the mid at e. B: over the mid at s, or over the low.

## 4. Edge cases

Each case is a small planted input (the book grammar of code/plant_Q2_v2.py) and its exact answer. Roster BTC and ETH; the case's coin BTC unless said; m 12:00; times in seconds from m. The background: every coin's book holds a row every 10 s repeating the top that stands among the planted rows (mid 100 until one stands). "101 at -30 s, back at -20 s" = a top of mid 101 (bid 100.99, ask 101.01) planted at -30 s and a top of mid 100 at -20 s. The EDGES file writes answers without trailing zeros. C3 reads the top as C1: C1's stream cases (CARD_C1_V2 E1 to E52) hold for its rule 1.

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | BTC's book file of D changed | every setting refused |
| E2 | one spike, every setting | 101 at -30 s, back at -20 s | S01 1; S02 1; S03 1; S04 0.01; S05 0.01; S06 100; S07 1; S08 5 (1 over the mean of 0, 0, 0, 0, 1); S09 0.016667 (1 of 60 minutes); S10 0 (the mid at e is the 8 h low) |
| E3 | the top at s counts | 101 at -60 s, back at -59 s | S01 1 |
| E4 | a spike ended at s | 101 at -70 s, back at -60 s | S01 0; S02 1 |
| E5 | ended just after s | 101 at -70 s, back at -59.999999 s | S01 1 |
| E6 | a row that never stands | 102 then 101, both at -5 s | S01 0.990099 (101 less 100, over 101) |
| E7 | a bad row | a crossed row at -5 s | S01 0 |
| E8 | a hole in the window | quiet -95 to -50 s (the top at -60 s is 40 s old) | S01, S02 empty BOOK_HOLE, stale; S06 0 |
| E9 | the longest gap still known | quiet -45 to +1 s; 100 at -19.999999 s (30.000001 s after the row at -50 s: its last moment before, -20 s, is 30 s old) | S01 0; S06 0 |
| E10 | a gap of 30.000002 s | quiet -45 to +1 s; 100 at -19.999998 s (the moment -19.999999 s is 30.000001 s old) | S01, S06 empty BOOK_HOLE, stale |
| E11 | midnight | m 00:00; 101 at -30 s, back at -20 s (D-1) | S01 1; S09 0.016667 |
| E12 | the hour needs D-1 | m 00:30; BTC's book file of D-1 missing | S09 empty NO_FILE; S01 0 |
| E13 | the 8 h place | 99 at -3,600 s, back at -3,590 s; 101 at -1,800 s, back at -1,790 s; 100.5 at -5 s | S10 0.75 |
| E14 | no move | nothing | S01 to S06, S09: 0; S07, S08, S10 empty NO_SPREAD, not stale |
| E15 | two spiked minutes | 101 at -90 s, back at -85 s; 101 at -30 s, back at -25 s | S08 2.5; S07 1; S03 0 |
| E16 | at a fire | a fire at +30 s; 101 at +10 s, back at +20 s | S01 0, the window ending at the fire beside 1; S04 0.01; S05 0.01; S10 0 |
| E17 | quotes beside | the book as E2; the quotes 102 at -30 s, back at -20 s | S01 1, quotes beside 2 |
| E18 | known_at | quiet -15 to +1 s; 101 stamped -12 s, received -9.5 s | S01 0.990099, known_at -9.5 |
| E19 | received after e | 102 stamped -1 s, received +5 s | S01 0; S04 0 |
| E20 | no roster | no roster file | S01 empty NO_ROSTER, not stale |
| E21 | file missing | BTC's book file of D missing | S01 empty NO_FILE, not stale |
| E22 | a full day | a whole day | 1,440 rows a coin |
| E23 | another coin | ETH 103 at -30 s, back at -20 s; the case's coin ETH | S01 3 |

**The clock (edition 6, rule 16; at step+s = the day row s seconds after m):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E24 | a 30 s step that is not a minute end | 101 at +10 s, back at +20 s; read at step+30 | S04 0.01; S06 100 (the window [m, m + 30 s], for S06 too); S01 no row |
| E25 | a spike before the step's window | 101 at -10 s, back at -2 s; step+30 | S04 0; S06 0 |
| E26 | between the steps | as E24; step+15 | S04 and S06 no row |
| E27 | the last 30 s step of D | at 23:59, as E24; step+30 (23:59:30) | S04 0.01 |
| E28 | the rows of each clock in a day | a whole day | S04 and S06 2,880 rows a coin; S01 and S10 1,440 |
| E29 | quotes beside at a step | the quotes 102 at +10 s, back at +20 s; step+30 | S04 0; quotes beside 0.02 |
| E30 | the stamps at a step | quiet +15 to +31 s; 101 stamped +18 s, received +20.5 s; step+30 | S04 0.00990099; S06 99.0099; known_at 20.5 |

## 5. Test cases (edition 6, CLK, 6 Oct 2026: prod_C3_v3.py, SETTINGS_C3_V2.tsv, EDGES_C3_V2.tsv; the results, logs work_CLK/JOB<id>.log)

| Test | What runs | Passes when | Result |
|---|---|---|---|
| T1 Edge cases | the 30 cases planted as files (plant_Q2_v2.py), through prod_C3_v3.py by prove_C3_v3.py (a step+s case: the day row s seconds after m) | every answer, flag, stamp and variant exact | PASS: 30 of 30 cases (job 8424, 90.0 s, 2 workers; prove_C3_v3.py 28b52caa3e3ba1cf on EDGES_C3_V2.tsv 5f7a119a5147f502) |
| T2 Two readings | edges_check_v14.py --card with oracle_C3_v4.py | SELFTEST ALL EXPECTATIONS HOLD; EDGES C3 PASS | PASS: SELFTEST: ALL EXPECTATIONS HOLD; EDGES C3: 30 cases, 10 settings: PASS (oracle_C3_v4.py cf7e9b6b37e72755; on this card's draft 7b66c62fb33c451c, 6 Oct 16:1xZ, and again on the installed files) |
| Breaks | prove_C3_v3.py --break: (1) every setting at the minute ends only; (2) a step's value read at the minute end before it; (3) each value written one step after its moment | every break fails a case | 3 of 3 CAUGHT (job 8424): every setting at the minute ends only 11 failures; a step's value read at the minute end before it 9; each value one step after its moment 38 |
| T3 Real days | 17 Sep and 20 Jul: every row at a minute end against the final l0b file (edition 5), field for field, and against edition 5 run on the same packs; every row at the other steps against edition 5's own reading at that step for every coin, and against oracle_C3_v4.reading_coin_at for BTC, ETH and PENGU; the one-clock checks: every as_of on the 5 s grid, S06 = 10,000 x S04 at every 30 s step, the 60 s range S01 at a minute end at least the 30 s range S04 there, no value known after its as_of | 0 differences not explained | PASS, 0 differences (jobs 8464 and 8465; test work_CLK/tests/clk1_C3_v2.py 1d38e24350300d5b). 17 Sep: the minute-end rows of every name, 1,382,400, 0 not equal to the final file and 0 to edition 5 run on the same packs; S04, S06 and their quotes at every 30 s step, 552,960 rows, 0 not equal to edition 5's reading there; BTC, ETH and PENGU against oracle_C3_v4.reading_coin_at, 11,520 rows each, 0 not equal; 0 rows off the 5 s grid, 0 off their own steps, 0 steps missing, extra or twice; S06 = 10,000 x S04 at 138,240 of 138,240 coin-steps (book; quotes the same); S01 / 100 >= S04 at 69,120 of 69,120 minute ends (book and quotes); 0 rows known after their as_of; the row in force by the time law at 2,000 random seconds: 384,000 of 384,000 at their own step and equal; lah_lookahead_v2 on the test root: 1,658,880 rows, k_after_asof 0. 20 Jul: 1,440,000 minute-end rows (final file volat_l0b/20260720_r4), 576,000 step rows, 3 x 11,520, 144,000, 72,000 and 400,000 likewise, 0 differences; lah 1,728,000 rows, k_after_asof 0 |
| T4 Stamps and empties | every row of T3 through stamp_rows | the 8 stamps filled; empty never 0; known_at never after as_of | PASS: every row stamped, 0 faults: 1,658,880 (17 Sep), 1,728,000 (20 Jul) |
| T5 Same bytes | day() twice | identical | PASS: day() twice: 17 Sep 7bd6d8005951d2d2 both times; 20 Jul afadb0a35b5754d9 both times (the drivers' form); manifests equal |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as files (plant_Q2_v2.py), run through the producer (prove_C3_v2.py on prod_C3_v2.py; edition 3: prove_C3_v1.py on prod_C3_v1.py) | every setting the case is about gives its exact answer, stamps and variants |
| T2 Two readings | each case through the independent reading (oracle_C3_v3.py; edition 3: oracle_C3_v1.py and v2), with edges_check_v14.py --card | it equals the hand answer |
| T3 Real days | 17 Sep: every setting for 3 coins at every minute end, against the independent reading run on the day's rows (on the runner) | every value equal, or the difference explained to the row |
| T4 Stamps and empties | every row of a day | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | day() run twice | the same hash |
| T6 Levels | from T3 | the scale written into part 1 |

**Results of edition 3 (5 Oct 2026, the Q2 lane; runner job 5036; prod_C3_v1.py).**
- T2: edges_check_v14.py --producer C3 --tag C3 --card CARD_C3_V2.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES C3: 23 cases, 10 settings: PASS (oracle_C3_v1.py, and again with oracle_C3_v2.py, whose real-day reading finds a file's rows once per file).
- T1: T1 C3: 23 cases planted and run through prod_C3_v1 from EDGES_C3_V1.tsv: PASS (19.7 s, 8 workers).
- Breaks, each caught: 31 s instead of 30 for a known top 3 failures; a bad row standing 1; a row standing once stamped, received or not, 2; the top standing at s left out of the range 4.
- T3 17 Sep: BTC, ETH, PENGU, every setting at the 1,440 minute ends (S10, the 8 h place, at every 10th), book and quotes: 78,624 of 78,624 values equal to the independent reading on the day's rows.
- T4: 1,382,400 rows of 17 Sep stamped, the 8 stamps each; the stamper refused a value beside a reason and a known_at after as_of (2 of 2): PASS.
- T5: day() of 17 Sep twice: f71a9de2df2d7988 both times: PASS.
- day() of 17 Sep: 1,382,400 rows in 30.0 s with 8 workers.
- T6: not run.

**Results of edition 4 (5 Oct 2026, the P1A lane; runner job 6020; prod_C3_v2.py 1c6376333179fdb9, oracle_C3_v3.py b41eeebc62f25766, prove_C3_v2.py 80fe0500616433d2, EDGES_C3_V1.tsv and SETTINGS_C3_V1.tsv unchanged).**
- T2: edges_check_v14.py --producer C3 --tag C3 --card ../registers/CARD_C3_V4.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES C3: 23 cases, 10 settings: PASS (12.9 s).
- T1: 23 cases planted and run through prod_C3_v2 from EDGES_C3_V1.tsv: PASS (44.9 s, 8 workers).
- Breaks (prove_C3_v2 --break, applied in each worker with its case): 4 of 4 caught: age_31s 3 failures; bad_rows_stand 1; stamped_only 2; top_at_s_out 4.
- T3 17 Sep: BTC, ETH, PENGU, every setting at the 1,440 minute ends (S10, the 8 h place, at every 10th), book and quotes: 78,624 values equal to oracle_C3_v3 on the day's rows, 0 differ.
- T4: 1,382,400 rows stamped, the 8 stamps each; the stamper refused 2 of 2 planted faults: PASS.
- T5: day() twice: f71a9de2df2d7988 both times, the manifests equal (019e6b6488e956e6): the same as prod_C3_v1's T5 (no value changed); day() 100.6 s (8 workers).
- Built: 20260917 by job 6059, EQUAL to the T5 (file fe53813b54c993c4); 20260720 by job 6060, NO_T5 (hash ac422bf02589c83a; 1,440,000 rows, 20 names, 50 coins; file 1ea41eaf808340ac; a second run gave the same text, eb452a722a17130f). The prod_C3_v1 files are in <D>/_superseded.

## Edition 7: its tests (CLK, 7 Oct 2026)

- T1 (the edition against the one before, the same rows): job 8926 on prod_C3_v4 0af1a8fc8a89f071 against prod_C3_v3 (code/): Blocks (14 lengths, 28,000 random ranges), coin_job of BTC, SOL and TRX on 21 Jul (34,560 values, 20 names each) and at() of BTC at 3 moments: equal; job 8985 on prod_C3_v5 a0f73ce8efa78969 against v4: the same cases equal (the cpu of one coin: TRX 4.2 -> 0.6 s, SOL 7.8 -> 2.4 s, BTC 11.0 -> 5.2 s).
- T2 (planted breaks caught): job 8926: the last partial block left out, the scale of a part not applied, the cut 70 minutes too late: 3 of 3; job 8985: one day's name kept for two days, the last part of a range left out of Blocks.max, the kept windows keyed by their start only: 3 of 3.
- T3 (the values): no value changes: T5 below gives the bodies of the final parts byte for byte (19 Jul r6 and 20 Jul r7, built by prod_C3_v3, whose T3 passed: jobs 8464 and 8465, 20 of 20 each).
- T4 (stamps): job 9000: every row of both T5 files through prod_C3_v5's stamp_rows(): 1,278,720 rows stamped, 0 refused, each day.
- T5 (byte-identical to the final parts): job 8986 (t5_speed_v3.py f2dd6fea63685414: day(D, workers=8, budget_mb=4500), written by l0b_write_v2, the banner line apart): 19 Jul a231e0ad4bd91b09 = volat_l0b/20260719_r6/C3.tsv.gz (1,278,721 lines), cpu 49.4 s, day() 29.4 s, peak of the process and its children 4,980 MB; 20 Jul d82eb13cd741d54c = volat_l0b/20260720_r7/C3.tsv.gz, cpu 54.9 s, day() 29.4 s, peak 5,548 MB (pool 8834 on 21 Jul: 182 s cpu, 27.2 GB). The T5 files: work_CLK/speed/t5_8986/20260719/C3.tsv.gz and 20260720/C3.tsv.gz.

INSTALL PASS C3 prod_C3_v5.py a0f73ce8efa78969 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 8926,8985,8986,9000
