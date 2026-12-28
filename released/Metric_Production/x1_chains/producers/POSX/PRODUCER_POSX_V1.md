# PRODUCER POSX (PRODUCER_POSX_V1)

Written by rawcheck/build_register.py from PRODUCER_POSX_V1.yaml (the source); do not edit here, edit the YAML.

Drafter METRIC_AUDIT2, reviewer BED, edition 8, signed True by TREE 2026-10-18T20:21:08Z.

## producer

POSX

## owner

METRIC_AUDIT2

## means

Positioning: funding per hour on Binance and Hyperliquid and their gap, funding against its own past and across coins, the instant premium and its speed, open interest against volume and price, crowding, and Binance's top-trader and taker ratios.

## metrics

- 
  - **id**: P1
  - **card**: POSX/P1_V1
  - **names**: 
    - S01
- 
  - **id**: P2
  - **card**: POSX/P2_V1
  - **names**: 
    - S02
- 
  - **id**: P3
  - **card**: POSX/P3_V1
  - **names**: 
    - S03
- 
  - **id**: P4
  - **card**: POSX/P4_V1
  - **names**: 
    - S04
- 
  - **id**: P5
  - **card**: POSX/P5_V1
  - **names**: 
    - S05
- 
  - **id**: P6
  - **card**: POSX/P6_V1
  - **names**: none (LOW, not built)
- 
  - **id**: P7
  - **card**: POSX/P7_V1
  - **names**: 
    - S06
- 
  - **id**: P8
  - **card**: POSX/P8_V1
  - **names**: 
    - S07
    - S08
- 
  - **id**: P9
  - **card**: POSX/P9_V1
  - **names**: 
    - S09
    - S10
- 
  - **id**: P10
  - **card**: POSX/P10_V1
  - **names**: 
    - S11
- 
  - **id**: P11
  - **card**: POSX/P11_V1
  - **names**: 
    - S12
- 
  - **id**: P12
  - **card**: POSX/P12_V1
  - **names**: 
    - S13
- 
  - **id**: P13
  - **card**: POSX/P13_V1
  - **names**: 
    - S14

## inputs

