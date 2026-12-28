# CTXB w_fund_24h_n_up: Funding, mean estimate, 24h: how many coins are above 0 (w_fund_24h_n_up_V1)

Written by rawcheck/build_register.py from w_fund_24h_n_up_V1.yaml (the source); do not edit here, edit the YAML.

Drafter CTXPROD, reviewer STRATEGY, edition 1, signed False.

## id

w_fund_24h_n_up

## producer

CTXB

## item

V1.1 market reading w_fund_24h_n_up (HANDOVER_V11_READINGS_FROM_STRATEGY_20261101)

## tier

BUILD

## name

Funding, mean estimate, 24h: how many coins are above 0

## means

How many coins are up, literally; report with n. Per coin: the coin's mean funding estimate over the window, per 8 hours; an estimate, never a payment.

## example

see the edge cases

## formula

W = 24h. Per coin: the mean of E1.S01 over the minute ends in (m - W, m], coin over time first, at least 90 pct known; 10 decimals. Over the roster of the UTC day of m, coins sorted by name: the coins with a value above 0 at the printed decimals. Float64, no rounding beyond what is stated (round = numpy.round, 6 decimals where named). quality.known = finite and reason 0. Empty words apply in the listed order: the first that holds. Whose roster at a look-back minute: a trend move counts the coins on the roster of the UTC day of m, with their earlier mid whichever roster held them then; every other reading uses the roster of the UTC day of the minute it reads (liquidation windows and open interest at the earlier end, across midnight too). As of the minute end m = D 00:00 + 60 k; nothing after m is read.

## source

- **kind**: ours
- **ref**: playground market_windows_v1.py 61c14d5dacc2bba0, market_windows2_v1.py 329acf3d4b19b9ab, market_windows3_v1.py 5d088cd909eb4ce9; replaces column ('SLICE2', 'fund', 1440, 'n_up'); professional practice mapped in team/RESEARCH/plans/PLAN_CONTEXT_PRODUCER_20261101.md section 7

## inputs

| kind | ref | card | verdict | rule_in_force | stale_rule | days |
|---|---|---|---|---|---|---|
| year | E1 S01 | team/RAWCHECK/notes/MEANING/MEANING_E1_V2.yaml | CLEAN | the coin's cell at m, known | none: an unknown cell leaves the coin out | D |
| clock | the coins of the part holding C13.S05 that day (BASE to 19 Jul 2026, BASE.C13 from 20 Jul), MARKET excluded |  |  |  |  |  |

## overlaps

none

## per_coin

A market reading: one MARKET row, no coin rows. Coin roster as roster_n; a 1000-coin's price and open interest are both per thousand, the dollars unchanged.

## time

All 1,440 minute ends of each built UTC day, weekends too; 00:00 reads D-1 through the same line. The first built day is 10 Sep 2025; 1 to 9 Sep 2025 hold no input and no row. Layout from 20 Jul 2026 differs, read by part_of. Roster jumps Oct 2026. A value inside a recorder hole is still written: read hole_min_5m, _1h, _24h, _7d for this window.

## output

- **group_file**: X1/day=<D>/CTXB.parquet
- **names**: 
  - **name**: S63
    - **label**: w_fund_24h_n_up
    - **units**: count
    - **value_kind**: whole
    - **decimals**: none
    - **means**: How many coins are up, literally; report with n
    - **never**: 
      - this is not a market index
- **grid**: minute
- **cadence**: minute end (1,440 rows a day, MARKET only, u = 00:00 to 23:59 of D)
- **as_of_rule**: as_of = u (stored as the offset o = 0)
- **known_at_rule**: known_at = u on every row, empty rows too, so known_at <= as_of. known_at_kind MODEL_AVAILABLE_AT: lab rows, no arrival clock; never used where an order claim needs OBSERVED
- **empty_reasons**: 
| reason | when |
|---|---|
| NO_INPUT | never written empty |
| NO_HISTORY | never for this count: it is written as a count; the word is the checker's for a window |
- **stale_rule**: stale = 0 on every row: staleness is in the inputs' own rules above and in the coverage names; a stale-marked liquidation input is kept as stored and named on this card
- **max_staleness_s**: 60
- **window_days**: 2
- **no_history**: empty until the window and its usual exist; never filled
- **fit_rule**: none
- **fifths**: none
- **flags**: none

## edge_cases

