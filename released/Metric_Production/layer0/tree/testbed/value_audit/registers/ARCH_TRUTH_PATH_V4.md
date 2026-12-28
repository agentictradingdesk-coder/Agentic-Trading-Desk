# TRUTH_PATH TRUTH_PATH: the architecture document (edition 4)

Edition 4 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_TRUTH_PATH_V3.md 2037021e6b741e4c with ONLY section 11 added (every edition of TRUTH_PATH, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.


**Edition 3 of this document (ARC, 7 Oct 2026, board spA).** It names the edition 5 of the producer in section 0: code/prod_TRUTH_PATH_v5.py 6fce73b298e7facf (the Book lean, memory only; card registers/CARD_TRUTH_PATH_V10.md 898f87d4d30f6c13). Edition 2 of this document (registers/ARCH_TRUTH_PATH_V2.md 8daf468d630b213e) named code/prod_TRUTH_PATH_v4.py 9544f3f6109adf50, which edition 5 imports whole. Everything after this paragraph is edition 2's text unchanged; its card line numbers are those of CARD_TRUTH_PATH_V6.md (edition 10 of the card puts its paragraph before edition 8's text, which begins with V6's).

## 0. In force from this install (the speed edition 5)

| piece | file | sha16 |
|---|---|---|
| card (edition 10) | registers/CARD_TRUTH_PATH_V10.md | 898f87d4d30f6c13 |
| producer | code/prod_TRUTH_PATH_v5.py | 6fce73b298e7facf |
| its core (imported) | code/prod_TRUTH_PATH_v4.py | 9544f3f6109adf50 |
| day driver | work_ARC/speed/tp5/drive_l0b_TRUTH_PATH_v9.py (through work_DB2/drivers_v3/drive_db2_ruled_v1.py 193b740d31eebcd5) | 9ffbadd286bf6d86 |
| prover of edition 5 | work_ARC/speed/tp5/code2/prove_TRUTH_PATH_v6.py | cf02030fc60c41ca |

Its pass: job 8994 (T1, T2, BREAKS, T4, T5 whole text on 20 and 21 Jul r7) and job 9025 (the keep under edition 5 and its readers TRUTH_GRADE and TRUTH_NET). Edition 2 of this document follows.

**Edition 2 of this document (ARC, 6 Oct 2026, FOR ARC 21:52:59Z, E1R (N) 21:49:49Z).** It names the edition of the rebuild of 20 and 21 Jul in section 0: code/prod_TRUTH_PATH_v4.py 9544f3f6109adf50 (edition 1 of this document, registers/ARCH_TRUTH_PATH_V1.md 2909c6f7c9574ab9, named prod_TRUTH_PATH_v2.py f079b2198f9a1d24). Sections 1 to 10 below are edition 1's text unchanged: their card line numbers point to the card edition 1 named, not to registers/CARD_TRUTH_PATH_V6.md; re-pointing them to this card is the next edition of this document (a gap, written). As implemented on 6 Oct 2026.

## 0. In force for the rebuild of 20 and 21 Jul (E1R's draft row: work_E1R/E1_ROWS_V9.tsv 8af61fcff0421b7d, member TRUTH_PATH, state READY)

| piece | file | sha16 |
|---|---|---|
| card (edition 6, 283 lines) | registers/CARD_TRUTH_PATH_V6.md | 3a792fb520e40fea |
| settings | none (the row names none) | - |
| edge cases | registers/EDGES_TRUTH_PATH_V4.tsv | 3fb189ebd48f913d |
| producer | code/prod_TRUTH_PATH_v4.py | 9544f3f6109adf50 |
| the list of its names (11) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 10208 to 10218 | f0d591017d6df718 |
| day driver | work_DB2/drivers_v3/drive_db2_ruled_v1.py | 193b740d31eebcd5 |

Kind above, needs -, MEM 24400 MB, cores 2.1 (the row: kind, needs, mem_mb, cores). Its pass: hb/TP3.txt 14:55:56Z 'TP3 TESTS PASS: TRUTH_PATH edition 4' (jobs 8376, 8377) and 15:15:21Z T2 PASS on card V6 (job 8383).

## 1. What it is (card part 1, lines 10 to 49)

| question | card lines |
|---|---|
| What it is | 12 to 13 |
| What it is used for | 14 to 15 |
| How to read it | 16 to 23 |
| Who reads it today, and by what rule | 24 to 32 |
| The five decisions | 33 to 34 |
| The settings | 35 to 47 |
| The scale and the limits | 48 to 49 |

## 2. The metrics: 11 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 89 to 123). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_TRUTH_PATH_V2.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/TRUTH_PATH.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 10208 | 39 | 14, 31 | 65, 75, 77, 82, 103, 107, 108, 110, 111 | E1 E2 E3 E4 E5 E9 E10 E13 E18 E19 E20 E21 E24 E25 E32 E35 E37 (17) | at a fire / at a fire | NO | none (the base of the paths) | yes |
| S01.quotes_off | 10209 | 39 | 14, 31 | 65, 75, 77, 82, 103, 107, 108, 110, 111 | E3 E32 (2) | at a fire / at a fire | NO | - | yes |
| S02 | 10210 | 40 | 14, 29, 33 | 66, 75, 82, 110, 111 | E1 E2 E3 E8 E9 E10 E11 E12 E13 E16 E17 E18 E19 E23 E24 E25 E30 E31 E33 E35 E36 E37 (22) | at a fire / at a fire | NO | none (read by TRUTH_NET, W 60) | yes |
| S02.quotes_off | 10211 | 40 | 14, 29, 33 | 66, 75, 82, 110, 111 | none (0) | at a fire / at a fire | NO | - | yes |
| S03 | 10212 | 41 | 14, 28, 29, 33 | 66, 75, 82, 110, 111 | E1 E2 E3 E4 E5 E6 E7 E8 E9 E10 E11 E12 E13 E14 E15 E16 E20 E22 E24 E25 E26 E27 E28 E29 E30 E36 (26) | at a fire / at a fire | NO | none (read by TRUTH_GRADE and TRUTH_NET, W 240) | yes |
| S03.quotes_off | 10213 | 41 | 14, 28, 29, 33 | 66, 75, 82, 110, 111 | E3 (1) | at a fire / at a fire | NO | - | yes |
| S04 | 10214 | 42 | 14, 29, 33 | 66, 75, 82, 110, 111 | E1 E2 E3 E9 E16 E24 E25 E30 E31 (9) | at a fire / at a fire | NO | none (read by TRUTH_NET, W 60) | yes |
| S04.quotes_off | 10215 | 42 | 14, 29, 33 | 66, 75, 82, 110, 111 | none (0) | at a fire / at a fire | NO | - | yes |
| S05 | 10216 | 43 | 14, 28, 29, 33 | 66, 75, 82, 110, 111 | E1 E2 E3 E9 E15 E16 E24 E25 E26 E27 E28 E29 E30 (13) | at a fire / at a fire | NO | none (read by TRUTH_GRADE and TRUTH_NET, W 240) | yes |
| S05.quotes_off | 10217 | 43 | 14, 28, 29, 33 | 66, 75, 82, 110, 111 | none (0) | at a fire / at a fire | NO | - | yes |
| S06 | 10218 | 44 | 14, 30 | 67, 75, 109, 110 | E1 E2 E3 E23 E24 E33 E34 E35 (8) | at a fire / at a fire | NO | filled | yes |

Notes, each with its source:
- 11 of the 11 register names are built on 21 Jul.
- Fifths NO (register column fifths): 11 names: S01, S01.quotes_off, S02, S02.quotes_off, S03, S03.quotes_off, S04, S04.quotes_off, S05, S05.quotes_off, S06.
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 50 to 88)

