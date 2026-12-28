# PREP_SH_DIGEST: the architecture document (edition 1: section 0 and every edition)

Edition 1 (the JUDGE, 7 Oct 2026, PAPER F258; the owner 21:03 and 21:05 Berlin). PREP_SH_DIGEST had no architecture document. This one holds its section 0 (the edition in force, as the installer's arch_check reads it) and its section 11 (every edition). Sections 1 to 10 are not written yet: its owner lane writes them in its next edition. Until then its architecture is written in its card (registers/CARD_PREP_SH_DIGEST_V1.md 342c72467c83cd42) and in the document of STREAM_HEALTH, whose code it runs (registers/ARCH_STREAM_HEALTH_V4.md).

## 0. In force (registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c, row 109)

- edition: prod_STREAM_HEALTH_v5.py c8c42187315ea9a7
- driver: ${DATA_DRIVE}/judge_scratch/work_A1E/speed/sh/drivers/drive_STREAM_HEALTH_digest_v2.py 401ef5dfe86a6694
- card: CARD_PREP_SH_DIGEST_V1.md 342c72467c83cd42
- status: IN; kind: prep; packs style: pn_root
- argv: {D} --ro ${DATA_DRIVE}/judge_scratch/packs_l0b --own {PN} --out {CACHE}/sh_digest_v1 --check

## 1 to 10. Not written yet (see section 0 for where the architecture is written today).

## 11. Every edition of PREP_SH_DIGEST (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 109 (2026-10-07T13:20:21Z, INSTALL): prod_STREAM_HEALTH_v5.py c8c42187315ea9a7; driver ${DATA_DRIVE}/judge_scratch/work_A1E/speed/sh/drivers/drive_STREAM_HEALTH_digest_v2.py 401ef5dfe86a6694; card CARD_PREP_SH_DIGEST_V1.md 342c72467c83cd42; status IN.

### 11a. Every installed row of PREP_SH_DIGEST, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 109 | 2026-10-07T13:20:21Z | INSTALL | prod_STREAM_HEALTH_v5.py | c8c42187315ea9a7 | drive_STREAM_HEALTH_digest_v2.py | 401ef5dfe86a6694 | CARD_PREP_SH_DIGEST_V1.md | IN | INSTALL PASS PREP_SH_DIGEST prod_STREAM_HEALTH_v5.py c8c42187315ea9a7 jobs 8893,8898; card CARD_PREP_SH_DIGEST_V1.md 342c72467c83cd42 | PREP DAY step of STREAM_HEALTH (BUILD_FOLDER_V1, class raw arrivals): 59.7 s wall, 34.5 s cpu for one new file day with its check (job 8893, 21 Jul); 103.5 s, 67.5 s cpu for two (20 Jul); at low priority, before the build |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_STREAM_HEALTH_v1.py | 5cb06f2907a8bf59 | never | prod_STREAM_HEALTH_v1.py (SHL for the JUDGE lane, 5 Oct 2026). PAPER F258. THE PRODUCER STREAM_HEALTH, edition 1, from |
| prod_STREAM_HEALTH_v2.py | 7ba23dd2f6bb1592 | never | prod_STREAM_HEALTH_v2.py (SHP for the JUDGE lane, 5 Oct 2026, board 1z). PAPER F258. THE PRODUCER STREAM_HEALTH, edition 2 = edition 1 |
| prod_STREAM_HEALTH_v3.py | 6a726e4aa225de79 | never | prod_STREAM_HEALTH_v3.py (SHP for the JUDGE lane, 5 Oct 2026 22:0xZ, board 1z). PAPER F258. = prod_STREAM_HEALTH_v2.py (7ba23dd2f6bb1592) |
| prod_STREAM_HEALTH_v4.py | 9bb4365dc5201e5d | never | prod_STREAM_HEALTH_v4.py (A1E for the JUDGE, 7 Oct 2026, PAPER F258; FOR A1E 06:09:26Z, the owner:
| prod_STREAM_HEALTH_v5.py | c8c42187315ea9a7 | 109 | prod_STREAM_HEALTH_v5.py (A1E for the JUDGE, 7 Oct 2026, PAPER F258; SPEED spE: FOR A1E 11:05:18Z, FOR ALL 11:18:54Z, BUILD_FOLDER_V1 |

A new edition of PREP_SH_DIGEST adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
