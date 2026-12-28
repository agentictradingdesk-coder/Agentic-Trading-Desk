# A5 liq_vs_flow: the architecture document (edition 4)

Edition 4 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_A5_V3.md 207fc142836a8c02 with ONLY section 11 added (every edition of A5, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

Edition 3 (A1E, 6 Oct 2026 22:1xZ) = ARCH_A5_V2.md (98811c11cf34a842) with ONLY 3 rows added to section 0 naming the edition of the rebuild's seed (E1R's row, 84ebe850e59570b1), so that day_build's arch_check finds it in section 0 at the seed and the import-only edition at its install (both are the producer's, in that order).

Edition 2 (A1E for the JUDGE, 6 Oct 2026, board gE; FOR A1E ; FOR ALL 21:41:50Z) = ARCH_A5_V1.md (1fa8892ebf359904, ARC) with a new section 0 naming the import-only edition; everything after it is edition 1 of this document, unchanged: its card line numbers are those of registers/CARD_A5_V3.md, and the card in force, registers/CARD_A5_V5.md, holds those lines 4 lines lower for CARD_A5_V3.md lines 3 and after (its lines 3 to 6 are the edition lines of the import change and of the edition before it), with the tests of each edition appended at its end.

## 0. In force (the edition installed by day_build_v37 --install; registers/PRODUCER_EDITIONS.tsv row A5)

| piece | file | sha16 |
|---|---|---|
| card (edition 5, 248 lines) | registers/CARD_A5_V5.md | b30d9b29d34e677d |
| settings | registers/SETTINGS_A5_V2.tsv | a4d177d9b30eea10 |
| edge cases (47) | registers/EDGES_A5_V2.tsv | cb2c66a9b086b37f |
| producer | code/prod_A5_v3.py | 703f6b4de58e3994 |
| A1 | loaded through code/edition_loader_v1.py (A1 = EL.load('A1'), its newest passed edition) | 175ef84d1e97c41a |
| day driver | work_A1E/build/drive_l0b_A5v3_day.py | 55a90d700c2bfb27 |
| the driver's hash and T3 prover | code/prove_A5_v2.py | 0e7807f3e0531bbd |
| pass record | registers/CARD_A5_V5.md line 247: INSTALL PASS A5 prod_A5_v3.py 703f6b4de58e3994 IMPORT FAST PATH PASS jobs 8625 | job 8625 exit 0 |
| the rebuild's seed edition (E1R's READY row, work_E1R/E1_ROWS_V10.tsv; installed by --install-seed before this one) | code/prod_A5_v2.py | 84ebe850e59570b1 |
| its card | registers/CARD_A5_V4.md | 59a87bde6debb3c7 |
| its day driver | work_A1E/build/drive_l0b_A5v2_day.py | e12992135f518ae4 |

MEM 5,100 MB as in force (E1R register L0B_EDITIONS_E1_DRAFT_V7.tsv 66b7d66af0e83c34, row A5); job 8625 measured the whole fast path (6 day() runs of A4 and A5 in turn) at a peak of 3,499 MB, 4 cores.


ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.

## 0 (edition 1 of this document). In force then (registers/L0B_EDITIONS_V23.tsv 1ebab7f340067d30, row A5)

| piece | file | sha16 |
|---|---|---|
| card (edition 3, 223 lines) | registers/CARD_A5_V3.md | af889d560a93c3fb |
| settings | registers/SETTINGS_A5_V2.tsv | a4d177d9b30eea10 |
| edge cases (47) | registers/EDGES_A5_V2.tsv | cb2c66a9b086b37f |
| producer | code/prod_A5_v1.py | d2fef5ef3008d075 |
| the list of its names (12) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 62 to 73 | f0d591017d6df718 |
| day driver | work_DB2/drivers_v2/drive_l0b_A5_day_v2.py | a49eb1f522282fc9 |

Kind basic, needs -, status IN, MEM 2,200 MB, 23.8 s on 20 Jul (V23 row A5: kind, needs, status, mem_mb, seconds_20jul).

Edition history: card lines 3, 5.

## 1. What it is (card part 1, lines 9 to 59)