- Part 2's headings: **Inputs** line 52; **Outputs** line 64.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_TRUTH_PATH_v2.py): prod_TRUTH_PATH_v1 (NOT the edition in force: prod_TRUTH_PATH_v2.py); prod_stamper_v2.
- Its driver work_DB2/drivers_v3/drive_db2_ruled_v1.py (sha16 on disk 193b740d31eebcd5) names: no producer code.
- Code of code/ it imports: l0b_fire_form_v1.py ddabd763d8519738, prod_TRUTH_PATH_v1.py c470cd10d20d1e55, prod_stamper_v2.py 3dbca3dc161f813a.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/TRUTH_PATH.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 6881 | - |
| driver | drive_db2_ruled_v1.py | 193b740d31eebcd5 |
| driver | day_build_v25.py | be9535529946ec83 |
| edition | prod_TRUTH_PATH_v2.py | f079b2198f9a1d24 |
| settings | - | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 50 to 88)

- Part 2's output lines: **Outputs** line 64.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): TRUTH_PATH.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/TRUTH_PATH.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/TRUTH_PATH.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/TRUTH_PATH.manifest.tsv of each day folder: 305,729 rows, 11 names, 21 coins on 20260720; 242,850 rows, 11 names, 23 coins on 20260721; 664,329 rows, 11 names, 31 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming TRUTH_PATH: 184, 219, 271, 291, 295, 296, 308, 320, 321, 405, 408, 415, 430, 432, 457, 473, 490, 614, 615, 616, 617, 618, 619, 620, 621.

