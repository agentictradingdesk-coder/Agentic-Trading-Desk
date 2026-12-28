# CTXM mr_spread_median: spread width, 5 minutes: the middle coin's spread ratio (mr_spread_median_V1)

Written by rawcheck/build_register.py from mr_spread_median_V1.yaml (the source); do not edit here, edit the YAML.

Drafter CTXPROD, reviewer STRATEGY, edition 1, signed False.

## id

mr_spread_median

## producer

CTXM

## item

V1 market reading mr_spread_median (HANDOVER_V1_READINGS_FROM_STRATEGY_20261101)

## tier

BUILD

## name

spread width, 5 minutes: the middle coin's spread ratio

## means

The middle coin's spread ratio. Quote width, not the full cost of a trade. No separate record was found.

## example

see the edge cases

## formula

per coin: spread = 2 x X1.COST.S01 x mid / 10,000 (full quote width in price units); ratio = its median over the 5 minute ends m-4 .. m with a value, over its own median over m-1439 .. m-1; empty under 720 values or a median not above 0; 9 decimals. the median ratio; empty under 20 coins. Float64, no rounding beyond what is stated (round = numpy.round, 6 decimals where named). quality.known = finite and reason 0. Empty words apply in the listed order: the first that holds. Whose roster at a look-back minute: a trend move counts the coins on the roster of the UTC day of m, with their earlier mid whichever roster held them then; every other reading uses the roster of the UTC day of the minute it reads (liquidation windows and open interest at the earlier end, across midnight too). As of the minute end m = D 00:00 + 60 k; nothing after m is read.

## source

- **kind**: ours
- **ref**: playground market_readings_v1.py a64f1fe7ff25dc6b, forced_pair_v1.py 59e088a4e18b5cef, forced_magnitude_v1.py d140eff80b62780d, market_numbers_v1.py d103fd0cbbf5e43e, market_buckets_v1.py prior() 4dc0056790ac2977, half_roster_v1.py 370e72399269dfb5, half_roster_v2.py 29a696cfdc9b02f5; replaces column spread.median; professional practice mapped in team/RESEARCH/plans/PLAN_CONTEXT_PRODUCER_20261101.md section 7

## inputs

| kind | ref | card | verdict | rule_in_force | stale_rule | days |
|---|---|---|---|---|---|---|
| year | X1.COST S01 | team/RAWCHECK/notes/BUILD/COST/PRODUCER_COST_V1.yaml | LIMITS | the coin's cell at each minute end, known | none: an unknown cell is left out | D, D-1, D-2 |
| year | C13 S05 | team/RAWCHECK/notes/MEANING/MEANING_C13_V4.yaml | CLEAN | the roster coin's cell at the minute end, field v as stored (trend_v1 reads no reason field; the census found no finite mid with a reason) | the card: empty when the book top is over 30 s old. Never carried | D and D-7 (6 h and 24 h: D and D-1) |
| clock | the coins of the part holding C13.S05 that day (BASE to 19 Jul 2026, BASE.C13 from 20 Jul), MARKET excluded |  |  |  |  |  |

## overlaps

none

## per_coin

A market reading: one MARKET row, no coin rows. Coin roster as roster_n; a 1000-coin's price and open interest are both per thousand, the dollars unchanged.

## time

All 1,440 minute ends of each built UTC day, weekends too; 00:00 reads D-1 through the same line. The first built day is 10 Sep 2025; 1 to 9 Sep 2025 hold no input and no row. Layout from 20 Jul 2026 differs, read by part_of. Roster jumps Oct 2026. A value inside a recorder hole is still written: read hole_min_5m, _1h, _24h, _7d for this window.

## output

- **group_file**: X1/day=<D>/CTXM.parquet
- **names**: 
  - **name**: S97
    - **label**: mr_spread_median
    - **units**: ratio
    - **value_kind**: float
    - **decimals**: none
    - **means**: The middle coin's spread ratio
    - **never**: 
      - this is not the cost of a trade
