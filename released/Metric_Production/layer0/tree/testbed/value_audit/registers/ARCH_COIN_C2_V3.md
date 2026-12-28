# COIN_C2 coin_wave: the architecture document (edition 3)

Edition 3 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_COIN_C2_V2.md d9854689dc11d12b with ONLY section 11 added (every edition of COIN_C2, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.


**Edition 2 of this document (ARC, 6 Oct 2026, board im and ad).** It names the import-only edition code/prod_COIN_C2_v5.py 33504a5016fc758c in section 0 (edition 1 of this document, registers/ARCH_COIN_C2_V1.md ef5b599f09e3e08d, named code/prod_COIN_C2_v2.py 8ddfb95274f4afee; the rebuild's register then named prod_COIN_C2_v3, A1E's edition on A1 v2). That edition changes only how COIN_C2 loads other producers: A1, E2, C13 through the loader, LEVELS pinned to edition 4 as ruled; every rule, value and name is edition 3's, proven byte-equal on 20 and 21 Jul (job 8687). Sections 1 to 10 below are edition 1's text unchanged; their card line numbers point to the card edition 1 named (a gap, written). As implemented on 6 Oct 2026.

## 0. In force once installed: the import-only edition with the ruled LEVELS pin (board im, THE FAST PATH; job 8687 PASS)

| piece | file | sha16 |
|---|---|---|
| card (edition 6, 291 lines) | registers/CARD_COIN_C2_V6.md | 99085d10b85093fd |
| settings | none (the row names none) | - |
| edge cases | registers/EDGES_COIN_C2_V1.tsv | 45d4c9e73e53e2f1 |
| producer | code/prod_COIN_C2_v5.py | 33504a5016fc758c |
| the ruled pin | code/prod_LEVELS_v4.py (registers/GUARD_PINS_RULED_V1.tsv da19d97825450f33) | a0ffb5c1a6cfcc45 |
| the one loader | code/edition_loader_v1.py | 175ef84d1e97c41a |
| the list of its names (44) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 1139 to 1182 | f0d591017d6df718 |
| day driver | work_ARC/im_ed/drivers/drive_l0b_COIN_C2_v5_anyday.py | 45b155ba1ad47971 |

Its pass: the card's line 'INSTALL PASS COIN_C2 prod_COIN_C2_v5.py 33504a5016fc758c IMPORT FAST PATH PASS jobs 8687'.

## 1. What it is (card part 1, lines 7 to 69)

| question | card lines |
|---|---|
| What it is | 9 to 10 |
| What it is used for | 11 to 12 |
| How to read it | 13 to 22 |
| Who reads it today, and by what rule | 23 to 32 |
| The five decisions | 33 to 42 |
| The settings | 43 to 63 |
| The scale and the limits | 64 to 69 |

## 2. The metrics: 44 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 105 to 141). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_COIN_C2_V1.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/COIN_C2.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 1139 | 47 | 11, 19, 29, 62 | 79, 86, 99, 107, 111, 124, 125, 128, 129, 132 | N1 N1a N1b N1c N1e N1j N1k N2 N3a N3b N3d N5a N5b N7 N8a N8c E1 E17 E26 E32 E33 E34 (22) | 60 s / 60 s | YES | c2_liq_long_usd, c2_liq_long_usd_f | yes |
| S02 | 1140 | 48 | 11, 29, 37, 67 | 78, 86, 99, 107, 115, 117, 122, 125, 128, 129, 132 | N1 N1a N1b N1c N1d N1e N1f N1i N1j N1k N1l N2 N3a N3b N3c N3d N3e N4a N4c N4d N4e N5a N5b N5d N7 N8a N8c E1 E2 E7 E8 E9 E10 E11 E12 E13 E17 E18 E24 E26 E27 E28 E29 E30 E31 E32 E33 E34 (48) | 60 s / 60 s | NO | c2_long_wave_now, c2_long_wave_now_f | yes |
| S02.few_off | 1141 | 48 | 11, 29, 37, 67 | 78, 86, 99, 107, 115, 117, 122, 125, 128, 129, 132, 138 | N1j N1k E26 (3) | 60 s / 60 s | NO | - | yes |
| S02.oi_share_off | 1142 | 48 | 11, 29, 37, 67 | 78, 86, 99, 107, 115, 117, 122, 125, 128, 129, 132, 135, 140 | N1k N1l N3b N7 E27 E28 (6) | 60 s / 60 s | NO | - | yes |
| S03 | 1143 | 49 | 11, 28, 29, 37, 40, 68 | 86, 99, 115, 118, 125, 127, 128, 129 | N1 N1a N1c N1d N1e N1h N1j N2 N3a N3b N3c N3d N3e N4a N4c N4d N4e N5a N5b N5c N5d N6 N8a E1 E2 E3 E4 E5 E6 E7 E10 E11 E12 E13 E14 E15 E16 E24 E26 E27 (40) | 60 s / 60 s | YES | c2_long_min_since_wave, c2_long_min_since_wave_f | yes |
| S03.coverage | 1144 | 49 | 11, 28, 29, 37, 40, 68 | 86, 99, 114, 115, 118, 125, 127, 128, 129 | N1 N1a N2 N4a N4c N4e E7 (7) | 60 s / 60 s | NO | - | yes |
| S03.few_off | 1145 | 49 | 11, 28, 29, 37, 40, 68 | 86, 99, 115, 118, 125, 127, 128, 129, 132, 138 | N1j N4c E26 (3) | 60 s / 60 s | YES | - | yes |
| S03.oi_share_off | 1146 | 49 | 11, 28, 29, 37, 40, 68 | 86, 99, 115, 118, 125, 127, 128, 129, 132, 135, 140 | E27 (1) | 60 s / 60 s | YES | - | yes |
| S04 | 1147 | 50 | 11, 29 | 86, 99, 115, 119, 125, 127, 128, 129 | N1 N1a N1b N1c N1e N2 N3a N3b N3c N3d N4a N4c N4d N4e N5a N5b N5c N5d N6 N8a N8c E1 E2 E3 E4 E5 E6 E7 E8 E9 E10 E11 E12 E13 E14 E15 E16 E17 E26 E27 E32 (41) | 60 s / 60 s | YES | c2_long_wave_min_15m, c2_long_wave_min_15m_f | yes |
| S04.coverage | 1148 | 50 | 11, 29 | 86, 99, 114, 115, 119, 125, 127, 128, 129 | none (0) | 60 s / 60 s | NO | - | yes |
| S04.few_off | 1149 | 50 | 11, 29 | 86, 99, 115, 119, 125, 127, 128, 129, 132, 138 | E26 (1) | 60 s / 60 s | YES | - | yes |
| S04.oi_share_off | 1150 | 50 | 11, 29 | 86, 99, 115, 119, 125, 127, 128, 129, 132, 135, 140 | E27 (1) | 60 s / 60 s | YES | - | yes |
| S05 | 1151 | 51 | 11, 29 | 77, 86, 99, 115, 121, 125, 127, 128, 129 | N1 N1a N1e N1f N1g N1h N1j N2 N3b N3c N3d N4a N4b N4c N4d N4e N6 N8b E1 E2 E3 E4 E5 E6 E7 E10 E11 E12 E13 E14 E15 E16 E18 E26 (34) | 60 s / 60 s | YES | c2_long_wave_age, c2_long_wave_age_f | yes |
| S05.coverage | 1152 | 51 | 11, 29 | 77, 86, 99, 114, 115, 121, 125, 127, 128, 129 | N1a N2 N6 E6 (4) | 60 s / 60 s | NO | - | yes |
| S05.few_off | 1153 | 51 | 11, 29 | 77, 86, 99, 115, 121, 125, 127, 128, 129, 132, 138 | E26 (1) | 60 s / 60 s | YES | - | yes |
| S05.oi_share_off | 1154 | 51 | 11, 29 | 77, 86, 99, 115, 121, 125, 127, 128, 129, 132, 135, 140 | none (0) | 60 s / 60 s | YES | - | yes |
| S06 | 1155 | 52 | 11, 28, 29, 39, 68 | 77, 86, 99, 115, 123, 124, 125, 126, 128, 129 | N1 N1a N1e N1f N1g N1h N1i N1j N1l N2 N3b N4a N4b N4d N4e N6 N8b E1 E2 E3 E4 E5 E7 E8 E11 E12 E13 E14 E15 E16 E18 E19 E20 E21 E22 E23 E26 E30 E31 E33 (40) | 60 s / 60 s | YES | c2_long_oi_chg_share, c2_long_oi_chg_share_f | yes |
| S06.few_off | 1156 | 52 | 11, 28, 29, 39, 68 | 77, 86, 99, 115, 123, 124, 125, 126, 128, 129, 132, 138 | E26 (1) | 60 s / 60 s | YES | - | yes |
| S06.oi_share_off | 1157 | 52 | 11, 28, 29, 39, 68 | 77, 86, 99, 115, 123, 124, 125, 126, 128, 129, 132, 135, 140 | none (0) | 60 s / 60 s | YES | - | yes |
| S07 | 1158 | 53 | 11, 29 | 86, 99, 115, 124, 125, 126, 128, 129 | N1 N1a N1e N1f N1g N1h N1i N1l N2 N3b N4a N4b N6 N8b E1 E4 E5 E8 E11 E13 E14 E18 E19 E20 E21 E22 E23 E26 E31 E34 (30) | 60 s / 60 s | YES | c2_long_oi_chg_usd, c2_long_oi_chg_usd_f | yes |
| S07.few_off | 1159 | 53 | 11, 29 | 86, 99, 115, 124, 125, 126, 128, 129, 132, 138 | E26 (1) | 60 s / 60 s | YES | - | yes |
| S07.oi_share_off | 1160 | 53 | 11, 29 | 86, 99, 115, 124, 125, 126, 128, 129, 132, 135, 140 | none (0) | 60 s / 60 s | YES | - | yes |
| S08 | 1161 | 54 | 11, 19, 29, 43, 62 | 76, 80, 86, 99, 107, 111, 112, 125, 128, 129 | N2 N3e E1 E24 E25 (5) | 60 s / 60 s | YES | c2_liq_short_usd, c2_liq_short_usd_f | yes |
| S09 | 1162 | 55 | 11, 29, 37, 43, 62, 67 | 76, 80, 86, 99, 107, 111, 112, 115, 117, 128, 129, 140 | N1c N1j N1k N2 N3e E1 E24 E25 (8) | 60 s / 60 s | NO | c2_short_wave_now, c2_short_wave_now_f | yes |
| S09.few_off | 1163 | 55 | 11, 29, 37, 43, 62, 67 | 76, 80, 86, 99, 107, 111, 112, 115, 117, 128, 129, 132, 138, 140 | none (0) | 60 s / 60 s | NO | - | yes |
| S09.oi_share_off | 1164 | 55 | 11, 29, 37, 43, 62, 67 | 76, 80, 86, 99, 107, 111, 112, 115, 117, 128, 129, 132, 135, 140 | none (0) | 60 s / 60 s | NO | - | yes |
| S10 | 1165 | 56 | 11, 29, 37, 40, 68 | 86, 99, 115, 118, 127, 128, 129 | N3e E1 E24 (3) | 60 s / 60 s | YES | c2_short_min_since_wave, c2_short_min_since_wave_f | yes |
| S10.coverage | 1166 | 56 | 11, 29, 37, 40, 68 | 86, 99, 114, 115, 118, 127, 128, 129 | none (0) | 60 s / 60 s | NO | - | yes |
| S10.few_off | 1167 | 56 | 11, 29, 37, 40, 68 | 86, 99, 115, 118, 127, 128, 129, 132, 138 | none (0) | 60 s / 60 s | YES | - | yes |
| S10.oi_share_off | 1168 | 56 | 11, 29, 37, 40, 68 | 86, 99, 115, 118, 127, 128, 129, 132, 135, 140 | none (0) | 60 s / 60 s | YES | - | yes |
| S11 | 1169 | 57 | 11, 29 | 86, 99, 115, 119, 127, 128, 129 | N3e E1 E24 E25 (4) | 60 s / 60 s | YES | c2_short_wave_min_15m, c2_short_wave_min_15m_f | yes |
| S11.coverage | 1170 | 57 | 11, 29 | 86, 99, 114, 115, 119, 127, 128, 129 | none (0) | 60 s / 60 s | NO | - | yes |
| S11.few_off | 1171 | 57 | 11, 29 | 86, 99, 115, 119, 127, 128, 129, 132, 138 | none (0) | 60 s / 60 s | YES | - | yes |
| S11.oi_share_off | 1172 | 57 | 11, 29 | 86, 99, 115, 119, 127, 128, 129, 132, 135, 140 | none (0) | 60 s / 60 s | YES | - | yes |
| S12 | 1173 | 58 | 11, 29 | 86, 99, 115, 121, 127, 128, 129 | N3e E1 E24 (3) | 60 s / 60 s | YES | c2_short_wave_age, c2_short_wave_age_f | yes |
| S12.coverage | 1174 | 58 | 11, 29 | 86, 99, 114, 115, 121, 127, 128, 129 | none (0) | 60 s / 60 s | NO | - | yes |
| S12.few_off | 1175 | 58 | 11, 29 | 86, 99, 115, 121, 127, 128, 129, 132, 138 | none (0) | 60 s / 60 s | YES | - | yes |
| S12.oi_share_off | 1176 | 58 | 11, 29 | 86, 99, 115, 121, 127, 128, 129, 132, 135, 140 | none (0) | 60 s / 60 s | YES | - | yes |
| S13 | 1177 | 59 | 11, 29, 39, 68 | 86, 99, 115, 123, 125, 126, 128, 129 | E1 E24 (2) | 60 s / 60 s | YES | c2_short_oi_chg_share, c2_short_oi_chg_share_f | yes |
| S13.few_off | 1178 | 59 | 11, 29, 39, 68 | 86, 99, 115, 123, 125, 126, 128, 129, 132, 138 | none (0) | 60 s / 60 s | YES | - | yes |
| S13.oi_share_off | 1179 | 59 | 11, 29, 39, 68 | 86, 99, 115, 123, 125, 126, 128, 129, 132, 135, 140 | none (0) | 60 s / 60 s | YES | - | yes |
| S14 | 1180 | 60 | 11, 29 | 86, 99, 115, 124, 125, 126, 128, 129 | E1 E24 (2) | 60 s / 60 s | YES | c2_short_oi_chg_usd, c2_short_oi_chg_usd_f | yes |
| S14.few_off | 1181 | 60 | 11, 29 | 86, 99, 115, 124, 125, 126, 128, 129, 132, 138 | none (0) | 60 s / 60 s | YES | - | yes |
| S14.oi_share_off | 1182 | 60 | 11, 29 | 86, 99, 115, 124, 125, 126, 128, 129, 132, 135, 140 | none (0) | 60 s / 60 s | YES | - | yes |

Notes, each with its source:
- 44 of the 44 register names are built on 21 Jul.
- Fifths NO (register column fifths): 12 names: S02, S02.few_off, S02.oi_share_off, S03.coverage, S04.coverage, S05.coverage, S09, S09.few_off, S09.oi_share_off, S10.coverage, S11.coverage, S12.coverage.
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 70 to 104)

