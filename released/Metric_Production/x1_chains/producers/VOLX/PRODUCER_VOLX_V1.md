# PRODUCER VOLX (PRODUCER_VOLX_V1)

Written by rawcheck/build_register.py from PRODUCER_VOLX_V1.yaml (the source); do not edit here, edit the YAML.

Drafter METRIC_AUDIT, reviewer TREE, edition 4, signed False.

## producer

VOLX

## owner

METRIC_AUDIT

## means

The volatility metrics the year lacks, at every minute end: the minute-of-week curve, 5-minute and hourly realised variance and its HAR forecast, BTC's implied volatility (Deribit DVOL), its rank and its gap to realised, three range estimators, the jump share and the jump flag, and four dials against their own 30 days. A new group (C4 S10's old name volx is never cited for it).

## metrics

- 
  - **id**: V1
  - **card**: VOLX/V1_V1
  - **names**: 
    - S01
    - S02
- 
  - **id**: V2
  - **card**: VOLX/V2_V1
  - **names**: 
    - S03
    - S04
- 
  - **id**: V3
  - **card**: VOLX/V3_V1
  - **names**: 
    - S05
    - S06
- 
  - **id**: V4
  - **card**: VOLX/V4_V1
  - **names**: 
    - S07
- 
  - **id**: V5
  - **card**: VOLX/V5_V1
  - **names**: 
    - S08
- 
  - **id**: V6
  - **card**: VOLX/V6_V1
  - **names**: 
    - S09
    - S10
- 
  - **id**: V7
  - **card**: VOLX/V7_V1
  - **names**: 
    - S11
- 
  - **id**: V8
  - **card**: VOLX/V8_V1
  - **names**: 
    - S12
- 
  - **id**: V9
  - **card**: VOLX/V9_V1
  - **names**: 
    - S13
- 
  - **id**: V10
  - **card**: VOLX/V10_V1
  - **names**: 
    - S14
    - S15
- 
  - **id**: V11
  - **card**: VOLX/V11_V1
  - **names**: 
    - S16
    - S17
- 
  - **id**: V12
  - **card**: VOLX/V12_V1
  - **names**: 
    - S18
    - S19
    - S20
    - S21
- 
  - **id**: V13
  - **card**: VOLX/V13_V1
  - **names**: none (LOW, not built; no S number)

## inputs

