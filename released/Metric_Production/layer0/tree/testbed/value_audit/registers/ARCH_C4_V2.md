# C4 volatility: the architecture document (edition 2)

Edition 2 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_C4_V1.md ac35264158245c3a with ONLY section 11 added (every edition of C4, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.

## 0. In force (registers/L0B_EDITIONS_V23.tsv 1ebab7f340067d30, row C4)

| piece | file | sha16 |
|---|---|---|
| card (edition 2, 248 lines) | registers/CARD_C4_V2.md | c322434e68c83073 |
| settings | registers/SETTINGS_C4_V1.tsv | f8878fc4c602285b |
| edge cases (53) | registers/EDGES_C4_V1.tsv | 8ee3167187005b0e |
| producer | code/prod_C4_v1.py | 9540eb256ac9d200 |
| the list of its names (34) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 319 to 352 | f0d591017d6df718 |
| day driver | work_DB2/drivers_v1/drive_l0b_C4_day.py | cdd400dcdeda3398 |

Kind basic, needs -, status IN, MEM 10,300 MB, 90.7 s on 20 Jul (V23 row C4: kind, needs, status, mem_mb, seconds_20jul).

## 1. What it is (card part 1, lines 5 to 83)

| question | card lines |
|---|---|
| What it is | 7 to 8 |
| What it is used for | 9 to 10 |
| How to read it | 11 to 19 |
| Who reads it today, and by what rule | 20 to 37 |
| The five decisions | 38 to 47 |
| The settings | 48 to 63 |
| The scale and the limits | 64 to 83 |

## 2. The metrics: 34 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 117 to 158). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_C4_V1.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/C4.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 319 | 52 | 7, 9, 12, 17, 34, 68, 80 | 98, 112, 134, 139, 144, 148, 156 | E1 E2 E3 E4 E7 E8 E9 E16 E21 E21a E26 E26a E26b E28 E30 E36 E38 E40 E47 E48 E49 E50 E60 E61 E66 E67 E68 E70 E71 E72 E73 E73a E76 E77 E78 E79 E80 E81 E82 E85 E86 E86a E88 (43) | 60 s / 60 s | YES | R.rv5_pct | yes |
| S01.quotes_off | 320 | 52 | 7, 9, 12, 17, 34, 68, 80 | 98, 112, 134, 139, 144, 148, 156 | E26 E79 (2) | 60 s / 60 s | YES | - | yes |
| S01.step60_off | 321 | 52 | 7, 9, 12, 17, 34, 68, 80 | 98, 112, 134, 139, 144, 148, 156 | E61 (1) | 60 s / 60 s | YES | - | yes |
| S02 | 322 | 53 | 7, 9, 12, 34, 69 | 98, 112, 134, 139, 144, 156 | E1 E21 E28 E60 E61 E66 E72 E73a E85 (9) | 60 s / 60 s | YES | R.rv60_pct | yes |
| S02.quotes_off | 323 | 53 | 7, 9, 12, 34, 69 | 98, 112, 134, 139, 144, 156 | none (0) | 60 s / 60 s | YES | - | yes |
| S02.step60_off | 324 | 53 | 7, 9, 12, 34, 69 | 98, 112, 134, 139, 144, 148, 156 | none (0) | 60 s / 60 s | YES | - | yes |
| S03 | 325 | 54 | 7, 9, 12, 17, 34, 70, 80, 81 | 90, 98, 112, 134, 139, 144, 156 | E1 E7 E26a E26b E28 E38 E60 E77 (8) | 60 s / 60 s | YES | R.rv24h_pct | yes |
| S03.quotes_off | 326 | 54 | 7, 9, 12, 17, 34, 70, 80, 81 | 90, 98, 112, 134, 139, 144, 156 | none (0) | 60 s / 60 s | YES | - | yes |
| S03.step60_off | 327 | 54 | 7, 9, 12, 17, 34, 70, 80, 81 | 90, 98, 112, 134, 139, 144, 148, 156 | none (0) | 60 s / 60 s | YES | - | yes |
| S04 | 328 | 55 | 7, 9, 13, 15, 17, 34, 46, 71 | 98, 112, 135, 139, 140, 144, 150, 156 | E1 E4 E16 E28 E60 E66 E67 E72 (8) | 60 s / 60 s | YES | R.rv5_over_rv60 | yes |
| S04.plain_off | 329 | 55 | 7, 9, 13, 15, 17, 34, 46, 71 | 98, 112, 135, 139, 140, 144, 150, 156 | E60 (1) | 60 s / 60 s | YES | - | yes |
| S04.quotes_off | 330 | 55 | 7, 9, 13, 15, 17, 34, 46, 71 | 98, 112, 135, 139, 140, 144, 150, 156 | none (0) | 60 s / 60 s | YES | - | yes |
| S04.step60_off | 331 | 55 | 7, 9, 13, 15, 17, 34, 46, 71 | 98, 112, 135, 139, 140, 144, 148, 150, 156 | none (0) | 60 s / 60 s | YES | - | yes |
| S05 | 332 | 56 | 7, 9, 13, 15, 17, 34, 46, 72, 81 | 90, 98, 112, 135, 139, 140, 144, 150, 156 | E1 E26a E26b E28 E38 E60 E77 (7) | 60 s / 60 s | YES | R.rv60_over_rv24h | yes |
| S05.plain_off | 333 | 56 | 7, 9, 13, 15, 17, 34, 46, 72, 81 | 90, 98, 112, 135, 139, 140, 144, 150, 156 | E60 (1) | 60 s / 60 s | YES | - | yes |
| S05.quotes_off | 334 | 56 | 7, 9, 13, 15, 17, 34, 46, 72, 81 | 90, 98, 112, 135, 139, 140, 144, 150, 156 | none (0) | 60 s / 60 s | YES | - | yes |
| S05.step60_off | 335 | 56 | 7, 9, 13, 15, 17, 34, 46, 72, 81 | 90, 98, 112, 135, 139, 140, 144, 148, 150, 156 | none (0) | 60 s / 60 s | YES | - | yes |
| S06 | 336 | 57 | 7, 9, 14, 25, 26, 42, 44, 73 | 98, 112, 136, 139, 144 | E1 E2 E3 E4 E7 E26 E28 E30 E36 E40 E49 E50 E60 E61 E62 E63 E64 E65 E68 E69 E75 E78 E79 E80 E81 E84 (26) | 60 s / 60 s | YES | er_30m | yes |
| S06.quotes_off | 337 | 57 | 7, 9, 14, 25, 26, 42, 44, 73 | 98, 112, 136, 139, 144 | E79 (1) | 60 s / 60 s | YES | - | yes |
| S06.step1_off | 338 | 57 | 7, 9, 14, 25, 26, 42, 44, 73 | 98, 112, 136, 139, 144, 149 | E61 (1) | 60 s / 60 s | YES | - | yes |
| S07 | 339 | 58 | 7, 9, 14, 24, 42, 44, 74 | 98, 112, 136, 139, 144 | E1 E28 E60 E62 E69 E75 (6) | 60 s / 60 s | YES | er_2h | yes |
| S07.quotes_off | 340 | 58 | 7, 9, 14, 24, 42, 44, 74 | 98, 112, 136, 139, 144 | none (0) | 60 s / 60 s | YES | - | yes |
| S07.step1_off | 341 | 58 | 7, 9, 14, 24, 42, 44, 74 | 98, 112, 136, 139, 144, 149 | none (0) | 60 s / 60 s | YES | - | yes |
| S08 | 342 | 59 | 7, 9, 14, 16, 26, 27, 28, 29, 42, 44, 75 | 98, 112, 136, 139, 142, 144 | E1 E8 E9 E28 E30 E48 E50 E60 E61 E62 E63 E64a E64b E65 E65a E80 E81 E82 E88 (19) | 60 s / 60 s | YES | er_3h | yes |
| S08.quotes_off | 343 | 59 | 7, 9, 14, 16, 26, 27, 28, 29, 42, 44, 75 | 98, 112, 136, 139, 142, 144 | none (0) | 60 s / 60 s | YES | - | yes |
| S08.step1_off | 344 | 59 | 7, 9, 14, 16, 26, 27, 28, 29, 42, 44, 75 | 98, 112, 136, 139, 142, 144, 149 | E61 (1) | 60 s / 60 s | YES | - | yes |
| S09 | 345 | 60 | 7, 9, 14, 16, 32, 33, 43, 76 | 98, 112, 136, 139, 142, 144 | E1 E28 E60 E62 E63 E64 E64a E64b E65 E65a E80 (11) | 60 s / 60 s | YES | er_3h_signed | yes |
| S09.quotes_off | 346 | 60 | 7, 9, 14, 16, 32, 33, 43, 76 | 98, 112, 136, 139, 142, 144 | none (0) | 60 s / 60 s | YES | - | yes |
| S09.step1_off | 347 | 60 | 7, 9, 14, 16, 32, 33, 43, 76 | 98, 112, 136, 139, 142, 144, 149 | none (0) | 60 s / 60 s | YES | - | yes |
| S10 | 348 | 61 | 7, 9, 13, 15, 30, 31, 42, 46, 77, 81 | 98, 112, 137, 139, 140, 144, 150 | E1 E3 E4 E28 E36 E60 E61 E75 E79 E81 E84 (11) | 60 s / 60 s | YES | volx | yes |
| S10.plain_off | 349 | 61 | 7, 9, 13, 15, 30, 31, 42, 46, 77, 81 | 98, 112, 137, 139, 140, 144, 150 | E60 (1) | 60 s / 60 s | YES | - | yes |
| S10.quotes_off | 350 | 61 | 7, 9, 13, 15, 30, 31, 42, 46, 77, 81 | 98, 112, 137, 139, 140, 144, 150 | E79 (1) | 60 s / 60 s | YES | - | yes |
| S10.step60_off | 351 | 61 | 7, 9, 13, 15, 30, 31, 42, 46, 77, 81 | 98, 112, 137, 139, 140, 144, 148, 150 | E61 (1) | 60 s / 60 s | YES | - | yes |
| S11 | 352 | 62 | 7, 9, 34, 78 | 95, 98, 138, 139, 155 | E1 E9 E28 E48 E50 E60 E81 (7) | AT_TIMES each hour close (Deribit DVOL, the last closed hourly candle) / 60 s | NO | dvol | yes |

Notes, each with its source:
- 34 of the 34 register names are built on 21 Jul.
- 1 names have a ruled clock other than the clock built today: S11 (the register's column clock_why, on each name's row, says why).
- Fifths NO (register column fifths): 1 names: S11.
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 84 to 116)

