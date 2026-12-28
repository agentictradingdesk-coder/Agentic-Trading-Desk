# PRODUCER LIQX (PRODUCER_LIQX_V1)

Written by rawcheck/build_register.py from PRODUCER_LIQX_V1.yaml (the source); do not edit here, edit the YAML.

Drafter METRIC_AUDIT, reviewer TREE, edition 4, signed False.

## producer

LIQX

## owner

METRIC_AUDIT

## means

The liquidation readings the year lacks, every 5 s: how saturated the one-print-a-second stream is (L2), the last minute's liquidations against the open interest (L3), and the minutes since the market's last wave by side (L4). L1 is dropped (a copy of A5, BUILD_ITEMS_V4); L5 is LOW.

## metrics

- 
  - **id**: L2
  - **card**: LIQX/L2_V1
  - **names**: 
    - S01
    - S02
- 
  - **id**: L3
  - **card**: LIQX/L3_V1
  - **names**: 
    - S03
    - S04
- 
  - **id**: L4
  - **card**: LIQX/L4_V1
  - **names**: 
    - S05
    - S06
- 
  - **id**: L5
  - **card**: LIQX/L5_V1
  - **names**: none (LOW, not built; no S number)

## inputs

| kind | ref | exists | stream | rule_in_force | stale_rule | days | card | verdict |
|---|---|---|---|---|---|---|---|---|
| reader | prod_reader_liquidations_v6 | true | liquidations (binance-futures, USDT and USDC contracts) with its alive() and thin() over the USDT trades file, whose two stamp columns v6 parses itself (prod_reader_liquidations_v6 8566228f line 103: pandas, int64); A1's reader | CARD_A1_V5 7d0fff50 rules 1 to 7 and 16 (see L2_V1, L3_V1) | A1 rule 16 and the seen reasons (see L2_V1) | D's raw for the points 00:00:05 to 24:00:00 and D's rows at exactly 00:00:00.000000; the CARRY of D-1 (L2_V1, L3_V1 inputs) |  |  |
| reader | prod_reader_derivative_ticker_v2 | true | derivative_ticker (binance-futures, open_interest and mark_price of the USDT symbol), E2's reader | CARD_E2_V1 65b57ca4 rule 1 (see L3_V1) | E2 rule 5, over 61.0 s (see L3_V1) | D's raw; the CARRY of D-1 for the reads of 00:00:05 to 00:01:00 and the reads early in D that fall back to D-1 (E2 rule 2; L3_V1) |  |  |
| year | A1 S12, S13 (L4); A1 S05, S06, S08 to S11 (the raw checks) |  |  | B's rows at the minute ends as written | B's empties are never values | D-7 to D (L4); D (the raw checks) | MEANING_A1_V4 63ff333d | CLEAN |

## raw_check

