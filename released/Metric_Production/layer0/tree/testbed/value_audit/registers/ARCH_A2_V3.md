# A2 liq_breadth: the architecture document (edition 3)

Edition 3 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_A2_V2.md 7fb0b34d567be4ca with ONLY section 11 added (every edition of A2, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

CLK for the JUDGE, 6 Oct 2026 22:3xZ, PAPER F258 (FOR ALL 21:41:50Z: an edition change carries ARCH_<P>_V<n+1>.md naming its sha16 in section 0). = registers/ARCH_A2_V1.md (ARC) with section 0 for the edition now in force; sections 1 on are V1's text as written (their card line numbers are CARD_A2_V4.md's).

## 0. In force (A2 code edition 5 = card edition 6: the clock and A1 through the loader; installed by code/day_build_v37.py --install into registers/PRODUCER_EDITIONS.tsv)

| piece | file | sha16 |
|---|---|---|
| card (edition 6) | registers/CARD_A2_V6.md | 72aa3914fea654d6 |
| settings (step_s added) | registers/SETTINGS_A2_V3.tsv | 7e98f965a56c7deb |
| producer | code/prod_A2_v5.py | 754a40ba11fd6248 |
| edition before (its minute-end rows unchanged) | code/prod_A2_v2.py | e68b9416c8037df7 |
| A1, read through | code/edition_loader_v1.py (EL.load('A1')) | 175ef84d1e97c41a |
| day driver | work_CLK/drivers/drive_l0b_A2v5_day.py | 97345bfe61ce1da5 |
| the pass (THE CLOCK FAST PATH) | jobs 8652 (20 Jul), 8653 (21 Jul); work_CLK/fastpath/clock_recompute_v3.py | 02dcd9176e6bd09a |

THE CLOCK (card rule 22): S01 to S04 and their variants every 30 s (2,880 a day), S05 and S06 and theirs at the 1,440 minute ends; between two minute ends a value is what at(e) reads at e. 20 Jul on root_phase1: 66,240 rows (edition 5: 37,440).

ARCH_A2_V1.md's section 0, as it was:
> ## 0. In force (registers/L0B_EDITIONS_V23.tsv 1ebab7f340067d30, row A2)
>
> | piece | file | sha16 |
> |---|---|---|
> | card (edition 4, 272 lines) | registers/CARD_A2_V4.md | e7fdbc74e9f13918 |
> | settings | registers/SETTINGS_A2_V2.tsv | c1141fad7c77b99b |
> | edge cases (67) | registers/EDGES_A2_V1.tsv | ecec3385b0ceb467 |
> | producer | code/prod_A2_v1.py | fd2c3a23d1d8cdb2 |
> | the list of its names (26) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 24 to 49 | f0d591017d6df718 |
> | day driver | work_DB2/drivers_v2/drive_l0b_A2_day.py | e16dc45f12d5de27 |
>
> Kind basic, needs -, status IN, MEM 2,700 MB, 37.4 s on 20 Jul (V23 row A2: kind, needs, status, mem_mb, seconds_20jul).
>
> Edition history: card lines 5, 7, 8.

## 1. What it is (card part 1, lines 10 to 59)

| question | card lines |
|---|---|
| What it is | 12 to 13 |
| What it is used for | 14 to 15 |
| How to read it | 16 to 23 |
| Who reads it today, and by what rule | 24 to 34 |
| The five decisions | 35 to 44 |
| The settings | 45 to 57 |
| The scale and the limits | 58 to 59 |

