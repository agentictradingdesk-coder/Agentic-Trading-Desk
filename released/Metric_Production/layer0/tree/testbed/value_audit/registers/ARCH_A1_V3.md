# A1 liq_dollars: the architecture document (edition 3)

Edition 3 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_A1_V2.md 1c1e02111fe57e54 with ONLY section 11 added (every edition of A1, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v51 b9c8e485a66a1316, item 4a.
The owner to 07:1xZ):;.

How to read this file:
- It points. It never defines. Every definition is a line of the card, given by its line number.
- Every fact names its source: a file with its sha16, a line, a job, a folder.
- Sections 0 to 10 are A1's document. Section 11 is the form proposed for the other 57 producers. Section 12 is how the producers join the push check. Section 13 holds the open choices for the owner.
- Paths: code/ and registers/ are ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code and .../registers. work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/ (outside the repo). volat_l0b/<D> is ${DATA_DRIVE}/volat_l0b/<D>, the day's final folder.


**Edition 2 of this document (ARC, 6 Oct 2026, FOR ARC 21:52:59Z, E1R (N) 21:49:49Z).** It names the edition of the rebuild of 20 and 21 Jul in section 0: code/prod_A1_v3.py 98349a4fa1c99f12 (edition 1 of this document, registers/ARCH_A1_V1.md 9539daf3e0259a9b, named prod_A1_v2.py c9f813ba60f4ac20). Sections 1 to 10 below are edition 1's text unchanged: their card line numbers point to the card edition 1 named, not to registers/CARD_A1_V5.md; re-pointing them to this card is the next edition of this document (a gap, written). As implemented on 6 Oct 2026.

## 0. In force for the rebuild of 20 and 21 Jul (E1R's draft row: work_E1R/E1_ROWS_V9.tsv 8af61fcff0421b7d, member A1, state READY)

| piece | file | sha16 |
|---|---|---|
| card (edition 5, 286 lines) | registers/CARD_A1_V5.md | 7d0fff501e319c2a |
| settings | registers/SETTINGS_A1_V4.tsv | 5814b51211138ae5 |
| edge cases | registers/EDGES_A1_V3.tsv | eb7c1264722502e6 |
| producer | code/prod_A1_v3.py | 98349a4fa1c99f12 |
| the list of its names (21) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 3 to 23 | f0d591017d6df718 |
| day driver | work_CLK/drivers/drive_l0b_A1v3_day.py | ae79c1a9f18ef63a |

Kind basic, needs -, MEM 2500 MB, cores 2.7 (the row: kind, needs, mem_mb, cores). Its pass: hb/CLK.txt 14:49:42Z 'CLK TESTS PASS A1 edition 5' (T2, T1 81 of 81, breaks, T3, T4, T5, the one-clock checks; jobs 8369, 8375).

## 1. What it is (card part 1, lines 5 to 83)

| question | card lines |
|---|---|
| What it is | 7 |
| What it is used for | 9 |
| How to read it (0 against empty, a floor, big is per coin, at a fire, stale) | 11 to 19 |
| Who reads it today, and by what rule | 20 to 30 |
| The five decisions (entry, side, fade or ride, exit, why) | 34 to 44 |
| The scale (measured from raw) | 46 to 56 |
| Limits (measured) | 58 to 62 |
| The settings (13 settings, the old names of each) | 64 to 80 |
| Rule 16's T (market_silence_s 960 s, PROPOSED) | 82 |

