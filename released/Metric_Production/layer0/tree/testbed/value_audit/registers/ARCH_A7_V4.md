# A7 oi_since_wave: the architecture document (edition 4)

Edition 4 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_A7_V3.md 2a2564ecd8c4abec with ONLY section 11 added (every edition of A7, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

Edition 3 (A1E for the JUDGE, 6 Oct 2026, board gE; FOR ALL 21:41:50Z, the import-only editions) = ARCH_A7_V2.md (2e90a020653fd590, ARC) with a new section 0 naming the import-only edition 3 of the code; everything after it is edition 2 of this document, unchanged: card line numbers there are those of the card it names; registers/CARD_A7_V6.md holds CARD_A7_V5.md's lines 2 lines lower from line 3 (its lines 3 and 4 are the new edition line), with the tests of edition 6 appended at its end.

## 0. In force (the edition installed by day_build_v37 --install; registers/PRODUCER_EDITIONS.tsv row A7)

| piece | file | sha16 |
|---|---|---|
| card (edition 6, 201 lines) | registers/CARD_A7_V6.md | 998506e4bef9e144 |
| settings | registers/SETTINGS_A7_V1.tsv | 6319ec3f0ba15644 |
| edge cases | registers/EDGES_A7_V3.tsv | 8319ad095128e757 |
| producer | code/prod_A7_v3.py | 2aab402dd1a90d58 |
| E2, A4 | loaded through code/edition_loader_v1.py (EL.load('E2'), EL.load('A4'): their newest passed editions) | 175ef84d1e97c41a |
| day driver | work_A1E/build/drive_l0b_A7v3_day_r2.py | d32dfb6944aadd3b |
| the driver's digest | code/prove_A7_v3.py | 44e338ad08608ef1 |
| pass record | registers/CARD_A7_V6.md line 200: INSTALL PASS A7 prod_A7_v3.py 2aab402dd1a90d58 IMPORT FAST PATH PASS jobs 8650 | job 8650 exit 0 |

MEM 2,300 MB as in force (E1R register L0B_EDITIONS_E1_DRAFT_V7.tsv 66b7d66af0e83c34, row A7); 8 workers (the driver).


ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.


**Edition 2 of this document (ARC, 6 Oct 2026, FOR ARC 21:52:59Z, E1R (N) 21:49:49Z).** It names the edition of the rebuild of 20 and 21 Jul in section 0: code/prod_A7_v2.py 5cbf1d301c7305e9 (edition 1 of this document, registers/ARCH_A7_V1.md 08bb745c97add8e5, named prod_A7_v1.py d8d64e51341ddfbd). Sections 1 to 10 below are edition 1's text unchanged: their card line numbers point to the card edition 1 named, not to registers/CARD_A7_V5.md; re-pointing them to this card is the next edition of this document (a gap, written). As implemented on 6 Oct 2026.

## 0 (edition 2 of this document). In force then for the rebuild of 20 and 21 Jul (E1R's draft row: work_E1R/E1_ROWS_V9.tsv 8af61fcff0421b7d, member A7, state READY)

| piece | file | sha16 |
|---|---|---|
| card (edition 5, 188 lines) | registers/CARD_A7_V5.md | c111fe393a5fd817 |
| settings | registers/SETTINGS_A7_V1.tsv | 6319ec3f0ba15644 |
| edge cases | registers/EDGES_A7_V3.tsv | 8319ad095128e757 |
| producer | code/prod_A7_v2.py | 5cbf1d301c7305e9 |
| the list of its names (16) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 148 to 163 | f0d591017d6df718 |
| day driver | work_A1E/build/drive_l0b_A7v2_day.py | 62fdd8f7521e53a8 |

Kind basic, needs -, MEM 2300 MB, cores 1.8 (the row: kind, needs, mem_mb, cores). Its pass: hb/A1E.txt 16:56:33Z 'A1E PACKAGE DONE 2f'.

## 1. What it is (card part 1, lines 11 to 57)

| question | card lines |
|---|---|
| What it is | 13 to 14 |
| What it is used for | 15 to 16 |
| How to read it | 17 to 22 |
| Who reads it today, and by what rule | 23 to 30 |
| The five decisions | 31 to 40 |
| The settings | 41 to 55 |
| The scale and the limits: | 56 to 57 |

## 2. The metrics: 16 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 76 to 107). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_A7_V3.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/A7.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 148 | 45 | 15, 27, 39 | 69, 85 | E1 E28 E30 N1 N1b N1c N1d N2 N4 N5 N6 N8 E60 E50 E61 E62 E63 E64 E65 E66 E67 E68 E70 E71 E72 E73 E74 E75 (28) | 60 s / 60 s | YES | m5_long_oi_chg_share, coin.m5_long_oi_chg_share | yes |
| S02 | 149 | 46 | 15, 27, 39 | 65, 69, 78, 83, 86, 93 | E1 E28 E30 N2 N4 E60 E61 E62 E63 E66 E67 E68 E75 (13) | 60 s / 60 s | YES | m5_long_oi_chg_usd, coin.m5_long_oi_chg_usd | yes |
| S03 | 150 | 47 | 15, 27 | 69, 85 | E1 E28 E30 E60 E64 (5) | 60 s / 60 s | YES | m5_short_oi_chg_share, coin.m5_short_oi_chg_share | yes |
| S04 | 151 | 48 | 15, 27 | 64, 69, 78, 81, 86, 94 | E1 E28 E30 E64 (4) | 60 s / 60 s | YES | m5_short_oi_chg_usd, coin.m5_short_oi_chg_usd | yes |
| S05 | 152 | 49 | 15, 27, 37 | 64, 69, 78, 81, 87, 89, 94 | E1 E28 E30 N1 N2 E60 E50 E61 E62 E69 E75 (11) | 60 s / 60 s | YES | m5_mkt_long_oi_chg_share | yes |
| S05.coverage | 153 | 49 | 15, 27, 37 | 64, 69, 70, 78, 81, 87, 89, 91, 94 | N2 E60 (2) | 60 s / 60 s | NO | - | yes |
| S06 | 154 | 50 | 15, 27, 37 | 69, 87, 90 | E1 E28 E30 E60 E61 E63 E69 E75 (8) | 60 s / 60 s | YES | m5_mkt_long_oi_chg_share_median | yes |
| S06.coverage | 155 | 50 | 15, 27, 37 | 69, 70, 87, 90, 91 | E63 (1) | 60 s / 60 s | NO | - | yes |
| S07 | 156 | 51 | 15, 27 | 69, 87, 88 | E1 E28 E30 N2 E60 E61 E63 E69 E70 E74 E75 (11) | 60 s / 60 s | YES | m5_mkt_long_oi_chg_usd_sum | yes |
| S07.coverage | 157 | 51 | 15, 27 | 69, 70, 87, 88, 91 | E63 E70 (2) | 60 s / 60 s | NO | - | yes |
| S08 | 158 | 52 | 15, 27 | 69, 87, 89 | E1 E28 E30 E60 E64 (5) | 60 s / 60 s | YES | m5_mkt_short_oi_chg_share | yes |
| S08.coverage | 159 | 52 | 15, 27 | 69, 70, 87, 89, 91 | none (0) | 60 s / 60 s | NO | - | yes |
| S09 | 160 | 53 | 15, 27 | 69, 87, 90 | E1 E28 E30 E64 (4) | 60 s / 60 s | YES | m5_mkt_short_oi_chg_share_median | yes |
| S09.coverage | 161 | 53 | 15, 27 | 69, 70, 87, 90, 91 | none (0) | 60 s / 60 s | NO | - | yes |
| S10 | 162 | 54 | 15, 27 | 69, 87, 88 | E1 E28 E30 E64 (4) | 60 s / 60 s | YES | m5_mkt_short_oi_chg_usd_sum | yes |
| S10.coverage | 163 | 54 | 15, 27 | 69, 70, 87, 88, 91 | none (0) | 60 s / 60 s | NO | - | yes |

Notes, each with its source:
- 16 of the 16 register names are built on 21 Jul.
- Fifths NO (register column fifths): 6 names: S05.coverage, S06.coverage, S07.coverage, S08.coverage, S09.coverage, S10.coverage.
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 58 to 75)