- Part 2's headings: **Inputs** line 86; **Outputs** line 97.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_C4_v1.py): prod_stamper_v2.
- Its driver work_DB2/drivers_v1/drive_l0b_C4_day.py (sha16 on disk cdd400dcdeda3398) names: prod_C4_v1 (the edition in force).
- Code of code/ it imports: paths_v1.py e76599a8904cc60c, prod_reader_book_ticker_v2.py 188dc357dba91bd1, prod_reader_quotes_v2.py ffaced29df3c7b2c, prod_stamper_v2.py 3dbca3dc161f813a.
- Settings files its code names: SETTINGS_C4_V1.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/C4.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 6100 | - |
| driver | drive_l0b_C4_day.py | cdd400dcdeda3398 |
| driver | day_build_v1.py | 9b5d541bf4ee0dbc |
| edition | prod_C4_v1.py | 9540eb256ac9d200 |
| settings | SETTINGS_C4_V1.tsv | f8878fc4c602285b |
| marker | book_ticker_v2_20260719 | b1a76e4c47efc0bc |
| marker | book_ticker_v2_20260720 | a528b4c18de6212e |
| marker | book_ticker_v2_20260721 | 09b2a6c4ca82d979 |
| marker | quotes_v2_20260719 | a372d213623b435f |
| marker | quotes_v2_20260720 | 47c15cbddcedc911 |
| marker | quotes_v2_20260721 | 81d7b59c8c5944d3 |
| links | pn_C4_6100 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 84 to 116)