| question | card lines |
|---|---|
| What it is | 11 to 14 |
| What it is used for | 15 to 16 |
| How to read it | 17 to 24 |
| Who reads it today, and by what rule | 25 to 30 |
| The five decisions | 31 to 40 |
| The settings | 41 to 57 |
| The scale and the limits | 58 to 59 |

## 2. The metrics: 12 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 95 to 132). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_A5_V2.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/A5.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 62 | 45 | 15, 29, 39 | 75, 115, 117, 120 | N1 N2 N3 N4 N6 N7 N8 N9 N10 N12 N13 E1 E2 E3 E4 E5 E6 E7 E8 E9 E10 E11 E12 E13 E14 E16 E20 E21 E22 E23 E24 E25 E26 E27 E28 E29 E30 E31 E33 E47 (40) | 60 s / 60 s | YES | m9_long_liq_share, coin.m9_long_liq_share | yes |
| S02 | 63 | 46 | 15, 29, 39 | 75, 115, 117, 120 | N2 N7 N8 N9 N13 E1 E4 E6 E8 E9 E11 E13 E18 E21 E23 E32 (16) | 60 s / 60 s | YES | m9_short_liq_share, coin.m9_short_liq_share | yes |
| S03 | 64 | 47 | 15, 20, 29, 39 | 75, 116, 120 | N1 N2 N3 N4 N5 N6 N7 N8 N9 N10 N11 N12 N13 E1 E2 E5 E7 E9 E10 E11 E12 E13 E14 E15 E16 E17 E20 E21 E22 E23 E24 E25 E26 E27 E28 E29 E30 E31 E33 E47 (40) | 60 s / 60 s | YES | m9_mkt_long_liq_share | yes |
| S04 | 65 | 48 | 15, 20, 29, 39 | 75, 116, 120 | N2 N5 N7 N11 N13 E1 E8 E11 E32 (9) | 60 s / 60 s | YES | m9_mkt_short_liq_share | yes |
| S05 | 66 | 49 | 15, 20, 29, 39 | 75, 89, 117, 120, 121 | N1 N3 N4 N5 N6 N7 N8 N10 N11 N13 E1 E5 E9 E10 E11 E13 E14 E15 E16 E17 E20 E22 E23 E28 E30 E31 E47 (27) | 60 s / 60 s | YES | m9_mkt_long_liq_share_median | yes |
| S05.coverage | 67 | 49 | 15, 20, 29, 39 | 75, 89, 117, 120, 121 | N1 N4 N7 N8 N10 N11 E5 E10 E11 E13 E14 E15 E16 E20 E23 E28 E30 (17) | 60 s / 60 s | NO | - | yes |
| S06 | 68 | 50 | 15, 20, 29, 39 | 75, 89, 117, 120, 121 | N5 N7 N11 N13 E1 E8 E11 E17 E32 (9) | 60 s / 60 s | YES | m9_mkt_short_liq_share_median | yes |
| S06.coverage | 69 | 50 | 15, 20, 29, 39 | 75, 89, 117, 120, 121 | N7 N11 E11 E17 E32 (5) | 60 s / 60 s | NO | - | yes |
| S07 | 70 | 51 | 15, 29, 36, 39 | 75, 118, 120 | N1 N3 N4 N5 N6 N7 N9 N13 E1 E9 E11 E18 E19 E21 E22 E25 E28 E29 E30 E31 (20) | 60 s / 60 s | YES | m10_short_over_long | yes |
| S08 | 71 | 52 | 15, 19, 29, 36, 39 | 66, 75, 108, 115, 116, 118, 120 | N1 N2 N4 N6 N7 N10 N13 E1 E4 E6 E9 E11 E18 E19 E21 E23 E25 E29 (18) | 60 s / 60 s | YES | m10_coin_short_over_long, coin.m10_coin_short_over_long | yes |
| S09 | 72 | 53 | 15, 19, 21, 29, 36, 39, 56 | 66, 75, 108, 115, 118, 119, 120, 130 | N3 N4 N5 N7 N9 N13 E1 E9 E18 E19 E22 (11) | 60 s / 60 s | YES | m10_two_sided_share | yes |
| S10 | 73 | 54 | 15, 21, 29, 36, 39, 56 | 75, 119, 120 | N1 N7 N13 E1 E4 E6 E9 E18 E19 (9) | 60 s / 60 s | YES | m10_coin_two_sided_share, coin.m10_coin_two_sided_share | yes |

