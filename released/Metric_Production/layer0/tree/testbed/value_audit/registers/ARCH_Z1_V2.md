# Z1 macro_calendar: the architecture document (edition 2)

Edition 2 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_Z1_V1.md 6e6b70a83061ed21 with ONLY section 11 added (every edition of Z1, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.

## 0. In force (registers/L0B_EDITIONS_V23.tsv 1ebab7f340067d30, row Z1)

| piece | file | sha16 |
|---|---|---|
| card (edition 2, 204 lines) | registers/CARD_Z1_V2.md | f50a69285f0c9e05 |
| settings | registers/SETTINGS_Z1_V1.tsv | 662febe8148f43d5 |
| edge cases (45) | registers/EDGES_Z1_V1.tsv | f0fded8962022c07 |
| producer | code/prod_Z1_v1.py | 834a46727580e8b7 |
| the list of its names (39) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 718 to 756 | f0d591017d6df718 |
| day driver | work_DB2/drivers_v1/drive_l0b_Z1_day.py | bd1fce03547181ea |

Kind basic, needs -, status IN, MEM 600 MB, 0.1 s on 20 Jul (V23 row Z1: kind, needs, status, mem_mb, seconds_20jul).

## 1. What it is (card part 1, lines 5 to 55)

| question | card lines |
|---|---|
| What it is | 7 to 8 |
| What it is used for | 9 to 10 |
| How to read it | 11 to 17 |
| Who reads it today, and by what rule | 18 to 23 |
| The five decisions | 24 to 33 |
| The scale and the limits | 34 to 35 |
| The settings | 36 to 55 |

## 2. The metrics: 39 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 90 to 126). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_Z1_V1.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/Z1.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 718 | 40 | 9, 22, 31 | 65, 99, 107 | E1 E2 E3 E5 E6 E7 E8 E9 E14 E15 E17 E18 E20 E21 E23 E24 E25 E26 E28 E29 E30 E31 E32 E36 E37 E38 E40 E41 E42 E43 E45 (31) | 60 s / 60 s | NO | m8_min_to_next@m0, m8_min_to_next | yes |
| S01.noother_off | 719 | 40 | 9, 22, 31 | 65, 83, 99, 107 | E18 (1) | 60 s / 60 s | NO | - | yes |
| S01.ownday_off | 720 | 40 | 9, 22, 31 | 65, 84, 99, 107 | E28 E31 (2) | 60 s / 60 s | NO | - | yes |
| S02 | 721 | 41 | 9, 22 | 65, 99, 100, 103, 107 | E1 E2 E3 E5 E17 E18 E19 E20 E21 E23 E24 E25 E30 E36 E43 E44 E45 (17) | 60 s / 60 s | NO | m8_next_kind@m0, m8_next_kind | yes |
| S02.noother_off | 722 | 41 | 9, 22 | 65, 83, 99, 100, 103, 107 | E17 E18 (2) | 60 s / 60 s | NO | - | yes |
| S02.ownday_off | 723 | 41 | 9, 22 | 65, 84, 99, 100, 103, 107 | none (0) | 60 s / 60 s | NO | - | yes |
| S03 | 724 | 42 | 9, 22 | 65, 100, 107 | E1 E2 E3 E4 E9 E10 E11 E12 E13 E14 E15 E22 E25 E26 E27 E28 E30 E31 E32 E35 E39 E41 (22) | 60 s / 60 s | NO | m8_min_since_last@m0, m8_min_since_last | yes |
| S03.noother_off | 725 | 42 | 9, 22 | 65, 83, 100, 107 | none (0) | 60 s / 60 s | NO | - | yes |
| S03.ownday_off | 726 | 42 | 9, 22 | 65, 84, 100, 107 | none (0) | 60 s / 60 s | NO | - | yes |
| S04 | 727 | 43 | 9, 22 | 65, 100, 107 | E1 E2 E3 E4 E9 E22 E25 E35 (8) | 60 s / 60 s | NO | m8_last_kind@m0, m8_last_kind | yes |
| S04.noother_off | 728 | 43 | 9, 22 | 65, 83, 100, 107 | none (0) | 60 s / 60 s | NO | - | yes |
| S04.ownday_off | 729 | 43 | 9, 22 | 65, 84, 100, 107 | none (0) | 60 s / 60 s | NO | - | yes |
| S05 | 730 | 44 | 9, 22, 28, 30 | 65, 102, 103, 107, 119 | E1 E2 E3 E5 E6 E7 E8 E9 E10 E11 E12 E13 E14 E15 E16 E18 E23 E25 E27 E28 E30 E32 E33 E34 E35 E36 E37 E38 E39 E43 (30) | 60 s / 60 s | NO | m8_window@m0, m8_window | yes |
| S05.noother_off | 731 | 44 | 9, 22, 28, 30 | 65, 83, 102, 103, 107, 119 | E18 (1) | 60 s / 60 s | NO | - | yes |
| S05.ownday_off | 732 | 44 | 9, 22, 28, 30 | 65, 84, 102, 103, 107, 119 | E32 (1) | 60 s / 60 s | NO | - | yes |
| S06 | 733 | 45 | 9, 22 | 65, 101, 107 | E1 E2 E3 E5 E9 E14 E20 E21 E22 E30 E31 (11) | 60 s / 60 s | NO | m8_capped@m0, m8_capped | yes |
| S06.noother_off | 734 | 45 | 9, 22 | 65, 83, 101, 107 | none (0) | 60 s / 60 s | NO | - | yes |
| S06.ownday_off | 735 | 45 | 9, 22 | 65, 84, 101, 107 | E31 (1) | 60 s / 60 s | NO | - | yes |
| S07 | 736 | 46 | 9, 22 | 65, 106, 107 | E1 E2 E3 E28 E29 E31 E32 E41 (8) | 60 s / 60 s | NO | m8_hole@m0, m8_hole | yes |
| S07.noother_off | 737 | 46 | 9, 22 | 65, 83, 106, 107 | none (0) | 60 s / 60 s | NO | - | yes |
| S07.ownday_off | 738 | 46 | 9, 22 | 65, 84, 106, 107 | none (0) | 60 s / 60 s | NO | - | yes |
| S08 | 739 | 47 | 9, 22, 30, 32 | 65, 103, 107 | E1 E2 E3 E5 E6 E9 E13 E14 E15 E16 E17 E25 E43 (13) | 60 s / 60 s | NO | O.macro_event_type | yes |
| S08.noother_off | 740 | 47 | 9, 22, 30, 32 | 65, 83, 103, 107 | E17 (1) | 60 s / 60 s | NO | - | yes |
| S08.ownday_off | 741 | 47 | 9, 22, 30, 32 | 65, 84, 103, 107 | none (0) | 60 s / 60 s | NO | - | yes |
| S09 | 742 | 48 | 9, 22 | 65, 104, 107, 120 | E1 E2 E3 E4 E5 E6 E7 E9 E12 E13 E14 E17 E23 E26 E43 E44 (16) | 60 s / 60 s | NO | O.macro_n_prints_active | yes |
| S09.noother_off | 743 | 48 | 9, 22 | 65, 83, 104, 107, 120 | E17 (1) | 60 s / 60 s | NO | - | yes |
| S09.ownday_off | 744 | 48 | 9, 22 | 65, 84, 104, 107, 120 | none (0) | 60 s / 60 s | NO | - | yes |
| S10 | 745 | 49 | 9, 22, 28 | 65, 105, 107, 119 | E1 E2 E3 E5 E6 E7 E8 E14 E15 E28 E32 (11) | 60 s / 60 s | NO | O.macro_is_pre30 | yes |
| S10.noother_off | 746 | 49 | 9, 22, 28 | 65, 83, 105, 107, 119 | none (0) | 60 s / 60 s | NO | - | yes |
| S10.ownday_off | 747 | 49 | 9, 22, 28 | 65, 84, 105, 107, 119 | none (0) | 60 s / 60 s | NO | - | yes |
| S11 | 748 | 50 | 9, 22, 28 | 65, 105, 107, 119 | E1 E2 E3 E5 E7 E8 E14 E15 E32 E36 E38 (11) | 60 s / 60 s | NO | O.macro_is_pre5 | yes |
| S11.noother_off | 749 | 50 | 9, 22, 28 | 65, 83, 105, 107, 119 | none (0) | 60 s / 60 s | NO | - | yes |
| S11.ownday_off | 750 | 50 | 9, 22, 28 | 65, 84, 105, 107, 119 | none (0) | 60 s / 60 s | NO | - | yes |
| S12 | 751 | 51 | 9, 22, 28 | 65, 105, 107 | E1 E2 E3 E4 E9 E10 E11 E14 E15 E32 E35 E39 (12) | 60 s / 60 s | NO | O.macro_is_post15 | yes |
| S12.noother_off | 752 | 51 | 9, 22, 28 | 65, 83, 105, 107 | none (0) | 60 s / 60 s | NO | - | yes |
| S12.ownday_off | 753 | 51 | 9, 22, 28 | 65, 84, 105, 107 | none (0) | 60 s / 60 s | NO | - | yes |
| S13 | 754 | 52 | 9, 22, 28 | 65, 105, 107 | E1 E2 E3 E9 E10 E11 E12 E13 E14 E27 E32 E33 E34 (13) | 60 s / 60 s | NO | O.macro_is_post60 | yes |
| S13.noother_off | 755 | 52 | 9, 22, 28 | 65, 83, 105, 107 | none (0) | 60 s / 60 s | NO | - | yes |
| S13.ownday_off | 756 | 52 | 9, 22, 28 | 65, 84, 105, 107 | none (0) | 60 s / 60 s | NO | - | yes |

Notes, each with its source:
- 39 of the 39 register names are built on 21 Jul.
- Fifths NO (register column fifths): 39 names: S01, S01.noother_off, S01.ownday_off, S02, S02.noother_off, S02.ownday_off, S03, S03.noother_off, S03.ownday_off, S04, S04.noother_off, S04.ownday_off and 27 more (the table).
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 56 to 89)