Edition history: card lines 1 to 3 (edition 4: rule 16, the market's liquidation silence; edition 3: S07 empty unless seen through 630 s; edition 2: readers, decisions, scale).

## 2. The metrics: 21 names, each pointed to its card lines

Every name follows the card's processing rules 1 to 16 (part 3, lines 127 to 153). The table adds, per name:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: its setting's row in the card's settings table (side, window, scope, read at, aggregate, contracts, old names);
- purpose: card line 9 (what A1 is used for) and the part 1 lines that name the setting (readers, decisions, limits; "S01 to S06" counts for each);
- named in parts 2 and 3: the lines that name the setting or its variant (for a variant: the "switched off" lines naming its word);
- edge cases: the cases of registers/EDGES_A1_V2.tsv that target the setting (column targets; E1 targets ALL), or, for a variant, state it (column variants: V-COV, V-STRICT, V-ARRIVAL, V-GRID, V-SEEN_AT_E);
- clock: the clock ruled (METRIC_CLOCK_FIFTHS_V2 column clock_needed) and the clock built today (column clock_today);
- old names: the card's Metrics column (the old record's names; never a source of a value).

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names |
|---|---|---|---|---|---|---|---|---|
| S01 | 3 | 68 | 9, 30, 38 | - | E1 E2 E3 E10 E11 E13 E14 E18 E28 E35 E53 (11) | 5 s / 60 s | YES | EF.ef_liq_long_5s |
| S02 | 4 | 69 | 9, 30, 38 | - | E1 E14 (2) | 5 s / 60 s | YES | EF.ef_liq_short_5s |
| S03 | 5 | 70 | 9, 30, 38, 40 | - | E1 E4 E7 E10 E11 E35 E41 (7) | 30 s / 60 s | YES | EF.ef_liq_long_30s |
| S04 | 6 | 71 | 9, 30, 38 | - | E1 E14 (2) | 30 s / 60 s | YES | EF.ef_liq_short_30s |
| S05 | 7 | 72 | 9, 30, 38, 62 | - | E1 E7 E11 E12 E35 E46 E63 (7) | 60 s / 60 s | YES | EF.ef_liq_long_60s |
| S06 | 8 | 73 | 9, 30, 38, 62 | - | E1 E14 (2) | 60 s / 60 s | YES | EF.ef_liq_short_60s |
| S07 | 9 | 74 | 9, 30, 40 | 132, 146 | E1 E28 E41 E42 E43 E52 E53 (7) | 30 s / 60 s | YES | EF.ef_liq_long_usd_30s_max_600s |
| S07.grid_off | 10 | 74 | 9, 30, 40 | 113, 132, 146 | E42 (1) | 30 s / 60 s | YES | - |
| S07.seen_at_e_off | 11 | 74 | 9, 30, 40 | 113, 132, 146 | E52 (1) | 30 s / 60 s | YES | - |
| S08 | 12 | 75 | 9, 30, 41 | - | E1 E2 E3 E4 E5 E7 E8 E9 E10 E12 E13 E14 E15 E16 E17 E18 E19 E20 E21 E22 E23 E24 E25 E26 E27 E28 E30 E32 E34 E36 E37 E38 E39 E40 E46 E47 E48 E49 E50 E51 E53 E54 E55 E56 E57 E58 E59 E60 E61 E62 E63 E64 E65 (53) | 60 s / 60 s | YES | m9_long_liq_usd, coin.m9_long_liq_usd, CUBE.liq_long_60s |
| S09 | 13 | 76 | 9, 30, 41 | - | E1 E9 E14 E27 E47 (5) | 60 s / 60 s | YES | m9_short_liq_usd, coin.m9_short_liq_usd, CUBE.liq_short_60s |
| S10 | 14 | 77 | 9, 30 | - | E1 E18 E19 E20 E56 (5) | 60 s / 60 s | YES | m9_long_liq_usdc_usd |
| S11 | 15 | 78 | 9, 30 | - | E1 E20 (2) | 60 s / 60 s | YES | m9_short_liq_usdc_usd |
| S12 | 16 | 79 | 9, 24, 25, 26, 27, 28, 30, 32 | - | E1 E2 E3 E4 E5 E6 E7 E8 E9 E12 E13 E14 E15 E16 E17 E18 E19 E21 E22 E23 E24 E25 E26 E27 E28 E29 E30 E31 E32 E33 E34 E36 E37 E38 E39 E40 E44 E45 E48 E49 E50 E51 E53 E54 E55 E56 E57 E58 E59 E60 E61 E62 E63 E64 E65 (55) | 60 s / 60 s | YES | long_liq_60s, m9_mkt_long_liq_usd, m5_liq_long_usd, m10_mkt_long_liq_usd |
| S12.arrival_off | 17 | 79 | 9, 24, 25, 26, 27, 28, 30, 32 | 113 | E45 E65 (2) | 60 s / 60 s | YES | - |
| S12.coverage | 18 | 79 | 9, 24, 25, 26, 27, 28, 30, 32 | 113, 145, 153 | E4 E9 E17 E22 E26 E29 E31 E33 E44 E62 (10) | 60 s / 60 s | NO | - |
| S12.strict_off | 19 | 79 | 9, 24, 25, 26, 27, 28, 30, 32 | 113 | E31 E44 (2) | 60 s / 60 s | YES | - |
| S13 | 20 | 80 | 9, 24, 25, 26, 27, 30 | - | E1 E5 E6 E9 E14 E15 E27 E29 E30 E31 (10) | 60 s / 60 s | YES | short_liq_60s, m9_mkt_short_liq_usd, m5_liq_short_usd, m10_mkt_short_liq_usd |
| S13.arrival_off | 21 | 80 | 9, 24, 25, 26, 27, 30 | 113 | none (0) | 60 s / 60 s | YES | - |
| S13.coverage | 22 | 80 | 9, 24, 25, 26, 27, 30 | 113, 145, 153 | none (0) | 60 s / 60 s | NO | - |
| S13.strict_off | 23 | 80 | 9, 24, 25, 26, 27, 30 | 113 | none (0) | 60 s / 60 s | YES | - |

Notes, each with its source:
- 7 names are ruled to 5 s or 30 s but built at 60 s today: S01 to S04, S07 and its two variants. They move to their own step after 20 Jul is complete (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100, ruling 3 B; registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1 line 210).
- Fifths NO for the two coverage names (counts of coins, not dollars): METRIC_CLOCK_FIFTHS_V2 lines 18 and 22.
- No case states a variant of S13 (EDGES_A1_V2.tsv column variants); S12's three variants are stated 14 times in 12 cases.
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52: 48 numbers dropped) has no A1 row: every A1 name stays.
- The fire-second variant of a minute-end setting ('<S>.fire_second_off', card line 113) exists only in at(e), so it is not in the day's names (prod_A1_v2.py docstring lines 14 to 17).

## 3. Inputs (card part 2, lines 86 to 96; part 3, lines 119 to 125)