## 5. How it is computed (card part 3, lines 89 to 123)

- Part 3's headings: **Source.** line 91; **Processing.** line 96; **Choices no record decides** line 114.
- In the code: 4 lines marked '# M:' (4 different names) in code/prod_TRUTH_PATH_v2.py (grep).
- Lines of the card holding the word OPEN: 3, 30, 97, 98, 102, 109, 110, 114, 115, 116, 117, 118, 119, 120.

## 6. Edge cases (card part 4, lines 124 to 180; registers/EDGES_TRUTH_PATH_V2.tsv ad82dc03749cd2c0)

- 37 cases in EDGES_TRUTH_PATH_V2.tsv: 0 shared input cases (N ids) and 37 own cases (E ids).
- Part 4's headings: **TRUTH_PATH's own cases:** line 156.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 181 to 215)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 185 | "each case planted as files (code/plant_TR_v1.py: the book_ticker and quotes files, the fire list's files, the roster), the fires made by fire_rows(), run through day() (a path read out as the case say" |
| T2 Two readings | 186 | "each case through the independent reading (code/oracle_TRUTH_PATH_v1.py), before building: edges_check_v14.py --card / it equals the hand answer" |
| T3 Real day | 187 | "20260917: every fire of the positions list (109) and of the engine list (its CUSUM rows), fade and ride: S01, every minute of S02 to S05, their highest and lowest and when, S06, the quotes beside, aga" |
| T4 Stamps and empties | 188 | "every value of T3 through stamp_rows; a built day: every row, its path points (STEP M<k>, H<j>, L<j>) set apart before the stamper / the 8 stamps filled; empty never 0; known_at never after as_of; a b" |
| T5 Same bytes | 189 | "the day built twice / the same hash" |
| T6 Levels | 190 | "from T3 / the scale written into part 1" |
| T2 | 196 | "edges_check_v14 --producer TRUTH_PATH --tag TRUTH_PATH --card ../registers/CARD_TRUTH_PATH_V2.md --selftest, job 6666 / in hb/FID.txt and the package return" |
| T1 | 197 | "work_FID/pair_fid_v4.py (4c3166c2f8672e38), job 6636: case E37 through prod_TRUTH_PATH_v2 (P1 one fid per row, the planted fire's; P2 the two fires' rows equal but the fid; P3 the flags = join(the pro" |
| T3 20260917 | 199 | "job 6623 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 664329 rows equal but the flag," |
| T3 20260720 | 200 | "job 6624 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 305729 rows equal but the flag," |
| T4 20260917 | 201 | "job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files / 759 rows stamped, 0 refused, 0 without a fid, 663570 hindsight path points a" |
| T4 20260720 | 202 | "job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files / 345 rows stamped, 0 refused, 0 without a fid, 305384 hindsight path points a" |
| T5 20260917 | 203 | "day() hash in job 6623, against the recorded T5 / 4f6094264f374dc1 EQUAL (recorded 4f6094264f374dc1); the written text 41fcba31faecd9ba (the rebuild must give the same text)" |
| T5 20260720 | 204 | "day() hash in job 6624, against the recorded T5 / b3a0e087d71daeed NO_T5 (recorded None); the written text 6a031923e89813db (the rebuild must give the same text)" |
| T1, T2, breaks, T3, T5, scale | 211 | "not run again: edition 3 changes no code, value, setting, case or answer / edition 2's results above stand" |
| T4 note: the path points apart | 212 | "the stamper (code/prod_stamper_v2.py 3dbca3dc161f813a, lines 56 and 57) refuses a known_at after as_of, so T4 of a built day sets every path point (STEP M<k>, H<j>, L<j>) apart before it, as FID's T4 " |
| T4 note: the 20 Jul points read | 213 | "TP3's reading of the built file (work_TP3/STEP1_TP3_V1.md 521a503a6970bd1c, line 53; volat_l0b/20260720/TRUTH_PATH.tsv.gz 11edff4bf95d47d8) / 304,464 points known after their as_of, each with known_at" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 186 |
| code/oracle_TRUTH_PATH_v1.py | 08ffade3c1f0870f | 186 |
| code/pair_fid_v4.py | NOT IN code/ | 197 |
| code/plant_TR_v1.py | 32f299222bc49051 | 185 |
| code/prod_stamper_v2.py | 3dbca3dc161f813a | 212 |
| code/t3_fid_v4.py | NOT IN code/ | 199, 200 |
| code/t4_fid_v1.py | NOT IN code/ | 201, 202, 212 |
| work_FID/pair_fid_v4.py | 4c3166c2f8672e38 | 197 |
| work_FID/t3_fid_v4.py | c2a7c0c58c341f06 | 199, 200 |
| work_FID/t4_fid_v1.py | b32c2f67d5eafa11 | 201, 202, 212 |
| work_TP3/STEP1_TP3_V1.md | NOT FOUND under ${DATA_DRIVE}/judge_scratch | 213 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 6623 | orch1_20260817/runner/Q_FAST/logs/6623_judge_FID_t3_TRUTH_PATH_20260917.log; orch1_20260817/runner/Q_FAST/logs/6623_judge_FID_t3_TRUTH_PATH_20260917.status | 199, 203 |
| 6624 | orch1_20260817/runner/Q_HEAVY/logs/6624_judge_FID_t3_TRUTH_PATH_20260720.status; orch1_20260817/runner/Q_HEAVY/logs/6624_judge_FID_t3_TRUTH_PATH_20260720.log | 200, 204 |
| 6636 | orch1_20260817/runner/Q_V3/logs/6636_judge_FID_t1_pairs.status; orch1_20260817/runner/Q_V3/logs/6636_judge_FID_t1_pairs.log | 197, 198 |
| 6659 | orch1_20260817/runner/Q_BUILD/logs/6659_judge_FID_t3tp_t4.status; orch1_20260817/runner/Q_BUILD/logs/6659_judge_FID_t3tp_t4.log | 199, 200, 201, 202, 212 |
| 6666 | orch1_20260817/runner/Q_HEAVY/logs/6666_judge_FID_t2_cards.status; orch1_20260817/runner/Q_HEAVY/logs/6666_judge_FID_t2_cards.log | 196 |

