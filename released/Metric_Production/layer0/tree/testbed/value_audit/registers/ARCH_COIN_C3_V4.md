# COIN_C3 coin_strength: the architecture document (edition 4)

Edition 4 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_COIN_C3_V3.md 0b3cd3014a672ba8 with ONLY section 11 added (every edition of COIN_C3, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.

Edition 2 of this document (E1R for the JUDGE, 6 Oct 2026; FOR ALL 21:41:50Z and FOR E1R 21:49:49Z (N): ARCH_<P>_V<n+1>.md per edition change): section 0 names the import-only edition 4 (d5f716f789cc2d54) and edition 2 (3601aec2613d9751); sections 1 to 10 are edition 1's text and point at card edition 3's lines, which card edition 4 keeps after its new edition-4 paragraph (line 3): re-pointing them is the next edition.

**Edition 3 of this document (CLK for the JUDGE, 7 Oct 2026; FOR CLK 13:48:05Z; the owner, 6 Oct 2026: the architecture document is updated whenever a producer is modified).** It names in section 0 code/prod_COIN_C3_v5.py 82285b19dda34151 (edition 2 of this document, registers/ARCH_COIN_C3_V2.md 7b297ae09ec1ec53, named prod_COIN_C3_v4.py d5f716f789cc2d54) and the card edition 6. The only change: EDITIONS13 (and EDITIONS_C1) is an _Editions object (the named editions, and every edition of that producer with a row of PRODUCER_EDITIONS.tsv, through code/edition_loader_v1.rows()); read_part's banner check is unchanged. Sections 1 on are edition 2's text unchanged.

## 0. In force from the install (CLK's row file work_CLK/speed/install/ROW_COIN_C3_V6.tsv; the edition before: prod_COIN_C3_v4.py d5f716f789cc2d54, row 36)

| piece | file | sha16 |
|---|---|---|
| card (edition 6, 249 lines) | registers/CARD_COIN_C3_V6.md | 457731e44e88010b |
| producer (a cut edition, its own driver) | code/prod_COIN_C3_v5.py | 82285b19dda34151 |

Every other column of the row as row 36 (settings, needs, argv, links, memory). Its pass: the card's line 'INSTALL PASS COIN_C3 prod_COIN_C3_v5.py 82285b19dda34151 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9102'.

## 1. What it is (card part 1, lines 10 to 72)

| question | card lines |
|---|---|
| What it is | 12 to 13 |
| What it is used for | 14 to 15 |
| How to read it | 16 to 23 |
| Who reads it today, and by what rule | 24 to 33 |
| The five decisions | 34 to 43 |
| The settings | 44 to 70 |
| The scale and the limits | 71 to 72 |

## 2. The metrics: 54 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 103 to 132). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_COIN_C3_V1.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/COIN_C3.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 1085 | 48 | 12, 14, 19 | 80, 81, 97, 105, 109, 114, 121, 122, 125 | N1a N1b N1c N1d N1e N2 N3a N3b N5a N5b N8 E1 E2 E3 E6 E7 E12 E13 E14 E15 E16 E17 E18 E19 E20 E21 E22 E23 (28) | 60 s / 60 s | YES | c3_ret_5 | yes |
| S01.quotes_off | 1086 | 48 | 12, 14, 19 | 79, 80, 81, 97, 105, 109, 114, 121, 122, 125 | E21 (1) | 60 s / 60 s | YES | - | yes |
| S02 | 1087 | 49 | 12, 14 | 97, 109, 121 | N1d N4b E1 E2 E3 E4 E17 (7) | 60 s / 60 s | YES | c3_ret_15 | yes |
| S02.quotes_off | 1088 | 49 | 12, 14 | 79, 80, 97, 109, 121, 122, 125 | none (0) | 60 s / 60 s | YES | - | yes |
| S03 | 1089 | 50 | 12, 14 | 97, 109, 121 | N1d N4a N4b E1 E3 E4 E5 E13 (8) | 60 s / 60 s | YES | c3_ret_60 | yes |
| S03.quotes_off | 1090 | 50 | 12, 14 | 79, 80, 97, 109, 121, 122, 125 | none (0) | 60 s / 60 s | YES | - | yes |
| S04 | 1091 | 51 | 12, 14 | 97, 109, 121 | N1b N4a N4b E1 E4 E5 E20 (7) | 60 s / 60 s | YES | c3_ret_240 | yes |
| S04.quotes_off | 1092 | 51 | 12, 14 | 79, 80, 97, 109, 121, 122, 125 | none (0) | 60 s / 60 s | YES | - | yes |
| S05 | 1093 | 52 | 12, 14, 38, 39, 42 | 79, 81, 93, 97, 105, 108, 110, 114, 116, 121, 122, 125, 128 | N1a N1b N1c N1e N2 N5a E1 E6 E7 E11 E12 E14 E16 E17 E21 E22 (16) | 60 s / 60 s | YES | c3_x_btc_5 | yes |
| S05.quotes_off | 1094 | 52 | 12, 14, 38, 39, 42 | 79, 80, 81, 93, 97, 105, 108, 110, 114, 116, 121, 122, 125, 128 | E21 (1) | 60 s / 60 s | YES | - | yes |
| S06 | 1095 | 53 | 12, 14, 38, 39 | 97, 110, 114, 116, 121, 128 | E1 E6 (2) | 60 s / 60 s | YES | c3_x_btc_15 | yes |
| S06.quotes_off | 1096 | 53 | 12, 14, 38, 39 | 79, 80, 97, 110, 114, 116, 121, 122, 125, 128 | none (0) | 60 s / 60 s | YES | - | yes |
| S07 | 1097 | 54 | 12, 14, 28, 29, 38, 39 | 97, 110, 114, 116, 121, 128 | E1 E6 E7 (3) | 60 s / 60 s | YES | c3_x_btc_60 | yes |
| S07.quotes_off | 1098 | 54 | 12, 14, 28, 29, 38, 39 | 79, 80, 97, 110, 114, 116, 121, 122, 125, 128 | none (0) | 60 s / 60 s | YES | - | yes |
| S08 | 1099 | 55 | 12, 14, 38, 39 | 97, 110, 114, 116, 121, 128 | E1 E6 (2) | 60 s / 60 s | YES | c3_x_btc_240 | yes |
| S08.quotes_off | 1100 | 55 | 12, 14, 38, 39 | 79, 80, 97, 110, 114, 116, 121, 122, 125, 128 | none (0) | 60 s / 60 s | YES | - | yes |
| S09 | 1101 | 56 | 12, 14, 38, 39, 42 | 97, 113, 114, 116 | N1a N1c N2 N3a N3b N7 E1 E8 E9 E10 E11 E15 E18 E19 (14) | 60 s / 60 s | YES | c3_x_med_5 | yes |
| S09.cov_off | 1102 | 56 | 12, 14, 38, 39, 42 | 97, 113, 114, 116 | N2 N3a N3b N7 E8 (5) | 60 s / 60 s | YES | - | yes |
| S09.quotes_off | 1103 | 56 | 12, 14, 38, 39, 42 | 79, 80, 97, 113, 114, 116, 122, 125 | none (0) | 60 s / 60 s | YES | - | yes |
| S10 | 1104 | 57 | 12, 14, 38, 39 | 97, 113, 114, 116 | N3a E1 (2) | 60 s / 60 s | YES | c3_x_med_15 | yes |
| S10.cov_off | 1105 | 57 | 12, 14, 38, 39 | 97, 113, 114, 116 | none (0) | 60 s / 60 s | YES | - | yes |
| S10.quotes_off | 1106 | 57 | 12, 14, 38, 39 | 79, 80, 97, 113, 114, 116, 122, 125 | none (0) | 60 s / 60 s | YES | - | yes |
| S11 | 1107 | 58 | 12, 14, 38, 39 | 97, 113, 114, 116 | N3a E1 E8 (3) | 60 s / 60 s | YES | c3_x_med_60 | yes |
| S11.cov_off | 1108 | 58 | 12, 14, 38, 39 | 97, 113, 114, 116 | none (0) | 60 s / 60 s | YES | - | yes |
| S11.quotes_off | 1109 | 58 | 12, 14, 38, 39 | 79, 80, 97, 113, 114, 116, 122, 125 | none (0) | 60 s / 60 s | YES | - | yes |
| S12 | 1110 | 59 | 12, 14, 38, 39 | 97, 113, 114, 116 | N3a E1 (2) | 60 s / 60 s | YES | c3_x_med_240 | yes |
| S12.cov_off | 1111 | 59 | 12, 14, 38, 39 | 97, 113, 114, 116 | none (0) | 60 s / 60 s | YES | - | yes |
| S12.quotes_off | 1112 | 59 | 12, 14, 38, 39 | 79, 80, 97, 113, 114, 116, 122, 125 | none (0) | 60 s / 60 s | YES | - | yes |
| S13 | 1113 | 60 | 12, 14, 19, 40 | 91, 97, 101, 114, 116, 121 | N1a N1c N1e N2 N5a E1 E12 E13 E16 E17 E18 (11) | 60 s / 60 s | YES | c3_x_btc_5_dial | yes |
| S13.quotes_off | 1114 | 60 | 12, 14, 19, 40 | 79, 80, 91, 97, 101, 114, 116, 121, 122, 125 | none (0) | 60 s / 60 s | YES | - | yes |
| S14 | 1115 | 61 | 12, 14, 19, 40 | 91, 97, 101, 114, 116, 121 | E1 E12 (2) | 60 s / 60 s | YES | c3_x_btc_15_dial | yes |
| S14.quotes_off | 1116 | 61 | 12, 14, 19, 40 | 79, 80, 91, 97, 101, 114, 116, 121, 122, 125 | none (0) | 60 s / 60 s | YES | - | yes |
| S15 | 1117 | 62 | 12, 14, 19, 40 | 91, 97, 101, 114, 116, 121 | E1 E12 (2) | 60 s / 60 s | YES | c3_x_btc_60_dial | yes |
| S15.quotes_off | 1118 | 62 | 12, 14, 19, 40 | 79, 80, 91, 97, 101, 114, 116, 121, 122, 125 | none (0) | 60 s / 60 s | YES | - | yes |
| S16 | 1119 | 63 | 12, 14, 19, 40 | 91, 97, 101, 114, 116, 121 | E1 E12 (2) | 60 s / 60 s | YES | c3_x_btc_240_dial | yes |
| S16.quotes_off | 1120 | 63 | 12, 14, 19, 40 | 79, 80, 91, 97, 101, 114, 116, 121, 122, 125 | none (0) | 60 s / 60 s | YES | - | yes |
| S17 | 1121 | 64 | 12, 14, 19, 40 | 91, 97, 101, 114, 116 | N2 N3a E1 E9 E12 (5) | 60 s / 60 s | YES | c3_x_med_5_dial | yes |
| S17.cov_off | 1122 | 64 | 12, 14, 19, 40 | 91, 97, 101, 114, 116 | none (0) | 60 s / 60 s | YES | - | yes |
| S17.quotes_off | 1123 | 64 | 12, 14, 19, 40 | 79, 80, 91, 97, 101, 114, 116, 122, 125 | none (0) | 60 s / 60 s | YES | - | yes |
| S18 | 1124 | 65 | 12, 14, 19, 40 | 91, 97, 101, 114, 116 | N3a E1 (2) | 60 s / 60 s | YES | c3_x_med_15_dial | yes |
| S18.cov_off | 1125 | 65 | 12, 14, 19, 40 | 91, 97, 101, 114, 116 | none (0) | 60 s / 60 s | YES | - | yes |
| S18.quotes_off | 1126 | 65 | 12, 14, 19, 40 | 79, 80, 91, 97, 101, 114, 116, 122, 125 | none (0) | 60 s / 60 s | YES | - | yes |
| S19 | 1127 | 66 | 12, 14, 19, 40 | 91, 97, 101, 114, 116 | N3a E1 (2) | 60 s / 60 s | YES | c3_x_med_60_dial | yes |
| S19.cov_off | 1128 | 66 | 12, 14, 19, 40 | 91, 97, 101, 114, 116 | none (0) | 60 s / 60 s | YES | - | yes |
| S19.quotes_off | 1129 | 66 | 12, 14, 19, 40 | 79, 80, 91, 97, 101, 114, 116, 122, 125 | none (0) | 60 s / 60 s | YES | - | yes |
| S20 | 1130 | 67 | 12, 14, 19, 40 | 91, 97, 101, 114, 116 | N3a E1 (2) | 60 s / 60 s | YES | c3_x_med_240_dial | yes |
| S20.cov_off | 1131 | 67 | 12, 14, 19, 40 | 91, 97, 101, 114, 116 | none (0) | 60 s / 60 s | YES | - | yes |
| S20.quotes_off | 1132 | 67 | 12, 14, 19, 40 | 79, 80, 91, 97, 101, 114, 116, 122, 125 | none (0) | 60 s / 60 s | YES | - | yes |
| S21 | 1133 | 68 | 12, 14, 40 | 97, 115, 116 | N1a N1c N2 N3a N3b N7 E1 E8 E9 E10 E11 E15 E18 (13) | 60 s / 60 s | YES | c3_rank_60 | yes |
| S21.cov_off | 1134 | 68 | 12, 14, 40 | 97, 115, 116 | N3a (1) | 60 s / 60 s | YES | - | yes |
| S21.quotes_off | 1135 | 68 | 12, 14, 40 | 79, 80, 97, 115, 116, 122, 125 | none (0) | 60 s / 60 s | YES | - | yes |
| S22 | 1136 | 69 | 12, 14, 29, 40 | 97, 115, 116 | N3a E1 (2) | 60 s / 60 s | YES | c3_rank_240 | yes |
| S22.cov_off | 1137 | 69 | 12, 14, 29, 40 | 97, 115, 116 | none (0) | 60 s / 60 s | YES | - | yes |
| S22.quotes_off | 1138 | 69 | 12, 14, 29, 40 | 79, 80, 97, 115, 116, 122, 125 | none (0) | 60 s / 60 s | YES | - | yes |

Notes, each with its source:
- 54 of the 54 register names are built on 21 Jul.
- The register rows were written for prod_COIN_C3_v1.py; the edition in force is prod_COIN_C3_v2.py (V23).
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 73 to 102)