| kind | ref | exists | stream | rule_in_force | stale_rule | days | data_check | card | verdict |
|---|---|---|---|---|---|---|---|---|---|
| reader | prod_reader_book_ticker_v2 | true | book_ticker (binance-futures), pack book_ticker_v2 (188dc357); one pass shared with COST and BOOKX (ADDON_ARCHITECTURE_V4 9.3 rule 1) | CARD_C4_V3 rules 1 to 3 on the 15 s grid (V2, V10) | see V2_V1, V10_V1 (TOP_HOLE) | D's raw for u = 00:01 to 24:00; the CARRY of D-1 for 00:00 and the windows crossing 00:00 (X1/carry/VOLX/<D-1>.npz) |  |  |  |
| reader | prod_reader_deribit_dvol_v1 | false | deribit_dvol (tardis/deribit/deribit_dvol_BTC_<day>.csv.gz by exact path; hourly candles; J16028) | see V4_V1 (the usable candle, ts + 1 h + 60 s <= u) | see V4_V1 | D's file only and the CARRY of D-1 (D-1's 23:00 candle for V4; the tail of the 2,160 hourly closes before D for V5) | V4_V1's data checks: SOURCE_SPEC_deribit_dvol_V1 and the reader, the coverage probe, timestamp = the candle's start |  |  |
| year | B1 S01, S02, S10, S11; C13 S01, S02, S03, S05; C7 S07; C9 S01, S08, S15 (C4 S01 for V2's noise check only) |  |  | B's rows at the minute ends as written (each card's inputs) | B's empties are never values (each card) | D-30 to D (V6, V12), D-28 to D-1 (V1), D-1 and D (V7 to V9, V11); each B file checked against its MANIFEST_L0BIN parquet_sha16 |  | MEANING_B1_V4 d3275871, MEANING_C13_V4 b39b9f4e, BASIC_C7_V3 5d9b4211, BASIC_C9_V1 09f7847c, BASIC_C4_V2 cb4adb50 | LIMITS |
| addon | VOLX S03, S04 of D-36 to D-1 (V3's fit) from the sealed X1 VOLX files |  |  | the rows as written and sealed | a missing X1 VOLX day gives V3 NO_HISTORY | D-36 to D-1 |  | VOLX/V2_V1, VOLX/V3_V1 |  |

## raw_check

Per day, before writing: the book_ticker reader's mid at every minute end of every roster coin, by CARD_C4_V3 rules 1 to 3 (the last good row stamped and received by u, known within 30 s), equals B's C13 S05 at that minute end, whose rule is the same (CARD_C13_V4 69ff088d rules 9 to 12): equal exactly where both are valued, and empty together (BOOK_HOLE against TOP_HOLE, NO_FILE against NO_FILE). A coin-day with any difference is named in MANIFEST_X1_<D>_VOLX.tsv with the minute ends and both values, and its raw-based names (S03, S04, S14, S15) carry the flag RAW_DIFFERS; the threshold that refuses the seal is EDGE1's. The DVOL candles have no year twin (C4 S11 is empty NO_READER): their check is the reader's source spec and V4's real check.

## output

- **file**: X1/day=<D>/VOLX.parquet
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
  - S20
  - S21
- **rows_per_day**: the coin names (S01 to S06, S11 to S17, S19 to S21: 16) x N roster coins x 1,440 (N the week's coins in the year root's roster, J16034: 50 on 8 Sep 2025, 51 on 15 Sep to 6 Oct 2025, 52 on 2 and 9 Mar 2026) = 1,198,080 at N = 52; S01 and S18 on MARKET 2,880; S07 to S10 on BTCUSDT 5,760: 1,206,720 rows
- **disk_mb_per_day**: 12

## stamps

- **row**: 
  - as_of_us
  - known_at_us
  - stale
  - empty_reason
  - flags
- **file**: MANIFEST_X1_<D>_VOLX.tsv: the producer's code files and sha16s, every input file and sha16 (the raw packs' manifests, the DVOL files, the B files of every window, the X1 VOLX files of D-36 to D-1, the CARRY of D-1), max_staleness per name (S01, S02 86,400 s; S05, S06 3,600 s; S07, S08, S09 7,200 s; every other 60 s), the fit table X1/fit/VOLX/<D>.parquet's sha16 (V3's coefficients per coin, as_of 00:00 of D, known_at the end of the fit window: ADDON_ARCHITECTURE_V4 edit 3 section 5), V4 section 2's proof fields (cols_sha16, the per-name hashes, parquet_sha16, rows, duplicates 0, the seconds of each phase), the raw-check lines, the roster file read (the year root's ROSTER_<monday>.csv, the one command's --year-rosters, J16034 log f7a76cb0) and its sha16; SEAL_X1_<D>_VOLX.tsv by l0b_seal_v2; the CARRY for D+1 (X1/carry/VOLX/<D>.npz: the 24:00 rows, the good book_ticker rows in force at 24:00, the rows not in force at 24:00 (max(t, arr) > 24:00) and the latest stamp read (files are cut by arrival), the 15 s mids of 23:00:00 to 23:59:45 (NaN where a sample was not known), the 23:00 DVOL candle, V5's tail of the 2,162 hourly slots 22:00 of D-90 to 23:00 of D, D+1's window (ts, close))

## dependencies

The CARRY of D-1 (V2, V10, V4). Inside the day: V1 before V11 (r divided by V1's curve); V2 before V3; V4 before V5, V6. Across days: V3's fit reads the sealed X1 VOLX S03, S04 of D-36 to D-1, so V3 runs day after day (inside VOLX: EDGE1 18:15:44Z). PHASES (ADDON_ARCHITECTURE_V4 edit 3 section 4 line 35): phase B, day after day, for S03, S04 at 00:00 to 00:04 (V2), S14, S15 at 00:00 to 00:59 (V10), S07, S09 at 00:00 to 01:00 (V4, V6) and S08 at every point (V5's window from the CARRY's tail), then V3; every other name is final in phase A (B-only names have no phase B). The phase A reader passes run days in parallel. Read by (planned): TIMEX T4 (S17).

## implementation

- **how**: One process per day with COST and BOOKX (the book_ticker pass read once and shared, ADDON_ARCHITECTURE_V4 9.3 rules 1 and 8); every input as a [coin x 1,440] grid or a [coin x days x 1,440] stack (B by name filter); every kernel vectorised (addon_grid_v2: in_force on the 15 s grid, roll_points; roll_days, har_hourly and rank_in_window mine to add with brute twins; V6's 29 daily sums and V12's sort card-local numpy steps with brute twins); one write through the shared writer with the column proof. READER COST (X9): the book_ticker pass is COST's in the same process and counted in COST's reader_s; on the v2 reader it is measured at 123.30 s for BTC alone and 8.77 s for CRV (J16026); a fast edition gave BTC's arrays equal in 11.88 s (bench_fastparse_v1 277747fd): which edition runs is the owner's choice (ADDON_ARCHITECTURE_V4 9.5). VOLX's own reader_s is the B reads (about 120 files a day by name filter, under 0.1 s each, J16025) and the DVOL file.
- **memory_mb**: 2500

## speed

- **budget_share_s**: 25
- **reader_s**: 12
- **compute_s**: 10
- **write_s**: 2

## tests

- **T1**: unit tests of V1 to V12 (the planted rows, the exact answers of their edge cases, every mutant caught), with ADDON_ARCHITECTURE_V4 edit 3's C4 (the row at exactly 00:00:00.000000; V2 E10, V10 E6, V4 E8) and C3 (phase B refuses a CARRY whose sha16 is not in D's manifest)
- **T2**: the day check (schema, sort, the rows of section output, stamps, known_at <= as_of at every row, the empty reasons from the cards' lists only, no duplicate (name, coin, as_of))
- **T3**: the real check at the cards' points (rawcheck/check_volx.py, the tester's recompute from the cards' words; floats within 1e-9 relative)
- **T4**: the meaning check pass lines of every card (V2's noise check first) and the raw check at every minute end of 8 Mar 2026 and 24 Sep 2025
- **T5**: the speed and memory bench within budget_share_s on 2 named days, one coin and all coins, and the same cols_sha16 when the day is built twice

## pilot

THE PILOT, 10 to 12 Sep 2025 (EDGE1 19:06:18Z; LEAD_REVIEW_WORKPACKAGE_V1 3126df7e point 8). By the cards' no_history lines, 14 of the 21 names are empty all day there, so the hand check reads their reasons: V1 S01, S02 and V11 S16, S17 NO_HISTORY to 8 Oct 2025; V6 S09, S10 and V12 S18 to S21 to 10 Oct; V3 S05, S06 to 16 Oct; V4 S07 NO_FILE (the DVOL files start 29 Sep 2025, J16029 log 1385fbd3); V5 S08 to 01:01 of 10 Dec 2025. Valued, and hand-checked against the tester's recompute at the cards' rules: V2 S03, S04 (9 Sep's book_ticker read once for 00:00 to 00:04 of 10 Sep), V7 to V9 S11 to S13 from 00:54 of 10 Sep (FEW_BARS before), V10 S14, S15; the raw check against the book_ticker mid every minute end. The CARRY of 10 into 11 Sep and of 11 into 12 Sep by T1's twin (built in one job against built from the CARRY file). Proposed (METRIC_AUDIT 19:09:28Z, A): each windowed name hand-checked on its first valued day as the half year reaches it (8, 10, 16 Oct and 10 Dec 2025).

## install_line

INSTALL PASS VOLX <edition> <sha16> T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs <ids>

## arch_doc

ARCH_VOLX_V1.md

## code

- **sandbox**: team/BED/seats/METRIC_AUDIT/addon/prod_VOLX_v1.py
- **l0**: testbed/value_audit/code/prod_VOLX_v1.py
- **tests**: testbed/value_audit/code/tests/test_prod_VOLX_v1.py
