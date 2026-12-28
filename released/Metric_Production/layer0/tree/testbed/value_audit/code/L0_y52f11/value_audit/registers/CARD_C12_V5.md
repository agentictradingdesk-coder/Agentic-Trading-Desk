# C12 impulse_pullback: the card (edition 5)

**Edition 5 (CLK for the JUDGE, 7 Oct 2026; board spC; FOR CLK 11:05:18Z, 12:52:20Z and 13:01:23Z, SPEED: the same values from less memory)** = edition 4 (registers/CARD_C12_V4.md 29ea995f3a0fb3ef) with only the producer edition and the day driver: code/prod_C12_v4.py 2955da51976c9ea4 (= prod_C12_v3.py f0138edb15d9f820 with changes() reading one day at a time and one column at a time: the change mask built column by column, the first row of D against the last good row of D-1 at their common scale (edition 3 stacked the four columns of both days at one scale: on BTC of 21 Jul its one-coin peak was 8.2 GB, now 3.6 GB); a change between two rows of one day does not depend on the day's scale, and two rows of two days are compared at their common scale exactly) on code/pool_budget_v2.py 387efcfaa653891e (the coins heaviest first, at most 7,000 MB of expected peaks at once, one coin per process), and the driver work_CLK/drivers/drive_l0b_C12_v4_day.py 985747dcc64d6f95 (= the driver in force drive_l0b_C12_v3_day.py 2959566be23257e9 with only the edition and day(..., budget_mb=7000), workers 8 as before). No rule, case, setting or value changes: the rows written are edition 4's, byte for byte (part 5, edition 5's tests).


Producer C12: 2 metrics in 2 settings (edition 2: the 11 names of the P and Q families dropped). Stream: book_ticker (Binance's own top of the book, through Tardis), read through code/prod_reader_book_ticker_v2.py; quotes beside, switched off, through code/prod_reader_quotes_v2.py (the JUDGE's ruling on O1 of SOURCE_SPEC_book_ticker_V2.md: book_ticker for C12, quotes beside). Status: edition 1 defined, built and tested (the JUDGE lane, 5 Oct 2026: EDGES 35, T1 35, 5 breaks, T3 17 Sep 64,800 values 0 differ, T4, T5 d46695a73fb08157; NIGHT_LOG_20261004 03:00 and 03:07). Edition 2 (5 Oct 2026, the P1A lane for the JUDGE) = edition 1 with the owner's ruling 5 of 5 Oct 2026 (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100; DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, rows 35 to 45, D): the 11 numbers of the P and Q families (S03 to S13, empty NO_DEFINITION in edition 1) are dropped and leave C12: gone from its outputs, its settings (SETTINGS_C12_V2.tsv), its rules (rule 7), its empty reasons (NO_DEFINITION) and its cases (E9, E28, E30, E48, E50 now target S01 and S02 only); S01 and S02 and every rule they follow are unchanged; the producer edition prod_C12_v2.py and the tests ran again (part 5). Written from registers/BRIEF_C12_V1.md (its section 6 ignored; registry PRODUCER_REGISTRY_V4.tsv@a89929017940c642), registers/SOURCE_SPEC_book_ticker_V2.md and C4's card (registers/CARD_C4_V2.md, its rules cited as "C4 rule n"). Edition 3 (5 Oct 2026, the P1A lane for the JUDGE) = edition 2 with its results (part 5); no rule, setting, case or answer changed. Edition 4 (CLK for the JUDGE, 6 Oct 2026, board p4; ruling 3 B, 1j; the list of record registers/METRIC_CLOCK_FIFTHS_V1.tsv b2fe2847661005db: S01 STEP_5S, S02 STEP_30S) = edition 3 with rule 13, the clock: S01 every 5 s and S02 every 30 s, each with its quotes variant; the minute-end rows unchanged; at() unchanged; rule 9's day call reads rule 13; cases E80 to E88 and E50's rows; settings registers/SETTINGS_C12_V3.tsv (the column step_s); producer code/prod_C12_v3.py, reading code/oracle_C12_v6.py, prover code/prove_C12_v5.py; part 5 holds its tests.

**What the record says.** The brief gives the producer's line, "IMPULSE AND PULLBACK of the move into the fire (ticks)", the 13 names, and for every one: group families.py:npq_row (old code), no meaning (no e1 definition, unit or low and high reading) and no reader. The source spec names C12's ticks: "Each change of the top is a row (Q-B1): a producer counting changes or summing flow (C12 ticks, D1 order flow) reads every row; a row that repeats the top (F3) is no change." So:
- N.tick_rate_5s and N.tick_rate_30s are defined by their names and the spec: the rate of the top's changes over 5 s and 30 s (S01, S02).
- The other 11 (the P and Q families) are names only. Each needs what no record gives: the window of the move (the registry's blank "window" has no value), the fire's side, and what a leg, a push and a bar are. Old code is never a source of a definition, so they are not built: every value is empty NO_DEFINITION until the owner names them (O3, with the JUDGE's recommended readings). Edition 2: the owner DROPPED all 11 (the owner's ruling 5 of 5 Oct 2026 (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100; DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, rows 35 to 45, D): each needs a window, a leg, a push or a bar no record gives; C10, passed, gives the running leg's size, age and pullback share): they leave C12.

## 1. Purpose and meaning

**What it is.** How busy a coin's top of the book is just before a fire: the number of changes of the best bid or ask (price or amount) per second over the last 5 and 30 seconds. The impulse and pullback of the move into the fire (P, Q) were named, not defined, and are dropped (edition 2).

**What it is used for.** Is the book racing (a burst of changes) or still into the fire. Nobody reads any C12 metric today; nothing is built on it.

**How to read it.**
- S01, S02: changes per second. 0 = the top did not change in the window: a value, not empty. 2 = two changes a second. On the measured days BTC's book_ticker changes 186 to 463 times a second (F2), a thin coin about 3.
- Empty: TOP_HOLE when the top was not known through the window, NO_FILE when a file is missing, NO_ROSTER without a roster file. Never read empty as 0.
- At a fire, the window ends at the fire (both settings are fire-second readings: "the move into the fire").
- Values are rounded once to 6 decimals and written without trailing zeros (a count over 30 s is a repeating decimal).

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)







**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.** Every metric of the brief is in exactly one setting; the 11 P and Q names (S03 to S13 of edition 1) were dropped by the owner's ruling 5 of 5 Oct 2026 and are no setting.

| Setting | Kind | Window | Scope | Read at | Metrics |
|---|---|---|---|---|---|
| S01 | tick rate | 5 s | coin | fire second | N.tick_rate_5s |
| S02 | tick rate | 30 s | coin | fire second | N.tick_rate_30s |

**The scale and the limits.** Filled by the test run (T6): no measured number is written in step 1.

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | File | Days read |
|---|---|---|
| the top of the book | book_ticker_<SYMBOL>_<YYYY-MM-DD>.csv.gz, the coin's USDT perpetual | D, and D-1 for a window at the start of D (C4 rule 5) |
| beside: the top Tardis rebuilds from the depth stream | quotes_<SYMBOL>_<YYYY-MM-DD>.csv.gz | the same |
| roster | knowledge/roster/ROSTER_<monday>.csv | the week of D |
| the moment e | given by the caller (a fire second) | |

Store: Expansion disk, volat_archive/pulled_20260910_eramap/tardis/binance-futures (paths_v1.STORE). No trades, liquidation or book_snapshot_25 file is read.

**Outputs**, per setting:
- For each roster coin: a value at each step of its setting's clock in D (rule 13: S01 the 17,280 moments 00:00:00, 00:00:05, ..., 23:59:55; S02 the 2,880 moments 00:00:00, 00:00:30, ..., 23:59:30; every minute end is a step of both) and at any moment the caller names: a decimal rounded once to 6 places and written without trailing zeros, or empty with its reason.
- With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | C12, its two readers, the stamper and the settings file, each with sha16 |
| source | every file read, each with sha16 (the day's manifest) |
| as_of | e |
| known_at | the latest arrival among the changes counted and the rows in force at the window's samples (rule 6); for an empty value, e |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 30 s: the oldest top a known sample allows (C4 rule 3) |
| stale | true when the value is empty because the top went silent (TOP_HOLE) |
| empty_reason | none, or the reason |

- Beside, switched off: the same rules on the quotes stream for S01 and S02 (.quotes_off, V-QUOTES).
- Empty reasons: NO_ROSTER, NO_FILE, TOP_HOLE.
- Flags: BAD_ROW.
- NO_ROSTER and NO_FILE are A1's; TOP_HOLE and BAD_ROW are C4's. (NO_DEFINITION, the reason of S03 to S13 in edition 1, left with them in edition 2.)

## 3. Where the information comes from, and how it is processed

**Source.** The book_ticker stream as C4's card part 3 says it (SOURCE_SPEC_book_ticker_V2.md: a row is one bookTicker message, pushed on "any update to the best bid or ask's price or quantity" (Q-B1); timestamp = the event time E, local_timestamp = the arrival; a day's file reads as cut by arrival, F4; a silence over 30 s is a feed hole, F7; rows that repeat the top: 0 to 56 a day over all coins, F3). Read only through prod_reader_book_ticker_v2.py (prod_reader_quotes_v2.py beside). Moments are whole microseconds.

**Processing.** Each line is a requirement; its ruling is in brackets.
1. A change of the top (a tick): a good row whose four numbers (bid price, bid amount, ask price, ask amount) are not all equal to those of the good row before it in file order (the days in order, then each file's rows; the first good row of a day's file is compared with the last good row of the day before's file). A row the reader marks bad is never a change and is passed over: the next good row is compared with the good row before the bad one (the spec: "a row that repeats the top (F3) is no change"; O1).
2. The changes counted at e for a window of W s: those stamped after e - W and up to e, and received by e (A1 rule 1).
3. S01 and S02 = the count over W, changes per second (W = 5 s and 30 s), exact, rounded once to 6 decimals, half up (O2).
4. The window must have the top known: C4 rules 3 to 5 with the samples e, e - 1 s, ..., e - W: empty TOP_HOLE (stale) when the top is not known at a sample, NO_FILE (not stale, checked first) when a needed file is missing; the first row of D is compared with D-1's last row, so a window whose first moment has no row of D in force needs D-1's file (C4 rule 5).
5. A bad row stamped in the window (after e - W, up to e) and received by e flags the value BAD_ROW:<coin>; an empty value carries no flag (C4 rule 12, A1 O8).
6. known_at: the latest arrival among the changes counted and the rows in force at the window's samples; for an empty value, e.
7. Dropped in edition 2 (the owner's ruling 5 of 5 Oct 2026): S03 to S13 are no settings of C12 and no row is written for them (edition 1: every value empty NO_DEFINITION, not stale, known_at e). The numbers of rules 8 to 12 are kept.
8. Scope and roster: each coin of the week's roster file, read by its Binance symbol (1000PEPE stays 1000PEPEUSDT); a coin off the roster is ignored; without a roster file every value is empty NO_ROSTER (A1 rules 8, 14): the day call then has no coin to write, the call at a moment writes the coin named.
9. At a moment e every setting's window ends at e (fire second); the day call gives every setting at each step of its own clock (rule 13; edition 3: the 1,440 minute ends, C4 rule 14).
10. Every file is checked against its expected sha16; a changed file stops the run, and nothing is written (A1 rule 15).
11. Beside, switched off: the quotes stream by the same rules (.quotes_off). Rules 4 to 6 hold for it.
12. The day D runs 00:00 to 24:00 UTC; its minute ends are 00:00 to 23:59 (C4 rule 17).
13. The clock (edition 4; ruling 3 B, confirmed 17:10Z, 1j; the list of record registers/METRIC_CLOCK_FIFTHS_V1.tsv b2fe2847661005db). day(D) gives each setting at every step of its own clock (SETTINGS_C12_V3.tsv, step_s): S01 every 5 s, the 17,280 moments 00:00:00, 00:00:05, ..., 23:59:55 of D; S02 every 30 s, the 2,880 moments 00:00:00, 00:00:30, ..., 23:59:30. At a step P the value is the setting's value with e = P: rules 1 to 6 read at P (the samples P, P - 1 s, ..., P - W; the changes stamped after P - W and up to P and received by P). Its stamps are those of a minute-end row (as_of P; known_at by rule 6; stale by rule 4). The quotes variant follows its base's clock (the JUDGE, 5 Oct 2026, Q4: a variant at its base's clock). Every minute end is a step of both clocks: the row there is the row of edition 3, field for field. The read at a moment (rule 9) does not change. A setting gives no row between its own steps (E84).

**OPEN choices** (the recommended one first, applied; the JUDGE ruled each as recommended, 5 Oct 2026, for the owner to confirm).
- O1 What a tick is. A (applied): any change of the four numbers of the top (Binance pushes a row on any change of price or quantity, Q-B1). B: a change of the best bid or ask price only (not carried: plant_Q3_v1 plants no change of an amount alone, so no case could hold it).
- O2 The rate. A (applied): changes per second. B: the count in the window.
- O3 The P and Q families (11 metrics, names only). RULED by the owner, 5 Oct 2026 (ruling 5, DEFINITIONS_OWED_20261005 rows 35 to 45): D, all 11 dropped; they leave C12 in edition 2. Before the ruling: A (applied): not built, empty NO_DEFINITION, until the owner names them. The JUDGE's recommended reading, for the owner: the impulse = the move of the mid from the last extreme against the fire's side to e, within a window W the owner names (registry blank "window"); impulse_bps its size in basis points, impulse_dur_s its time from that extreme, impulse_speed_bps_s their quotient, impulse_accel the speed of its last half over its first; s_since_extreme the seconds since the mid's last extreme with the fire; retrace_share and pullback_share the share of the impulse given back since that extreme; impulse_legs, failed_pushes, best_failed_push_share and last_bar_share need a leg, a push and a bar (a reversal size and a bar length) the owner names. Each needs the fire's side, an input C12 does not read today. B: define them from the old code (families.py:npq_row): refused by the law (old code is never a source of a definition).

## 4. Edge cases

Each case is a small planted input and its exact answer, written as data in EDGES_C12_V1.tsv (the plant grammar: code/plant_Q3_v1.py's docstring, read by code/oracle_C12_v1.py). The background is C4's (CARD_C4_V2 part 4): rows at second 5 of every 10 s, received at their stamps, the top unchanged (bid 99.99, ask 100.01, amounts 1) until a planted change, so a background row repeats the top and is no tick; a planted change is one tick, the background rows after it repeat the new top. Day D = 2026-08-21, m = 12:00 unless said; roster BTC and ETH unless said; times are seconds from m; a coin answer is BTC's unless a coin is named.

**Shared: A1's stream cases, by A1's ids, planted on the book_ticker stream:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | BTC's book_ticker file of D changes after its sha16 is taken | every setting refused |
| E2 | arrival | a change at -2 s received 1 s after m | S01 0 (known_at -5) |
| E3 | arrival | the same change received exactly at m | S01 0.2 (known_at 0) |
| E4 | the feed silent | no BTC row between -45 and +15 s | S01 and S02 empty TOP_HOLE, stale |
| E7 | midnight | at 00:00, a change at -2 s (in D-1) | S01 0.2 |
| E8 | end of day | at 23:59, a change at -2 s | S01 0.2 |
| E9 | stamps | a change at -3 s received at -1 s | S01 0.2, known_at -1 |
| E16 | a bad row | a crossed row at -2 s | S01 0 and S02 0, flagged BAD_ROW:BTC |
| E21 | roster | roster 1000PEPE and ETH; 1000PEPE changes at -2 s | 1000PEPE (read as 1000PEPEUSDT): S01 0.2 |
| E21a | a coin off the roster | SOL changes; SOL is not on the roster | no SOL row |
| E26 | files | BTC's book_ticker file of D missing | S01 empty NO_FILE, not stale; quotes beside 0 |
| E28 | quiet | no planted row | S01 and S02 0 |
| E30 | no roster | no roster file; a fire 30 s after m | S01 and S02 empty NO_ROSTER |
| E36 | midnight file | at 00:00, BTC's file of D-1 missing | S01 empty NO_FILE |
| E38 | order of reasons | BTC's file of D missing and the silence of E4 | S01 empty NO_FILE |
| E40 | flags of an empty value | a crossed row at -2 s and the silence of E4 | S01 empty TOP_HOLE, no flag |
| E47 | known_at | changes at -3 s (received -2 s) and -1.5 s (received -0.5 s) | S01 0.4, known_at -0.5 |
| E48 | stale | the silence of E4 | S01 stale |
| E49 | late rows | a change stamped 0.5 s after m | S01 0 |
| E50 | a full day | a whole day | 17,280 rows for S01 and 2,880 for S02, each per coin (rule 13; edition 3: 1,440 each) |

**C12's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E60 | one change | to 101 at -2.5 s | S01 0.2; S02 0.033333 |
| E61 | the 5 s start | a change exactly at -5 s | S01 0 (not after e - 5 s); S02 0.033333 |
| E62 | just inside | a change at -4.999999 s | S01 0.2 |
| E63 | at e | a change exactly at m | S01 0.2 |
| E64 | a repeated top | 101 at -3 s, 101 again at -2 s | S01 0.2 (the second repeats the top) |
| E65 | there and back | 101 at -3 s, 100 at -2 s | S01 0.4 |
| E66 | many | 30 changes, one every second from -29.5 to -0.5 s | S01 1; S02 1 |
| E67 | a bad row between | 101 at -3 s, a crossed row at -2 s, 101 at -1 s | S01 0.2 flagged BAD_ROW:BTC (the row of -1 repeats the good row before the bad one) |
| E68 | the first row of D | at 00:00, a fire 6 s after m | S01 0: D's first row (+5 s) repeats D-1's last (-5 s) |
| E68a | the first row of D a change | at 00:00, 101 at +4 s, a fire 6 s after m | S01 0.2 |
| E69 | the first row of D, D-1 missing | at 00:00, BTC's file of D-1 missing, a fire 6 s after m | S01 empty NO_FILE |
| E70 | a hole only S02 reads | no BTC row between -65 and -15 s | S01 0; S02 empty TOP_HOLE |
| E71 | stamped before, received inside | a change at -6 s received at -1 s | S01 0; S02 0.033333 |
| E72 | a fire | changes at +20.5 s and +27 s; a fire 30 s after m | S01 0.2; S02 0.066667 |
| E79 | quotes beside | a change at -2.5 s in quotes only | S01 and S02 0; beside 0.2 and 0.033333 |

**The clock (edition 4, rule 13; at step+s = the day row s seconds after m):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E80 | a 5 s step that is not a minute end | to 101 at +3 s; read at step+5 | S01 0.2; S02 no row |
| E81 | a 30 s step that is not a minute end | to 101 at +12 s; read at step+30 | S01 0 (no change in (m + 25 s, m + 30 s]); S02 0.033333 |
| E82 | the first 5 s step of D, D-1 missing | at 00:00, BTC's file of D-1 missing, to 101 at +3 s; step+5 | S01 empty NO_FILE (the sample 00:00:00 reads D-1's top) |
| E83 | the last 5 s step of D | at 23:59, to 101 at +52 s; step+55 (23:59:55) | S01 0.2 |
| E84 | between the steps | to 101 at +1 s; step+2 | S01 and S02 no row |
| E85 | stamped in the step before, received in this one | to 101 at +3 s received at +7 s; step+10 | S01 0 (it counts in no 5 s step) |
| E86 | the same change at the 30 s step | as E85; step+30 | S02 0.033333 (received by m + 30 s) |
| E87 | quotes beside at a step | a change at +3 s in quotes only; step+5 | S01 0; beside 0.2 |
| E88 | the stamps at a step | to 101 at +7 s received at +9 s; step+10 | S01 0.2, known_at 9 (the change arrived after the background row of +5 s) |

## 5. Test cases (edition 4, CLK, 6 Oct 2026: prod_C12_v3.py f0138edb15d9f820, SETTINGS_C12_V3.tsv 1378d2bf4f85cb14, EDGES_C12_V3.tsv; run 6 Oct 2026)

| Test | What runs | Passes when | Result |
|---|---|---|---|
| T1 Edge cases | the 44 cases planted as files (plant_Q3_v1.py), through prod_C12_v3.py by prove_C12_v5.py (a step+s case: the day row s seconds after m) | every answer, flag, stamp and variant exact | PASS: 44 of 44 (job 8411, 20.5 s, 2 workers) |
| T2 Two readings | edges_check_v14.py --card with oracle_C12_v6.py | SELFTEST ALL EXPECTATIONS HOLD; EDGES C12 PASS | PASS on the installed files (registers/CARD_C12_V4.md, EDGES_C12_V3.tsv): SELFTEST ALL EXPECTATIONS HOLD; EDGES C12: 44 cases, 2 settings: PASS |
| Breaks | prove_C12_v5.py --break: (1) every setting at the minute ends only; (2) a step's value read at the minute end before it; (3) each value written one step after its moment | every break fails a case | CAUGHT (job 8411): minute_only 12 failures, value_minute 7, shift 34 |
| T3 Real days | 17 Sep and 20 Jul: every row at a minute end against the final l0b file (edition 3), field for field, and against edition 3 run on the same packs; every row at the other steps against edition 3's own reading at that step (prod_C12_v2.coin_rows) for every coin, and against the independent reading on the raw rows (oracle_C12_v6.real_day_steps) for BTC, ETH and PENGU; the one-clock checks: every as_of on the 5 s grid, the identity 30 x S02 = 5 x the 6 S01 of its 30 s (changes counted), no value known after its as_of | 0 differences not explained | PASS, 0 differences not explained (jobs 8426 and 8427, test work_CLK/tests/clk1_C12_v1.py 2c55f3e849ba8f55): every minute-end row equal to the sealed file and to edition 3 run on the same packs (276,480 and 288,000 rows); every row of S01, S02 and their quotes at every step equal to edition 3's own reading there (1,935,360 and 2,016,000); oracle_C12_v6.real_day_steps on BTC, ETH, PENGU 40,320 rows each, 0 differ; 2,000 random seconds read by the time law (384,000 and 400,000 rows in force, each at its step and equal). The one-clock checks: 0 rows off the 5 s grid or their step; the identity 30 x S02 = 5 x the 6 S01 of its 30 s in changes counted, 0 unexplained (book 17 Sep: 138,192 coin-steps, 108,941 exact, 29,251 differ by 122,289 changes received after their 5 s step; 20 Jul: 143,950, 119,633, 24,317, 118,527; work_CLK/clk1_C12_<job>_<D>_diff.tsv); 0 rows known after their as_of (lah_lookahead_v2 census, work_CLK/lah_C12_8426, lah_C12_8427) |
| T4 Stamps and empties | every row of T3 through stamp_rows | the 8 stamps filled; empty never 0; known_at never after as_of | PASS: 1,935,360 (17 Sep) and 2,016,000 (20 Jul) rows stamped, 0 faults |
| T5 Same bytes | day() twice | identical | PASS: faac07158d0cfcc7 twice (17 Sep), 48d70b8512eb88b7 twice (20 Jul) |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as real files (plant_Q3_v1.py), run through the producer (prove_C12_v4.py on prod_C12_v2.py; edition 1: prove_C12_v3.py on prod_C12_v1.py) | every exact answer, flag, stated stamp and variant; the changed file refused |
| T2 Two readings | each case through oracle_C12_v4.py (edition 1: oracle_C12_v3.py): edges_check_v14.py --card --selftest | ALL EXPECTATIONS HOLD; EDGES PASS |
| Breaks | one rule changed in memory (the window start, received by, the repeated top, the bad row passed over) | every break fails a case |
| T3 Real day | 17 Sep: S01, S02 and the quotes beside, every minute end, for 3 coins, against oracle_C12_v4.real_day on the runner (edition 1: oracle_C12_v3) | equal; every difference explained |
| T4 Stamps and empties | every value through stamp_rows | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | day() run twice on 17 Sep | the same hash |
| T6 Levels | from T3 | the scale written into part 1 (a later edition) |

**Results of edition 2 (5 Oct 2026, the P1A lane; runner job 5982; prod_C12_v2.py 88c8ec8e7a8b5eb8, oracle_C12_v4.py 9f35288b9ba17b58, prove_C12_v4.py a3e6c51572875fe7, SETTINGS_C12_V2.tsv 6f097ea99e348e53, EDGES_C12_V2.tsv b348a28fb5a1006d).**
- T2: edges_check_v14.py --producer C12 --tag C12 --card ../registers/CARD_C12_V2.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES C12: 35 cases, 2 settings: PASS (2.8 s).
- T1: 35 cases planted (11.9 s) and run through prod_C12_v2 from EDGES_C12_V2.tsv: PASS (14.5 s, 8 workers).
- Breaks (prove_C12_v4 --break, applied in every worker through the pool initializer): 5 of 5 caught: B1 the window from e - W included 1 failure; B2 received by dropped 2; B3 every good row a change 13; B4 a bad row compared 3; B5 no day before at a window's first moment 1.
- T3 17 Sep: BTC, PEPE, ICP, S01, S02 and the quotes beside at every minute end against oracle_C12_v4.real_day: 17,280 values compared, 0 differ.
- T4: 276,480 values stamped, 0 faults; no empty value on the day.
- T5: day() twice: 392f9a28292c273a and 392f9a28292c273a, the manifests equal: PASS (86.8 s and 79.3 s, 8 workers; 276,480 rows in 4 names: S01, S02 and their .quotes_off; S03 to S13 are gone).
- T6 (17 Sep, 48 coins): S01 69,120 values, p5 2, p50 16.8, p95 140.2, lowest 0, highest 2,473.4 changes a second; S02 p5 3.93333, p50 19.1333, p95 159.533, lowest 0.366667, highest 2,243.07; the middle minute per coin from AERO 4 (S01) and 4.56667 (S02) to ETH 204 (S01) and BTC 274.967 (S02).
- Built: 20260917 by job 6001, EQUAL to the T5 (file 858927a088ed2182); 20260720 by job 6002, NO_T5 (hash 8990437691f91eef; 288,000 rows, 4 names, 50 coins; file 0b7629e4ddfb4ddb; a second run gave the same text, 51d28ac258649990). The prod_C12_v1 files are in <D>/_superseded.

## Edition 5: its tests (CLK, 7 Oct 2026)

- T1 (the edition against the one before, the same rows): job 8926 (c12_t1_v1.py cd7983fc69094311 on prod_C12_v4 2955da51976c9ea4 against prod_C12_v3): 6 planted pairs of days (a scale change; bad rows between and at the edges; D-1 missing; D-1 all bad; one good row each day; a change in a quantity only across the days at two scales) and the real changes of 21 Jul (BTC 53,072,700 and 3,400,764; SOL 21,911,607 and 2,799,683; TRX 1,561,509 and 844,984, book_ticker and quotes): equal.
- T2 (planted breaks caught): job 8926: the boundary row always a change; the boundary at the raw values: 2 of 2.
- T3 (the values): no value changes: T5 below gives the bodies of the final parts byte for byte (19 Jul r6 and 20 Jul r7, built by prod_C12_v3, whose T3 passed: jobs 8426 and 8427, 18 of 18 each).
- T4 (stamps): job 9015: every row of both T5 files through prod_C12_v4's stamp_rows(): 1,491,840 rows stamped, 0 refused, each day.
- T5 (byte-identical to the final parts): job 8889 (t5_speed_v2.py ce2af46f63c6b275: day(D, packs_new, workers=8, budget_mb=7000), written by l0b_write_v2, the banner line apart): 19 Jul 87cd3987015721a2 = volat_l0b/20260719_r6/C12.tsv.gz (1,491,841 lines), cpu 70.9 s, day() 36.5 s, peak of the process and its children 7,257 MB; 20 Jul 36d0a94cb5d7b4e6 = volat_l0b/20260720_r7/C12.tsv.gz, cpu 85.5 s, day() 38.1 s, peak 9,334 MB (pool 8834 on 21 Jul: 25.3 GB). The T5 files: work_CLK/speed/t5_8889/20260719/C12.tsv.gz and 20260720/C12.tsv.gz.

INSTALL PASS C12 prod_C12_v4.py 2955da51976c9ea4 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 8926,8889,9015
