# A4 liq_wave: the architecture document (edition 4)

Edition 4 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_A4_V3.md 4b8f2aa2ceb3e898 with ONLY section 11 added (every edition of A4, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

Edition 3 (A1E, 6 Oct 2026 22:1xZ) = ARCH_A4_V2.md (4a4597f9d2fdd5b4) with ONLY 3 rows added to section 0 naming the edition of the rebuild's seed (E1R's row, 9dc12f30db93a01e), so that day_build's arch_check finds it in section 0 at the seed and the import-only edition at its install (both are the producer's, in that order).

Edition 2 (A1E for the JUDGE, 6 Oct 2026, board gE; FOR A1E ; FOR ALL 21:41:50Z) = ARCH_A4_V1.md (69cb20211d4d5bd9, ARC) with a new section 0 naming the import-only edition; everything after it is edition 1 of this document, unchanged: its card line numbers are those of registers/CARD_A4_V4.md, and the card in force, registers/CARD_A4_V6.md, holds those lines 4 lines lower for CARD_A4_V4.md lines 3 and after (its lines 3 to 6 are the edition lines of the import change and of the edition before it), with the tests of each edition appended at its end.

## 0. In force (the edition installed by day_build_v37 --install; registers/PRODUCER_EDITIONS.tsv row A4)

| piece | file | sha16 |
|---|---|---|
| card (edition 6, 249 lines) | registers/CARD_A4_V6.md | fe39709c22fcb5e7 |
| settings | registers/SETTINGS_A4_V2.tsv | caf015c66d191626 |
| edge cases (46) | registers/EDGES_A4_V3.tsv | 3709cbed2c12de57 |
| producer | code/prod_A4_v3.py | 27ec6ef261b3724b |
| A1 | loaded through code/edition_loader_v1.py (A1 = EL.load('A1'), its newest passed edition) | 175ef84d1e97c41a |
| day driver | work_A1E/build/drive_l0b_A4v3_day.py | 136a513005b762d6 |
| pass record | registers/CARD_A4_V6.md line 248: INSTALL PASS A4 prod_A4_v3.py 27ec6ef261b3724b IMPORT FAST PATH PASS jobs 8625 | job 8625 exit 0 |
| the rebuild's seed edition (E1R's READY row, work_E1R/E1_ROWS_V10.tsv; installed by --install-seed before this one) | code/prod_A4_v2.py | 9dc12f30db93a01e |
| its card | registers/CARD_A4_V5.md | 6ca214f56f7a5800 |
| its day driver | work_A1E/build/drive_l0b_A4v2_day.py | caeee12a238ddf26 |

MEM 1,300 MB as in force (E1R register L0B_EDITIONS_E1_DRAFT_V7.tsv 66b7d66af0e83c34, row A4); job 8625 measured the whole fast path (6 day() runs of A4 and A5 in turn) at a peak of 3,499 MB, 4 cores.


ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.

## 0 (edition 1 of this document). In force then (registers/L0B_EDITIONS_V23.tsv 1ebab7f340067d30, row A4)

| piece | file | sha16 |
|---|---|---|
| card (edition 4, 224 lines) | registers/CARD_A4_V4.md | 1b05e4d3a8e346d0 |
| settings | registers/SETTINGS_A4_V2.tsv | caf015c66d191626 |
| edge cases (46) | registers/EDGES_A4_V2.tsv | c22db3160e686019 |
| producer | code/prod_A4_v1.py | b48b0173966666a4 |
| the list of its names (12) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 50 to 61 | f0d591017d6df718 |
| day driver | work_DB2/drivers_v2/drive_l0b_A4_day.py | 92416afead4b8c09 |

Kind basic, needs -, status IN, MEM 1,300 MB, 45.7 s on 20 Jul (V23 row A4: kind, needs, status, mem_mb, seconds_20jul).

## 1. What it is (card part 1, lines 5 to 78)

| question | card lines |
|---|---|
| What it is | 7 to 8 |
| What it is used for | 9 to 10 |
| How to read it | 11 to 19 |
| Who reads it today, and by what rule | 20 to 37 |
| The five decisions | 38 to 47 |
| The settings | 48 to 62 |
| The scale and the limits | 63 to 78 |