Notes, each with its source:
- 12 of the 12 register names are built on 21 Jul.
- Fifths NO (register column fifths): 2 names: S05.coverage, S06.coverage.
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 60 to 94)

- Part 2's headings: **Inputs** line 62; **Outputs** line 74.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_A5_v1.py): prod_A1_v1 (NOT the edition in force: prod_A1_v2.py); prod_stamper_v2.
- Its driver work_DB2/drivers_v2/drive_l0b_A5_day_v2.py (sha16 on disk a49eb1f522282fc9) names: prod_A5_v1 (the edition in force).
- Its driver's NEEDS lines: "# DB2 (5 Oct 2026, 14:2xZ): ${DATA_DRIVE}/judge_scratch/work_DB2/drivers_v1/drive_l0b_A5_day_v2.py e2f8e586ea784a70 with NEEDS widened to registers/L0B_READER_MAP_V1.tsv (the days the producer reads; 17 Jul job 6641: this driver's reader built 50 liquidations_v6 packs of a day from the raw files," / "NEEDS = {'reader_v6': [-2, -1, 0], 'trades_v1': [-1, 0]}" / "for rdir, offs in sorted(NEEDS.items()):".
- Code of code/ it imports: paths_v1.py e76599a8904cc60c, prod_A1_v1.py a3a48073381fae4a, prod_reader_trades_v1.py 926b7ff5dfa16411, prod_stamper_v2.py 3dbca3dc161f813a.
- Settings files its code names: SETTINGS_A5_V2.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/A5.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 7030 | - |
| driver | drive_l0b_A5_day_v2.py | a49eb1f522282fc9 |
| driver | day_build_v30.py | 8ffa5df3558da5a6 |
| edition | prod_A5_v1.py | d2fef5ef3008d075 |
| settings | SETTINGS_A5_V2.tsv | a4d177d9b30eea10 |
| marker | liquidations_v6_20260719 | ab1b3c97ffb1e426 |
| marker | liquidations_v6_20260720 | fb6bab549056ee7e |
| marker | liquidations_v6_20260721 | 55feee6a80f492da |
| marker | trades_v1_20260720 | 6756a55419bd73cc |
| marker | trades_v1_20260721 | 582e6d2232dab31f |
| links | packs_7030_A5_20260721 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 60 to 94)

- Part 2's output lines: **Outputs** line 74.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): A5.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/A5.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/A5.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/A5.manifest.tsv of each day folder: 299,520 rows, 12 names, 51 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721; 288,000 rows, 12 names, 49 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming A5: 143, 230, 364, 474, 506, 507, 508, 683, 696.

## 5. How it is computed (card part 3, lines 95 to 132)

- Part 3's headings: **Source.** line 97; **Processing.** line 107; **Open choices** line 126.
- In the code: 47 lines marked '# M:' (47 different names) in code/prod_A5_v1.py (grep).
- Lines of the card holding the word OPEN: 112, 113, 114, 116, 118.

## 6. Edge cases (card part 4, lines 133 to 193; registers/EDGES_A5_V2.tsv cb2c66a9b086b37f)

