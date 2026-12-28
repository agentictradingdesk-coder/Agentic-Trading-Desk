# E3 basis: the architecture document (edition 2)

Edition 2 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_E3_V1.md ab65c71dfd493722 with ONLY section 11 added (every edition of E3, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.

## 0. In force (registers/L0B_EDITIONS_V23.tsv 1ebab7f340067d30, row E3)

| piece | file | sha16 |
|---|---|---|
| card (edition 1, 178 lines) | registers/CARD_E3_V1.md | 0cf9c43c90c829e8 |
| settings | registers/SETTINGS_E3_V1.tsv | 1a04e6f112e4294c |
| edge cases (42) | registers/EDGES_E3_V1.tsv | f1a61a9dde08b985 |
| producer | code/prod_E3_v1.py | b6a42e765b33b18f |
| the list of its names (6) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 712 to 717 | f0d591017d6df718 |
| day driver | work_DB2/drivers_v1/drive_l0b_E3_day.py | fd51376a95c44592 |

Kind basic, needs -, status IN, MEM 1,600 MB, 1.6 s on 20 Jul (V23 row E3: kind, needs, status, mem_mb, seconds_20jul).

## 1. What it is (card part 1, lines 5 to 48)

| question | card lines |
|---|---|
| What it is | 7 to 8 |
| What it is used for | 9 to 10 |
| How to read it | 11 to 17 |
| Who reads it today, and by what rule | 18 to 26 |
| The five decisions | 27 to 38 |
| The settings | 39 to 46 |
| The scale and the limits: | 47 to 48 |

## 2. The metrics: 6 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 82 to 107). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_E3_V1.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/E3.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 712 | 43 | 9, 12, 16, 23, 32, 37 | 62, 76, 91, 93, 97 | E1 E2 E3 E7 E8 E9 E16 E17 E21 E26 E28 E30 E32 E36 E38 E39 E40 E47 E48 E49 E50 E60 E61 E62 E63 E64 E65 E70 E71 E72 E73 E74 E76 E79 (34) | 60 s / 60 s | YES | CUBE.basis_bps | yes |
| S01.any_age_off | 713 | 43 | 9, 12, 16, 23, 32, 37 | 62, 76, 91, 93, 97 | E48 E74 (2) | 60 s / 60 s | YES | - | yes |
| S02 | 714 | 44 | 9, 13, 16, 22, 33, 37 | 62, 76, 94, 95, 97 | E1 E2 E3 E7 E8 E9 E16 E17 E21 E26 E28 E30 E31 E32 E36 E39 E40 E48 E50 E66 E67 E68 E69 E70 E71 E72 E75 E76 E77 E78 E79 (31) | 60 s / 60 s | YES | basis_vel_60s | yes |
| S02.coverage | 715 | 44 | 9, 13, 16, 22, 33, 37 | 62, 76, 94, 95, 97 | E17 E28 E31 E36 E39 E66 E70 E79 (8) | 60 s / 60 s | NO | - | yes |
| S03 | 716 | 45 | 9, 13, 16, 23, 37 | 62, 76, 94, 95, 97 | E1 E3 E28 E30 E32 E50 E66 E69 E70 E71 E75 E78 (12) | 60 s / 60 s | YES | basis_vel_300s | yes |
| S03.coverage | 717 | 45 | 9, 13, 16, 23, 37 | 62, 76, 94, 95, 97 | E28 E70 (2) | 60 s / 60 s | NO | - | yes |

Notes, each with its source:
- 6 of the 6 register names are built on 21 Jul.
- Fifths NO (register column fifths): 2 names: S02.coverage, S03.coverage.
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 49 to 81)

- Part 2's headings: **Inputs** line 51; **Outputs** line 61.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_E3_v1.py): prod_stamper_v2.
- Its driver work_DB2/drivers_v1/drive_l0b_E3_day.py (sha16 on disk fd51376a95c44592) names: prod_E3_v1 (the edition in force).
- Code of code/ it imports: paths_v1.py e76599a8904cc60c, prod_reader_derivative_ticker_v2.py eff8ca4dd522a81c, prod_stamper_v2.py 3dbca3dc161f813a.
- Settings files its code names: SETTINGS_E3_V1.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/E3.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 6126 | - |
| driver | drive_l0b_E3_day.py | fd51376a95c44592 |
| driver | day_build_v1.py | 9b5d541bf4ee0dbc |
| edition | prod_E3_v1.py | b6a42e765b33b18f |
| settings | SETTINGS_E3_V1.tsv | 1a04e6f112e4294c |
| marker | derivative_ticker_v2_20260720 | 8820d20bfc7b3146 |
| marker | derivative_ticker_v2_20260721 | 93dbfdfa15fd438f |
| links | packs_E3_20260721 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 49 to 81)