- Part 2's headings: **Inputs** line 72; **Outputs** line 86.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_COIN_C2_v2.py): prod_A1_v1 (NOT the edition in force: prod_A1_v2.py); prod_C13_v1 (NOT the edition in force: prod_C13_v2.py); prod_COIN_C2_v1 (NOT the edition in force: prod_COIN_C2_v2.py); prod_E2_v1 (the edition in force); prod_LEVELS_v1 (NOT the edition in force: prod_LEVELS_v8.py); prod_LEVELS_v4 (NOT the edition in force: prod_LEVELS_v8.py); prod_stamper_v2.
- Its driver work_DB2/drivers_v2/drive_l0b_COIN_C2_v2_anyday.py (sha16 on disk 23813464f8a01564) names: prod_A1_v1 (NOT the edition in force: prod_A1_v2.py); prod_COIN_C2_v2 (the edition in force); prod_E2_v1 (the edition in force).
- Code of code/ it imports: paths_v1.py e76599a8904cc60c, prod_A1_v1.py a3a48073381fae4a, prod_C13_v1.py 87efdabe7b3d443a, prod_E2_v1.py b4a4448d6add1351, prod_LEVELS_v4.py a0ffb5c1a6cfcc45.
- Settings files its code names: SETTINGS_COIN_C2_V1.tsv, SETTINGS_LEVELS_V4.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/COIN_C2.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 7030 | - |
| driver | drive_l0b_COIN_C2_v2_anyday.py | 23813464f8a01564 |
| driver | day_build_v30.py | 8ffa5df3558da5a6 |
| edition | prod_COIN_C2_v2.py | 8ddfb95274f4afee |
| settings | - | - |
| links | links_COIN_C2_7030_r2 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 70 to 104)

