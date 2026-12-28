# TRUTH_GRADE TRUTH_GRADE: the architecture document (edition 3)

Edition 3 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_TRUTH_GRADE_V2.md 20c26ae1f6b9a191 with ONLY section 11 added (every edition of TRUTH_GRADE, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.


**Edition 2 of this document (HCK2 for the JUDGE, 6 Oct 2026, board gH; FOR ALL 21:41:50Z: an import-only edition comes with ARCH_<P>_V<n+1>.md naming its sha16 in section 0).** = ARCH_TRUTH_GRADE_V1.md (a45cbe08c69d92c9) with section 0 naming the import-only edition code/prod_TRUTH_GRADE_v3.py (card edition 3): its edition 1 and edition 2 code in one file, with TRUTH_PATH loaded through code/edition_loader_v1.py (the edition in force), never prod_TRUTH_PATH_v1.py by name; no rule, setting, edge case or value changed (its card, part 5 at the end: IMPORT FAST PATH PASS, job 8621). Every section after section 0 is edition 1's, as written then (its producer and driver lines name the files in force then).

## 0. In force for the rebuild of 20 and 21 Jul (the import-only edition; its INSTALL PASS line in registers/CARD_TRUTH_GRADE_V3.md)

| piece | file | sha16 |
|---|---|---|
| card (edition 3, 226 lines) | registers/CARD_TRUTH_GRADE_V3.md | c85edbcb7729e14f |
| settings | registers/SETTINGS_TRUTH_GRADE_V1.tsv | ded2e72fd4ad1a40 |
| edge cases | registers/EDGES_TRUTH_GRADE_V2.tsv | 4f3f2fedba07afdc |
| producer | code/prod_TRUTH_GRADE_v3.py | e081d72c3d4d1e6c |
| the list of its names (76) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 9972 to 10047 | f0d591017d6df718 |
| day driver | work_HCK2/drivers/drive_fid_TRUTH_GN_v3.py | 7e88b217dd71b53e |
| its prover (the driver's digest) | code/prove_TRUTH_GRADE_v2.py | 27bff5af8caea3f2 |
| the TRUTH_PATH prover | code/prove_TRUTH_PATH_v5.py | ba1d9393e0d39520 |
| the loader its imports go through | code/edition_loader_v1.py | 175ef84d1e97c41a |

Its pass: hb/HCK2.txt, the IMPORT FAST PATH (day() byte-equal to prod_TRUTH_GRADE_v2.py 6d16a69c9ba0fba3 on 20 and 21 Jul, T5 the same hash twice), job 8621; the drivers' chain on test roots, job 8639.

## 1. What it is (card part 1, lines 8 to 78)

| question | card lines |
|---|---|
| What it is | 10 to 11 |
| What it is used for | 12 to 13 |
| How to read it | 14 to 20 |
| Who reads it today, and by what rule | 21 to 30 |
| The five decisions | 31 to 32 |
| The settings | 33 to 77 |
| The scale and the limits | 78 |

## 2. The metrics: 76 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 99 to 124). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_TRUTH_GRADE_V2.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/TRUTH_GRADE.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 9972 | 37 | 12 | - | N1a N1b N2 N4 N5a N5b N8 E1 E2 E3 E19 E20 E21 E22 E23 E28 E29 E31 E34 E35 (20) | at a fire / at a fire | NO | fade_touch_0.5 | yes |
| S01.quotes_off | 9973 | 37 | 12 | 86, 92, 104, 115 | E29 (1) | at a fire / at a fire | NO | - | yes |
| S02 | 9974 | 38 | 12 | - | E1 E3 E4 E34 (4) | at a fire / at a fire | NO | fade_touch_0.8 | yes |
| S02.quotes_off | 9975 | 38 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S03 | 9976 | 39 | 12 | 86, 104 | E3 E5 E6 E23 E34 (5) | at a fire / at a fire | NO | fade_touch_1 | yes |
| S03.quotes_off | 9977 | 39 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S04 | 9978 | 40 | 12 | - | E7 E8 E34 (3) | at a fire / at a fire | NO | fade_touch_1.5 | yes |
| S04.quotes_off | 9979 | 40 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S05 | 9980 | 41 | 12 | 86, 104 | N2 N4 E1 E19 E20 E21 E22 E34 (8) | at a fire / at a fire | NO | fade_speed_0.5 | yes |
| S05.quotes_off | 9981 | 41 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S06 | 9982 | 42 | 12 | - | E1 E34 (2) | at a fire / at a fire | NO | fade_speed_0.8 | yes |
| S06.quotes_off | 9983 | 42 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S07 | 9984 | 43 | 12 | - | E5 E34 (2) | at a fire / at a fire | NO | fade_speed_1 | yes |
| S07.quotes_off | 9985 | 43 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S08 | 9986 | 44 | 12 | - | E34 (1) | at a fire / at a fire | NO | fade_speed_1.5 | yes |
| S08.quotes_off | 9987 | 44 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S09 | 9988 | 45 | 12 | - | N2 E1 E9 E10 E23 E24 E25 E27 E30 E31 E34 (11) | at a fire / at a fire | NO | fade_heat_0.5 | yes |
| S09.quotes_off | 9989 | 45 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S10 | 9990 | 46 | 12 | - | E1 E23 E24 E34 (4) | at a fire / at a fire | NO | fade_heat_0.8 | yes |
| S10.quotes_off | 9991 | 46 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S11 | 9992 | 47 | 12 | - | E23 E34 (2) | at a fire / at a fire | NO | fade_heat_1 | yes |
| S11.quotes_off | 9993 | 47 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S12 | 9994 | 48 | 12 | - | E23 E34 (2) | at a fire / at a fire | NO | fade_heat_1.5 | yes |
| S12.quotes_off | 9995 | 48 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S13 | 9996 | 49 | 12 | - | N2 E1 E9 E10 E11 E12 E13 E14 E15 E16 E17 E18 E23 E24 E25 E26 E27 E30 E34 (19) | at a fire / at a fire | NO | fade_heatband_0.5 | yes |
| S13.quotes_off | 9997 | 49 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S14 | 9998 | 50 | 12 | - | E24 E34 (2) | at a fire / at a fire | NO | fade_heatband_0.8 | yes |
| S14.quotes_off | 9999 | 50 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S15 | 10000 | 51 | 12 | - | E23 E34 (2) | at a fire / at a fire | NO | fade_heatband_1 | yes |
| S15.quotes_off | 10001 | 51 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S16 | 10002 | 52 | 12 | - | E34 (1) | at a fire / at a fire | NO | fade_heatband_1.5 | yes |
| S16.quotes_off | 10003 | 52 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S17 | 10004 | 53 | 12 | - | N1a N2 E1 E2 E3 E4 E5 E6 E7 E8 E21 E22 E23 E25 E28 E34 (16) | at a fire / at a fire | NO | fade_offer_size | yes |
| S17.quotes_off | 10005 | 53 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S18 | 10006 | 54 | 12 | - | N2 E1 E3 E7 E10 E12 E18 E20 E23 E25 E34 (11) | at a fire / at a fire | NO | fade_line | yes |
| S18.quotes_off | 10007 | 54 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S19 | 10008 | 55 | 12, 26, 27, 28 | - | N1a N1b N2 N5a N5b E1 E2 E9 E10 E11 E12 E13 E14 E15 E16 E17 E18 E22 E23 E24 E25 E26 E27 E29 E30 E31 E32 E34 E35 (29) | at a fire / at a fire | NO | fade_verdict | yes |
| S19.quotes_off | 10009 | 55 | 12, 26, 27, 28 | 86, 92, 104, 115 | N1a E29 (2) | at a fire / at a fire | NO | - | yes |
| S20 | 10010 | 56 | 12 | - | N2 E26 E27 E33 (4) | at a fire / at a fire | NO | ride_touch_0.5 | yes |
| S20.quotes_off | 10011 | 56 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S21 | 10012 | 57 | 12 | - | E33 (1) | at a fire / at a fire | NO | ride_touch_0.8 | yes |
| S21.quotes_off | 10013 | 57 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S22 | 10014 | 58 | 12 | - | E33 (1) | at a fire / at a fire | NO | ride_touch_1 | yes |
| S22.quotes_off | 10015 | 58 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S23 | 10016 | 59 | 12 | - | E33 (1) | at a fire / at a fire | NO | ride_touch_1.5 | yes |
| S23.quotes_off | 10017 | 59 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S24 | 10018 | 60 | 12 | - | E26 E33 (2) | at a fire / at a fire | NO | ride_speed_0.5 | yes |
| S24.quotes_off | 10019 | 60 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S25 | 10020 | 61 | 12 | - | E33 (1) | at a fire / at a fire | NO | ride_speed_0.8 | yes |
| S25.quotes_off | 10021 | 61 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S26 | 10022 | 62 | 12 | - | E33 (1) | at a fire / at a fire | NO | ride_speed_1 | yes |
| S26.quotes_off | 10023 | 62 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S27 | 10024 | 63 | 12 | - | E33 (1) | at a fire / at a fire | NO | ride_speed_1.5 | yes |
| S27.quotes_off | 10025 | 63 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S28 | 10026 | 64 | 12 | - | E26 E33 (2) | at a fire / at a fire | NO | ride_heat_0.5 | yes |
| S28.quotes_off | 10027 | 64 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S29 | 10028 | 65 | 12 | - | E33 (1) | at a fire / at a fire | NO | ride_heat_0.8 | yes |
| S29.quotes_off | 10029 | 65 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S30 | 10030 | 66 | 12 | - | E33 (1) | at a fire / at a fire | NO | ride_heat_1 | yes |
| S30.quotes_off | 10031 | 66 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S31 | 10032 | 67 | 12 | - | E33 (1) | at a fire / at a fire | NO | ride_heat_1.5 | yes |
| S31.quotes_off | 10033 | 67 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S32 | 10034 | 68 | 12 | - | E26 E33 (2) | at a fire / at a fire | NO | ride_heatband_0.5 | yes |
| S32.quotes_off | 10035 | 68 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S33 | 10036 | 69 | 12 | - | E33 (1) | at a fire / at a fire | NO | ride_heatband_0.8 | yes |
| S33.quotes_off | 10037 | 69 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S34 | 10038 | 70 | 12 | - | E33 (1) | at a fire / at a fire | NO | ride_heatband_1 | yes |
| S34.quotes_off | 10039 | 70 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S35 | 10040 | 71 | 12 | - | E33 (1) | at a fire / at a fire | NO | ride_heatband_1.5 | yes |
| S35.quotes_off | 10041 | 71 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S36 | 10042 | 72 | 12 | - | E26 E33 (2) | at a fire / at a fire | NO | ride_offer_size | yes |
| S36.quotes_off | 10043 | 72 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S37 | 10044 | 73 | 12 | - | E33 (1) | at a fire / at a fire | NO | ride_line | yes |
| S37.quotes_off | 10045 | 73 | 12 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |
| S38 | 10046 | 74 | 12, 26, 27, 28 | - | N1a N1b N2 E26 E27 E33 (6) | at a fire / at a fire | NO | ride_verdict | yes |
| S38.quotes_off | 10047 | 74 | 12, 26, 27, 28 | 86, 92, 104, 115 | none (0) | at a fire / at a fire | NO | - | yes |

Notes, each with its source:
- 76 of the 76 register names are built on 21 Jul.
- Fifths NO (register column fifths): 76 names: S01, S01.quotes_off, S02, S02.quotes_off, S03, S03.quotes_off, S04, S04.quotes_off, S05, S05.quotes_off, S06, S06.quotes_off and 64 more (the table).
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 79 to 98)

- Part 2's headings: **Inputs** line 81; **Outputs** line 88.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_TRUTH_GRADE_v2.py): prod_TRUTH_GRADE_v1 (NOT the edition in force: prod_TRUTH_GRADE_v2.py); prod_stamper_v2.
- Its driver work_DB2/drivers_v3/drive_db2_ruled_v1.py (sha16 on disk 193b740d31eebcd5) names: no producer code.
- Code of code/ it imports: l0b_fire_form_v1.py ddabd763d8519738, prod_TRUTH_GRADE_v1.py 8051b7eb374a6493, prod_stamper_v2.py 3dbca3dc161f813a.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/TRUTH_GRADE.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 6881 | - |
| driver | drive_db2_ruled_v1.py | 193b740d31eebcd5 |
| driver | day_build_v25.py | be9535529946ec83 |
| edition | prod_TRUTH_GRADE_v2.py | 6d16a69c9ba0fba3 |
| settings | - | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 79 to 98)