- Part 2's output lines: **Outputs** line 97.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): C4.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/C4.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/C4.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/C4.manifest.tsv of each day folder: 1,248,480 rows, 34 names, 50 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721; 1,199,520 rows, 34 names, 48 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming C4: 152, 201, 211, 239, 532, 533.

## 5. How it is computed (card part 3, lines 117 to 158)

- Part 3's headings: **Source.** line 119; **Processing.** line 128; **OPEN choices** line 147.
- In the code: 50 lines marked '# M:' (50 different names) in code/prod_C4_v1.py (grep).
- Lines of the card holding the word OPEN: 3, 147.

## 6. Edge cases (card part 4, lines 159 to 227; registers/EDGES_C4_V1.tsv 8ee3167187005b0e)

- 53 cases in EDGES_C4_V1.tsv: 0 shared input cases (N ids) and 53 own cases (E ids).
- Part 4's headings: **Shared: A1's stream cases, by A1's ids, planted on the book_ticker stream** line 163; **C4's own cases** line 190.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 228 to 248)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 232 | "each case planted as real book_ticker and quotes files (plant_Q3_v1.py), run through the producer (prove_C4_v1.py): day() at m, at() at a fire / every setting the case is about gives its exact answer," |
| T2 Two readings | 233 | "each case through the independent reading (oracle_C4_v1.py, written from this card), before building: edges_check_v14.py --card --selftest / it equals the hand answer; ALL EXPECTATIONS HOLD" |
| Breaks | 234 | "one rule of the producer changed in memory (the 30 s known rule, the window start, received by, the rounding, the ER step) / every break fails a case" |
| T3 Real day | 235 | "17 Sep (D-1 16 Sep): every setting and variant, every roster coin and BTC, at every minute end, against a recompute written apart (the reading's rules on the day's rows, 3 coins, on the runner) / equa" |
| T4 Stamps and empties | 236 | "every value of T3 through stamp_rows / the 8 stamps filled; empty never 0; known_at never after as_of" |
| T5 Same bytes | 237 | "day() run twice on 17 Sep / the same hash" |
| T6 Levels | 238 | "from T3 / the scale and the limits written into part 1 (a later edition)" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 233, 241 |
| code/oracle_C4_v1.py | 941166831c351508 | 233 |
| code/oracle_C4_v2.py | 2ddcd4b5f2a6c587 | 241 |
| code/plant_Q3_v1.py | 7642150e5ba76d44 | 232 |
| code/prove_C4_v1.py | 9acf809c2f1bdbe5 | 232, 242, 243 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 5018 | orch1_20260817/runner/Q_JUDGE/logs/5018_judge_C4_realday.status; orch1_20260817/runner/Q_JUDGE/logs/5018_judge_C4_realday.log | 244 |

