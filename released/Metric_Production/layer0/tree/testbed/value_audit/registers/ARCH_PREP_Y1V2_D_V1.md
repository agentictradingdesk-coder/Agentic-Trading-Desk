# PREP_Y1V2_D: the architecture document (edition 1: section 0 and every edition)

Edition 1 (the JUDGE, 7 Oct 2026, PAPER F258; the owner 21:03 and 21:05 Berlin). PREP_Y1V2_D had no architecture document. This one holds its section 0 (the edition in force, as the installer's arch_check reads it) and its section 11 (every edition). Sections 1 to 10 are not written yet: its owner lane writes them in its next edition. Until then its architecture is written in its card (registers/CARD_PREP_Y1V2_V1.md 52a52495dae74791) and in the document of Y1, whose code it runs (registers/ARCH_Y1_V3.md).

## 0. In force (registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c, row 118)

- edition: prod_Y1_v5.py 064a00f34a9677cb
- driver: ${DATA_DRIVE}/judge_scratch/work_A1E/speed/y/rows_Y1_v3.py c5a712ef9fef45b5
- card: CARD_PREP_Y1V2_V1.md 52a52495dae74791
- status: IN; kind: prep; packs style: script
- argv: {D} {PKL}/rows_Y1v2_{D} {PK} {CACHE}/y1v2

## 1 to 10. Not written yet (see section 0 for where the architecture is written today).

## 11. Every edition of PREP_Y1V2_D (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 118 (2026-10-07T13:20:22Z, INSTALL): prod_Y1_v5.py 064a00f34a9677cb; driver ${DATA_DRIVE}/judge_scratch/work_A1E/speed/y/rows_Y1_v3.py c5a712ef9fef45b5; card CARD_PREP_Y1V2_V1.md 52a52495dae74791; status IN.

### 11a. Every installed row of PREP_Y1V2_D, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 58 | 2026-10-07T00:39:53Z | SEED | prod_Y1_v4.py | cefddf0d25996312 | rows_Y1_v2.py | a786c04b3763c730 | - | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V8: P2B's rows_Y1v2_v1.py in place: Y1 edition 2 rows and fires of D |
| 118 | 2026-10-07T13:20:22Z | INSTALL | prod_Y1_v5.py | 064a00f34a9677cb | rows_Y1_v3.py | c5a712ef9fef45b5 | CARD_PREP_Y1V2_V1.md | IN | INSTALL PASS PREP_Y1V2_D prod_Y1_v5.py 064a00f34a9677cb jobs 9006,8912,8937; card CARD_PREP_Y1V2_V1.md 52a52495dae74791 | A1E SPEED: the one Y1 day() per build (Y1, Y2 and PREP_Y1V2_DM1 now read pickles); job 8912 21 Jul: 53.2 s, cpu 25.9, peak 12,518 MB; pickles 8b44d2770a101bf3 and 1dd8db8304983707 = 21 Jul r7's |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_Y1_v1.py | cf844f7219c636f5 | never | prod_Y1_v1.py (the JUDGE lane F, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF Y1 fire_outcome, written from its card |
| prod_Y1_v2.py | 3f786fafa094e138 | never | prod_Y1_v2.py (the JUDGE lane FL, 5 Oct 2026). PAPER F258. EDITION 2 = prod_Y1_v1.py (the JUDGE lane F) on the owner's fire-list ruling (5 Oct |
| prod_Y1_v3.py | e2fe1e85adf05f39 | never | prod_Y1_v3.py (P2A, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = prod_Y1_v2.py (3f786fafa094e138) on the owner's ruling 5 of 5 Oct 2026 08:50Z (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100; DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52), |
| prod_Y1_v4.py | cefddf0d25996312 | 58 | prod_Y1_v4.py (WIN, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 4 = prod_Y1_v3.py (e2fe1e85adf05f39) on THE FIRE ID FORM, from |
| prod_Y1_v5.py | 064a00f34a9677cb | 118 | prod_Y1_v5.py (A1E for the JUDGE, 7 Oct 2026, PAPER F258; SPEED spE, FOR A1E 11:41:44Z: PREP_Y1V2_D peaks 9.6 to 12.5 GB). DRAFT. EDITION 5 = |

A new edition of PREP_Y1V2_D adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