- Part 2's output lines: **Outputs** line 86.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): COIN_C2.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/COIN_C2.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/COIN_C2.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/COIN_C2.manifest.tsv of each day folder: 3,168,000 rows, 44 names, 50 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721; 3,041,280 rows, 44 names, 48 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming COIN_C2: 78, 176, 263, 331, 409, 593, 594, 595, 596.

## 5. How it is computed (card part 3, lines 105 to 141)

- Part 3's headings: **Source.** line 107; **Processing.** line 109; **Open choices** line 134.
- In the code: 70 lines marked '# M:' (70 different names) in code/prod_COIN_C2_v2.py (grep).
- Lines of the card holding the word OPEN: 112, 123, 128, 129.

## 6. Edge cases (card part 4, lines 142 to 222; registers/EDGES_COIN_C2_V1.tsv 45d4c9e73e53e2f1)

- 67 cases in EDGES_COIN_C2_V1.tsv: 33 shared input cases (N ids) and 34 own cases (E ids).
- Part 4's headings: **Shared: the input cases of a producer built on others** line 146; **COIN_C2's own cases** line 184.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 223 to 267)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 227 | "each case planted as real files (code/plant_CO2_v1.py: A1's liquidation and trades files, E2's ticker files, C13's trade rows) and run through prod_COIN_C2_v2: day() at m, or at() at a fire; A1, E2 an" |
| T2 Two readings | 228 | "each case through the independent reading code/oracle_COIN_C2_v1.py (written from this card; A1's, E2's and C13's values from their own readings oracle_A1_v1, oracle_E2_v1 and oracle_C13_v2 of the sam" |
| Breaks | 229 | "one rule changed in memory, the cases it touches run again: the floor strictly over (rule 4); the window 16 minutes (rule 7); an unjudged minute taken as a wave minute (rule 5); D's floor for D-1's mi" |
| T3 Real day | 230 | "20260917 and 20260720 (on the runner): every setting and variant of every coin of the day's roster (--coins ALL) at every minute end against the independent reading run on the same day's input rows (A" |
| T3 Floors (rule 3) | 231 | "20260917 and 20260720: t3floor_C2_v1.py: the producer's floors of D-1 and D (levels_day, LEVELS v4's own call) against a recompute apart (A1's own rows of the 14 days before, the third quartile by han" |
| T4 Stamps and empties | 232 | "every row of the day through stamp_rows / the 8 stamps filled; empty never 0; known_at never after as_of" |
| T5 Same bytes | 233 | "day() run twice / the same hash" |
| T6 Levels | 234 | "from T3 / the floors, the coins with a floor and the wave minutes per coin written into the results (part 5c)" |
| T2 | 240 | "edges_check_v14.py --card --selftest (job 5055, oracle_COIN_C2_v2.py e5a5903940113310: edition 1 cead53a76a24ad7e with every plant's world kept across the nine checks, no rule changed): SELFTEST 8 of " |
| T1 | 241 | "prove_COIN_C2_v1.py ae96e8a3289d05f5 on prod_COIN_C2_v1.py 7496f5933282f149 (job 5062, plants_COIN_C2_r1, 8 workers): 67 cases planted (16.5 s), A1, E2 and C13 run underneath on the planted files, LEV" |
| Breaks | 242 | "floor_strict (rule 4): 14 differences in 4 cases; window_16 (rule 7, MEM 15 in the window, the chain and the span): 19 in 8; unjudged_wave (rule 5): 8 in 3; d_floor_for_d1 (rule 3, O2 B, the one floor" |
| T3 | 243 | "20260917, BTC, ETH and ZEC: every setting and variant (44 names) at the 1,440 minute ends against oracle_COIN_C2_v2.real_coin on the same input rows (A1 S08 and S09, E2 S02, C13 S01 and LEVELS's cut r" |
| T4 | 244 | "3,041,280 rows stamped, 0 faults; the stamper refused 2 of 2 planted faults: PASS" |
| T5 | 245 | "day() twice on the input rows and once with no inputs (every input inside): 5fc1e50b1464065f, 5fc1e50b1464065f, 5fc1e50b1464065f: SAME" |
| T6 | 247 | "written into part 1 (above)" |
| T2 | 255 | "edges_check_v14.py e19171305bb52189 --producer COIN_C2 --card CARD_COIN_C2_V3.md --selftest (job 6330, the reading oracle_COIN_C2_v2.py e5a5903940113310): SELFTEST: ALL EXPECTATIONS HOLD; EDGES COIN_C" |
| T1 | 256 | "prove_COIN_C2_v2.py 86ccd1ce830af37a on prod_COIN_C2_v2.py 8ddfb95274f4afee (job 6331, plants_COIN_C2_r2, 8 workers): 67 cases planted (37.0 s), A1, E2 and C13 run underneath on the planted files, LEV" |
| Breaks | 257 | "the five of edition 1 on prod_COIN_C2_v2 (job 6331): floor_strict (rule 4) 14 differences in 4 cases; window_16 (rule 7) 19 in 8; unjudged_wave (rule 5) 8 in 3; d_floor_for_d1 (rule 3, O2 B) 8 in 3; s" |
| T3 17 Sep | 258 | "prove_COIN_C2_v2.py --t3 20260917 --coins ALL (job 6332): every setting and variant (44 names) of the 48 roster coins at the 1,440 minute ends against oracle_COIN_C2_v2.real_coin on the same input row" |
| T3 20 Jul | 259 | "the same on 20260720 (job 6333), the 50 roster coins: 0 differences: PASS" |
| T3 floors | 260 | "t3floor_C2_v1.py 329def7cbf28268c (rule 3): 17 Sep (job 6334): the producer's floors of 16 and 17 Sep (A1.S08.q3, A1.S09.q3 and their min_count 1 cuts, 48 coins each) equal to the recompute apart (A1'" |
| T4 | 261 | "17 Sep 3,041,280 rows stamped, 0 faults; 20 Jul 3,168,000 rows, 0 faults; the stamper refused 2 of 2 planted faults on each day: PASS" |
| T5 | 262 | "17 Sep: day() twice on the input rows and once with every input inside: 771c23a7a6726619, 771c23a7a6726619, 771c23a7a6726619: SAME. 20 Jul: 5ddc2f46b86f1c40 three times: SAME" |
| T6 | 264 | "written into part 1" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 228, 240, 255 |
| code/oracle_COIN_C2_v1.py | cead53a76a24ad7e | 228 |
| code/oracle_COIN_C2_v2.py | e5a5903940113310 | 240, 255 |
| code/plant_CO2_v1.py | 67b8fb5543f2c4f0 | 227 |
| code/prod_COIN_C2_v1.py | 7496f5933282f149 | 241 |
| code/prod_COIN_C2_v2.py | 8ddfb95274f4afee | 256 |
| code/prove_COIN_C2_v1.py | ae96e8a3289d05f5 | 241 |
| code/prove_COIN_C2_v2.py | 86ccd1ce830af37a | 227, 256, 258 |
| code/t3floor_C2_v1.py | NOT IN code/ | 229, 231, 257, 260 |
| work_CO2/JOB5062.log | NOT FOUND under ${DATA_DRIVE}/judge_scratch | 249 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 5055 | orch1_20260817/runner/Q_JUDGE/logs/5055_judge_COIN_C2_edges.log; orch1_20260817/runner/Q_JUDGE/logs/5055_judge_COIN_C2_edges.status | 240 |
| 5062 | orch1_20260817/runner/Q_JUDGE/logs/5062_judge_COIN_C2_t1_breaks_t3.log; orch1_20260817/runner/Q_JUDGE/logs/5062_judge_COIN_C2_t1_breaks_t3.status | 241, 249 |
| 6330 | orch1_20260817/runner/Q_V3/logs/6330_judge_CC2_COIN_C2v2_edges.status; orch1_20260817/runner/Q_V3/logs/6330_judge_CC2_COIN_C2v2_edges.log | 255, 266 |
| 6331 | orch1_20260817/runner/Q_V3/logs/6331_judge_CC2_COIN_C2v2_t1_breaks.log; orch1_20260817/runner/Q_V3/logs/6331_judge_CC2_COIN_C2v2_t1_breaks.status | 256, 257, 266 |
| 6332 | orch1_20260817/runner/Q_BUILD/logs/6332_judge_CC2_COIN_C2v2_t3_20260917.log; orch1_20260817/runner/Q_BUILD/logs/6332_judge_CC2_COIN_C2v2_t3_20260917.status | 258, 266 |
| 6333 | orch1_20260817/runner/Q_FAST/logs/6333_judge_CC2_COIN_C2v2_t3_20260720.status; orch1_20260817/runner/Q_FAST/logs/6333_judge_CC2_COIN_C2v2_t3_20260720.log | 259, 266 |
| 6334 | orch1_20260817/runner/Q_BUILD/logs/6334_judge_CC2_COIN_C2v2_t3floor_20260917.log; orch1_20260817/runner/Q_BUILD/logs/6334_judge_CC2_COIN_C2v2_t3floor_20260917.status | 257, 260, 266 |
| 6335 | orch1_20260817/runner/Q_V1/logs/6335_judge_CC2_COIN_C2v2_t3floor_20260720.status; orch1_20260817/runner/Q_V1/logs/6335_judge_CC2_COIN_C2v2_t3floor_20260720.log | 257, 260, 266 |