## 8. Interfaces: who reads C4, and how

| reader | what it reads | how | source |
|---|---|---|---|
| C12 (prod_C12_v2.py) | the code of prod_C4_v1 (an import) | prod_C12_v2.py imports prod_C4_v1: the edition in force |  grep of prod_C12_v2.py |
| C7 (prod_C7_v1.py) | the code of prod_C4_v1 (an import) | prod_C7_v1.py imports prod_C4_v1: the edition in force |  grep of prod_C7_v1.py |
| PREP_LVF_A2 (fill_LV5_v1.py) | the code of prod_C4_v1 (an import) | fill_LV5_v1.py imports prod_C4_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_A4 (fill_LV5_v1.py) | the code of prod_C4_v1 (an import) | fill_LV5_v1.py imports prod_C4_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_B1 (fill_LV5_v1.py) | the code of prod_C4_v1 (an import) | fill_LV5_v1.py imports prod_C4_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_C4C6 (fill_LV5_v1.py) | the code of prod_C4_v1 (an import) | fill_LV5_v1.py imports prod_C4_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_C5 (fill_LV5_v1.py) | the code of prod_C4_v1 (an import) | fill_LV5_v1.py imports prod_C4_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_D2 (fill_LV5_v1.py) | the code of prod_C4_v1 (an import) | fill_LV5_v1.py imports prod_C4_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_D3 (fill_LV5_v1.py) | the code of prod_C4_v1 (an import) | fill_LV5_v1.py imports prod_C4_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_D4 (fill_LV5_v1.py) | the code of prod_C4_v1 (an import) | fill_LV5_v1.py imports prod_C4_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_E1 (fill_LV5_v1.py) | the code of prod_C4_v1 (an import) | fill_LV5_v1.py imports prod_C4_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_E3 (fill_LV5_v1.py) | the code of prod_C4_v1 (an import) | fill_LV5_v1.py imports prod_C4_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_Y3 (fill_LV5_v1.py) | the code of prod_C4_v1 (an import) | fill_LV5_v1.py imports prod_C4_v1: the edition in force |  grep of fill_LV5_v1.py |
| FIFTHS (prod_FIFTHS_v6.py) | C4's built part | handed in by the day build | V23 row FIFTHS, column needs: C4 |
| HEALTH (prod_HEALTH_v5.py) | C4's built part | handed in by the day build | V23 row HEALTH, column needs: C4 |
| LEVELS, through PREP_LVF_C4C6 (fill_LV5_v1.py) | C4's values for the LEVELS fill | the PREP row runs before LEVELS in the day build | V23 rows PREP_LVF_C4C6 and LEVELS, column needs |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- Name only, no import line (a docstring, a comment or a string; nothing read through it): the edition or driver of LEVELS, WORDS names prod_C4_v1.
- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming C4: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading C4's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). C4's driver: work_DB2/drivers_v1/drive_l0b_C4_day.py cdd400dcdeda3398, arguments '{D} {PN}', packs style pn, MEM 10,300 MB (V23 row C4).
- The editions of C4 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_C4_v1.py | 9540eb256ac9d200 | 2026-10-04T23:50:12Z | in force (V23) |

