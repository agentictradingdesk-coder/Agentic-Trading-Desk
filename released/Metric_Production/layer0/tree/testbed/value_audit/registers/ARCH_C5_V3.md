# C5 market_breadth: the architecture document (edition 3)

Edition 3 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_C5_V2.md 2eb45a8420d29f23 with ONLY section 11 added (every edition of C5, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.


**Edition 2 of this document (ARC, 6 Oct 2026, board im and ad).** It names the import-only edition code/prod_C5_v3.py c497998be4c2218d in section 0 (edition 1 of this document, registers/ARCH_C5_V1.md 2995986d4a9d06e1, named code/prod_C5_v2.py f6016a35952b55bd). That edition changes only how C5 loads other producers: through code/edition_loader_v1.py, the newest passed edition of each; every rule, value and name is the earlier edition's, proven byte-equal on 20 and 21 Jul (job 8640). Sections 1 to 10 below are edition 1's text unchanged; their card line numbers point to the card edition 1 named (the new card adds its edition paragraph after the title, so its lines are shifted; a gap, written). As implemented on 6 Oct 2026.

## 0. In force once installed: the import-only edition (board im, THE FAST PATH; job 8640 PASS)

| piece | file | sha16 |
|---|---|---|
| card (edition 7, 212 lines) | registers/CARD_C5_V7.md | d52b0a565124d667 |
| settings | registers/SETTINGS_C5_V3.tsv | 7df86c88da2040dc |
| edge cases | registers/EDGES_C5_V4.tsv | e25418e9a845e391 |
| producer | code/prod_C5_v3.py | c497998be4c2218d |
| the one loader | code/edition_loader_v1.py | 175ef84d1e97c41a |
| the list of its names (52) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 353 to 404 | f0d591017d6df718 |
| day driver | work_ARC/im_ed/drivers/drive_l0b_C5_v3_day.py | d8be22fcc0627f7b |

Its pass: the card's line 'INSTALL PASS C5 prod_C5_v3.py c497998be4c2218d IMPORT FAST PATH PASS jobs 8640' (work_ARC/imf/R8640.tsv).

## 1. What it is (card part 1, lines 5 to 65)

| question | card lines |
|---|---|
| What it is | 7 to 8 |
| What it is used for | 9 to 10 |
| How to read it | 11 to 19 |
| Who reads it today, and by what rule | 20 to 34 |
| The five decisions | 35 to 44 |
| The settings | 45 to 59 |
| Not built here (O1): | 60 to 61 |
| The scale (measured from raw) | 62 to 63 |
| Limits (measured) | 64 to 65 |

## 2. The metrics: 52 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 89 to 125). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_C5_V4.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/C5.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 353 | 49 | 9, 13, 24, 41 | 97 | N1a N1b N1c N1e N1d N2 N4 N5 N7 N8 E1 E2 E3 E4 E5 E14 E15 E16 E20 (19) | 60 s / 60 s | YES | breadth_5m | yes |
| S01.coverage | 354 | 49 | 9, 13, 24, 41 | 83, 95, 97, 111 | N1a N7 E2 (3) | 60 s / 60 s | NO | - | yes |
| S01.quotes_off | 355 | 49 | 9, 13, 24, 41 | 68, 83, 97, 111 | none (0) | 60 s / 60 s | YES | - | yes |
| S01.strict_off | 356 | 49 | 9, 13, 24, 41 | 83, 97, 111 | N1a N1d N7 (3) | 60 s / 60 s | YES | - | yes |
| S02 | 357 | 50 | 9, 15, 25, 26, 43 | 98 | N2 E1 E2 E11 (4) | 60 s / 60 s | YES | disp_15m | yes |
| S02.coverage | 358 | 50 | 9, 15, 25, 26, 43 | 83, 95, 98, 111 | none (0) | 60 s / 60 s | NO | - | yes |
| S02.quotes_off | 359 | 50 | 9, 15, 25, 26, 43 | 68, 83, 98, 111 | none (0) | 60 s / 60 s | YES | - | yes |
| S02.strict_off | 360 | 50 | 9, 15, 25, 26, 43 | 83, 98, 111 | none (0) | 60 s / 60 s | YES | - | yes |
| S03 | 361 | 51 | 9, 15, 27, 43 | 99, 110 | N1c N2 N6 E1 E2 E11 (6) | 60 s / 60 s | YES | disp_24h | yes |
| S03.coverage | 362 | 51 | 9, 15, 27, 43 | 83, 95, 99, 110, 111 | N6 (1) | 60 s / 60 s | NO | - | yes |
| S03.quotes_off | 363 | 51 | 9, 15, 27, 43 | 68, 83, 99, 110, 111 | none (0) | 60 s / 60 s | YES | - | yes |
| S03.strict_off | 364 | 51 | 9, 15, 27, 43 | 83, 99, 110, 111 | none (0) | 60 s / 60 s | YES | - | yes |
| S04 | 365 | 52 | 9, 12, 33 | 95, 100, 103, 116 | N1e N2 N4 E1 E2 E3 E10 E17 E18 E19 (10) | 60 s / 60 s | YES | one_sided_15m (up_share_15m) | yes |
| S04.coverage | 366 | 52 | 9, 12, 33 | 83, 95, 100, 103, 111, 116 | none (0) | 60 s / 60 s | NO | - | yes |
| S04.quotes_off | 367 | 52 | 9, 12, 33 | 68, 83, 95, 100, 103, 111, 116 | none (0) | 60 s / 60 s | YES | - | yes |
| S04.strict_off | 368 | 52 | 9, 12, 33 | 83, 95, 100, 103, 111, 116 | none (0) | 60 s / 60 s | YES | - | yes |
| S05 | 369 | 53 | 9, 12, 28, 29, 43 | 101, 110 | N2 N3 N6 E1 E2 (5) | 60 s / 60 s | YES | part_up_1h | yes |
| S05.coverage | 370 | 53 | 9, 12, 28, 29, 43 | 83, 95, 101, 110, 111 | N6 (1) | 60 s / 60 s | NO | - | yes |
| S05.quotes_off | 371 | 53 | 9, 12, 28, 29, 43 | 68, 83, 101, 110, 111 | none (0) | 60 s / 60 s | YES | - | yes |
| S05.strict_off | 372 | 53 | 9, 12, 28, 29, 43 | 83, 101, 110, 111 | none (0) | 60 s / 60 s | YES | - | yes |
| S06 | 373 | 54 | 9, 28, 43 | 101, 110 | N2 N3 E1 E2 (4) | 60 s / 60 s | YES | part_dn_1h | yes |
| S06.coverage | 374 | 54 | 9, 28, 43 | 83, 95, 101, 110, 111 | none (0) | 60 s / 60 s | NO | - | yes |
| S06.quotes_off | 375 | 54 | 9, 28, 43 | 68, 83, 101, 110, 111 | none (0) | 60 s / 60 s | YES | - | yes |
| S06.strict_off | 376 | 54 | 9, 28, 43 | 83, 101, 110, 111 | none (0) | 60 s / 60 s | YES | - | yes |
| S07 | 377 | 55 | 9, 16, 30, 43 | 68, 87, 94, 95, 102, 111 | N2 N4 N6 E1 E2 E6 E7 E8 E9 E16 (10) | 60 s / 60 s | YES | rotation | yes |
| S07.coverage | 378 | 55 | 9, 16, 30, 43 | 68, 83, 87, 94, 95, 102, 111 | E6 (1) | 60 s / 60 s | NO | - | yes |
| S07.quotes_off | 379 | 55 | 9, 16, 30, 43 | 68, 83, 87, 94, 95, 102, 111 | none (0) | 60 s / 60 s | YES | - | yes |
| S07.strict_off | 380 | 55 | 9, 16, 30, 43 | 68, 83, 87, 94, 95, 102, 111 | none (0) | 60 s / 60 s | YES | - | yes |
| S08 | 381 | 56 | 9, 33 | 68, 94, 95, 103, 116 | N2 N4 E1 E2 E6 E10 (6) | 60 s / 60 s | YES | d_up_share_30m | yes |
| S08.coverage | 382 | 56 | 9, 33 | 68, 83, 94, 95, 103, 111, 116 | none (0) | 60 s / 60 s | NO | - | yes |
| S08.quotes_off | 383 | 56 | 9, 33 | 68, 83, 94, 95, 103, 111, 116 | none (0) | 60 s / 60 s | YES | - | yes |
| S08.strict_off | 384 | 56 | 9, 33 | 68, 83, 94, 95, 103, 111, 116 | none (0) | 60 s / 60 s | YES | - | yes |
| S09 | 385 | 57 | 9, 14, 31, 40, 41 | 104, 110 | N1a N1b N1c N2 N4 N5 N7 N8 E1 E2 E3 E4 E5 E14 E15 E16 E17 E19 E20 (19) | 60 s / 60 s | YES | tide_60s; CUBE.tide (its twin, O6) | yes |
| S09.coverage | 386 | 57 | 9, 14, 31, 40, 41 | 83, 95, 104, 110, 111 | none (0) | 60 s / 60 s | NO | - | yes |
| S09.quotes_off | 387 | 57 | 9, 14, 31, 40, 41 | 68, 83, 104, 110, 111 | E14 (1) | 60 s / 60 s | YES | - | yes |
| S09.strict_off | 388 | 57 | 9, 14, 31, 40, 41 | 83, 104, 110, 111 | none (0) | 60 s / 60 s | YES | - | yes |
| S10 | 389 | 58 | 9, 14, 33, 40 | 68, 94, 95, 104, 121 | N1e N2 N5 E1 E2 E14 E17 E18 E19 E20 E21 (11) | 60 s / 60 s | YES | EF.ef_tide_fix (O7, ruled: E:30's tide on the 15-minute moves, BTC out) | yes |
| S10.coverage | 390 | 58 | 9, 14, 33, 40 | 68, 83, 94, 95, 104, 111, 121 | E17 (1) | 60 s / 60 s | NO | - | yes |
| S10.quotes_off | 391 | 58 | 9, 14, 33, 40 | 68, 83, 94, 95, 104, 111, 121 | E14 (1) | 60 s / 60 s | YES | - | yes |
| S10.strict_off | 392 | 58 | 9, 14, 33, 40 | 68, 83, 94, 95, 104, 111, 121 | none (0) | 60 s / 60 s | YES | - | yes |
| S11 | 393 | none | 9 | 68, 94, 105, 121 | N2 E1 E2 (3) | DROPPED (not built) / NOT IN THE 20 JUL ROWS | NO | - | no |
| S11.coverage | 394 | none | 9 | 68, 83, 94, 95, 105, 111, 121 | none (0) | DROPPED (not built) / NOT IN THE 20 JUL ROWS | NO | - | no |
| S11.quotes_off | 395 | none | 9 | 68, 83, 94, 105, 111, 121 | none (0) | DROPPED (not built) / NOT IN THE 20 JUL ROWS | NO | - | no |
| S11.strict_off | 396 | none | 9 | 68, 83, 94, 105, 111, 121 | none (0) | DROPPED (not built) / NOT IN THE 20 JUL ROWS | NO | - | no |
| S12 | 397 | none | 9 | 68, 94, 104, 105, 121 | N2 E1 E2 (3) | DROPPED (not built) / NOT IN THE 20 JUL ROWS | NO | - | no |
| S12.coverage | 398 | none | 9 | 68, 83, 94, 95, 104, 105, 111, 121 | none (0) | DROPPED (not built) / NOT IN THE 20 JUL ROWS | NO | - | no |
| S12.quotes_off | 399 | none | 9 | 68, 83, 94, 104, 105, 111, 121 | none (0) | DROPPED (not built) / NOT IN THE 20 JUL ROWS | NO | - | no |
| S12.strict_off | 400 | none | 9 | 68, 83, 94, 104, 105, 111, 121 | none (0) | DROPPED (not built) / NOT IN THE 20 JUL ROWS | NO | - | no |
| S13 | 401 | none | 9 | 68, 87, 94, 106, 122 | N2 E1 E2 (3) | DROPPED (not built) / NOT IN THE 20 JUL ROWS | NO | - | no |
| S13.coverage | 402 | none | 9 | 68, 83, 87, 94, 95, 106, 111, 122 | none (0) | DROPPED (not built) / NOT IN THE 20 JUL ROWS | NO | - | no |
| S13.quotes_off | 403 | none | 9 | 68, 83, 87, 94, 106, 111, 122 | none (0) | DROPPED (not built) / NOT IN THE 20 JUL ROWS | NO | - | no |
| S13.strict_off | 404 | none | 9 | 68, 83, 87, 94, 106, 111, 122 | none (0) | DROPPED (not built) / NOT IN THE 20 JUL ROWS | NO | - | no |

Notes, each with its source:
- 40 of the 52 register names are built on 21 Jul; not built: S11, S11.coverage, S11.quotes_off, S11.strict_off, S12, S12.coverage, S12.quotes_off, S12.strict_off, S13, S13.coverage, S13.quotes_off, S13.strict_off.
- 12 names have a ruled clock other than the clock built today: S11, S11.coverage, S11.quotes_off, S11.strict_off, S12, S12.coverage, S12.quotes_off, S12.strict_off, S13, S13.coverage, S13.quotes_off, S13.strict_off (the register's column clock_why, on each name's row, says why).
- Fifths NO (register column fifths): 22 names: S01.coverage, S02.coverage, S03.coverage, S04.coverage, S05.coverage, S06.coverage, S07.coverage, S08.coverage, S09.coverage, S10.coverage, S11, S11.coverage and 10 more (the table).
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): section 7 "Built today on a JUDGE reading where the record has no words (values exist; the owner confirms or changes)": #65 "C5 EF.ef_tide_fix" kept (card line 3, 58, 121, setting S10); #66 "C5 EF.ef_tide_multi" dropped (card line 3, 121); #67 "C5 EF.ef_tide_multi_fix" dropped (card line 3, 121); #68 "C5 EF.ef_basket_sync" dropped (card line 3, 122).

## 3. Inputs (card part 2, lines 66 to 88)

- Part 2's headings: **Inputs** line 68; **Outputs** line 70.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_C5_v2.py): prod_C1_v1 (NOT the edition in force: prod_C1_v3.py); prod_C1_v2 (NOT the edition in force: prod_C1_v3.py); prod_C5_v1 (NOT the edition in force: prod_C5_v2.py); prod_stamper_v2.
- Its driver work_DB2/drivers_v1/drive_l0b_C5_v2_day.py (sha16 on disk 26acd230cf1d18b3) names: prod_C1_v1 (NOT the edition in force: prod_C1_v3.py); prod_C1_v2 (NOT the edition in force: prod_C1_v3.py); prod_C5_v1 (NOT the edition in force: prod_C5_v2.py); prod_C5_v2 (the edition in force).
- Code of code/ it imports: paths_v1.py e76599a8904cc60c, prod_C1_v2.py 886a2386d3473095, prod_stamper_v2.py 3dbca3dc161f813a.
- Settings files its code names: SETTINGS_C5_V3.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/C5.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 6881 | - |
| driver | drive_l0b_C5_v2_day.py | 26acd230cf1d18b3 |
| driver | day_build_v25.py | be9535529946ec83 |
| edition | prod_C5_v2.py | f6016a35952b55bd |
| settings | SETTINGS_C5_V3.tsv | 7df86c88da2040dc |
| marker | book_ticker_v2_20260719 | b1a76e4c47efc0bc |
| marker | book_ticker_v2_20260720 | a528b4c18de6212e |
| marker | book_ticker_v2_20260721 | 09b2a6c4ca82d979 |
| marker | quotes_v2_20260719 | a372d213623b435f |
| marker | quotes_v2_20260720 | 47c15cbddcedc911 |
| marker | quotes_v2_20260721 | 81d7b59c8c5944d3 |
| links | links_C5_6881_r2 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 66 to 88)