- Part 2's headings: **Inputs** line 60; **Outputs** line 69.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_A7_v1.py): prod_A4_v1 (the edition in force); prod_E2_v1 (the edition in force); prod_stamper_v2.
- Its driver work_DB2/drivers_v2/drive_l0b_A7_day_v2.py (sha16 on disk 0bf2d94f00798b28) names: prod_A7_v1 (the edition in force).
- Its driver's NEEDS lines: "# DB2 (5 Oct 2026, 14:2xZ): ${DATA_DRIVE}/judge_scratch/work_DB2/drivers_v1/drive_l0b_A7_day_v2.py 924b3ad7bad72512 with NEEDS widened to registers/L0B_READER_MAP_V1.tsv (the days the producer reads; 17 Jul job 6641: this driver's reader built 50 liquidations_v6 packs of a day from the raw files," / "NEEDS = {'reader_v6': [-3, -2, -1, 0], 'derivative_ticker_v2': [-2, -1, 0], 'hl_derivative_ticker_v1': [-2, -1, 0]}" / "for rdir, offs in sorted(NEEDS.items()):".
- Code of code/ it imports: paths_v1.py e76599a8904cc60c, prod_A4_v1.py b48b0173966666a4, prod_E2_v1.py b4a4448d6add1351, prod_stamper_v2.py 3dbca3dc161f813a.
- Settings files its code names: SETTINGS_A7_V1.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/A7.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 6112 | - |
| driver | drive_l0b_A7_day_v2.py | ea115ec24fb5c6e2 |
| driver | day_build_v1.py | 9b5d541bf4ee0dbc |
| edition | prod_A7_v1.py | d8d64e51341ddfbd |
| settings | SETTINGS_A7_V1.tsv | 6319ec3f0ba15644 |
| marker | liquidations_v6_20260718 | 29ffe29f716ea44f |
| marker | liquidations_v6_20260719 | ab1b3c97ffb1e426 |
| marker | liquidations_v6_20260720 | fb6bab549056ee7e |
| marker | liquidations_v6_20260721 | 55feee6a80f492da |
| marker | derivative_ticker_v2_20260719 | 4be79d8ca663af75 |
| marker | derivative_ticker_v2_20260720 | 8820d20bfc7b3146 |
| marker | derivative_ticker_v2_20260721 | 93dbfdfa15fd438f |
| marker | hl_derivative_ticker_v1_20260719 | 201bd3bd136b536a |
| marker | hl_derivative_ticker_v1_20260719_v2 | 1e065cd28a9222a3 |
| marker | hl_derivative_ticker_v1_20260720 | 58964dc63797c2a8 |
| marker | hl_derivative_ticker_v1_20260720_v2 | dc99a4f7965328fb |
| marker | hl_derivative_ticker_v1_20260721 | 5837035d7ba8488f |
| links | packs_6112_A7_20260721 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 58 to 75)

