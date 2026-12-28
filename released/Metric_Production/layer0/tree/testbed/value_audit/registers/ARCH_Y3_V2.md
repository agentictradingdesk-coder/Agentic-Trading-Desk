# Y3 other_fires: the architecture document (edition 2)

Edition 2 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_Y3_V1.md f2c324422da05091 with ONLY section 11 added (every edition of Y3, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.

## 0. In force (registers/L0B_EDITIONS_V23.tsv 1ebab7f340067d30, row Y3)

| piece | file | sha16 |
|---|---|---|
| card (edition 9, 271 lines) | registers/CARD_Y3_V9.md | 5db54644b448e8f1 |
| settings | none named by V23 (the newest in registers/: SETTINGS_Y3_V3.tsv) | 1c72cc165c646adb |
| edge cases (56) | registers/EDGES_Y3_V5.tsv | 04499bcd06396bf1 |
| producer | code/prod_Y3_v4.py | 452c4814f13533da |
| the list of its names (31) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 10395 to 10425 | f0d591017d6df718 |
| day driver | work_WIN/drive_day_Y3_v4.py | 2d4d906bc4abf018 |

Kind above, needs -, status IN, MEM 600 MB, 13 s on 20 Jul (V23 row Y3: kind, needs, status, mem_mb, seconds_20jul).

The card: CARD_Y3_V9.md is the newest card of this code edition; CARD_Y3_V8.md (bcf555d48d2b804f) defined it. Both name prod_Y3_v4.py (the JUDGE, FOR ARC 08:31:16Z: each document points to the newest card of its code edition).

## 1. What it is (card part 1, lines 15 to 85)

| question | card lines |
|---|---|
| What it is | 17 to 18 |
| What it is used for | 19 to 20 |
| How to read it | 21 to 29 |
| Who reads it today, and by what rule | 30 to 40 |
| The five decisions | 41 to 50 |
| The scale and the limits | 51 to 52 |
| The settings | 53 to 85 |

## 2. The metrics: 31 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 120 to 167). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_Y3_V5.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/Y3.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 10395 | 57 | 19, 39, 45 | 97, 114, 115, 133, 142, 153 | E1 E2 E3 E4 E5 E6 E7 E8 E9 E10 E11 E12 E13 E14 E15 E16 E17 E18 E20 E39 E40 E41 E42 E45 E54 (25) | at a fire / at a fire | NO | BURST.n_fires_60s | yes |
| S02 | 10396 | 58 | 19, 39, 45, 46 | 97, 114, 115, 133, 142, 153 | E1 E15 E16 E18 E19 (5) | at a fire / at a fire | NO | BURST.n_fires_60s_same_side | yes |
| S03 | 10397 | 59 | 19, 39, 45, 46 | 97, 114, 115, 133, 142, 153 | E1 E15 E16 E18 E19 (5) | at a fire / at a fire | NO | BURST.n_fires_60s_other_side | yes |
| S04 | 10398 | 60 | 19, 39, 45 | 97, 114, 115, 134, 142, 153, 160, 166 | E1 E12 E20 (3) | at a fire / at a fire | NO | F.cofire_300s | yes |
| S05 | 10399 | 61 | 19, 35, 45, 49 | 97, 114, 115, 135, 142, 153 | E1 E5 E21 E22 (4) | at a fire / at a fire | NO | cofire_5m | yes |
| S06 | 10400 | 62 | 19, 39, 45 | 97, 114, 115, 136, 142, 153, 158, 161 | E1 E3 E12 E13 E23 E42 (6) | at a fire / at a fire | NO | W.n_earlier_fires_today | yes |
| S07 | 10401 | 63 | 19, 39, 45 | 97, 114, 115, 136, 142, 153, 158, 161 | E1 E12 E23 (3) | at a fire / at a fire | NO | W.ordinal_coin_today | yes |
| S08 | 10402 | 64 | 19, 39, 45, 84 | 97, 114, 115, 137, 142, 153 | E1 E2 E12 E17 E24 E25 E26 E53 (8) | at a fire / at a fire | NO | m4_rank | yes |
| S09 | 10403 | 65 | 19, 39, 45, 84 | 97, 114, 115, 137, 142, 153 | E1 E24 E25 E26 (4) | at a fire / at a fire | NO | m4_fires_before_me | yes |
| S10 | 10404 | 66 | 19, 39, 45 | 97, 99, 114, 115, 137, 142, 153 | E1 E24 E25 E26 E27 (5) | at a fire / at a fire | NO | m4_secs_since_first | yes |
| S11 | 10405 | 67 | 19, 39, 45 | 97, 114, 115, 137, 142, 153 | E1 E17 E24 E25 E26 E52 (6) | at a fire / at a fire | NO | m4_is_leader | yes |
| S12 | 10406 | 68 | 19, 39, 49 | 98, 113, 138, 142, 145 | E1 E2 E3 E4 E5 E9 E12 E14 E28 E29 E30 E31 E39 E40 E41 E42 E43 E44 E45 (19) | 60 s / 60 s | NO | m4_minute_fires_n | yes |
| S13 | 10407 | 69 | 19, 39, 49 | 98, 113, 138, 142, 145 | E1 E28 E30 E31 E39 E40 (6) | 60 s / 60 s | NO | m4_minute_coins_n | yes |
| S14 | 10408 | 70 | 19, 39, 49 | 98, 99, 113, 138, 142, 145 | E1 E28 E29 E30 E31 (5) | 60 s / 60 s | NO | m4_span_s | yes |
| S15 | 10409 | 71 | 19, 39, 49 | 98, 99, 113, 138, 142, 145 | E1 E28 E29 E30 E43 (5) | 60 s / 60 s | NO | m4_leader | yes |
| S16 | 10410 | 72 | 19, 39, 49 | 98, 99, 113, 138, 142, 145 | E1 E28 E29 E30 (4) | 60 s / 60 s | NO | m4_leader_t | yes |
| S17 | 10411 | 73 | 19, 39 | 93, 98, 139, 140, 142 | E1 E32 E33 E36 (4) | 60 s / 60 s | NO | m4_roster_n | yes |
| S18 | 10412 | 74 | 19, 27, 37, 47 | 93, 98, 99, 139, 140, 142 | E1 E33 E34 E35 E36 (5) | 60 s / 60 s | YES | m4_roster_share_60s | yes |
| S19 | 10413 | 75 | 19, 27, 36, 47 | 93, 98, 99, 139, 140, 142 | E1 E33 E35 (3) | 60 s / 60 s | YES | m4_roster_share_300s | yes |
| S20 | 10414 | 76 | 19, 34, 39, 46, 47 | 98, 113, 138, 142, 145, 164 | E1 E2 E28 E30 E31 E40 E43 (7) | 60 s / 60 s | NO | n_coins (COINS-IN-MINUTE), up | yes |
| S21 | 10415 | 77 | 19, 34, 46, 47 | 98, 113, 138, 142, 145, 164 | E1 E28 E30 E31 E40 (5) | 60 s / 60 s | NO | n_coins (COINS-IN-MINUTE), down | yes |
| S22 | 10416 | 78 | 19, 38, 45, 49 | 114, 115, 141, 142, 149, 152, 153, 162 | E1 E46 E47 E48 E50 E52 E53 E54 E56 E57 E58 (11) | at a fire / at a fire | NO | ff_same_coin_60m (REFIRE) | yes |
| S22.present_off | 10417 | 78 | 19, 38, 45, 49 | 114, 115, 141, 142, 149, 152, 153, 162 | E46 E53 E56 (3) | at a fire / at a fire | NO | - | yes |
| S23 | 10418 | 79 | 19, 38, 45, 49 | 114, 115, 141, 142, 149, 152, 153, 162 | E1 E46 E47 E48 E55 E56 E57 (7) | at a fire / at a fire | NO | g_refire_n45 (REFIRE) | yes |
| S23.present_off | 10419 | 79 | 19, 38, 45, 49 | 114, 115, 141, 142, 149, 152, 153, 162 | E46 (1) | at a fire / at a fire | NO | - | yes |
| S24 | 10420 | 80 | 19, 38, 45, 49 | 114, 115, 142, 150, 152, 153 | E1 E47 E48 E49 E50 E56 E57 (7) | at a fire / at a fire | NO | crowd_30m_n (CROWD) | yes |
| S24.present_off | 10421 | 80 | 19, 38, 45, 49 | 114, 115, 142, 150, 152, 153 | E49 E56 (2) | at a fire / at a fire | NO | - | yes |
| S25 | 10422 | 81 | 19, 38, 45, 49 | 114, 115, 142, 151, 152, 153 | E1 E47 E48 E49 E51 E52 E53 E54 E55 E56 E57 E58 (12) | at a fire / at a fire | NO | ff_fires_30m (PACE) | yes |
| S25.present_off | 10423 | 81 | 19, 38, 45, 49 | 114, 115, 142, 151, 152, 153 | E49 E51 E53 (3) | at a fire / at a fire | NO | - | yes |
| S26 | 10424 | 82 | 19, 38, 45, 49 | 114, 115, 142, 151, 152, 153 | E1 E47 E48 E51 E55 E56 E57 (7) | at a fire / at a fire | NO | ff_fires_60m (PACE) | yes |
| S26.present_off | 10425 | 82 | 19, 38, 45, 49 | 114, 115, 142, 151, 152, 153 | E51 E56 (2) | at a fire / at a fire | NO | - | yes |

Notes, each with its source:
- 31 of the 31 register names are built on 21 Jul.
- Fifths NO (register column fifths): 29 names: S01, S02, S03, S04, S05, S06, S07, S08, S09, S10, S11, S12 and 17 more (the table).
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): section 7 "Built today on a JUDGE reading where the record has no words (values exist; the owner confirms or changes)": #70 "Y3 EF.ef_mv__hawkes_bins_30m" dropped (card line 11); #71 "Y3 EF.ef_mv__hawkes_bins_60m" dropped (card line 11).