- Part 2's output lines: **Outputs** line 70.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): C5.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/C5.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/C5.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/C5.manifest.tsv of each day folder: 57,600 rows, 40 names, 1 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721, 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming C5: 153, 202, 240, 334, 534, 535, 536.

## 5. How it is computed (card part 3, lines 89 to 125)

- Part 3's headings: **Source.** line 91; **Processing.** line 93; **OPEN choices** line 114.
- In the code: 33 lines marked '# M:' (33 different names) in code/prod_C5_v2.py (grep).
- Lines of the card holding the word OPEN: 114, 115.

## 6. Edge cases (card part 4, lines 126 to 170; registers/EDGES_C5_V4.tsv e25418e9a845e391)

- 31 cases in EDGES_C5_V4.tsv: 12 shared input cases (N ids) and 19 own cases (E ids).
- Part 4's headings: **The input cases (C5 is built on C1):** line 130; **C5's own cases:** line 147.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 171 to 201)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 175 | "each case planted as files (plant_Q2_v2.py), C1 then C5 run on them (prove_C5_v3.py on prod_C1_v2.py and prod_C5_v2.py; edition 3: prove_C5_v1.py and v2 on prod_C1_v1.py and prod_C5_v1.py) / every set" |
| T2 Two readings | 176 | "each case through the independent reading (oracle_C5_v3.py, on oracle_C1_v5's reading of C1; edition 3: oracle_C5_v1.py and v2), with edges_check_v14.py --card / it equals the hand answer" |
| T3 Real days | 177 | "17 Sep: every setting at every minute end, recomputed apart from C1's rows by the reading's rules / every value equal, or the difference explained to the row" |
| T4 Stamps and empties | 178 | "every row of a day / the 8 stamps filled; empty never 0; known_at never after as_of" |
| T5 Same bytes | 179 | "day() run twice on the same C1 rows / the same hash" |
| T6 Levels | 180 | "from T3 / the scale written into part 1" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 176, 183, 193 |
| code/oracle_C1_v5.py | 732d52a1cdc33a5e | 192 |
| code/oracle_C5_v1.py | 4b90ad128f723826 | 176 |
| code/oracle_C5_v2.py | b18927f94c930dc9 | 183 |
| code/oracle_C5_v3.py | bd7c2029217ac69f | 176, 192 |
| code/plant_Q2_v2.py | 9a4f837971a2bb6b | 175 |
| code/prod_C1_v1.py | e06d875acb82843a | 175 |
| code/prod_C1_v2.py | 886a2386d3473095 | 175, 192 |
| code/prod_C5_v1.py | 6c33aea7bb2206cd | 175, 182 |
| code/prod_C5_v2.py | f6016a35952b55bd | 175, 192 |
| code/prove_C5_v1.py | 9a90d3c7823ecd0d | 175 |
| code/prove_C5_v3.py | f269fb277e35a69d | 175, 192 |
| code/prove_C5_v4.py | ffc362e8a7fba2ad | 192 |
| work_P1A/t3_C5_S10_P1A.py | 68b3b12ddfc0034f | 196 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 5032 | orch1_20260817/runner/Q_JUDGE/logs/5032_judge_C5_t1_breaks_t3.status; orch1_20260817/runner/Q_JUDGE/logs/5032_judge_C5_t1_breaks_t3.log | 182, 185 |
| 5043 | orch1_20260817/runner/Q_JUDGE/logs/5043_judge_C5_break_rank.log; orch1_20260817/runner/Q_JUDGE/logs/5043_judge_C5_break_rank.status | 182, 185 |
| 6049 | orch1_20260817/runner/Q_V1/logs/6049_judge_P1A_C5v2_tests.status; orch1_20260817/runner/Q_V1/logs/6049_judge_P1A_C5v2_tests.log | 192 |
| 6082 | orch1_20260817/runner/Q_BUILD/logs/6082_judge_l0b_C5.log; orch1_20260817/runner/Q_BUILD/logs/6082_judge_l0b_C5.status | 200 |
| 6083 | orch1_20260817/runner/Q_V3/logs/6083_judge_l0b_C5_20260720.status; orch1_20260817/runner/Q_V3/logs/6083_judge_l0b_C5_20260720.log | 200 |

