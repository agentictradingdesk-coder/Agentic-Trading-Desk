# PRODUCER FLOWX (PRODUCER_FLOWX_V1)

Written by rawcheck/build_register.py from PRODUCER_FLOWX_V1.yaml (the source); do not edit here, edit the YAML.

Drafter BED, reviewer METRIC_AUDIT2, edition 6, signed False.

## producer

FLOWX

## owner

BED

## means

Trade flow per coin and for the market at every 5 s point of D (minute ends included): the big and small taker aggTrades with a floor per coin (F1 to F10, the year's B1 and B3 order-proxy settings rebuilt on Binance's aggTrades), the day's cumulative taker net (F11), VPIN as the paper defines it (F12), the quarter-hour first-10-second imbalance (F13), Kyle's lambda, Amihud and Roll (F14 to F16); dollar bars (F17) wait (LOW). An aggTrade is an ORDER PROXY (trades of 100 ms at one price and one taking side), never an order.

## metrics

- 
  - **id**: F1
  - **card**: FLOWX/F1_V1
  - **names**: 
    - S01
- 
  - **id**: F2
  - **card**: FLOWX/F2_V1
  - **names**: 
    - S02
- 
  - **id**: F3
  - **card**: FLOWX/F3_V1
  - **names**: 
    - S03
- 
  - **id**: F4
  - **card**: FLOWX/F4_V1
  - **names**: 
    - S04
- 
  - **id**: F5
  - **card**: FLOWX/F5_V1
  - **names**: 
    - S05
- 
  - **id**: F6
  - **card**: FLOWX/F6_V1
  - **names**: 
    - S06
- 
  - **id**: F7
  - **card**: FLOWX/F7_V1
  - **names**: 
    - S07
- 
  - **id**: F8
  - **card**: FLOWX/F8_V1
  - **names**: 
    - S08
- 
  - **id**: F9
  - **card**: FLOWX/F9_V1
  - **names**: 
    - S09
- 
  - **id**: F10
  - **card**: FLOWX/F10_V1
  - **names**: 
    - S10
- 
  - **id**: F11
  - **card**: FLOWX/F11_V1
  - **names**: 
    - S11
- 
  - **id**: F12
  - **card**: FLOWX/F12_V1
  - **names**: 
    - S12
- 
  - **id**: F13
  - **card**: FLOWX/F13_V1
  - **names**: 
    - S13
- 
  - **id**: F14
  - **card**: FLOWX/F14_V1
  - **names**: 
    - S14
- 
  - **id**: F15
  - **card**: FLOWX/F15_V1
  - **names**: 
    - S15
- 
  - **id**: F16
  - **card**: FLOWX/F16_V1
  - **names**: 
    - S16
- 
  - **id**: F17
  - **card**: FLOWX/F17_V1
  - **names**: none (LOW, not built)

## inputs

