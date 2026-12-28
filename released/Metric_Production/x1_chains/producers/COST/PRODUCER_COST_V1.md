# PRODUCER COST (PRODUCER_COST_V1)

Written by rawcheck/build_register.py from PRODUCER_COST_V1.yaml (the source); do not edit here, edit the YAML.

Drafter TREE, reviewer METRIC_AUDIT, edition 6, signed True by METRIC_AUDIT2 2026-10-18T20:05:34Z.

## producer

COST

## owner

TREE

## means

The cost table: what crossing Binance's book costs per coin at every 5 s point, minute ends included (half spread; a 10,000 and a 50,000 USDT walk, buy and sell) and by hour of day over the 14 days before D. BUILD_FIRST of everything (BUILD_PLAN_V2 14ccbcd5 line 24). The Hyperliquid form (the test bed's venue) waits for a Hyperliquid book source.

## metrics

- 
  - **id**: K1
  - **card**: COST/K1_V1
  - **names**: 
    - S01
    - S02
    - S03
- 
  - **id**: K2
  - **card**: COST/K2_V1
  - **names**: 
    - S04
    - S05
    - S06
    - S07
    - S08
    - S09
    - S10
    - S11
- 
  - **id**: K3
  - **card**: COST/K3_V1
  - **names**: 
    - S12
    - S13
    - S14
    - S15
    - S16
    - S17
    - S18
    - S19

## inputs

| kind | ref | exists | stream | rule_in_force | stale_rule | days | card | verdict |
|---|---|---|---|---|---|---|---|---|
| reader | prod_reader_book_ticker_v2 | true | book_ticker (binance-futures), pack book_ticker_v2 (188dc357) | see K1_V1 (the last row read stamped and received by u; seen when some row read is stamped in [u - 30 s, u] and received by u, CARD_D2_V3 rules 2, 3) | see K1_V1 | D's raw for the points 00:00:05 to 24:00:00; the 00:00:00 point and the state at 24:00 of D-1 from X1/carry/COST/<D-1>.npz (ADDON_ARCHITECTURE_V4 edit 3 0591d181 section 4) |  |  |
| reader | prod_reader_book_snapshot_25_v1 | true | book_snapshot_25 (binance-futures), pack book_snapshot_25_v1 (dc08ebf5) | see K2_V1 (the last row read stamped and received by u; seen when some row read is stamped in [u - 15 s, u] and received by u, CARD_D3_V4 rules 2, 3) | see K2_V1 | D's raw for the points 00:00:05 to 24:00:00; the 00:00:00 point and the state at 24:00 of D-1 from X1/carry/COST/<D-1>.npz (ADDON_ARCHITECTURE_V4 edit 3 0591d181 section 4) |  |  |
| year | D2 S04 (the median roster coin's spread, bps) and D3 S01 (the snapshot's top dollars), for the raw check only |  |  | the year's own rows at the same minute end u | the year's empties are compared as empties | D | BASIC_D2_V1 568a9585, MEANING_D2D3_V2 759626f6 (BASIC_D3_V1 1e6fbe1e line 45) | LIMITS |
| addon | COST S01, S04, S05, S12, S13 of D-14 to D-1 (the hour tables) |  |  | the rows of the 14 days before D at the minute ends of hour h | a missing COST day gives NO_HISTORY | D-14 to D-1 | COST/K1_V1, COST/K2_V1, COST/K3_V1 |  |

## raw_check

