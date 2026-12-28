# NAUTILUS: the architecture document (edition 3)

Edition 3 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_NAUTILUS_V2.md 594228d07bf5312a with ONLY section 11 added (every edition of NAUTILUS, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258, board ad (ARC_TONIGHT: one architecture document per producer, each naming its edition sha16). The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (section 13 ruled 6 Oct 10:1xZ).

**As implemented on 6 Oct 2026.** How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source. A gap is written as a gap. This edition was written while the rebuild of 20 and 21 Jul was being prepared: sections 0 to 4 and 9 to 10 are measured from the files; the per-name purpose columns of the 58 earlier documents are not written here (a gap: the next edition).

**Edition 2 of this document (CLK for the JUDGE, 7 Oct 2026; the import fast path after C13's speed install; the owner, 6 Oct 2026: the architecture document is updated whenever a producer is modified).** It names in section 0 the import-only edition code/prod_NAUTILUS_v4.py 2ad9df92f9f4f82f (edition 1 of this document, registers/ARCH_NAUTILUS_V1.md 52b6c58d2dd826d8, named prod_NAUTILUS_v3.py 2d7fb2f22f1d1b64): C13 = EL.load('C13') (code/edition_loader_v1.py 175ef84d1e97c41a) in place of 'import prod_C13_v2 as C13'; the card edition 4 and the driver v5. Sections 1 onward are edition 1's text unchanged (their card line numbers point to card edition 3: a line n of edition 3 is line n + 2 of edition 4).

## 0. In force from the import install (CLK's row file work_CLK/nau/install/ROW_NAUTILUS_V4.tsv; the edition before: prod_NAUTILUS_v3.py 2d7fb2f22f1d1b64, row 75)

| piece | file | sha16 |
|---|---|---|
| card (edition 4, 453 lines) | registers/CARD_NAUTILUS_V4.md | 60f66fc848dda3cd |
| settings (84 rows) | registers/SETTINGS_NAUTILUS_V2.tsv | e82d7319899be9ea |
| edge cases (86 rows) | registers/EDGES_NAUTILUS_V2.tsv | 6dc7a051710644e4 |
| producer | code/prod_NAUTILUS_v4.py | 2ad9df92f9f4f82f |
| day driver | work_CLK/nau/drive_l0b_NAUTILUS_v5_day.py | cc41d793b4acd19f |

Kind basic, needs -, MEM 8960 MB, cores 2.1 (the row, unchanged). Its pass: the card's line 'INSTALL PASS NAUTILUS prod_NAUTILUS_v4.py 2ad9df92f9f4f82f IMPORT FAST PATH PASS jobs 9037'.

## 1. The card, part by part

| part | card lines |
|---|---|
| 1. Purpose and meaning | 15 to 225 |
| 2. Inputs and outputs | 226 to 259 |
| 3. Where the information comes from, and how it is processed | 260 to 289 |
| 4. Edge cases | 290 to 384 |
| 5. Test cases | 385 to 413 |
| 6. For the owner: the measure and the choices | 414 to 440 |

## 2. The metrics: 84 settings (registers/SETTINGS_NAUTILUS_V2.tsv), each with the first card line that names it and the count of card lines naming it

| setting | first card line | card lines naming it |
|---|---|---|
| S01 | 22 | 33 |
| S02 | 51 | 7 |
| S03 | 52 | 11 |
| S04 | 53 | 8 |
| S05 | 54 | 10 |
| S06 | 55 | 9 |
| S07 | 6 | 14 |
| S08 | 6 | 14 |
| S09 | 6 | 18 |
| S10 | 59 | 12 |
| S11 | 60 | 8 |
| S12 | 61 | 10 |
| S13 | 62 | 12 |
| S14 | 63 | 9 |
| S15 | 64 | 8 |
| S16 | 65 | 8 |
| S17 | 66 | 8 |
| S18 | 67 | 13 |
| S19 | 68 | 9 |
| S20 | 69 | 11 |
| S21 | 70 | 12 |
| S22 | 71 | 13 |
| S23 | 72 | 12 |
| S24 | 73 | 7 |
| S25 | 74 | 14 |
| S26 | 42 | 14 |
| S27 | 42 | 16 |
| S28 | 77 | 14 |
| S29 | 42 | 16 |
| S30 | 41 | 12 |
| S31 | 41 | 11 |
| S32 | 41 | 11 |
| S33 | 82 | 10 |
| S34 | 83 | 11 |
| S35 | 57 | 13 |
| S36 | 85 | 16 |
| S37 | 86 | 14 |
| S38 | 41 | 15 |
| S39 | 88 | 10 |
| S40 | 89 | 11 |
| S41 | 42 | 16 |
| S42 | 42 | 13 |
| S43 | 92 | 11 |
| S44 | 42 | 13 |
| S45 | 94 | 12 |
| S46 | 95 | 13 |
| S47 | 96 | 13 |
| S48 | 97 | 15 |
| S49 | 98 | 13 |
| S50 | 99 | 14 |
| S51 | 42 | 14 |
| S52 | 6 | 25 |
| S53 | 6 | 18 |
| S54 | 4 | 21 |
| S55 | 4 | 31 |
| S56 | 41 | 17 |
| S57 | 106 | 16 |
| S58 | 107 | 16 |
| S59 | 108 | 8 |
| S60 | 109 | 8 |
| S61 | 110 | 8 |
| S62 | 110 | 6 |
| S63 | 110 | 17 |
| S64 | 113 | 13 |
| S65 | 114 | 11 |
| S66 | 6 | 14 |
| S67 | 116 | 10 |
| S68 | 117 | 9 |
| S69 | 118 | 10 |
| S70 | 119 | 10 |
| S71 | 120 | 8 |
| S72 | 121 | 10 |
| S73 | 6 | 14 |
| S74 | 123 | 8 |
| S75 | 6 | 14 |
| S76 | 125 | 10 |
| S77 | 126 | 8 |
| S78 | 127 | 10 |
| S79 | 128 | 10 |
| S80 | 129 | 8 |
| S81 | 130 | 10 |
| S82 | 6 | 14 |
| S83 | 132 | 8 |
| S84 | 6 | 24 |

## 3. Inputs (measured from the code, AST of code/prod_NAUTILUS_v3.py)

Producers it loads: prod_C13_v2, prod_stamper_v2. Its card part 2 holds the definition of its inputs and outputs (section 1).

## 4. Interfaces: who names NAUTILUS (the newest card of each producer, a word match, read only)

none

## 5. How it is computed, 6. edge cases, 7. tests

The card parts 3, 4 and 5 (section 1 gives their lines); the edge cases register in section 0; the pass of the row in section 0.

## 9. Build and days (the finals, read only)

| day | final folder | NAUTILUS.tsv.gz |
|---|---|---|
| 20260720 | 20260720_r4 | present, sha16 10780f7c5748c0d6 |
| 20260721 | 20260721_r6 | present, sha16 bf75bcf22462eccd |

## 10. Baseline rows (the files above, for the push check)

| file | sha16 |
|---|---|
| code/prod_NAUTILUS_v3.py | 2d7fb2f22f1d1b64 |
| registers/CARD_NAUTILUS_V3.md | 4983e4481a6d561f |
| registers/SETTINGS_NAUTILUS_V2.tsv | e82d7319899be9ea |
| registers/EDGES_NAUTILUS_V2.tsv | 6dc7a051710644e4 |

## 11. Every edition of NAUTILUS (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 108 (2026-10-07T13:19:17Z, INSTALL): prod_NAUTILUS_v4.py 2ad9df92f9f4f82f; driver ${DATA_DRIVE}/judge_scratch/work_CLK/nau/drive_l0b_NAUTILUS_v5_day.py cc41d793b4acd19f; card CARD_NAUTILUS_V4.md 60f66fc848dda3cd; status IN.

### 11a. Every installed row of NAUTILUS, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 75 | 2026-10-07T00:39:53Z | SEED | prod_NAUTILUS_v3.py | 2d7fb2f22f1d1b64 | drive_l0b_NAUTILUS_v4_day.py | 3a49134b26fc96f4 | CARD_NAUTILUS_V3.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | EDITION 3 (board 1g; HCK2's O6 A; registers/CARD_NAUTILUS_V3.md 4983e4481a6d561f): each coin's chain from 00:00 of D-2 and S55's Need 1,459 (edition 2's S55 was short at 00:00 to 00:17 of every day and jumped at midnight on 28 of 50 coins); T1 86 of 86 three times, breaks 18 of 18, T2 PASS (job 8433 ... |
| 108 | 2026-10-07T13:19:17Z | INSTALL | prod_NAUTILUS_v4.py | 2ad9df92f9f4f82f | drive_l0b_NAUTILUS_v5_day.py | cc41d793b4acd19f | CARD_NAUTILUS_V4.md | IN | INSTALL PASS NAUTILUS prod_NAUTILUS_v4.py 2ad9df92f9f4f82f jobs 9037; card CARD_NAUTILUS_V4.md 60f66fc848dda3cd | IMPORT-ONLY edition (CLK, 7 Oct 2026): prod_NAUTILUS_v4 = v3 with C13 through the loader (CARD_NAUTILUS_V4); T5 job 9037: 20 Jul r7 d9542e8801b74b3a and 21 Jul r7 5a83f26cf9713ebd byte for byte; the edition before: EDITION 3 (board 1g; HCK2's O6 A; registers/CARD_NAUTILUS_V3.md 4983e4481a6d561f): ea ... |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_NAUTILUS_v1.py | ccb456693570a23a | never | prod_NAUTILUS_v1.py (NAU for the JUDGE, 6 Oct 2026, board 4c). PAPER F258. STEP 2 (build): THE PRODUCER OF NAUTILUS nautilus_indicators, |
| prod_NAUTILUS_v2.py | 70e62bdd2ffeb6ef | never | prod_NAUTILUS_v2.py (NAU for the JUDGE, 6 Oct 2026, board 4c). PAPER F258. EDITION 2 = edition 1 (prod_NAUTILUS_v1.py |
| prod_NAUTILUS_v3.py | 2d7fb2f22f1d1b64 | 75 | prod_NAUTILUS_v3.py (NAU for the JUDGE, 6 Oct 2026 13:4xZ, board 4c follow-up: HCK2's O6 A, the JUDGE's FOR NAU 13:15:20Z). PAPER F258. |
| prod_NAUTILUS_v4.py | 2ad9df92f9f4f82f | 108 | prod_NAUTILUS_v4.py (CLK for the JUDGE, 7 Oct 2026 13:1xZ; IMPORT FAST PATH, FOR ALL 21:41:50Z of 6 Oct; the guard of job 9013 stopped |

A new edition of NAUTILUS adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