- 47 cases in EDGES_A5_V2.tsv: 13 shared input cases (N ids) and 34 own cases (E ids).
- Part 4's headings: **Shared: the inputs of a producer built on A1.** line 137; **A5's own: the boundaries of rules 2 to 17.** line 155.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 194 to 223)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 198 | "each case planted as files (plant_A5_v1.py: A1's planter with the trade and tradefile items) and run through prod_A5_v1.py: day() at m, at() at a fire / every setting the case is about gives its exact" |
| T2 Two readings | 199 | "each case through the independent reading oracle_A5_v1.py (edges_check_v10.py --card), before building / it equals the hand answer" |
| T3 Real day | 200 | "17 Sep: every setting, coin and market, at every minute end / every value equals a recompute written apart (levels_A5_v2.py's readings of A1 and the taker, series_v2.py), every difference explained to" |
| T4 Stamps and empties | 201 | "every value of T3 through stamp_rows() / the 8 stamps filled; empty never 0; known_at never after as_of" |
| T5 Same bytes | 202 | "day() run twice / the same hash" |
| T6 Levels | 203 | "from T3 / the per-coin and market scale written into part 1 (a later edition)" |
| T2 | 211 | "edges_check_v10.py --card CARD_A5_V1.md --selftest: SELFTEST ALL EXPECTATIONS HOLD (8 planted faults caught); EDGES A5: 46 cases, 10 settings: PASS (0.9 s)" |
| T1 | 212 | "prove_A5_v1.py --root plants_A5_c1 --workers 3: 46 cases planted (15.3 s) and run through prod_A5_v1.py: PASS (43.4 s)" |
| Breaks | 213 | "received by e: 19 failures in 10 cases; rounding (down for half up): 11 in 8; the units of two files: 3 (N8); the repeated trade counted: 3 (E13); the upper median: 3 (E5, E16, E32); O2 removed: the p" |
| T3 | 214 | "17 Sep, 285,120 values against levels_A5_v2.py (series_v2.py: A1 through levels_liq_v8.py, the taker through the reader): 213,176 equal to 6 significant digits, 71,944 explained, 0 unexplained" |
| T3 cause 1 | 215 | "A1's whole dollars, 7,375 values (S01 1,970; S02 2,788; S03 695; S04 789; S05 1; S06 4; S07 404; S08 171; S09 380; S10 173): A5 divides A1's whole dollars, the levels code the unrounded sums (largest " |
| T3 cause 2 | 216 | "O4 A, 64,569 values (S08 64,342; S07 227): no liquidation on either side: A5 NO_LONG_LIQ, the levels code NO_LIQ" |
| T3 denominators | 217 | "the taker dollars of BTC, ETH and ATOM, both sides, equal the levels code's on all 1,440 minutes (largest relative difference 0)" |
| T4 | 218 | "288,000 values stamped with the 8 stamps, 0 faults; 132,417 empty (NO_LONG_LIQ 67,796; NO_LIQ 64,580; NO_TAKER_BUY 21; NO_TAKER_SELL 20), none written as 0; the stamper refused both planted faults" |
| T5 | 219 | "day() twice: the same digest 030c683366e625c3, the same manifest (297 files)" |
| T6 | 222 | "not run yet" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v10.py | d6b578d2a0a39f88 | 199, 211 |
| code/levels_A5_v2.py | 252a1dc863a9cc6e | 200, 214 |
| code/levels_liq_v8.py | 0bb1a26772b27fab | 214 |
| code/oracle_A5_v1.py | fcdf9711ea2e7d6b | 199 |
| code/plant_A5_v1.py | 82ce295dce4cf75a | 198 |
| code/prod_A5_v1.py | d2fef5ef3008d075 | 198, 212 |
| code/prove_A5_v1.py | 5293ad325cb82541 | 212 |
| code/series_v2.py | 02846dcd4977bdb4 | 200, 214 |

No runner job is named in part 5: the receipt of each result is the card's own part 5 (written by the lane that ran the tests).

## 8. Interfaces: who reads A5, and how

| reader | what it reads | how | source |
|---|---|---|---|
| FIFTHS (prod_FIFTHS_v6.py) | A5's built part | handed in by the day build | V23 row FIFTHS, column needs: A5 |
| HEALTH (prod_HEALTH_v5.py) | A5's built part | handed in by the day build | V23 row HEALTH, column needs: A5 |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming A5: 86.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading A5's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). A5's driver: work_DB2/drivers_v2/drive_l0b_A5_day_v2.py a49eb1f522282fc9, arguments '{D} {J}', packs style driver_links, MEM 2,200 MB (V23 row A5).
- The editions of A5 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_A5_v1.py | d2fef5ef3008d075 | 2026-10-04T19:52:51Z | in force (V23) |
| code/prod_A5_v2.py | 84ebe850e59570b1 | 2026-10-06T10:11:42Z | newer, not named by V23 (not in force) |