## 2. The metrics: 26 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 109 to 155). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_A2_V1.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/A2.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 24 | 49 | 14, 22, 28, 39, 43 | 76, 86, 91, 95, 115, 123, 128, 146 | N2 N1a N1b N1c N1d N1e N3a N3b N4a N4b N6a N6b N6c N5 N7 N8a N8b N8c E1 E2 E3 E4 E5 E6 E7a E7b E8 E9 E10 E11 E12a E12b E13 E14 E15 E16 E17 E18 E19 E20 E21a E35 E36a E36b (44) | 30 s / 60 s | YES | long_liq_coins_30s | yes |
| S01.coverage | 25 | 49 | 14, 22, 28, 39, 43 | 76, 77, 86, 91, 95, 115, 121, 123, 126, 128, 132, 146 | N2 N3b N7 E1 E4 E5 E10 E12a E20 (9) | 30 s / 60 s | NO | - | yes |
| S01.strict_off | 26 | 49 | 14, 22, 28, 39, 43 | 76, 86, 91, 95, 115, 123, 128, 146 | N7 (1) | 30 s / 60 s | YES | - | yes |
| S02 | 27 | 50 | 14, 22, 28, 29, 39, 43 | 76, 86, 95, 115, 123, 128, 146 | N2 N1a N1b N1c N1d N1e E1 E2 E10 E13 E14 E18 E19 E21a E39 (15) | 30 s / 60 s | YES | short_liq_coins_30s | yes |
| S02.coverage | 28 | 50 | 14, 22, 28, 29, 39, 43 | 76, 77, 86, 91, 95, 115, 121, 123, 126, 128, 132, 146 | E1 (1) | 30 s / 60 s | NO | - | yes |
| S02.strict_off | 29 | 50 | 14, 22, 28, 29, 39, 43 | 76, 86, 95, 115, 123, 128, 146 | none (0) | 30 s / 60 s | YES | - | yes |
| S03 | 30 | 51 | 14, 22, 28, 39, 43 | 66, 77, 86, 97, 98, 99, 100, 101, 112, 123, 128, 129 | N2 N1a N1b N1c N1d N1e N4b N6a N6b N6c E13 E14 E17 E18 E19 E21a E21b E21c E22 E23a E24a E23b E24b E23c E25 E26 E27 E28a E28b E29 E30 E31 E32 E33a E33b E34 E35 E36a E36b E37 E38 (41) | 30 s / 60 s | YES | long_liq_z | yes |
| S03.coverage | 31 | 51 | 14, 22, 28, 39, 43 | 66, 76, 77, 86, 91, 97, 98, 99, 100, 101, 112, 121, 123, 126, 128, 129, 132 | N2 E21a E29 (3) | 30 s / 60 s | NO | - | yes |
| S03.e_inside_off | 32 | 51 | 14, 22, 28, 39, 43 | 66, 77, 86, 97, 98, 99, 100, 101, 112, 123, 128, 129 | E22 (1) | 30 s / 60 s | YES | - | yes |
| S03.flat0_off | 33 | 51 | 14, 22, 28, 39, 43 | 66, 77, 86, 97, 98, 99, 100, 101, 112, 123, 128, 129 | E28a E28b (2) | 30 s / 60 s | YES | - | yes |
| S03.n1_off | 34 | 51 | 14, 22, 28, 39, 43 | 66, 77, 86, 97, 98, 99, 100, 101, 112, 123, 128, 129 | E31 (1) | 30 s / 60 s | YES | - | yes |
| S03.own_roster_off | 35 | 51 | 14, 22, 28, 39, 43 | 66, 77, 86, 97, 98, 99, 100, 101, 112, 123, 128, 129 | E34 (1) | 30 s / 60 s | YES | - | yes |
| S03.w60_off | 36 | 51 | 14, 22, 28, 39, 43 | 66, 77, 86, 97, 98, 99, 100, 101, 112, 123, 128, 129 | E32 (1) | 30 s / 60 s | YES | - | yes |
| S04 | 37 | 52 | 14, 22, 30, 31, 32, 39, 41, 43 | 66, 77, 86, 97, 98, 99, 100, 101, 112, 123, 128, 129 | N2 N1a N1b N1c N1d N1e E13 E14 E18 E19 E21a E39 (12) | 30 s / 60 s | YES | short_liq_z | yes |
| S04.coverage | 38 | 52 | 14, 22, 30, 31, 32, 39, 41, 43 | 66, 76, 77, 86, 91, 97, 98, 99, 100, 101, 112, 121, 123, 126, 128, 129, 132 | E21a (1) | 30 s / 60 s | NO | - | yes |
| S04.e_inside_off | 39 | 52 | 14, 22, 30, 31, 32, 39, 41, 43 | 66, 77, 86, 97, 98, 99, 100, 101, 112, 123, 128, 129 | none (0) | 30 s / 60 s | YES | - | yes |
| S04.flat0_off | 40 | 52 | 14, 22, 30, 31, 32, 39, 41, 43 | 66, 77, 86, 97, 98, 99, 100, 101, 112, 123, 128, 129 | none (0) | 30 s / 60 s | YES | - | yes |
| S04.n1_off | 41 | 52 | 14, 22, 30, 31, 32, 39, 41, 43 | 66, 77, 86, 97, 98, 99, 100, 101, 112, 123, 128, 129 | none (0) | 30 s / 60 s | YES | - | yes |
| S04.own_roster_off | 42 | 52 | 14, 22, 30, 31, 32, 39, 41, 43 | 66, 77, 86, 97, 98, 99, 100, 101, 112, 123, 128, 129 | none (0) | 30 s / 60 s | YES | - | yes |
| S04.w60_off | 43 | 52 | 14, 22, 30, 31, 32, 39, 41, 43 | 66, 77, 86, 97, 98, 99, 100, 101, 112, 123, 128, 129 | none (0) | 30 s / 60 s | YES | - | yes |
| S05 | 44 | 53 | 14, 22, 33 | 68, 76, 84, 86, 95, 96, 97, 112, 124, 146 | N2 N1a N1b N1c N1d N1e N3a N3b N4a N5 N7 N8c E1 E6 E7a E7b E8 E9 E10 E11 E13 E14 E18 E19 (24) | 60 s / 60 s | YES | m9_mkt_long_liq_coins | yes |
| S05.coverage | 45 | 53 | 14, 22, 33 | 68, 76, 77, 84, 86, 91, 95, 96, 97, 112, 121, 123, 124, 126, 132, 146 | N3b (1) | 60 s / 60 s | NO | - | yes |
| S05.strict_off | 46 | 53 | 14, 22, 33 | 68, 76, 84, 86, 95, 96, 97, 112, 124, 146 | N7 (1) | 60 s / 60 s | YES | - | yes |
| S06 | 47 | 54 | 14, 22, 33 | 68, 76, 84, 86, 95, 96, 97, 112, 124, 146 | N2 N1a N1b N1c N1d N1e E1 E10 E13 E14 E18 E19 (12) | 60 s / 60 s | YES | m9_mkt_short_liq_coins | yes |
| S06.coverage | 48 | 54 | 14, 22, 33 | 68, 76, 77, 84, 86, 91, 95, 96, 97, 112, 121, 123, 124, 126, 132, 146 | none (0) | 60 s / 60 s | NO | - | yes |
| S06.strict_off | 49 | 54 | 14, 22, 33 | 68, 76, 84, 86, 95, 96, 97, 112, 124, 146 | none (0) | 60 s / 60 s | YES | - | yes |