## 2. The metrics: 12 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 111 to 144). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_A4_V2.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/A4.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 50 | 52 | 7, 9, 12, 17, 24, 25, 26, 27, 28, 29, 30, 31, 32, 42, 44, 69, 73 | 93, 107, 121, 130, 133, 141 | N1 N2 N3 N4 N5 N6 N7 N8 N9 N10 N11 N12 N13 N14 N15 N16 N17 N18 N19 N20 N21 N22 E1 E2 E3 E4 E5 E6 E7 E8 E9 E10 E11 E12 E13 E14 E15 E16 E17 E18 E19 E20 E21 E22 E23 E24 (46) | 60 s / 60 s | YES | wave_min_15m, wave_min_15m_w | yes |
| S01.coverage | 51 | 52 | 7, 9, 12, 17, 24, 25, 26, 27, 28, 29, 30, 31, 32, 42, 44, 69, 73 | 93, 107, 118, 121, 130, 133, 138, 141 | N1 N2 N4 N5 N6 N7 N13 N14 N18 E14 E16 (11) | 60 s / 60 s | NO | - | yes |
| S02 | 52 | 53 | 7, 9, 12, 17, 34, 42, 46, 68 | 93, 107, 122, 130, 133, 140 | N1 N2 N3 N4 N5 N6 N7 N8 N9 N13 N15 N17 N20 E1 E2 E3 E5 E6 E7 E10 E13 E14 E22 (23) | 60 s / 60 s | NO | fuel, EF.ef_dl_fuel_state, EF.ef_dl_fuel_state_w | yes |
| S02.coverage | 53 | 53 | 7, 9, 12, 17, 34, 42, 46, 68 | 93, 107, 118, 122, 130, 133, 138, 140 | none (0) | 60 s / 60 s | NO | - | yes |
| S03 | 54 | 54 | 7, 9, 13, 17, 34, 45 | 93, 107, 123, 130, 133 | N1 N2 N3 N4 N5 N6 N7 N8 N9 N10 N13 N14 N15 N16 N17 N18 N19 N20 N21 N22 E1 E2 E3 E4 E5 E7 E8 E9 E10 E11 E12 E13 E14 E15 E17 E18 E20 E22 E23 (39) | 60 s / 60 s | YES | min_since_wave, min_since_wave_w | yes |
| S03.coverage | 55 | 54 | 7, 9, 13, 17, 34, 45 | 93, 107, 118, 123, 130, 133, 138 | none (0) | 60 s / 60 s | NO | - | yes |
| S04 | 56 | 55 | 7, 9, 13, 16, 33, 34, 36, 43, 44, 70 | 93, 124, 130, 133, 135, 143 | N1 N2 N3 N4 N5 N6 N7 N8 N9 N12 N13 N17 N20 E1 E2 E3 E5 E6 E7 E8 E9 E10 E11 E12 E13 E14 E15 E16 E17 E18 E21 E22 E23 (33) | 60 s / 60 s | YES | m5_long_wave_age, coin.m5_long_wave_age, m5_mkt_long_wave_age | yes |
| S04.coverage | 57 | 55 | 7, 9, 13, 16, 33, 34, 36, 43, 44, 70 | 93, 107, 118, 124, 130, 133, 135, 138, 143 | N2 N7 N9 N17 E8 E9 E10 E12 E14 E15 E16 (11) | 60 s / 60 s | NO | - | yes |
| S05 | 58 | 56 | 7, 9, 13, 16, 33, 34, 43, 61, 71, 72 | 93, 124, 130, 133, 135, 143 | N1 N2 N3 N4 N5 N6 N7 N9 N12 E1 E13 E19 E21 E22 (14) | 60 s / 60 s | YES | m5_short_wave_age, coin.m5_short_wave_age, m5_mkt_short_wave_age | yes |
| S05.coverage | 59 | 56 | 7, 9, 13, 16, 33, 34, 43, 61, 71, 72 | 93, 107, 118, 124, 130, 133, 135, 138, 143 | none (0) | 60 s / 60 s | NO | - | yes |
| S06 | 60 | 57 | 7, 9, 12, 17, 34, 60, 67 | 93, 107, 120, 130, 133, 141, 142 | N1 N2 N3 N4 N5 N6 N7 N8 N9 N10 N11 N12 N13 N14 N15 N16 N17 N18 N19 N20 N21 N22 E1 E2 E7 E13 E14 E17 E19 E20 E21 E22 E23 E24 (34) | 60 s / 60 s | NO | wave_now, EF.ef_dl_wave | yes |
| S06.coverage | 61 | 57 | 7, 9, 12, 17, 34, 60, 67 | 93, 107, 118, 120, 130, 133, 138, 141, 142 | N7 N14 (2) | 60 s / 60 s | NO | - | yes |

