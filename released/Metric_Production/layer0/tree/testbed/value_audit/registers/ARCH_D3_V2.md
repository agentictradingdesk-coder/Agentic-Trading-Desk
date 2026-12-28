# D3 book_depth: the architecture document (edition 2)

Edition 2 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_D3_V1.md 7ab84ea76b770a6c with ONLY section 11 added (every edition of D3, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.

## 0. In force (registers/L0B_EDITIONS_V23.tsv 1ebab7f340067d30, row D3)

| piece | file | sha16 |
|---|---|---|
| card (edition 4, 218 lines) | registers/CARD_D3_V4.md | 9e404ff4543908ab |
| settings | registers/SETTINGS_D3_V2.tsv | f9187967206f5310 |
| edge cases (50) | registers/EDGES_D3_V4.tsv | 6a1770fb5d719cc0 |
| producer | code/prod_D3_v3.py | adfde679019d2cf7 |
| the list of its names (23) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 637 to 659 | f0d591017d6df718 |
| day driver | work_DB2/drivers_v1/drive_l0b_D3v3_day.py | f00eb889f37622fe |

Kind basic, needs -, status IN, MEM 9,000 MB, 34.2 s on 20 Jul (V23 row D3: kind, needs, status, mem_mb, seconds_20jul).

Edition history: card lines 3, 5, 7.

## 1. What it is (card part 1, lines 11 to 68)

| question | card lines |
|---|---|
| What it is | 13 to 14 |
| What it is used for | 15 to 16 |
| How to read it | 17 to 24 |
| Who reads it today, and by what rule | 25 to 34 |
| The five decisions | 35 to 44 |
| The settings | 45 to 66 |
| The scale and the limits | 67 to 68 |

## 2. The metrics: 23 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 100 to 132). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_D3_V4.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/D3.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 637 | 49 | 15, 18, 33 | 76, 82, 95, 111, 116, 117, 122, 125 | E1 E2 E3 E4 E5 E6 E7 E8 E9 E10 E11 E12 E13 E14 E15 E16 E17 E18 E19 E20 E21 E22 E23 E24 E25 E26 E27 E28 E36 E49 (30) | 60 s / 60 s | YES | CUBE.top_depth_usd | yes |
| S01.quotes_off | 638 | 49 | 15, 18, 33 | 76, 82, 95, 111, 116, 117, 122, 125 | E4 E19 E49 (3) | 60 s / 60 s | YES | - | yes |
| S02 | 639 | 50 | 15, 33, 40 | 82, 112 | E1 E4 E27 E28 (4) | 60 s / 60 s | YES | CUBE.depth_imb | yes |
| S03 | 640 | 51 | 15, 33, 40 | 82, 112 | E1 E27 E31 (3) | 60 s / 60 s | YES | EF.ef_near_imb | yes |
| S04 | 641 | 52 | 15, 33, 40 | 82, 96, 112, 127 | E1 E27 E28 E29 E30 (5) | 60 s / 60 s | YES | EF.ef_imb_010 | yes |
| S05 | 642 | 53 | 15, 33, 40 | 82, 96, 112 | E1 E27 E28 (3) | 60 s / 60 s | YES | EF.ef_imb_030 | yes |
| S06 | 643 | 54 | 15, 33, 40 | 82, 96, 112 | E1 E27 E28 (3) | 60 s / 60 s | YES | EF.ef_imb_050 | yes |
| S07 | 644 | 55 | 15, 33 | 82, 113 | E1 E27 E31 (3) | 60 s / 60 s | NO | EF.ef_mp_depth | yes |
| S08 | 645 | 56 | 15, 33 | 82, 113 | E1 E27 E31 (3) | 60 s / 60 s | YES | EF.ef_micro_dev_d | yes |
| S09 | 646 | 57 | 15, 33, 40 | 82, 114 | E1 E27 E32 E33 (4) | 60 s / 60 s | YES | EF.ef_bid_wall_dist | yes |
| S10 | 647 | 58 | 15, 33, 40 | 82, 114 | E1 E27 (2) | 60 s / 60 s | YES | EF.ef_ask_wall_dist | yes |
| S11 | 648 | 59 | 15, 33, 40 | 82, 114 | E1 E27 E31 E32 E33 (5) | 60 s / 60 s | YES | EF.ef_bid_wall_x | yes |
| S12 | 649 | 60 | 15, 33, 40 | 82, 114 | E1 E27 E35 (3) | 60 s / 60 s | YES | EF.ef_ask_wall_x | yes |
| S13 | 650 | 61 | 15, 33, 40 | 75, 82, 89, 109, 115 | E1 E27 E34 E36 (4) | 60 s / 60 s | YES | EF.ef_bid_wall_trend | yes |
| S14 | 651 | 62 | 15, 33, 40 | 75, 82, 89, 115 | E1 E27 E35 (3) | 60 s / 60 s | YES | EF.ef_ask_wall_trend | yes |
| S15 | 652 | 63 | 15, 21, 33 | 76, 82, 89, 95, 117, 119, 122 | E1 E27 E37 (3) | 60 s / 60 s | YES | EF.ef_xs_depth_usd | yes |
| S15.quotes_off | 653 | 63 | 15, 21, 33 | 76, 82, 89, 95, 117, 119, 122 | E37 (1) | 60 s / 60 s | YES | - | yes |
| S16 | 654 | 64 | 15, 18, 29, 30, 39, 43 | 76, 82, 89, 95, 116, 117, 118, 119, 122, 125 | E1 E15 E23 E24 E38 E39 E40 E41 E42 E43 E44 E45 E50 (13) | 60 s / 60 s | YES | depth, cube_market.mkt_depth (the twin, O1) | yes |
| S16.coverage | 655 | 64 | 15, 18, 29, 30, 39, 43 | 76, 82, 89, 95, 116, 117, 118, 119, 122, 125 | E15 E38 E39 E50 (4) | 60 s / 60 s | NO | - | yes |
| S16.quotes_off | 656 | 64 | 15, 18, 29, 30, 39, 43 | 76, 82, 89, 95, 116, 117, 118, 119, 122, 125 | E43 (1) | 60 s / 60 s | YES | - | yes |
| S17 | 657 | 65 | 15, 21, 22, 31, 32, 43 | 75, 76, 82, 89, 95, 109, 118, 119, 122 | E1 E23 E40 E42 E43 E44 E45 E46 E47 E48 (10) | 60 s / 60 s | YES | depth_thin_z | yes |
| S17.coverage | 658 | 65 | 15, 21, 22, 31, 32, 43 | 75, 76, 82, 89, 95, 109, 116, 118, 119, 122 | none (0) | 60 s / 60 s | NO | - | yes |
| S17.quotes_off | 659 | 65 | 15, 21, 22, 31, 32, 43 | 75, 76, 82, 89, 95, 109, 118, 119, 122 | E43 (1) | 60 s / 60 s | YES | - | yes |

Notes, each with its source:
- 23 of the 23 register names are built on 21 Jul.
- Fifths NO (register column fifths): 3 names: S07, S16.coverage, S17.coverage.
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): section 1 "Read by a word family, or through a setting a chain reads (first)": #4 "D3 cube_market.mkt_depth" kept (card line 3, 9, 64, 116, 125, setting S16).