Heartbeat lines named: hb/FID.txt.

## 8. Interfaces: who reads TRUTH_PATH, and how

| reader | what it reads | how | source |
|---|---|---|---|
| TRUTH_MINUTE (prod_TRUTH_MINUTE_v2.py) | the code of prod_TRUTH_PATH_v1 (an import) | drive_l0b_TRUTH_MINUTE_day.py imports prod_TRUTH_PATH_v1: NOT the edition in force (prod_TRUTH_PATH_v2.py); which of its functions it calls is not checked here |  grep of drive_l0b_TRUTH_MINUTE_day.py |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- Name only, no import line (a docstring, a comment or a string; nothing read through it): the edition or driver of WORDS names prod_TRUTH_PATH_v1.
- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming TRUTH_PATH: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading TRUTH_PATH's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). TRUTH_PATH's driver: work_DB2/drivers_v3/drive_db2_ruled_v1.py 193b740d31eebcd5, arguments 'registers/RULED_FIRES_V2.tsv 38f741a3a12a2d28 main ${DATA_DRIVE}/judge_scratc', packs style script, MEM 14,400 MB (V23 row TRUTH_PATH).
- The editions of TRUTH_PATH in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_TRUTH_PATH_v1.py | c470cd10d20d1e55 | 2026-10-05T03:07:14Z | older |
| code/prod_TRUTH_PATH_v2.py | f079b2198f9a1d24 | 2026-10-05T13:26:53Z | in force (V23) |

