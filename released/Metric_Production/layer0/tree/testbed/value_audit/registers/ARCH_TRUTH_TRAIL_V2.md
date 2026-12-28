# TRUTH_TRAIL: the architecture document (edition 2)

ARC for the JUDGE, 6 Oct 2026, PAPER F258, board ad (ARC_TONIGHT: one architecture document per producer, each naming its edition sha16). The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (section 13 ruled 6 Oct 10:1xZ).

**As implemented on 6 Oct 2026.** How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source. A gap is written as a gap. This edition was written while the rebuild of 20 and 21 Jul was being prepared: sections 0 to 4 and 9 to 10 are measured from the files; the per-name purpose columns of the 58 earlier documents are not written here (a gap: the next edition).


**Edition 2 of this document (HCK2 for the JUDGE, 6 Oct 2026, board gH; FOR ALL 21:41:50Z: an import-only edition comes with ARCH_<P>_V<n+1>.md naming its sha16 in section 0).** = ARCH_TRUTH_TRAIL_V1.md (8ab88e2b894870fd) with section 0 naming the import-only edition code/prod_TRUTH_TRAIL_v3.py (card edition 4): its edition 1 and edition 2 code in one file, with TRUTH_PATH loaded through code/edition_loader_v1.py (the edition in force), never prod_TRUTH_PATH_v1.py by name; no rule, setting, edge case or value changed (its card, part 5 at the end: IMPORT FAST PATH PASS, job 8622). Every section after section 0 is edition 1's, as written then (its producer and driver lines name the files in force then).

## 0. In force for the rebuild of 20 and 21 Jul (the import-only edition; its INSTALL PASS line in registers/CARD_TRUTH_TRAIL_V4.md)

| piece | file | sha16 |
|---|---|---|
| card (edition 4, 296 lines) | registers/CARD_TRUTH_TRAIL_V4.md | 910aed60c0346296 |
| settings | registers/SETTINGS_TRUTH_TRAIL_V1.tsv | 51486a5c24678927 |
| edge cases | registers/EDGES_TRUTH_TRAIL_V2.tsv | 211efa5a3f73c308 |
| producer | code/prod_TRUTH_TRAIL_v3.py | 9ead6a60c1cfb261 |
| day driver | work_HCK2/drivers/drive_l0b_TRUTH_TRAIL_v3.py | 3d635bac0962bfd5 |
| T3 driver (row TRUTH_TRAIL_T3) | code/prove_TRUTH_TRAIL_v3.py | 80fe8004f0279d2d |
| the TRUTH_PATH prover | code/prove_TRUTH_PATH_v5.py | ba1d9393e0d39520 |
| the loader its imports go through | code/edition_loader_v1.py | 175ef84d1e97c41a |

Its pass: hb/HCK2.txt, the IMPORT FAST PATH (day() byte-equal to prod_TRUTH_TRAIL_v2.py 8fad2683c5193bb6 on 20 and 21 Jul, T5 the same hash twice), job 8622; the drivers' chain on test roots, job 8639.

## 1. The card, part by part

| part | card lines |
|---|---|
| 1. Purpose and meaning | 9 to 67 |
| 2. Inputs and outputs | 68 to 117 |
| 3. Where the information comes from, and how it is processed | 118 to 150 |
| 4. Edge cases | 151 to 216 |
| 5. Test cases (run in the test step) | 217 to 280 |

## 2. The metrics: 3248 settings, one row per pattern (entry, window, what), each name S0001 to S3248 (registers/SETTINGS_TRUTH_TRAIL_V1.tsv)

| entry | window_min | what | settings |
|---|---|---|---|
| fade | 240 | exit | 270 |
| fade | 240 | net | 272 |
| fade | 240 | secs | 270 |
| fade | 60 | exit | 270 |
| fade | 60 | net | 272 |
| fade | 60 | secs | 270 |
| ride | 240 | exit | 270 |
| ride | 240 | net | 272 |
| ride | 240 | secs | 270 |
| ride | 60 | exit | 270 |
| ride | 60 | net | 272 |
| ride | 60 | secs | 270 |

## 3. Inputs (measured from the code, AST of code/prod_TRUTH_TRAIL_v2.py)

Producers it loads: prod_TRUTH_TRAIL_v1. Its card part 2 holds the definition of its inputs and outputs (section 1).

## 4. Interfaces: who names TRUTH_TRAIL (the newest card of each producer, a word match, read only)

TRUTH_PATH

## 5. How it is computed, 6. edge cases, 7. tests

The card parts 3, 4 and 5 (section 1 gives their lines); the edge cases register in section 0; the pass of the row in section 0.

## 9. Build and days (the finals, read only)

| day | final folder | TRUTH_TRAIL.tsv.gz |
|---|---|---|
| 20260720 | 20260720_r4 | not in the final |
| 20260721 | 20260721_r6 | not in the final |

## 10. Baseline rows (the files above, for the push check)

| file | sha16 |
|---|---|
| code/prod_TRUTH_TRAIL_v2.py | 8fad2683c5193bb6 |
| registers/CARD_TRUTH_TRAIL_V3.md | 0bf6470c73183655 |
| registers/SETTINGS_TRUTH_TRAIL_V1.tsv | 51486a5c24678927 |
| registers/EDGES_TRUTH_TRAIL_V2.tsv | 211efa5a3f73c308 |