- **grid**: minute
- **cadence**: minute end (1,440 rows a day, MARKET only, u = 00:00 to 23:59 of D)
- **as_of_rule**: as_of = u (stored as the offset o = 0)
- **known_at_rule**: known_at = u on every row, empty rows too, so known_at <= as_of. known_at_kind MODEL_AVAILABLE_AT: lab rows, no arrival clock; never used where an order claim needs OBSERVED
- **empty_reasons**: 
| reason | when |
|---|---|
| NO_VALUE | no coin qualifies |
| NO_HISTORY | never for this count: it is written as a count; the word is the checker's for a window |
- **stale_rule**: stale = 0 on every row: staleness is in the inputs' own rules above and in the coverage names; a stale-marked liquidation input is kept as stored and named on this card
- **max_staleness_s**: 60
- **window_days**: 1
- **no_history**: empty until 720 history minutes exist
- **fit_rule**: none
- **fifths**: none
- **flags**: none

## edge_cases

| case | input | answer |
|---|---|---|
| E1 the minute is not its own history | one spike at minute m | the 5 minute median holds; the base holds: ratio 1 |
| E2 five minutes at 4 times | the last 5 minutes at 8, the rest 2 | ratio 4 |
| E3 the floor | 719 history values; then 720 | empty; then a value |

## unit_tests

| test | planted | expect |
|---|---|---|
| test_coin_ratio_hand_history_excludes_the_minute | planted rows in tests/test_ctxp_market_v1.py test_coin_ratio_hand_history_excludes_the_minute | exact answers in that test |
| test_same_values_as_the_playground_every_37th_minute | planted rows in tests/test_ctxp_market_v1.py test_same_values_as_the_playground_every_37th_minute | exact answers in that test |
| test_future_plant_never_changes_an_earlier_minute | planted rows in tests/test_ctxp_market_v1.py test_future_plant_never_changes_an_earlier_minute | exact answers in that test |
| test_round_trip_through_the_one_writer | planted rows in tests/test_ctxp_market_v1.py test_round_trip_through_the_one_writer | exact answers in that test |

## mutants

| mutant | caught_by |
|---|---|
| M52_range_15_marks | tests/run_mutants_v1.py, receipt MUTANTS.tsv names the failing test |
| M55_wider_not_strict | tests/run_mutants_v1.py, receipt MUTANTS.tsv names the failing test |
| M53_ratio_holds_the_minute | tests/run_mutants_v1.py, receipt MUTANTS.tsv names the failing test |

## real_check

- **points**: 
| point | why |
|---|---|
| 2025-10-10 21:00, MARKET | the crash: move, volatility, depth, forced |
| 2025-11-07 18:15, MARKET | FIL up 147: mean and trimmed apart |
| 2025-09-20 12:15, MARKET | ASTER open interest up 1,438: one coin against the trimmed reading |
| 2025-12-30 02:15, MARKET | 52 of 52 coins at 0.035 bp: participation and size apart |
- **pass**: V1_MOMENTS.tsv 09686301d3076059, every moment from 12 Sep 2025 to 30 Apr 2026 (22,176), compared at its printed decimals, coin names as text: 0 mismatches, on a proof store whose reference starts 12 Sep (--ref-first 1757635200; receipts of job 20265872; Mar and Apr by counts only). mr_prior_fund_median prints 6 decimals there; the store keeps the fuller number.

## meaning_check

- **pass_lines**: 
  - equals a recount
  - equals a recount
  - empty never written as 0: a missing input gives the reason above, planted in test_first_day_reasons
- **report_only**: 
  - the empty count per reason per day (DAY_LOG.tsv; counts only from Mar 2026)
  - Recount and relations on Sep-Dec 2025 by tools code/ctxp_meaning_market_v1.py, written by this seat, sharing no arithmetic with the producer. GPT's own rebuild is the independent proof: V1_SCOPED_FINAL_PROOF_20261101. Not proven: raw exchange data, live availability, every minute outside the moments, months after 30 Apr 2026. Values read here on Sep-Dec 2025; Jan-Apr 2026 counts only.

## conclude

- **may**: 
  - the typical coin's spread for itself
- **never**: 
  - the cost of a trade: quote width only
  - a value for a coin: a market count
  - wider in bp: the spread is in price units, so a coin up 20 pct with the same bp spread reads wider (as the playground)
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