| kind | ref | exists | stream | data_check | rule_in_force | stale_rule | days | card | verdict | sha16_rule |
|---|---|---|---|---|---|---|---|---|---|---|
| reader | prod_reader_agg_trades_v2 | false | Binance USD-M aggTrades (data.binance.vision archive) | D4 (REVIEW_AR2 65be562d line 114, the sources seat): which days are held (HANDOVER_EDGE1_V103 901368a5: the Expansion to 1 Aug 2026; BUILD_LIST_V4 03c7ed28 line 42: 113 coin-days); the header row and column order; it refuses JUL_UNSEEN and every day from 1 Aug 2026. EDGE1 17:49:00Z: on 2 days, is every aggTrade rebuilt from our trades alone (the same ids, price, side)? If yes, FLOWX needs no aggTrades reader and F1 to F10 read the trades reader edition 2 only. Drafted by EDGE1 (MX5: readers/prod_reader_agg_trades_v1.py c6b21eb11e258a5f; EDGE2's FIX A1 open, REVIEW_LEAD_EDGE2_READERS_MX5_V1 5bbf3f60); a bad aggTrade passed over, BROKEN read as NO_FILE (PB4 21:44:46Z, open for EDGE1). | see F1 to F10 (an aggTrade counts at u when its exchange time T is in the card's window and its arrival is <= u) | see the cards (B1 rule 22 through the trades' seen state) | D's file (its point-local records in phase A, every value in phase B: Y1); D-1's tail and the 00:00:00 point from X1/carry/FLOWX/<D-1>.npz (ADDON_ARCHITECTURE_V4 edit 3 section 4); the 30 days D-30 to D-1 through the floor table only (pass 0, below) |  |  |  |
| reader | prod_reader_trades_v2 | false | Tardis binance-futures trades (the year's trades stream), one pack per coin-day shared by every FLOWX card | the edition of prod_reader_trades_v1 (926b7ff5) that also keeps the trade id (ADDON_ARCHITECTURE_V4 section 10's table), tested equal to v1's packs on every v1 array (AR1 F2) on 6 coin-days; F11 to F16 read the same pack (v1's arrays are a part of v2's) | rows stamped by T and received by u (arr <= u), the coin seen by B1 rule 9 (CARD_B1_V7) on the same rows | B1 rule 22 (TRADES_HOLE or THIN_FEED give stale = 1) | D's file (point-local records in phase A, every value in phase B) and D-1's tail from the CARRY; the first year day reads 9 Sep 2025's file once if held, else the rows whose window reaches into D-1 are empty NO_FILE (X1) |  |  |  |
| reader | prod_reader_book_ticker_v2 | true | book_ticker (binance-futures), the pack COST reads (one reader pass per stream per coin-day, ADDON_ARCHITECTURE_V4 9.3 rule 1) |  | see F14, F15 (the mid of the state in force at t, 30 s at most) | see F14, F15 | D's file and D-1's tail from the CARRY (the mids of D-1's last 3,600 s that D's first windows need) |  |  |  |
| year | B1 S01, B1 S02 (taker buy and sell dollars, 60 s), C13 S01 (the close), C13 S05 (the mid), for the raw check only |  |  |  | the year's own rows at the same minute end u | the year's empties are compared as empties | D | MEANING_B1_V4 d3275871 (B1 S01, S02), MEANING_C13_V4 (C13 S01, S05) | LIMITS |  |
| addon | FLOWX S01 (F3, F4 read it), S03 (F5), S06 (F7, F8, F9) |  |  |  | the same point u (and u - 300 s for F3) | as the input name's own | D (and D-1's tail from the CARRY) | FLOWX/F1_V1, FLOWX/F3_V1, FLOWX/F6_V1 |  |  |
| file | the fit table X1/fit/FLOWX/<D>.parquet (ADDON_ARCHITECTURE_V4 edit 3 section 5, B's schema, one row per coin, as_of 00:00 of D): p99_prev_usd (the coin's 99th percentile of aggTrade dollars of D-1, numpy linear, over the aggTrades stamped in D-1 and received by its 24:00) and floor_usd (F_coin(D), the median of p99_prev_usd of the fit tables of D-29 to D, the p99s of D-30 to D-1), known_at 24:00 of D-1 |  |  |  | F_coin(D) = floor_usd of D's fit table (O-FLOWX-2 B); any of the 30 p99s missing for the coin gives NO_HISTORY (the fit tables exist from the first built day, 10 Sep 2025, so F1 to F9 are NO_HISTORY until about 10 Oct 2025; no earlier day is read; the owner's ruling 21:45 Berlin, 19 Oct 2026) | none (a daily parameter, known at 24:00 of D-1) | the fit tables of D-29 to D (the p99s of D-30 to D-1) |  |  | the fit table's sha16 in D's MANIFEST_X1_<D>_FLOWX.tsv and seal; D's run checks the 30 fit tables' sha16s it reads |
| reader | prod_reader_liquidations_v6 | true | the trades files' two stamp columns, as B1 reads them for its seen state (CARD_B1_V7 line 150: alive and thin through prod_reader_liquidations_v6.py; prod_B1_v3 efc2bc52 line 117): the minute counts (a trade counted in its minute when received by the minute's end) and the live spans (a trade stamped t, received a, makes the coin alive at every moment from max(t, a) to t + 60 s), 8566228f lines 98 to 116 |  | B1 rule 9's alive (a trade in [e - 60 s, e] received by e) and thin (R8: the base the median of D-1's 1,440 minute counts; a minute under 1 percent turns it on; while on, 5 minutes in a row at 20 percent or more end it; D's start is thin(D-1, 0)'s end, B1 rule 19) | B1 rule 22 (TRADES_HOLE, THIN_FEED: stale 1); D-1's trades file missing or a base of 0: thin off, flagged NO_RATE_BASE (B1 rule 19; CARD_B3_V4 rule 8, E51) | D-2, D-1 and D (D's base is D-1's counts; D's start is thin(D-1, 0)'s end, whose base is D-2's counts). Measured on 8 Mar 2026 (J16034, log f7a76cb05e789815): BTC 3.24 s, DOGE 1.03 s, CRV 0.10 s a pack. It parses each trades file a second time beside the trades reader (ADDON_ARCHITECTURE_V4 9.3 rule 1): FOR EDGE1, a seen-state kernel on the shared trades pack, tested equal to v6 |  |  |  |