## 8. Interfaces: who reads COIN_C2, and how

| reader | what it reads | how | source |
|---|---|---|---|
| PREP_TC4 (prod_TRUTH_COPIES_v2.py) | the code of prod_COIN_C2_v1 (an import) | prod_TRUTH_COPIES_v2.py imports prod_COIN_C2_v1: NOT the edition in force (prod_COIN_C2_v2.py); which of its functions it calls is not checked here |  grep of prod_TRUTH_COPIES_v2.py |
| PREP_TCC1B (prod_COIN_C1B_v1.py) | the code of prod_COIN_C2_v1 (an import) | rows_TCin_v1.py imports prod_COIN_C2_v1: NOT the edition in force (prod_COIN_C2_v2.py); which of its functions it calls is not checked here |  grep of rows_TCin_v1.py |
| PREP_TCC1C3 (prod_COIN_C3_v1.py) | the code of prod_COIN_C2_v1 (an import) | rows_TCin_v1.py imports prod_COIN_C2_v1: NOT the edition in force (prod_COIN_C2_v2.py); which of its functions it calls is not checked here |  grep of rows_TCin_v1.py |
| FIFTHS (prod_FIFTHS_v6.py) | COIN_C2's built part | handed in by the day build | V23 row FIFTHS, column needs: COIN_C2 |
| PREP_TC4 (prod_TRUTH_COPIES_v2.py) | COIN_C2's built part | handed in by the day build | V23 row PREP_TC4, column needs: COIN_C2 |
| TRUTH_COPIES (prod_TRUTH_COPIES_v3.py) | COIN_C2's built part | handed in by the day build | V23 row TRUTH_COPIES, column needs: COIN_C2 |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- Name only, no import line (a docstring, a comment or a string; nothing read through it): the edition or driver of TRUTH_COPIES names prod_COIN_C2_v2.
- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming COIN_C2: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading COIN_C2's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). COIN_C2's driver: work_DB2/drivers_v2/drive_l0b_COIN_C2_v2_anyday.py 23813464f8a01564, arguments '{D} - {PKL}/rows_C2v2_{D}', packs style script, MEM 16,000 MB (V23 row COIN_C2).
- The editions of COIN_C2 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_COIN_C2_v1.py | 7496f5933282f149 | 2026-10-05T03:28:18Z | older |
| code/prod_COIN_C2_v2.py | 8ddfb95274f4afee | 2026-10-05T11:10:31Z | in force (V23) |
| code/prod_COIN_C2_v3.py | f9b571f802d1c08d | 2026-10-06T10:11:42Z | newer, not named by V23 (not in force) |

