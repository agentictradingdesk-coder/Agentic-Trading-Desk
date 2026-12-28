# Y1 fire_outcome: the architecture document (edition 3)

Edition 3 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_Y1_V2.md c912b9bf8447276c with ONLY section 11 added (every edition of Y1, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

Edition 2 (A1E for the JUDGE, 7 Oct 2026, PAPER F258; SPEED spE, FOR A1E 12:52:20Z: YES install Y1, driver v8, code edition 5) = edition 1 (registers/ARCH_Y1_V1.md, its sha16 in the JUDGE's records) with ONLY section 0 naming the code edition 5 (memory only: a coin's book reads its three days one at a time), its card edition 9 and the day driver v8 (Y1 read from PREP_Y1V2_D's pickles). Every other line is edition 1's.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.

## 0. In force (registers/L0B_EDITIONS_V23.tsv 1ebab7f340067d30, row Y1)

| piece | file | sha16 |
|---|---|---|
| card (edition 9: edition 8 and the code edition 5 paragraph) | registers/CARD_Y1_V9.md | (its sha16 in the row) |
| settings | registers/SETTINGS_Y1_V2.tsv | dc0df70d1250356f |
| edge cases (54) | registers/EDGES_Y1_V5.tsv | 17ead2ff885ae456 |
| producer (code edition 5, memory only; edition 4 cefddf0d25996312 before) | code/prod_Y1_v5.py | 064a00f34a9677cb |
| the list of its names (84) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 10296 to 10379 | f0d591017d6df718 |
| day driver (v8: the rows from PREP_Y1V2_D's pickles; v4 9bba43dfcdf778cd before) | work_A1E/speed/y/drive_day_Y1_v8.py | 4160d76984e71948 |

Kind above, needs -, status IN, MEM 16,200 MB, 666 s on 20 Jul (V23 row Y1: kind, needs, status, mem_mb, seconds_20jul).

Edition history: card lines 15, 228.

## 1. What it is (card part 1, lines 19 to 82)

| question | card lines |
|---|---|
| What it is | 21 to 22 |
| What it is used for | 23 to 24 |
| How to read it | 25 to 30 |
| Who reads it today, and by what rule | 31 to 37 |
| The five decisions | 38 to 47 |
| The scale and the limits | 48 to 49 |
| The settings | 50 to 82 |

## 2. The metrics: 84 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 115 to 157). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_Y1_V5.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/Y1.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 10296 | 54 | 23, 35, 36, 43, 45 | 102, 128, 129, 139 | E1 E2 E3 E4 E5 E6 E7 E8 E21 E22 E23 E24 E25 E26 E33 E35 E36 E40 E42 E43 E44 E60 (22) | at a fire / at a fire | NO | FIRE_GRADINGS.in_profit_30 | yes |
| S01.positions_off | 10297 | 54 | 23, 35, 36, 43, 45 | 94, 102, 128, 129, 139, 143, 147 | none (0) | at a fire / irregular | NO | - | yes |
| S01.quotes_off | 10298 | 54 | 23, 35, 36, 43, 45 | 102, 109, 128, 129, 139, 140 | none (0) | at a fire / at a fire | NO | - | yes |
| S02 | 10299 | 55 | 23, 36, 43, 45 | 102, 128, 129, 139 | E1 E2 E3 E4 E6 (5) | at a fire / at a fire | NO | FIRE_GRADINGS.in_profit_60 | yes |
| S02.positions_off | 10300 | 55 | 23, 36, 43, 45 | 94, 102, 128, 129, 139, 143, 147 | none (0) | at a fire / irregular | NO | - | yes |
| S02.quotes_off | 10301 | 55 | 23, 36, 43, 45 | 102, 109, 128, 129, 139, 140 | none (0) | at a fire / at a fire | NO | - | yes |
| S03 | 10302 | 56 | 23, 35, 36, 43, 45 | 102, 128, 129, 139 | E1 E2 E3 E4 (4) | at a fire / at a fire | NO | FIRE_GRADINGS.in_profit_120 | yes |
| S03.positions_off | 10303 | 56 | 23, 35, 36, 43, 45 | 94, 102, 128, 129, 139, 143, 147 | none (0) | at a fire / irregular | NO | - | yes |
| S03.quotes_off | 10304 | 56 | 23, 35, 36, 43, 45 | 102, 109, 128, 129, 139, 140 | none (0) | at a fire / at a fire | NO | - | yes |
| S04 | 10305 | 57 | 23, 35, 36, 43, 45 | 102, 128, 129, 139 | E1 E2 E3 E4 E49 E50 E59 (7) | at a fire / at a fire | NO | FIRE_GRADINGS.in_profit_240 | yes |
| S04.positions_off | 10306 | 57 | 23, 35, 36, 43, 45 | 94, 102, 128, 129, 139, 143, 147 | none (0) | at a fire / irregular | NO | - | yes |
| S04.quotes_off | 10307 | 57 | 23, 35, 36, 43, 45 | 102, 109, 128, 129, 139, 140 | none (0) | at a fire / at a fire | NO | - | yes |
| S05 | 10308 | 58 | 23, 35, 36, 43, 44 | 102, 130, 139 | E1 E2 E3 E4 E8 E16 E17 E27 E37 E38 E51 E52 E57 E59 (14) | at a fire / at a fire | NO | FIRE_GRADINGS.peak_240 | yes |
| S05.positions_off | 10309 | 58 | 23, 35, 36, 43, 44 | 94, 102, 130, 139, 143, 147 | none (0) | at a fire / irregular | NO | - | yes |
| S05.quotes_off | 10310 | 58 | 23, 35, 36, 43, 44 | 102, 109, 130, 139, 140 | E27 (1) | at a fire / at a fire | NO | - | yes |
| S06 | 10311 | 59 | 23, 36, 43 | 102, 130, 139 | E1 E2 E3 E12 E16 E17 E37 E57 (8) | at a fire / at a fire | NO | FIRE_GRADINGS.mae_120_pp | yes |
| S06.positions_off | 10312 | 59 | 23, 36, 43 | 94, 102, 130, 139, 143, 147 | none (0) | at a fire / irregular | NO | - | yes |
| S06.quotes_off | 10313 | 59 | 23, 36, 43 | 102, 109, 130, 139, 140 | none (0) | at a fire / at a fire | NO | - | yes |
| S07 | 10314 | 60 | 23, 36, 43, 44 | 102, 130, 139 | E1 E2 E3 E16 E38 (5) | at a fire / at a fire | NO | FIRE_GRADINGS.drawdown_after_peak_120 | yes |
| S07.positions_off | 10315 | 60 | 23, 36, 43, 44 | 94, 102, 130, 139, 143, 147 | none (0) | at a fire / irregular | NO | - | yes |
| S07.quotes_off | 10316 | 60 | 23, 36, 43, 44 | 102, 109, 130, 139, 140 | none (0) | at a fire / at a fire | NO | - | yes |
| S08 | 10317 | 61 | 23, 36, 43 | 102, 131, 139 | E1 E2 E3 E16 E18 (5) | at a fire / at a fire | NO | FIRE_GRADINGS.share_minutes_in_profit_120 | yes |
| S08.positions_off | 10318 | 61 | 23, 36, 43 | 94, 102, 131, 139, 143, 147 | none (0) | at a fire / irregular | NO | - | yes |
| S08.quotes_off | 10319 | 61 | 23, 36, 43 | 102, 109, 131, 139, 140 | none (0) | at a fire / at a fire | NO | - | yes |
| S09 | 10320 | 62 | 23, 36, 43 | 102, 128, 131, 139, 154 | E1 E2 E3 E7 E8 E19 E59 (7) | at a fire / at a fire | NO | FIRE_GRADINGS.n_fin120 | yes |
| S09.positions_off | 10321 | 62 | 23, 36, 43 | 94, 102, 128, 131, 139, 143, 147, 154 | none (0) | at a fire / irregular | NO | - | yes |
| S09.quotes_off | 10322 | 62 | 23, 36, 43 | 102, 109, 128, 131, 139, 140, 154 | none (0) | at a fire / at a fire | NO | - | yes |
| S10 | 10323 | 63 | 23, 35, 36, 43 | 102, 132, 139 | E1 E2 E3 E4 E5 E6 E16 E18 E19 E21 (10) | at a fire / at a fire | NO | FIRE_GRADINGS.minutes_to_first_profit | yes |
| S10.positions_off | 10324 | 63 | 23, 35, 36, 43 | 94, 102, 132, 139, 143, 147 | none (0) | at a fire / irregular | NO | - | yes |
| S10.quotes_off | 10325 | 63 | 23, 35, 36, 43 | 102, 109, 132, 139, 140 | none (0) | at a fire / at a fire | NO | - | yes |
| S11 | 10326 | 64 | 23, 35, 36, 43, 44 | 102, 133, 139, 153 | E1 E2 E3 E4 E10 E11 (6) | at a fire / at a fire | NO | FIRE_GRADINGS.moved_for_us_02 | yes |
| S11.positions_off | 10327 | 64 | 23, 35, 36, 43, 44 | 94, 102, 133, 139, 143, 147, 153 | none (0) | at a fire / irregular | NO | - | yes |
| S11.quotes_off | 10328 | 64 | 23, 35, 36, 43, 44 | 102, 109, 133, 139, 140, 153 | none (0) | at a fire / at a fire | NO | - | yes |
| S12 | 10329 | 65 | 23, 35, 36, 43, 44 | 102, 133, 139, 153 | E1 E2 E3 E4 E10 E11 E27 E28 E37 E55 (10) | at a fire / at a fire | NO | FIRE_GRADINGS.reached_06 | yes |
| S12.positions_off | 10330 | 65 | 23, 35, 36, 43, 44 | 94, 102, 133, 139, 143, 147, 153 | none (0) | at a fire / irregular | NO | - | yes |
| S12.quotes_off | 10331 | 65 | 23, 35, 36, 43, 44 | 102, 109, 133, 139, 140, 153 | E27 (1) | at a fire / at a fire | NO | - | yes |
| S13 | 10332 | 66 | 23, 35, 36, 43, 44 | 102, 133, 139, 153 | E1 E2 E3 E12 E13 E14 E17 E37 E53 (9) | at a fire / at a fire | NO | FIRE_GRADINGS.never_below_1 | yes |
| S13.positions_off | 10333 | 66 | 23, 35, 36, 43, 44 | 94, 102, 133, 139, 143, 147, 153 | none (0) | at a fire / irregular | NO | - | yes |
| S13.quotes_off | 10334 | 66 | 23, 35, 36, 43, 44 | 102, 109, 133, 139, 140, 153 | none (0) | at a fire / at a fire | NO | - | yes |
| S14 | 10335 | 67 | 23, 35, 36, 43, 44 | 102, 133, 139, 153 | E1 E2 E3 E14 E15 E53 (6) | at a fire / at a fire | NO | FIRE_GRADINGS.stop_touched_3pct | yes |
| S14.positions_off | 10336 | 67 | 23, 35, 36, 43, 44 | 94, 102, 133, 139, 143, 147, 153 | none (0) | at a fire / irregular | NO | - | yes |
| S14.quotes_off | 10337 | 67 | 23, 35, 36, 43, 44 | 102, 109, 133, 139, 140, 153 | none (0) | at a fire / at a fire | NO | - | yes |
| S15 | 10338 | 68 | 23, 35, 36 | 102, 134, 137, 138, 139 | E1 E2 E3 E22 E23 E35 E40 (7) | at a fire / at a fire | NO | FIRE_GRADINGS.entry_min | yes |
| S15.positions_off | 10339 | 68 | 23, 35, 36 | 94, 102, 134, 137, 138, 139, 143, 147 | none (0) | at a fire / irregular | NO | - | yes |
| S15.quotes_off | 10340 | 68 | 23, 35, 36 | 102, 109, 134, 137, 138, 139, 140 | none (0) | at a fire / at a fire | NO | - | yes |
| S16 | 10341 | 69 | 23, 36, 45 | 102, 135, 138, 139, 142 | E1 E2 E4 E30 E32 E33 E35 E40 E41 (9) | at a fire / at a fire | NO | FIRE_GRADINGS.ref_net_pp | yes |
| S16.positions_off | 10342 | 69 | 23, 36, 45 | 94, 102, 135, 138, 139, 142, 143, 147 | none (0) | at a fire / irregular | NO | - | yes |
| S16.quotes_off | 10343 | 69 | 23, 36, 45 | 102, 109, 135, 138, 139, 140, 142 | none (0) | at a fire / at a fire | NO | - | yes |
| S17 | 10344 | 70 | 23, 36, 45 | 102, 135, 138, 139, 142 | E1 E2 E30 (3) | at a fire / at a fire | NO | FIRE_GRADINGS.ref_is_trail | yes |
| S17.positions_off | 10345 | 70 | 23, 36, 45 | 94, 102, 135, 138, 139, 142, 143, 147 | none (0) | at a fire / irregular | NO | - | yes |
| S17.quotes_off | 10346 | 70 | 23, 36, 45 | 102, 109, 135, 138, 139, 140, 142 | none (0) | at a fire / at a fire | NO | - | yes |
| S18 | 10347 | 71 | 23, 36, 45 | 102, 135, 138, 139, 142 | E1 E2 E30 E31 E41 (5) | at a fire / at a fire | NO | FIRE_GRADINGS.ref_hold_min | yes |
| S18.positions_off | 10348 | 71 | 23, 36, 45 | 94, 102, 135, 138, 139, 142, 143, 147 | none (0) | at a fire / irregular | NO | - | yes |
| S18.quotes_off | 10349 | 71 | 23, 36, 45 | 102, 109, 135, 138, 139, 140, 142 | none (0) | at a fire / at a fire | NO | - | yes |
| S19 | 10350 | 72 | 23, 36, 45 | 102, 135, 138, 139, 142 | E1 E2 E4 E30 E41 (5) | at a fire / at a fire | NO | OUTCOMES.ref_exit_reason | yes |
| S19.positions_off | 10351 | 72 | 23, 36, 45 | 94, 102, 135, 138, 139, 142, 143, 147 | none (0) | at a fire / irregular | NO | - | yes |
| S19.quotes_off | 10352 | 72 | 23, 36, 45 | 102, 109, 135, 138, 139, 140, 142 | none (0) | at a fire / at a fire | NO | - | yes |
| S20 | 10353 | 73 | 23, 36, 45 | 102, 135, 138, 139, 142 | E1 E2 E30 (3) | at a fire / at a fire | NO | OUTCOMES.ref_mae_pp | yes |
| S20.positions_off | 10354 | 73 | 23, 36, 45 | 94, 102, 135, 138, 139, 142, 143, 147 | none (0) | at a fire / irregular | NO | - | yes |
| S20.quotes_off | 10355 | 73 | 23, 36, 45 | 102, 109, 135, 138, 139, 140, 142 | none (0) | at a fire / at a fire | NO | - | yes |
| S21 | 10356 | 74 | 23, 36, 45 | 102, 135, 138, 139, 142 | E1 E2 E30 (3) | at a fire / at a fire | NO | OUTCOMES.ref_peak_pp | yes |
| S21.positions_off | 10357 | 74 | 23, 36, 45 | 94, 102, 135, 138, 139, 142, 143, 147 | none (0) | at a fire / irregular | NO | - | yes |
| S21.quotes_off | 10358 | 74 | 23, 36, 45 | 102, 109, 135, 138, 139, 140, 142 | none (0) | at a fire / at a fire | NO | - | yes |
| S22 | 10359 | 75 | 23, 36 | 102, 136, 139 | E1 E2 E3 E9 E40 (5) | at a fire / at a fire | NO | OUTCOMES.ref_tick_entry_px | yes |
| S22.positions_off | 10360 | 75 | 23, 36 | 94, 102, 136, 139, 143, 147 | none (0) | at a fire / irregular | NO | - | yes |
| S22.quotes_off | 10361 | 75 | 23, 36 | 102, 109, 136, 139, 140 | none (0) | at a fire / at a fire | NO | - | yes |
| S23 | 10362 | 76 | 23, 36 | 102, 136, 139 | E1 E2 E3 E9 (4) | at a fire / at a fire | NO | OUTCOMES.ref_tick_entry_t | yes |
| S23.positions_off | 10363 | 76 | 23, 36 | 94, 102, 136, 139, 143, 147 | none (0) | at a fire / irregular | NO | - | yes |
| S23.quotes_off | 10364 | 76 | 23, 36 | 102, 109, 136, 139, 140 | none (0) | at a fire / at a fire | NO | - | yes |
| S24 | 10365 | 77 | 23, 36, 50 | 102, 137, 138, 139, 142, 150 | E1 E2 E3 E4 E21 E35 E45 E46 (8) | at a fire / at a fire | NO | OUTCOMES.ref_exit_minute | yes |
| S24.positions_off | 10366 | 77 | 23, 36, 50 | 94, 102, 137, 138, 139, 142, 143, 147, 150 | none (0) | at a fire / irregular | NO | - | yes |
| S24.quotes_off | 10367 | 77 | 23, 36, 50 | 102, 109, 137, 138, 139, 140, 142, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S25 | 10368 | 78 | 23, 35 | 102, 128, 139, 144 | E1 E2 E3 E4 E16 E22 E27 E49 E50 E51 E52 E57 E59 (13) | at a fire / at a fire | NO | none: Y2 S11, S12, S14 read it | yes |
| S25.positions_off | 10369 | 78 | 23, 35 | 94, 102, 128, 139, 143, 144, 147 | none (0) | at a fire / irregular | NO | - | yes |
| S25.quotes_off | 10370 | 78 | 23, 35 | 102, 109, 128, 139, 140, 144 | E27 (1) | at a fire / at a fire | NO | - | yes |
| S26 | 10371 | 79 | 23, 35 | 102, 139, 145 | E1 E2 E3 E4 E16 E53 E54 E58 E60 (9) | at a fire / at a fire | NO | none: Y2 S10 reads it | yes |
| S26.positions_off | 10372 | 79 | 23, 35 | 94, 102, 139, 143, 145, 147 | none (0) | at a fire / irregular | NO | - | yes |
| S26.quotes_off | 10373 | 79 | 23, 35 | 102, 109, 139, 140, 145 | none (0) | at a fire / at a fire | NO | - | yes |
| S27 | 10374 | 80 | 23, 35 | 102, 139, 146 | E1 E2 E3 E4 E16 E51 E52 E57 E58 (9) | at a fire / at a fire | NO | none: Y2 S13 reads it | yes |
| S27.positions_off | 10375 | 80 | 23, 35 | 94, 102, 139, 143, 146, 147 | none (0) | at a fire / irregular | NO | - | yes |
| S27.quotes_off | 10376 | 80 | 23, 35 | 102, 109, 139, 140, 146 | none (0) | at a fire / at a fire | NO | - | yes |
| S28 | 10377 | 81 | 23, 35 | 102, 139, 145 | E1 E2 E3 E4 E16 E55 E56 E58 (8) | at a fire / at a fire | NO | none: Y2 S15 reads it | yes |
| S28.positions_off | 10378 | 81 | 23, 35 | 94, 102, 139, 143, 145, 147 | none (0) | at a fire / irregular | NO | - | yes |
| S28.quotes_off | 10379 | 81 | 23, 35 | 102, 109, 139, 140, 145 | none (0) | at a fire / at a fire | NO | - | yes |

Notes, each with its source:
- 84 of the 84 register names are built on 21 Jul.
- 28 names have a ruled clock other than the clock built today: S01.positions_off, S02.positions_off, S03.positions_off, S04.positions_off, S05.positions_off, S06.positions_off, S07.positions_off, S08.positions_off, S09.positions_off, S10.positions_off, S11.positions_off, S12.positions_off and 16 more (the table) (the register's column clock_why, on each name's row, says why).
- Fifths NO (register column fifths): 84 names: S01, S01.positions_off, S01.quotes_off, S02, S02.positions_off, S02.quotes_off, S03, S03.positions_off, S03.quotes_off, S04, S04.positions_off, S04.quotes_off and 72 more (the table).
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): section 2 "Y1 fire_outcome: 17 numbers empty NOT_DEFINED (setting S24, card edition 3)": #9 "FIRE_GRADINGS.Kd" dropped (card line 150); #10 "FIRE_GRADINGS.arm_min" dropped (not named in the card); #11 "FIRE_GRADINGS.giveback_after_arm" dropped (not named in the card); #12 "FIRE_GRADINGS.heat_pp" dropped (not named in the card); #13 "FIRE_GRADINGS.offer_pp" dropped (not named in the card); #14 "FIRE_GRADINGS.paid_share" dropped (not named in the card); #15 "FIRE_GRADINGS.speed_min" dropped (not named in the card); #16 "FIRE_GRADINGS.ref_win_share" dropped (not named in the card); #17 "OUTCOMES.ref_exit_minute" kept (card line 9, 17, 77, 150, setting S24); #18 "OUTCOMES.ref_minutes_available" dropped (card line 150); #19 "OUTCOMES.ref_settle_s" dropped (not named in the card); #20 "OUTCOMES.ref_tick_exit_reason" dropped (not named in the card); #21 "OUTCOMES.ref_tick_hold_min" dropped (not named in the card); #22 "OUTCOMES.ref_tick_mae_pp" dropped (not named in the card); #23 "OUTCOMES.ref_tick_net_pp" dropped (not named in the card); #24 "OUTCOMES.ref_tick_peak_pp" dropped (not named in the card); #25 "OUTCOMES.ref_tick_quotes" dropped (not named in the card).

## 3. Inputs (card part 2, lines 83 to 114)

- Part 2's headings: **Inputs** line 85; **Outputs** line 94.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_Y1_v4.py): prod_Y1_v1 (NOT the edition in force: prod_Y1_v4.py); prod_Y1_v2 (NOT the edition in force: prod_Y1_v4.py); prod_Y1_v3 (NOT the edition in force: prod_Y1_v4.py); prod_stamper_v2.
- Its driver work_WIN/drive_day_Y1_v4.py (sha16 on disk 9bba43dfcdf778cd) names: prod_Y1_v4 (the edition in force).
- Code of code/ it imports: paths_v1.py e76599a8904cc60c, prod_reader_book_ticker_v2.py 188dc357dba91bd1, prod_reader_fire_list_v1.py bd163d9fe632c1b3, prod_reader_quotes_v2.py ffaced29df3c7b2c, prod_stamper_v2.py 3dbca3dc161f813a.
- Settings files its code names: SETTINGS_Y1_V1.tsv, SETTINGS_Y1_V2.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/Y1.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 6881 | - |
| driver | drive_day_Y1_v4.py | 9bba43dfcdf778cd |
| driver | day_build_v25.py | be9535529946ec83 |
| edition | prod_Y1_v4.py | cefddf0d25996312 |
| settings | SETTINGS_Y1_V2.tsv | dc0df70d1250356f |
| links | links_Y1_6881_r2 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 83 to 114)

- Part 2's output lines: **Outputs** line 94.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): Y1.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/Y1.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/Y1.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/Y1.manifest.tsv of each day folder: 7,784 rows, 84 names, 21 coins on 20260720; 6,916 rows, 84 names, 23 coins on 20260721; 14,980 rows, 84 names, 31 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming Y1: 107, 180, 214, 267, 289, 309, 408, 418, 605, 606, 607.

## 5. How it is computed (card part 3, lines 115 to 157)

- Part 3's headings: **Source.** line 117; **Processing.** line 121; **Choices no record decides** line 149.
- In the code: 55 lines marked '# M:' (55 different names) in code/prod_Y1_v4.py (grep).
- Lines of the card holding the word OPEN: 7, 9, 11, 17, 26, 123, 124, 125, 127, 128, 133, 135, 145, 147, 149, 150, 151, 152, 153, 154, 155, 156, 250, 278.

## 6. Edge cases (card part 4, lines 158 to 229; registers/EDGES_Y1_V5.tsv 17ead2ff885ae456)

- 54 cases in EDGES_Y1_V5.tsv: 0 shared input cases (N ids) and 54 own cases (E ids).
- Part 4's headings: **Y1's own cases:** line 182.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 230 to 280)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 234 | "each case planted as files (code/plant_Y_v4.py: the positions rows, the replay index and FIRES files, the book_ticker and quotes files, the roster), run through the producer: day() at D (the row of th" |
| T2 Two readings | 235 | "each case through the independent reading (code/oracle_Y1_v5.py), before building: edges_check_v14.py --card / it equals the hand answer" |
| T3 Real day | 236 | "17 Sep (20260917): every setting at every engine CUSUM EXHAUSTION trigger of the day (and every position beside), against the independent reading on the raw rows (the lists and the book files read apa" |
| T4 Stamps and empties | 237 | "every value of T3 through stamp_rows / the 8 stamps filled; empty never 0; known_at never after as_of" |
| T5 Same bytes | 238 | "the day built twice / the same hash" |
| T6 Levels | 239 | "from T3 / the scale written (part 1)" |
| T2 | 247 | "edges_check_v14.py --producer Y1 --tag Y1 --card ../registers/CARD_Y1_V4.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES Y1: 40 cases, 24 settings: PASS (0.3 s)" |
| T1 | 248 | "prove_Y1_v5.py --root $HOME/mnt/WDBLACK/judge_scratch/plants_Y1_r5 --workers 3: T1 Y1: 40 cases planted (7.7 s) and run through prod_Y1_v2 (3f786fafa094e138) from EDGES_Y1_V3.tsv: PASS (10.7 s). The s" |
| Breaks | 249 | "one process, the break compiled into the module that runs, over all 40 cases. MODE (rule 1: IGNITION rows counted as fires): CAUGHT, 1 failure (E24 S01: rows=0, the producer wrote 1 row; plants_Y1_r5_" |
| T3 | 250 | "day(20260917): 72 names, 12,840 rows = 24 settings x (213 engine CUSUM EXHAUSTION fires + their 213 V-QUOTES twins + 109 positions beside), 175 sources. The coins: FIL and HYPE (the most positions, 7 " |
| T4 | 251 | "12,840 values stamped, 0 stamps wrong; the stamper refused 2 of 2 planted faults (0.1 s): PASS" |
| T5 | 252 | "day() twice: 5bc401543930e9a3 and 5bc401543930e9a3: SAME" |
| T6 | 254 | "not run in this edition" |
| T2 | 261 | "edges_check_v14.py --producer Y1 --tag Y1 --card ../registers/CARD_Y1_V5.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES Y1: 53 cases, 28 settings: PASS (0.5 s), against oracle_Y1_v5.py 89e17820" |
| T1 | 262 | "prove_Y1_v6.py (ca035b09118cc3b2) --root plants_Y1_r7 --workers 3 in the workspace: 53 cases planted (16.4 s) and run through prod_Y1_v3 (e2fe1e85adf05f39) from EDGES_Y1_V4.tsv: PASS (21.6 s); again u" |
| Breaks | 263 | "runner job 5988 (17 s), 11 at once, each in one process, the break compiled into the module that runs, over all 53 cases (plants_Y1_r7_b_<name>): FRESH (rule 4, a top 31 s old known) 4 failures; SIDE " |
| T3 | 264 | "20260917 (runner job 6014, rc 0; prove_Y1_v7 --t3, packs: links to work_FL/packs_Y2v2_5130): day() 84 names, 14,980 rows = 28 settings x (213 engine CUSUM EXHAUSTION fires + their 213 V-QUOTES twins +" |
| T4 | 265 | "17 Sep 14,980 values stamped, 0 stamps wrong; 20 Jul 7,784 stamped, 0 wrong; the stamper refused 2 of 2 planted faults on each day: PASS" |
| T5 | 266 | "day(20260917) twice: 3581d4bb7e232dab and 3581d4bb7e232dab: SAME (247.3 s and 80.7 s); day(20260720) twice: 8d2fb7980601f153 and 8d2fb7980601f153: SAME (221.3 s and 94.0 s)" |
| T6 | 268 | "not run in this edition" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/drive_l0b_Y1_v4.py | NOT IN code/ | 277 |
| code/edges_check_v14.py | e19171305bb52189 | 235, 241, 247, 261, 271 |
| code/l0b_fire_form_v1.py | ddabd763d8519738 | 278 |
| code/oracle_Y1_v5.py | 89e178206908d559 | 235, 241, 261, 271 |
| code/plant_Y_v4.py | d715849629dc40cb | 234, 272 |
| code/prod_Y1_v4.py | cefddf0d25996312 | 241 |
| code/prove_Y1_v4.py | 937fef61a59eb5a0 | 243 |
| code/prove_Y1_v5.py | e569446d1455dbfa | 248 |
| code/prove_Y1_v6.py | ca035b09118cc3b2 | 262 |
| code/prove_Y1_v8.py | d7f0b4f5f7078657 | 241, 272, 273 |
| work_FL/JOB5123.log | 6f72a1ecf5597e5f | 243 |
| work_FL/packs_Y2v2_5130 | DIR | 264 |
| work_P2A/packs_Y1v3_jul_t3 | DIR | 264 |
| work_WIN/JOB6638.log | a847bca2abaeaa2d | 274 |
| work_WIN/drive_l0b_Y1_v4.py | c7c7c5378930d4cf | 277 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 5123 | orch1_20260817/runner/Q_JUDGE/logs/5123_judge_Y1v2_t3.log; orch1_20260817/runner/Q_JUDGE/logs/5123_judge_Y1v2_t3.status | 243 |
| 5988 | orch1_20260817/runner/Q_FAST/logs/5988_judge_P2A_Y1v3_breaks.status; orch1_20260817/runner/Q_FAST/logs/5988_judge_P2A_Y1v3_breaks.log | 263 |
| 5989 | orch1_20260817/runner/Q_HEAVY/logs/5989_judge_P2A_Y1v3_t3_20260917.status; orch1_20260817/runner/Q_HEAVY/logs/5989_judge_P2A_Y1v3_t3_20260917.log | 264, 267 |
| 5990 | orch1_20260817/runner/Q_JUDGE/logs/5990_judge_P2A_Y1v3_t3_20260720.log; orch1_20260817/runner/Q_JUDGE/logs/5990_judge_P2A_Y1v3_t3_20260720.status | 264, 267 |
| 6014 | orch1_20260817/runner/Q_FAST/logs/6014_judge_P2A_Y1v3_t3b_20260917.status; orch1_20260817/runner/Q_FAST/logs/6014_judge_P2A_Y1v3_t3b_20260917.log | 262, 264 |
| 6015 | orch1_20260817/runner/Q_V2/logs/6015_judge_P2A_Y1v3_t3b_20260720.status; orch1_20260817/runner/Q_V2/logs/6015_judge_P2A_Y1v3_t3b_20260720.log | 264 |
| 6638 | orch1_20260817/runner/Q_V1/logs/6638_judge_WIN_Y1v4_t3_20260917.log; orch1_20260817/runner/Q_V1/logs/6638_judge_WIN_Y1v4_t3_20260917.status | 274 |
| 6639 | orch1_20260817/runner/Q_FAST/logs/6639_judge_WIN_Y1v4_t3_20260720.log; orch1_20260817/runner/Q_FAST/logs/6639_judge_WIN_Y1v4_t3_20260720.status | 274 |
| 6702 | orch1_20260817/runner/Q_FAST/logs/6702_judge_l0b_Y1.status; orch1_20260817/runner/Q_FAST/logs/6702_judge_l0b_Y1.log | 277 |
| 6703 | orch1_20260817/runner/Q_HEAVY/logs/6703_judge_l0b_Y1_20260720.log; orch1_20260817/runner/Q_HEAVY/logs/6703_judge_l0b_Y1_20260720.status | 277 |