| input | file | days read | read through |
|---|---|---|---|
| liquidations, USDT contract | liquidations_<COIN>USDT_<day>.csv.gz | D; D-1 when a window crosses 00:00 | code/prod_reader_liquidations_v6.py 8566228f82a32839 |
| liquidations, USDC contract | liquidations_<COIN>USDC_<day>.csv.gz, when the coin has one | same | same |
| trades, USDT contract (is the coin seen) | trades_<COIN>USDT_<day>.csv.gz | D-2 to D | code/prod_reader_trades_v1.py 926b7ff5dfa16411 (card line 125) |
| roster | knowledge/roster/ROSTER_<monday>.csv | the week of D | prod_A1_v2.py roster() |
| the moment e | given by the caller | | at(e_us, coin) |
| settings | registers/SETTINGS_A1_V3.tsv 7c323d98e25e1b4e | | |

- Raw store: the Expansion disk, volat_archive/pulled_20260910_eramap/tardis/binance-futures (card line 96).
- In a day build: the shared packs ${DATA_DRIVE}/judge_scratch/packs_l0b/reader_v6 of D-2 to D, through a links folder made by the job (driver lines 6 to 9; its NEEDS line: reader_v6 D-2 to D). The pack markers read are named in volat_l0b/<D>/parts/A1.inputs.tsv (21 Jul: DONE/liquidations_v6_20260719, _20260720, _20260721).
- Producers it reads: none (V22 row A1: kind basic, needs '-').
- Code it imports: code/paths_v1.py e76599a8904cc60c, prod_reader_liquidations_v6.py, code/prod_stamper_v2.py 3dbca3dc161f813a (prod_A1_v2.py lines 24 to 26).

## 4. Outputs (card part 2, lines 98 to 115)

- Two calls: day(D), every name at the 1,440 minute ends of D; at(e_us, coin), the read at a moment (prod_A1_v2.py docstring lines 14 to 17).
- A row: (coin or MARKET, as_of_us, value or None, known_at_us, stale, empty_reason, flags) (docstring lines 18 to 19). Values are whole dollars, or empty with a reason (card line 99).
- The 8 stamps: card lines 102 to 111. Empty reasons: line 114. Flags: line 115. Variants beside, switched off: line 113.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2, lines 87 to 131):

| file | what |
|---|---|
| A1.tsv.gz | banner, header 'name coin as_of_us value known_at_us stale empty_reason flags', one row per value |
| parts/A1.manifest.tsv | edition, sha16, rows, names, coins, file sha16, t5_hash, verdict, the name list |
| parts/A1.inputs.tsv | the job, driver, edition, settings, pack markers, links folder, writer, each with sha16 |
| by_coin/<COIN>.tsv.gz | A1's rows of that coin beside every other producer's |
| MANIFEST_<D>.tsv, SEAL_<D>.tsv | A1's line, and the sha16 of its files |

- Size (parts/A1.manifest.tsv of each final): 947,520 rows, 21 names, 51 coins (50 roster coins and MARKET) on every day 6 to 21 Jul; 910,080 rows and 49 coins on 17 Sep.
- 20 Jul's census (UI_DATA_INTERFACE_V2 line 227): 280 rows stale 1; 0 rows known after as_of; empty NO_FILE 60,480, THIN_FEED 234, TRADES_HOLE 78; flag NO_RATE_BASE 68 rows.

## 5. How it is computed (card part 3, lines 117 to 158)

- The source, word for word from the stream spec: lines 119 to 125 (SOURCE_SPEC_liquidations_V3.md).
- The 16 rules, one requirement each, its ruling in brackets: lines 127 to 153.
- In the code each rule is one line marked '# M:<name>': 55 marks, 53 different names (grep of prod_A1_v2.py).
- Open choices of the card, as the card states them: lines 155 to 158 (OPEN 1, T: A 960 s recommended, PROPOSED in SETTINGS_A1_V3; OPEN 2, a bad row as a stream row: A yes, recommended; OPEN 3, the moment at a fire: A each value at its own as_of, recommended). The edition in force runs T = 960 s (SETTINGS_A1_V3.tsv, market_silence_s).

## 6. Edge cases (card part 4, lines 160 to 237; registers/EDGES_A1_V2.tsv 05eef653e921ac40)

- 65 cases, each a small planted input with its exact answer. The data form: EDGES_A1_V2.tsv (columns case, title, targets, coin, plant, at, answers, flags, stamps, variants, note).
- The stream cases, shared by every producer that reads liquidations (lines 164 to 206): 39 cases, E1 to E9, E12 to E19, E21 to E32, E36 to E40, E47 to E51.
- A1's own cases (lines 208 to 237): 26 cases, E10, E11, E20, E33 to E35, E41 to E46, E52 to E65 (E53 to E65: rule 16, edition 4).
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 239 to 251)