- The days, from each day folder's parts/TRUTH_PATH.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | TRUTH_PATH.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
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
| 20260720 | 20260720_r3 | prod_TRUTH_PATH_v2.py | 305,729 | 21 | 11edff4bf95d47d8 | b3a0e087d71daeed | NO_T5 | 2026-10-05T14:40:18Z | yes |
| 20260721 | 20260721_r5 | prod_TRUTH_PATH_v2.py | 242,850 | 23 | 219bcd3c9bf210a9 | 04f67715a7632e11 | NO_T5 | 2026-10-05T21:17:55Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_TRUTH_PATH_v2.py | 664,329 | 31 | 7cf582f59580d778 | 4f6094264f374dc1 | EQUAL | 2026-10-05T14:34:59Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. TRUTH_PATH's baseline rows (what the push check will read)

The rows TRUTH_PATH gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| TRUTH_PATH architecture V1 | registers/ARCH_TRUTH_PATH_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | TRUTH_PATH's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing TRUTH_PATH | the registers it names | - | - |
| TRUTH_PATH card V3 | registers/CARD_TRUTH_PATH_V3.md | 07fd3b2cfc3c5614 | 2026-10-05T21:26:29Z | T2 (edges_check_v14 --card) | card part 5 | TRUTH_PATH's definition, five parts | before reading or changing TRUTH_PATH | - | - | - |
| TRUTH_PATH settings V1 | registers/SETTINGS_TRUTH_PATH_V1.tsv | 689bf3376747aeae | 2026-10-05T02:38:04Z | T1, T2 | card part 5 | the settings as data | read by the tests | - | - | - |
| TRUTH_PATH edges V2 | registers/EDGES_TRUTH_PATH_V2.tsv | ad82dc03749cd2c0 | 2026-10-05T13:47:54Z | T2 | card part 5 | the 37 edge cases as data | T1 and T2 | - | - | - |
| TRUTH_PATH oracle_TRUTH_PATH_v1.py | code/oracle_TRUTH_PATH_v1.py | 08ffade3c1f0870f | 2026-10-05T02:38:04Z | named in card part 5 | card part 5, lines 186 | oracle_TRUTH_PATH_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test), T2: THE INDEPENDENT READING OF TRUTH_PA | the tests of card part 5 | - | - | - |
| TRUTH_PATH oracle_TRUTH_PATH_v2.py | code/oracle_TRUTH_PATH_v2.py | 8dcd2d196d04e8ec | 2026-10-05T03:27:42Z | - | - | oracle_TRUTH_PATH_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. Edition 2 = edition 1 (08ffade3c1f0870f) whose cache o | not named by the card in force or V23 | - | - | - |
| TRUTH_PATH prod_TRUTH_PATH_v1.py | code/prod_TRUTH_PATH_v1.py | c470cd10d20d1e55 | 2026-10-05T03:07:14Z | - | - | prod_TRUTH_PATH_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF TRUTH_PATH, written from | history; never for a new build | - | - | - |
| TRUTH_PATH prod_TRUTH_PATH_v2.py | code/prod_TRUTH_PATH_v2.py | f079b2198f9a1d24 | 2026-10-05T13:26:53Z | T1 to T5 (card part 5) | card part 5, lines 181 on | prod_TRUTH_PATH_v2.py (FID, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_TRUTH_PATH_v1.py c470cd | the edition in force (L0B_EDITIONS_V23) | - | - | l0b_fire_form_v1, prod_TRUTH_PATH_v1, prod_stamper_v2 |
| TRUTH_PATH prove_TRUTH_PATH_v1.py | code/prove_TRUTH_PATH_v1.py | 8eb9f4419d3ebe1c | 2026-10-05T03:07:14Z | - | - | prove_TRUTH_PATH_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test) of TRUTH_PATH, the form of prove_A1_v2.py | not named by the card in force or V23 | - | - | - |
| TRUTH_PATH prove_TRUTH_PATH_v2.py | code/prove_TRUTH_PATH_v2.py | 31132d24770a1ba4 | 2026-10-05T03:14:28Z | - | - | prove_TRUTH_PATH_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. Edition 2 = edition 1 (8eb9f4419d3ebe1c) whose T3 left  | not named by the card in force or V23 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v3/drive_db2_ruled_v1.py 193b740d31eebcd5; work_FID/pair_fid_v4.py 4c3166c2f8672e38; work_FID/t3_fid_v4.py c2a7c0c58c341f06; work_FID/t4_fid_v1.py b32c2f67d5eafa11.
The shared pieces it runs on get their rows in the unit's SHARED table: code/l0b_fire_form_v1.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of TRUTH_PATH (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 179 (2026-10-07T19:08:41Z, INSTALL): prod_TRUTH_PATH_v5.py 6fce73b298e7facf; driver ${DATA_DRIVE}/judge_scratch/work_DB2/drivers_v3/drive_db2_ruled_v1.py 193b740d31eebcd5; card CARD_TRUTH_PATH_V10.md 898f87d4d30f6c13; status IN.