- Part 2's output lines: **Outputs** line 61.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): E3.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/E3.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/E3.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/E3.manifest.tsv of each day folder: 149,760 rows, 6 names, 51 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721; 144,000 rows, 6 names, 49 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming E3: 169, 256, 571, 572.

## 5. How it is computed (card part 3, lines 82 to 107)

- Part 3's headings: **Source.** line 84; **Processing.** line 86; **Open choices (OPEN: the recommended one first, applied).** line 102.
- In the code: 32 lines marked '# M:' (32 different names) in code/prod_E3_v1.py (grep).
- Lines of the card holding the word OPEN: 93, 94, 102.

## 6. Edge cases (card part 4, lines 108 to 165; registers/EDGES_E3_V1.tsv f1a61a9dde08b985)

- 42 cases in EDGES_E3_V1.tsv: 0 shared input cases (N ids) and 42 own cases (E ids).
- Part 4's headings: **E3's own cases:** line 141.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 166 to 178)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 170 | "each case planted as real files (code/plant_E_v2.py), run through code/prod_E3_v1.py: day() at m, at() at a fire (code/prove_E3_v1.py) / every setting the case is about gives its exact answer, flags, " |
| T2 Two readings | 171 | "each case through the independent reading (code/oracle_E3_v1.py), before building: code/edges_check_v14.py --card / it equals the hand answer; the checker's self-test holds" |
| T3 Real day | 172 | "17 Sep 2026: S01 of 3 coins (BTC, PEPE as 1000PEPEUSDT, HYPE) and S02, S03 of the market, at every minute end / every value equals the independent reading run on the day's rows (parsed from the raw fi" |
| T4 Stamps and empties | 173 | "every value of the real day / the 8 stamps filled through stamp_rows; empty never 0; known_at never after as_of" |
| T5 Same bytes | 174 | "day() of 17 Sep run twice / the same hash" |
| T6 Levels | 175 | "from T3 / the per-coin and market scale written into part 1 (not in this pass)" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 171 |
| code/oracle_E3_v1.py | 886147a3d12c6dca | 171 |
| code/plant_E_v2.py | 511b40627f83843a | 170 |
| code/prod_E3_v1.py | b6a42e765b33b18f | 170 |
| code/prove_E3_v1.py | 52fec99cc00ba024 | 170 |

No runner job is named in part 5: the receipt of each result is the card's own part 5 (written by the lane that ran the tests).

## 8. Interfaces: who reads E3, and how