- The days, from each day folder's parts/C4.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | C4.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_C4_v1.py | 1,248,480 | 50 | c25cdacc93144bc7 | 2b249c20cda3cbfe | NO_T5 | 2026-10-05T15:33:16Z | yes |
| 20260707 | 20260707_r3 | prod_C4_v1.py | 1,248,480 | 50 | ab40012b49242b25 | 7973909c7fdb8bd0 | NO_T5 | 2026-10-05T15:53:01Z | yes |
| 20260708 | 20260708_r3 | prod_C4_v1.py | 1,248,480 | 50 | 4f962450d6086104 | efea4f7a95ce099c | NO_T5 | 2026-10-05T16:13:01Z | yes |
| 20260709 | 20260709_r3 | prod_C4_v1.py | 1,248,480 | 50 | dcf127a6b47c42c2 | 28aa377abdcefac7 | NO_T5 | 2026-10-05T16:33:46Z | yes |
| 20260710 | 20260710_r3 | prod_C4_v1.py | 1,248,480 | 50 | 4652c60254060408 | 8dddfdb92b587af7 | NO_T5 | 2026-10-05T16:54:21Z | yes |
| 20260711 | 20260711_r3 | prod_C4_v1.py | 1,248,480 | 50 | d6831dabe7f267b3 | 405387a4a02ffa8f | NO_T5 | 2026-10-05T16:30:37Z | yes |
| 20260712 | 20260712_r3 | prod_C4_v1.py | 1,248,480 | 50 | d14f24304c7ca3d7 | a979ab746fbd3607 | NO_T5 | 2026-10-05T16:09:36Z | yes |
| 20260713 | 20260713_r3 | prod_C4_v1.py | 1,248,480 | 50 | 739c3d19d49f872d | 338ea3d143f6a3b3 | NO_T5 | 2026-10-05T15:41:45Z | yes |
| 20260714 | 20260714_r3 | prod_C4_v1.py | 1,248,480 | 50 | f80409305001f760 | 85807b9d85ed18ff | NO_T5 | 2026-10-05T15:22:06Z | yes |
| 20260715 | 20260715_r3 | prod_C4_v1.py | 1,248,480 | 50 | c9e1d91135490736 | dbfa517ae0b2adc9 | NO_T5 | 2026-10-05T15:09:57Z | yes |
| 20260716 | 20260716_r3 | prod_C4_v1.py | 1,248,480 | 50 | 2f50383fe4bf839b | 8a227c692b452dda | NO_T5 | 2026-10-05T14:55:50Z | yes |
| 20260717 | 20260717_r3 | prod_C4_v1.py | 1,248,480 | 50 | 42be53757040de10 | 1347bfd649629c77 | NO_T5 | 2026-10-05T14:17:50Z | yes |
| 20260718 | 20260718_r3 | prod_C4_v1.py | 1,248,480 | 50 | 1881a21124ac9929 | 781267bd98cb872e | NO_T5 | 2026-10-05T13:55:15Z | yes |
| 20260719 | 20260719_r3 | prod_C4_v1.py | 1,248,480 | 50 | ca95b29c72129e8e | 831cfaaea46fd681 | NO_T5 | 2026-10-05T13:54:50Z | yes |
| 20260720 | 20260720_r3 | prod_C4_v1.py | 1,248,480 | 50 | 031ceb5ae8620fac | deaf9e5d4f01b95d | NO_T5 | 2026-10-05T07:20:04Z | yes |
| 20260721 | 20260721_r5 | prod_C4_v1.py | 1,248,480 | 50 | 5d5554ec07965dbd | 27c8e9e893c400a2 | NO_T5 | 2026-10-05T10:24:32Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_C4_v1.py | 1,199,520 | 48 | 12293a8eaba52e6d | a881677027d96bef | EQUAL | 2026-10-05T05:47:07Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. C4's baseline rows (what the push check will read)