Per day, before writing: (a) the exact (Fraction) median over the roster coins with a value of (P_ask - P_bid) / M x 10,000 (2 x S01 before the float), rounded once to 4 decimals half up as CARD_D2_V3 80f0a6d2 rule 11, equals the year's D2 S04 at every minute end (the same bookTicker rows, rule in force and seen rule: rules 2 to 6, 10, 11); (b) the exact dollars at the best bid and ask of the snapshot row in force, p_bid0 x q_bid0 + p_ask0 x q_ask0, rounded once to the whole dollar half up (CARD_D3_V4 9e404ff4 rule 7), equal the year's D3 S01 at every minute end. A minute end that differs is named in MANIFEST_X1_<D>_COST.tsv with both values; a day with a difference outside the named cases is not sealed (the threshold is EDGE1's). The year's B files are checked against parquet_sha16 of their MANIFEST_L0BIN.tsv before use (ADDON_ARCHITECTURE_V3 6).

## output

- **file**: X1/day=<D>/COST.parquet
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
  - S10
  - S11
  - S12
  - S13
  - S14
  - S15
  - S16
  - S17
  - S18
  - S19
- **rows_per_day**: 19 names x roster coins x 17,280 (52 coins = 17,072,640 rows); no MARKET rows
- **disk_mb_per_day**: 160

## stamps

- **row**: 
  - as_of_us
  - known_at_us
  - stale
  - empty_reason
  - flags
- **file**: MANIFEST_X1_<D>_COST.tsv: the producer's code files and sha16s, every input file and sha16 (the raw files through the packs' manifests, the year's D2 and D3 files, the 14 COST files of the tables, X1/carry/COST/<D-1>.npz), max_staleness per name (S01 30 s; S04, S05, S12, S13 15 s; the tables 86,400 s), V4's proof (ADDON_ARCHITECTURE_V4 section 2: cols_sha16, the per-name hashes, the seconds per phase), parquet_sha16, the duplicates, the raw-check lines, the roster file read (knowledge/roster/ROSTER_<monday>.csv); SEAL_X1_<D>_COST.tsv by l0b_seal_v2; the CARRY for D+1, X1/carry/COST/<D>.npz (the 24:00:00 points of S01, S04, S05, S12, S13, which are D+1's 00:00:00 points, and each stream's state at 24:00: the row in force, the latest stamp read and the rows not in force at 24:00, max(t, arr) > 24:00, files being cut by arrival (SOURCE_SPEC_book_ticker_V2 lines 15, 23); ADDON_ARCHITECTURE_V4 edit 3 0591d181 section 4)

## dependencies

PILOT (10 to 12 Sep 2025, the owner via EDGE1 19:06:18Z): S01, S04, S05, S12, S13 are valued from D's raw; 10 Sep's first points (K1 00:00:00 to 00:00:25, K2 and K3 to 00:00:10) need 9 Sep 2025's files (K1's data check), else NO_FILE; every hour-table name (S02, S03, S06 to S11, S14 to S19) is NO_HISTORY all three days (first fill 24 Sep 2025). The hour tables live only as those rows of X1/day=<D>/COST.parquet (no X1/fit file: each is one value per hour cell, known at 00:00 of D, its max_staleness 86,400 s). The CARRY of D-1 (X1/carry/COST/<D-1>.npz: the 00:00:00 points of S01, S04, S05, S12, S13 and each stream's state at 24:00 of D-1; ADDON_ARCHITECTURE_V4 edit 3 0591d181 section 4): the points pass computes 00:00:05 to 24:00:00 from D's raw, days in parallel, and only the assembly of 00:00:00 to 00:00:25 waits for D-1. The hour tables (S02, S03, S06 to S11, S14 to S19, 00:00 included) read COST of the 14 days before D, so the table pass runs after D-1's day file is sealed (opinion: two passes). No other add-on group is read. Read by (planned): RETX R4 (net of cost), X2, the test bed's fill model.

## implementation

- **how**: One process for all coins of a day (the year's pool pattern, day_build_v58 poolrun line 2185); per coin the two packs loaded once (shared with BOOKX when both run in one process: opinion), the rows in force at the 17,280 points by addon_grid_v2.in_force (85c8ece1, bad_ends=True, the seen output; the rows with no stamp filled from the row before, X2), K1 one division, K2 and K3 walk_book_exact (owed by EDGE1's kernels edition 3) read at two notionals; PHASE A computes the points 00:00:05 to 24:00:00 from D's raw, final from 00:00:30 (K2, K3 from 00:00:15); PHASE B the earlier points from the CARRY's state and D's 00:00:00.000000 row (D's file missing: NO_FILE at every point, 00:00:00 too), then the table pass; the hour tables from the 14 past COST files; one write through addon_write_v1 (B's format, with V4's column proof).
- **memory_mb**: 2500

## speed

- **budget_share_s**: 170
- **reader_s**: 150
- **compute_s**: 9
- **write_s**: 4

## tests

- **T1**: unit tests of K1, K2, K3 (planted packs, the exact answers of their edge cases, every mutant caught), with ADDON_ARCHITECTURE_V4 section 4's C4 (the row at exactly 00:00:00.000000, K1 E18, K2 E16), C3 (phase B refuses a CARRY whose sha16 is not the one in D-1's manifest) and X3a (D's file missing: NO_FILE at every point, 00:00:00 too: K1 E21, K2 E20)
- **T2**: the day check (schema, sort, 19 names x coins x 17,280 rows, stamps, known_at <= as_of, the empty reasons from the cards' lists only, no duplicate (name, coin, as_of))
- **T3**: the real check at the cards' points (the tester's recompute rawcheck/check_cost.py, floats within 1e-9 relative)
- **T4**: the meaning check pass lines of the three cards and the raw checks (a), (b) at every minute end of 8 Mar 2026 and 24 Sep 2025
- **T5**: the speed and memory bench within budget_share_s (reader_s on the v2 readers as measured, J16026: BTC book_ticker 123.30 s and snapshot_25 25.01 s, the slowest coin; v2's share until the fast reader editions land (the owner's yes, EDGE1 19:06:18Z; ADDON_ARCHITECTURE_V4 section 10), then measured again: REVIEW_LEAD_EDGE1_V1 X9), and the same cols_sha16 when the day is built twice

## install_line

INSTALL PASS COST <edition> <sha16> T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs <ids>

## arch_doc

ARCH_COST_V1.md

## code

- **sandbox**: team/BED/seats/TREE/addon/prod_COST_v1.py
- **l0**: testbed/value_audit/code/prod_COST_v1.py
- **tests**: testbed/value_audit/code/tests/test_prod_COST_v1.py