Notes, each with its source:
- 26 of the 26 register names are built on 21 Jul.
- 20 names are ruled to 5, 15 or 30 s but built at 60 s today: S01, S01.coverage, S01.strict_off, S02, S02.coverage, S02.strict_off, S03, S03.coverage, S03.e_inside_off, S03.flat0_off, S03.n1_off, S03.own_roster_off and 8 more (the table). They move to their own step after 20 Jul is complete (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100, ruling 3 B).
- Fifths NO (register column fifths): 6 names: S01.coverage, S02.coverage, S03.coverage, S04.coverage, S05.coverage, S06.coverage.
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 60 to 108)

- Part 2's headings: **Inputs** line 62; **Outputs** line 74; **Beside, switched off** line 91; **Empty reasons.** line 105; **Flags.** line 107.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_A2_v1.py): prod_A1_v1 (NOT the edition in force: prod_A1_v2.py); prod_stamper_v2.
- Its driver work_DB2/drivers_v2/drive_l0b_A2_day.py (sha16 on disk e16dc45f12d5de27) names: prod_A2_v1 (the edition in force).
- Its driver's NEEDS lines: "# DB2 (5 Oct 2026, 14:2xZ): ${DATA_DRIVE}/judge_scratch/work_DB2/drivers_v1/drive_l0b_A2_day.py d9b84dbc41075af9 with NEEDS widened to registers/L0B_READER_MAP_V1.tsv (the days the producer reads; 17 Jul job 6641: this driver's reader built 50 liquidations_v6 packs of a day from the raw files, th" / "NEEDS = {'reader_v6': [-3, -2, -1, 0]}" / "for rdir, offs in sorted(NEEDS.items()):".
- Code of code/ it imports: prod_A1_v1.py a3a48073381fae4a, prod_stamper_v2.py 3dbca3dc161f813a.
- Settings files its code names: SETTINGS_A2_V2.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/A2.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 6113 | - |
| driver | drive_l0b_A2_day.py | 1a9c308d8ec0f25c |
| driver | day_build_v1.py | 9b5d541bf4ee0dbc |
| edition | prod_A2_v1.py | fd2c3a23d1d8cdb2 |
| settings | SETTINGS_A2_V2.tsv | c1141fad7c77b99b |
| marker | liquidations_v6_20260718 | 29ffe29f716ea44f |
| marker | liquidations_v6_20260719 | ab1b3c97ffb1e426 |
| marker | liquidations_v6_20260720 | fb6bab549056ee7e |
| marker | liquidations_v6_20260721 | 55feee6a80f492da |
| links | packs_6113_A2_20260721 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 60 to 108)