## 3. Inputs (card part 2, lines 86 to 119)

- Part 2's headings: **Inputs** line 88; **Outputs** line 96.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_Y3_v4.py): prod_Y3_v1 (NOT the edition in force: prod_Y3_v4.py); prod_Y3_v2 (NOT the edition in force: prod_Y3_v4.py); prod_Y3_v3 (NOT the edition in force: prod_Y3_v4.py); prod_stamper_v2.
- Its driver work_WIN/drive_day_Y3_v4.py (sha16 on disk 2d4d906bc4abf018) names: prod_Y3_v4 (the edition in force).
- Code of code/ it imports: paths_v1.py e76599a8904cc60c, prod_reader_fire_list_v1.py bd163d9fe632c1b3, prod_stamper_v2.py 3dbca3dc161f813a.
- Settings files its code names: SETTINGS_Y3_V1.tsv, SETTINGS_Y3_V2.tsv, SETTINGS_Y3_V3.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/Y3.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 6881 | - |
| driver | drive_day_Y3_v4.py | 2d4d906bc4abf018 |
| driver | day_build_v25.py | be9535529946ec83 |
| edition | prod_Y3_v4.py | 452c4814f13533da |
| settings | - | - |
| links | links_Y3_6881_r2 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 86 to 119)

- Part 2's output lines: **Outputs** line 96.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): Y3.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/Y3.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/Y3.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/Y3.manifest.tsv of each day folder: 16,584 rows, 31 names, 36 coins on 20260706; 16,269 rows, 31 names, 35 coins on 20260707; 16,458 rows, 31 names, 36 coins on 20260708; 16,395 rows, 31 names, 31 coins on 20260709; 16,542 rows, 31 names, 26 coins on 20260710; 18,495 rows, 31 names, 27 coins on 20260711; 26,643 rows, 31 names, 26 coins on 20260712; 24,186 rows, 31 names, 28 coins on 20260713; 20,826 rows, 31 names, 25 coins on 20260714; 17,928 rows, 31 names, 26 coins on 20260715; 18,138 rows, 31 names, 23 coins on 20260716; 18,390 rows, 31 names, 26 coins on 20260717; 17,361 rows, 31 names, 25 coins on 20260718; 17,718 rows, 31 names, 22 coins on 20260719; 16,815 rows, 31 names, 22 coins on 20260720; 16,500 rows, 31 names, 24 coins on 20260721; 18,873 rows, 31 names, 32 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming Y3: 78, 107, 182, 214, 269, 331, 353, 408, 610, 611.