The rows C4 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| C4 architecture V1 | registers/ARCH_C4_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | C4's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing C4 | the registers it names | - | - |
| C4 card V2 | registers/CARD_C4_V2.md | c322434e68c83073 | 2026-10-05T00:40:40Z | T2 (edges_check_v14 --card) | card part 5 | C4's definition, five parts | before reading or changing C4 | - | - | - |
| C4 settings V1 | registers/SETTINGS_C4_V1.tsv | f8878fc4c602285b | 2026-10-04T23:35:39Z | T1, T2 | card part 5 | the settings as data | read by code/prod_C4_v1.py | - | - | - |
| C4 edges V1 | registers/EDGES_C4_V1.tsv | 8ee3167187005b0e | 2026-10-04T23:38:31Z | T2 | card part 5 | the 53 edge cases as data | T1 and T2 | - | - | - |
| C4 oracle_C4_v1.py | code/oracle_C4_v1.py | 941166831c351508 | 2026-10-04T23:41:38Z | named in card part 5 | card part 5, lines 233 | oracle_C4_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test), the independent reading of C4 volatility, writt | the tests of card part 5 | - | - | - |
| C4 oracle_C4_v2.py | code/oracle_C4_v2.py | 2ddcd4b5f2a6c587 | 2026-10-05T00:17:55Z | named in card part 5 | card part 5, lines 241 | oracle_C4_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (941166831c351508) + real_day(), the sam | the tests of card part 5 | - | - | - |
| C4 prod_C4_v1.py | code/prod_C4_v1.py | 9540eb256ac9d200 | 2026-10-04T23:50:12Z | T1 to T5 (card part 5) | card part 5, lines 228 on | prod_C4_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C4 volatility, written from its  | the edition in force (L0B_EDITIONS_V23) | - | - | paths_v1, prod_reader_book_ticker_v2, prod_reader_quotes_v2, prod_stamper_v2 |
| C4 prove_C4_v1.py | code/prove_C4_v1.py | 9acf809c2f1bdbe5 | 2026-10-04T23:58:28Z | named in card part 5 | card part 5, lines 232, 242, 243 | prove_C4_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test), T1 and the breaks of C4 volatility: prove_A1_v2. | the tests of card part 5 | - | - | - |
| C4 prove_C4_v2.py | code/prove_C4_v2.py | 1d62a3e8dd3e36dd | 2026-10-05T00:27:53Z | - | - | prove_C4_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (9acf809c2f1bdbe5) + --real D: day() run  | not named by the card in force or V23 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v1/drive_l0b_C4_day.py cdd400dcdeda3398.
The shared pieces it runs on get their rows in the unit's SHARED table: code/paths_v1.py, code/prod_reader_book_ticker_v2.py, code/prod_reader_quotes_v2.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of C4 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 158 (2026-10-07T14:39:15Z, INSTALL): prod_C4_v1.py 9540eb256ac9d200; driver ${DATA_DRIVE}/judge_scratch/work_CLK/drivers/drive_l0b_C4_v1f1_day.py 7e3d38c20319b895; card CARD_C4_V3.md 8bd8accbba78d1f8; status IN.

### 11a. Every installed row of C4, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 13 | 2026-10-07T00:39:53Z | SEED | prod_C4_v1.py | 9540eb256ac9d200 | drive_l0b_C4_day.py | cdd400dcdeda3398 | CARD_C4_V2.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | - |
| 158 | 2026-10-07T14:39:15Z | INSTALL | prod_C4_v1.py | 9540eb256ac9d200 | drive_l0b_C4_v1f1_day.py | 7e3d38c20319b895 | CARD_C4_V3.md | IN | INSTALL PASS C4 prod_C4_v1.py 9540eb256ac9d200 jobs 9150; card CARD_C4_V3.md 8bd8accbba78d1f8 | CLK SPEED: FRESH POOL driver (CARD_C4_V3): pool 17,600 MB declared to about 6,000 MB; wall alone 110.8 s on 20 Jul (row before: 90.7 s with 8 workers) |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_C4_v1.py | 9540eb256ac9d200 | 13, 158 | prod_C4_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C4 volatility, written from its card |
| prod_C4_v2.py | 43d1da032f75e0bf | never | prod_C4_v2.py (LIVE4 for the JUDGE, 7 Oct 2026; FOR LIVE4 18:18:26Z (1): 'LIVE4 builds C4's live edition itself now (T5 on 20 Jul |

A new edition of C4 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
