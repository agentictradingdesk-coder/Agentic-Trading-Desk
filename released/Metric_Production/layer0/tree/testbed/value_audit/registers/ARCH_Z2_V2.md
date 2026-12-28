# Z2 news_flow: the architecture document (edition 2)

Edition 2 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_Z2_V1.md dd95763d80f152c7 with ONLY section 11 added (every edition of Z2, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.

## 0. In force (registers/L0B_EDITIONS_V23.tsv 1ebab7f340067d30, row Z2)

| piece | file | sha16 |
|---|---|---|
| card (edition 3, 198 lines) | registers/CARD_Z2_V3.md | 3491aa675341dc20 |
| settings | registers/SETTINGS_Z2_V1.tsv | 9356d1b297015d07 |
| edge cases (41) | registers/EDGES_Z2_V2.tsv | 5ee300bf7964dea3 |
| producer | code/prod_Z2_v2.py | 5627b9f0aa360bb2 |
| the list of its names (10) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 757 to 766 | f0d591017d6df718 |
| day driver | work_Z2S/drive_l0b_Z2v2_day.py | fec97e0ef71ab47d |

Kind basic, needs -, status IN, MEM 600 MB, 1 s on 20 Jul (V23 row Z2: kind, needs, status, mem_mb, seconds_20jul).

## 1. What it is (card part 1, lines 5 to 45)

| question | card lines |
|---|---|
| What it is | 7 to 8 |
| What it is used for | 9 to 10 |
| How to read it | 11 to 17 |
| Who reads it today, and by what rule | 18 to 23 |
| The five decisions | 24 to 33 |
| The scale and the limits | 34 to 35 |
| The settings | 36 to 45 |

## 2. The metrics: 10 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 77 to 106). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_Z2_V2.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/Z2.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 757 | 40 | 9, 22, 32 | 56, 65, 88, 90, 92, 93, 94, 96, 100 | E1 E2 E3 E4 E5 E6 E7 E8 E12 E13 E14 E15 E16 E17 E18 E19 E20 E21 E22 E26 E27 E28 E29 E30 E31 E32 E33 E35 E38 E39 E40 (31) | AT_TIMES each 15-minute GDELT batch (96 a day) / 60 s | NO | O.gdelt_rows_15m | yes |
| S01.lag30_off | 758 | 40 | 9, 22, 32 | 56, 65, 71, 88, 90, 92, 93, 94, 96, 100 | E6 E33 (2) | AT_TIMES each 15-minute GDELT batch (96 a day) / 60 s | NO | - | yes |
| S02 | 759 | 41 | 9, 15, 22, 32 | 56, 65, 88, 92, 93, 94, 96 | E1 E2 E3 E7 E12 E31 E35 (7) | AT_TIMES each 15-minute GDELT batch (96 a day) / 60 s | NO | O.gdelt_crypto_rows_15m | yes |
| S02.lag30_off | 760 | 41 | 9, 15, 22, 32 | 56, 65, 71, 88, 92, 93, 94, 96 | none (0) | AT_TIMES each 15-minute GDELT batch (96 a day) / 60 s | NO | - | yes |
| S03 | 761 | 42 | 9, 22, 29 | 56, 65, 89, 92, 93, 94, 96 | E1 E2 E3 E8 E9 E10 E11 E12 E13 E16 E31 E35 (12) | AT_TIMES each 15-minute GDELT batch (96 a day) / 60 s | NO | O.gdelt_tone_mean | yes |
| S03.lag30_off | 762 | 42 | 9, 22, 29 | 56, 65, 71, 89, 92, 93, 94, 96 | none (0) | AT_TIMES each 15-minute GDELT batch (96 a day) / 60 s | NO | - | yes |
| S04 | 763 | 43 | 9, 14, 22, 28, 30, 32 | 56, 65, 90, 91, 92, 93, 94, 96, 104 | E1 E2 E3 E4 E6 E7 E8 E12 E13 E16 E18 E19 E20 E21 E22 E23 E24 E25 E26 E28 E29 E30 E37 E42 (24) | AT_TIMES each 15-minute GDELT batch (96 a day) / 60 s | NO | O.gdelt_burst_z | yes |
| S04.lag30_off | 764 | 43 | 9, 14, 22, 28, 30, 32 | 56, 65, 71, 90, 91, 92, 93, 94, 96, 104 | E6 (1) | AT_TIMES each 15-minute GDELT batch (96 a day) / 60 s | NO | - | yes |
| S05 | 765 | 44 | 9, 14, 22, 30 | 56, 65, 68, 91, 94, 96, 104 | E1 E2 E3 E12 E13 E20 E21 E22 E27 E28 E36 E37 E38 E39 E40 E41 E42 (17) | AT_TIMES each 15-minute GDELT batch (96 a day) / 60 s | NO | O.gdelt_burst_status | yes |
| S05.lag30_off | 766 | 44 | 9, 14, 22, 30 | 56, 65, 68, 71, 91, 94, 96, 104 | none (0) | AT_TIMES each 15-minute GDELT batch (96 a day) / 60 s | NO | - | yes |

Notes, each with its source:
- 10 of the 10 register names are built on 21 Jul.
- 10 names have a ruled clock other than the clock built today: S01, S01.lag30_off, S02, S02.lag30_off, S03, S03.lag30_off, S04, S04.lag30_off, S05, S05.lag30_off (the register's column clock_why, on each name's row, says why).
- Fifths NO (register column fifths): 10 names: S01, S01.lag30_off, S02, S02.lag30_off, S03, S03.lag30_off, S04, S04.lag30_off, S05, S05.lag30_off.
- The register rows were written for prod_Z2_v1.py; the edition in force is prod_Z2_v2.py (V23).
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 46 to 76)