Notes, each with its source:
- 12 of the 12 register names are built on 21 Jul.
- Fifths NO (register column fifths): 8 names: S01.coverage, S02, S02.coverage, S03.coverage, S04.coverage, S05.coverage, S06, S06.coverage.
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 79 to 110)

- Part 2's headings: **Inputs** line 81; **Outputs** line 92.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_A4_v1.py): prod_A1_v1 (NOT the edition in force: prod_A1_v2.py); prod_stamper_v2.
- Its driver work_DB2/drivers_v2/drive_l0b_A4_day.py (sha16 on disk 92416afead4b8c09) names: prod_A4_v1 (the edition in force).
- Its driver's NEEDS lines: "# DB2 (5 Oct 2026, 14:2xZ): ${DATA_DRIVE}/judge_scratch/work_DB2/drivers_v1/drive_l0b_A4_day.py 917a48aa9ea8d24d with NEEDS widened to registers/L0B_READER_MAP_V1.tsv (the days the producer reads; 17 Jul job 6641: this driver's reader built 50 liquidations_v6 packs of a day from the raw files, th" / "NEEDS = {'reader_v6': [-3, -2, -1, 0]}" / "for rdir, offs in sorted(NEEDS.items()):".
- Code of code/ it imports: paths_v1.py e76599a8904cc60c, prod_A1_v1.py a3a48073381fae4a.
- Settings files its code names: SETTINGS_A4_V2.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/A4.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 6110 | - |
| driver | drive_l0b_A4_day.py | bf03d218b5e77cfa |
| driver | day_build_v1.py | 9b5d541bf4ee0dbc |
| edition | prod_A4_v1.py | b48b0173966666a4 |
| settings | SETTINGS_A4_V2.tsv | caf015c66d191626 |
| marker | liquidations_v6_20260718 | 29ffe29f716ea44f |
| marker | liquidations_v6_20260719 | ab1b3c97ffb1e426 |
| marker | liquidations_v6_20260720 | fb6bab549056ee7e |
| marker | liquidations_v6_20260721 | 55feee6a80f492da |
| links | packs_6110_A4_20260721 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 79 to 110)

- Part 2's output lines: **Outputs** line 92.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): A4.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/A4.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/A4.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/A4.manifest.tsv of each day folder: 17,280 rows, 12 names, 1 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721, 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming A4: 142, 229, 502, 503, 504, 505.

## 5. How it is computed (card part 3, lines 111 to 144)

- Part 3's headings: **Source.** line 113; **Processing.** line 115; **Open choices** line 137.
- In the code: 25 lines marked '# M:' (25 different names) in code/prod_A4_v1.py (grep).
- Lines of the card holding the word OPEN: -.

## 6. Edge cases (card part 4, lines 145 to 204; registers/EDGES_A4_V2.tsv c22db3160e686019)

- 46 cases in EDGES_A4_V2.tsv: 22 shared input cases (N ids) and 24 own cases (E ids).
- Part 4's headings: **Shared: the input cases of a producer built on A1** line 149; **A4's own cases.** line 176.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 205 to 224)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 209 | "each case planted as Tardis files (plant_A1_v1.py; plant_A4_v1.py adds the spread rows of N17), run through prod_A4_v1.py: day() at m, at() at a fire / every setting the case is about gives its exact " |
| T2 Two readings | 210 | "each case through the independent reading oracle_A4_v1.py (A1's values from oracle_A1_v1.a1()), written from this card / it equals the hand answer (edges_check_v10.py --card, with its self-test)" |
| T3 Real days | 211 | "17 Sep (then 28 Jul and 19 Aug): every setting at every minute end / every value and reason equals a recompute written apart (levels_A4_v1.py, the step 1 levels code); every difference explained to th" |
| T4 Stamps and empties | 212 | "every value of T3 / the 8 stamps filled through the stamper; empty never 0; known_at never after as_of; the stamper refuses a value beside a reason" |
| T5 Same bytes | 213 | "a day built twice / the same hash" |
| T6 Levels | 214 | "from T3 / the scale and the limits written into part 1" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v10.py | d6b578d2a0a39f88 | 210, 217 |
| code/levels_A4_v1.py | 14cdcf50170e7456 | 211 |
| code/oracle_A4_v1.py | 5c349d410722e423 | 210 |
| code/plant_A1_v1.py | fb6b84d03c5897af | 209 |
| code/plant_A4_v1.py | b82fcae65444089d | 209 |
| code/prod_A4_v1.py | b48b0173966666a4 | 209 |
| code/prove_A4_v1.py | a693a1a1da30eb82 | 218 |