- Part 2's output lines: **Outputs** line 88.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): TRUTH_GRADE.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/TRUTH_GRADE.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/TRUTH_GRADE.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/TRUTH_GRADE.manifest.tsv of each day folder: 8,740 rows, 76 names, 21 coins on 20260720; 7,600 rows, 76 names, 23 coins on 20260721; 16,188 rows, 76 names, 31 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming TRUTH_GRADE: 185, 272, 408, 622, 623, 624.

## 5. How it is computed (card part 3, lines 99 to 124)

- Part 3's headings: **Source.** line 101; **Processing.** line 103; **Choices no record decides** line 118.
- In the code: 1 lines marked '# M:' (1 different names) in code/prod_TRUTH_GRADE_v2.py (grep).
- Lines of the card holding the word OPEN: 105, 111, 118, 119, 120, 121.

## 6. Edge cases (card part 4, lines 125 to 186; registers/EDGES_TRUTH_GRADE_V2.tsv 4f3f2fedba07afdc)

- 42 cases in EDGES_TRUTH_GRADE_V2.tsv: 7 shared input cases (N ids) and 35 own cases (E ids).
- Part 4's headings: **TRUTH_GRADE's own cases** line 141.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 187 to 212)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 191 | "each case planted (code/plant_TR_v1.py), TRUTH_PATH run on it, its rows handed to TRUTH_GRADE (day(), or at() for read+) / every setting the case is about gives its exact answer, flags, stated stamps " |
| T2 Two readings | 192 | "each case through the independent reading (code/oracle_TRUTH_GRADE_v1.py, on oracle_TRUTH_PATH_v1's reading of the plant), before building: edges_check_v14.py --card / it equals the hand answer" |
| T3 Real day | 193 | "20260917: every fire of the positions list and of the engine list, fade and ride, every setting and the quotes beside, against the reading run on the readers' rows (oracle_TRUTH_PATH_v1.reading_rows, " |
| T4 Stamps and empties | 194 | "every value of T3 through stamp_rows / the 8 stamps filled; empty never 0; known_at never after as_of" |
| T5 Same bytes | 195 | "the day built twice / the same hash" |
| T6 Levels | 196 | "from T3 / the scale written into part 1" |
| T2 | 202 | "edges_check_v14 --producer TRUTH_GRADE --tag TRUTH_GRADE --card ../registers/CARD_TRUTH_GRADE_V2.md --selftest, job 6666 / in hb/FID.txt and the package return" |
| T1 | 203 | "work_FID/pair_fid_v4.py (4c3166c2f8672e38), job 6636: case E35 through prod_TRUTH_GRADE_v2 (P1 one fid per row, the planted fire's; P2 the two fires' rows equal but the fid; P3 the flags = join(the pr" |
| T3 20260917 | 205 | "job 6611 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 16188 rows equal but the flag, " |
| T3 20260720 | 206 | "job 6612 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 8740 rows equal but the flag, t" |
| T4 20260917 | 207 | "job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files / 16188 rows stamped, 0 refused, 0 without a fid: PASS" |
| T4 20260720 | 208 | "job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files / 8740 rows stamped, 0 refused, 0 without a fid: PASS" |
| T5 20260917 | 209 | "day() hash in job 6611, against the recorded T5 / 517f12decce37e6e EQUAL (recorded 517f12decce37e6e); the written text 92b680df991e0185 (the rebuild must give the same text)" |
| T5 20260720 | 210 | "day() hash in job 6612, against the recorded T5 / b9cbc33db55fee87 NO_T5 (recorded None); the written text f640beac965e36c1 (the rebuild must give the same text)" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 192 |
| code/oracle_TRUTH_GRADE_v1.py | 3fb3254ad71fdfd5 | 192 |
| code/pair_fid_v4.py | NOT IN code/ | 203 |
| code/plant_TR_v1.py | 32f299222bc49051 | 191 |
| code/t3_fid_v4.py | NOT IN code/ | 205, 206 |
| code/t4_fid_v1.py | NOT IN code/ | 207, 208 |
| work_FID/pair_fid_v4.py | 4c3166c2f8672e38 | 203 |
| work_FID/t3_fid_v4.py | c2a7c0c58c341f06 | 205, 206 |
| work_FID/t4_fid_v1.py | b32c2f67d5eafa11 | 207, 208 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 6611 | orch1_20260817/runner/Q_JUDGE/logs/6611_judge_FID_t3_TRUTH_GRADE_20260917.log; orch1_20260817/runner/Q_JUDGE/logs/6611_judge_FID_t3_TRUTH_GRADE_20260917.status | 205, 209 |
| 6612 | orch1_20260817/runner/Q_V1/logs/6612_judge_FID_t3_TRUTH_GRADE_20260720.log; orch1_20260817/runner/Q_V1/logs/6612_judge_FID_t3_TRUTH_GRADE_20260720.status | 206, 210 |
| 6636 | orch1_20260817/runner/Q_V3/logs/6636_judge_FID_t1_pairs.status; orch1_20260817/runner/Q_V3/logs/6636_judge_FID_t1_pairs.log | 203, 204 |
| 6659 | orch1_20260817/runner/Q_BUILD/logs/6659_judge_FID_t3tp_t4.status; orch1_20260817/runner/Q_BUILD/logs/6659_judge_FID_t3tp_t4.log | 207, 208 |
| 6666 | orch1_20260817/runner/Q_HEAVY/logs/6666_judge_FID_t2_cards.status; orch1_20260817/runner/Q_HEAVY/logs/6666_judge_FID_t2_cards.log | 202 |

