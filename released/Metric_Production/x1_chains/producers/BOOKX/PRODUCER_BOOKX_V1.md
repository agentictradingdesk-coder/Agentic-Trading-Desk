# PRODUCER BOOKX (PRODUCER_BOOKX_V1)

Written by rawcheck/build_register.py from PRODUCER_BOOKX_V1.yaml (the source); do not edit here, edit the YAML.

Drafter TREE, reviewer METRIC_AUDIT, edition 5, signed True by METRIC_AUDIT2 2026-10-18T20:05:34Z.

## producer

BOOKX

## owner

TREE

## means

The signals of Binance's order book per coin at every 5 s point, minute ends included: Stoikov's micro-price (K4, a chain fitted on the 14 days before D), the paper's order flow imbalance at the top in contracts and over the top's depth (K5), the integrated 10-level order flow imbalance with weights fitted on the 14 days before D (K6) and the top's price tick rate (K7). K8 (the depth micro-price) is LOW: built after K4's meaning check. Binance's book only; per coin, no market rows.

## metrics

- 
  - **id**: K4
  - **card**: BOOKX/K4_V1
  - **names**: 
    - S01
    - S02
- 
  - **id**: K5
  - **card**: BOOKX/K5_V1
  - **names**: 
    - S03
    - S04
    - S05
    - S06
- 
  - **id**: K6
  - **card**: BOOKX/K6_V1
  - **names**: 
    - S07
    - S08
- 
  - **id**: K7
  - **card**: BOOKX/K7_V1
  - **names**: 
    - S09
    - S10
- 
  - **id**: K8
  - **card**: BOOKX/K8_V1
  - **names**: 
    - none yet (LOW; S11, S12 reserved when built, K8_V1)

## inputs