- Part 2's headings: **Inputs** line 48; **Outputs** line 56.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_Z2_v2.py): prod_Z2_v1 (NOT the edition in force: prod_Z2_v2.py); prod_stamper_v2.
- Its driver work_Z2S/drive_l0b_Z2v2_day.py (sha16 on disk fec97e0ef71ab47d) names: prod_Z2_v2 (the edition in force).
- Code of code/ it imports: paths_v1.py e76599a8904cc60c, prod_reader_news_v1.py 3686aeac1ae2a21f, prod_stamper_v2.py 3dbca3dc161f813a.
- Settings files its code names: SETTINGS_Z2_V1.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/Z2.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 6881 | - |
| driver | drive_l0b_Z2v2_day.py | fec97e0ef71ab47d |
| driver | day_build_v25.py | be9535529946ec83 |
| edition | prod_Z2_v2.py | 5627b9f0aa360bb2 |
| settings | SETTINGS_Z2_V1.tsv | 9356d1b297015d07 |
| marker | news_v1_20260719 | 6b657253cf6a5fa9 |
| marker | news_v1_20260720 | a79a79f08bbeb01b |
| marker | news_v1_20260721 | 5420a7d71c1e22d7 |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 46 to 76)

- Part 2's output lines: **Outputs** line 56.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): Z2.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/Z2.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/Z2.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/Z2.manifest.tsv of each day folder: 14,400 rows, 10 names, 1 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721, 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming Z2: 107, 171, 211, 258, 576, 577, 578, 712.

## 5. How it is computed (card part 3, lines 77 to 106)

- Part 3's headings: **Source.** line 79; **Processing.** line 83; **Choices no record decides** line 99.
- In the code: 34 lines marked '# M:' (34 different names) in code/prod_Z2_v2.py (grep).
- Lines of the card holding the word OPEN: 3, 84, 86, 88, 89, 90, 91, 96, 99, 100, 101, 102, 103, 104, 105.

## 6. Edge cases (card part 4, lines 107 to 170; registers/EDGES_Z2_V2.tsv 5ee300bf7964dea3)