## 8. Interfaces: who reads C5, and how

| reader | what it reads | how | source |
|---|---|---|---|
| PREP_LVF_A2 (fill_LV5_v1.py) | the code of prod_C5_v2 (an import) | fill_LV5_v1.py imports prod_C5_v2: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_A4 (fill_LV5_v1.py) | the code of prod_C5_v2 (an import) | fill_LV5_v1.py imports prod_C5_v2: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_B1 (fill_LV5_v1.py) | the code of prod_C5_v2 (an import) | fill_LV5_v1.py imports prod_C5_v2: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_C4C6 (fill_LV5_v1.py) | the code of prod_C5_v2 (an import) | fill_LV5_v1.py imports prod_C5_v2: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_C5 (fill_LV5_v1.py) | the code of prod_C5_v2 (an import) | fill_LV5_v1.py imports prod_C5_v2: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_D2 (fill_LV5_v1.py) | the code of prod_C5_v2 (an import) | fill_LV5_v1.py imports prod_C5_v2: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_D3 (fill_LV5_v1.py) | the code of prod_C5_v2 (an import) | fill_LV5_v1.py imports prod_C5_v2: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_D4 (fill_LV5_v1.py) | the code of prod_C5_v2 (an import) | fill_LV5_v1.py imports prod_C5_v2: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_E1 (fill_LV5_v1.py) | the code of prod_C5_v2 (an import) | fill_LV5_v1.py imports prod_C5_v2: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_E3 (fill_LV5_v1.py) | the code of prod_C5_v2 (an import) | fill_LV5_v1.py imports prod_C5_v2: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_Y3 (fill_LV5_v1.py) | the code of prod_C5_v2 (an import) | fill_LV5_v1.py imports prod_C5_v2: the edition in force |  grep of fill_LV5_v1.py |
| FIFTHS (prod_FIFTHS_v6.py) | C5's built part | handed in by the day build | V23 row FIFTHS, column needs: C5 |
| WORDS (prod_WORDS_v7.py) | C5's built part | handed in by the day build | V23 row WORDS, column needs: C5 |
| HEALTH (prod_HEALTH_v5.py) | C5's built part | handed in by the day build | V23 row HEALTH, column needs: C5 |
| LEVELS, through PREP_LVF_C5 (fill_LV5_v1.py) | C5's values for the LEVELS fill | the PREP row runs before LEVELS in the day build | V23 rows PREP_LVF_C5 and LEVELS, column needs |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- Name only, no import line (a docstring, a comment or a string; nothing read through it): the edition or driver of LEVELS names prod_C5_v2.
- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming C5: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading C5's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). C5's driver: work_DB2/drivers_v1/drive_l0b_C5_v2_day.py 26acd230cf1d18b3, arguments '{D}', packs style job_links, MEM 20,900 MB (V23 row C5).
- The editions of C5 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_C5_v1.py | 6c33aea7bb2206cd | 2026-10-05T01:16:24Z | older |
| code/prod_C5_v2.py | f6016a35952b55bd | 2026-10-05T09:58:42Z | in force (V23) |