## 5. How it is computed (card part 3, lines 120 to 167)

- Part 3's headings: **Source.** line 122; **Processing.** line 129; **Choices no record decides** line 155.
- In the code: 80 lines marked '# M:' (77 different names) in code/prod_Y3_v4.py (grep).
- Lines of the card holding the word OPEN: 7, 9, 11, 13, 113, 132, 134, 136, 137, 138, 140, 142, 144, 150, 155, 156, 157, 158, 159, 160, 161, 162, 163, 164, 165, 166, 221, 242, 265.

## 6. Edge cases (card part 4, lines 168 to 230; registers/EDGES_Y3_V5.tsv 04499bcd06396bf1)

- 56 cases in EDGES_Y3_V5.tsv: 0 shared input cases (N ids) and 56 own cases (E ids).
- Part 4's headings: none in bold.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 231 to 271)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 235 | "each case planted as files (code/plant_Y_v4.py: the engine layer2_fires files with bad rows, the replay files, the roster) and run through prod_Y3_v3.py: a minute setting through day() at m, a fire se" |
| T2 Two readings | 236 | "each case through the independent reading code/oracle_Y3_v3.py: edges_check_v14.py --card / it equals the hand answer" |
| T3 Real day | 237 | "17 Sep (20260917): every setting at every engine CUSUM EXHAUSTION fire of the day and every minute end, against oracle_Y3_v3.real() run on the raw layer2_fires files (a runner job) / every value equal" |
| T4 Stamps and empties | 238 | "every value of T3 through stamp_rows / the 8 stamps filled; empty never 0; known_at never after as_of" |
| T5 Same bytes | 239 | "the day built twice / the same hash" |
| T6 Levels | 240 | "from T3 / the scale written (part 1)" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/drive_l0b_Y3_v4.py | NOT IN code/ | 269 |
| code/edges_check_v14.py | e19171305bb52189 | 236, 242, 245, 254, 263 |
| code/oracle_Y3_v2.py | 6d96f134b37cb02c | 245 |
| code/oracle_Y3_v3.py | b178f7d78bab5b43 | 236, 254 |
| code/oracle_Y3_v4.py | da815f1c561b1fbd | 242, 263 |
| code/plant_Y_v4.py | d715849629dc40cb | 235, 246, 255, 264 |
| code/prod_Y3_v3.py | 54eabd0b7ae2d4eb | 235 |
| code/prod_Y3_v4.py | 452c4814f13533da | 242 |
| code/prove_Y3_v2.py | 895c2c9dda48663b | 246, 247 |
| code/prove_Y3_v3.py | 89f8a55616ecaac7 | 235, 255, 256 |
| code/prove_Y3_v4.py | 7337f917fab3afa5 | 242, 264, 265 |
| work_P2A/JOB5962.log | 6a9458561bd16f8c | 257 |
| work_WIN/JOB6518.log | e58b4b659e456ec4 | 266 |
| work_WIN/drive_l0b_Y3_v4.py | 608ab407a6315aed | 269 |
| work_WIN/scr1 | DIR | 263 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 5109 | orch1_20260817/runner/Q_V2/logs/5109_judge_Y3v2_t3.status; orch1_20260817/runner/Q_V2/logs/5109_judge_Y3v2_t3.log | 248 |
| 5962 | orch1_20260817/runner/Q_JUDGE/logs/5962_judge_P2A_Y3v3_t3.status; orch1_20260817/runner/Q_JUDGE/logs/5962_judge_P2A_Y3v3_t3.log | 257 |
| 6518 | orch1_20260817/runner/Q_V3/logs/6518_judge_WIN_Y3v4_t3.log; orch1_20260817/runner/Q_V3/logs/6518_judge_WIN_Y3v4_t3.status | 266 |
| 6554 | orch1_20260817/runner/Q_V1/logs/6554_judge_l0b_Y3.status; orch1_20260817/runner/Q_V1/logs/6554_judge_l0b_Y3.log | 269 |
| 6555 | orch1_20260817/runner/Q_V1/logs/6555_judge_l0b_Y3_20260720.status; orch1_20260817/runner/Q_V1/logs/6555_judge_l0b_Y3_20260720.log | 269 |