- Part 2's output lines: **Outputs** line 69.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): A7.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/A7.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/A7.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/A7.manifest.tsv of each day folder: 305,280 rows, 16 names, 51 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721; 293,760 rows, 16 names, 49 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming A7: 145, 232, 511, 512, 513.

## 5. How it is computed (card part 3, lines 76 to 107)

- Part 3's headings: **Source.** line 78; **Processing.** line 80; **Open choices (OPEN: the recommended one first, applied).** line 99.
- In the code: 46 lines marked '# M:' (46 different names) in code/prod_A7_v1.py (grep).
- Lines of the card holding the word OPEN: 5, 7, 70, 93, 99, 151.

## 6. Edge cases (card part 4, lines 108 to 152; registers/EDGES_A7_V3.tsv 8319ad095128e757)

- 29 cases in EDGES_A7_V3.tsv: 9 shared input cases (N ids) and 20 own cases (E ids).
- Part 4's headings: **A7's own cases:** line 132.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 153 to 176)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 157 | "each case planted as real files (code/plant_E_v4.py), run through code/prod_A7_v1.py: day() at m, at() at a fire (code/prove_A7_v1.py) / every setting the case is about gives its exact answer, flags, " |
| T2 Two readings | 158 | "each case through the independent reading (code/oracle_A7_v1.py on oracle_A4_v1 and oracle_E2_v1), before building: code/edges_check_v14.py --card / it equals the hand answer; the checker's self-test " |
| T3 Real day | 159 | "17 Sep 2026: every setting of 3 coins (BTC, PEPE, HYPE) and the market, at every minute end / every value equals the independent reading on the same A4 and E2 rows with the mark read apart from the re" |
| T4 Stamps and empties | 160 | "every value of the real day / the 8 stamps filled through stamp_rows; empty never 0; known_at never after as_of" |
| T5 Same bytes | 161 | "day() of 17 Sep run twice / the same hash" |
| T6 Levels | 162 | "from T3 / the per-coin and market scale written into part 1 (not in this pass)" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 158, 167, 175 |
| code/oracle_A7_v1.py | 713fd2fd272b1b82 | 158 |
| code/plant_E_v4.py | aa303eb905327a17 | 157 |
| code/prod_A7_v1.py | d8d64e51341ddfbd | 157 |
| code/prove_A7_v1.py | 1e015c107d72abda | 157, 168 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 5057 | orch1_20260817/runner/Q_JUDGE/logs/5057_judge_A7_t1_breaks.log; orch1_20260817/runner/Q_JUDGE/logs/5057_judge_A7_t1_breaks.status | 168, 169 |
| 5059 | orch1_20260817/runner/Q_JUDGE/logs/5059_judge_A7_realday.status; orch1_20260817/runner/Q_JUDGE/logs/5059_judge_A7_realday.log | 170 |
| 5071 | orch1_20260817/runner/Q_JUDGE/logs/5071_judge_A7_t1_v3.log; orch1_20260817/runner/Q_JUDGE/logs/5071_judge_A7_t1_v3.status | 175 |