| test | files (sha16) | run | result | receipt |
|---|---|---|---|---|
| T1 every case through the producer | code/plant_A1_v1.py fb6b84d03c5897af, code/prove_A1_v3.py 7e2bde6df4b453d7 | job 6325, 5 Oct | PASS, 65 of 65 cases (planted 26.0 s, run 45.4 s) | work_A1S/JOB6325.log |
| T2 the independent reading | code/oracle_A1_v2.py 9bb5a25e5da79fe3, code/edges_check_v14.py e19171305bb52189 | A1S, 5 Oct 11:55Z | SELFTEST ALL EXPECTATIONS HOLD; EDGES A1: 65 cases, 13 settings: PASS | hb/A1S.txt line 17 |
| breaks | code/breaks_A1_v1.py 97fdc28c6100c28e | job 6325 | 13 breaks of rule 16, ALL CAUGHT (87.9 s) | work_A1S/JOB6325.log |
| T3 the real days | work_A1S/t3_A1_v2.py e1ad44afaa33cd8b; the silence recomputed apart by work_A1S/measure_liq_silence_v1.py 00201f79b1d5359a | jobs 6327 (17 Sep), 6328 (20 Jul), 6329 (14 Jul, the outage day) | 0 faults on each day; 14 Jul: 804 rows turn stale, the recompute's 804 | work_A1S/JOB6327.log, JOB6328.log, JOB6329.log |
| T4 stamps and empties | inside the T3 jobs | the same | 910,080, 947,520 and 947,520 rows stamped, 0 faults | the same logs |
| T5 same bytes | day() twice | jobs 6327, 6328, 6354 | SAME: 17 Sep 8826bcf5eaa2ebb0, 20 Jul 6f8e39d1b4fd9a4f | JOB6327.log, JOB6328.log, JOB6354.log |
| T6 levels | from T3 | | unchanged (the values do not change) | card line 250 |

- The T5 hashes recorded for the builds: card line 251; the built parts carry them (section 9).
- The T3 scripts live in work_A1S on the WDBLACK drive, outside the repo (open choice 3, section 13).
- The job files that ran them: work_A1S/6325_judge_A1S_t1breaks.job.sh.tmp, 6327, 6328, 6329 (the run copies in orch1_20260817/runner/Q_*/DONE/).

## 8. Interfaces: who reads A1, and how