## 8. Interfaces: who reads Y3, and how

| reader | what it reads | how | source |
|---|---|---|---|
| PREP_LVF_A2 (fill_LV5_v1.py) | the code of prod_Y3_v3 (an import) | fill_LV5_v1.py imports prod_Y3_v3: NOT the edition in force (prod_Y3_v4.py); which of its functions it calls is not checked here |  grep of fill_LV5_v1.py |
| PREP_LVF_A4 (fill_LV5_v1.py) | the code of prod_Y3_v3 (an import) | fill_LV5_v1.py imports prod_Y3_v3: NOT the edition in force (prod_Y3_v4.py); which of its functions it calls is not checked here |  grep of fill_LV5_v1.py |
| PREP_LVF_B1 (fill_LV5_v1.py) | the code of prod_Y3_v3 (an import) | fill_LV5_v1.py imports prod_Y3_v3: NOT the edition in force (prod_Y3_v4.py); which of its functions it calls is not checked here |  grep of fill_LV5_v1.py |
| PREP_LVF_C4C6 (fill_LV5_v1.py) | the code of prod_Y3_v3 (an import) | fill_LV5_v1.py imports prod_Y3_v3: NOT the edition in force (prod_Y3_v4.py); which of its functions it calls is not checked here |  grep of fill_LV5_v1.py |
| PREP_LVF_C5 (fill_LV5_v1.py) | the code of prod_Y3_v3 (an import) | fill_LV5_v1.py imports prod_Y3_v3: NOT the edition in force (prod_Y3_v4.py); which of its functions it calls is not checked here |  grep of fill_LV5_v1.py |
| PREP_LVF_D2 (fill_LV5_v1.py) | the code of prod_Y3_v3 (an import) | fill_LV5_v1.py imports prod_Y3_v3: NOT the edition in force (prod_Y3_v4.py); which of its functions it calls is not checked here |  grep of fill_LV5_v1.py |
| PREP_LVF_D3 (fill_LV5_v1.py) | the code of prod_Y3_v3 (an import) | fill_LV5_v1.py imports prod_Y3_v3: NOT the edition in force (prod_Y3_v4.py); which of its functions it calls is not checked here |  grep of fill_LV5_v1.py |
| PREP_LVF_D4 (fill_LV5_v1.py) | the code of prod_Y3_v3 (an import) | fill_LV5_v1.py imports prod_Y3_v3: NOT the edition in force (prod_Y3_v4.py); which of its functions it calls is not checked here |  grep of fill_LV5_v1.py |
| PREP_LVF_E1 (fill_LV5_v1.py) | the code of prod_Y3_v3 (an import) | fill_LV5_v1.py imports prod_Y3_v3: NOT the edition in force (prod_Y3_v4.py); which of its functions it calls is not checked here |  grep of fill_LV5_v1.py |
| PREP_LVF_E3 (fill_LV5_v1.py) | the code of prod_Y3_v3 (an import) | fill_LV5_v1.py imports prod_Y3_v3: NOT the edition in force (prod_Y3_v4.py); which of its functions it calls is not checked here |  grep of fill_LV5_v1.py |
| PREP_LVF_Y3 (fill_LV5_v1.py) | the code of prod_Y3_v3 (an import) | fill_LV5_v1.py imports prod_Y3_v3: NOT the edition in force (prod_Y3_v4.py); which of its functions it calls is not checked here |  grep of fill_LV5_v1.py |
| FIFTHS (prod_FIFTHS_v6.py) | Y3's built part | handed in by the day build | V23 row FIFTHS, column needs: Y3 |
| LEVELS, through PREP_LVF_Y3 (fill_LV5_v1.py) | Y3's values for the LEVELS fill | the PREP row runs before LEVELS in the day build | V23 rows PREP_LVF_Y3 and LEVELS, column needs |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- Name only, no import line (a docstring, a comment or a string; nothing read through it): the edition or driver of LEVELS names prod_Y3_v3.
- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming Y3: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading Y3's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). Y3's driver: work_WIN/drive_day_Y3_v4.py 2d4d906bc4abf018, arguments '{D}', packs style script, MEM 600 MB (V23 row Y3).
- The editions of Y3 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_Y3_v1.py | d1e270383a43160d | 2026-10-04T22:57:51Z | older |
| code/prod_Y3_v2.py | 82787e0d8a5d16d7 | 2026-10-05T05:47:07Z | older |
| code/prod_Y3_v3.py | 54eabd0b7ae2d4eb | 2026-10-05T09:10:57Z | older |
| code/prod_Y3_v4.py | 452c4814f13533da | 2026-10-05T13:03:54Z | in force (V23) |