- The days, from each day folder's parts/A5.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | A5.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_A5_v1.py | 299,520 | 51 | ac461fd9d195d63a | 13ad00b0641ad6e0 | NO_T5 | 2026-10-05T23:12:36Z | yes |
| 20260707 | 20260707_r3 | prod_A5_v1.py | 299,520 | 51 | ebc84fb27f87622a | e637a36ceb8b1caa | NO_T5 | 2026-10-05T23:12:37Z | yes |
| 20260708 | 20260708_r3 | prod_A5_v1.py | 299,520 | 51 | 376c8dfe38010308 | abd4cfd1a84824b8 | NO_T5 | 2026-10-05T23:12:38Z | yes |
| 20260709 | 20260709_r3 | prod_A5_v1.py | 299,520 | 51 | 21797713c5998f73 | 6c647cdb069d3ba0 | NO_T5 | 2026-10-05T23:12:37Z | yes |
| 20260710 | 20260710_r3 | prod_A5_v1.py | 299,520 | 51 | b976b4b341d83001 | 49ca6659d1141c94 | NO_T5 | 2026-10-05T23:12:37Z | yes |
| 20260711 | 20260711_r3 | prod_A5_v1.py | 299,520 | 51 | 533a7d3b3f701e4c | d8b2b39239724a3b | NO_T5 | 2026-10-05T23:12:37Z | yes |
| 20260712 | 20260712_r3 | prod_A5_v1.py | 299,520 | 51 | be3a6dfe4b4e7c0b | 46755a2740d4db75 | NO_T5 | 2026-10-05T23:12:36Z | yes |
| 20260713 | 20260713_r3 | prod_A5_v1.py | 299,520 | 51 | a323eb3e45d8199a | 2ddf9abe70b2b8fb | NO_T5 | 2026-10-05T23:12:37Z | yes |
| 20260714 | 20260714_r3 | prod_A5_v1.py | 299,520 | 51 | 609102bef35dd29c | b43a7ed91e879fbb | NO_T5 | 2026-10-05T23:12:37Z | yes |
| 20260715 | 20260715_r3 | prod_A5_v1.py | 299,520 | 51 | 30a42153364daeee | eca6227d35dc0053 | NO_T5 | 2026-10-05T23:12:37Z | yes |
| 20260716 | 20260716_r3 | prod_A5_v1.py | 299,520 | 51 | 9c07ff702ca69553 | 2c617f71dd53d4e5 | NO_T5 | 2026-10-05T23:12:38Z | yes |
| 20260717 | 20260717_r3 | prod_A5_v1.py | 299,520 | 51 | 885a3914cb26666b | 4d37ae93af3e4dae | NO_T5 | 2026-10-05T23:12:39Z | yes |
| 20260718 | 20260718_r3 | prod_A5_v1.py | 299,520 | 51 | 7bdb785e506646ab | d3289917e81643d6 | NO_T5 | 2026-10-05T23:13:41Z | yes |
| 20260719 | 20260719_r3 | prod_A5_v1.py | 299,520 | 51 | d086e40aa25d6212 | 5f866dde14214dfe | NO_T5 | 2026-10-05T23:13:40Z | yes |
| 20260720 | 20260720_r3 | prod_A5_v1.py | 299,520 | 51 | 6aa37fe6c7aa7d29 | b646f8941b315650 | NO_T5 | 2026-10-06T00:14:03Z | yes |
| 20260721 | 20260721_r5 | prod_A5_v1.py | 299,520 | 51 | 2df4efb896a060b1 | 548e3945d1daa69d | NO_T5 | 2026-10-06T00:27:27Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_A5_v1.py | 288,000 | 49 | 177451cd3bff8630 | 030c683366e625c3 | EQUAL | 2026-10-05T05:51:11Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. A5's baseline rows (what the push check will read)