Heartbeat lines named: hb/FID.txt.

## 8. Interfaces: who reads TRUTH_GRADE, and how

| reader | what it reads | how | source |
|---|---|---|---|
| TRUTH_MINUTE (prod_TRUTH_MINUTE_v2.py) | the code of prod_TRUTH_GRADE_v1 (an import) | drive_l0b_TRUTH_MINUTE_day.py imports prod_TRUTH_GRADE_v1: NOT the edition in force (prod_TRUTH_GRADE_v2.py); which of its functions it calls is not checked here |  grep of drive_l0b_TRUTH_MINUTE_day.py |
| TRUTH_MINUTE (prod_TRUTH_MINUTE_v2.py) | the code of prod_TRUTH_GRADE_v1 (an import) | prod_TRUTH_MINUTE_v2.py imports prod_TRUTH_GRADE_v1: NOT the edition in force (prod_TRUTH_GRADE_v2.py); which of its functions it calls is not checked here |  grep of prod_TRUTH_MINUTE_v2.py |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming TRUTH_GRADE: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading TRUTH_GRADE's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). TRUTH_GRADE's driver: work_DB2/drivers_v3/drive_db2_ruled_v1.py 193b740d31eebcd5, arguments 'registers/RULED_FIRES_V2.tsv 38f741a3a12a2d28 main ${DATA_DRIVE}/judge_scratc', packs style script, MEM 13,800 MB (V23 row TRUTH_GRADE).
- The editions of TRUTH_GRADE in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_TRUTH_GRADE_v1.py | 8051b7eb374a6493 | 2026-10-05T03:33:42Z | older |
| code/prod_TRUTH_GRADE_v2.py | 6d16a69c9ba0fba3 | 2026-10-05T13:08:21Z | in force (V23) |