- Part 2's output lines: **Outputs** line 74; **Beside, switched off** line 91; **Empty reasons.** line 105; **Flags.** line 107.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): A2.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/A2.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/A2.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/A2.manifest.tsv of each day folder: 37,440 rows, 26 names, 1 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721, 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming A2: 141, 210, 228, 499, 500, 501.

## 5. How it is computed (card part 3, lines 109 to 155)

- Part 3's headings: **Source.** line 111; **Processing.** line 118; **Rulings** line 141.
- In the code: 45 lines marked '# M:' (45 different names) in code/prod_A2_v1.py (grep).
- Lines of the card holding the word OPEN: -.

## 6. Edge cases (card part 4, lines 156 to 248; registers/EDGES_A2_V1.tsv ecec3385b0ceb467)

- 67 cases in EDGES_A2_V1.tsv: 18 shared input cases (N ids) and 49 own cases (E ids).
- Part 4's headings: **Shared: the input cases of a producer built on another producer (A1):** line 165; **A2's own cases: the counts (rules 1 to 9, 15 to 19, 21):** line 188; **A2's own cases: the z (rules 10 to 18) and the variants.** line 215.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 249 to 272)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 253 | "each case of part 4 planted as raw files (plant_A2_v1.py over plant_A1_v1.py), run through A1 and the producer (prove_A2_v1.py): the day call at m, the call at a moment at a fire / every setting the c" |
| T2 Two readings | 254 | "each case through the independent reading (oracle_A2_v1.py: plain loops over A1's coin values from oracle_A1_v1.a1(); the z from its whole-number sums by rule 10), checked by edges_check_v10.py / it e" |
| T3 Real days | 255 | "17 Sep (then 28 Jul, 19 Aug): every setting at every minute end / every value equals the step 1 levels code (levels_A2_v1.py) or the difference is explained to the row" |
| T4 Stamps and empties | 256 | "every value of T3 / the 8 stamps filled; empty never 0; known_at never after as_of; a count never above its coverage; the coverage never above the roster size; SHORT_HISTORY and FLAT_BASE only on S03 " |
| T5 Same bytes | 257 | "the day built twice / identical rows (one hash)" |
| T6 Levels | 258 | "from T3 / the scale and the limits written into part 1" |
| T2 | 264 | "edges_check_v10.py --producer A2 --tag A2 --card CARD_A2_V3.md --selftest: SELFTEST ALL EXPECTATIONS HOLD (8 planted faults, each caught); EDGES A2: 67 cases, 6 settings: PASS; every flag seen counted" |
| T1 | 265 | "prove_A2_v1.py: 67 cases planted (13.9 s) and run through prod_A2_v1 (and prod_A1_v1 under it): PASS (58.6 s, 3 workers)" |
| Breaks | 266 | "in memory, each run on the 67 cases: e inside its baseline (ruling D) FAIL, 23 in 19 cases; a seen coin at 0 counts (rule 4) FAIL, 83 in 44 cases; the z rounded to 2 places (rule 13) FAIL, 9 in 9 case" |
| T3 | 267 | "17 Sep: S01, S02, S05, S06 equal to levels_A2_v1.py at 1,440 of 1,440 minute ends (value and coverage); S03, S04 equal at 1,440 of 1,440 once rounded half up to 2 places as the levels code rounds (lar" |
| T4 | 268 | "17 Sep: 37,440 values stamped, 0 problems (stamps filled; empty never 0; known_at never after as_of; every count within its coverage, every coverage within the 48 roster coins; SHORT_HISTORY and FLAT_" |
| T5 | 269 | "day('20260917') in two processes: the same hash 253caf9d0c9cd29e and the same manifest" |
| Time | 270 | "day('20260917', workers=4): 37,440 rows (26 columns x 1,440 minute ends) in 12.4 s and 12.5 s; at(12:00 of 17 Sep): 13.7 s, equal to the day row of 12:00 in 26 of 26 columns (rule 21)" |
| T6 | 271 | "not run (19 Aug not built). 17 Sep only: S01 at 0 at 960 of 1,440 minute ends, top 21; S02 830, top 28; S05 700, top 33; S06 560, top 36; coverage 48 at every minute end; S03 from -0.548 to 15.085, mi" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v10.py | d6b578d2a0a39f88 | 254, 264 |
| code/levels_A2_v1.py | dd31febe29873c91 | 255, 267 |
| code/oracle_A2_v1.py | 17a9a95955f00502 | 254 |
| code/plant_A1_v1.py | fb6b84d03c5897af | 253 |
| code/plant_A2_v1.py | d1aa9a0253225c45 | 253 |
| code/prove_A2_v1.py | 68154d6b2c0d256a | 253, 265 |
| work_A2b/progress.txt | NOT FOUND under ${DATA_DRIVE}/judge_scratch | 260 |