No runner job is named in part 5: the receipt of each result is the card's own part 5 (written by the lane that ran the tests).

## 8. Interfaces: who reads A4, and how

| reader | what it reads | how | source |
|---|---|---|---|
| A7 (prod_A7_v1.py) | the code of prod_A4_v1 (an import) | prod_A7_v1.py imports prod_A4_v1: the edition in force |  grep of prod_A7_v1.py |
| PREP_LVF_A2 (fill_LV5_v1.py) | the code of prod_A4_v1 (an import) | fill_LV5_v1.py imports prod_A4_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_A4 (fill_LV5_v1.py) | the code of prod_A4_v1 (an import) | fill_LV5_v1.py imports prod_A4_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_B1 (fill_LV5_v1.py) | the code of prod_A4_v1 (an import) | fill_LV5_v1.py imports prod_A4_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_C4C6 (fill_LV5_v1.py) | the code of prod_A4_v1 (an import) | fill_LV5_v1.py imports prod_A4_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_C5 (fill_LV5_v1.py) | the code of prod_A4_v1 (an import) | fill_LV5_v1.py imports prod_A4_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_D2 (fill_LV5_v1.py) | the code of prod_A4_v1 (an import) | fill_LV5_v1.py imports prod_A4_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_D3 (fill_LV5_v1.py) | the code of prod_A4_v1 (an import) | fill_LV5_v1.py imports prod_A4_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_D4 (fill_LV5_v1.py) | the code of prod_A4_v1 (an import) | fill_LV5_v1.py imports prod_A4_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_E1 (fill_LV5_v1.py) | the code of prod_A4_v1 (an import) | fill_LV5_v1.py imports prod_A4_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_E3 (fill_LV5_v1.py) | the code of prod_A4_v1 (an import) | fill_LV5_v1.py imports prod_A4_v1: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_Y3 (fill_LV5_v1.py) | the code of prod_A4_v1 (an import) | fill_LV5_v1.py imports prod_A4_v1: the edition in force |  grep of fill_LV5_v1.py |
| WORDS (prod_WORDS_v7.py) | the code of prod_A4_v1 (an import) | prod_WORDS_v7.py imports prod_A4_v1: the edition in force |  grep of prod_WORDS_v7.py |
| FIFTHS (prod_FIFTHS_v6.py) | A4's built part | handed in by the day build | V23 row FIFTHS, column needs: A4 |
| HEALTH (prod_HEALTH_v5.py) | A4's built part | handed in by the day build | V23 row HEALTH, column needs: A4 |
| LEVELS, through PREP_LVF_A4 (fill_LV5_v1.py) | A4's values for the LEVELS fill | the PREP row runs before LEVELS in the day build | V23 rows PREP_LVF_A4 and LEVELS, column needs |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- Name only, no import line (a docstring, a comment or a string; nothing read through it): the edition or driver of LEVELS names prod_A4_v1.
- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming A4: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading A4's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). A4's driver: work_DB2/drivers_v2/drive_l0b_A4_day.py 92416afead4b8c09, arguments '{D} {J}', packs style driver_links, MEM 1,300 MB (V23 row A4).
- The editions of A4 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_A4_v1.py | b48b0173966666a4 | 2026-10-04T18:51:42Z | in force (V23) |
| code/prod_A4_v2.py | 9dc12f30db93a01e | 2026-10-06T10:11:42Z | newer, not named by V23 (not in force) |