## 8. Interfaces: who reads A7, and how

| reader | what it reads | how | source |
|---|---|---|---|
| FIFTHS (prod_FIFTHS_v6.py) | A7's built part | handed in by the day build | V23 row FIFTHS, column needs: A7 |
| HEALTH (prod_HEALTH_v5.py) | A7's built part | handed in by the day build | V23 row HEALTH, column needs: A7 |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming A7: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading A7's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). A7's driver: work_DB2/drivers_v2/drive_l0b_A7_day_v2.py 0bf2d94f00798b28, arguments '{D} {J}', packs style driver_links, MEM 2,300 MB (V23 row A7).
- The editions of A7 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_A7_v1.py | d8d64e51341ddfbd | 2026-10-05T03:21:48Z | in force (V23) |
| code/prod_A7_v2.py | 5cbf1d301c7305e9 | 2026-10-06T10:11:53Z | newer, not named by V23 (not in force) |

- The days, from each day folder's parts/A7.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | A7.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_A7_v1.py | 305,280 | 51 | 928ff37a023eea63 | 26e8c42973fcc617 | NO_T5 | 2026-10-05T15:35:13Z | yes |
| 20260707 | 20260707_r3 | prod_A7_v1.py | 305,280 | 51 | 1c55abc41ebe705a | ed5eb5f90b1bf19e | NO_T5 | 2026-10-05T15:52:20Z | yes |
| 20260708 | 20260708_r3 | prod_A7_v1.py | 305,280 | 51 | 71f8caaca0f27d39 | 6aefd844520fb2f9 | NO_T5 | 2026-10-05T16:10:06Z | yes |
| 20260709 | 20260709_r3 | prod_A7_v1.py | 305,280 | 51 | 4fca2f746753affe | 932c0660ec42582a | NO_T5 | 2026-10-05T16:37:36Z | yes |
| 20260710 | 20260710_r3 | prod_A7_v1.py | 305,280 | 51 | c907b9340a2b1a10 | f287e770bb4c5339 | NO_T5 | 2026-10-05T16:47:25Z | yes |
| 20260711 | 20260711_r3 | prod_A7_v1.py | 305,280 | 51 | 36f29b6757736a2c | 83bd0831ae69b894 | NO_T5 | 2026-10-05T16:25:03Z | yes |
| 20260712 | 20260712_r3 | prod_A7_v1.py | 305,280 | 51 | d56b4c2c7a503a5a | 06e5b32c47a30418 | NO_T5 | 2026-10-05T16:02:06Z | yes |
| 20260713 | 20260713_r3 | prod_A7_v1.py | 305,280 | 51 | 4166d42510356068 | f3f047f6edd9c9f2 | NO_T5 | 2026-10-05T15:34:17Z | yes |
| 20260714 | 20260714_r3 | prod_A7_v1.py | 305,280 | 51 | f7c18561733204ee | 735ebb24fb7f1e11 | NO_T5 | 2026-10-05T15:18:20Z | yes |
| 20260715 | 20260715_r3 | prod_A7_v1.py | 305,280 | 51 | d0f7a6b597e0d9bf | bb15370ec8018037 | NO_T5 | 2026-10-05T15:05:44Z | yes |
| 20260716 | 20260716_r3 | prod_A7_v1.py | 305,280 | 51 | 3f507c8af113a212 | 12d9032c8ef718e5 | NO_T5 | 2026-10-05T14:47:22Z | yes |
| 20260717 | 20260717_r3 | prod_A7_v1.py | 305,280 | 51 | e7ef045d88814e09 | d810df1cac57d363 | NO_T5 | 2026-10-05T14:18:06Z | yes |
| 20260718 | 20260718_r3 | prod_A7_v1.py | 305,280 | 51 | b302d02d3ec767b1 | 866574a2dd8d1cd7 | NO_T5 | 2026-10-05T13:56:41Z | yes |
| 20260719 | 20260719_r3 | prod_A7_v1.py | 305,280 | 51 | 37b6467d62259a76 | 4c3d1d40d3d2c854 | NO_T5 | 2026-10-05T13:52:01Z | yes |
| 20260720 | 20260720_r3 | prod_A7_v1.py | 305,280 | 51 | 2ea3c82cdc183338 | fb3a4586bf47e00d | NO_T5 | 2026-10-05T07:12:21Z | yes |
| 20260721 | 20260721_r5 | prod_A7_v1.py | 305,280 | 51 | 0547314c1802d630 | 8a9a272f482a35d1 | NO_T5 | 2026-10-05T10:26:59Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_A7_v1.py | 293,760 | 49 | 7297b91e9454013c | a4fc13d9a643f627 | EQUAL | 2026-10-05T05:52:29Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. A7's baseline rows (what the push check will read)

