# PREP_TCC1B: the architecture document (edition 1: section 0 and every edition)

Edition 1 (the JUDGE, 7 Oct 2026, PAPER F258; the owner 21:03 and 21:05 Berlin). PREP_TCC1B had no architecture document. This one holds its section 0 (the edition in force, as the installer's arch_check reads it) and its section 11 (every edition). Sections 1 to 10 are not written yet: its owner lane writes them in its next edition. Until then its architecture is written in its card (registers/CARD_PREP_TC_OUT_V1.md 304468cb02699f8a) and in the document of COIN_C1B, whose code it runs (registers/ARCH_COIN_C1B_V5.md).

## 0. In force (registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c, row 98)

- edition: prod_COIN_C1B_v4.py 8abba6c5c6b2de0c
- driver: ${DATA_DRIVE}/judge_scratch/work_ARC/im_ed/drivers/rows_TCin_v2.py 49faf05cf7c3232c
- card: CARD_PREP_TC_OUT_V1.md 304468cb02699f8a
- status: OUT; kind: prep; packs style: script
- argv: {D} {PKL}/rows_TCin_c1b_{D} c1b 8 {PK} {W}_cache

## 1 to 10. Not written yet (see section 0 for where the architecture is written today).

## 11. Every edition of PREP_TCC1B (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 98 (2026-10-07T13:06:50Z, INSTALL): prod_COIN_C1B_v4.py 8abba6c5c6b2de0c; driver ${DATA_DRIVE}/judge_scratch/work_ARC/im_ed/drivers/rows_TCin_v2.py 49faf05cf7c3232c; card CARD_PREP_TC_OUT_V1.md 304468cb02699f8a; status OUT.

### 11a. Every installed row of PREP_TCC1B, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 60 | 2026-10-07T00:39:53Z | SEED | prod_COIN_C1B_v4.py | 8abba6c5c6b2de0c | rows_TCin_v2.py | 49faf05cf7c3232c | - | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V8: P2B's rows_TCin_v1.py c1b in place: E2 S02 of D-14 to D, C13, COIN_C1, A6, then COIN_C1B (pickle) E1R V19: the edition column names COIN_C1B's import-only edition 4 (the guard read prod_COIN_C1B_v2's chain to prod_COIN_C1_v1); its driver rows_TCin_v2 loads COIN_C1B through the loader |
| 98 | 2026-10-07T13:06:50Z | INSTALL | prod_COIN_C1B_v4.py | 8abba6c5c6b2de0c | rows_TCin_v2.py | 49faf05cf7c3232c | CARD_PREP_TC_OUT_V1.md | OUT | INSTALL PASS PREP_TCC1B prod_COIN_C1B_v4.py 8abba6c5c6b2de0c jobs 8894; card CARD_PREP_TC_OUT_V1.md 304468cb02699f8a | V8: P2B's rows_TCin_v1.py c1b in place: E2 S02 of D-14 to D, C13, COIN_C1, A6, then COIN_C1B (pickle) E1R V19: the edition column names COIN_C1B's import-only edition 4 (the guard read prod_COIN_C1B_v2's chain to prod_COIN_C1_v1); its driver rows_TCin_v2 loads COIN_C1B through the loader; OUT (ARC 7 ... |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_COIN_C1B_v1.py | 401928b97b5b5688 | never | prod_COIN_C1B_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF COIN_C1B m1_dial, the ladder in dial |
| prod_COIN_C1B_v2.py | 562a4cc1fcca1a7e | never | prod_COIN_C1B_v2.py (DB2 for the JUDGE, board 4g, 5 Oct 2026). PAPER F258. COIN_C1B m1_dial, EDITION 2: edition 1 |
| prod_COIN_C1B_v3.py | dfb8b9d9514749c3 | never | prod_COIN_C1B_v3.py EDITION 3 (E1R for the JUDGE, 6 Oct 2026, PAPER F258; FOR ALL 21:41:50Z THE IMPORT FIX SPLIT, FOR E1R 21:42:06Z): IMPORT-ONLY edition = |
| prod_COIN_C1B_v4.py | 8abba6c5c6b2de0c | 60, 98 | prod_COIN_C1B_v4.py EDITION 4 (E1R for the JUDGE, 6 Oct 2026, PAPER F258; FOR ALL 21:41:50Z THE IMPORT FIX SPLIT, FOR E1R 21:42:06Z): IMPORT-ONLY edition = |
| prod_COIN_C1B_v5.py | 2666441c6c483e68 | never | prod_COIN_C1B_v5.py EDITION 5 (E1R for the JUDGE, 7 Oct 2026, PAPER F258; board spR, SPEED): = prod_COIN_C1B_v3.py dfb8b9d9514749c3 (its every |
| prod_COIN_C1B_v6.py | b769096464f2b6e4 | never | prod_COIN_C1B_v6.py EDITION 6 (E1R for the JUDGE, 7 Oct 2026, PAPER F258; FOR E1R 14:05:59Z (1): COIN_C1 v5 installed, row 145, its parts refused |

A new edition of PREP_TCC1B adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