- The days, from each day folder's parts/A4.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | A4.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_A4_v1.py | 17,280 | 1 | 2a49258a38828281 | 66063f75c0898031 | NO_T5 | 2026-10-05T15:33:48Z | yes |
| 20260707 | 20260707_r3 | prod_A4_v1.py | 17,280 | 1 | aded287f1e58c3b2 | baeec3929f02d409 | NO_T5 | 2026-10-05T15:53:29Z | yes |
| 20260708 | 20260708_r3 | prod_A4_v1.py | 17,280 | 1 | 30b567d035d98c54 | 580c1effdd7c1582 | NO_T5 | 2026-10-05T16:10:40Z | yes |
| 20260709 | 20260709_r3 | prod_A4_v1.py | 17,280 | 1 | 200191abd9b8e1cd | e0c905dfa5c40cf0 | NO_T5 | 2026-10-05T16:36:48Z | yes |
| 20260710 | 20260710_r3 | prod_A4_v1.py | 17,280 | 1 | 155ce23f19763461 | aed8879286a8488a | NO_T5 | 2026-10-05T16:46:29Z | yes |
| 20260711 | 20260711_r3 | prod_A4_v1.py | 17,280 | 1 | d624fd17593fecd5 | e51c7e08a3d3d32e | NO_T5 | 2026-10-05T16:24:16Z | yes |
| 20260712 | 20260712_r3 | prod_A4_v1.py | 17,280 | 1 | 2bc94f42463b056e | 5cab1ca7f1ff97e4 | NO_T5 | 2026-10-05T16:01:18Z | yes |
| 20260713 | 20260713_r3 | prod_A4_v1.py | 17,280 | 1 | ea71dfa506537315 | 89f09188faa865bc | NO_T5 | 2026-10-05T15:31:43Z | yes |
| 20260714 | 20260714_r3 | prod_A4_v1.py | 17,280 | 1 | c112b3da00c7d62e | 22339f879e839953 | NO_T5 | 2026-10-05T15:17:54Z | yes |
| 20260715 | 20260715_r3 | prod_A4_v1.py | 17,280 | 1 | 1ef98be8c3205053 | fe2f48c49beff896 | NO_T5 | 2026-10-05T15:04:39Z | yes |
| 20260716 | 20260716_r3 | prod_A4_v1.py | 17,280 | 1 | cf372d77b5329a87 | 31914c4e3415a6c6 | NO_T5 | 2026-10-05T14:46:06Z | yes |
| 20260717 | 20260717_r3 | prod_A4_v1.py | 17,280 | 1 | b40ad17da8f9f09d | d9294dee614f736a | NO_T5 | 2026-10-05T14:17:39Z | yes |
| 20260718 | 20260718_r3 | prod_A4_v1.py | 17,280 | 1 | 3a23b2e7e031442a | ca826cd2b021775d | NO_T5 | 2026-10-05T13:56:24Z | yes |
| 20260719 | 20260719_r3 | prod_A4_v1.py | 17,280 | 1 | 10d02bba2d93995d | 10d5783001c4f51b | NO_T5 | 2026-10-05T13:51:26Z | yes |
| 20260720 | 20260720_r3 | prod_A4_v1.py | 17,280 | 1 | accf91588a5802cb | 7238509c9d45a443 | NO_T5 | 2026-10-05T07:11:05Z | yes |
| 20260721 | 20260721_r5 | prod_A4_v1.py | 17,280 | 1 | b7076914a1e65f7a | 07ffb683a20d8a34 | NO_T5 | 2026-10-05T10:26:15Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_A4_v1.py | 17,280 | 1 | 6de59789be3ab74c | a5cc124d00160340 | EQUAL | 2026-10-05T05:50:17Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. A4's baseline rows (what the push check will read)