No runner job is named in part 5: the receipt of each result is the card's own part 5 (written by the lane that ran the tests).

## 8. Interfaces: who reads A2, and how

| reader | what it reads | how | source |
|---|---|---|---|
| LEVELS (prod_LEVELS_v8.py) | the code of prod_A2_v1 (an import) | prod_LEVELS_v8.py imports prod_A2_v1: the edition in force |  grep of prod_LEVELS_v8.py |
| PREP_LVF_A2 (fill_LV5_v1.py) | the code of prod_A2_v1 (an import) | fill_LV5_v1.py imports prod_A2_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_A4 (fill_LV5_v1.py) | the code of prod_A2_v1 (an import) | fill_LV5_v1.py imports prod_A2_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_B1 (fill_LV5_v1.py) | the code of prod_A2_v1 (an import) | fill_LV5_v1.py imports prod_A2_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_C4C6 (fill_LV5_v1.py) | the code of prod_A2_v1 (an import) | fill_LV5_v1.py imports prod_A2_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_C5 (fill_LV5_v1.py) | the code of prod_A2_v1 (an import) | fill_LV5_v1.py imports prod_A2_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_D2 (fill_LV5_v1.py) | the code of prod_A2_v1 (an import) | fill_LV5_v1.py imports prod_A2_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_D3 (fill_LV5_v1.py) | the code of prod_A2_v1 (an import) | fill_LV5_v1.py imports prod_A2_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_D4 (fill_LV5_v1.py) | the code of prod_A2_v1 (an import) | fill_LV5_v1.py imports prod_A2_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_E1 (fill_LV5_v1.py) | the code of prod_A2_v1 (an import) | fill_LV5_v1.py imports prod_A2_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_E3 (fill_LV5_v1.py) | the code of prod_A2_v1 (an import) | fill_LV5_v1.py imports prod_A2_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_Y3 (fill_LV5_v1.py) | the code of prod_A2_v1 (an import) | fill_LV5_v1.py imports prod_A2_v1: the edition in force |  grep of fill_LV5_v1.py |
| FIFTHS (prod_FIFTHS_v6.py) | A2's built part | handed in by the day build | V23 row FIFTHS, column needs: A2 |
| HEALTH (prod_HEALTH_v5.py) | A2's built part | handed in by the day build | V23 row HEALTH, column needs: A2 |
| LEVELS, through PREP_LVF_A2 (fill_LV5_v1.py) | A2's values for the LEVELS fill | the PREP row runs before LEVELS in the day build | V23 rows PREP_LVF_A2 and LEVELS, column needs |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming A2: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading A2's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). A2's driver: work_DB2/drivers_v2/drive_l0b_A2_day.py e16dc45f12d5de27, arguments '{D} {J}', packs style driver_links, MEM 2,700 MB (V23 row A2).
- The editions of A2 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_A2_v1.py | fd2c3a23d1d8cdb2 | 2026-10-04T18:57:31Z | in force (V23) |
| code/prod_A2_v2.py | e68b9416c8037df7 | 2026-10-06T10:11:42Z | newer, not named by V23 (not in force) |