## 3. Inputs (card part 2, lines 69 to 99)

- Part 2's headings: **Inputs** line 71; **Outputs** line 82.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_D3_v3.py): prod_D3_v1 (NOT the edition in force: prod_D3_v3.py); prod_D3_v2 (NOT the edition in force: prod_D3_v3.py).
- Its driver work_DB2/drivers_v1/drive_l0b_D3v3_day.py (sha16 on disk f00eb889f37622fe) names: prod_D3_v2 (NOT the edition in force: prod_D3_v3.py); prod_D3_v3 (the edition in force).
- Code of code/ it imports: prod_D3_v2.py 87212b0fca4b0a1c.
- Settings files its code names: SETTINGS_D3_V1.tsv, SETTINGS_D3_V2.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/D3.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 6881 | - |
| driver | drive_l0b_D3v3_day.py | f00eb889f37622fe |
| driver | day_build_v25.py | be9535529946ec83 |
| edition | prod_D3_v3.py | adfde679019d2cf7 |
| settings | SETTINGS_D3_V2.tsv | f9187967206f5310 |
| marker | book_snapshot_25_v1_20260720 | 337c2923dd206c13 |
| marker | book_snapshot_25_v1_20260721 | a58bf2fcdab227f4 |
| marker | quotes_v2_20260720 | 47c15cbddcedc911 |
| marker | quotes_v2_20260721 | 81d7b59c8c5944d3 |
| links | packs_D3_20260721_r2 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 69 to 99)