| case | input | answer |
|---|---|---|
| E1 hand | 23 coins with values -500, -4, -3, -1, 0, 1 to 17, 500 and one missing | n 23, missing 1, up 18, down 4, zero 1, median 7 |
| E2 the floor | 19 coins; then 20 | under 20 the counts stay and sizes and names are empty UNDER_20 |
| E3 the window | the earlier end falls before the first built day | the coin has no value; never a shorter window |

## unit_tests

| test | planted | expect |
|---|---|---|
| test_known_mean_needs_90_pct | planted rows in tests/test_ctxp_windows_v1.py test_known_mean_needs_90_pct | exact answers in that test |
| test_same_values_as_the_playground | planted rows in tests/test_ctxp_windows_v1.py test_same_values_as_the_playground | exact answers in that test |
| test_same_values_as_the_playground_every_37th_minute | planted rows in tests/test_ctxp_windows_v1.py test_same_values_as_the_playground_every_37th_minute | exact answers in that test |
| test_future_plant_never_changes_an_earlier_minute | planted rows in tests/test_ctxp_windows_v1.py test_future_plant_never_changes_an_earlier_minute | exact answers in that test |
| test_round_trip_through_the_one_writer | planted rows in tests/test_ctxp_windows_v1.py test_round_trip_through_the_one_writer | exact answers in that test |

## mutants

| mutant | caught_by |
|---|---|
| M70_mean_floor_80_pct | tests/run_mutants_v1.py, receipt MUTANTS.tsv names the failing test |
| M50_trim_two_per_tail | tests/run_mutants_v1.py, receipt MUTANTS.tsv names the failing test |

## real_check

- **points**: 
| point | why |
|---|---|
| 2025-10-10 21:00, MARKET | the crash: move, volatility, depth, forced |
| 2025-11-07 18:15, MARKET | FIL up 147: mean and trimmed apart |
| 2025-09-20 12:15, MARKET | ASTER open interest up 1,438: one coin against the trimmed reading |
| 2025-12-30 02:15, MARKET | 52 of 52 coins at 0.035 bp: participation and size apart |
- **pass**: STRATEGY's files, every 15 minute moment: LADDER 56689d200fd1b8b7, FORCED_W 74a5a3bd2e8a0df4, SLICE2 7e655ddc5f2d3d53 Sep-Dec; SLICE3, FORCED_W_MAG, KEYS b4f01bd8eb3680e8 to 30 Apr 2026: 0 differences, a last digit named where their sums began elsewhere (ctxp_compare_w11_v1, Mar and Apr counts only), on a proof store whose reference starts 12 Sep. Windows chosen on Sep-Dec 2025; 30 d on Sep-Apr, development; Jan-Apr recounted on frozen cuts, not a test. Not proven: raw exchange data, live availability, every minute, May on, usefulness for any strategy. Receipts of job 20266196.

## meaning_check

- **pass_lines**: 
  - up + down + zero = n at every minute
  - equals a coin-by-coin recount from the lab cells at the moments
  - empty never written as 0: a missing input gives the reason above, planted in test_first_day_reasons
- **report_only**: 
  - the empty count per reason per day (DAY_LOG.tsv; counts only from Mar 2026)
  - Relations and recount on Sep-Dec 2025 by code/ctxp_meaning_windows_v1.py, written by this seat, sharing no arithmetic with the producer. GPT's own rebuild of the keys and displays is the independent proof (J927, J930, J937). Windows chosen on Sep-Dec 2025; 30 d on Sep-Apr, development; Jan-Apr recounted on frozen cuts, not a test. Not proven: raw exchange data, live availability, every minute, May on, usefulness for any strategy.

## conclude

- **may**: 
  - Funding, mean estimate over 24h across the eligible coins at this minute, literally
- **never**: 
  - the whole market on every venue: tracked coins on Binance only
  - a prediction or a use for a strategy
  - comparable across a roster change without n
  - anything after a fire or about money: a description of the market at the minute

## readers

mc_v16 today through the playground file; the walk-forward reader STRATEGY builds

## implementation

- **how**: vectorised over the minutes of the day, one process, each input read once and kept while a look-back needs it
- **kernel**: new: ctxp_kernels_v1, the playground arithmetic in one file
- **memory_mb**: 450
- **seconds_share**: 0.02

## data_checks

| what | who |
|---|---|
| input census: every input code on every day (job 20265661) | CTXPROD |
