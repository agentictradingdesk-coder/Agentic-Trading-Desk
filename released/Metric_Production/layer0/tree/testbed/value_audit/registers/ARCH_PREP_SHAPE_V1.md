# PREP_SHAPE: the architecture document (edition 1: section 0 and every edition)

Edition 1 (the JUDGE, 7 Oct 2026, PAPER F258; the owner 21:03 and 21:05 Berlin). PREP_SHAPE had no architecture document. This one holds its section 0 (the edition in force, as the installer's arch_check reads it) and its section 11 (every edition). Sections 1 to 10 are not written yet: its owner lane writes them in its next edition. Until then its architecture is written in its card (registers/CARD_PREP_SHAPE_V3.md 004667dcb6702c92) and in the document of SHAPE_BURST, the first of the five shape producers it prepares for (SHAPE_BURST, SHAPE_PCTL24H, SHAPE_SLOPE, SHAPE_TENURE, SHAPE_TURN) (registers/ARCH_SHAPE_BURST_V3.md).

## 0. In force (registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c, row 171)

- edition: shape_speed_v4.py 1dacbea70a1de0d5
- driver: ${DATA_DRIVE}/judge_scratch/work_DB2/drivers_v3/drive_db2_ruled_v1.py 193b740d31eebcd5
- card: CARD_PREP_SHAPE_V3.md 004667dcb6702c92
- status: IN; kind: prep; packs style: script
- argv: ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/registers/RULED_FIRES_V3.tsv 58c2bde8d2e8fd5d module ${DATA_DRIVE}/judge_scratch/work_A1E/sh1_common_fid_v5.py 2c33ef2a6edcd561 RULED_FIRES ${DATA_DRIVE}/judge_scratch/work_A1E/speed/shape/drive_shape_prep_v4.py 71984a5455307fc8 -- {D} {J} {CACHE}/shape_cache_v1 4

## 1 to 10. Not written yet (see section 0 for where the architecture is written today).

## 11. Every edition of PREP_SHAPE (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 171 (2026-10-07T19:08:40Z, INSTALL): shape_speed_v4.py 1dacbea70a1de0d5; driver ${DATA_DRIVE}/judge_scratch/work_DB2/drivers_v3/drive_db2_ruled_v1.py 193b740d31eebcd5; card CARD_PREP_SHAPE_V3.md 004667dcb6702c92; status IN.

### 11a. Every installed row of PREP_SHAPE, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 111 | 2026-10-07T13:20:21Z | INSTALL | shape_speed_v1.py | 7fc1a35ce5205f55 | drive_db2_ruled_v1.py | 193b740d31eebcd5 | CARD_PREP_SHAPE_V1.md | IN | INSTALL PASS PREP_SHAPE shape_speed_v1.py 7fc1a35ce5205f55 jobs 8898; card CARD_PREP_SHAPE_V1.md 8447b0daa394a7a1 | A1E SPEED: one new day 22.1 s wall, cpu 76.2 (A1 day() with 4 workers, the fire values with 6), peak 1,041 MB (job 8898, 21 Jul); replaces 10 A1 days and 3 fire-value passes per build day in the 5 SHAPE members |
| 132 | 2026-10-07T13:43:01Z | INSTALL | shape_speed_v2.py | 4706cac5ab38e5a4 | drive_db2_ruled_v1.py | 193b740d31eebcd5 | CARD_PREP_SHAPE_V2.md | IN | INSTALL PASS PREP_SHAPE shape_speed_v2.py 4706cac5ab38e5a4 jobs 9079,9092; card CARD_PREP_SHAPE_V2.md cc9de55201e6cc01 | A1E SPEED edition 2 (CARD_PREP_SHAPE_V2): + LEVELS's A1 entry of D (LEVELS MIN8 89.4 s to 1.6 s; LEVELS 20 Jul r7 41.5 s and 21 Jul r7 30.4 s wall, bodies EQUAL, job 9092); A1E SPEED: one new day 22.1 s wall, cpu 76.2 (A1 day() with 4 workers, the fire values with 6), peak 1,041 MB (job 8898, 21 Jul ... |
| 166 | 2026-10-07T17:57:14Z | INSTALL | shape_speed_v4.py | 1dacbea70a1de0d5 | drive_db2_ruled_v1.py | 193b740d31eebcd5 | CARD_PREP_SHAPE_V3.md | IN | INSTALL PASS PREP_SHAPE shape_speed_v4.py 1dacbea70a1de0d5 jobs 9289; card CARD_PREP_SHAPE_V3.md 004667dcb6702c92 | A1E edition 4 (CARD_PREP_SHAPE_V3): a second build of a day keeps or replaces its cache file, never a FileExistsError (r10); A1E SPEED edition 2 (CARD_PREP_SHAPE_V2): + LEVELS's A1 entry of D (LEVELS MIN8 89.4 s to 1.6 s; LEVELS 20 Jul r7 41.5 s and 21 Jul r7 30.4 s wall, bodies EQUAL, job 9092); A1 ... |
| 171 | 2026-10-07T19:08:40Z | INSTALL | shape_speed_v4.py | 1dacbea70a1de0d5 | drive_db2_ruled_v1.py | 193b740d31eebcd5 | CARD_PREP_SHAPE_V3.md | IN | INSTALL PASS PREP_SHAPE shape_speed_v4.py 1dacbea70a1de0d5 jobs 9289; card CARD_PREP_SHAPE_V3.md 004667dcb6702c92 | JUDGE 7 Oct 2026 (FOR ALL): argv register RULED_FIRES_V2 38f741a3a12a2d28 -> RULED_FIRES_V3 58c2bde8d2e8fd5d (every day 22 Jul to 19 Sep ruled, job 9425); nothing else changed (row 166) |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| shape_speed_v1.py | 7fc1a35ce5205f55 | 111 | shape_speed_v1.py (A1E for the JUDGE, 7 Oct 2026, PAPER F258; SPEED spE: FOR A1E 11:05:18Z SHAPE_BURST 247 s cpu 413, SLOPE 173 s cpu 311, |
| shape_speed_v2.py | 4706cac5ab38e5a4 | 132 | shape_speed_v2.py (A1E for the JUDGE, 7 Oct 2026 13:4xZ; FOR A1E 13:23:53Z (1): LEVELS 122 s to 60 s at most) = shape_speed_v1.py 7fc1a35ce5205f55 with ONE addition to prep(): A1's day() of each day it computes is also kept as LEVELS's own A1 cache entry, A1day_<day>_<LEVELS input key>.pkl.gz in LEV ... |
| shape_speed_v4.py | 1dacbea70a1de0d5 | 166, 171 | shape_speed_v4.py (A1E for the JUDGE, 7 Oct 2026 16:5xZ) = shape_speed_v3.py e23e279e0c0516fb (never installed) with ONE more case: day D already in the cache in its D-1 FORM (made by the build of D+1: fires, fire values and fire sources None) and now built as D (a rebuild of an earlier day after a  ... |

A new edition of PREP_SHAPE adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
