# PREP_WORDS_KEEPS: the architecture document (edition 1: section 0 and every edition)

Edition 1 (the JUDGE, 7 Oct 2026, PAPER F258; the owner 21:03 and 21:05 Berlin). PREP_WORDS_KEEPS had no architecture document. This one holds its section 0 (the edition in force, as the installer's arch_check reads it) and its section 11 (every edition). Sections 1 to 10 are not written yet: its owner lane writes them in its next edition. Until then its architecture is written in its card (registers/CARD_PREP_WORDS_KEEPS_V3.md 4e48a5cd5eaf8936) and in the document of WORDS, the producer whose keeps it makes (registers/ARCH_WORDS_V2.md).

## 0. In force (registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c, row 162)

- edition: drive_WORDS_KEEPS_v9.py 2a8a40ebd7e0162d
- driver: ${DATA_DRIVE}/judge_scratch/work_WRD7/speed/drive_WORDS_KEEPS_v9.py 2a8a40ebd7e0162d
- card: CARD_PREP_WORDS_KEEPS_V3.md 4e48a5cd5eaf8936
- status: IN; kind: prep; packs style: script
- argv: prep {D} {PKL}/wrd_keeps 2

## 1 to 10. Not written yet (see section 0 for where the architecture is written today).

## 11. Every edition of PREP_WORDS_KEEPS (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 162 (2026-10-07T16:44:56Z, INSTALL): drive_WORDS_KEEPS_v9.py 2a8a40ebd7e0162d; driver ${DATA_DRIVE}/judge_scratch/work_WRD7/speed/drive_WORDS_KEEPS_v9.py 2a8a40ebd7e0162d; card CARD_PREP_WORDS_KEEPS_V3.md 4e48a5cd5eaf8936; status IN.

### 11a. Every installed row of PREP_WORDS_KEEPS, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 53 | 2026-10-07T00:39:53Z | SEED | drive_WORDS_KEEPS_v6.py | 719b626b3d1f7a4d | drive_WORDS_KEEPS_v6.py | 719b626b3d1f7a4d | - | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | writes {PKL}/wrd_keeps/<the place WORDS reads under WRD_SD>/<keep> for D: work_WD1/keep20/A1mkt_{D}_<LEVELS.A1Source key> and C4btc_{D}, work_WRD/keeps/FS_{D}, TP_{D}, y3/Y3_{D}, c1f/C1F_{D}, c1btc/C1btc_{D}, and KEEPS_prep_{D}.tsv; the A1, Y3, C1 (BTC S15-S21) and C4 (BTC S06-S11) rows are checked  ... |
| 79 | 2026-10-07T01:02:23Z | SEED | drive_WORDS_KEEPS_v6.py | 719b626b3d1f7a4d | drive_WORDS_KEEPS_v6.py | 719b626b3d1f7a4d | - | IN | SEED L0B_EDITIONS_E1_DRAFT_V9.tsv ddea829ead0f4b8a READY (E1R: Wed Oct 7 00:57:18 UTC 2026 E) | writes {PKL}/wrd_keeps/<the place WORDS reads under WRD_SD>/<keep> for D: work_WD1/keep20/A1mkt_{D}_<LEVELS.A1Source key> and C4btc_{D}, work_WRD/keeps/FS_{D}, TP_{D}, y3/Y3_{D}, c1f/C1F_{D}, c1btc/C1btc_{D}, and KEEPS_prep_{D}.tsv; the A1, Y3, C1 (BTC S15-S21) and C4 (BTC S06-S11) rows are checked  ... |
| 121 | 2026-10-07T13:21:31Z | INSTALL | drive_WORDS_KEEPS_v8.py | 92cef7abdd5153f8 | drive_WORDS_KEEPS_v8.py | 92cef7abdd5153f8 | CARD_PREP_WORDS_KEEPS_V2.md | IN | INSTALL PASS PREP_WORDS_KEEPS drive_WORDS_KEEPS_v8.py 92cef7abdd5153f8 jobs 8961,9012; card CARD_PREP_WORDS_KEEPS_V2.md 098a413070398ccc | writes {PKL}/wrd_keeps/<the place WORDS reads under WRD_SD>/<keep> for D: work_WD1/keep20/A1mkt_{D}_<LEVELS.A1Source key> and C4btc_{D}, work_WRD/keeps/FS_{D}, TP_{D}, y3/Y3_{D}, c1f/C1F_{D}, c1btc/C1btc_{D}, and KEEPS_prep_{D}.tsv; the A1, Y3, C1 (BTC S15-S21) and C4 (BTC S06-S11) rows are checked  ... |
| 162 | 2026-10-07T16:44:56Z | INSTALL | drive_WORDS_KEEPS_v9.py | 2a8a40ebd7e0162d | drive_WORDS_KEEPS_v9.py | 2a8a40ebd7e0162d | CARD_PREP_WORDS_KEEPS_V3.md | IN | INSTALL PASS PREP_WORDS_KEEPS drive_WORDS_KEEPS_v9.py 2a8a40ebd7e0162d jobs 9260; card CARD_PREP_WORDS_KEEPS_V3.md 4e48a5cd5eaf8936 | writes {PKL}/wrd_keeps/<the place WORDS reads under WRD_SD>/<keep> for D: work_WD1/keep20/A1mkt_{D}_<LEVELS.A1Source key> and C4btc_{D}, work_WRD/keeps/FS_{D}, TP_{D}, y3/Y3_{D}, c1f/C1F_{D}, c1btc/C1btc_{D}, and KEEPS_prep_{D}.tsv; the A1, Y3, C1 (BTC S15-S21) and C4 (BTC S06-S11) rows are checked  ... |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| drive_WORDS_KEEPS_v6.py | 719b626b3d1f7a4d | 53, 79 | drive_WORDS_KEEPS_v6.py (WRD7 for the JUDGE lane, 6 Oct 2026, EDITION 6 = edition 5 (29afd5c4467a2704, jobs 8599, 8600, 8607) |
| drive_WORDS_KEEPS_v8.py | 92cef7abdd5153f8 | 121 | drive_WORDS_KEEPS_v8.py (ARC for the JUDGE, 7 Oct 2026, board spA: PREP_WORDS_KEEPS, 171 s and 10.5 GB on 21 Jul). PAPER F258. EDITION 8 (= the draft edition 7 797e51aa4b4685a5, never run, with d0 None in the c1f jobs as edition 6 runs |
| drive_WORDS_KEEPS_v9.py | 2a8a40ebd7e0162d | 162 | drive_WORDS_KEEPS_v9.py (WRD7 for the JUDGE, 7 Oct 2026, FOR WRD7 14:33:11Z: SPEED, PREP_WORDS_KEEPS). PAPER F258. EDITION 9 = |

A new edition of PREP_WORDS_KEEPS adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