- Part 2's headings: **Inputs** line 75; **Outputs** line 84.
- Producers it needs in a day build (V23 column needs, read from their built parts): C13,C13@-1,COIN_C1.
- Producer code its edition names (grep of code/prod_COIN_C3_v2.py): prod_C13_v1 (NOT the edition in force: prod_C13_v2.py); prod_C13_v2 (the edition in force); prod_COIN_C1_v1 (NOT the edition in force: prod_COIN_C1_v2.py); prod_COIN_C1_v2 (the edition in force); prod_COIN_C3_v1 (NOT the edition in force: prod_COIN_C3_v2.py).
- Its driver ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/prod_COIN_C3_v2.py (sha16 on disk 3601aec2613d9751) names: prod_C13_v1 (NOT the edition in force: prod_C13_v2.py); prod_C13_v2 (the edition in force); prod_COIN_C1_v1 (NOT the edition in force: prod_COIN_C1_v2.py); prod_COIN_C1_v2 (the edition in force); prod_COIN_C3_v1 (NOT the edition in force: prod_COIN_C3_v2.py); prod_COIN_C3_v2 (the edition in force).
- Code of code/ it imports: prod_COIN_C3_v1.py ede3cb7cc06efe43.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/COIN_C3.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 7030 | - |
| driver | prod_COIN_C3_v2.py | 3601aec2613d9751 |
| driver | day_build_v30.py | 8ffa5df3558da5a6 |
| edition | prod_COIN_C3_v2.py | 3601aec2613d9751 |
| settings | - | - |
| links | links_COIN_C3_7030_r2 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 73 to 102)