- Part 2's headings: **Inputs** line 58; **Outputs** line 65.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_Z1_v1.py): prod_stamper_v2.
- Its driver work_DB2/drivers_v1/drive_l0b_Z1_day.py (sha16 on disk bd1fce03547181ea) names: prod_Z1_v1 (the edition in force).
- Code of code/ it imports: paths_v1.py e76599a8904cc60c, prod_reader_news_v1.py 3686aeac1ae2a21f, prod_stamper_v2.py 3dbca3dc161f813a.
- Settings files its code names: SETTINGS_Z1_V1.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/Z1.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 6129 | - |
| driver | drive_l0b_Z1_day.py | bd1fce03547181ea |
| driver | day_build_v1.py | 9b5d541bf4ee0dbc |
| edition | prod_Z1_v1.py | 834a46727580e8b7 |
| settings | SETTINGS_Z1_V1.tsv | 662febe8148f43d5 |
| marker | news_v1_20260714 | 20238729f8e75d64 |
| marker | news_v1_20260715 | cabab1c4414fc270 |
| marker | news_v1_20260716 | 8b0cbdb26a4ce578 |
| marker | news_v1_20260717 | 7d04f87eecd1da1f |
| marker | news_v1_20260718 | 879267868f604f3f |
| marker | news_v1_20260719 | 6b657253cf6a5fa9 |
| marker | news_v1_20260720 | a79a79f08bbeb01b |
| marker | news_v1_20260721 | 5420a7d71c1e22d7 |
| links | packs_Z1_20260721 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 56 to 89)