The rows A7 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| A7 architecture V1 | registers/ARCH_A7_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | A7's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing A7 | the registers it names | - | - |
| A7 card V4 | registers/CARD_A7_V4.md | ba7d9fce8783b94f | 2026-10-05T04:18:04Z | T2 (edges_check_v14 --card) | card part 5 | A7's definition, five parts | before reading or changing A7 | - | - | - |
| A7 settings V1 | registers/SETTINGS_A7_V1.tsv | 6319ec3f0ba15644 | 2026-10-05T02:12:45Z | T1, T2 | card part 5 | the settings as data | read by code/prod_A7_v1.py | - | - | - |
| A7 edges V3 | registers/EDGES_A7_V3.tsv | 8319ad095128e757 | 2026-10-05T04:16:12Z | T2 | card part 5 | the 29 edge cases as data | T1 and T2 | - | - | - |
| A7 oracle_A7_v1.py | code/oracle_A7_v1.py | 713fd2fd272b1b82 | 2026-10-05T02:23:41Z | named in card part 5 | card part 5, lines 158 | oracle_A7_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test), T2: THE INDEPENDENT READING OF A7 oi_since_wave | the tests of card part 5 | - | - | - |
| A7 oracle_A7_v2.py | code/oracle_A7_v2.py | 34b3ede69045475e | 2026-10-05T03:31:53Z | - | - | oracle_A7_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test), T3. Edition 2 = edition 1 (oracle_A7_v1.py 713f | not named by the card in force or V23 | - | - | - |
| A7 prod_A7_v1.py | code/prod_A7_v1.py | d8d64e51341ddfbd | 2026-10-05T03:21:48Z | T1 to T5 (card part 5) | card part 5, lines 153 on | prod_A7_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF A7 oi_since_wave, written from i | the edition in force (L0B_EDITIONS_V23) | - | - | paths_v1, prod_A4_v1, prod_E2_v1, prod_stamper_v2 |
| A7 prod_A7_v2.py | code/prod_A7_v2.py | 5cbf1d301c7305e9 | 2026-10-06T10:11:53Z | - | - | prod_A7_v2.py (A1E for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_A7_v1.py d8d64e51341ddfbd) with O | not in force (newer than V23's edition) | - | - | - |
| A7 prove_A7_v1.py | code/prove_A7_v1.py | 1e015c107d72abda | 2026-10-05T03:23:57Z | named in card part 5 | card part 5, lines 157, 168 | prove_A7_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test) of A7 oi_since_wave, made from prove_A6_v3.py (pl | the tests of card part 5 | - | - | - |
| A7 prove_A7_v2.py | code/prove_A7_v2.py | 28121f368c7c022c | 2026-10-06T10:14:07Z | - | - | prove_A7_v2.py (A1E for the JUDGE, 6 Oct 2026). PAPER F258. = prove_A7_v1.py (1e015c107d72abda) with ONLY the names | not named by the card in force or V23 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v2/drive_l0b_A7_day_v2.py 0bf2d94f00798b28.
The shared pieces it runs on get their rows in the unit's SHARED table: code/paths_v1.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of A7 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 6 (2026-10-07T00:39:53Z, SEED): prod_A7_v3.py 2aab402dd1a90d58; driver ${DATA_DRIVE}/judge_scratch/work_A1E/build/drive_l0b_A7v3_day_r2.py d32dfb6944aadd3b; card CARD_A7_V6.md 998506e4bef9e144; status IN.

### 11a. Every installed row of A7, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 6 | 2026-10-07T00:39:53Z | SEED | prod_A7_v3.py | 2aab402dd1a90d58 | drive_l0b_A7v3_day_r2.py | d32dfb6944aadd3b | CARD_A7_V6.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V3: WORK work_DAYB/links -> work_DB2/links; V5: NEEDS widened (no pack built from the raw files when the shared one is there) |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_A7_v1.py | d8d64e51341ddfbd | never | prod_A7_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF A7 oi_since_wave, written from its card |
| prod_A7_v2.py | 5cbf1d301c7305e9 | never | prod_A7_v2.py (A1E for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_A7_v1.py d8d64e51341ddfbd) with ONLY its A1 |
| prod_A7_v3.py | 2aab402dd1a90d58 | 6 | prod_A7_v3.py (A1E for the JUDGE, 6 Oct 2026, board gE: an import-only edition; FOR ALL 21:41:50Z). PAPER F258. EDITION 3 = edition 2 |
| prod_A7_v4.py | 1db3248167177590 | never | prod_A7_v4.py (A1E for the JUDGE, 6 Oct 2026, board a1s; FOR A1E 22:20:39Z OPEN 3 B, OPEN 2 A). PAPER F258. EDITION 4 = edition 3 |

A new edition of A7 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