### 11a. Every installed row of TRUTH_PATH, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 42 | 2026-10-07T00:39:53Z | SEED | prod_TRUTH_PATH_v4.py | 9544f3f6109adf50 | drive_db2_ruled_v1.py | 193b740d31eebcd5 | CARD_TRUTH_PATH_V6.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V7: the fire producers stop on a day with no RULED count; V8: its own run id; V10: RULED_FIRES_V2 (21 Jul 100); TP3 6 Oct 2026: edition 4, the one clock (CARD_TRUTH_PATH_V6 rule 14: every row at the first 5 s mark at or after it is known, AT on every row), tests PASS jobs 8376 and 8377 |
| 87 | 2026-10-07T11:09:06Z | INSTALL | prod_TRUTH_PATH_v4.py | 9544f3f6109adf50 | drive_db2_ruled_v1.py | 193b740d31eebcd5 | CARD_TRUTH_PATH_V7.md | IN | INSTALL PASS TRUTH_PATH prod_TRUTH_PATH_v4.py 9544f3f6109adf50 jobs 8376,8377,8843; card CARD_TRUTH_PATH_V7.md 3bed30a644d0c48d | V7: the fire producers stop on a day with no RULED count; V8: its own run id; V10: RULED_FIRES_V2 (21 Jul 100); TP3 6 Oct 2026: edition 4, the one clock (CARD_TRUTH_PATH_V6 rule 14: every row at the first 5 s mark at or after it is known, AT on every row), tests PASS jobs 8376 and 8377; ARC 7 Oct: C ... |
| 88 | 2026-10-07T12:19:51Z | INSTALL | prod_TRUTH_PATH_v4.py | 9544f3f6109adf50 | drive_db2_ruled_v1.py | 193b740d31eebcd5 | CARD_TRUTH_PATH_V8.md | IN | INSTALL PASS TRUTH_PATH prod_TRUTH_PATH_v4.py 9544f3f6109adf50 jobs 8376,8377,8843,8857; card CARD_TRUTH_PATH_V8.md b61e9282422d9d59 | V7: the fire producers stop on a day with no RULED count; V8: its own run id; V10: RULED_FIRES_V2 (21 Jul 100); TP3 6 Oct 2026: edition 4, the one clock (CARD_TRUTH_PATH_V6 rule 14: every row at the first 5 s mark at or after it is known, AT on every row), tests PASS jobs 8376 and 8377; ARC 7 Oct: C ... |
| 107 | 2026-10-07T13:18:15Z | INSTALL | prod_TRUTH_PATH_v5.py | 6fce73b298e7facf | drive_db2_ruled_v1.py | 193b740d31eebcd5 | CARD_TRUTH_PATH_V10.md | IN | INSTALL PASS TRUTH_PATH prod_TRUTH_PATH_v5.py 6fce73b298e7facf jobs 8377,8994,9025; card CARD_TRUTH_PATH_V10.md 898f87d4d30f6c13 | V7: the fire producers stop on a day with no RULED count; V8: its own run id; V10: RULED_FIRES_V2 (21 Jul 100); TP3 6 Oct 2026: edition 4, the one clock (CARD_TRUTH_PATH_V6 rule 14: every row at the first 5 s mark at or after it is known, AT on every row), tests PASS jobs 8376 and 8377; ARC 7 Oct: C ... |
| 161 | 2026-10-07T16:26:53Z | INSTALL | prod_TRUTH_PATH_v5.py | 6fce73b298e7facf | drive_db2_ruled_v1.py | 193b740d31eebcd5 | CARD_TRUTH_PATH_V10.md | IN | INSTALL PASS TRUTH_PATH prod_TRUTH_PATH_v5.py 6fce73b298e7facf jobs 8377,8994,9025; card CARD_TRUTH_PATH_V10.md 898f87d4d30f6c13 | V7: the fire producers stop on a day with no RULED count; V8: its own run id; V10: RULED_FIRES_V2 (21 Jul 100); TP3 6 Oct 2026: edition 4, the one clock (CARD_TRUTH_PATH_V6 rule 14: every row at the first 5 s mark at or after it is known, AT on every row), tests PASS jobs 8376 and 8377; ARC 7 Oct: C ... |
| 179 | 2026-10-07T19:08:41Z | INSTALL | prod_TRUTH_PATH_v5.py | 6fce73b298e7facf | drive_db2_ruled_v1.py | 193b740d31eebcd5 | CARD_TRUTH_PATH_V10.md | IN | INSTALL PASS TRUTH_PATH prod_TRUTH_PATH_v5.py 6fce73b298e7facf jobs 8377,8994,9025; card CARD_TRUTH_PATH_V10.md 898f87d4d30f6c13 | JUDGE 7 Oct 2026 (FOR ALL): argv register RULED_FIRES_V2 38f741a3a12a2d28 -> RULED_FIRES_V3 58c2bde8d2e8fd5d (every day 22 Jul to 19 Sep ruled, job 9425); nothing else changed (row 161) |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_TRUTH_PATH_v1.py | c470cd10d20d1e55 | never | prod_TRUTH_PATH_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF TRUTH_PATH, written from its card |
| prod_TRUTH_PATH_v2.py | f079b2198f9a1d24 | never | prod_TRUTH_PATH_v2.py (FID, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_TRUTH_PATH_v1.py c470cd10d20d1e55, |
| prod_TRUTH_PATH_v3.py | 938818ccf644cf8e | never | prod_TRUTH_PATH_v3.py (TP3, the JUDGE lane, 6 Oct 2026). PAPER F258. EDITION 3 = edition 2 (prod_TRUTH_PATH_v2.py f079b2198f9a1d24, |
| prod_TRUTH_PATH_v4.py | 9544f3f6109adf50 | 42, 87, 88 | prod_TRUTH_PATH_v4.py (TP3, the JUDGE lane, 6 Oct 2026). PAPER F258. EDITION 4 = edition 3 (prod_TRUTH_PATH_v3.py 938818ccf644cf8e, |
| prod_TRUTH_PATH_v5.py | 6fce73b298e7facf | 107, 161, 179 | prod_TRUTH_PATH_v5.py (ARC for the JUDGE, 7 Oct 2026, board spA, PLAN_v98 goal 11). PAPER F258. EDITION 5 = edition 4 |

A new edition of TRUTH_PATH adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