- Part 2's output lines: **Outputs** line 65.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): Z1.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/Z1.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/Z1.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/Z1.manifest.tsv of each day folder: 56,160 rows, 39 names, 1 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721, 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming Z1: 170, 201, 257, 573, 574, 575.

## 5. How it is computed (card part 3, lines 90 to 126)

- Part 3's headings: **Source.** line 92; **Processing.** line 96; **Choices no record decides** line 115.
- In the code: 48 lines marked '# M:' (48 different names) in code/prod_Z1_v1.py (grep).
- Lines of the card holding the word OPEN: 3, 54, 97, 99, 101, 102, 104, 105, 106, 107, 109, 115, 116, 117, 118, 119, 120, 121, 122, 123, 124, 125.

## 6. Edge cases (card part 4, lines 127 to 185; registers/EDGES_Z1_V1.tsv f0fded8962022c07)

- 45 cases in EDGES_Z1_V1.tsv: 0 shared input cases (N ids) and 45 own cases (E ids).
- Part 4's headings: **Z1's own cases:** line 149.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 186 to 204)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 190 | "each case planted as files (code/plant_Y_v1.py: the calendar MACROCAL_V2.csv with its funding grid and prints), run through the producer: a minute end through day() at m, a fire through at() / every s" |
| T2 Two readings | 191 | "each case through the independent reading (code/oracle_Z1_v1.py), before building: edges_check_v14.py --card / it equals the hand answer" |
| T3 Real day | 192 | "17 Sep (20260917): every setting and variant at the 1,440 minute ends, against the independent reading run on the raw calendar rows (read apart from the reader) / every value equal, every difference e" |
| T4 Stamps and empties | 193 | "every value of T3 through stamp_rows / the 8 stamps filled; empty never 0; known_at never after as_of" |
| T5 Same bytes | 194 | "the day built twice / the same hash" |
| T6 Levels | 195 | "from T3 / the scale written (part 1)" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 191, 198 |
| code/oracle_Z1_v1.py | 579625e56cc18de3 | 191, 198 |
| code/oracle_Z1_v2.py | 54d1123a047dfee4 | 198 |
| code/plant_Y_v1.py | 63fb71e4e7a2432d | 190 |
| code/prove_Z1_v1.py | e3f66b22e015498e | 199 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 5009 | orch1_20260817/runner/Q_JUDGE/logs/5009_judge_Z1_realday.log; orch1_20260817/runner/Q_JUDGE/logs/5009_judge_Z1_realday.status | 201 |