| reader | what it reads | how | source |
|---|---|---|---|
| FIFTHS (prod_FIFTHS_v6.py 61be65f40255219a) | every A1 name with fifths YES | the built part volat_l0b/<D>/A1.tsv.gz | V22 row FIFTHS, needs; UI_DATA_INTERFACE_V2 section 5 |
| HEALTH (prod_HEALTH_v5.py 38603063fcac86d6) | A1's names | the built part, handed in by its driver; imports prod_A1_v1 for its reader only (A.RD) | V22 row HEALTH, needs; grep of prod_HEALTH_v5.py |
| A2 (prod_A2_v1.py fd2c3a23d1d8cdb2) | A1's rows | imports prod_A1_v1 (edition 3), calls its day() and at(); its driver calls A2.day(D) with no inputs | grep; driver drive_l0b_A2_day.py e16dc45f12d5de27 |
| A4 (prod_A4_v1.py b48b0173966666a4) | A1's rows | as A2 | grep; driver drive_l0b_A4_day.py 92416afead4b8c09 |
| A5 (prod_A5_v1.py d2fef5ef3008d075) | A1's rows | as A2 | grep; driver drive_l0b_A5_day_v2.py a49eb1f522282fc9 |
| A7 (prod_A7_v1.py d8d64e51341ddfbd) | A1 through A4 (card line 29) | imports prod_A4_v1, which imports prod_A1_v1 | grep of prod_A7_v1.py line 30 |
| COIN_C2 (prod_COIN_C2_v2.py 8ddfb95274f4afee) | S08, S09 | its driver runs prod_A1_v1.day(d) (edition 3) and hands the rows in | driver drive_l0b_COIN_C2_v2_anyday.py 23813464f8a01564 |
| LEVELS (prod_LEVELS_v8.py 77af5d261ecd6322) | S05, S06, S08 to S13 (each minute) and S01 to S04, S07 (each 5 s) | its driver's cache of A1's rows; imports prod_A1_v1 | driver drive_db2_LEVELS_anyday_v2.py 52b0580e36c79a7c (its MIN8 and SEC5 lines) |
| WORDS (prod_WORDS_v6.py 8f13667fee772831) | S12, S13: the labels FUEL, WHY-DRIVER, HOW-FRESH, PATH-FUEL | imports prod_A1_v1; its driver hands its inputs in | card lines 24 to 27; driver drive_l0b_WORDS_v6.py 2f76828311ae0968 |
| SHAPE_SLOPE, SHAPE_TURN, SHAPE_BURST, SHAPE_TENURE, SHAPE_PCTL24H | S01 to S06, S12, S13 (names A1.<input>.<shape>) | through code/prod_SHAPE_INPUT_v1.py b757dfbe6eb49807, which calls prod_A1_v1.day() (its lines 129 and 138) | UI_DATA_INTERFACE_V2 lines 423 to 424 |
| the engine | not told in this copy | | |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (the coin view by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 section 3; UI_DATA_INTERFACE_V2 lines 140, 227, 495 to 498 |
| the LEVELS fill (fill_LV5_v1.py a05ce4b1e6c3fd00, the 11 PREP_LVF rows of V22) | A1's PRODUCER name only | import | grep of fill_LV5_v1.py |

Finding (a fact, for the JUDGE): A2, A4, A5, A7 (through A4), COIN_C2 and the five SHAPE producers compute A1 with edition 3 (code/prod_A1_v1.py a3a48073381fae4a), not the edition in force (prod_A1_v2.py). Edition 4 changed only the stale stamp (card line 3: the values, known_at, reasons and flags do not change). So these readers miss rule 16's stale: on 14 Jul, 804 rows of 12:47 to 12:56 (work_A1S/JOB6329.log). Each reader's own document names it; A1's cannot fix it.

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on registers/L0B_EDITIONS_V22.tsv (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). A1's driver: work_DB2/drivers_v1/drive_l0b_A1v2_day.py 2698d09b9f3805cb, arguments {D} {J}, packs style driver_links, MEM 2,200 MB (V22 row A1).
- The days built, from each final folder's parts/A1.manifest.tsv (columns rows, coins, file_sha16, t5_hash, verdict, written_utc):

| day | final folder | edition | rows | coins | A1.tsv.gz sha16 | t5_hash | verdict | written UTC |
|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_A1_v2.py | 947,520 | 51 | 42ea755fc11571f2 | d3340c46ad9c85a5 | NO_T5 | 2026-10-05T15:33:58Z |
| 20260707 | 20260707_r3 | prod_A1_v2.py | 947,520 | 51 | 8c4398a52d1572b2 | 3bcf9ab84ff9fe8a | NO_T5 | 2026-10-05T15:53:18Z |
| 20260708 | 20260708_r3 | prod_A1_v2.py | 947,520 | 51 | df72c2d2b79dd7a6 | fa2d4c306cbcf303 | NO_T5 | 2026-10-05T16:13:14Z |
| 20260709 | 20260709_r3 | prod_A1_v2.py | 947,520 | 51 | 436cc6143b055fe3 | 541215408f445305 | NO_T5 | 2026-10-05T16:36:36Z |
| 20260710 | 20260710_r3 | prod_A1_v2.py | 947,520 | 51 | 7cda695f744ab994 | d677769500f8a6ca | NO_T5 | 2026-10-05T16:48:26Z |
| 20260711 | 20260711_r3 | prod_A1_v2.py | 947,520 | 51 | 2efdbe19c231f7b6 | c14ec362b2296583 | NO_T5 | 2026-10-05T16:25:12Z |
| 20260712 | 20260712_r3 | prod_A1_v2.py | 947,520 | 51 | d5dbf7e8671491ce | a73eb530f4e22750 | NO_T5 | 2026-10-05T16:02:21Z |
| 20260713 | 20260713_r3 | prod_A1_v2.py | 947,520 | 51 | ab87940feeae15c7 | bd9c22f905a1e20f | NO_T5 | 2026-10-05T15:31:45Z |
| 20260714 | 20260714_r3 | prod_A1_v2.py | 947,520 | 51 | d960c211a385238c | 560a94be0d0ab15c | NO_T5 | 2026-10-05T15:19:14Z |
| 20260715 | 20260715_r3 | prod_A1_v2.py | 947,520 | 51 | 76b1d505caeac39d | 7987a66dee5a06f1 | NO_T5 | 2026-10-05T15:05:19Z |
| 20260716 | 20260716_r3 | prod_A1_v2.py | 947,520 | 51 | 52471fa8d5b914b5 | 4ab775d170d01c2b | NO_T5 | 2026-10-05T14:47:32Z |
| 20260717 | 20260717_r3 | prod_A1_v2.py | 947,520 | 51 | 9b04c55e01b054d1 | 16c56df441b1d72d | NO_T5 | 2026-10-05T14:17:14Z |
| 20260718 | 20260718_r3 | prod_A1_v2.py | 947,520 | 51 | be8e9feabcd19fbd | 0b7420a3acbe783c | NO_T5 | 2026-10-05T13:56:33Z |
| 20260719 | 20260719_r3 | prod_A1_v2.py | 947,520 | 51 | 054acc919ef8df8e | 4b11858daa880c17 | NO_T5 | 2026-10-05T13:52:37Z |
| 20260720 | 20260720_r2 | prod_A1_v2.py | 947,520 | 51 | 104d3ec8d61e8387 | 6f8e39d1b4fd9a4f | EQUAL | 2026-10-05T12:08:55Z |
| 20260721 | 20260721_r4 | prod_A1_v2.py | 947,520 | 51 | 77e1cc7803bbe57a | 5f5167898280a4b6 | NO_T5 | 2026-10-05T21:05:32Z |
| 20260917 | 20260917 (unsealed) | prod_A1_v2.py | 910,080 | 49 | 80cd8a4bd6ed3ebe | 8826bcf5eaa2ebb0 | EQUAL | 2026-10-05T11:59:03Z |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106). A1 has a recorded T5 for 20 Jul and 17 Sep only (card line 251).
- 22 Jul to 19 Sep: not built yet (board PLAN_v51 b9c8e485a66a1316 items 1e and 2e: after the owner signs off 20 and 21 Jul).


## 10. A1's baseline rows (what the push check will read; section 12)