- The days, from each day folder's parts/COIN_C2.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | COIN_C2.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_COIN_C2_v2.py | 3,168,000 | 50 | cc84f29352457a2c | ed6a4408740939a2 | NO_T5 | 2026-10-05T23:14:51Z | yes |
| 20260707 | 20260707_r3 | prod_COIN_C2_v2.py | 3,168,000 | 50 | dd119da6cdbf3ea5 | 6355ca1791ebf50c | NO_T5 | 2026-10-05T23:14:52Z | yes |
| 20260708 | 20260708_r3 | prod_COIN_C2_v2.py | 3,168,000 | 50 | 025b5521757ede9f | f958c8b5029e438c | NO_T5 | 2026-10-05T23:14:52Z | yes |
| 20260709 | 20260709_r3 | prod_COIN_C2_v2.py | 3,168,000 | 50 | b05a4808f5423254 | 63ce1857cca3151c | NO_T5 | 2026-10-05T23:14:52Z | yes |
| 20260710 | 20260710_r3 | prod_COIN_C2_v2.py | 3,168,000 | 50 | d9755fa45c04169c | 692545efd41716dc | NO_T5 | 2026-10-05T23:14:51Z | yes |
| 20260711 | 20260711_r3 | prod_COIN_C2_v2.py | 3,168,000 | 50 | 7557d0d55baedb30 | 95447d15db950f88 | NO_T5 | 2026-10-05T23:14:48Z | yes |
| 20260712 | 20260712_r3 | prod_COIN_C2_v2.py | 3,168,000 | 50 | 88eb32fe2158461d | 7efdba00e28328b8 | NO_T5 | 2026-10-05T23:14:47Z | yes |
| 20260713 | 20260713_r3 | prod_COIN_C2_v2.py | 3,168,000 | 50 | d5e462bb68c7d10c | be2b24c6bb7b2bbb | NO_T5 | 2026-10-05T23:14:47Z | yes |
| 20260714 | 20260714_r3 | prod_COIN_C2_v2.py | 3,168,000 | 50 | 585d7d1632bb7410 | 93db9200650ee837 | NO_T5 | 2026-10-05T23:14:51Z | yes |
| 20260715 | 20260715_r3 | prod_COIN_C2_v2.py | 3,168,000 | 50 | 0c789896e5d5d0f7 | 8fc93001e56ff6f5 | NO_T5 | 2026-10-05T23:14:52Z | yes |
| 20260716 | 20260716_r3 | prod_COIN_C2_v2.py | 3,168,000 | 50 | 86ddc40b5fcc17c7 | 5b5fabfa280d8192 | NO_T5 | 2026-10-05T23:15:10Z | yes |
| 20260717 | 20260717_r3 | prod_COIN_C2_v2.py | 3,168,000 | 50 | a661e82de75f1a33 | 8dbc778ac781ff52 | NO_T5 | 2026-10-05T23:15:15Z | yes |
| 20260718 | 20260718_r3 | prod_COIN_C2_v2.py | 3,168,000 | 50 | 9b4ab6ef15f38acd | 6ebb822b4c6b0dc9 | NO_T5 | 2026-10-05T23:16:00Z | yes |
| 20260719 | 20260719_r3 | prod_COIN_C2_v2.py | 3,168,000 | 50 | 2bc68434628715e1 | 74b6e648d0aa9690 | NO_T5 | 2026-10-05T23:15:59Z | yes |
| 20260720 | 20260720_r3 | prod_COIN_C2_v2.py | 3,168,000 | 50 | ec79f647eef5aa9b | 5ddc2f46b86f1c40 | NO_T5 | 2026-10-06T00:14:45Z | yes |
| 20260721 | 20260721_r5 | prod_COIN_C2_v2.py | 3,168,000 | 50 | 9cffaa59f64dab17 | b29a6718713539a7 | NO_T5 | 2026-10-06T00:27:47Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_COIN_C2_v2.py | 3,041,280 | 48 | be7396df6b90ef88 | 771c23a7a6726619 | EQUAL | 2026-10-05T12:08:23Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. COIN_C2's baseline rows (what the push check will read)