Per day, before writing, at every minute end of every roster coin (the year's A1 is a minute grid for these settings): (a) S03 x N / 10,000 equals A1 S08 - A1 S10 within 1 dollar (two roundings of A1 rule 2) and S04's numerator A1 S09 - A1 S11, where all are valued, and S03 x N / 10,000 equals A1 S08 within 0.5 dollar where the coin has no USDC file that day (A1 S10 NO_FILE there); (b) S01 > 0 exactly when A1 S05 + S06 > 0, the dust windows (each side under 0.50 dollars, A1's 0: BASIC_A2_V2 line 13) named apart, not failures; (c) S01's empties carry the reason of A1 S08's empties (the same seen rule, A1 rule 5). A coin-minute that differs is named in MANIFEST_X1_<D>_LIQX.tsv with both values; the threshold that refuses the seal is EDGE1's. L4 reads A1 itself: its check is S05 = A4 S03 where A4 S03 is valued (L4_V1 overlaps).

## output

- **file**: X1/day=<D>/LIQX.parquet
- **names**: 
  - S01
  - S02
  - S03
  - S04
  - S05
  - S06
- **rows_per_day**: S01 to S04 on every roster coin: 4 x N x 17,280, N the week's coins in the year root's roster (J16034, log f7a76cb05e789815: 50 on 8 Sep 2025, 51 on 15 Sep to 6 Oct 2025, 52 on 2 and 9 Mar 2026): 3,594,240 at N = 52; S05, S06 on MARKET: 2 x 17,280 = 34,560; 3,628,800 rows at most; the disk at about 9.4 bytes a row (C1 measured) 34.1 MB
- **disk_mb_per_day**: 34

## stamps

- **row**: 
  - as_of_us
  - known_at_us
  - stale
  - empty_reason
  - flags
- **file**: MANIFEST_X1_<D>_LIQX.tsv: the producer's code files and sha16s, every input file and sha16 (the readers' packs and manifests, the B files of D-7 to D, the CARRY of D-1 and its sha16), max_staleness per name (S01, S02 60 s; S03, S04, S05, S06 120 s), V4 section 2's proof fields (cols_sha16, the per-name hashes, parquet_sha16, rows, duplicates 0, the seconds of each phase), the raw-check lines, the roster file read (the year root's ROSTER_<monday>.csv, L2_V1 per_coin) and its sha16; SEAL_X1_<D>_LIQX.tsv by l0b_seal_v2; the CARRY for D+1 (X1/carry/LIQX/<D>.npz; files are cut by arrival, so nothing of D's file arrives after 24:00, X4): the 24:00:00 points; per coin and contract the seconds of (23:59:00, 24:00] holding a row with their first arrivals and the USDT exact dollars by side; the rows of D's file not in force at 24:00 (stamped after 24:00, max(t, arr) > 24:00); the live spans reaching past 24:00; D's 1,440 minute trade counts and thin(D, 0)'s end state (on, good); the USDT file status; per field the reads at tau = 23:59:05 to 23:59:55 and the last good ticker row of D's file with the bad rows after it and the file's status; the market's latest liquidation row time)

## dependencies

The CARRY of D-1 (L2, L3; additive parts split at 00:00, ADDON_ARCHITECTURE_V4 section 4). PHASES (section 4 line 35): phase A of each day, days in parallel, writes the point-local parts (the second grids with first arrivals, the exact dollar sums, the reads at tau in D from D's file, the bad-row marks, the live spans, D's minute trade counts); phase B, day after day, makes every S01 to S04 value: the windows and reads reaching into D-1 (00:00:05 to 00:01:00, and the ticker reads before D's first good row), the 00:00:00 point (D's 00:00:00.000000 rows; NO_FILE when D's file is missing), the seen rule at every point (THIN_FEED's base is the median of D-1's minute trade counts and its start thin(D-1, 0)'s end: reader v6 thin(D, depth=1)) and A1 rule 16's stale where it needs the CARRY. So no S01 to S04 value is final in phase A; phase B is masks and the first minute. L4 reads B of D-7 to D (no CARRY, no phase B). No other add-on group is read. Read by (planned): the forced-flow labels beside A1 and A4.

## implementation

- **how**: One process per day with FLOWX (ADDON_ARCHITECTURE_V4 9.3 rule 8). READ ONCE (9.3 rule 1): reader v6 parses the USDT trades file's two stamp columns itself (line 103), so with FLOWX's trades reader the trades file is parsed twice unless the fast trades edition gives v6's minute counts and live spans by v6's rules: FOR EDGE1. Per coin the liquidation rows to second grids with first arrivals and exact dollars by side and contract; the two-condition windows (stamped in (u - W, u], received by u) as intervals of points over integers; OI and mark by the reader's at() with E2 rules 2 to 6; the thin states by reader v6 thin()'s rule; L4 by since_event on A1's minute ends; one write through the shared writer with the column proof. READER COST (X9), measured on the year's readers (J16034, log f7a76cb05e789815; rawcheck/time_liqx_readers_v1.py c1d402e4, tests 6 of 6; one pack build each, 8 Mar 2026, one core, background): reader v6 BTC 3.24 s (34.5 MB raw with the 3,935,887 trades' two stamp columns), DOGE 1.03 s, CRV 0.10 s; derivative_ticker v2 BTC 3.00 s (119,716 rows), DOGE 2.10 s, CRV 1.48 s; peak 619 MB. reader_s below is 52 coins x the three coins' mean (1.46 s + 2.19 s), about 190 s on one core: an estimate from 3 coins, coins in parallel across cores; the fast reader editions (the owner's YES, EDGE1 19:06:18Z) replace it when benched (T5). The ticker pass is shared with any other add-on group that reads derivative_ticker in the same process (9.3 rule 1).
- **memory_mb**: 1500

## speed

- **budget_share_s**: 200
- **reader_s**: 190
- **compute_s**: 5
- **write_s**: 3

## tests

- **T1**: unit tests of L2, L3, L4 (the planted rows, the exact answers of their edge cases, every mutant caught), with ADDON_ARCHITECTURE_V4 edit 3's C4 (the row at exactly 00:00:00.000000; L2 E9, L3 E9) and C3 (phase B refuses a CARRY whose sha16 is not in D's manifest); the brute twins (X10): the two-condition windows against a loop over rows and points, the thin states against reader v6 thin(D, depth=1), the reads against the reader's at(D, f, taus, carry=True) on the same files; a day built in one job equals the same day built from its CARRY file (phase B alone)
- **T2**: the day check (schema, sort, the rows of section output, stamps, known_at <= as_of at every row, the empty reasons from the cards' lists only, no duplicate (name, coin, as_of))
- **T3**: the real check at the cards' points (rawcheck/check_liqx.py, the tester's recompute from the cards' words)
- **T4**: the meaning check pass lines and the raw checks (a) to (c) at every minute end of 8 Mar 2026 and 10 Oct 2025
- **T5**: the speed and memory bench within budget_share_s on 2 named days, and the same cols_sha16 when the day is built twice

## pilot

THE PILOT, 10 to 12 Sep 2025 (EDGE1 19:06:18Z; LEAD_REVIEW_WORKPACKAGE_V1 point 8). What it shows: L2 and L3 have no window over 60 s, so values from 00:00:00 of 10 Sep 2025 (9 Sep 2025's liquidation, trades and ticker files read once; the thin base of 10 Sep from 9 Sep's trades counts and its start from thin(9 Sep, 0), whose base is 8 Sep's counts); the hand check takes the cards' real check points of those days against the tester's recompute and the raw checks (a) to (c) against A1 at every minute end. L4: the look-back holds 1 to 3 days of B, so NO_HISTORY before the year's first wave minute of each side, then values; NO_WAVE cannot show before 17 Sep 2025. The CARRY of 10 Sep into 11 Sep and of 11 Sep into 12 Sep is checked by T1's twin (built in one job against built from the CARRY file).

## data_checks

| what | who |
|---|---|
| the reader seconds of every roster coin on the fast reader editions (the speed block's reader_s is an estimate from 3 coins on v6 and v2, J16034, log f7a76cb05e789815) | T5 on the pilot days (EDGE1's fast reader editions) |
| the first year day's inputs: 8 and 9 Sep 2025's USDT trades files and 9 Sep 2025's liquidation and derivative_ticker files for every roster coin, by exact path | the pilot's own reader pass (a missing file gives NO_FILE or an off thin base by the readers' rules, never a stop) |

## install_line

INSTALL PASS LIQX <edition> <sha16> T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs <ids>

## arch_doc

ARCH_LIQX_V1.md

## code

- **sandbox**: team/BED/seats/METRIC_AUDIT/addon/prod_LIQX_v1.py
- **l0**: testbed/value_audit/code/prod_LIQX_v1.py
- **tests**: testbed/value_audit/code/tests/test_prod_LIQX_v1.py
