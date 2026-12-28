# PRODUCER RETX (PRODUCER_RETX_V1)

Written by rawcheck/build_register.py from PRODUCER_RETX_V1.yaml (the source); do not edit here, edit the YAML.

Drafter TREE, reviewer METRIC_AUDIT, edition 3, signed True by EDGE1 2026-10-18T20:58:08Z.

## producer

RETX

## owner

TREE

## means

The coins' moves beyond BTC, at every minute end, on Binance USDT-M mids and trades (the year's C1 and B1): each coin's 3-day Dimson beta to BTC and its residual spread (R1), the 15 and 60 minute residual returns (R2), the BTC-led share rebuilt from C2 S09 (R3, valued only in minutes when BTC moved), and a test of the residual reversal after taker-driven moves (R4, BUILD_TEST). R5 (lead-lag) is LOW. A producer on year inputs only: no raw reader, no CARRY, days in parallel.

## metrics

- 
  - **id**: R1
  - **card**: RETX/R1_V1
  - **names**: 
    - S01
    - S02
- 
  - **id**: R2
  - **card**: RETX/R2_V1
  - **names**: 
    - S03
    - S04
- 
  - **id**: R3
  - **card**: RETX/R3_V1
  - **names**: 
    - S05
    - S06
    - S07
- 
  - **id**: R4
  - **card**: RETX/R4_V1
  - **names**: 
    - S08
    - S09
- 
  - **id**: R5
  - **card**: RETX/R5_V1
  - **names**: 
    - none yet (LOW; S10 to S12 reserved when built, R5_V1)

## inputs

| kind | ref | card | verdict | rule_in_force | stale_rule | days | sha16_rule |
|---|---|---|---|---|---|---|---|
| year | C1 S12, S13, S25 on each coin's row; S16, S18 (and S15 for the raw check) on the one BTC row (scope BTC, CARD_C1_V11 rule 10); B1 S01, S02 | BASIC_C1_V5 95244119, MEANING_B1_V4 (LAYER_REGISTER_V32 e249ce94 C1 CLEAN, B1 S01, S02 LIMITS) | LIMITS | B's rows at the minute ends as written (C1's 5 s rows filtered to whole minutes) | B's empties are never values (each card) | D-4's last minute ends (R1's lags at u = 00:00, 00:01: 23:58, 23:59; R5's windows when built), D-3 to D (R1's 4,320 minute ends, R3's m_B), D-1 and D (R4's 15 minutes); each B file checked against its MANIFEST_L0BIN parquet_sha16 (ADDON_ARCHITECTURE_V3 6) |  |
| file | the roster file of D's week, knowledge/roster/ROSTER_<monday>.csv |  |  | the coins of the week's roster | no roster file gives NO_ROSTER for every coin and MARKET | D | the roster file's sha16 goes into D's manifest |

## raw_check

Per day, before writing, at every minute end of D: (a) BTCUSDT's C1 S25 equals the BTC row's C1 S15 / 100 (the same 60 s mid return: 8 decimals of a fraction against 6 of a percent, equal as decimals); (b) BTCUSDT's C1 S12 = the BTC row's C1 S16 and its S13 = the BTC row's S18 (the same mids), so R2's S03 = S04 = 0 there; (c) R1's running-sums beta and residual spread equal numpy.linalg.lstsq on the same window (the brute twin) within 1e-9 relative at 20 seeded coin-minutes. A minute end that differs is named in MANIFEST_X1_<D>_RETX.tsv with both values; a day with a difference outside the named cases is not sealed (the threshold is EDGE1's).

## output

- **file**: X1/day=<D>/RETX.parquet
- **names**: 
  - S01
  - S02
  - S03
  - S04
  - S05
  - S06
  - S07
  - S08
  - S09
- **rows_per_day**: 7 coin names (S01 to S05, S08, S09) x roster coins x 1,440 (52 coins = 524,160) and 2 MARKET names (S06, S07) x 1,440 = 2,880: 527,040 rows
- **disk_mb_per_day**: 5