- 41 cases in EDGES_Z2_V2.tsv: 0 shared input cases (N ids) and 41 own cases (E ids).
- Part 4's headings: **Z2's own cases:** line 132.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 171 to 198)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 175 | "each case planted as files (code/plant_Y_v1.py: the GDELT day files of D-2 to D and the manifest), run through the producer: a minute end through day() at m, a fire through at() / every setting the ca" |
| T2 Two readings | 176 | "each case through the independent reading (code/oracle_Z2_v2.py), before building: edges_check_v14.py --card / it equals the hand answer" |
| T3 Real days | 177 | "20 and 21 Jul (20260720, 20260721: days with rows, the outside check's days), 17 Sep (20260917: no GDELT file, every value NO_FILE) and 19 Aug (20260819: a day with rows and a baseline hole): every se" |
| T4 Stamps and empties | 178 | "every value of T3 through stamp_rows / the 8 stamps filled; empty never 0; known_at never after as_of" |
| T5 Same bytes | 179 | "each day built twice / the same hash" |
| T6 Levels | 180 | "from T3 / the scale written (part 1)" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 176, 183, 191 |
| code/oracle_Z2_v1.py | d45096b41be89386 | 183 |
| code/oracle_Z2_v2.py | 7b199a0600504e8a | 176, 177, 190 |
| code/plant_Y_v1.py | 63fb71e4e7a2432d | 175 |
| code/prod_Z2_v2.py | 5627b9f0aa360bb2 | 190 |
| code/prove_Z2_v1.py | b0255cabf39e3178 | 184 |
| code/prove_Z2_v2.py | 142fafea397f2515 | 190, 192 |
| work_Z2S/JOB6743.log | 69fcc039ab4052de | 190 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 5017 | orch1_20260817/runner/Q_JUDGE/logs/5017_judge_Z2_realdays.status; orch1_20260817/runner/Q_JUDGE/logs/5017_judge_Z2_realdays.log | 186 |
| 6743 | orch1_20260817/runner/Q_JUDGE/logs/6743_judge_Z2v2_tests.status; orch1_20260817/runner/Q_JUDGE/logs/6743_judge_Z2v2_tests.log | 190, 192, 193, 194 |

## 8. Interfaces: who reads Z2, and how

| reader | what it reads | how | source |
|---|---|---|---|
| WORDS (prod_WORDS_v7.py) | Z2's built part | handed in by the day build | V23 row WORDS, column needs: Z2 |
| HEALTH (prod_HEALTH_v5.py) | Z2's built part | handed in by the day build | V23 row HEALTH, column needs: Z2 |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming Z2: 86.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading Z2's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). Z2's driver: work_Z2S/drive_l0b_Z2v2_day.py fec97e0ef71ab47d, arguments '{D} {T5REC}', packs style script, MEM 600 MB (V23 row Z2).
- The editions of Z2 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_Z2_v1.py | 94384b5ea9c86d93 | 2026-10-05T00:27:06Z | older |
| code/prod_Z2_v2.py | 5627b9f0aa360bb2 | 2026-10-05T17:11:44Z | in force (V23) |