- The days, from each day folder's parts/Y3.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | Y3.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_Y3_v4.py | 16,584 | 36 | c99895caafb220cb | ab9efd5000180d69 | NO_T5 | 2026-10-05T18:33:24Z | yes |
| 20260707 | 20260707_r3 | prod_Y3_v4.py | 16,269 | 35 | e943263c77ab8431 | 2d1aea8fca1edc08 | NO_T5 | 2026-10-05T18:38:34Z | yes |
| 20260708 | 20260708_r3 | prod_Y3_v4.py | 16,458 | 36 | 53dcd63b12f6b33a | 39a257fc4da8c001 | NO_T5 | 2026-10-05T18:44:21Z | yes |
| 20260709 | 20260709_r3 | prod_Y3_v4.py | 16,395 | 31 | 2c57a592a1e039a7 | 4869f254b9c2b908 | NO_T5 | 2026-10-05T18:50:18Z | yes |
| 20260710 | 20260710_r3 | prod_Y3_v4.py | 16,542 | 26 | 9a42ba640a959ed9 | bff8f3b76d7a81c7 | NO_T5 | 2026-10-05T18:55:59Z | yes |
| 20260711 | 20260711_r3 | prod_Y3_v4.py | 18,495 | 27 | 2285c2773c919350 | 238efeacafafb027 | NO_T5 | 2026-10-05T19:01:45Z | yes |
| 20260712 | 20260712_r3 | prod_Y3_v4.py | 26,643 | 26 | 3c77b2b2a786fabb | 4e077c73e5ebb715 | NO_T5 | 2026-10-05T19:06:58Z | yes |
| 20260713 | 20260713_r3 | prod_Y3_v4.py | 24,186 | 28 | 988f200ace7eea22 | 91c112cc0f793836 | NO_T5 | 2026-10-05T19:11:52Z | yes |
| 20260714 | 20260714_r3 | prod_Y3_v4.py | 20,826 | 25 | caf03642fe01cba9 | 42ffe3b33dac82d9 | NO_T5 | 2026-10-05T19:16:52Z | yes |
| 20260715 | 20260715_r3 | prod_Y3_v4.py | 17,928 | 26 | 5c4bba194331e31d | 0878f46792f3a866 | NO_T5 | 2026-10-05T19:22:06Z | yes |
| 20260716 | 20260716_r3 | prod_Y3_v4.py | 18,138 | 23 | de254789ddbad7c5 | 644e0df6e2dd041f | NO_T5 | 2026-10-05T19:27:48Z | yes |
| 20260717 | 20260717_r3 | prod_Y3_v4.py | 18,390 | 26 | 7d854a84bbf275ab | fe9c2d9738a1743f | NO_T5 | 2026-10-05T19:33:20Z | yes |
| 20260718 | 20260718_r3 | prod_Y3_v4.py | 17,361 | 25 | c79dd5b03846731c | 4ed62b7b5ee1618e | NO_T5 | 2026-10-05T19:38:49Z | yes |
| 20260719 | 20260719_r3 | prod_Y3_v4.py | 17,718 | 22 | 523dd5b2865b5fe3 | d485cf5a8dec7862 | NO_T5 | 2026-10-05T18:27:03Z | yes |
| 20260720 | 20260720_r3 | prod_Y3_v4.py | 16,815 | 22 | 9aa3c84a880c705a | ff9d80fe15e38a0c | EQUAL | 2026-10-05T13:20:06Z | yes |
| 20260721 | 20260721_r5 | prod_Y3_v4.py | 16,500 | 24 | 64ed726b69bdda45 | 833573626d6e829b | NO_T5 | 2026-10-05T21:07:09Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_Y3_v4.py | 18,873 | 32 | 2f0f946d29590d0c | f80e73cad5c59eeb | EQUAL | 2026-10-05T13:19:57Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. Y3's baseline rows (what the push check will read)