- The days, from each day folder's parts/A2.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | A2.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_A2_v1.py | 37,440 | 1 | d01d92372677bd86 | 06333ea3937e601f | NO_T5 | 2026-10-05T15:34:53Z | yes |
| 20260707 | 20260707_r3 | prod_A2_v1.py | 37,440 | 1 | c4d71caa71450e13 | 0ab97c24c5f84c8a | NO_T5 | 2026-10-05T15:53:25Z | yes |
| 20260708 | 20260708_r3 | prod_A2_v1.py | 37,440 | 1 | ce0240658cb653f1 | a73259efafb4fc8b | NO_T5 | 2026-10-05T16:13:20Z | yes |
| 20260709 | 20260709_r3 | prod_A2_v1.py | 37,440 | 1 | 22f502902f0d0949 | 53f3eceab1a39854 | NO_T5 | 2026-10-05T16:36:45Z | yes |
| 20260710 | 20260710_r3 | prod_A2_v1.py | 37,440 | 1 | 91cfa8b07fc0a9ff | 4567d30122677538 | NO_T5 | 2026-10-05T16:50:24Z | yes |
| 20260711 | 20260711_r3 | prod_A2_v1.py | 37,440 | 1 | 8bd6b4d1a83db3b3 | 992c94386d07d0a6 | NO_T5 | 2026-10-05T16:26:35Z | yes |
| 20260712 | 20260712_r3 | prod_A2_v1.py | 37,440 | 1 | 0f03d305dd9fc128 | 7f9c5efb760e6d1f | NO_T5 | 2026-10-05T16:03:22Z | yes |
| 20260713 | 20260713_r3 | prod_A2_v1.py | 37,440 | 1 | 3638b3771079e6a1 | 33cba6fc9ddd5d3d | NO_T5 | 2026-10-05T15:35:51Z | yes |
| 20260714 | 20260714_r3 | prod_A2_v1.py | 37,440 | 1 | a3e4ef68d9f5fa03 | 3861fa43689faab1 | NO_T5 | 2026-10-05T15:20:32Z | yes |
| 20260715 | 20260715_r3 | prod_A2_v1.py | 37,440 | 1 | 4961e4da20c76691 | efa98dfb1eea185a | NO_T5 | 2026-10-05T15:06:46Z | yes |
| 20260716 | 20260716_r3 | prod_A2_v1.py | 37,440 | 1 | 6e3c80cf2aa6fae9 | cd13f4df4c0cb146 | NO_T5 | 2026-10-05T14:50:24Z | yes |
| 20260717 | 20260717_r3 | prod_A2_v1.py | 37,440 | 1 | 0a284c7155720323 | 2d2d751a5a11660e | NO_T5 | 2026-10-05T14:18:07Z | yes |
| 20260718 | 20260718_r3 | prod_A2_v1.py | 37,440 | 1 | 1ed113c112e22a23 | 938fc8b1eb2242d5 | NO_T5 | 2026-10-05T13:56:17Z | yes |
| 20260719 | 20260719_r3 | prod_A2_v1.py | 37,440 | 1 | cce3e276909ad3c3 | 4732e286a39b7bac | NO_T5 | 2026-10-05T13:53:00Z | yes |
| 20260720 | 20260720_r3 | prod_A2_v1.py | 37,440 | 1 | d367f55c5c94ee00 | b5d241cf73ed6364 | NO_T5 | 2026-10-05T07:10:58Z | yes |
| 20260721 | 20260721_r5 | prod_A2_v1.py | 37,440 | 1 | b876e6e630941eda | b6357e8adaa2ba19 | NO_T5 | 2026-10-05T10:27:04Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_A2_v1.py | 37,440 | 1 | ce8713d2f0f259c7 | 253caf9d0c9cd29e | EQUAL | 2026-10-05T05:51:20Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. A2's baseline rows (what the push check will read)

