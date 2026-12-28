# NAUTILUS: the architecture document (edition 1)

ARC for the JUDGE, 6 Oct 2026, PAPER F258, board ad (ARC_TONIGHT: one architecture document per producer, each naming its edition sha16). The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (section 13 ruled 6 Oct 10:1xZ).

**As implemented on 6 Oct 2026.** How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source. A gap is written as a gap. This edition was written while the rebuild of 20 and 21 Jul was being prepared: sections 0 to 4 and 9 to 10 are measured from the files; the per-name purpose columns of the 58 earlier documents are not written here (a gap: the next edition).

## 0. In force for the rebuild of 20 and 21 Jul (E1R's draft row: work_E1R/E1_ROWS_V9.tsv 8af61fcff0421b7d, member NAUTILUS, state READY)

| piece | file | sha16 |
|---|---|---|
| card (edition 3, 440 lines) | registers/CARD_NAUTILUS_V3.md | 4983e4481a6d561f |
| settings (84 rows) | registers/SETTINGS_NAUTILUS_V2.tsv | e82d7319899be9ea |
| edge cases (86 rows) | registers/EDGES_NAUTILUS_V2.tsv | 6dc7a051710644e4 |
| producer | code/prod_NAUTILUS_v3.py | 2d7fb2f22f1d1b64 |
| day driver | work_NAU/drive_l0b_NAUTILUS_v4_day.py | 3a49134b26fc96f4 |

Kind basic, needs -, MEM 8960 MB, cores 2.1 (the row). Its pass: hb/NAU.txt 16:47:34Z 'NAU V3 DONE' (T2 job 8433 16:41:51Z; T1 86 of 86 x3; T3 0 differences; driver test root job 8436).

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
