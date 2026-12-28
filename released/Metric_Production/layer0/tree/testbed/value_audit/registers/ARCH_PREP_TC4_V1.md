# PREP_TC4: the architecture document (edition 1: section 0 and every edition)

Edition 1 (the JUDGE, 7 Oct 2026, PAPER F258; the owner 21:03 and 21:05 Berlin). PREP_TC4 had no architecture document. This one holds its section 0 (the edition in force, as the installer's arch_check reads it) and its section 11 (every edition). Sections 1 to 10 are not written yet: its owner lane writes them in its next edition. Until then its architecture is written in its card (registers/CARD_PREP_TC_OUT_V1.md 304468cb02699f8a) and in the document of TRUTH_COPIES, whose code it runs (registers/ARCH_TRUTH_COPIES_V2.md).

## 0. In force (registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c, row 100)

- edition: prod_TRUTH_COPIES_v5.py 952cf97439f0673e
- driver: ${DATA_DRIVE}/judge_scratch/work_ARC/im_ed/drivers/t3_TC_v4.py 78925a00bd85b3c6
- card: CARD_PREP_TC_OUT_V1.md 304468cb02699f8a
- status: OUT; kind: prep; packs style: script
- argv: {D} {PKL}/rows_C2v2_{D},{PKL}/rows_TCin_c1c3_{D},{PKL}/rows_TCin_c1b_{D} {PKL}/rows_TCin_c1c3_{D}/COIN_C10.pkl {PKL} {PKL}/rows_TC4_{D} 8

## 1 to 10. Not written yet (see section 0 for where the architecture is written today).

## 11. Every edition of PREP_TC4 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 100 (2026-10-07T13:06:51Z, INSTALL): prod_TRUTH_COPIES_v5.py 952cf97439f0673e; driver ${DATA_DRIVE}/judge_scratch/work_ARC/im_ed/drivers/t3_TC_v4.py 78925a00bd85b3c6; card CARD_PREP_TC_OUT_V1.md 304468cb02699f8a; status OUT.

### 11a. Every installed row of PREP_TC4, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 61 | 2026-10-07T00:39:53Z | SEED | prod_TRUTH_COPIES_v5.py | 952cf97439f0673e | t3_TC_v4.py | 78925a00bd85b3c6 | - | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V8: P2B's t3_TC_v3.py in place (CC2's call): COIN_C10 v2 and COIN_C5 v2 rows saved for TRUTH_COPIES, and its T3 |
| 100 | 2026-10-07T13:06:51Z | INSTALL | prod_TRUTH_COPIES_v5.py | 952cf97439f0673e | t3_TC_v4.py | 78925a00bd85b3c6 | CARD_PREP_TC_OUT_V1.md | OUT | INSTALL PASS PREP_TC4 prod_TRUTH_COPIES_v5.py 952cf97439f0673e jobs 8894; card CARD_PREP_TC_OUT_V1.md 304468cb02699f8a | V8: P2B's t3_TC_v3.py in place (CC2's call): COIN_C10 v2 and COIN_C5 v2 rows saved for TRUTH_COPIES, and its T3; OUT (ARC 7 Oct, board spA): TRUTH_COPIES reads the built COIN parts (CARD_TRUTH_COPIES_V9) |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_TRUTH_COPIES_v1.py | 5d51f6620435d997 | never | prod_TRUTH_COPIES_v1.py (the JUDGE lane, agent TC, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF TRUTH_COPIES, the 71 |
| prod_TRUTH_COPIES_v2.py | ef622f6a0e24fdf5 | never | prod_TRUTH_COPIES_v2.py (the JUDGE lane P2B, 5 Oct 2026). PAPER F258. EDITION 2 = prod_TRUTH_COPIES_v1.py (5d51f6620435d997) from |
| prod_TRUTH_COPIES_v3.py | 0b6fbc4506b26d5c | never | prod_TRUTH_COPIES_v3.py (FID, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = edition 2 (prod_TRUTH_COPIES_v2.py ef622f6a0e24fdf5, imported |
| prod_TRUTH_COPIES_v4.py | 78b01d17ba15fca3 | never | prod_TRUTH_COPIES_v4.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 4, THE CORE = edition 2 (prod_TRUTH_COPIES_v2.py |
| prod_TRUTH_COPIES_v5.py | 952cf97439f0673e | 61, 100 | prod_TRUTH_COPIES_v5.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 5 = edition 3 (prod_TRUTH_COPIES_v3.py 0b6fbc4506b26d5c) |

A new edition of PREP_TC4 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