The rows A1 gets in the s2 table of the unit proposed in section 12 (paths from testbed/value_audit/). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| A1 architecture V1 | registers/ARCH_A1_V1.md | (in the unit table) | (when written) | the owner's ruling of the form | hb/ARC.txt, ARC TEMPLATE READY | A1's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing A1 | the registers it names | - | - |
| A1 card V4 | registers/CARD_A1_V4.md | 5ceda73f9d851faa | 2026-10-05T11:55:34Z | T2 PASS (edges_check_v14 --card) | hb/A1S.txt line 17 | A1's definition, five parts | before reading or changing A1 | - | - | - |
| A1 settings V3 | registers/SETTINGS_A1_V3.tsv | 7c323d98e25e1b4e | 2026-10-05T11:40:12Z | T1, T2 PASS | work_A1S/JOB6325.log | the 13 settings as data; market_silence_s 960 PROPOSED | read by prod_A1_v2 | - | - | - |
| A1 edges V2 | registers/EDGES_A1_V2.tsv | 05eef653e921ac40 | 2026-10-05T11:40:12Z | T2 PASS | hb/A1S.txt line 17 | the 65 edge cases as data | T1 and T2 | - | - | - |
| A1 producer edition 4 | code/prod_A1_v2.py | c9f813ba60f4ac20 | 2026-10-05T11:40:12Z | T1 65 of 65; breaks 13 of 13; T3 and T4 0 faults; T5 SAME | work_A1S/JOB6325.log, JOB6327.log to JOB6329.log | day(D) and at(e, coin) of A1's 13 settings | the edition in force (L0B_EDITIONS_V22) | liquidations and trades through the readers; the roster | nothing | paths_v1, prod_reader_liquidations_v6, prod_stamper_v2 |
| A1 oracle edition 2 | code/oracle_A1_v2.py | 9bb5a25e5da79fe3 | 2026-10-05T11:40:12Z | T2 PASS | hb/A1S.txt line 17 | the independent reading, from the card only | T2 | a planted case | - | - |
| A1 prover edition 3 | code/prove_A1_v3.py | 7e2bde6df4b453d7 | 2026-10-05T11:40:12Z | T1 PASS | work_A1S/JOB6325.log | plants every case and runs it through prod_A1_v2 | T1 | EDGES_A1_V2.tsv | the plants root | plant_A1_v1, prod_A1_v2 |
| A1 plant edition 1 | code/plant_A1_v1.py | fb6b84d03c5897af | 2026-10-04T18:11:32Z | T1 PASS | work_A1S/JOB6325.log | writes a case as Tardis files | T1 | a case | the plants root | - |
| A1 breaks edition 1 | code/breaks_A1_v1.py | 97fdc28c6100c28e | 2026-10-05T11:40:12Z | 13 of 13 caught | work_A1S/JOB6325.log | 13 breaks of rule 16, in every pool worker | the break test | - | - | prove_A1_v3 |
| A1 producer edition 3 (superseded) | code/prod_A1_v1.py | a3a48073381fae4a | 2026-10-04T17:47:39Z | CARD_A1_V3.md part 5 | - | edition 3; still imported by A2, A4, A5, COIN_C2, LEVELS, WORDS, HEALTH and the SHAPE input | history; never for a new build | - | - | - |
| A1 oracle edition 1 (superseded) | code/oracle_A1_v1.py | c1501811f8e3ea4d | 2026-10-04T18:10:18Z | - | - | edition 1 of the reading | history | - | - | - |
| A1 prover edition 1 (superseded) | code/prove_A1_v1.py | 23af509634f04a08 | 2026-10-04T18:11:32Z | - | - | edition 1 of the prover | history | - | - | - |
| A1 prover edition 2 (superseded) | code/prove_A1_v2.py | 1b8bc7000655f7f8 | 2026-10-04T18:12:07Z | - | - | edition 2 of the prover | history | - | - | - |
| A1 card writer 1 (old process) | code/card_write_A1_v1.py | c1a998ca808bcc26 | 2026-10-04T15:23:43Z | - | - | wrote a card of the old process | history | - | - | - |
| A1 card writer 2 (old process) | code/card_write_A1_v2.py | 618ce4f2790ed0b7 | 2026-10-04T15:25:33Z | - | - | wrote a card of the old process | history | - | - | - |
| A1 card writer 3 (old process) | code/card_write_A1_v3.py | f46f18358fa14264 | 2026-10-04T15:40:56Z | - | - | wrote a card of the old process | history | - | - | - |
| A1 card writer 4 (old process) | code/card_write_A1_v4.py | 13e5aa0bb12ef839 | 2026-10-04T15:44:00Z | - | - | wrote a card of the old process | history | - | - | - |
| A1 card writer 5 (old process) | code/card_write_A1_v5.py | fbb1a6659ddf2091 | 2026-10-04T15:44:20Z | - | - | wrote a card of the old process | history | - | - | - |
| A1 edges writer 1 (old process) | code/edges_write_A1_v1.py | a1d1b7eab6a1406f | 2026-10-04T18:10:18Z | - | - | wrote the edges of the old process | history | - | - | - |