The rows A2 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| A2 architecture V1 | registers/ARCH_A2_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | A2's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing A2 | the registers it names | - | - |
| A2 card V4 | registers/CARD_A2_V4.md | e7fdbc74e9f13918 | 2026-10-04T19:12:01Z | T2 (edges_check_v14 --card) | card part 5 | A2's definition, five parts | before reading or changing A2 | - | - | - |
| A2 settings V2 | registers/SETTINGS_A2_V2.tsv | c1141fad7c77b99b | 2026-10-04T18:46:58Z | T1, T2 | card part 5 | the settings as data | read by code/prod_A2_v1.py | - | - | - |
| A2 edges V1 | registers/EDGES_A2_V1.tsv | ecec3385b0ceb467 | 2026-10-04T18:51:35Z | T2 | card part 5 | the 67 edge cases as data | T1 and T2 | - | - | - |
| A2 card_write_A2_v1.py | code/card_write_A2_v1.py | 1efcd41d55898875 | 2026-10-04T16:23:31Z | - | - | card_write_A2_v1.py (the step 1 agent of A2, JUDGE lane, 4 Oct 2026), filled from card_write_TEMPLATE_v2.py@93b14ba4cbd8 | not named by the card in force or V23 | - | - | - |
| A2 card_write_A2_v2.py | code/card_write_A2_v2.py | 9adc424186576b4f | 2026-10-04T16:24:43Z | - | - | card_write_A2_v2.py (the step 1 agent of A2, JUDGE lane, 4 Oct 2026), filled from card_write_TEMPLATE_v2.py@93b14ba4cbd8 | not named by the card in force or V23 | - | - | - |
| A2 card_write_A2_v3.py | code/card_write_A2_v3.py | 72eec63c70891d07 | 2026-10-04T16:25:56Z | - | - | card_write_A2_v3.py (the step 1 agent of A2, JUDGE lane, 4 Oct 2026), filled from card_write_TEMPLATE_v2.py@93b14ba4cbd8 | not named by the card in force or V23 | - | - | - |
| A2 card_write_A2_v4.py | code/card_write_A2_v4.py | d06135017cc9c156 | 2026-10-04T16:30:16Z | - | - | card_write_A2_v4.py (the step 1 agent of A2, JUDGE lane, 4 Oct 2026), filled from card_write_TEMPLATE_v2.py@93b14ba4cbd8 | not named by the card in force or V23 | - | - | - |
| A2 levels_A2_v1.py | code/levels_A2_v1.py | dd31febe29873c91 | 2026-10-04T16:15:02Z | named in card part 5 | card part 5, lines 255, 267 | levels_A2_v1.py (the step 1 agent of A2, JUDGE lane, 4 Oct 2026), filled from levels_TEMPLATE_v1.py@18b0fee8ef9abd14: th | the tests of card part 5 | - | - | - |
| A2 oracle_A2_v1.py | code/oracle_A2_v1.py | 17a9a95955f00502 | 2026-10-04T18:50:38Z | named in card part 5 | card part 5, lines 254 | oracle_A2_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 3 (test): THE INDEPENDENT READING OF A2 liq_breadth, writ | the tests of card part 5 | - | - | - |
| A2 plant_A2_v1.py | code/plant_A2_v1.py | d1aa9a0253225c45 | 2026-10-04T18:58:47Z | named in card part 5 | card part 5, lines 253 | plant_A2_v1.py (the JUDGE lane, 4 Oct 2026, step 3 of A2). PAPER F258. THE PLANTER of A2's edge cases, over plant_A1_v1. | the tests of card part 5 | - | - | - |
| A2 prod_A2_v1.py | code/prod_A2_v1.py | fd2c3a23d1d8cdb2 | 2026-10-04T18:57:31Z | T1 to T5 (card part 5) | card part 5, lines 249 on | prod_A2_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF A2 liq_breadth, written from its | the edition in force (L0B_EDITIONS_V23) | - | - | prod_A1_v1, prod_stamper_v2 |
| A2 prod_A2_v2.py | code/prod_A2_v2.py | e68b9416c8037df7 | 2026-10-06T10:11:42Z | - | - | prod_A2_v2.py (A1E for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_A2_v1.py fd2c3a23d1d8cdb2) with O | not in force (newer than V23's edition) | - | - | - |
| A2 prove_A2_v1.py | code/prove_A2_v1.py | 68154d6b2c0d256a | 2026-10-04T18:59:56Z | named in card part 5 | card part 5, lines 253, 265 | prove_A2_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 3 (test), T1: EVERY EDGE CASE OF A2 THROUGH ITS PRODUCER,  | the tests of card part 5 | - | - | - |
| A2 prove_A2_v2.py | code/prove_A2_v2.py | e0cd9b34e7fac670 | 2026-10-06T10:14:07Z | - | - | prove_A2_v2.py (A1E for the JUDGE, 6 Oct 2026). PAPER F258. = prove_A2_v1.py (68154d6b2c0d256a) with ONLY the names | not named by the card in force or V23 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v2/drive_l0b_A2_day.py e16dc45f12d5de27.
The shared pieces it runs on get their rows in the unit's SHARED table: code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of A2 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 2 (2026-10-07T00:39:53Z, SEED): prod_A2_v5.py 754a40ba11fd6248; driver ${DATA_DRIVE}/judge_scratch/work_CLK/drivers/drive_l0b_A2v5_day.py 97345bfe61ce1da5; card CARD_A2_V6.md 72aa3914fea654d6; status IN.

### 11a. Every installed row of A2, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 2026-10-07T00:39:53Z | SEED | prod_A2_v5.py | 754a40ba11fd6248 | drive_l0b_A2v5_day.py | 97345bfe61ce1da5 | CARD_A2_V6.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V3: WORK work_DAYB/links -> work_DB2/links; V5: NEEDS widened (no pack built from the raw files when the shared one is there) |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_A2_v1.py | fd2c3a23d1d8cdb2 | never | prod_A2_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF A2 liq_breadth, written from its card |
| prod_A2_v2.py | e68b9416c8037df7 | never | prod_A2_v2.py (A1E for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_A2_v1.py fd2c3a23d1d8cdb2) with ONLY its A1 |
| prod_A2_v3.py | b5414f4e7f997db1 | never | prod_A2_v3.py (CLK for the JUDGE, 6 Oct 2026 21:5xZ, board p4b). PAPER F258. EDITION 3 = edition 2 (prod_A2_v2.py e68b9416c8037df7) + RULE 22 of |
| prod_A2_v4.py | bebdf6433b7d08af | never | prod_A2_v4.py (CLK for the JUDGE, 6 Oct 2026 22:1xZ, board p4b). PAPER F258. A2 EDITION 3 (its first draft prod_A2_v3.py b5414f4e7f997db1 is |
| prod_A2_v5.py | 754a40ba11fd6248 | 2 | prod_A2_v5.py (CLK for the JUDGE, 6 Oct 2026 22:2xZ, board p4b). PAPER F258. A2 EDITION 3 = prod_A2_v4.py bebdf6433b7d08af (its clock |

A new edition of A2 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