- Part 2's output lines: **Outputs** line 82.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): D3.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/D3.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/D3.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/D3.manifest.tsv of each day folder: 1,232,640 rows, 23 names, 51 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721; 1,183,680 rows, 23 names, 49 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming D3: 164, 251, 559, 560.

## 5. How it is computed (card part 3, lines 100 to 132)

- Part 3's headings: **Source.** line 102; **Processing.** line 104; **OPEN choices** line 124.
- In the code: 3 lines marked '# M:' (3 different names) in code/prod_D3_v3.py (grep).
- Lines of the card holding the word OPEN: 9, 91, 105, 106, 107, 124.

## 6. Edge cases (card part 4, lines 133 to 196; registers/EDGES_D3_V4.tsv 6a1770fb5d719cc0)

- 50 cases in EDGES_D3_V4.tsv: 0 shared input cases (N ids) and 50 own cases (E ids).
- Part 4's headings: **D3's own cases (every boundary of part 3):** line 168.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 197 to 218)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 201 | "each case planted as files (plant_Q4_v4.py), run through the producer (prove_D3_v1.py) / every setting the case is about gives its exact answer, flags, stated stamps and stated variants; E1 refused" |
| T2 Two readings | 202 | "each case through the independent reading (oracle_D3_v1.py): edges_check_v14.py --card / it equals the hand answer (EDGES D3 PASS, SELFTEST ALL EXPECTATIONS HOLD)" |
| T3 Real days | 203 | "17 Sep (then 28 Jul and 19 Aug): every setting and variant, at every minute end, for 3 coins and the market / every value, reason and flag equals the independent reading on the day's raw rows (oracle_" |
| T4 Stamps and empties | 204 | "every value of a day() run / the 8 stamps filled; empty never 0; known_at never after as_of; the stamper refuses a value beside a reason and a known_at after as_of" |
| T5 Same bytes | 205 | "day() run twice on 17 Sep / the same hash" |
| T6 Levels | 206 | "from T3 / the per-coin and market scale written into part 1 (not run in this edition)" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 202, 211 |
| code/oracle_D3_v1.py | 3dd6e9f68ec5a40e | 202 |
| code/oracle_D3_v3.py | dc8a4db9a596ffe9 | 211 |
| code/plant_Q4_v4.py | 2d87d9634f9d3e08 | 201 |
| code/prove_D3_v1.py | dbc2ffde751aa879 | 201 |
| code/prove_D3_v2.py | fdcc1c9134f55455 | 214 |
| code/prove_D3_v3.py | 206e162549b28586 | 212 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 5049 | orch1_20260817/runner/Q_JUDGE/logs/5049_judge_D3_T1.status; orch1_20260817/runner/Q_JUDGE/logs/5049_judge_D3_T1.log | 208 |
| 5058 | orch1_20260817/runner/Q_JUDGE/logs/5058_judge_D3_realday.log; orch1_20260817/runner/Q_JUDGE/logs/5058_judge_D3_realday.status | 208 |
| 6030 | orch1_20260817/runner/Q_V2/logs/6030_judge_D3_t2_t1_breaks.status; orch1_20260817/runner/Q_V2/logs/6030_judge_D3_t2_t1_breaks.log | 211, 212, 213 |
| 6031 | orch1_20260817/runner/Q_BUILD/logs/6031_judge_D3_realday.log; orch1_20260817/runner/Q_BUILD/logs/6031_judge_D3_realday.status | 214 |
| 6034 | orch1_20260817/runner/Q_BUILD/logs/6034_judge_l0b_D3_20260720.log; orch1_20260817/runner/Q_BUILD/logs/6034_judge_l0b_D3_20260720.status | 217 |
| 6035 | orch1_20260817/runner/Q_V2/logs/6035_judge_l0b_D3.status; orch1_20260817/runner/Q_V2/logs/6035_judge_l0b_D3.log | 217 |