## 8. Interfaces: who reads Y1, and how

| reader | what it reads | how | source |
|---|---|---|---|
| BOOKLEAN (prod_BOOKLEAN_v2.py) | the code of prod_Y1_v3 (an import) | drive_db2_BOOKLEAN_anyday_v1.py imports prod_Y1_v3: NOT the edition in force (prod_Y1_v4.py); which of its functions it calls is not checked here |  grep of drive_db2_BOOKLEAN_anyday_v1.py |
| PREP_Y1V2_D (prod_Y1_v2.py) | the code of prod_Y1_v2 (an import) | rows_Y1v2_v1.py imports prod_Y1_v2: NOT the edition in force (prod_Y1_v4.py); which of its functions it calls is not checked here |  grep of rows_Y1v2_v1.py |
| PREP_Y1V2_DM1 (prod_Y1_v2.py) | the code of prod_Y1_v2 (an import) | rows_Y1v2_v1.py imports prod_Y1_v2: NOT the edition in force (prod_Y1_v4.py); which of its functions it calls is not checked here |  grep of rows_Y1v2_v1.py |
| Y2 (prod_Y2_v4.py) | the code of prod_Y1_v4 (an import) | drive_day_Y2_v4.py imports prod_Y1_v4: the edition in force |  grep of drive_day_Y2_v4.py |
| Y2 (prod_Y2_v4.py) | the code of prod_Y1_v4 (an import) | prod_Y2_v4.py imports prod_Y1_v4: the edition in force |  grep of prod_Y2_v4.py |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- Name only, no import line (a docstring, a comment or a string; nothing read through it): the edition or driver of PREP_Y1V2_D, PREP_Y1V2_DM1, Y2 names prod_Y1_v1, prod_Y1_v2, prod_Y1_v3.
- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming Y1: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading Y1's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). Y1's driver: work_WIN/drive_day_Y1_v4.py 9bba43dfcdf778cd, arguments '{D}', packs style script, MEM 16,200 MB (V23 row Y1).
- The editions of Y1 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_Y1_v1.py | cf844f7219c636f5 | 2026-10-05T01:13:25Z | older |
| code/prod_Y1_v2.py | 3f786fafa094e138 | 2026-10-05T06:07:57Z | older |
| code/prod_Y1_v3.py | e2fe1e85adf05f39 | 2026-10-05T09:24:21Z | older |
| code/prod_Y1_v4.py | cefddf0d25996312 | 2026-10-05T13:49:28Z | in force (V23) |