- The days, from each day folder's parts/Z2.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | Z2.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_Z2_v2.py | 14,400 | 1 | 4d037977c8657ea6 | 87620fa536ed0573 | NO_T5 | 2026-10-05T22:59:08Z | yes |
| 20260707 | 20260707_r3 | prod_Z2_v2.py | 14,400 | 1 | f53f2372990c1a1d | 29fcda21e433efbb | NO_T5 | 2026-10-05T22:59:08Z | yes |
| 20260708 | 20260708_r3 | prod_Z2_v2.py | 14,400 | 1 | c2d131cde4322272 | fd054025472e0cef | NO_T5 | 2026-10-05T22:59:08Z | yes |
| 20260709 | 20260709_r3 | prod_Z2_v2.py | 14,400 | 1 | 07680dd34295b95d | 493ce4ac832187d0 | NO_T5 | 2026-10-05T22:59:08Z | yes |
| 20260710 | 20260710_r3 | prod_Z2_v2.py | 14,400 | 1 | cf7b29e8297974c5 | 7da293ae9e6a647b | NO_T5 | 2026-10-05T22:59:09Z | yes |
| 20260711 | 20260711_r3 | prod_Z2_v2.py | 14,400 | 1 | fbc643856602fc21 | a5ad4b5b9a5d9e6f | NO_T5 | 2026-10-05T22:59:09Z | yes |
| 20260712 | 20260712_r3 | prod_Z2_v2.py | 14,400 | 1 | c2e6b82ef85273ed | fcf5a1ed46bc3ef1 | NO_T5 | 2026-10-05T22:59:10Z | yes |
| 20260713 | 20260713_r3 | prod_Z2_v2.py | 14,400 | 1 | f6994528e34c6d6a | 14e0e2fcc90f224e | NO_T5 | 2026-10-05T22:59:10Z | yes |
| 20260714 | 20260714_r3 | prod_Z2_v2.py | 14,400 | 1 | 60f9f2a635f08201 | 65ba81a8bb2c83c2 | NO_T5 | 2026-10-05T22:59:11Z | yes |
| 20260715 | 20260715_r3 | prod_Z2_v2.py | 14,400 | 1 | 122dfb630d9277be | 53736788020a98a0 | NO_T5 | 2026-10-05T22:59:11Z | yes |
| 20260716 | 20260716_r3 | prod_Z2_v2.py | 14,400 | 1 | 4ec018a2712f2b97 | 31d4c4481a445fda | NO_T5 | 2026-10-05T22:59:12Z | yes |
| 20260717 | 20260717_r3 | prod_Z2_v2.py | 14,400 | 1 | 717b043730822181 | bcfc64dfd722b505 | NO_T5 | 2026-10-05T22:59:12Z | yes |
| 20260718 | 20260718_r3 | prod_Z2_v2.py | 14,400 | 1 | 4cf381804765fd03 | 64cc9c8040f74f5c | NO_T5 | 2026-10-05T22:59:13Z | yes |
| 20260719 | 20260719_r3 | prod_Z2_v2.py | 14,400 | 1 | e50d9d0a6d397b29 | e2582e61ec7676e2 | NO_T5 | 2026-10-05T22:59:13Z | yes |
| 20260720 | 20260720_r3 | prod_Z2_v2.py | 14,400 | 1 | 3d23ca268b13e029 | dd26bf7afa7f49ef | EQUAL | 2026-10-05T17:24:43Z | yes |
| 20260721 | 20260721_r5 | prod_Z2_v2.py | 14,400 | 1 | 6e2500eff6eb3d8d | 8c7645a950e8f440 | EQUAL | 2026-10-05T21:07:09Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_Z2_v2.py | 14,400 | 1 | e9f7928f6e4ad5db | c0cebc9170c1e6d1 | EQUAL | 2026-10-05T17:25:04Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. Z2's baseline rows (what the push check will read)