| reader | what it reads | how | source |
|---|---|---|---|
| PREP_LVF_A2 (fill_LV5_v1.py) | the code of prod_E3_v1 (an import) | fill_LV5_v1.py imports prod_E3_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_A4 (fill_LV5_v1.py) | the code of prod_E3_v1 (an import) | fill_LV5_v1.py imports prod_E3_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_B1 (fill_LV5_v1.py) | the code of prod_E3_v1 (an import) | fill_LV5_v1.py imports prod_E3_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_C4C6 (fill_LV5_v1.py) | the code of prod_E3_v1 (an import) | fill_LV5_v1.py imports prod_E3_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_C5 (fill_LV5_v1.py) | the code of prod_E3_v1 (an import) | fill_LV5_v1.py imports prod_E3_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_D2 (fill_LV5_v1.py) | the code of prod_E3_v1 (an import) | fill_LV5_v1.py imports prod_E3_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_D3 (fill_LV5_v1.py) | the code of prod_E3_v1 (an import) | fill_LV5_v1.py imports prod_E3_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_D4 (fill_LV5_v1.py) | the code of prod_E3_v1 (an import) | fill_LV5_v1.py imports prod_E3_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_E1 (fill_LV5_v1.py) | the code of prod_E3_v1 (an import) | fill_LV5_v1.py imports prod_E3_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_E3 (fill_LV5_v1.py) | the code of prod_E3_v1 (an import) | fill_LV5_v1.py imports prod_E3_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_Y3 (fill_LV5_v1.py) | the code of prod_E3_v1 (an import) | fill_LV5_v1.py imports prod_E3_v1: the edition in force |  grep of fill_LV5_v1.py |
| FIFTHS (prod_FIFTHS_v6.py) | E3's built part | handed in by the day build | V23 row FIFTHS, column needs: E3 |
| HEALTH (prod_HEALTH_v5.py) | E3's built part | handed in by the day build | V23 row HEALTH, column needs: E3 |
| LEVELS, through PREP_LVF_E3 (fill_LV5_v1.py) | E3's values for the LEVELS fill | the PREP row runs before LEVELS in the day build | V23 rows PREP_LVF_E3 and LEVELS, column needs |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- Name only, no import line (a docstring, a comment or a string; nothing read through it): the edition or driver of LEVELS names prod_E3_v1.
- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming E3: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading E3's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). E3's driver: work_DB2/drivers_v1/drive_l0b_E3_day.py fd51376a95c44592, arguments '{D}', packs style driver_dir, MEM 1,600 MB (V23 row E3).
- The editions of E3 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_E3_v1.py | b6a42e765b33b18f | 2026-10-05T00:48:00Z | in force (V23) |

- The days, from each day folder's parts/E3.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | E3.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_E3_v1.py | 149,760 | 51 | dde9d84091782fb1 | 55e3afdbce3625e3 | NO_T5 | 2026-10-05T15:34:57Z | yes |
| 20260707 | 20260707_r3 | prod_E3_v1.py | 149,760 | 51 | 855e7dd54f99483d | 96c71df2e3ce2bb3 | NO_T5 | 2026-10-05T15:53:41Z | yes |
| 20260708 | 20260708_r3 | prod_E3_v1.py | 149,760 | 51 | 11505c0e129f31d5 | 39eaa0fab386b4e4 | NO_T5 | 2026-10-05T16:14:04Z | yes |
| 20260709 | 20260709_r3 | prod_E3_v1.py | 149,760 | 51 | 7555be54ad22947b | ee5d251e9a2cdd13 | NO_T5 | 2026-10-05T16:37:31Z | yes |
| 20260710 | 20260710_r3 | prod_E3_v1.py | 149,760 | 51 | 83cf113c94288f30 | 0572e15f95e4a400 | NO_T5 | 2026-10-05T16:48:46Z | yes |
| 20260711 | 20260711_r3 | prod_E3_v1.py | 149,760 | 51 | 3955383fe5ec704b | d03145803724bed6 | NO_T5 | 2026-10-05T16:25:07Z | yes |
| 20260712 | 20260712_r3 | prod_E3_v1.py | 149,760 | 51 | b8ea1b7898bf8043 | 797f4a58fa5c6792 | NO_T5 | 2026-10-05T16:02:11Z | yes |
| 20260713 | 20260713_r3 | prod_E3_v1.py | 149,760 | 51 | f899eed085322ec8 | 0bba924dcef849cb | NO_T5 | 2026-10-05T15:32:31Z | yes |
| 20260714 | 20260714_r3 | prod_E3_v1.py | 149,760 | 51 | c72f7961441e3bc1 | 9329aa0086a1e543 | NO_T5 | 2026-10-05T15:19:05Z | yes |
| 20260715 | 20260715_r3 | prod_E3_v1.py | 149,760 | 51 | fb39dfaeb8684b54 | 1ebfe1cf4685b8ff | NO_T5 | 2026-10-05T15:06:19Z | yes |
| 20260716 | 20260716_r3 | prod_E3_v1.py | 149,760 | 51 | 7b09e6ff67b34629 | 97e734999688133f | NO_T5 | 2026-10-05T14:47:33Z | yes |
| 20260717 | 20260717_r3 | prod_E3_v1.py | 149,760 | 51 | bfa59ce09cf8f0ea | 45b2d447114ea3c8 | NO_T5 | 2026-10-05T14:17:20Z | yes |
| 20260718 | 20260718_r3 | prod_E3_v1.py | 149,760 | 51 | 0bc57c3ae7fd9efe | ab929011c0127aa7 | NO_T5 | 2026-10-05T13:56:38Z | yes |
| 20260719 | 20260719_r3 | prod_E3_v1.py | 149,760 | 51 | 7f9f789aaf66b313 | 7d35d43b7546db41 | NO_T5 | 2026-10-05T13:52:33Z | yes |
| 20260720 | 20260720_r3 | prod_E3_v1.py | 149,760 | 51 | f6c32102b5bb65e7 | 3a50b2232dca5aff | NO_T5 | 2026-10-05T07:10:16Z | yes |
| 20260721 | 20260721_r5 | prod_E3_v1.py | 149,760 | 51 | 68d4f0e8c54cce5e | c205b61186f10471 | NO_T5 | 2026-10-05T10:27:46Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_E3_v1.py | 144,000 | 49 | 95ff35d6694bc4cb | 7db82327ab92e6b4 | EQUAL | 2026-10-05T06:22:53Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. E3's baseline rows (what the push check will read)