- The days, from each day folder's parts/TRUTH_GRADE.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | TRUTH_GRADE.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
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
| 20260720 | 20260720_r3 | prod_TRUTH_GRADE_v2.py | 8,740 | 21 | 23ea0827f4cff0af | b9cbc33db55fee87 | NO_T5 | 2026-10-05T14:37:47Z | yes |
| 20260721 | 20260721_r5 | prod_TRUTH_GRADE_v2.py | 7,600 | 23 | 6f67d7d80646da7a | d8a24254d4b62fc8 | NO_T5 | 2026-10-05T21:22:24Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_TRUTH_GRADE_v2.py | 16,188 | 31 | 87fc30c9a0da045f | 517f12decce37e6e | EQUAL | 2026-10-05T14:33:27Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. TRUTH_GRADE's baseline rows (what the push check will read)

The rows TRUTH_GRADE gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| TRUTH_GRADE architecture V1 | registers/ARCH_TRUTH_GRADE_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | TRUTH_GRADE's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing TRUTH_GRADE | the registers it names | - | - |
| TRUTH_GRADE card V2 | registers/CARD_TRUTH_GRADE_V2.md | 037c642510eadb75 | 2026-10-05T14:23:49Z | T2 (edges_check_v14 --card) | card part 5 | TRUTH_GRADE's definition, five parts | before reading or changing TRUTH_GRADE | - | - | - |
| TRUTH_GRADE settings V1 | registers/SETTINGS_TRUTH_GRADE_V1.tsv | ded2e72fd4ad1a40 | 2026-10-05T03:22:45Z | T1, T2 | card part 5 | the settings as data | read by the tests | - | - | - |
| TRUTH_GRADE edges V2 | registers/EDGES_TRUTH_GRADE_V2.tsv | 4f3f2fedba07afdc | 2026-10-05T13:47:54Z | T2 | card part 5 | the 42 edge cases as data | T1 and T2 | - | - | - |
| TRUTH_GRADE oracle_TRUTH_GRADE_v1.py | code/oracle_TRUTH_GRADE_v1.py | 3fb3254ad71fdfd5 | 2026-10-05T03:28:35Z | named in card part 5 | card part 5, lines 192 | oracle_TRUTH_GRADE_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test), T2: THE INDEPENDENT READING OF TRUTH_G | the tests of card part 5 | - | - | - |
| TRUTH_GRADE prod_TRUTH_GRADE_v1.py | code/prod_TRUTH_GRADE_v1.py | 8051b7eb374a6493 | 2026-10-05T03:33:42Z | - | - | prod_TRUTH_GRADE_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF TRUTH_GRADE, written fr | history; never for a new build | - | - | - |
| TRUTH_GRADE prod_TRUTH_GRADE_v2.py | code/prod_TRUTH_GRADE_v2.py | 6d16a69c9ba0fba3 | 2026-10-05T13:08:21Z | T1 to T5 (card part 5) | card part 5, lines 187 on | prod_TRUTH_GRADE_v2.py (FID, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_TRUTH_GRADE_v1.py 8051 | the edition in force (L0B_EDITIONS_V23) | - | - | l0b_fire_form_v1, prod_TRUTH_GRADE_v1, prod_stamper_v2 |
| TRUTH_GRADE prove_TRUTH_GRADE_v1.py | code/prove_TRUTH_GRADE_v1.py | de3bfd0ba08e3bc0 | 2026-10-05T03:33:42Z | - | - | prove_TRUTH_GRADE_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test) of TRUTH_GRADE, the form of prove_TRUTH_ | not named by the card in force or V23 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v3/drive_db2_ruled_v1.py 193b740d31eebcd5; work_FID/pair_fid_v4.py 4c3166c2f8672e38; work_FID/t3_fid_v4.py c2a7c0c58c341f06; work_FID/t4_fid_v1.py b32c2f67d5eafa11.
The shared pieces it runs on get their rows in the unit's SHARED table: code/l0b_fire_form_v1.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of TRUTH_GRADE (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 177 (2026-10-07T19:08:41Z, INSTALL): prod_TRUTH_GRADE_v3.py e081d72c3d4d1e6c; driver ${DATA_DRIVE}/judge_scratch/work_DB2/drivers_v3/drive_db2_ruled_v1.py 193b740d31eebcd5; card CARD_TRUTH_GRADE_V4.md bc371ca7f698355d; status IN.

