# CTXI xc_v_down_size_1h_n_prev: Volatility, share of squared minute returns from falling minutes, 1h, size, coins behind it 60 minutes ago (xc_v_down_size_1h_n_prev_V2)

Written by rawcheck/build_register.py from xc_v_down_size_1h_n_prev_V2.yaml (the source); do not edit here, edit the YAML.

Drafter CTXPROD, reviewer STRATEGY, edition 2, signed False.

## id

xc_v_down_size_1h_n_prev

## producer

CTXI

## item

V1.5 part xc_v_down_size_1h_n_prev (HANDOVER_V15_FROM_STRATEGY_20261101)

## tier

BUILD

## name

Volatility, share of squared minute returns from falling minutes, 1h, size, coins behind it 60 minutes ago

## means

The eligible count at the lag.

## example

see the edge cases

## formula

n(m - 60 min). Price source: the lab mid (C13.S05); where the lab has no mid (1 Aug to 9 Sep 2025, and 10 Sep 2025 00:00-00:59) the Binance 1 minute kline close (X1.KLPX.S01, LAYERS: a trade price, 0.42 bp from the mid at the median on 10-20 Sep), read by --price-fill. Only names that read the price alone take it (ctxp_registry_v1.price_only). Float64, no rounding beyond what is stated (round = numpy.round, 6 decimals where named). quality.known = finite and reason 0. Empty words apply in the listed order: the first that holds. Whose roster at a look-back minute: a trend move counts the coins on the roster of the UTC day of m, with their earlier mid whichever roster held them then; every other reading uses the roster of the UTC day of the minute it reads (liquidation windows and open interest at the earlier end, across midnight too). As of the minute end m = D 00:00 + 60 k; nothing after m is read.

## source

- **kind**: ours
- **ref**: playground market_metric_curve_v1.py 430067c18499ccfb, market_rolling_v1.py 06ee475573632feb; replaces column c; professional practice mapped in team/RESEARCH/plans/PLAN_CONTEXT_PRODUCER_20261101.md section 7

## inputs

| kind | ref | card | verdict | rule_in_force | stale_rule | days |
|---|---|---|---|---|---|---|
| year | C13 S05 | team/RAWCHECK/notes/MEANING/MEANING_C13_V4.yaml | CLEAN | the roster coin's cell at the minute end, field v as stored (trend_v1 reads no reason field; the census found no finite mid with a reason) | the card: empty when the book top is over 30 s old. Never carried | D and D-7 (6 h and 24 h: D and D-1) |
| clock | the coins of the part holding C13.S05 that day (BASE to 19 Jul 2026, BASE.C13 from 20 Jul), MARKET excluded |  |  |  |  |  |

## overlaps

none

## per_coin

A market reading: one MARKET row, no coin rows. Coin roster as roster_n; a 1000-coin's price and open interest are both per thousand, the dollars unchanged.

## time

All 1,440 minute ends of each built UTC day, weekends too; 00:00 reads D-1 through the same line. The first built day is 10 Sep 2025; 1 to 9 Sep 2025 hold no input and no row. Layout from 20 Jul 2026 differs, read by part_of. Roster jumps Oct 2026. A value inside a recorder hole is still written: read hole_min_5m, _1h, _24h, _7d for this window.

## output

- **group_file**: X1/day=<D>/CTXI.parquet
- **names**: 
  - **name**: S18
    - **label**: xc_v_down_size_1h_n_prev
    - **units**: count
    - **value_kind**: whole
    - **decimals**: none
    - **means**: The eligible count at the lag.
    - **never**: 
      - this is not coins now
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
- **window_days**: 8
- **no_history**: empty until the lag exists
- **fit_rule**: none
- **fifths**: none
- **flags**: none

## edge_cases

| case | input | answer |
|---|---|---|
| E1 hand | figure 5 now, 3 at the lag | change 2, at the lag 3 |
| E2 the floor | under 20 coins at either end | empty, never a neighbour |
| E3 no row at the lag | a hole at the lag | empty; the next minute may have a value |

## unit_tests

| test | planted | expect |
|---|---|---|
| test_lag_rule | planted rows in tests/test_ctxp_xcurves_v1.py test_lag_rule | exact answers in that test |
| test_figure_share_and_size | planted rows in tests/test_ctxp_xcurves_v1.py test_figure_share_and_size | exact answers in that test |
| test_family_end_to_end_and_future_plant | planted rows in tests/test_ctxp_xcurves_v1.py test_family_end_to_end_and_future_plant | exact answers in that test |
| test_same_values_as_the_playground_every_37th_minute | planted rows in tests/test_ctxp_xcurves_v1.py test_same_values_as_the_playground_every_37th_minute | exact answers in that test |
| test_future_plant_never_changes_an_earlier_minute | planted rows in tests/test_ctxp_xcurves_v1.py test_future_plant_never_changes_an_earlier_minute | exact answers in that test |

## mutants

| mutant | caught_by |
|---|---|
| M80_lag_one_off | tests/run_mutants_v1.py, receipt MUTANTS.tsv names the failing test |
| M81_n_floor_19 | tests/run_mutants_v1.py, receipt MUTANTS.tsv names the failing test |

## real_check

- **points**: 
| point | why |
|---|---|
| 2025-10-10 21:00, MARKET | the crash: move, volatility, depth, forced |
| 2025-11-07 18:15, MARKET | FIL up 147: mean and trimmed apart |
| 2025-09-20 12:15, MARKET | ASTER open interest up 1,438: one coin against the trimmed reading |
| 2025-12-30 02:15, MARKET | 52 of 52 coins at 0.035 bp: participation and size apart |
- **pass**: STRATEGY's v1_15_close CURVE_KEYS at its moments Sep-Dec 2025 and KEYS to 30 Apr 2026, counts only after Dec (ctxp_compare_x15_v1). Chosen on Sep-Dec 2025; Jan-Apr a recount on frozen rules, never a test. Not proven: raw feed, live availability, off-grid clocks, whether lines stay right, May on, usefulness for any strategy.

## meaning_check

- **pass_lines**: 
  - equals n of this store at the lag
  - empty never written as 0: a missing input gives the reason above, planted in test_first_day_reasons
- **report_only**: 
  - the empty count per reason per day (DAY_LOG.tsv; counts only from Mar 2026)
  - From the store's own figures, a plain sort: code/ctxp_meaning_curves_v1.py --x15, same seat, no shared arithmetic; GPT's rebuild is the independent proof (J6023 on). Chosen on Sep-Dec 2025; Jan-Apr a recount on frozen rules, never a test. Not proven: raw feed, live availability, off-grid clocks, whether lines stay right, May on, usefulness for any strategy.

## conclude

- **may**: 
  - coverage at the earlier end
- **never**: 
  - a prediction or a use for a strategy
  - a trend or recovery in words: a change and nothing more
  - comparable across a roster change without n
  - how large the moves were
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