## stamps

- **row**: 
  - as_of_us
  - known_at_us
  - stale
  - empty_reason
  - flags
- **file**: MANIFEST_X1_<D>_RETX.tsv: the producer's code files and sha16s, every input file and sha16 (the B files of C1 for D-4 to D, of B1 for D-1 and D, the roster file), max_staleness per name (60 s), V4's proof (ADDON_ARCHITECTURE_V4 section 2: cols_sha16, the per-name hashes, the seconds per phase), parquet_sha16, the duplicates, the raw-check lines, THE FIT TABLE X1/fit/RETX/<D>.parquet (R3's m_B of the day, known at 00:00 of D from D-3 to D-1: ADDON_ARCHITECTURE_V4 edit 3 section 5, X5) with its sha16; SEAL_X1_<D>_RETX.tsv by l0b_seal_v2. No CARRY (year inputs only: B holds D-1, ADDON_ARCHITECTURE_V4 section 4).

## dependencies

B's C1 and B1 of D-3 to D (sealed year days). Inside the day: R1 before R2, R3 (the beta); R2 before R4 (S03). No other add-on group is read by the metrics; R4's test_condition reads COST K1 (the cost) in its own job, after both groups are built. Days in parallel (no day-to-day state). PILOT (10 to 12 Sep 2025, EDGE1 19:06:18Z): S01 to S08 are NO_HISTORY all three days by design (the 3-day window); S09 is valued from 10 Sep 2025 00:14, or 00:15 when B's B1 rows at 00:00 of 10 Sep are empty (R4's data check; its windows before reach 9 Sep, not in B: NO_INPUT). Read by (planned): the label WHY-SCOPE/BTC-LED (R3), the lab's relative-value and reversal labels, the test bed if R4 is kept.

## implementation

- **how**: One process per day (ADDON_ARCHITECTURE_V4 9.3 rule 8, OMP_NUM_THREADS=1): B's C1 S12, S13, S16, S18, S25 of D-3 to D (S25 with D-4's last minute ends) and B1 S01, S02 of D-1 and D read by name as [coin x days x 1,440] stacks; R1 by running sums of the normal equations per coin (new: run_dimson, its brute twin numpy.linalg.lstsq), R2 and R3 array arithmetic, R3's median by numpy.nanmedian, R4's 15 minute sums by roll_points on int64; one write through addon_write_v1 with V4's column proof. PHASES (section 4): year inputs only, every point final in one pass.
- **memory_mb**: 500

## speed

- **budget_share_s**: 6
- **reader_s**: 1
- **compute_s**: 3
- **write_s**: 1

## tests

- **T1**: unit tests of R1 to R4 (the planted B rows, the exact answers of their edge cases, every mutant caught), R1's brute twin (U3), R4's test statistics (U2)
- **T2**: the day check (schema, sort, 527,040 rows for 52 coins, stamps, known_at <= as_of, the empty reasons from the cards' lists only, no duplicate (name, coin, as_of))
- **T3**: the real check at the cards' points (the tester's recompute rawcheck/check_retx.py on B's rows, floats within 1e-9 relative, words equal)
- **T4**: the meaning check pass lines of R1 to R4 and the raw checks (a) to (c) at every minute end of 8 Mar 2026 and 24 Sep 2025; R4's test_condition once on the year (its own job)
- **T5**: the speed and memory bench within budget_share_s (B named reads about 0.1 s a group, EDGE1 18:49:00Z), and the same cols_sha16 when the day is built twice

## install_line

INSTALL PASS RETX <edition> <sha16> T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs <ids>

## arch_doc

ARCH_RETX_V1.md

## code

- **sandbox**: team/BED/seats/TREE/addon/prod_RETX_v1.py
- **l0**: testbed/value_audit/code/prod_RETX_v1.py
- **tests**: testbed/value_audit/code/tests/test_prod_RETX_v1.py