## 8. Interfaces: who reads D3, and how

| reader | what it reads | how | source |
|---|---|---|---|
| D5 (prod_D5_v1.py) | the code of prod_D3_v2 (an import) | prod_D5_v1.py imports prod_D3_v2: NOT the edition in force (prod_D3_v3.py); which of its functions it calls is not checked here |  grep of prod_D5_v1.py |
| PREP_LVF_A2 (fill_LV5_v1.py) | the code of prod_D3_v3 (an import) | fill_LV5_v1.py imports prod_D3_v3: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_A4 (fill_LV5_v1.py) | the code of prod_D3_v3 (an import) | fill_LV5_v1.py imports prod_D3_v3: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_B1 (fill_LV5_v1.py) | the code of prod_D3_v3 (an import) | fill_LV5_v1.py imports prod_D3_v3: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_C4C6 (fill_LV5_v1.py) | the code of prod_D3_v3 (an import) | fill_LV5_v1.py imports prod_D3_v3: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_C5 (fill_LV5_v1.py) | the code of prod_D3_v3 (an import) | fill_LV5_v1.py imports prod_D3_v3: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_D2 (fill_LV5_v1.py) | the code of prod_D3_v3 (an import) | fill_LV5_v1.py imports prod_D3_v3: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_D3 (fill_LV5_v1.py) | the code of prod_D3_v3 (an import) | fill_LV5_v1.py imports prod_D3_v3: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_D4 (fill_LV5_v1.py) | the code of prod_D3_v3 (an import) | fill_LV5_v1.py imports prod_D3_v3: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_E1 (fill_LV5_v1.py) | the code of prod_D3_v3 (an import) | fill_LV5_v1.py imports prod_D3_v3: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_E3 (fill_LV5_v1.py) | the code of prod_D3_v3 (an import) | fill_LV5_v1.py imports prod_D3_v3: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_Y3 (fill_LV5_v1.py) | the code of prod_D3_v3 (an import) | fill_LV5_v1.py imports prod_D3_v3: the edition in force |  grep of fill_LV5_v1.py |
| FIFTHS (prod_FIFTHS_v6.py) | D3's built part | handed in by the day build | V23 row FIFTHS, column needs: D3 |
| HEALTH (prod_HEALTH_v5.py) | D3's built part | handed in by the day build | V23 row HEALTH, column needs: D3 |
| LEVELS, through PREP_LVF_D3 (fill_LV5_v1.py) | D3's values for the LEVELS fill | the PREP row runs before LEVELS in the day build | V23 rows PREP_LVF_D3 and LEVELS, column needs |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- Name only, no import line (a docstring, a comment or a string; nothing read through it): the edition or driver of LEVELS names prod_D3_v3.
- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming D3: 72.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading D3's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). D3's driver: work_DB2/drivers_v1/drive_l0b_D3v3_day.py f00eb889f37622fe, arguments '{D}', packs style driver_dir, MEM 9,000 MB (V23 row D3).
- The editions of D3 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_D3_v1.py | 8a33e29245c596df | 2026-10-05T02:56:15Z | older |
| code/prod_D3_v2.py | 87212b0fca4b0a1c | 2026-10-05T03:29:01Z | older |
| code/prod_D3_v3.py | adfde679019d2cf7 | 2026-10-05T09:43:19Z | in force (V23) |