The rows A5 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| A5 architecture V1 | registers/ARCH_A5_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | A5's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing A5 | the registers it names | - | - |
| A5 card V3 | registers/CARD_A5_V3.md | af889d560a93c3fb | 2026-10-04T21:39:07Z | T2 (edges_check_v14 --card) | card part 5 | A5's definition, five parts | before reading or changing A5 | - | - | - |
| A5 settings V2 | registers/SETTINGS_A5_V2.tsv | a4d177d9b30eea10 | 2026-10-04T19:28:13Z | T1, T2 | card part 5 | the settings as data | read by code/prod_A5_v1.py | - | - | - |
| A5 edges V2 | registers/EDGES_A5_V2.tsv | cb2c66a9b086b37f | 2026-10-04T21:36:03Z | T2 | card part 5 | the 47 edge cases as data | T1 and T2 | - | - | - |
| A5 levels_A5_v1.py | code/levels_A5_v1.py | 674bac6a68735a69 | 2026-10-04T17:00:44Z | - | - | levels_TEMPLATE_v2.py (the JUDGE, 4 Oct 2026). PAPER F258. EDITION 2 = edition 1 + series_v2 (the market's empty reason  | not named by the card in force or V23 | - | - | - |
| A5 levels_A5_v2.py | code/levels_A5_v2.py | 252a1dc863a9cc6e | 2026-10-04T17:07:33Z | named in card part 5 | card part 5, lines 200, 214 | levels_TEMPLATE_v2.py (the JUDGE, 4 Oct 2026). PAPER F258. EDITION 2 = edition 1 + series_v2 (the market's empty reason  | the tests of card part 5 | - | - | - |
| A5 oracle_A5_v1.py | code/oracle_A5_v1.py | fcdf9711ea2e7d6b | 2026-10-04T19:36:57Z | named in card part 5 | card part 5, lines 199 | oracle_A5_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 3 (test): THE INDEPENDENT READING OF A5 liq_vs_flow (CARD | the tests of card part 5 | - | - | - |
| A5 plant_A5_v1.py | code/plant_A5_v1.py | 82ce295dce4cf75a | 2026-10-04T19:52:51Z | named in card part 5 | card part 5, lines 198 | plant_A5_v1.py (the JUDGE lane, 4 Oct 2026, steps 1 to 3 of A5). PAPER F258. Edition 1 = plant_A1_v1.py (the planter of  | the tests of card part 5 | - | - | - |
| A5 prod_A5_v1.py | code/prod_A5_v1.py | d2fef5ef3008d075 | 2026-10-04T19:52:51Z | T1 to T5 (card part 5) | card part 5, lines 194 on | prod_A5_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF A5 liq_vs_flow, written from its | the edition in force (L0B_EDITIONS_V23) | - | - | paths_v1, prod_A1_v1, prod_reader_trades_v1, prod_stamper_v2 |
| A5 prod_A5_v2.py | code/prod_A5_v2.py | 84ebe850e59570b1 | 2026-10-06T10:11:42Z | - | - | prod_A5_v2.py (A1E for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_A5_v1.py d2fef5ef3008d075) with O | not in force (newer than V23's edition) | - | - | - |
| A5 prove_A5_v1.py | code/prove_A5_v1.py | 5293ad325cb82541 | 2026-10-04T19:52:51Z | named in card part 5 | card part 5, lines 212 | prove_A5_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 3 (test) of A5 liq_vs_flow, after prove_A1_v2.py (its T1,  | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v2/drive_l0b_A5_day_v2.py a49eb1f522282fc9.
The shared pieces it runs on get their rows in the unit's SHARED table: code/paths_v1.py, code/prod_reader_trades_v1.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of A5 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 4 (2026-10-07T00:39:53Z, SEED): prod_A5_v3.py 703f6b4de58e3994; driver ${DATA_DRIVE}/judge_scratch/work_A1E/build/drive_l0b_A5v3_day.py 55a90d700c2bfb27; card CARD_A5_V5.md b30d9b29d34e677d; status IN.

### 11a. Every installed row of A5, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 4 | 2026-10-07T00:39:53Z | SEED | prod_A5_v3.py | 703f6b4de58e3994 | drive_l0b_A5v3_day.py | 55a90d700c2bfb27 | CARD_A5_V5.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V3: WORK work_DAYB/links -> work_DB2/links; V5: NEEDS widened (no pack built from the raw files when the shared one is there) |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_A5_v1.py | d2fef5ef3008d075 | never | prod_A5_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF A5 liq_vs_flow, written from its card |
| prod_A5_v2.py | 84ebe850e59570b1 | never | prod_A5_v2.py (A1E for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_A5_v1.py d2fef5ef3008d075) with ONLY its A1 |
| prod_A5_v3.py | 703f6b4de58e3994 | 4 | prod_A5_v3.py (A1E for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 3 = edition 2 (prod_A5_v2.py 84ebe850e59570b1) with ONLY its import of A1 |
| prod_A5_v4.py | 2a579907a07815e6 | never | prod_A5_v4.py (A1E for the JUDGE, 6 Oct 2026, board a1s; FOR A1E 22:20:39Z OPEN 3 B, 21:52:59Z OPEN 1 A). PAPER F258. EDITION 4 = edition 3 |

A new edition of A5 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