The rows Z2 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| Z2 architecture V1 | registers/ARCH_Z2_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | Z2's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing Z2 | the registers it names | - | - |
| Z2 card V3 | registers/CARD_Z2_V3.md | 3491aa675341dc20 | 2026-10-05T17:22:12Z | T2 (edges_check_v14 --card) | card part 5 | Z2's definition, five parts | before reading or changing Z2 | - | - | - |
| Z2 settings V1 | registers/SETTINGS_Z2_V1.tsv | 9356d1b297015d07 | 2026-10-05T00:03:06Z | T1, T2 | card part 5 | the settings as data | read by code/prod_Z2_v2.py | - | - | - |
| Z2 edges V2 | registers/EDGES_Z2_V2.tsv | 5ee300bf7964dea3 | 2026-10-05T17:13:46Z | T2 | card part 5 | the 41 edge cases as data | T1 and T2 | - | - | - |
| Z2 oracle_Z2_v1.py | code/oracle_Z2_v1.py | d45096b41be89386 | 2026-10-05T00:14:09Z | named in card part 5 | card part 5, lines 183 | oracle_Z2_v1.py (the JUDGE lane F, 4 Oct 2026). PAPER F258. STEP 3 (test): THE INDEPENDENT READING OF Z2 news_flow, writ | the tests of card part 5 | - | - | - |
| Z2 oracle_Z2_v2.py | code/oracle_Z2_v2.py | 7b199a0600504e8a | 2026-10-05T17:14:25Z | named in card part 5 | card part 5, lines 176, 177, 190 | oracle_Z2_v2.py (edition 2: Z2S for the JUDGE, 5 Oct 2026, board item 1m; edition 1 oracle_Z2_v1.py d45096b41be89386 by  | the tests of card part 5 | - | - | - |
| Z2 prod_Z2_v1.py | code/prod_Z2_v1.py | 94384b5ea9c86d93 | 2026-10-05T00:27:06Z | - | - | prod_Z2_v1.py (the JUDGE lane F, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF Z2 news_flow, written from its | history; never for a new build | - | - | - |
| Z2 prod_Z2_v2.py | code/prod_Z2_v2.py | 5627b9f0aa360bb2 | 2026-10-05T17:11:44Z | T1 to T5 (card part 5) | card part 5, lines 171 on | prod_Z2_v2.py (edition 2: Z2S for the JUDGE, 5 Oct 2026, board item 1m; edition 1 prod_Z2_v1.py 94384b5ea9c86d93 by the  | the edition in force (L0B_EDITIONS_V23) | - | - | paths_v1, prod_reader_news_v1, prod_stamper_v2 |
| Z2 prove_Z2_v1.py | code/prove_Z2_v1.py | b0255cabf39e3178 | 2026-10-05T00:27:06Z | named in card part 5 | card part 5, lines 184 | prove_Z2_v1.py (the JUDGE lane F, 4 Oct 2026). PAPER F258. STEP 3 (test) OF Z2 news_flow; a copy of prove_Z1_v1.py (the  | the tests of card part 5 | - | - | - |
| Z2 prove_Z2_v2.py | code/prove_Z2_v2.py | 142fafea397f2515 | 2026-10-05T17:16:04Z | named in card part 5 | card part 5, lines 190, 192 | prove_Z2_v2.py (edition 2: Z2S for the JUDGE, 5 Oct 2026, board item 1m; edition 1 prove_Z2_v1.py b0255cabf39e3178 by th | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_Z2S/drive_l0b_Z2v2_day.py fec97e0ef71ab47d; work_Z2S/JOB6743.log 69fcc039ab4052de.
The shared pieces it runs on get their rows in the unit's SHARED table: code/paths_v1.py, code/prod_reader_news_v1.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of Z2 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 32 (2026-10-07T00:39:53Z, SEED): prod_Z2_v2.py 5627b9f0aa360bb2; driver ${DATA_DRIVE}/judge_scratch/work_Z2S/drive_l0b_Z2v2_day.py fec97e0ef71ab47d; card CARD_Z2_V3.md 3491aa675341dc20; status IN.

### 11a. Every installed row of Z2, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 32 | 2026-10-07T00:39:53Z | SEED | prod_Z2_v2.py | 5627b9f0aa360bb2 | drive_l0b_Z2v2_day.py | fec97e0ef71ab47d | CARD_Z2_V3.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V10: Z2 edition 2 (Z2S PACKAGE DONE 17:27:37Z; the stamp of S05); was prod_Z2_v1.py 94384b5ea9c86d93; V11: 21 Jul checked against its T5 of job 6743 |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_Z2_v1.py | 94384b5ea9c86d93 | never | prod_Z2_v1.py (the JUDGE lane F, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF Z2 news_flow, written from its card |
| prod_Z2_v2.py | 5627b9f0aa360bb2 | 32 | prod_Z2_v2.py (edition 2: Z2S for the JUDGE, 5 Oct 2026, board item 1m; edition 1 prod_Z2_v1.py 94384b5ea9c86d93 by the JUDGE lane F, 4 Oct |

A new edition of Z2 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