The rows E3 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| E3 architecture V1 | registers/ARCH_E3_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | E3's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing E3 | the registers it names | - | - |
| E3 card V1 | registers/CARD_E3_V1.md | 0cf9c43c90c829e8 | 2026-10-05T00:43:33Z | T2 (edges_check_v14 --card) | card part 5 | E3's definition, five parts | before reading or changing E3 | - | - | - |
| E3 settings V1 | registers/SETTINGS_E3_V1.tsv | 1a04e6f112e4294c | 2026-10-05T00:45:21Z | T1, T2 | card part 5 | the settings as data | read by code/prod_E3_v1.py | - | - | - |
| E3 edges V1 | registers/EDGES_E3_V1.tsv | f1a61a9dde08b985 | 2026-10-05T00:45:57Z | T2 | card part 5 | the 42 edge cases as data | T1 and T2 | - | - | - |
| E3 oracle_E3_v1.py | code/oracle_E3_v1.py | 886147a3d12c6dca | 2026-10-05T00:46:53Z | named in card part 5 | card part 5, lines 171 | oracle_E3_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test), T2: THE INDEPENDENT READING OF E3 basis, writte | the tests of card part 5 | - | - | - |
| E3 oracle_E3_v2.py | code/oracle_E3_v2.py | 1977dd3517176d93 | 2026-10-05T00:51:48Z | - | - | oracle_E3_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test), T3. Edition 2 = edition 1 (oracle_E3_v1.py, imp | not named by the card in force or V23 | - | - | - |
| E3 prod_E3_v1.py | code/prod_E3_v1.py | b6a42e765b33b18f | 2026-10-05T00:48:00Z | T1 to T5 (card part 5) | card part 5, lines 166 on | prod_E3_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF E3 basis, written from its card | the edition in force (L0B_EDITIONS_V23) | - | - | paths_v1, prod_reader_derivative_ticker_v2, prod_stamper_v2 |
| E3 prove_E3_v1.py | code/prove_E3_v1.py | 52fec99cc00ba024 | 2026-10-05T00:49:09Z | named in card part 5 | card part 5, lines 170 | prove_E3_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test) of E3 basis, made from prove_E2_v1.py (affdfdde01 | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v1/drive_l0b_E3_day.py fd51376a95c44592.
The shared pieces it runs on get their rows in the unit's SHARED table: code/paths_v1.py, code/prod_reader_derivative_ticker_v2.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of E3 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 30 (2026-10-07T00:39:53Z, SEED): prod_E3_v1.py b6a42e765b33b18f; driver ${DATA_DRIVE}/judge_scratch/work_DB2/drivers_v1/drive_l0b_E3_day.py fd51376a95c44592; card CARD_E3_V1.md 0cf9c43c90c829e8; status IN.

### 11a. Every installed row of E3, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 30 | 2026-10-07T00:39:53Z | SEED | prod_E3_v1.py | b6a42e765b33b18f | drive_l0b_E3_day.py | fd51376a95c44592 | CARD_E3_V1.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | - |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_E3_v1.py | b6a42e765b33b18f | 30 | prod_E3_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF E3 basis, written from its card |

A new edition of E3 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