- Part 2's output lines: **Outputs** line 84.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): COIN_C3.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/COIN_C3.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/COIN_C3.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/COIN_C3.manifest.tsv of each day folder: 3,888,000 rows, 54 names, 50 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721; 3,732,480 rows, 54 names, 48 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming COIN_C3: 78, 177, 264, 331, 409, 597, 598, 712.

## 5. How it is computed (card part 3, lines 103 to 132)

- Part 3's headings: **Source.** line 105; **Processing.** line 107; **OPEN choices** line 127.
- In the code: 11 lines marked '# M:' (11 different names) in code/prod_COIN_C3_v2.py (grep).
- Lines of the card holding the word OPEN: 6, 21, 109, 111, 112, 115, 121, 127, 128, 129, 130, 131.

## 6. Edge cases (card part 4, lines 133 to 183; registers/EDGES_COIN_C3_V1.tsv bdb57795b1d25f09)

- 37 cases in EDGES_COIN_C3_V1.tsv: 14 shared input cases (N ids) and 23 own cases (E ids).
- Part 4's headings: **COIN_C3's own cases.** line 156.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 184 to 218)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 188 | "each case planted as real files (code/plant_CO1_v1.py, a new folder per run on the SSD, $HOME/mnt/WDBLACK/judge_scratch/plants_COIN_C3_r1), run through prod_COIN_C3_v1.py, which calls C13 and COIN_C1 " |
| T2 Two readings | 189 | "each case through code/oracle_COIN_C3_v1.py (from this card, never from the producer): edges_check_v14.py --producer COIN_C3 --tag COIN_C3 --card ../registers/CARD_COIN_C3_V1.md --selftest / ALL EXPEC" |
| Breaks | 190 | "one rule changed in memory (the horizon's start, BTC in the median, the median of an even count, a tie counted below, the roster floor), over the T1 plants / every break fails" |
| T3 Real day | 191 | "20260917, 3 coins (BTC, ETH and the roster's last coin), every setting and its variants at every minute end, on the runner / every value equals the independent reading run on C13's and COIN_C1's rows " |
| T4 Stamps and empties | 192 | "every value of the day / the 8 stamps filled; empty never 0; known_at never after as_of; the stamper refuses a value beside a reason and a known_at after as_of" |
| T5 Same bytes | 193 | "day() of 20260917 twice / the same hash" |
| T6 Levels | 194 | "from T3 / the scale written into part 1 (a later edition, through LEVELS)" |
| T2 | 200 | "edges_check_v14.py --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES COIN_C3: 37 cases, 22 settings: PASS (0.2 s)" |
| T1 | 201 | "T1 COIN_C3: 37 cases planted (17.8 s) and run through prod_COIN_C3_v1 from EDGES_COIN_C3_V1.tsv: PASS (33.5 s)" |
| Breaks | 202 | "horizon_start (the close h back one minute earlier): FAIL, caught (14 differences in 10 cases); btc_in_median: caught (44 in 18; one constant REF serves rules 3 and 4, so the break also took BTC away " |
| T3 | 203 | "20260917, BTC, ETH, PENGU: the 22 settings and their quotes twins at 1,440 minute ends each (132 series): 0 differences against oracle_COIN_C3_v1.day_rows on C13's and COIN_C1's rows; no value empty; " |
| T4 | 204 | "3,732,480 rows stamped, 0 faults; the stamper refused 2 of 2 planted faults: PASS" |
| T5 | 205 | "day() on the rows and day() with no inputs (C13 and COIN_C1 inside): 4c41738f7be053d8 twice: SAME, PASS" |
| T3 rows text (every line after the banne | 212 | "20 Jul: e78d6ec0b6ed891d SAME; 17 Sep: 8ca1ff126c9efa07 SAME (no 16 Sep part: C13 of 16 Sep computed by rule 18d)" |
| T4 stamps | 213 | "20 Jul 3,888,000 rows, 17 Sep 3,732,480 rows stamped, 0 faults; the stamper refused 2 of 2 planted faults: PASS" |
| T5 same bytes | 214 | "day() twice: 20 Jul 2bb7f57fe722347a twice, 17 Sep 8d32ca08fafe85c6 twice: SAME. Rows digest EQUAL to edition 1's computed the old way: 20 Jul 6ce6bc14adc3f1fa, 17 Sep ee72a0843fdb8add (jobs 6862, 686" |
| Breaks of rule 18 (20 Jul) | 215 | "the coins in the file's order: rows digest differs: CAUGHT; value read as float: CAUGHT; D's part given as D-1: REFUSED: CAUGHT" |
| T1 and T2 | 217 | "edition 1's day() is imported unchanged: its T1 cases run the same code; T1 again and T2 (edges_check_v14 --card on this card) by runner job, results in hb/DB2.txt" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 189, 200 |
| code/oracle_COIN_C3_v1.py | d5d776da50639ef1 | 189, 191 |
| code/plant_CO1_v1.py | f6d03c355c13d408 | 188 |
| code/prod_COIN_C3_v1.py | ede3cb7cc06efe43 | 188 |
| code/prove_COIN_C3_v1.py | d2fef473c3cfaf40 | 188 |
| work_CO1/JOB5052.log | NOT FOUND under ${DATA_DRIVE}/judge_scratch | 196 |
| work_DB2/opt/coinc1c3_ | a name pattern in the card (the text goes on with '<'), not one file | 208 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 5052 | orch1_20260817/runner/Q_JUDGE/logs/5052_judge_COIN_C3_t1_breaks_t3.status; orch1_20260817/runner/Q_JUDGE/logs/5052_judge_COIN_C3_t1_breaks_t3.log | 196 |
| 6862 | orch1_20260817/runner/Q_HEAVY/logs/6862_judge_DB2_opt_COINC1C3_v2_20260720.log; orch1_20260817/runner/Q_HEAVY/logs/6862_judge_DB2_opt_COINC1C3_v2_20260720.status | 208, 214 |
| 6863 | orch1_20260817/runner/Q_V2/logs/6863_judge_DB2_opt_COINC1C3_v2_20260917.status; orch1_20260817/runner/Q_V2/logs/6863_judge_DB2_opt_COINC1C3_v2_20260917.log | 208, 214 |

Heartbeat lines named: hb/DB2.txt.

## 8. Interfaces: who reads COIN_C3, and how

| reader | what it reads | how | source |
|---|---|---|---|
| PREP_TC4 (prod_TRUTH_COPIES_v2.py) | the code of prod_COIN_C3_v1 (an import) | prod_TRUTH_COPIES_v2.py imports prod_COIN_C3_v1: NOT the edition in force (prod_COIN_C3_v2.py); which of its functions it calls is not checked here |  grep of prod_TRUTH_COPIES_v2.py |
| PREP_TCC1B (prod_COIN_C1B_v1.py) | the code of prod_COIN_C3_v1 (an import) | rows_TCin_v1.py imports prod_COIN_C3_v1: NOT the edition in force (prod_COIN_C3_v2.py); which of its functions it calls is not checked here |  grep of rows_TCin_v1.py |
| PREP_TCC1C3 (prod_COIN_C3_v1.py) | the code of prod_COIN_C3_v1 (an import) | rows_TCin_v1.py imports prod_COIN_C3_v1: NOT the edition in force (prod_COIN_C3_v2.py); which of its functions it calls is not checked here |  grep of rows_TCin_v1.py |
| FIFTHS (prod_FIFTHS_v6.py) | COIN_C3's built part | handed in by the day build | V23 row FIFTHS, column needs: COIN_C3 |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- Name only, no import line (a docstring, a comment or a string; nothing read through it): the edition or driver of PREP_TCC1C3 names prod_COIN_C3_v1.
- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming COIN_C3: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading COIN_C3's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). COIN_C3's driver: code/prod_COIN_C3_v2.py 3601aec2613d9751, arguments 'part_D=@C13:0 part_Dm1=@C13:-1 part_C1=@COIN_C1:0 workers=8 digest=prove_COIN_C3_v1', packs style parts, MEM 3,000 MB (V23 row COIN_C3).
- The editions of COIN_C3 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_COIN_C3_v1.py | ede3cb7cc06efe43 | 2026-10-05T03:09:55Z | older |
| code/prod_COIN_C3_v2.py | 3601aec2613d9751 | 2026-10-05T20:13:57Z | in force (V23) |

- The days, from each day folder's parts/COIN_C3.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | COIN_C3.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_COIN_C3_v2.py | 3,888,000 | 50 | 11cde2f352933e08 | 3ea829f27c39579c | NO_T5 | 2026-10-05T23:58:32Z | yes |
| 20260707 | 20260707_r3 | prod_COIN_C3_v2.py | 3,888,000 | 50 | e64d921505a6344f | 4777369dd337d37b | NO_T5 | 2026-10-05T23:58:54Z | yes |
| 20260708 | 20260708_r3 | prod_COIN_C3_v2.py | 3,888,000 | 50 | 4e54cd0eda602014 | 8102cd174e102095 | NO_T5 | 2026-10-05T23:59:01Z | yes |
| 20260709 | 20260709_r3 | prod_COIN_C3_v2.py | 3,888,000 | 50 | 0e20119d7f7fd04c | 5890d53a787cee70 | NO_T5 | 2026-10-05T23:59:36Z | yes |
| 20260710 | 20260710_r3 | prod_COIN_C3_v2.py | 3,888,000 | 50 | 0c78486da80d3ec3 | 10c039691d753aa9 | NO_T5 | 2026-10-06T00:00:36Z | yes |
| 20260711 | 20260711_r3 | prod_COIN_C3_v2.py | 3,888,000 | 50 | b0c10ab107e9d6c3 | 44c15f8ce02a2a77 | NO_T5 | 2026-10-06T00:00:43Z | yes |
| 20260712 | 20260712_r3 | prod_COIN_C3_v2.py | 3,888,000 | 50 | 4bc7df83239a9ccc | 52395fceedcce903 | NO_T5 | 2026-10-06T00:00:57Z | yes |
| 20260713 | 20260713_r3 | prod_COIN_C3_v2.py | 3,888,000 | 50 | 0fec018d89ea58a1 | ad1e53020a603769 | NO_T5 | 2026-10-06T00:01:24Z | yes |
| 20260714 | 20260714_r3 | prod_COIN_C3_v2.py | 3,888,000 | 50 | 392324e846251d77 | 0a886995e22cd73e | NO_T5 | 2026-10-06T00:01:51Z | yes |
| 20260715 | 20260715_r3 | prod_COIN_C3_v2.py | 3,888,000 | 50 | 8731b20eb6279546 | bd33002c3baf38b2 | NO_T5 | 2026-10-06T00:02:16Z | yes |
| 20260716 | 20260716_r3 | prod_COIN_C3_v2.py | 3,888,000 | 50 | 8b0beba813a3945b | 8b0f6c4f5e65f22b | NO_T5 | 2026-10-06T00:02:35Z | yes |
| 20260717 | 20260717_r3 | prod_COIN_C3_v2.py | 3,888,000 | 50 | cab5bf126c7a4e33 | b0a1eb13cbf016fc | NO_T5 | 2026-10-06T00:03:19Z | yes |
| 20260718 | 20260718_r3 | prod_COIN_C3_v2.py | 3,888,000 | 50 | 16db32b617192a8f | 1add53bc0caa0569 | NO_T5 | 2026-10-06T00:03:32Z | yes |
| 20260719 | 20260719_r3 | prod_COIN_C3_v2.py | 3,888,000 | 50 | 91b8c39f074d89bf | 70ca30b2c9db8887 | NO_T5 | 2026-10-06T00:03:38Z | yes |
| 20260720 | 20260720_r3 | prod_COIN_C3_v2.py | 3,888,000 | 50 | e7bdc9973753705b | 6ce6bc14adc3f1fa | NO_T5 | 2026-10-06T00:21:25Z | yes |
| 20260721 | 20260721_r5 | prod_COIN_C3_v2.py | 3,888,000 | 50 | c178a16d3838fc15 | a2658d1d83fe80bd | NO_T5 | 2026-10-06T00:37:27Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_COIN_C3_v1.py | 3,732,480 | 48 | 53ca4b9595a76d88 | 4c41738f7be053d8 | EQUAL | 2026-10-05T07:05:42Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. COIN_C3's baseline rows (what the push check will read)

The rows COIN_C3 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| COIN_C3 architecture V1 | registers/ARCH_COIN_C3_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | COIN_C3's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing COIN_C3 | the registers it names | - | - |
| COIN_C3 card V3 | registers/CARD_COIN_C3_V3.md | e3e7e76fd8a5baae | 2026-10-05T20:45:39Z | T2 (edges_check_v14 --card) | card part 5 | COIN_C3's definition, five parts | before reading or changing COIN_C3 | - | - | - |
| COIN_C3 settings V1 | registers/SETTINGS_COIN_C3_V1.tsv | dd7da09c2cb5033a | 2026-10-05T02:57:47Z | T1, T2 | card part 5 | the settings as data | read by the tests | - | - | - |
| COIN_C3 edges V1 | registers/EDGES_COIN_C3_V1.tsv | bdb57795b1d25f09 | 2026-10-05T03:01:39Z | T2 | card part 5 | the 37 edge cases as data | T1 and T2 | - | - | - |
| COIN_C3 oracle_COIN_C3_v1.py | code/oracle_COIN_C3_v1.py | d5d776da50639ef1 | 2026-10-05T03:01:39Z | named in card part 5 | card part 5, lines 189, 191 | oracle_COIN_C3_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test), T2 and T3: THE INDEPENDENT READING OF COIN | the tests of card part 5 | - | - | - |
| COIN_C3 prod_COIN_C3_v1.py | code/prod_COIN_C3_v1.py | ede3cb7cc06efe43 | 2026-10-05T03:09:55Z | - | - | prod_COIN_C3_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF COIN_C3 coin_strength, writ | history; never for a new build | - | - | - |
| COIN_C3 prod_COIN_C3_v2.py | code/prod_COIN_C3_v2.py | 3601aec2613d9751 | 2026-10-05T20:13:57Z | T1 to T5 (card part 5) | card part 5, lines 184 on | prod_COIN_C3_v2.py (DB2 for the JUDGE, board 4g, 5 Oct 2026). PAPER F258. COIN_C3 coin_strength, EDITION 2: edition 1 | the edition in force (L0B_EDITIONS_V23) | - | - | prod_COIN_C3_v1 |
| COIN_C3 prove_COIN_C3_v1.py | code/prove_COIN_C3_v1.py | d2fef473c3cfaf40 | 2026-10-05T03:09:55Z | named in card part 5 | card part 5, lines 188 | prove_COIN_C3_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test) of COIN_C3: prove_COIN_C1_v1.py (T1, BREAK,  | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/prod_COIN_C3_v2.py 3601aec2613d9751.
The shared pieces it runs on get their rows in the unit's SHARED table: none; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of COIN_C3 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 146 (2026-10-07T14:00:19Z, INSTALL): prod_COIN_C3_v5.py 82285b19dda34151; driver ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/prod_COIN_C3_v5.py 82285b19dda34151; card CARD_COIN_C3_V6.md 457731e44e88010b; status IN.

### 11a. Every installed row of COIN_C3, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 36 | 2026-10-07T00:39:53Z | SEED | prod_COIN_C3_v4.py | d5f716f789cc2d54 | prod_COIN_C3_v4.py | d5f716f789cc2d54 | CARD_COIN_C3_V5.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V14: cut of prod_COIN_C3_v1.py (CARD_COIN_C3_V3.md e3e7e76fd8a5baae: inputs read from their built parts, rows byte for byte the same: jobs 6862, 6863, 6876); B20 any-day driver, in place E1R V18: digest=digest_rows_v1 (FOR E1R 21:52:59Z (M): no producer import; equal to prove_*_v1 on 20 Jul, job 867 ... |
| 146 | 2026-10-07T14:00:19Z | INSTALL | prod_COIN_C3_v5.py | 82285b19dda34151 | prod_COIN_C3_v5.py | 82285b19dda34151 | CARD_COIN_C3_V6.md | IN | INSTALL PASS COIN_C3 prod_COIN_C3_v5.py 82285b19dda34151 jobs 9102; card CARD_COIN_C3_V6.md 457731e44e88010b | EDITIONS edition (CLK, 7 Oct 2026): prod_COIN_C3_v5 = v4 reading the parts of every installed edition of C13 (CARD CARD_COIN_C3_V6.md); T5 job 9102 on C13 v3's parts: 20 Jul 355cc1ed6fdae688, the final byte for byte; the edition before: V14: cut of prod_COIN_C3_v1.py (CARD_COIN_C3_V3.md e3e7e76fd8a5 ... |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_COIN_C3_v1.py | ede3cb7cc06efe43 | never | prod_COIN_C3_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF COIN_C3 coin_strength, written from its |
| prod_COIN_C3_v2.py | 3601aec2613d9751 | never | prod_COIN_C3_v2.py (DB2 for the JUDGE, board 4g, 5 Oct 2026). PAPER F258. COIN_C3 coin_strength, EDITION 2: edition 1 |
| prod_COIN_C3_v3.py | 858dd23182ae1b39 | never | prod_COIN_C3_v3.py EDITION 3 (E1R for the JUDGE, 6 Oct 2026, PAPER F258; FOR ALL 21:41:50Z THE IMPORT FIX SPLIT, FOR E1R 21:42:06Z): IMPORT-ONLY edition = |
| prod_COIN_C3_v4.py | d5f716f789cc2d54 | 36 | prod_COIN_C3_v4.py EDITION 4 (E1R for the JUDGE, 6 Oct 2026, PAPER F258; FOR ALL 21:41:50Z THE IMPORT FIX SPLIT, FOR E1R 21:42:06Z): IMPORT-ONLY edition = |
| prod_COIN_C3_v5.py | 82285b19dda34151 | 146 | prod_COIN_C3_v5.py EDITION 5 (CLK for the JUDGE, 7 Oct 2026 14:0xZ, PAPER F258; FOR CLK 13:48:05Z: C13 v3 installed, row 94, its parts refused by the |

A new edition of COIN_C3 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