## 8. Interfaces: who reads Z1, and how

| reader | what it reads | how | source |
|---|---|---|---|
| WORDS (prod_WORDS_v7.py) | Z1's built part | handed in by the day build | V23 row WORDS, column needs: Z1 |
| HEALTH (prod_HEALTH_v5.py) | Z1's built part | handed in by the day build | V23 row HEALTH, column needs: Z1 |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming Z1: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading Z1's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). Z1's driver: work_DB2/drivers_v1/drive_l0b_Z1_day.py bd1fce03547181ea, arguments '{D}', packs style driver_dir, MEM 600 MB (V23 row Z1).
- The editions of Z1 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_Z1_v1.py | 834a46727580e8b7 | 2026-10-04T23:48:02Z | in force (V23) |

- The days, from each day folder's parts/Z1.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | Z1.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_Z1_v1.py | 56,160 | 1 | 9f8ad3fe7f38dca4 | 0a0e2eb696419353 | NO_T5 | 2026-10-05T15:33:17Z | yes |
| 20260707 | 20260707_r3 | prod_Z1_v1.py | 56,160 | 1 | 189e64b701858298 | a90410b1a6d82276 | NO_T5 | 2026-10-05T15:53:09Z | yes |
| 20260708 | 20260708_r3 | prod_Z1_v1.py | 56,160 | 1 | 2bf135d252661260 | 6f16ccd114b33912 | NO_T5 | 2026-10-05T16:10:23Z | yes |
| 20260709 | 20260709_r3 | prod_Z1_v1.py | 56,160 | 1 | fcd8f82e495187e9 | 82373fc8384e8e52 | NO_T5 | 2026-10-05T16:33:46Z | yes |
| 20260710 | 20260710_r3 | prod_Z1_v1.py | 56,160 | 1 | f74dce224385b366 | 80ffe9d966dcf69a | NO_T5 | 2026-10-05T16:47:38Z | yes |
| 20260711 | 20260711_r3 | prod_Z1_v1.py | 56,160 | 1 | 3d862ed4c6a41b63 | f50d0e0ccbc17eb4 | NO_T5 | 2026-10-05T16:25:34Z | yes |
| 20260712 | 20260712_r3 | prod_Z1_v1.py | 56,160 | 1 | 5ab08399dc91e99b | 50176f478dfed2a7 | NO_T5 | 2026-10-05T16:02:07Z | yes |
| 20260713 | 20260713_r3 | prod_Z1_v1.py | 56,160 | 1 | fecf438324b25463 | 154c34228f3b9049 | NO_T5 | 2026-10-05T15:32:31Z | yes |
| 20260714 | 20260714_r3 | prod_Z1_v1.py | 56,160 | 1 | 526bc8b26bdfefde | 71fdad3efc2bff3f | NO_T5 | 2026-10-05T15:17:57Z | yes |
| 20260715 | 20260715_r3 | prod_Z1_v1.py | 56,160 | 1 | 8e165870bab9072e | b16f24a686385697 | NO_T5 | 2026-10-05T15:06:20Z | yes |
| 20260716 | 20260716_r3 | prod_Z1_v1.py | 56,160 | 1 | 7e5920271a997a1e | 9c6957f33d090f54 | NO_T5 | 2026-10-05T14:47:22Z | yes |
| 20260717 | 20260717_r3 | prod_Z1_v1.py | 56,160 | 1 | 900c5dc181e2ff84 | 259a2134d9916218 | NO_T5 | 2026-10-05T14:17:22Z | yes |
| 20260718 | 20260718_r3 | prod_Z1_v1.py | 56,160 | 1 | 121ac27579b114cf | b528ec9509d3b572 | NO_T5 | 2026-10-05T13:56:35Z | yes |
| 20260719 | 20260719_r3 | prod_Z1_v1.py | 56,160 | 1 | e24986b10fb5b00f | 75670e67bdb72f53 | NO_T5 | 2026-10-05T13:52:25Z | yes |
| 20260720 | 20260720_r3 | prod_Z1_v1.py | 56,160 | 1 | 9c1761393ee0c01b | 6da70d0536ac90e4 | NO_T5 | 2026-10-05T07:13:26Z | yes |
| 20260721 | 20260721_r5 | prod_Z1_v1.py | 56,160 | 1 | ce694c5182071638 | 535dfb3b0fe764a6 | NO_T5 | 2026-10-05T10:27:59Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_Z1_v1.py | 56,160 | 1 | 8bbba65c7bc818f8 | 24d688cd92d180c9 | EQUAL | 2026-10-05T06:22:19Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. Z1's baseline rows (what the push check will read)