The rows COIN_C2 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| COIN_C2 architecture V1 | registers/ARCH_COIN_C2_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | COIN_C2's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing COIN_C2 | the registers it names | - | - |
| COIN_C2 card V4 | registers/CARD_COIN_C2_V4.md | ad2d4fb3c4bb0ce9 | 2026-10-05T12:09:21Z | T2 (edges_check_v14 --card) | card part 5 | COIN_C2's definition, five parts | before reading or changing COIN_C2 | - | - | - |
| COIN_C2 settings V1 | registers/SETTINGS_COIN_C2_V1.tsv | 818b68fb1d16208e | 2026-10-05T02:11:19Z | T1, T2 | card part 5 | the settings as data | read by code/prod_COIN_C2_v2.py | - | - | - |
| COIN_C2 edges V1 | registers/EDGES_COIN_C2_V1.tsv | 45d4c9e73e53e2f1 | 2026-10-05T02:08:43Z | T2 | card part 5 | the 67 edge cases as data | T1 and T2 | - | - | - |
| COIN_C2 oracle_COIN_C2_v1.py | code/oracle_COIN_C2_v1.py | cead53a76a24ad7e | 2026-10-05T02:38:05Z | named in card part 5 | card part 5, lines 228 | oracle_COIN_C2_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test): THE INDEPENDENT READING OF COIN_C2 coin_wa | the tests of card part 5 | - | - | - |
| COIN_C2 oracle_COIN_C2_v2.py | code/oracle_COIN_C2_v2.py | e5a5903940113310 | 2026-10-05T03:09:08Z | named in card part 5 | card part 5, lines 240, 255 | oracle_COIN_C2_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (cead53a76a24ad7e) with every plant | the tests of card part 5 | - | - | - |
| COIN_C2 prod_COIN_C2_v1.py | code/prod_COIN_C2_v1.py | 7496f5933282f149 | 2026-10-05T03:28:18Z | - | - | prod_COIN_C2_v1.py (the JUDGE lane, agent CO2b, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF COIN_C2 coin_wa | history; never for a new build | - | - | - |
| COIN_C2 prod_COIN_C2_v2.py | code/prod_COIN_C2_v2.py | 8ddfb95274f4afee | 2026-10-05T11:10:31Z | T1 to T5 (card part 5) | card part 5, lines 223 on | prod_COIN_C2_v2.py (the JUDGE lane, agent CC2, 5 Oct 2026 11:1xZ). PAPER F258. EDITION 2 of the producer = edition 1 | the edition in force (L0B_EDITIONS_V23) | - | - | paths_v1, prod_A1_v1, prod_C13_v1, prod_E2_v1, prod_LEVELS_v4 |
| COIN_C2 prod_COIN_C2_v3.py | code/prod_COIN_C2_v3.py | f9b571f802d1c08d | 2026-10-06T10:11:42Z | - | - | prod_COIN_C2_v3.py (A1E for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 3 = edition 2 (prod_COIN_C2_v2.py 8ddfb95274f4af | not in force (newer than V23's edition) | - | - | - |
| COIN_C2 prove_COIN_C2_v1.py | code/prove_COIN_C2_v1.py | ae96e8a3289d05f5 | 2026-10-05T03:31:54Z | named in card part 5 | card part 5, lines 241 | prove_COIN_C2_v1.py (the JUDGE lane, agent CO2b, 5 Oct 2026). PAPER F258. STEP 3 (test) of COIN_C2 coin_wave: a copy of | the tests of card part 5 | - | - | - |
| COIN_C2 prove_COIN_C2_v2.py | code/prove_COIN_C2_v2.py | 86ccd1ce830af37a | 2026-10-05T11:17:13Z | named in card part 5 | card part 5, lines 227, 256, 258 | prove_COIN_C2_v2.py (the JUDGE lane, agent CC2, 5 Oct 2026 11:2xZ). PAPER F258. EDITION 2 of the prover = prove_COIN_C2_ | the tests of card part 5 | - | - | - |
| COIN_C2 prove_COIN_C2_v3.py | code/prove_COIN_C2_v3.py | bfccf23e4e38cfde | 2026-10-06T10:14:07Z | - | - | prove_COIN_C2_v3.py (A1E for the JUDGE, 6 Oct 2026). PAPER F258. = prove_COIN_C2_v2.py (86ccd1ce830af37a) with ONLY the  | not named by the card in force or V23 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v2/drive_l0b_COIN_C2_v2_anyday.py 23813464f8a01564.
The shared pieces it runs on get their rows in the unit's SHARED table: code/paths_v1.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of COIN_C2 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 168 (2026-10-07T18:01:45Z, INSTALL): prod_COIN_C2_v5.py 33504a5016fc758c; driver ${DATA_DRIVE}/judge_scratch/work_ARC/c2cache/drive_l0b_COIN_C2_v12_anyday.py aa7e1af41f105c9b; card CARD_COIN_C2_V8.md c3a151c768aafad5; status IN.

### 11a. Every installed row of COIN_C2, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 38 | 2026-10-07T00:39:53Z | SEED | prod_COIN_C2_v5.py | 33504a5016fc758c | drive_l0b_COIN_C2_v5_anyday.py | 45b155ba1ad47971 | CARD_COIN_C2_V6.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | CC2's driver with '-' = no recorded T5 (work_DB2/drivers_v2); its pickle for TRUTH_COPIES in the day's pickles folder |
| 101 | 2026-10-07T13:06:51Z | INSTALL | prod_COIN_C2_v5.py | 33504a5016fc758c | drive_l0b_COIN_C2_v8_anyday.py | 66f118fa3fc8a85b | CARD_COIN_C2_V7.md | IN | INSTALL PASS COIN_C2 prod_COIN_C2_v5.py 33504a5016fc758c jobs 8687,8945,8954,8988; card CARD_COIN_C2_V7.md bf2cc750de34ca08 | CC2's driver with '-' = no recorded T5 (work_DB2/drivers_v2); its pickle for TRUTH_COPIES in the day's pickles folder; V spX (ARC 7 Oct): driver edition 8, the inputs from the parts, the LEVELS v4 cache |
| 129 | 2026-10-07T13:29:12Z | INSTALL | prod_COIN_C2_v5.py | 33504a5016fc758c | drive_l0b_COIN_C2_v9_anyday.py | adf5c39c14d377c9 | CARD_COIN_C2_V8.md | IN | INSTALL PASS COIN_C2 prod_COIN_C2_v5.py 33504a5016fc758c jobs 8687,8945,8954,8988,9058; card CARD_COIN_C2_V8.md c3a151c768aafad5 | CC2's driver with '-' = no recorded T5 (work_DB2/drivers_v2); its pickle for TRUTH_COPIES in the day's pickles folder; V spX (ARC 7 Oct): driver edition 8, the inputs from the parts, the LEVELS v4 cache |
| 168 | 2026-10-07T18:01:45Z | INSTALL | prod_COIN_C2_v5.py | 33504a5016fc758c | drive_l0b_COIN_C2_v12_anyday.py | aa7e1af41f105c9b | CARD_COIN_C2_V8.md | IN | INSTALL PASS COIN_C2 prod_COIN_C2_v5.py 33504a5016fc758c jobs 8687,8945,8954,8988,9058; card CARD_COIN_C2_V8.md c3a151c768aafad5 | CC2's driver with '-' = no recorded T5 (work_DB2/drivers_v2); its pickle for TRUTH_COPIES in the day's pickles folder; V spX (ARC 7 Oct): driver edition 8, the inputs from the parts, the LEVELS v4 cache |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_COIN_C2_v1.py | 7496f5933282f149 | never | prod_COIN_C2_v1.py (the JUDGE lane, agent CO2b, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF COIN_C2 coin_wave, written |
| prod_COIN_C2_v2.py | 8ddfb95274f4afee | never | prod_COIN_C2_v2.py (the JUDGE lane, agent CC2, 5 Oct 2026 11:1xZ). PAPER F258. EDITION 2 of the producer = edition 1 |
| prod_COIN_C2_v3.py | f9b571f802d1c08d | never | prod_COIN_C2_v3.py (A1E for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 3 = edition 2 (prod_COIN_C2_v2.py 8ddfb95274f4afee) with ONLY its A1 |
| prod_COIN_C2_v4.py | 5916d414aa18d27f | never | prod_COIN_C2_v4.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 4 = edition 3 (prod_COIN_C2_v3.py f9b571f802d1c08d) with ONLY |
| prod_COIN_C2_v5.py | 33504a5016fc758c | 38, 101, 129, 168 | prod_COIN_C2_v5.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 5 = edition 4 (prod_COIN_C2_v4.py 5916d414aa18d27f) with ONLY |

A new edition of COIN_C2 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