## raw_check

Per day, before writing: (a) from the trades reader's rows (a repeated row counted each time, as the year: B1 rule 17, Y6), the taker buy and sell dollars with T in (u - 60 s, u] received by u, rounded once to the whole dollar half up (CARD_B1_V7 rule 2), equal the year's B1 S01, B1 S02 at every minute end, and the last such row's price equals C13 S01 (the same rows and rules: the year's own reading of the stream); (b) every aggTrade's trades by id carry its price and side, and their dollars sum to its p x q (job 15780: the side on 6,549 of 6,549 rows); an aggTrade with ids missing or absent in our trades is counted in the manifest (AGG_IDS_MISSING, AGG_NOT_IN_TRADES); (c) the book_ticker mid in force at each minute end equals C13 S05 (F14, F15's copy overlap). A minute end that differs is named in MANIFEST_X1_<D>_FLOWX.tsv with both values; the 12 minutes of 22 to 24 Sep 2025 where the Expansion copy lacks taker rows the year's B1 has (J15991; ADDON_ARCHITECTURE_V3 section 6) are named cases; a day with a difference outside the named cases is not sealed (the threshold is EDGE1's). Every B file is checked against parquet_sha16 of its MANIFEST_L0BIN.tsv before use (ADDON_ARCHITECTURE_V3 section 6).

## output