The shared pieces A1 runs on get their rows in the unit's SHARED table: code/paths_v1.py e76599a8904cc60c, code/prod_reader_liquidations_v6.py 8566228f82a32839, code/prod_reader_trades_v1.py 926b7ff5dfa16411, code/prod_stamper_v2.py 3dbca3dc161f813a, code/prod_stamper_v1.py a6da6a72a4724d2f, code/l0b_write_v1.py 6f2f1dbd37ef68f7, code/l0b_write_v2.py 42623d6e674bd988, code/edges_check_v14.py e19171305bb52189, code/day_build_v32.py f531637918e240c6.
Not rows (outside the repo, on the WDBLACK drive; open choice 3): the driver work_DB2/drivers_v1/drive_l0b_A1v2_day.py 2698d09b9f3805cb, the T3 scripts work_A1S/t3_A1_v2.py e1ad44afaa33cd8b and work_A1S/measure_liq_silence_v1.py 00201f79b1d5359a.

## 11. The form for every producer (proposed; the owner rules it)

Each producer P gets registers/ARCH_<P>_V1.md with the same sections 0 to 10, each filled from its source, never from memory:

| section | filled from | what it holds |
|---|---|---|
| 0 in force | L0B_EDITIONS_V22 row P; the newest CARD_, SETTINGS_ and EDGES_ of P in registers/ | edition, card, settings, edges, driver, each with sha16 |
| 1 what it is | the card's part 1 | line numbers only |
| 2 the metrics | METRIC_CLOCK_FIFTHS_V2 rows of P; the card; P's EDGES | one row per name: register line, definition (setting row), purpose lines, lines naming it in parts 2 and 3, edge cases, clock ruled and built, fifths, old names |
| 3 inputs | the card's part 2; V22 needs; the driver's NEEDS; parts/P.inputs.tsv | streams, packs, producers read, code imported |
| 4 outputs | the card's part 2; parts/P.manifest.tsv; UI_DATA_INTERFACE_V2 sections 2 and 3.4 | calls, row form, stamps, files, size, census |
| 5 how it is computed | the card's part 3; the edition's '# M:' marks | line ranges, rule count, open choices |
| 6 edge cases | the card's part 4; P's EDGES | shared and own cases, the check |
| 7 tests | the card's part 5; the job logs and heartbeats it names | each test: files with sha16, run, result, receipt |
| 8 interfaces | V22 needs; a grep of the 58 editions in force and their drivers for 'prod_<P>_v'; the card's readers table; UI_DATA_INTERFACE_V2 | every reader: what, how, source |
| 9 build and days | V22 row P; parts/P.manifest.tsv of every final folder and 17 Sep | the driver, and every built day with its verdict |
| 10 baseline rows | the files of sections 0 and 7 inside the repo; every file of code/ named for P | the rows of P's table in the unit (section 12) |

Rules of the form:
- A definition is pointed to (file, sha16, line), never restated. A word copied from the card is in quotes with its line.
- A gap is written as a gap ("no case states this variant", "no T3 recorded for this day"), never filled.
- A name the owner dropped (ruling 5, DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52) is marked DROPPED in section 2, with the row of that file.
- HEALTH (6,898 names) and LEVELS (1,687): section 2 gives one row per setting with its name pattern, its count and its line range in METRIC_CLOCK_FIFTHS_V2 (open choice 4); every other producer lists every name (2 to 160 names).
- A change to P (a new edition, card, settings, edges or test file) = a new ARCH_<P>_V<n+1>.md and new rows in P's table; the old document and rows stay as history.
- Written by one-off shell commands from the registers above; no generator file is saved (the owner, 5 Oct 18:0xZ: no new tools).
- The 57 others go in families (A, B, C, D, E, Z, COIN, Y, TRUTH, SHAPE, then FIFTHS, STREAM_HEALTH, BOOKLEAN, WORDS, LEVELS, HEALTH), a heartbeat per family.

## 12. How the producers join the push check (for the owner's ruling)

What the check does today (facts):
- ops/baseline_check.py 1ff905d66e599bb4 reads only files named ARCHITECTURE.md under daybuilds/ and testbed/ (lines 8, 14), and in each only the table rows under its '## s2' header (lines 18 to 19). A row whose file is missing or changed = DRIFT. A file in that unit's code/ or tests/ with no row = UNBASELINED (lines 31 to 39). Either stops the push (line 43).
- ops/git_commit_push_v2.sh 4719d9921b3d6091 runs ops/map_build.py, then the check; either failing stops the push (its lines 14 and 15). The daily commit job runs it (ops/DAILY_COMMIT_JOB_V4.job.sh.tmpl line 27).
- ops/map_build.py 4473ed33dd0c4189 turns every s2 row into a MAP.tsv name; a repeated name or a missing path stops the push (lines 34 and 87). It writes MAP.tsv, LANES.tsv and TREE.md, so ARC does not run it.
- Today (job 7271, 07:47:24Z, work_ARC/JOB7271.log): units 13, rows 857, drift 0, unbaselined 0.
- value_audit, the home of the 58 producers, is not a unit: no ARCHITECTURE.md. Its code/ holds 869 files that a unit would have to row (860 at the top, 9 in _quarantine, _quarantine_WIN and _scratch_judge; 41 twins are skipped by the check).
- registers/ARCH_<P>_V<n>.md is never read by the check (its name is not ARCHITECTURE.md).
- ops/MAP_EXTRA.tsv bac0223cfc6b8717 holds 2,636 hand rows for value_audit files (809 of code/, 1,796 of registers/), named like 'producer: prod_A1_v2.py'.