The rows Y3 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| Y3 architecture V1 | registers/ARCH_Y3_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | Y3's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing Y3 | the registers it names | - | - |
| Y3 card V9 | registers/CARD_Y3_V9.md | 5db54644b448e8f1 | 2026-10-05T13:25:10Z | T2 (edges_check_v14 --card) | card part 5 | Y3's definition, five parts | before reading or changing Y3 | - | - | - |
| Y3 settings V3 | registers/SETTINGS_Y3_V3.tsv | 1c72cc165c646adb | 2026-10-05T13:03:32Z | T1, T2 | card part 5 | the settings as data | read by code/prod_Y3_v4.py | - | - | - |
| Y3 edges V5 | registers/EDGES_Y3_V5.tsv | 04499bcd06396bf1 | 2026-10-05T13:08:20Z | T2 | card part 5 | the 56 edge cases as data | T1 and T2 | - | - | - |
| Y3 oracle_Y3_v1.py | code/oracle_Y3_v1.py | 4fec8cdbc30c4035 | 2026-10-04T22:28:00Z | - | - | oracle_Y3_v1.py (the JUDGE lane F, 4 Oct 2026). PAPER F258. STEP 3 (test): THE INDEPENDENT READING OF Y3 other_fires, wr | not named by the card in force or V23 | - | - | - |
| Y3 oracle_Y3_v2.py | code/oracle_Y3_v2.py | 6d96f134b37cb02c | 2026-10-05T05:47:07Z | named in card part 5 | card part 5, lines 245 | oracle_Y3_v2.py (the JUDGE lane FL, 5 Oct 2026). PAPER F258. EDITION 2 = oracle_Y3_v1.py (4fec8cdbc30c4035) on the owner | the tests of card part 5 | - | - | - |
| Y3 oracle_Y3_v3.py | code/oracle_Y3_v3.py | b178f7d78bab5b43 | 2026-10-05T09:10:57Z | named in card part 5 | card part 5, lines 236, 254 | oracle_Y3_v3.py (P2A, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = oracle_Y3_v2.py (6d96f134b37cb02c) on the own | the tests of card part 5 | - | - | - |
| Y3 oracle_Y3_v4.py | code/oracle_Y3_v4.py | da815f1c561b1fbd | 2026-10-05T13:08:28Z | named in card part 5 | card part 5, lines 242, 263 | oracle_Y3_v4.py (WIN, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 4 = oracle_Y3_v3.py (b178f7d78bab5b43) written fr | the tests of card part 5 | - | - | - |
| Y3 prod_Y3_v1.py | code/prod_Y3_v1.py | d1e270383a43160d | 2026-10-04T22:57:51Z | - | - | prod_Y3_v1.py (the JUDGE lane F, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF Y3 other_fires, written from i | history; never for a new build | - | - | - |
| Y3 prod_Y3_v2.py | code/prod_Y3_v2.py | 82787e0d8a5d16d7 | 2026-10-05T05:47:07Z | - | - | prod_Y3_v2.py (the JUDGE lane FL, 5 Oct 2026). PAPER F258. EDITION 2 = prod_Y3_v1.py (d1e270383a43160d) on the owner's f | history; never for a new build | - | - | - |
| Y3 prod_Y3_v3.py | code/prod_Y3_v3.py | 54eabd0b7ae2d4eb | 2026-10-05T09:10:57Z | - | - | prod_Y3_v3.py (P2A, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = prod_Y3_v2.py (82787e0d8a5d16d7) on the owner's | history; never for a new build | - | - | - |
| Y3 prod_Y3_v4.py | code/prod_Y3_v4.py | 452c4814f13533da | 2026-10-05T13:03:54Z | T1 to T5 (card part 5) | card part 5, lines 231 on | prod_Y3_v4.py (WIN, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 4 = prod_Y3_v3.py (54eabd0b7ae2d4eb) on the owner's | the edition in force (L0B_EDITIONS_V23) | - | - | paths_v1, prod_reader_fire_list_v1, prod_stamper_v2 |
| Y3 prove_Y3_v1.py | code/prove_Y3_v1.py | 79cd5692f2a7f126 | 2026-10-04T23:04:36Z | - | - | prove_Y3_v1.py (the JUDGE lane F, 4 Oct 2026). PAPER F258. STEP 3 (test) OF Y3 other_fires; a copy of prove_A1_v2.py (th | not named by the card in force or V23 | - | - | - |
| Y3 prove_Y3_v2.py | code/prove_Y3_v2.py | 895c2c9dda48663b | 2026-10-05T05:48:16Z | named in card part 5 | card part 5, lines 246, 247 | prove_Y3_v2.py (the JUDGE lane FL, 5 Oct 2026). PAPER F258. EDITION 2 = prove_Y3_v1.py on the owner's fire-list ruling ( | the tests of card part 5 | - | - | - |
| Y3 prove_Y3_v3.py | code/prove_Y3_v3.py | 89f8a55616ecaac7 | 2026-10-05T09:10:57Z | named in card part 5 | card part 5, lines 235, 255, 256 | prove_Y3_v3.py (P2A, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = prove_Y3_v2.py (895c2c9dda48663b) for prod_Y3_ | the tests of card part 5 | - | - | - |
| Y3 prove_Y3_v4.py | code/prove_Y3_v4.py | 7337f917fab3afa5 | 2026-10-05T13:09:56Z | named in card part 5 | card part 5, lines 242, 264, 265 | prove_Y3_v4.py (WIN, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 4 = prove_Y3_v3.py (89f8a55616ecaac7) for prod_Y3_ | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_WIN/drive_day_Y3_v4.py 2d4d906bc4abf018; work_P2A/JOB5962.log 6a9458561bd16f8c; work_WIN/JOB6518.log e58b4b659e456ec4; work_WIN/drive_l0b_Y3_v4.py 608ab407a6315aed.
The shared pieces it runs on get their rows in the unit's SHARED table: code/paths_v1.py, code/prod_reader_fire_list_v1.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of Y3 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 40 (2026-10-07T00:39:53Z, SEED): prod_Y3_v4.py 452c4814f13533da; driver ${DATA_DRIVE}/judge_scratch/work_DB2/drivers_opt/drive_day_Y3_v5.py 35cc46bf7d9988d0; card CARD_Y3_V9.md 5db54644b448e8f1; status IN.

### 11a. Every installed row of Y3, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 40 | 2026-10-07T00:39:53Z | SEED | prod_Y3_v4.py | 452c4814f13533da | drive_day_Y3_v5.py | 35cc46bf7d9988d0 | CARD_Y3_V9.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V27 (DB2, board drv): driver edition, tests 8503 (37-coin root 20 Jul: rc 0, 16,815 rows, 22 coins, T5 beside, NO_T5) and 8509 (real root: T5 EQUAL ff9d80fe15e38a0c, rows 1696c3d4fde479d3 = 20260720_r4); WIN's any-day driver, in place; the fire list packs built in its folder |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_Y3_v1.py | d1e270383a43160d | never | prod_Y3_v1.py (the JUDGE lane F, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF Y3 other_fires, written from its card |
| prod_Y3_v2.py | 82787e0d8a5d16d7 | never | prod_Y3_v2.py (the JUDGE lane FL, 5 Oct 2026). PAPER F258. EDITION 2 = prod_Y3_v1.py (d1e270383a43160d) on the owner's fire-list ruling |
| prod_Y3_v3.py | 54eabd0b7ae2d4eb | never | prod_Y3_v3.py (P2A, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = prod_Y3_v2.py (82787e0d8a5d16d7) on the owner's ruling 5 of 5 Oct 2026 08:50Z (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100; DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52 rows 70 and 71, both D: the number leaves its pro ... |
| prod_Y3_v4.py | 452c4814f13533da | 40 | prod_Y3_v4.py (WIN, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 4 = prod_Y3_v3.py (54eabd0b7ae2d4eb) on the owner's WORDS ruling of |

A new edition of Y3 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