- The days, from each day folder's parts/Y1.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | Y1.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | not built | - | - | - | - | - | - | yes |
| 20260707 | 20260707_r3 | not built | - | - | - | - | - | - | yes |
| 20260708 | 20260708_r3 | not built | - | - | - | - | - | - | yes |
| 20260709 | 20260709_r3 | not built | - | - | - | - | - | - | yes |
| 20260710 | 20260710_r3 | not built | - | - | - | - | - | - | yes |
| 20260711 | 20260711_r3 | not built | - | - | - | - | - | - | yes |
| 20260712 | 20260712_r3 | not built | - | - | - | - | - | - | yes |
| 20260713 | 20260713_r3 | not built | - | - | - | - | - | - | yes |
| 20260714 | 20260714_r3 | not built | - | - | - | - | - | - | yes |
| 20260715 | 20260715_r3 | not built | - | - | - | - | - | - | yes |
| 20260716 | 20260716_r3 | not built | - | - | - | - | - | - | yes |
| 20260717 | 20260717_r3 | not built | - | - | - | - | - | - | yes |
| 20260718 | 20260718_r3 | not built | - | - | - | - | - | - | yes |
| 20260719 | 20260719_r3 | not built | - | - | - | - | - | - | yes |
| 20260720 | 20260720_r3 | prod_Y1_v4.py | 7,784 | 21 | 041448ce76260e0b | 6cb951b6519b2232 | EQUAL | 2026-10-05T14:40:21Z | yes |
| 20260721 | 20260721_r5 | prod_Y1_v4.py | 6,916 | 23 | 40815a578ac1816a | 7af7ff4a4b46db88 | NO_T5 | 2026-10-05T21:14:48Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_Y1_v4.py | 14,980 | 31 | 613fa9c9bb0cbd92 | d7cee1dc0c4c7aac | EQUAL | 2026-10-05T14:36:29Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. Y1's baseline rows (what the push check will read)