- **file**: X1/day=<D>/FLOWX.parquet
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
- **rows_per_day**: 11 per-coin names (S01, S02, S03, S06, S10 to S16) x roster coins x 17,280 (52 coins: 9,884,160) plus 5 MARKET names (S04, S05, S07, S08, S09) x 17,280 (86,400): 9,970,560 rows for 52 coins (9,780,480 at 51, 9,590,400 at 50: the year root's rosters hold 50 to 52 coins a week, Y8)
- **disk_mb_per_day**: 95

## stamps

- **row**: 
  - as_of_us
  - known_at_us
  - stale
  - empty_reason
  - flags
- **file**: MANIFEST_X1_<D>_FLOWX.tsv: the producer's code files and sha16s; every input file and sha16 (the raw aggTrades, trades and book_ticker files through the packs' manifests, the year's B1 and C13 files, the 30 floor tables, X1/carry/FLOWX/<D-1>.npz); max_staleness per name (S01 to S05 300 s; S10, S11 60 s; S14, S15 30 s; S06 to S09, S12, S16 3,600 s; S13 905 s); the column proof of ADDON_ARCHITECTURE_V4 section 2; the duplicates; the raw-check lines; the fit table X1/fit/FLOWX/<D>.parquet and its sha16 (ADDON_ARCHITECTURE_V4 edit 3 section 5). SEAL_X1_<D>_FLOWX.tsv by l0b_seal_v2. The CARRY for D+1, X1/carry/FLOWX/<D>.npz: the 24:00:00 points of every name (D+1's 00:00:00 points), each stream's state at 24:00 (the aggTrades of D stamped before 24:00 and received after it: the aggTrades file is cut by exchange time, the trades and book_ticker files by arrival, X4), the tails of the point partials (the last 300 s of the aggTrade sums by arrival for S01 to S03, 600 s for S03's lag, 60 s for S10; the last 1,000 aggTrades for S06; the last 1,000 trades for S16; V_(D+1) and D's 50 bucket imbalances poured at V_(D+1) for S12; the boundary 23:45's bin for S13; the last 3,600 s of 60 s bar partials and mids for S14, S15); for the seen state (Y1): D's 1,440 minute trade counts and thin(D, 0)'s end (on, good), D's live spans reaching past 24:00 and D's bad trade rows (stamp, arrival) over the carried rows' reach (the last 1,000 aggTrades of S06, the last 1,000 trades of S16, else the last 3,600 s); whether D's trades, aggTrades and book_ticker files existed (D+1's NO_FILE, X1); D's trades near 24:00 by id with their arrivals (the midnight join, Y4); its sha16 in D's manifest, and D+1's phase B refuses another (ADDON_ARCHITECTURE_V4 edit 3 section 4, EDGE2 C3)

## dependencies

PASS 0 (days in parallel, each day alone): each day d's p99 per coin from its aggTrades into the fit table of d + 1 (one reader pass; O-FLOWX-2 B; the alternative keeps D's aggTrade rows in the job and applies the floor in phase B: EDGE1's choice). PHASE A (days in parallel): the readers once per coin-day, the raw check, the point partials of every card (point-local names final here: S10's 60 s count is windowed, so none of FLOWX is point-local except the 00:00:00 anchor of S11; every seen reason waits for phase B, which has D-1's counts, thin end and spans: Y1), the CARRY out. PHASE B (day after day, seconds): D-1's CARRY in, every window from D's partials and D-1's tail, D's rows at exactly 00:00:00.000000 added to the 00:00:00 point (ADDON_ARCHITECTURE_V4 edit 3 section 4, EDGE2 C4), the MARKET names from the coins' grids (S04, S05, S07, S08, S09), the 00:00:00 points with D's floor and NO_FILE when D's file is missing (X3), the VPIN pour (S12), the write, the proof, the manifest and the seal. Inside FLOWX: S03 reads S01; S04 S01; S05 S03; S07, S08, S09 S06. No other add-on group is read; the book_ticker pack is shared with COST in one process. Read by: none yet.

## implementation

- **how**: One process per day for all coins (the year's pool pattern; ADDON_ARCHITECTURE_V4 9.3 rule 8); per coin the trades pack (v2) and the aggTrades pack loaded once and shared by every card; dollars in integer units (price and quantity in their own steps), so every sum, sign and floor test is exact, float64 once at the write; events to the 5 s grid by searchsorted and cumulative sums (new: window_stamped, EDGE1's planned name; addon_grid_v2.per_window windows on arrival alone), count windows by searchsorted on arrival (new: last_n_rows), the bars of F14, F15 on 12 phase grids (addon_grid_v2.run_beta, roll_points), the VPIN pour vectorised (bucket index from the cumulative volume, the straddling rows split at the edges, sums by bincount: numba is not installed, 9.3 rule 7); MARKET names by one pass over the coins per point; one write through addon_write_v1. reader_s is an unmeasured target (X9). Measured parts: the year's trades v1 took 35.64 s for BTC alone (J16026); EDGE2 measured the fast reader modules at 1.5 to 1.8 times v1 for trades v2 and 2.4 to 2.9 times v2 for book_ticker v3 (REVIEW_LEAD_EDGE2_FASTREADERS_V1 lines 27, 82; J16032, J16033): about 20 to 24 s for BTC's trades; the 10 times of edition 5 was the parse bench (bench_fastparse_v1, J16027), not the modules. Reader v6's seen-state pass adds BTC 3.24 s, DOGE 1.03 s, CRV 0.10 s a pack (J16034), in FLOWX's share (until a seen-state kernel on the shared trades pack lands: FOR EDGE1); the book_ticker pass is shared with COST in one process and counted in COST's share (one reader pass per stream, ADDON_ARCHITECTURE_V4 9.3 rule 1). T5 measures the whole roster. Rows with no stamp (X2): the book_ticker reader writes t = arr = -1 and marks the row bad (why 2 STAMP), so it never stands as the mid and raises no flag (CARD_C13_V4 rule 12; the year's prod_C13_v3 50cb8805 line 142 keeps only t >= 0 and arr >= 0 rows) (F14 E14, F15 E13); the trades reader writes a row with a missing stamp t = arr = -1 and bad (prod_reader_trades_v1 lines 80 to 81): it is in no window, gives no BAD_INPUT and is never filled (the year: prod_B1_v3 efc2bc52 lines 104, 134 to 140; Y5); an aggTrade whose trades are only such rows has none of its ids present (AGG_NOT_IN_TRADES).
- **memory_mb**: 3000

