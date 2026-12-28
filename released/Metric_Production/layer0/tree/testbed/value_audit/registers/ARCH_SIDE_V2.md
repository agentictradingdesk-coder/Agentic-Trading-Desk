# SIDE: the architecture document (edition 2)

Edition 2 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_SIDE_V1.md 6987bce83cac024f with ONLY section 11 added (every edition of SIDE, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258, board ad (ARC_TONIGHT: one architecture document per producer, each naming its edition sha16). The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (section 13 ruled 6 Oct 10:1xZ).

**As implemented on 6 Oct 2026.** How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source. A gap is written as a gap. This edition was written while the rebuild of 20 and 21 Jul was being prepared: sections 0 to 4 and 9 to 10 are measured from the files; the per-name purpose columns of the 58 earlier documents are not written here (a gap: the next edition).

## 0. In force for the rebuild of 20 and 21 Jul (E1R's draft row: work_E1R/E1_ROWS_V9.tsv 8af61fcff0421b7d, member SIDE, state READY)

| piece | file | sha16 |
|---|---|---|
| card (edition 5, 161 lines) | registers/CARD_SIDE_V5.md | 54e750f25df2cfd3 |
| settings (4 rows) | registers/SETTINGS_SIDE_V2.tsv | f53016045a4f2dff |
| edge cases (23 rows) | registers/EDGES_SIDE_V4.tsv | 1b5119e3b630ea2c |
| producer | code/prod_SIDE_v2.py | dcd25efb722cab55 |
| day driver | work_NAU/side/drive_day_SIDE_v2b.py | f00f264f6763ec47 |

Kind above, needs -, MEM 190 MB, cores 1.0 (the row). Its pass: hb/NAU.txt 19:06:22Z 'NAU SIDE V2 DONE' (T1 23 of 23 job 8530, breaks 12 of 12, T2 job 8556, T3 ALL EQUAL jobs 8531 to 8533, T4, T5; driver on the 37-coin root job 8553).

## 1. The card, part by part

| part | card lines |
|---|---|
| 1. Purpose and meaning | 7 to 52 |
| 2. Inputs and outputs | 53 to 77 |
| 3. Where the information comes from, and how it is processed | 78 to 101 |
| 4. Edge cases | 102 to 135 |
| 5. Test cases | 136 to 155 |
| 6. For the owner and the JUDGE | 156 to 161 |

## 2. The metrics: 4 settings (registers/SETTINGS_SIDE_V2.tsv), each with the first card line that names it and the count of card lines naming it

| setting | first card line | card lines naming it |
|---|---|---|
| S01 | 3 | 40 |
| S02 | 3 | 28 |
| S03 | 3 | 32 |
| S04 | 3 | 35 |

## 3. Inputs (measured from the code, AST of code/prod_SIDE_v2.py)

Producers it loads: prod_reader_fire_list_v1, prod_stamper_v2. Its card part 2 holds the definition of its inputs and outputs (section 1).

## 4. Interfaces: who names SIDE (the newest card of each producer, a word match, read only)

FIRE, L1, NEWLOW, OUTCOME, QC, WORDS, Y1

## 5. How it is computed, 6. edge cases, 7. tests

The card parts 3, 4 and 5 (section 1 gives their lines); the edge cases register in section 0; the pass of the row in section 0.

## 9. Build and days (the finals, read only)

| day | final folder | SIDE.tsv.gz |
|---|---|---|
| 20260720 | 20260720_r4 | not in the final |
| 20260721 | 20260721_r6 | not in the final |

## 10. Baseline rows (the files above, for the push check)

| file | sha16 |
|---|---|
| code/prod_SIDE_v2.py | dcd25efb722cab55 |
| registers/CARD_SIDE_V5.md | 54e750f25df2cfd3 |
| registers/SETTINGS_SIDE_V2.tsv | f53016045a4f2dff |
| registers/EDGES_SIDE_V4.tsv | 1b5119e3b630ea2c |

## 11. Every edition of SIDE (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 78 (2026-10-07T00:39:53Z, SEED): prod_SIDE_v2.py dcd25efb722cab55; driver ${DATA_DRIVE}/judge_scratch/work_NAU/side/drive_day_SIDE_v2b.py f00f264f6763ec47; card CARD_SIDE_V5.md 54e750f25df2cfd3; status IN.

### 11a. Every installed row of SIDE, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 78 | 2026-10-07T00:39:53Z | SEED | prod_SIDE_v2.py | dcd25efb722cab55 | drive_day_SIDE_v2b.py | f00f264f6763ec47 | CARD_SIDE_V5.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | NEW (board 4e; the JUDGE 17:23Z: one source per meaning): SIDE edition 2, registers/CARD_SIDE_V5.md 54e750f25df2cfd3: S01 side and S02 up (edition 1's, unchanged), S03 kind, S04 twins, 4 settings x 3 lists (the engine's fires, '.replay_off', '.all_modes_off'), every row keyed by fid=<fid>; T1 23 of  ... |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_SIDE_v1.py | 04e9bd99e7136bde | never | prod_SIDE_v1.py (the JUDGE lane WI, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF SIDE, written from registers/CARD_SIDE_V3.md |
| prod_SIDE_v2.py | dcd25efb722cab55 | 78 | prod_SIDE_v2.py (NAU, the JUDGE lane, 6 Oct 2026). PAPER F258. EDITION 2 = prod_SIDE_v1.py (04e9bd99e7136bde: every rule line of S01 and |

A new edition of SIDE adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
