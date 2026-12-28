# TRUTH_TRAIL_T3: the architecture document (edition 1: section 0 and every edition)

Edition 1 (the JUDGE, 7 Oct 2026, PAPER F258; the owner 21:03 and 21:05 Berlin). TRUTH_TRAIL_T3 had no architecture document. This one holds its section 0 (the edition in force, as the installer's arch_check reads it) and its section 11 (every edition). Sections 1 to 10 are not written yet: its owner lane writes them in its next edition. Until then its architecture is written in its card (registers/CARD_TRUTH_TRAIL_V4.md 910aed60c0346296) and in the document of TRUTH_TRAIL, whose code it runs (registers/ARCH_TRUTH_TRAIL_V2.md).

## 0. In force (registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c, row 76)

- edition: prod_TRUTH_TRAIL_v3.py 9ead6a60c1cfb261
- driver: ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/prove_TRUTH_TRAIL_v3.py 80fe8004f0279d2d
- card: CARD_TRUTH_TRAIL_V4.md 910aed60c0346296
- status: IN; kind: prep; packs style: script
- argv: --t3 --t5 --write --day {D} --root {PKL}/trt_t3_{D} --tp-root {ROOT} --workers 2

## 1 to 10. Not written yet (see section 0 for where the architecture is written today).

## 11. Every edition of TRUTH_TRAIL_T3 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 76 (2026-10-07T00:39:53Z, SEED): prod_TRUTH_TRAIL_v3.py 9ead6a60c1cfb261; driver ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/prove_TRUTH_TRAIL_v3.py 80fe8004f0279d2d; card CARD_TRUTH_TRAIL_V4.md 910aed60c0346296; status IN.

### 11a. Every installed row of TRUTH_TRAIL_T3, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 76 | 2026-10-07T00:39:53Z | SEED | prod_TRUTH_TRAIL_v3.py | 9ead6a60c1cfb261 | prove_TRUTH_TRAIL_v3.py | 80fe8004f0279d2d | CARD_TRUTH_TRAIL_V4.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | TRUTH_TRAIL edition 2 step A (CARD_TRUTH_TRAIL_V3 0bf6470c73183655); reads the TRUTH_PATH part of this build through --tp-root {ROOT} |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_TRUTH_TRAIL_v1.py | ee992a7e1dee0cc8 | never | prod_TRUTH_TRAIL_v1.py (TRT, the JUDGE lane, 6 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF TRUTH_TRAIL, written from its card |
| prod_TRUTH_TRAIL_v2.py | 8fad2683c5193bb6 | never | prod_TRUTH_TRAIL_v2.py (TRT, the JUDGE lane, 6 Oct 2026, board t2). PAPER F258. STEP 2 (build): TRUTH_TRAIL edition 2, from its card |
| prod_TRUTH_TRAIL_v3.py | 9ead6a60c1cfb261 | 76 | prod_TRUTH_TRAIL_v3.py (HCK2 for the JUDGE, 6 Oct 2026, board gH; PAPER F258). EDITION 3, IMPORT ONLY (FOR ALL 21:41:50Z, |

A new edition of TRUTH_TRAIL_T3 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