The rows A4 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| A4 architecture V1 | registers/ARCH_A4_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | A4's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing A4 | the registers it names | - | - |
| A4 card V4 | registers/CARD_A4_V4.md | 1b05e4d3a8e346d0 | 2026-10-04T19:02:27Z | T2 (edges_check_v14 --card) | card part 5 | A4's definition, five parts | before reading or changing A4 | - | - | - |
| A4 settings V2 | registers/SETTINGS_A4_V2.tsv | caf015c66d191626 | 2026-10-04T18:47:14Z | T1, T2 | card part 5 | the settings as data | read by code/prod_A4_v1.py | - | - | - |
| A4 edges V2 | registers/EDGES_A4_V2.tsv | c22db3160e686019 | 2026-10-04T18:49:47Z | T2 | card part 5 | the 46 edge cases as data | T1 and T2 | - | - | - |
| A4 card_write_A4_v1.py | code/card_write_A4_v1.py | a6b1025fe0676f6e | 2026-10-04T16:23:45Z | - | - | card_write_A4_v1.py (the A4 step 1 agent, JUDGE lane, 4 Oct 2026). PAPER F258. Steps 1c to 1e of producer A4 liq_wave (L | not named by the card in force or V23 | - | - | - |
| A4 levels_A4_v1.py | code/levels_A4_v1.py | 14cdcf50170e7456 | 2026-10-04T16:15:45Z | named in card part 5 | card part 5, lines 211 | levels_A4_v1.py (the A4 step 1 agent, JUDGE lane, 4 Oct 2026). PAPER F258. Step 1f of producer A4 liq_wave: the levels o | the tests of card part 5 | - | - | - |
| A4 oracle_A4_v1.py | code/oracle_A4_v1.py | 5c349d410722e423 | 2026-10-04T18:49:04Z | named in card part 5 | card part 5, lines 210 | oracle_A4_v1.py (the A4 lane for the JUDGE, 4 Oct 2026). PAPER F258. STEP 3 (test): THE INDEPENDENT READING OF A4 liq_wa | the tests of card part 5 | - | - | - |
| A4 plant_A4_v1.py | code/plant_A4_v1.py | b82fcae65444089d | 2026-10-04T18:52:30Z | named in card part 5 | card part 5, lines 209 | plant_A4_v1.py (the A4 lane for the JUDGE, 4 Oct 2026, step 3 of A4). PAPER F258. Edition 1 = plant_A1_v1.py (used whole | the tests of card part 5 | - | - | - |
| A4 prod_A4_v1.py | code/prod_A4_v1.py | b48b0173966666a4 | 2026-10-04T18:51:42Z | T1 to T5 (card part 5) | card part 5, lines 205 on | prod_A4_v1.py (the A4 lane for the JUDGE, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF A4 liq_wave, written  | the edition in force (L0B_EDITIONS_V23) | - | - | paths_v1, prod_A1_v1 |
| A4 prod_A4_v2.py | code/prod_A4_v2.py | 9dc12f30db93a01e | 2026-10-06T10:11:42Z | - | - | prod_A4_v2.py (A1E for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_A4_v1.py b48b0173966666a4) with O | not in force (newer than V23's edition) | - | - | - |
| A4 prove_A4_v1.py | code/prove_A4_v1.py | a693a1a1da30eb82 | 2026-10-04T18:52:30Z | named in card part 5 | card part 5, lines 218 | prove_A4_v1.py (the A4 lane for the JUDGE, 4 Oct 2026). PAPER F258. STEP 3 (test), T1: EVERY EDGE CASE OF A4 THROUGH ITS | the tests of card part 5 | - | - | - |
| A4 prove_A4_v2.py | code/prove_A4_v2.py | 5c2661d2c00e047d | 2026-10-06T10:14:07Z | - | - | prove_A4_v2.py (A1E for the JUDGE, 6 Oct 2026). PAPER F258. = prove_A4_v1.py (a693a1a1da30eb82) with ONLY the names | not named by the card in force or V23 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v2/drive_l0b_A4_day.py 92416afead4b8c09.
The shared pieces it runs on get their rows in the unit's SHARED table: code/paths_v1.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of A4 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 3 (2026-10-07T00:39:53Z, SEED): prod_A4_v3.py 27ec6ef261b3724b; driver ${DATA_DRIVE}/judge_scratch/work_A1E/build/drive_l0b_A4v3_day.py 136a513005b762d6; card CARD_A4_V6.md fe39709c22fcb5e7; status IN.

### 11a. Every installed row of A4, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 3 | 2026-10-07T00:39:53Z | SEED | prod_A4_v3.py | 27ec6ef261b3724b | drive_l0b_A4v3_day.py | 136a513005b762d6 | CARD_A4_V6.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V3: WORK work_DAYB/links -> work_DB2/links; V5: NEEDS widened (no pack built from the raw files when the shared one is there) |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_A4_v1.py | b48b0173966666a4 | never | prod_A4_v1.py (the A4 lane for the JUDGE, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF A4 liq_wave, written from its card |
| prod_A4_v2.py | 9dc12f30db93a01e | never | prod_A4_v2.py (A1E for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_A4_v1.py b48b0173966666a4) with ONLY its A1 |
| prod_A4_v3.py | 27ec6ef261b3724b | 3 | prod_A4_v3.py (A1E for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 3 = edition 2 (prod_A4_v2.py 9dc12f30db93a01e) with ONLY its import of A1 |
| prod_A4_v4.py | b4cda2d847795034 | never | prod_A4_v4.py (A1E for the JUDGE, 6 Oct 2026, board a1s; FOR A1E 22:20:39Z OPEN 3 B, 21:52:59Z OPEN 1 A). PAPER F258. EDITION 4 = edition 3 |

A new edition of A4 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