| kind | ref | exists | stream | rule_in_force | stale_rule | days | card | verdict |
|---|---|---|---|---|---|---|---|---|
| reader | prod_reader_book_ticker_v2 | true | book_ticker (binance-futures), pack book_ticker_v2 (188dc357), for K4, K5, K7 | see K4_V1 (the row in force, CARD_D2_V3 rules 2, 3, 6), K5_V1 (FORMULA_D1_V1's window events), K7_V1 (C12.CB1's ticks) | see the cards (seen within 30 s) | D's raw for the points 00:00:05 to 24:00:00; the 00:00:00 point, D-1's state at 24:00 and D-1's parts of the windows reaching before 00:00 from X1/carry/BOOKX/<D-1>.npz (ADDON_ARCHITECTURE_V4 edit 1 section 4) |  |  |
| reader | prod_reader_book_snapshot_25_v1 | true | book_snapshot_25 (binance-futures), pack book_snapshot_25_v1 (dc08ebf5), for K6 | see K6_V1 (FORMULA_D4_V2's window events over the 10 levels) | see K6_V1 (seen within 15 s) | as the bookTicker: D's raw for 00:00:05 to 24:00:00, the CARRY of D-1 for 00:00:00 and the windows reaching before 00:00 |  |  |
| year | D1 S04, D1 S09, D4 S04, D4 S09, D2 S01, C12 S01, C12 S02, for the raw check only |  |  | the year's own rows at the same point u (D1, D2, D4 at minute ends; C12 S01 every 5 s, S02 every 30 s, BASIC_C12_V1 line 42) | the year's empties are compared as empties | D | FORMULA_D1_V1 794d4d52, FORMULA_D4_V2 12503a5c, BASIC_D2_V1 568a9585 (CARD_D2_V3 80f0a6d2), BASIC_C12_V1 fe16f9ad | LIMITS |
| addon | the BOOKX statistics files X1/stats/BOOKX/<d>.parquet of D-14 to D-1 (K4's transition counts and tick per coin; K6's n, sum ofi, sum ofi ofi' per coin and W; each known at 24:00 of its day d: REVIEW_LEAD_EDGE1_V1 X5) |  |  | the 14 days' statistics added up, before 00:00 of D | a missing BOOKX day of the 14 gives NO_HISTORY | D-14 to D-1 | BOOKX/K4_V1, BOOKX/K6_V1 |  |

## raw_check

Per day, before writing, at the year's points of D (D1, D2, D4 at the minute ends; C12 S01 every 5 s, S02 every 30 s): (a) K5's 60 s events priced as D1 (b, a at each side's own prices), from the exact net X and gross G, give round(X / G, 6) half up (a tie away from 0, 0.000000 when G is 0) = the year's D1 S04 and round(G, 0) half up = D1 S09 (FORMULA_D1_V1 794d4d52 reading rules, lines 47 and 49); (b) K6's 60 s events priced at each of the 10 levels give the same two equalities with D4 S04 and D4 S09 where D4 holds values (FORMULA_D4_V2 12503a5c reading rules 1, 2); (c) K4's row in force gives the size-weighted mid (Pa qb + Pb qa) / (qb + qa), exact, rounded once to 10 decimals half up, = the year's D2 S01 (CARD_D2_V3 rule 7: the same row, rule in force and seen rule); (d) K7, by counts (C12 rounds count / W once to 6 decimals, CARD_C12_V5 280a1b7f rule 3): round(S09 x 5) <= round(C12 S01 x 5) and round(S10 x 30) <= round(C12 S02 x 30) where both are valued (the price changes are a subset of the changes; K7 takes C12's window and seen rule, rules 2 and 4, so TOP_HOLE meets TOP_HOLE). Empties are compared as empties (the same reason). A minute end that differs is named in MANIFEST_X1_<D>_BOOKX.tsv with both values; a day with a difference outside the named cases is not sealed (the threshold is EDGE1's). The year's B files are checked against parquet_sha16 of their MANIFEST_L0BIN.tsv before use (ADDON_ARCHITECTURE_V3 6).

## output

- **file**: X1/day=<D>/BOOKX.parquet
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
- **rows_per_day**: 10 names x roster coins x 17,280 (52 coins = 8,985,600 rows); no MARKET rows
- **disk_mb_per_day**: 85

## stamps

- **row**: 
  - as_of_us
  - known_at_us
  - stale
  - empty_reason
  - flags
- **file**: MANIFEST_X1_<D>_BOOKX.tsv: the producer's code files and sha16s, every input file and sha16 (the raw files through the packs' manifests, the year's D1, D2, D4, C12 files, the 14 BOOKX statistics files, X1/carry/BOOKX/<D-1>.npz, the roster file knowledge/roster/ROSTER_<monday>.csv), max_staleness per name (S01 to S06, S09, S10 30 s; S07, S08 15 s), V4's proof (ADDON_ARCHITECTURE_V4 edit 3 0591d181 section 2: cols_sha16, the per-name hashes, the seconds per phase), parquet_sha16, the duplicates, the raw-check lines; the fit table X1/fit/BOOKX/<D>.parquet (D's chain and weights, known_at the end of their fit window, 24:00 of D-1; section 5) and D's own statistics X1/stats/BOOKX/<D>.parquet (K4's counts, K6's sums, known_at 24:00 of D) with their sha16s; SEAL_X1_<D>_BOOKX.tsv by l0b_seal_v2; the CARRY for D+1, X1/carry/BOOKX/<D>.npz with its sha16 in D's manifest (section 4 lines 35, 36: each stream's row in force, last row read, last good row and stamps at 24:00; the TAIL, D's events of its last 60 s with t, arr, e_n and qb + qa per level (K5, K6) and its ticks of the last 30 s (K7); the rows not in force at 24:00, max(t, arr) > 24:00, files being cut by arrival)

## dependencies

The CARRY of D-1 (X1/carry/BOOKX/<D-1>.npz, refused when its sha16 is not the one in D-1's manifest: ADDON_ARCHITECTURE_V4 edit 3 0591d181 section 4 line 36). PHASE A (days in parallel, D's raw only): the day's states, K4's counts (seconds 00:00:30 to 23:59:59 only: the first 30 s are left out, K4 formula), K6's ofi vectors and statistics, and K5, K7 at every point whose window holds neither D-1's tail nor D's first row. PHASE B (day after day): the first points of K5, K7 from the CARRY's tail and D's row at exactly 00:00:00.000000 (line 37); the fit pass of K4 and K6 (S01, S02, S07, S08 at every point) from the 14 statistics files before D (each known at 24:00 of its day), the 00:00:00 point assembled from the CARRY's state with D's chain and weights (METRIC_AUDIT F4; known_at the later of the row's arrival and 00:00 of D). No other add-on group is read (COST is not). Shares the two reader packs with COST in one process (V4 9.3 rule 1). Read by (planned): X2, the test bed's signals; none yet. PILOT (10 to 12 Sep 2025, EDGE1 19:06:18Z): K4's S01, S02 and K6's S07, S08 are NO_HISTORY all three days by design (the first fit day is 24 Sep 2025, after the 14 statistics days 10 to 23 Sep); K5's S03 to S06 and K7's S09, S10 are valued from D's raw; on 10 Sep the 00:00:00 point and the first points whose window or seen test reaches before 00:00 read 9 Sep 2025's book_ticker and book_snapshot_25 files once for that first CARRY (as COST, PRODUCER_COST's PILOT and K1's data check), else NO_FILE there (CARD_D1_V4 rule 8, CARD_C4_V3 rule 5); the counts and statistics files are written from 10 Sep, the CARRY from 10 Sep's 24:00.

## implementation

- **how**: One process for all coins of a day, the same process as COST (ADDON_ARCHITECTURE_V4 9.3 rules 1 and 8, OMP_NUM_THREADS=1): per coin the bookTicker and snapshot packs loaded once for both groups; addon_grid_v2 85c8ece1 in_force (bad_ends=True, the seen output) at the 86,400 seconds (K4) and the 17,280 points, the new window_stamped over the events at the 17,280 points (K5, K6, K7: v2's per_window sums by arrival only, TREE to EDGE1 17:56:47Z), by grid blocks (never a whole-day cumulative sum, 9.3 rule 5), the new addon_fit_v1.markov_counts (K4) and one numpy.linalg.eigh per coin and W (K6); the [coin x 17,280] arrays written once through the column writer (V4 section 2).
- **memory_mb**: 2500

## speed

- **budget_share_s**: 45
- **reader_s**: 0
- **compute_s**: 23
- **write_s**: 3

## tests

- **T1**: unit tests of K4, K5, K6, K7 (planted packs, the exact answers of their edge cases, every mutant caught), with ADDON_ARCHITECTURE_V4 section 4's C4 (the row at exactly 00:00:00.000000, K4 E8, K5 E10, K6 E9, K7 E7), C3 (phase B refuses a CARRY whose sha16 is not in D-1's manifest), X2 (a row with no stamp mid-day: K4 E16, K5 E12, K6 E16, K7 E10) and X3a (D's raw file missing: NO_FILE at every point, 00:00:00 included though the CARRY holds a row: K4 E19, K5 E15, K6 E17, K7 E9)
- **T2**: the day check (schema, sort, 10 names x coins x 17,280 rows, stamps, known_at <= as_of, the empty reasons from the cards' lists only, no duplicate (name, coin, as_of)); the fit table's schema (B's)
- **T3**: the real check at the cards' points (the tester's recompute rawcheck/check_bookx.py through the readers, floats within 1e-9 relative, words equal)
- **T4**: the meaning check pass lines of the four cards and the raw checks (a) to (d) at the year's points of 8 Mar 2026 and 24 Sep 2025
- **T5**: the speed and memory bench within budget_share_s; reader_s 0 because the one day command always runs BOOKX inside COST's process, which reads the two packs once for both groups (BOOKX is never run alone: a BOOKX rerun reruns that process, its reader time charged to COST's T5; PRODUCER_COST's reader_s 150 on the v2 readers, J16026: BTC book_ticker 123.30 s, snapshot_25 25.01 s; the fast reader editions, the owner's yes 19:06:18Z, will cut it: REVIEW_LEAD_EDGE1_V1 X9); the memory of the shared process declared as the sum, COST 2,500 + BOOKX 2,500 MB, until T5 measures the packs counted once; the same cols_sha16 when the day is built twice

## install_line

INSTALL PASS BOOKX <edition> <sha16> T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs <ids>

## arch_doc

ARCH_BOOKX_V1.md

## code

- **sandbox**: team/BED/seats/TREE/addon/prod_BOOKX_v1.py
- **l0**: testbed/value_audit/code/prod_BOOKX_v1.py
- **tests**: testbed/value_audit/code/tests/test_prod_BOOKX_v1.py