The two forms:
- A) ONE unit for all producers (recommended): NEW testbed/value_audit/ARCHITECTURE.md. Its '## s2' holds one table per producer under '### <P>' (three hashes: a '## ' line ends s2, and '## COIN_C1' would be read as a header), then '### SHARED' (readers, stamper, paths, writers, checker, builder), then '### OTHER FILES OF code/' (every other file of code/, one row each, piece 'va-other <file>').
  - Catches a new edition: prod_<P>_v<n+1>.py lands in value_audit/code/ with no row, and the push stops until its rows and its new ARCH document are added. This is .
  - Catches a changed or missing file of any row.
  - Costs: 869 rows now; from then on every lane must add a row for every file it lands in code/, or the daily push stops. The 809 MAP_EXTRA rows of code/ then name the same paths a second time (open choice 5).
- B) One unit per producer: 58 NEW folders testbed/value_audit/arch/<P>/ARCHITECTURE.md, rows pointing at ../../code/... and ../../registers/...
  - Catches a changed or missing file of a row.
  - Does NOT catch a new edition: the check walks only <unit>/code and <unit>/tests (lines 31 to 39), and the code stays in value_audit/code/.

The exact rows (form A): the unit file's s2 header line is '## s2 THE BASELINE AND THE CARDS'; its tables have the 11 columns of every unit (daybuilds/l0_data/ARCHITECTURE.md 4aff676883424a51, its line 19):
| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
A1's rows are section 10. A piece name starts with the producer ('A1 producer edition 4'): no MAP.tsv name starts with 'A1 ' today (MAP.tsv 81c40d3b1ca27ac0), so map_build finds no repeat. The sha16 of each ARCH_<P> file goes in its row of the unit table.
The unit file is built whole in work_ARC and copied in once (cp -n), right after a read-only check of the code/ list, so the push never sees half a table; then the check runs again, read only, to show drift 0 and unbaselined 0.

## 13. Open choices for the owner (my recommendation first in each)

1. The baseline form: A) ONE unit for all producers, NEW testbed/value_audit/ARCHITECTURE.md (recommended: only it stops the push when a new producer edition lands without its document; section 12). B) 58 unit folders (catches changed files only, never a new edition).
2. Under A, every file of value_audit/code/ needs a row: A) ARC writes the 869 rows now (the other files as 'va-other <file>', with the first line of the file as 'does'), and from then on each lane adds the row of every file it lands (recommended; PROJECT_STRUCTURE_V1.md 40361eb2c5d83fe1 section 2: "A file in code/ without a row is not landed"). B) no: then form 1B.
3. The test scripts and drivers outside the repo (T3 scripts in work_<lane>, the day drivers in work_DB2 and other lanes, on the WDBLACK drive): A) each document names them with path and sha16, and they are not rows (recommended now: the daily push must not stop when the drive is not mounted). B) copied into value_audit/tests/ and rowed (a later board item).
4. HEALTH (6,898 names) and LEVELS (1,687): A) section 2 gives one row per setting with its name pattern, count and METRIC_CLOCK_FIFTHS_V2 line range (recommended: a definition is per setting, so nothing is lost, and the document stays readable). B) every name.
5. ops/MAP_EXTRA.tsv's 809 rows of value_audit/code/: A) the JUDGE (its keeper) removes them when the unit lands, so one path has one name (recommended; MAP_EXTRA's own first line: "moved into a unit's ARCHITECTURE.md when it lands"). B) keep both names.

After the ruling ARC writes the 57 other documents in this form, family by family, then the unit file, then runs the check read only (drift 0, unbaselined 0 expected) and says ARC PACKAGE DONE. Nothing else changes: no producer, card, register or existing unit file.

## 11. Every edition of A1 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 1 (2026-10-07T00:39:53Z, SEED): prod_A1_v3.py 98349a4fa1c99f12; driver ${DATA_DRIVE}/judge_scratch/work_CLK/drivers/drive_l0b_A1v3_day.py ae79c1a9f18ef63a; card CARD_A1_V5.md 7d0fff501e319c2a; status IN.

### 11a. Every installed row of A1, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2026-10-07T00:39:53Z | SEED | prod_A1_v3.py | 98349a4fa1c99f12 | drive_l0b_A1v3_day.py | ae79c1a9f18ef63a | CARD_A1_V5.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | NEWEST edition (V3): edition prod_A1_v2.py (A1 edition 4, A1S), NEEDS reader_v6 D-2 to D (A1S driver and reader map V1), WORK work_DB2/links |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_A1_v1.py | a3a48073381fae4a | never | prod_A1_v1.py (the JUDGE, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF A1 liq_dollars, written from its card |
| prod_A1_v2.py | c9f813ba60f4ac20 | never | prod_A1_v2.py (A1S for the JUDGE, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_A1_v1.py a3a48073381fae4a) + RULE 16 of |
| prod_A1_v3.py | 98349a4fa1c99f12 | 1 | prod_A1_v3.py (CLK for the JUDGE, 6 Oct 2026, board p4). PAPER F258. EDITION 3 = edition 2 (prod_A1_v2.py c9f813ba60f4ac20) + RULE 17 of |

A new edition of A1 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