## speed

- **budget_share_s**: 60
- **reader_s**: 35
- **compute_s**: 18
- **write_s**: 7

## tests

- **T1**: the unit tests of F1 to F16 (planted rows, the exact answers of their edge cases, every mutant caught), with ADDON_ARCHITECTURE_V4 edit 3 section 4's C4 (a planted row stamped and received at exactly 00:00:00.000000 of D, added in phase B to the 00:00:00 point of every name it enters) and C3 (phase B refuses a CARRY whose sha16 is not the one in D-1's manifest), and the floor table's sha16 check; and a brute twin (a plain point-by-point loop from the card's words) per card-local numpy step: window_stamped, last_n_rows, entry_cumsum, vpin_pour, bin_entries, the 12-phase bars of F14, F15 (X10)
- **T2**: the day check (schema, sort, 16 names, 17,280 rows per name and coin and for MARKET, stamps, known_at <= as_of on every row, the empty reasons from the cards' lists only, no duplicate (name, coin, as_of))
- **T3**: the real check at the cards' points (the tester's recompute rawcheck/check_flowx.py, floats within 1e-9 relative, words and flags equal)
- **T4**: the meaning check pass lines of the 16 cards and the raw checks (a), (b), (c) at every minute end of the checked days
- **T5**: the speed and memory bench within budget_share_s (reader, compute, write), and the same parquet_sha16 when the day is built twice

## pilot

THE PILOT, 10 to 12 Sep 2025 (EDGE1 19:06:18Z; LEAD_REVIEW_WORKPACKAGE_V1 3126df7e point 8), by the cards, name by name, with 9 Sep 2025 not held (if D4 finds it held, read once for the first CARRY, R2, and the 10 Sep lines below run as any day): F1 to F5 (S01 to S05) NO_FILE at 00:00:00 to 00:04:55 of 10 Sep (F3 and the market names F4, F5 take F1's reason), then NO_HISTORY all three days (the floor needs the p99s of D-30 to D-1) unless D4 finds aggTrades held before 10 Sep; F6 (S06) NO_FILE on 10 Sep until each coin's 1,000th aggTrade is received, then NO_HISTORY; F7 to F9 (S07 to S09) take F6's reasons (ALL_COINS_EMPTY while they mix); F10 (S10) valued if D4 holds aggTrades for those days, NO_FILE at 00:00:00 to 00:00:55 of 10 Sep; F11 (S11) valued, NO_FILE at 00:00:00 to 00:00:55 of 10 Sep, then GAPS=11; F12 (S12) NO_FILE all of 10 Sep (V needs 9 Sep's trades), valued 11 and 12 Sep; F13 (S13) NO_FILE at 00:00:00 and 00:00:05 of 10 Sep, valued from 00:00:10; F14, F15 (S14, S15) NO_FILE at 00:00:00 to 01:00:00 of 10 Sep (the window reaches 9 Sep) and while a mid of the 61 needs 9 Sep's book (no book row of 10 Sep standing at u - 3600 s), then valued; F16 (S16) NO_FILE on 10 Sep until 1,000 trades of 10 Sep are received, then valued. The seen state: on 10 Sep D-1's minute counts are missing, so thin is off and every valued row of 10 Sep carries NO_RATE_BASE (B1 rule 19; Y1); 11 Sep has 10 Sep's base. The roster of all three days: the year root's ROSTER_20250908.csv (Y8; 50 to 52 coins a week).

## install_line

INSTALL PASS FLOWX <edition> <sha16> T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs <ids>

## arch_doc

ARCH_FLOWX_V1.md

## code

- **sandbox**: team/BED/seats/BED/addon/prod_FLOWX_v1.py
- **l0**: testbed/value_audit/code/prod_FLOWX_v1.py
- **tests**: testbed/value_audit/code/tests/test_prod_FLOWX_v1.py