The rows Y1 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| Y1 architecture V1 | registers/ARCH_Y1_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | Y1's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing Y1 | the registers it names | - | - |
| Y1 card V8 | registers/CARD_Y1_V8.md | 2a6424413715863b | 2026-10-05T14:45:04Z | T2 (edges_check_v14 --card) | card part 5 | Y1's definition, five parts | before reading or changing Y1 | - | - | - |
| Y1 settings V2 | registers/SETTINGS_Y1_V2.tsv | dc0df70d1250356f | 2026-10-05T09:23:22Z | T1, T2 | card part 5 | the settings as data | read by code/prod_Y1_v4.py | - | - | - |
| Y1 edges V5 | registers/EDGES_Y1_V5.tsv | 17ead2ff885ae456 | 2026-10-05T13:49:03Z | T2 | card part 5 | the 54 edge cases as data | T1 and T2 | - | - | - |
| Y1 oracle_Y1_v1.py | code/oracle_Y1_v1.py | 458e85e5bfcc0f66 | 2026-10-05T01:06:31Z | - | - | oracle_Y1_v1.py (the JUDGE lane F, 5 Oct 2026). PAPER F258. STEP 3 (test): THE INDEPENDENT READING OF Y1 fire_outcome, w | not named by the card in force or V23 | - | - | - |
| Y1 oracle_Y1_v2.py | code/oracle_Y1_v2.py | ce1417791d1f6b98 | 2026-10-05T02:08:44Z | - | - | oracle_Y1_v2.py (the JUDGE lane F, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (458e85e5bfcc0f66) with one fault foun | not named by the card in force or V23 | - | - | - |
| Y1 oracle_Y1_v3.py | code/oracle_Y1_v3.py | 03a5ed32ac95856e | 2026-10-05T02:17:25Z | - | - | oracle_Y1_v3.py (the JUDGE lane F, 5 Oct 2026). PAPER F258. EDITION 3 = edition 2 (ce1417791d1f6b98) reading the plant i | not named by the card in force or V23 | - | - | - |
| Y1 oracle_Y1_v4.py | code/oracle_Y1_v4.py | a75e132ba352323a | 2026-10-05T06:07:57Z | - | - | oracle_Y1_v4.py (the JUDGE lane FL, 5 Oct 2026). PAPER F258. EDITION 4 = oracle_Y1_v3.py on the owner's fire-list ruling | not named by the card in force or V23 | - | - | - |
| Y1 oracle_Y1_v5.py | code/oracle_Y1_v5.py | 89e178206908d559 | 2026-10-05T09:24:21Z | named in card part 5 | card part 5, lines 235, 241, 261, 271 | oracle_Y1_v5.py (P2A, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 5 = oracle_Y1_v4.py on the owner's ruling 5 of 5  | the tests of card part 5 | - | - | - |
| Y1 prod_Y1_v1.py | code/prod_Y1_v1.py | cf844f7219c636f5 | 2026-10-05T01:13:25Z | - | - | prod_Y1_v1.py (the JUDGE lane F, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF Y1 fire_outcome, written from  | history; never for a new build | - | - | - |
| Y1 prod_Y1_v2.py | code/prod_Y1_v2.py | 3f786fafa094e138 | 2026-10-05T06:07:57Z | - | - | prod_Y1_v2.py (the JUDGE lane FL, 5 Oct 2026). PAPER F258. EDITION 2 = prod_Y1_v1.py (the JUDGE lane F) on the owner's f | history; never for a new build | - | - | - |
| Y1 prod_Y1_v3.py | code/prod_Y1_v3.py | e2fe1e85adf05f39 | 2026-10-05T09:24:21Z | - | - | prod_Y1_v3.py (P2A, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = prod_Y1_v2.py (3f786fafa094e138) on the owner's | history; never for a new build | - | - | - |
| Y1 prod_Y1_v4.py | code/prod_Y1_v4.py | cefddf0d25996312 | 2026-10-05T13:49:28Z | T1 to T5 (card part 5) | card part 5, lines 230 on | prod_Y1_v4.py (WIN, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 4 = prod_Y1_v3.py (e2fe1e85adf05f39) on THE FIRE ID | the edition in force (L0B_EDITIONS_V23) | - | - | paths_v1, prod_reader_book_ticker_v2, prod_reader_fire_list_v1, prod_reader_quotes_v2, prod_stamper_v2 |
| Y1 prove_Y1_v1.py | code/prove_Y1_v1.py | d4e8e3e5fdc95c99 | 2026-10-05T01:13:25Z | - | - | prove_Y1_v1.py (the JUDGE lane F, 5 Oct 2026). PAPER F258. STEP 3 (test) OF Y1 fire_outcome; a copy of prove_Z1_v1.py (t | not named by the card in force or V23 | - | - | - |
| Y1 prove_Y1_v2.py | code/prove_Y1_v2.py | e29d012ace76ca6f | 2026-10-05T02:08:44Z | - | - | prove_Y1_v2.py (the JUDGE lane F, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (d4e8e3e5fdc95c99) reading oracle_Y1_v2 | not named by the card in force or V23 | - | - | - |
| Y1 prove_Y1_v3.py | code/prove_Y1_v3.py | de1b1ffd3a1e16e4 | 2026-10-05T02:17:25Z | - | - | prove_Y1_v3.py (the JUDGE lane F, 5 Oct 2026). PAPER F258. EDITION 3 = edition 2 (e29d012ace76ca6f) planting with plant_ | not named by the card in force or V23 | - | - | - |
| Y1 prove_Y1_v4.py | code/prove_Y1_v4.py | 937fef61a59eb5a0 | 2026-10-05T06:07:57Z | named in card part 5 | card part 5, lines 243 | prove_Y1_v4.py (the JUDGE lane FL, 5 Oct 2026). PAPER F258. EDITION 4 = prove_Y1_v3.py on the owner's fire-list ruling ( | the tests of card part 5 | - | - | - |
| Y1 prove_Y1_v5.py | code/prove_Y1_v5.py | e569446d1455dbfa | 2026-10-05T06:50:27Z | named in card part 5 | card part 5, lines 248 | prove_Y1_v5.py (the JUDGE lane FL, 5 Oct 2026). PAPER F258. EDITION 5 = prove_Y1_v4.py (937fef61a59eb5a0) with its PASS  | the tests of card part 5 | - | - | - |
| Y1 prove_Y1_v6.py | code/prove_Y1_v6.py | ca035b09118cc3b2 | 2026-10-05T09:24:21Z | named in card part 5 | card part 5, lines 262 | prove_Y1_v6.py (P2A, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 6 = prove_Y1_v5.py for prod_Y1_v3 and oracle_Y1_v5 | the tests of card part 5 | - | - | - |
| Y1 prove_Y1_v7.py | code/prove_Y1_v7.py | d77e34561650ed0e | 2026-10-05T09:39:27Z | - | - | prove_Y1_v7.py (P2A, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 7 = prove_Y1_v6.py (ca035b09118cc3b2) with one fau | not named by the card in force or V23 | - | - | - |
| Y1 prove_Y1_v8.py | code/prove_Y1_v8.py | d7f0b4f5f7078657 | 2026-10-05T13:50:12Z | named in card part 5 | card part 5, lines 241, 272, 273 | prove_Y1_v8.py (WIN, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 8 = prove_Y1_v7.py (its sha16 in CARD_Y1_V6) for p | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_WIN/drive_day_Y1_v4.py 9bba43dfcdf778cd; work_FL/JOB5123.log 6f72a1ecf5597e5f; work_WIN/JOB6638.log a847bca2abaeaa2d; work_WIN/drive_l0b_Y1_v4.py c7c7c5378930d4cf.
The shared pieces it runs on get their rows in the unit's SHARED table: code/paths_v1.py, code/prod_reader_book_ticker_v2.py, code/prod_reader_fire_list_v1.py, code/prod_reader_quotes_v2.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of Y1 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 106 (2026-10-07T13:15:50Z, INSTALL): prod_Y1_v5.py 064a00f34a9677cb; driver ${DATA_DRIVE}/judge_scratch/work_A1E/speed/y/drive_day_Y1_v8.py 4160d76984e71948; card CARD_Y1_V9.md 3270e834274a643a; status IN.

### 11a. Every installed row of Y1, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 39 | 2026-10-07T00:39:53Z | SEED | prod_Y1_v4.py | cefddf0d25996312 | drive_day_Y1_v5.py | 71b6f277a16bcb74 | CARD_Y1_V8.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V27 (DB2, board drv): driver edition, tests 8501 (37-coin root 20 Jul: rc 0, 7,784 rows, 21 coins on the roster, T5 beside, NO_T5) and 8510 (real root: T5 EQUAL 6cb951b6519b2232, rows ef9ae94150ab0b74 = 20260720_r4); WIN's any-day driver (FOR DB2 14:54Z), in place; book_ticker and quotes of D+1 too  ... |
| 106 | 2026-10-07T13:15:50Z | INSTALL | prod_Y1_v5.py | 064a00f34a9677cb | drive_day_Y1_v8.py | 4160d76984e71948 | CARD_Y1_V9.md | IN | INSTALL PASS Y1 prod_Y1_v5.py 064a00f34a9677cb jobs 9006,8937,8941; card CARD_Y1_V9.md 3270e834274a643a | A1E SPEED: 21 Jul r7 was 83.2 s, cpu 30.8, peak 10,063 MB; job 8912: 0.60 s, cpu 0.48, peak 111 MB; T5 bodies EQUAL 20 Jul r7 ef9ae94150ab0b74, 21 Jul r7 015d88157b0751af; code edition 5 (CARD_Y1_V9: memory only) cuts PREP_Y1V2_D and DM1 misses from 12,518 to 9,163 MB (21 Jul), pickles byte for byte ... |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_Y1_v1.py | cf844f7219c636f5 | never | prod_Y1_v1.py (the JUDGE lane F, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF Y1 fire_outcome, written from its card |
| prod_Y1_v2.py | 3f786fafa094e138 | never | prod_Y1_v2.py (the JUDGE lane FL, 5 Oct 2026). PAPER F258. EDITION 2 = prod_Y1_v1.py (the JUDGE lane F) on the owner's fire-list ruling (5 Oct |
| prod_Y1_v3.py | e2fe1e85adf05f39 | never | prod_Y1_v3.py (P2A, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = prod_Y1_v2.py (3f786fafa094e138) on the owner's ruling 5 of 5 Oct 2026 08:50Z (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100; DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52), |
| prod_Y1_v4.py | cefddf0d25996312 | 39 | prod_Y1_v4.py (WIN, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 4 = prod_Y1_v3.py (e2fe1e85adf05f39) on THE FIRE ID FORM, from |
| prod_Y1_v5.py | 064a00f34a9677cb | 106 | prod_Y1_v5.py (A1E for the JUDGE, 7 Oct 2026, PAPER F258; SPEED spE, FOR A1E 11:41:44Z: PREP_Y1V2_D peaks 9.6 to 12.5 GB). DRAFT. EDITION 5 = |

A new edition of Y1 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