### 11a. Every installed row of TRUTH_GRADE, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 43 | 2026-10-07T00:39:53Z | SEED | prod_TRUTH_GRADE_v3.py | e081d72c3d4d1e6c | drive_db2_ruled_v1.py | 193b740d31eebcd5 | CARD_TRUTH_GRADE_V3.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V7: TRUTH_PATH v1 of D inside; V8: its own run id; V10: RULED_FIRES_V2 (21 Jul 100) |
| 89 | 2026-10-07T12:19:51Z | INSTALL | prod_TRUTH_GRADE_v3.py | e081d72c3d4d1e6c | drive_db2_ruled_v1.py | 193b740d31eebcd5 | CARD_TRUTH_GRADE_V4.md | IN | INSTALL PASS TRUTH_GRADE prod_TRUTH_GRADE_v3.py e081d72c3d4d1e6c jobs 8621,8857,8874; card CARD_TRUTH_GRADE_V4.md bc371ca7f698355d | V7: TRUTH_PATH v1 of D inside; V8: its own run id; V10: RULED_FIRES_V2 (21 Jul 100) |
| 177 | 2026-10-07T19:08:41Z | INSTALL | prod_TRUTH_GRADE_v3.py | e081d72c3d4d1e6c | drive_db2_ruled_v1.py | 193b740d31eebcd5 | CARD_TRUTH_GRADE_V4.md | IN | INSTALL PASS TRUTH_GRADE prod_TRUTH_GRADE_v3.py e081d72c3d4d1e6c jobs 8621,8857,8874; card CARD_TRUTH_GRADE_V4.md bc371ca7f698355d | JUDGE 7 Oct 2026 (FOR ALL): argv register RULED_FIRES_V2 38f741a3a12a2d28 -> RULED_FIRES_V3 58c2bde8d2e8fd5d (every day 22 Jul to 19 Sep ruled, job 9425); nothing else changed (row 89) |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_TRUTH_GRADE_v1.py | 8051b7eb374a6493 | never | prod_TRUTH_GRADE_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF TRUTH_GRADE, written from its card |
| prod_TRUTH_GRADE_v2.py | 6d16a69c9ba0fba3 | never | prod_TRUTH_GRADE_v2.py (FID, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_TRUTH_GRADE_v1.py 8051b7eb374a6493, |
| prod_TRUTH_GRADE_v3.py | e081d72c3d4d1e6c | 43, 89, 177 | prod_TRUTH_GRADE_v3.py (HCK2 for the JUDGE, 6 Oct 2026, board gH; PAPER F258). EDITION 3, IMPORT ONLY (FOR ALL 21:41:50Z, |

A new edition of TRUTH_GRADE adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