- The days, from each day folder's parts/C5.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | C5.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_C5_v2.py | 57,600 | 1 | 11775d928c13a153 | ce38c68bf8dfad94 | NO_T5 | 2026-10-05T15:42:48Z | yes |
| 20260707 | 20260707_r3 | prod_C5_v2.py | 57,600 | 1 | 80bb58cd0bc3dcc9 | 34beafcda326acb2 | NO_T5 | 2026-10-05T16:00:08Z | yes |
| 20260708 | 20260708_r3 | prod_C5_v2.py | 57,600 | 1 | 85d1d076b9363b35 | 8143c39482897eb8 | NO_T5 | 2026-10-05T16:21:31Z | yes |
| 20260709 | 20260709_r3 | prod_C5_v2.py | 57,600 | 1 | 3c883d8549a568a9 | 5878e745ab2fdfa3 | NO_T5 | 2026-10-05T16:47:47Z | yes |
| 20260710 | 20260710_r3 | prod_C5_v2.py | 57,600 | 1 | 1bf998b90da4af84 | ecabaf7ce91e92ee | NO_T5 | 2026-10-05T16:54:26Z | yes |
| 20260711 | 20260711_r3 | prod_C5_v2.py | 57,600 | 1 | fc5679f65c6353a9 | 318fb180b2f43914 | NO_T5 | 2026-10-05T16:30:44Z | yes |
| 20260712 | 20260712_r3 | prod_C5_v2.py | 57,600 | 1 | e99659680bf6e09d | e302f6884022c0c2 | NO_T5 | 2026-10-05T16:12:54Z | yes |
| 20260713 | 20260713_r3 | prod_C5_v2.py | 57,600 | 1 | d12ecd4be556920f | 1a7831d7cfd12676 | NO_T5 | 2026-10-05T15:46:56Z | yes |
| 20260714 | 20260714_r3 | prod_C5_v2.py | 57,600 | 1 | 81dfd63d4ffe3a45 | bb54fdd162dc034f | NO_T5 | 2026-10-05T15:24:08Z | yes |
| 20260715 | 20260715_r3 | prod_C5_v2.py | 57,600 | 1 | 2cb829569fb95bd4 | f7404dfcb8974d0d | NO_T5 | 2026-10-05T15:10:03Z | yes |
| 20260716 | 20260716_r3 | prod_C5_v2.py | 57,600 | 1 | 8321f574c7fa1d75 | 8970d0fe480624bd | NO_T5 | 2026-10-05T14:57:02Z | yes |
| 20260717 | 20260717_r3 | prod_C5_v2.py | 57,600 | 1 | 447ac7f125db6f5e | 5063b3a1bfc1a201 | NO_T5 | 2026-10-05T14:23:58Z | yes |
| 20260718 | 20260718_r3 | prod_C5_v2.py | 57,600 | 1 | b1066010c887b547 | 1857ff9cc4ce569c | NO_T5 | 2026-10-05T14:02:49Z | yes |
| 20260719 | 20260719_r3 | prod_C5_v2.py | 57,600 | 1 | b86f3deab5113a8b | e688258b84db4f5a | NO_T5 | 2026-10-05T14:02:11Z | yes |
| 20260720 | 20260720_r3 | prod_C5_v2.py | 57,600 | 1 | 1295766cb7f28ad6 | 33852cefaf28baf1 | NO_T5 | 2026-10-05T10:30:03Z | yes |
| 20260721 | 20260721_r5 | prod_C5_v2.py | 57,600 | 1 | b3b60bdd12ccb81b | 142a64964d3c2031 | NO_T5 | 2026-10-05T21:21:06Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_C5_v2.py | 57,600 | 1 | 17f8a03e13759cc6 | b6882437ad24be90 | EQUAL | 2026-10-05T10:23:51Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. C5's baseline rows (what the push check will read)