- The days, from each day folder's parts/D3.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | D3.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_D3_v3.py | 1,232,640 | 51 | 38b6abf3cb2e50f2 | 16e4bd54a61f43bc | NO_T5 | 2026-10-05T15:32:45Z | yes |
| 20260707 | 20260707_r3 | prod_D3_v3.py | 1,232,640 | 51 | f317b01ee391755b | cf2115e89bd500aa | NO_T5 | 2026-10-05T15:53:05Z | yes |
| 20260708 | 20260708_r3 | prod_D3_v3.py | 1,232,640 | 51 | 2cac6aa50d224ede | 65bb7e7feebbd837 | NO_T5 | 2026-10-05T16:12:58Z | yes |
| 20260709 | 20260709_r3 | prod_D3_v3.py | 1,232,640 | 51 | e009934b1207c676 | fb9a275b03c400c8 | NO_T5 | 2026-10-05T16:31:02Z | yes |
| 20260710 | 20260710_r3 | prod_D3_v3.py | 1,232,640 | 51 | 506dd801d2897c86 | fb25f33a49408289 | NO_T5 | 2026-10-05T16:50:58Z | yes |
| 20260711 | 20260711_r3 | prod_D3_v3.py | 1,232,640 | 51 | dee9206b5827b487 | ad1efc1afe94d341 | NO_T5 | 2026-10-05T16:26:40Z | yes |
| 20260712 | 20260712_r3 | prod_D3_v3.py | 1,232,640 | 51 | c2821772bc1c55bd | cc0d44d0eb830d59 | NO_T5 | 2026-10-05T16:04:44Z | yes |
| 20260713 | 20260713_r3 | prod_D3_v3.py | 1,232,640 | 51 | e67f62c399dde56d | fe82d76b767c4817 | NO_T5 | 2026-10-05T15:36:31Z | yes |
| 20260714 | 20260714_r3 | prod_D3_v3.py | 1,232,640 | 51 | 7c676fdca8a45f14 | ad9b1d7e70c308c2 | NO_T5 | 2026-10-05T15:20:38Z | yes |
| 20260715 | 20260715_r3 | prod_D3_v3.py | 1,232,640 | 51 | 44d09f601872ec6c | 5b9e83023e1da3ee | NO_T5 | 2026-10-05T15:07:15Z | yes |
| 20260716 | 20260716_r3 | prod_D3_v3.py | 1,232,640 | 51 | e6bae3020c835ba9 | 12c82e154aaa66dc | NO_T5 | 2026-10-05T14:53:43Z | yes |
| 20260717 | 20260717_r3 | prod_D3_v3.py | 1,232,640 | 51 | bef94d9b9caa8d8b | ff9974dbab51c7fa | NO_T5 | 2026-10-05T14:18:19Z | yes |
| 20260718 | 20260718_r3 | prod_D3_v3.py | 1,232,640 | 51 | a0d44303e39e17b6 | b2df078c4510475e | NO_T5 | 2026-10-05T13:57:34Z | yes |
| 20260719 | 20260719_r3 | prod_D3_v3.py | 1,232,640 | 51 | 61526045ecab51b0 | 8269ebea6d5f0138 | NO_T5 | 2026-10-05T13:55:05Z | yes |
| 20260720 | 20260720_r3 | prod_D3_v3.py | 1,232,640 | 51 | 4c053ee366e177a8 | 46cd1e931c3dac5a | NO_T5 | 2026-10-05T10:12:34Z | yes |
| 20260721 | 20260721_r5 | prod_D3_v3.py | 1,232,640 | 51 | bce44fd1516d9653 | 4e5e18badcfe7ff1 | NO_T5 | 2026-10-05T21:11:06Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_D3_v3.py | 1,183,680 | 49 | 06e12dd224050154 | 0756ff7776b094e5 | EQUAL | 2026-10-05T10:07:39Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. D3's baseline rows (what the push check will read)