The rows Z1 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| Z1 architecture V1 | registers/ARCH_Z1_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | Z1's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing Z1 | the registers it names | - | - |
| Z1 card V2 | registers/CARD_Z1_V2.md | f50a69285f0c9e05 | 2026-10-05T01:48:10Z | T2 (edges_check_v14 --card) | card part 5 | Z1's definition, five parts | before reading or changing Z1 | - | - | - |
| Z1 settings V1 | registers/SETTINGS_Z1_V1.tsv | 662febe8148f43d5 | 2026-10-04T23:39:23Z | T1, T2 | card part 5 | the settings as data | read by code/prod_Z1_v1.py | - | - | - |
| Z1 edges V1 | registers/EDGES_Z1_V1.tsv | f0fded8962022c07 | 2026-10-04T23:41:26Z | T2 | card part 5 | the 45 edge cases as data | T1 and T2 | - | - | - |
| Z1 oracle_Z1_v1.py | code/oracle_Z1_v1.py | 579625e56cc18de3 | 2026-10-04T23:42:52Z | named in card part 5 | card part 5, lines 191, 198 | oracle_Z1_v1.py (the JUDGE lane F, 4 Oct 2026). PAPER F258. STEP 3 (test): THE INDEPENDENT READING OF Z1 macro_calendar, | the tests of card part 5 | - | - | - |
| Z1 oracle_Z1_v2.py | code/oracle_Z1_v2.py | 54d1123a047dfee4 | 2026-10-04T23:44:15Z | named in card part 5 | card part 5, lines 198 | oracle_Z1_v2.py (the JUDGE lane F, 4 Oct 2026). PAPER F258. Edition 2 = edition 1 (579625e56cc18de3) with the day of a t | the tests of card part 5 | - | - | - |
| Z1 prod_Z1_v1.py | code/prod_Z1_v1.py | 834a46727580e8b7 | 2026-10-04T23:48:02Z | T1 to T5 (card part 5) | card part 5, lines 186 on | prod_Z1_v1.py (the JUDGE lane F, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF Z1 macro_calendar, written fro | the edition in force (L0B_EDITIONS_V23) | - | - | paths_v1, prod_reader_news_v1, prod_stamper_v2 |
| Z1 prove_Z1_v1.py | code/prove_Z1_v1.py | e3f66b22e015498e | 2026-10-04T23:48:02Z | named in card part 5 | card part 5, lines 199 | prove_Z1_v1.py (the JUDGE lane F, 4 Oct 2026). PAPER F258. STEP 3 (test) OF Z1 macro_calendar; a copy of prove_A1_v2.py  | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v1/drive_l0b_Z1_day.py bd1fce03547181ea.
The shared pieces it runs on get their rows in the unit's SHARED table: code/paths_v1.py, code/prod_reader_news_v1.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of Z1 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 31 (2026-10-07T00:39:53Z, SEED): prod_Z1_v1.py 834a46727580e8b7; driver ${DATA_DRIVE}/judge_scratch/work_DB2/drivers_v1/drive_l0b_Z1_day.py bd1fce03547181ea; card CARD_Z1_V2.md f50a69285f0c9e05; status IN.

### 11a. Every installed row of Z1, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 31 | 2026-10-07T00:39:53Z | SEED | prod_Z1_v1.py | 834a46727580e8b7 | drive_l0b_Z1_day.py | bd1fce03547181ea | CARD_Z1_V2.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | - |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_Z1_v1.py | 834a46727580e8b7 | 31 | prod_Z1_v1.py (the JUDGE lane F, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF Z1 macro_calendar, written from its card |

A new edition of Z1 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