The rows C5 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| C5 architecture V1 | registers/ARCH_C5_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | C5's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing C5 | the registers it names | - | - |
| C5 card V6 | registers/CARD_C5_V6.md | 9cbacdebfd747ca6 | 2026-10-05T10:34:58Z | T2 (edges_check_v14 --card) | card part 5 | C5's definition, five parts | before reading or changing C5 | - | - | - |
| C5 settings V3 | registers/SETTINGS_C5_V3.tsv | 7df86c88da2040dc | 2026-10-05T09:50:31Z | T1, T2 | card part 5 | the settings as data | read by code/prod_C5_v2.py | - | - | - |
| C5 edges V4 | registers/EDGES_C5_V4.tsv | e25418e9a845e391 | 2026-10-05T09:52:20Z | T2 | card part 5 | the 31 edge cases as data | T1 and T2 | - | - | - |
| C5 oracle_C5_v1.py | code/oracle_C5_v1.py | 4b90ad128f723826 | 2026-10-05T01:11:11Z | named in card part 5 | card part 5, lines 176 | oracle_C5_v1.py (the Q2 lane for the JUDGE, 5 Oct 2026). PAPER F258. STEP 3 (test): THE INDEPENDENT READING OF C5 market | the tests of card part 5 | - | - | - |
| C5 oracle_C5_v2.py | code/oracle_C5_v2.py | b18927f94c930dc9 | 2026-10-05T01:13:14Z | named in card part 5 | card part 5, lines 183 | oracle_C5_v2.py (the Q2 lane for the JUDGE, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 with an empty value stale onl | the tests of card part 5 | - | - | - |
| C5 oracle_C5_v3.py | code/oracle_C5_v3.py | bd7c2029217ac69f | 2026-10-05T09:58:42Z | named in card part 5 | card part 5, lines 176, 192 | oracle_C5_v3.py (P1A for the JUDGE, 5 Oct 2026). PAPER F258. EDITION 3 = edition 2 (b18927f94c930dc9) for CARD_C5_V4.md  | the tests of card part 5 | - | - | - |
| C5 prod_C5_v1.py | code/prod_C5_v1.py | 6c33aea7bb2206cd | 2026-10-05T01:16:24Z | - | - | prod_C5_v1.py (the Q2 lane for the JUDGE, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C5 market_breadth, wr | history; never for a new build | - | - | - |
| C5 prod_C5_v2.py | code/prod_C5_v2.py | f6016a35952b55bd | 2026-10-05T09:58:42Z | T1 to T5 (card part 5) | card part 5, lines 171 on | prod_C5_v2.py (P1A for the JUDGE, 5 Oct 2026). PAPER F258. EDITION 2 = prod_C5_v1.py 6c33aea7bb2206cd with the owner's r | the edition in force (L0B_EDITIONS_V23) | - | - | paths_v1, prod_C1_v2, prod_stamper_v2 |
| C5 prove_C5_v1.py | code/prove_C5_v1.py | 9a90d3c7823ecd0d | 2026-10-05T01:17:46Z | named in card part 5 | card part 5, lines 175 | prove_C5_v1.py (the Q2 lane for the JUDGE, 5 Oct 2026). PAPER F258. STEP 3 (test) of C5 market_breadth, = prove_C2_v1.py | the tests of card part 5 | - | - | - |
| C5 prove_C5_v2.py | code/prove_C5_v2.py | 9697a90db21c11f9 | 2026-10-05T02:12:46Z | - | - | prove_C5_v2.py (the Q2 lane for the JUDGE, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 whose break rank_no_ties gave  | not named by the card in force or V23 | - | - | - |
| C5 prove_C5_v3.py | code/prove_C5_v3.py | f269fb277e35a69d | 2026-10-05T09:58:42Z | named in card part 5 | card part 5, lines 175, 192 | prove_C5_v3.py (P1A for the JUDGE, 5 Oct 2026; edition 3 = prove_C5_v2.py 9697a90db21c11f9 run on prod_C1_v2.py and prod | the tests of card part 5 | - | - | - |
| C5 prove_C5_v4.py | code/prove_C5_v4.py | ffc362e8a7fba2ad | 2026-10-05T10:00:56Z | named in card part 5 | card part 5, lines 192 | prove_C5_v4.py (P1A for the JUDGE, 5 Oct 2026; edition 4 = prove_C5_v3.py f269fb277e35a69d with two breaks of the ruled  | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v1/drive_l0b_C5_v2_day.py 26acd230cf1d18b3; work_P1A/t3_C5_S10_P1A.py 68b3b12ddfc0034f.
The shared pieces it runs on get their rows in the unit's SHARED table: code/paths_v1.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of C5 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 156 (2026-10-07T14:34:19Z, INSTALL): prod_C5_v3.py c497998be4c2218d; driver ${DATA_DRIVE}/judge_scratch/work_A1E/speed/clk/drive_l0b_C5_v3f1_day.py 3e4656f5bf4e6e31; card CARD_C5_V8.md e4077636b50d9ae9; status IN.

### 11a. Every installed row of C5, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 14 | 2026-10-07T00:39:53Z | SEED | prod_C5_v3.py | c497998be4c2218d | drive_l0b_C5_v3_day.py | d8be22fcc0627f7b | CARD_C5_V7.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | NEWEST edition (V3): byte copy (P1A) |
| 140 | 2026-10-07T13:57:15Z | INSTALL | prod_C5_v3.py | c497998be4c2218d | drive_l0b_C5_v3f1_day.py | 3e4656f5bf4e6e31 | CARD_C5_V8.md | IN | INSTALL PASS C5 prod_C5_v3.py c497998be4c2218d jobs 9100; card CARD_C5_V8.md e4077636b50d9ae9 | A1E SPEED: FRESH POOL driver (CARD_C5_V8): pool 21 Jul 11,754 MB to about 5,600 MB; wall alone 110.0 s on 20 Jul (pool 21 Jul 47.5 s with 8 workers); NEWEST edition (V3): byte copy (P1A) |
| 154 | 2026-10-07T14:33:05Z | INSTALL | prod_C5_v3.py | c497998be4c2218d | drive_l0b_C5_v3r1_day.py | 9652acd68ea18356 | CARD_C5_V9.md | IN | INSTALL PASS C5 prod_C5_v3.py c497998be4c2218d jobs 9145,9151; card CARD_C5_V9.md 7facfdc31d0d369d | A1E SPEED: one lean fresh process (CARD_C5_V9): group peak about 3.3 GB (row 140: up to 5.6 GB; pool 21 Jul 11,754 MB); wall 94.4 s (19 Jul) and 132.1 s (20 Jul, during a 13 GB raw copy) |
| 156 | 2026-10-07T14:34:19Z | INSTALL | prod_C5_v3.py | c497998be4c2218d | drive_l0b_C5_v3f1_day.py | 3e4656f5bf4e6e31 | CARD_C5_V8.md | IN | INSTALL PASS C5 prod_C5_v3.py c497998be4c2218d jobs 9100; card CARD_C5_V8.md e4077636b50d9ae9 | A1E 14:3xZ: row 140 again (the FRESH POOL driver, no lean_clock): rows 153 and 154 import prod_C1_v4 by name through lean_clock_v2 and the guard stops them since C1 v5 (row 149); A1E SPEED: FRESH POOL driver (CARD_C5_V8): pool 21 Jul 11,754 MB to about 5,600 MB; wall alone 110.0 s on 20 Jul (pool 21 ... |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_C5_v1.py | 6c33aea7bb2206cd | never | prod_C5_v1.py (the Q2 lane for the JUDGE, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C5 market_breadth, written from its |
| prod_C5_v2.py | f6016a35952b55bd | never | prod_C5_v2.py (P1A for the JUDGE, 5 Oct 2026). PAPER F258. EDITION 2 = prod_C5_v1.py 6c33aea7bb2206cd with the owner's ruling 5 of 5 Oct 2026 (rows 65 to |
| prod_C5_v3.py | c497998be4c2218d | 14, 140, 154, 156 | prod_C5_v3.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 3 = edition 2 (prod_C5_v2.py f6016a35952b55bd) with ONLY its |

A new edition of C5 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