The rows D3 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| D3 architecture V1 | registers/ARCH_D3_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | D3's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing D3 | the registers it names | - | - |
| D3 card V4 | registers/CARD_D3_V4.md | 9e404ff4543908ab | 2026-10-05T10:11:59Z | T2 (edges_check_v14 --card) | card part 5 | D3's definition, five parts | before reading or changing D3 | - | - | - |
| D3 settings V2 | registers/SETTINGS_D3_V2.tsv | f9187967206f5310 | 2026-10-05T09:43:05Z | T1, T2 | card part 5 | the settings as data | read by code/prod_D3_v3.py | - | - | - |
| D3 edges V4 | registers/EDGES_D3_V4.tsv | 6a1770fb5d719cc0 | 2026-10-05T09:44:50Z | T2 | card part 5 | the 50 edge cases as data | T1 and T2 | - | - | - |
| D3 oracle_D3_v1.py | code/oracle_D3_v1.py | 3dd6e9f68ec5a40e | 2026-10-05T02:44:02Z | named in card part 5 | card part 5, lines 202 | oracle_D3_v1.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 3 (test), T2: THE INDEPENDENT READING OF D3 boo | the tests of card part 5 | - | - | - |
| D3 oracle_D3_v2.py | code/oracle_D3_v2.py | 5c0ab678fe78b8ee | 2026-10-05T03:29:01Z | - | - | oracle_D3_v2.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 3 (test), T3. Edition 2 = edition 1 (oracle_D3_ | not named by the card in force or V23 | - | - | - |
| D3 oracle_D3_v3.py | code/oracle_D3_v3.py | dc8a4db9a596ffe9 | 2026-10-05T04:35:57Z | named in card part 5 | card part 5, lines 211 | oracle_D3_v3.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 3 (test), T3. Edition 3 = edition 2 (oracle_D3_ | the tests of card part 5 | - | - | - |
| D3 prod_D3_v1.py | code/prod_D3_v1.py | 8a33e29245c596df | 2026-10-05T02:56:15Z | - | - | prod_D3_v1.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF D3 book_depth, written | history; never for a new build | - | - | - |
| D3 prod_D3_v2.py | code/prod_D3_v2.py | 87212b0fca4b0a1c | 2026-10-05T03:29:01Z | - | - | prod_D3_v2.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 2 (build), edition 2 of THE PRODUCER OF D3 book_d | history; never for a new build | - | - | - |
| D3 prod_D3_v3.py | code/prod_D3_v3.py | adfde679019d2cf7 | 2026-10-05T09:43:19Z | T1 to T5 (card part 5) | card part 5, lines 197 on | prod_D3_v3.py (P1B for the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build), EDITION 3 OF THE PRODUCER OF D3 book_dep | the edition in force (L0B_EDITIONS_V23) | - | - | prod_D3_v2 |
| D3 prove_D3_v1.py | code/prove_D3_v1.py | dbc2ffde751aa879 | 2026-10-05T02:56:15Z | named in card part 5 | card part 5, lines 201 | prove_D3_v1.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. A copy of prove_D2_v1.py (a643fe958fddc546) for D3: t | the tests of card part 5 | - | - | - |
| D3 prove_D3_v2.py | code/prove_D3_v2.py | fdcc1c9134f55455 | 2026-10-05T03:29:01Z | named in card part 5 | card part 5, lines 214 | prove_D3_v2.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 3 (test) of D3 on a real day: T3, T4, T5 and the | the tests of card part 5 | - | - | - |
| D3 prove_D3_v3.py | code/prove_D3_v3.py | 206e162549b28586 | 2026-10-05T09:48:08Z | named in card part 5 | card part 5, lines 212 | prove_D3_v3.py (P1B for the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = prove_D3_v1.py (dbc2ffde751aa879) for prod_ | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v1/drive_l0b_D3v3_day.py f00eb889f37622fe.
The shared pieces it runs on get their rows in the unit's SHARED table: none; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of D3 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 25 (2026-10-07T00:39:53Z, SEED): prod_D3_v3.py adfde679019d2cf7; driver ${DATA_DRIVE}/judge_scratch/work_ARC/im_ed/drivers/drive_l0b_D3v3_day_v2.py e3c01f1b9c0464c0; card CARD_D3_V4.md 9e404ff4543908ab; status IN.

### 11a. Every installed row of D3, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 25 | 2026-10-07T00:39:53Z | SEED | prod_D3_v3.py | adfde679019d2cf7 | drive_l0b_D3v3_day_v2.py | e3c01f1b9c0464c0 | CARD_D3_V4.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | NEWEST edition (V3): edition prod_D3_v3.py (P1B; the same call as drive_l0b_D3v3.py) |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_D3_v1.py | 8a33e29245c596df | never | prod_D3_v1.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF D3 book_depth, written from its card |
| prod_D3_v2.py | 87212b0fca4b0a1c | never | prod_D3_v2.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 2 (build), edition 2 of THE PRODUCER OF D3 book_depth: |
| prod_D3_v3.py | adfde679019d2cf7 | 25 | prod_D3_v3.py (P1B for the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build), EDITION 3 OF THE PRODUCER OF D3 book_depth, from |

A new edition of D3 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