| kind | ref | card | verdict | rule_in_force | stale_rule | days | exists | stream | data_check | sha16_rule |
|---|---|---|---|---|---|---|---|---|---|---|
| year | E1 S01 (Binance funding rate in force, per 8 h) | CARD_E1_V9 / SETTINGS_E1_V3 row S01 / MEANING_E1_V2 | CLEAN | the year's row at u (P1); at the clock hours of D-30 to D-1 (P3); see the metric cards | E1 S01's own (61.0 s, CARD_E1_V9 rule 5) | D (P1); D-30 to D-1 at clock hours (P3) |  |  |  |  |
| year | E2 S02 (Binance open interest in coins at the minute end) | CARD_E2_V1 / SETTINGS_E2_V1 row S02 / MEANING_E2_V2 | CLEAN | the year's row at u and at u - W (P9, P10); at the clock hours of D-30 to D-1 (P11) | E2 S02's own (61.0 s, MEANING_E2_V2.yaml line 36) | D, D-1 (windows across 00:00), D-30 to D-1 (P11) |  |  |  |  |
| year | E2 S05 (Hyperliquid open interest in coins), read only for the raw check of the Hyperliquid reader | MEANING_E2_V2 / SETTINGS_E2_V1 row S05 | LIMITS | the year's row at each minute end of D | E2 S05's own (261.3 s) | D |  |  |  |  |
| year | E3 S01 (mark premium over the index, bp), read only for the raw check of the Binance ticker reader | CARD_E3_V1 / MEANING_E3_V2 | CLEAN | the year's row at each minute end of D | E3 S01's own (61.0 s, CARD_E3_V1 line 91) | D |  |  |  |  |
| year | C13 S01 (close) and C13 S05 (book mid) | CARD_C13_V4 / SETTINGS_C13_V1 / MEANING_C13_V4 | LIMITS | the year's rows at u and in the windows (see P7, P9, P10, P11) | C13's own (S05's 30 s book level, CARD_C13_V4 line 77; S01 as the year writes it) | D, D-1, D-30 to D-1 (P11) |  |  |  |  |
| year | B1 S01 and B1 S02 (taker buy and sell dollars of the minute) | CARD_B1_V7 / MEANING_B1_V4 | LIMITS | the year's rows at the minute ends of the window (P9); P13's meaning check only | B1's own (TRADES_HOLE when no trade in the minute, CARD_B1_V7 rule 9) | D, D-1 (P9's windows before 01:00) |  |  |  |  |
| reader | prod_reader_book_ticker_v2 |  |  | the last good row in file order stamped and received by u (CARD_C13_V4 rule 9, line 108) | BOOK_HOLE when the row in force was stamped more than 30 s before u (CARD_C13_V4 rule 11) | D (u = 00:00:05 to 24:00:00), and THE CARRY of D-1 (D's 00:00:00 rows; the book row in force at 24:00, the rows not in force at 24:00 (max(t, arr) > 24:00) and the latest stamp read, files being cut by arrival, REVIEW_LEAD_EDGE1_V1 X4); the first year day reads D-1's file once | true | Binance USDT-M book_ticker (the mid of P7 at 5 s; the pack shared with COST and BOOKX, ADDON_ARCHITECTURE_V4 9.3 rule 1) |  |  |
| reader | prod_reader_derivative_ticker_v2 |  |  | the last good row received by u carrying index_price (CARD_E3_V1 rule 1, line 87) | 61.0 s (CARD_E3_V1 line 91) | D (u = 00:00:05 to 24:00:00 for S06, S07, S08), and THE CARRY of D-1 (D's 00:00:00 rows; per coin the ticker row in force at 24:00, the rows not in force at 24:00 (max(t, arr) > 24:00), the latest stamp read and D-1's file status; P7 of D-1 at the 60 points 23:55:00 to 23:59:55 for P8); the first year day reads D-1's file once | true | Binance USDT-M derivative_ticker (index_price, mark_price; the year's reader, day_build_v58 RDIR line 457) |  |  |
| reader | prod_reader_hl_derivative_ticker_v1 |  |  | the last good row with arr <= u (the reader's at(), v1 lines 299 to 302) | 261.3 s (the reader's SILENCE_S, v1 line 40; CARD_E1_V9 rule 5) | D (u = 00:00:05 to 24:00:00 for S02), and THE CARRY of D-1 (D's 00:00:00 rows; per coin the row in force at 24:00 and D-1's file status; on Hyperliquid t = arr and files are cut by arrival, so nothing else crosses); the first year day reads D-1's file once | true | Hyperliquid derivative_ticker (funding_rate, open_interest; the year's edition; L0 holds v3, data check 1) |  |  |
| reader | prod_reader_binance_metrics_v1 |  |  | the latest row known by u, known at create_time + 10 min (HANDOVER_EDGE1_V103 line 80) | 900 s from known_at (P12, P13) | D (u = 00:01 to 24:00), and THE CARRY of D-1 (D's 00:00 rows; the row in force at 24:00, the rows of D-1's file known after 24:00 (create_time + 600 s > 24:00), R of D-1 at 23:01 to 23:59 for P12's lag) | false | Binance metrics_um 5 minute rows (create_time, sum_open_interest, count_ and sum_toptrader_long_short_ratio, sum_taker_long_short_vol_ratio) | a new reader over volat_archive/metrics_um (HANDOVER_EDGE1_V103 901368a5 line 41), its tests and the timestamp test (P12, P13) |  |
| file | knowledge/roster/ROSTER_<monday>.csv (the week's roster, REVIEW_LEAD_EDGE1_V1 X11) |  |  | the roster of the week holding D; no roster file gives NO_ROSTER on every coin name | none (a weekly list) | D's week |  |  |  | the week's roster file and its sha16 in D's manifest, as the year reads it |

## raw_check

Per day, before writing (ADDON_ARCHITECTURE_V4 edit 3 section 6, V3's rule). (a) Binance derivative_ticker: the reader's mark_price and index_price at every minute end of D give back the year's E3 S01 (mark premium, its own rounding) at every coin-minute where E3 S01 is valued, and empty where it is empty. (b) Hyperliquid derivative_ticker: the reader's open_interest at every minute end, read by CARD_E2_V1 rules 1 to 6 (the row in force per field, its reasons and the 261.3 s level), gives back the year's E2 S05. (c) Binance metrics: sum_open_interest of the row created T equals the year's E2 S02 at T + 300 s within 1 percent at 98 percent of the marks or more (MEANING_E2_V2.yaml line 146; J15785 found 98.3 to 99.8 percent). (d) Binance book_ticker: P7's mid at every minute end of D gives back the year's C13 S05 (value, reason, stale). A coin-minute that differs is named in MANIFEST_X1_<D>_POSX.tsv with both values and the check's letter; a day with a difference is not sealed (PRODUCER_COST's rule; values kept, no empty written for it; the threshold is EDGE1's; BED 18:51:46Z G1). The B inputs are checked against parquet_sha16 in the day's MANIFEST_L0BIN.tsv.

## output

- **file**: X1/day=<D>/POSX.parquet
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
- **rows_per_day**: 5 s grid (BUILD_ITEMS_V4): coins x 17,280 x 2 coin names (S02, S06) + 17,280 x 2 MARKET names (S07, S08, coin MARKET); minute grid: coins x 1,440 x 10 coin names (S01, S03 to S05, S09 to S14). For 52 coins 1,797,120 + 34,560 + 748,800 = 2,580,480 rows
- **disk_mb_per_day**: 25

## stamps

- **row**: 
  - as_of_us
  - known_at_us
  - stale
  - empty_reason
  - flags
- **file**: [the producer code and prod_reader_binance_metrics_v1 sha16s, every B file and raw file read with its sha16, the four raw checks' counts (a to d), the CARRY file read and written and THE FIT TABLE X1/fit/POSX/<D>.parquet with their sha16s, D+1's phase B refusing a CARRY whose sha16 is not the one in D's manifest (ADDON_ARCHITECTURE_V4 edit 3 0591d181 section 4, C3), cols_sha16 with one hash per name, parquet_sha16, rows, the duplicate count (0) and the seconds of each phase (the proof, ADDON_ARCHITECTURE_V4 edit 3 section 2, pinned P1 to P3) in MANIFEST_X1_<D>_POSX.tsv; SEAL_X1_<D>_POSX.tsv by l0b_seal_v2; max_staleness per name: S01, S03, S04, S06 to S12 61 s; S02, S05 261.3 s; S13, S14 900 s]

## dependencies

Inside POSX only: S03, S04, S05 read S01 of the same minute end; S05 reads S02; S07, S08 read S06 (and D-1's S06 from the CARRY). THE CARRY (ADDON_ARCHITECTURE_V4 edit 3 0591d181 section 4): POSX of D computes u = 00:01 to 24:00 (minute names) and 00:00:05 to 24:00:00 (the 5 s names S02, S06, S07, S08) from D's raw and writes X1/carry/POSX/<D>.npz with the 24:00 rows of S02, S06, S13, S14 (D+1's 00:00 rows), the ticker, book and metrics rows in force at 24:00, the rows not in force at 24:00 (max(t, arr) > 24:00) and the latest stamp read (files are cut by arrival, X4), the metrics rows of D's file known after 24:00, S06 at the 60 points 23:55:00 to 23:59:55 and R (P12) at 23:01 to 23:59. PHASE B (X3): the 00:00:00.000000 rows of D's raw added; then the names derived from a 00:00 point, S05 at 00:00 (from S01 and S02's 00:00:00 point) and S07, S08 at 00:00:00 to 00:05:00 (their lag reaches D-1); a stream whose file of D is missing while D-1's is there gives its names' 00:00 point NO_FILE (the year reads D's file there). The year-only names S01, S03, S04, S09 to S12 compute 00:00 from B in D's job. Per name: S01, S03, S04, S09 to S12 phase A only; S02, S06, S13, S14 phase A with the 00:00 point in phase B; S05, S07, S08 as said. THE FIT TABLE X1/fit/POSX/<D>.parquet (V4 edit 3 section 5; REVIEW_LEAD_EDGE1_V1 X5): P3's med, MAD, n and P11's base, n per coin, from the days before D, as_of 00:00 of D, known_at the latest known_at of their base rows (before D), written before phase A uses them; its sha16 in D's manifest and seal. First year day: D-1's raw read once; if missing, the reads that need it are empty NO_FILE and no flag is written on an empty row (CARD_B1_V7 rule 18). Windows read B only (S03, S12 the 30 days before D; S09, S10, S11 D-1), so no add-on window and no day order beyond the CARRY. No other add-on group is read. PILOT (10 to 12 Sep 2025, EDGE1 19:06:18Z): S03 (P3) and S12 (P11) are NO_HISTORY all three days by design (the first possible value 9 Oct 2025); S09, S10 (P9) and S11 (P10) are NO_HISTORY on 10 Sep before 00:05 (S09) and 01:00 (S10, S11), full from 11 Sep; the names whose first points read 9 Sep 2025's raw (S02, S06, S07, S08, S13, S14: the 00:00:00 point and the windows reaching D-1) are empty NO_FILE there when that raw is not held; S01, S04, S05 valued; P6 is LOW. Hand checks there: S01 against E1 S01 / 8, S02 against Hyperliquid's own funding row, S05 = S01 - S02, S06 from the book mid and the index.

## implementation

- **how**: PHASE A (days in parallel; ADDON_ARCHITECTURE_V4 edit 3 section 7): the B names of D, D-1 and the clock hours of D-30 to D-1 read once by name (polars pushdown); the three packs loaded once (Binance derivative_ticker, Hyperliquid derivative_ticker, Binance book_ticker shared with COST and BOOKX); the metrics files of D parsed once by the new reader; the four raw checks; every card's kernel (addon_grid_v2 85c8ece1) for u = 00:01 (00:00:05 on the 5 s names) to 24:00, vectorised over the day and all coins; the CARRY out. PHASE B (day after day): the CARRY of D-1 in (its sha16 checked), the 00:00 rows set, the row at exactly 00:00:00.000000 added from D's raw (C4), P8's points 00:00:05 to 00:04:55 from the CARRY's tail, the proof and one write through addon_write_v1, the manifest, the seal. Decimal or Fraction only in the tests.
- **memory_mb**: 1500

## speed

- **budget_share_s**: 51
- **reader_s**: 30
- **compute_s**: 20
- **write_s**: 0.5
- **note**: reader_s is an unmeasured target for POSX's own passes (the Binance and Hyperliquid derivative_ticker packs and the metrics files on 52 coins; REVIEW_LEAD_EDGE1_V1 X9, BED G3); no derivative_ticker pass is measured yet. The book_ticker pass is COST's, shared in one process (ADDON_ARCHITECTURE_V4 9.3 rule 1) and not counted here (BTC alone 123.30 s with the year's v2, the fast parse 11.88 s; EDGE1 18:52:37Z, bench_fastparse_v1). T5 measures every phase.

## tests

- **T1**: the unit tests of the 13 cards (planted rows, exact answers) with every mutant caught; the year's file cases per raw stream (a file missing or only .part gives NO_FILE; a header-only or 20-byte gzip file is there with no rows; X1); a book row with no stamp (t = arr = -1) that never stands and raises no flag (P7 E13, by CARD_C13_V4 rule 12 and the year's prod_C13_v3 line 142; X2); brute twins of the card-local steps col_map (P1, P5), lag_diff_median (P8), lag_sign_word (P10) and P9's first-hole reason (X10); among them the planted C4 row at exactly 00:00:00.000000 (P2 U7, P7 U7) and a C3 case (a CARRY whose sha16 differs from D-1's manifest is refused); the new reader's own tests
- **T2**: the day check (schema, sort by name, coin, as_of, 2,580,480 rows for 52 coins (17,280 points per 5 s name), stamps, known_at <= as_of on every row, the empty reasons of each name)
- **T3**: the real check at the cards' points on 2026-03-08 and 2025-09-24, recomputed by the tester from the cards' words
- **T4**: the meaning check pass lines of every card (each BUILD_TEST card's test_condition decided)
- **T5**: the speed and memory bench within budget_share_s and memory_mb (the reader passes are the cost, EDGE1 17:49:00Z)

## install_line

INSTALL PASS POSX <edition> <sha16> T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs <ids>

## arch_doc

ARCH_POSX_V1.md

## code

- **sandbox**: team/BED/seats/METRIC_AUDIT2/addon/prod_POSX_v1.py (and prod_reader_binance_metrics_v1.py beside it)
- **l0**: testbed/value_audit/code/prod_POSX_v1.py
- **tests**: testbed/value_audit/code/tests/test_prod_POSX_v1.py
