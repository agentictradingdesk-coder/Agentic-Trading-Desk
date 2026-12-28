# SHAPE_TENURE SHAPE_TENURE: the architecture document (edition 3)

Edition 3 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_SHAPE_TENURE_V2.md 6213fea5c8549002 with ONLY section 11 added (every edition of SHAPE_TENURE, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

Edition 2 (A1E for the JUDGE, 6 Oct 2026, board gE; FOR A1E 21:52:59Z) = ARCH_SHAPE_TENURE_V1.md (e9ad7581c91eeade, ARC) with a new section 0 naming the import-only edition and, beside it, the rebuild's seed edition; everything after it is edition 1 of this document, unchanged: its card line numbers are those of registers/CARD_SHAPE_TENURE_V4.md; registers/CARD_SHAPE_TENURE_V6.md holds those lines 4 lines lower from line 3 (its lines 3 to 6 are the edition lines of this edition and of the one before), with each edition's tests appended at its end.

## 0. In force (the edition installed by day_build_v37 --install; registers/PRODUCER_EDITIONS.tsv row SHAPE_TENURE)

| piece | file | sha16 |
|---|---|---|
| card (edition 6, 256 lines) | registers/CARD_SHAPE_TENURE_V6.md | 1e613488f4a5e140 |
| settings | registers/SETTINGS_SHAPE_TENURE_V1.tsv | eab4451b70f7d3a5 |
| edge cases (30) | registers/EDGES_SHAPE_TENURE_V4.tsv | ad39e191e9e4870d |
| producer (the wrapper) | code/prod_SHAPE_TENURE_v4.py | a681de736526120d |
| its core | code/prod_SHAPE_TENURE_v3.py | a063a79f1fc5f77c |
| the input layer | code/prod_SHAPE_INPUT_v3.py (A1 through the loader, at the minute ends) | dabaccb2c2a437b9 |
| A1 | loaded through code/edition_loader_v1.py | 175ef84d1e97c41a |
| prover (the build's P3 reading and digest) | code/prove_SHAPE_TENURE_v3.py | 8ac9d91c05a433e9 |
| day driver | work_DB2/drivers_v3/drive_db2_ruled_v1.py, module work_A1E/sh1_common_fid_v5.py 2c33ef2a6edcd561, chain work_A1E/sh2_common_v4.py 1b9fa40d1737ae35, driver work_A1E/drive_sh2_SHAPE_TENURE_v4.py | 03c3611e17e48fbb |
| pass record | registers/CARD_SHAPE_TENURE_V6.md line 255: INSTALL PASS SHAPE_TENURE prod_SHAPE_TENURE_v4.py a681de736526120d IMPORT FAST PATH PASS jobs 8645 | job 8645 exit 0 |
| the rebuild's seed edition (E1R's READY row, work_E1R/E1_ROWS_V10.tsv; installed by --install-seed before this one) | code/prod_SHAPE_TENURE_v2.py | 212d90acf50df851 |

MEM 2100 MB as in force (E1R row SHAPE_TENURE); job 8645 ran the 5 kinds of a day in turn with A1 edition 5 inside, peak 3,314 MB.


ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.

## 0 (edition 1 of this document). In force then (registers/L0B_EDITIONS_V23.tsv 1ebab7f340067d30, row SHAPE_TENURE)

| piece | file | sha16 |
|---|---|---|
| card (edition 4, 229 lines) | registers/CARD_SHAPE_TENURE_V4.md | d745d406699257db |
| settings | none named by V23 (the newest in registers/: SETTINGS_SHAPE_TENURE_V1.tsv) | eab4451b70f7d3a5 |
| edge cases (30) | registers/EDGES_SHAPE_TENURE_V3.tsv | 274ae0137ce3cda1 |
| producer | code/prod_SHAPE_TENURE_v2.py | 212d90acf50df851 |
| the list of its names (48) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 978 to 1025 | f0d591017d6df718 |
| day driver | work_DB2/drivers_v3/drive_db2_ruled_v1.py | 193b740d31eebcd5 |

Kind above, needs -, status IN, MEM 2,100 MB, 170 s on 20 Jul (V23 row SHAPE_TENURE: kind, needs, status, mem_mb, seconds_20jul).

Edition history: card lines 8.

## 1. What it is (card part 1, lines 12 to 56)

| question | card lines |
|---|---|
| What it is | 14 to 15 |
| What it is used for | 16 to 17 |
| How to read it | 18 to 23 |
| Who reads it today, and by what rule | 24 to 29 |
| Who reads the built day (edition 4, SH2: every reader checked) | 30 to 31 |
| The five decisions | 32 to 41 |
| The settings | 42 to 54 |
| The scale and the limits | 55 to 56 |

## 2. The metrics: 48 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 67 to 100). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_SHAPE_TENURE_V3.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/SHAPE_TENURE.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| A1.S01.S01 | 978 | 46 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N8 E1 E2 E3 E4 E5 E6 E7 E8 E10 E11 E12 E13 E14 E15 E16 E17 E18 (28) | 60 s / at a fire | NO | ES.<input>__TENURE | yes |
| A1.S01.S02 | 979 | 47 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 N8 E1 E4 E5 E6 E7 E8 E9 E16 (20) | 60 s / at a fire | NO | ES.<input>__TENURE_2m | yes |
| A1.S01.S03 | 980 | 48 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E4 E5 E16 (14) | 60 s / at a fire | NO | ES.<input>__TENURE_5m | yes |
| A1.S01.S04 | 981 | 49 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E4 E5 (13) | 60 s / at a fire | NO | ES.<input>__TENURE_15m | yes |
| A1.S01.S05 | 982 | 50 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E4 E5 E14 (14) | 60 s / at a fire | NO | ES.<input>__TENURE_60m | yes |
| A1.S01.S06 | 983 | 51 | 16, 28 | 79, 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E3 E4 E5 E6 E7 E8 E10 E12 E14 E15 E16 (23) | 60 s / at a fire | NO | ES.<input>__tenure_min_n | yes |
| A1.S02.S01 | 984 | 46 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N8 E1 E2 E3 E4 E5 E6 E7 E8 E10 E11 E12 E13 E14 E15 E16 E17 E18 (28) | 60 s / at a fire | NO | ES.<input>__TENURE | yes |
| A1.S02.S02 | 985 | 47 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 N8 E1 E4 E5 E6 E7 E8 E9 E16 (20) | 60 s / at a fire | NO | ES.<input>__TENURE_2m | yes |
| A1.S02.S03 | 986 | 48 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E4 E5 E16 (14) | 60 s / at a fire | NO | ES.<input>__TENURE_5m | yes |
| A1.S02.S04 | 987 | 49 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E4 E5 (13) | 60 s / at a fire | NO | ES.<input>__TENURE_15m | yes |
| A1.S02.S05 | 988 | 50 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E4 E5 E14 (14) | 60 s / at a fire | NO | ES.<input>__TENURE_60m | yes |
| A1.S02.S06 | 989 | 51 | 16, 28 | 79, 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E3 E4 E5 E6 E7 E8 E10 E12 E14 E15 E16 (23) | 60 s / at a fire | NO | ES.<input>__tenure_min_n | yes |
| A1.S03.S01 | 990 | 46 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N8 E1 E2 E3 E4 E5 E6 E7 E8 E10 E11 E12 E13 E14 E15 E16 E17 E18 (28) | 60 s / at a fire | NO | ES.<input>__TENURE | yes |
| A1.S03.S02 | 991 | 47 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 N8 E1 E4 E5 E6 E7 E8 E9 E16 (20) | 60 s / at a fire | NO | ES.<input>__TENURE_2m | yes |
| A1.S03.S03 | 992 | 48 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E4 E5 E16 (14) | 60 s / at a fire | NO | ES.<input>__TENURE_5m | yes |
| A1.S03.S04 | 993 | 49 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E4 E5 (13) | 60 s / at a fire | NO | ES.<input>__TENURE_15m | yes |
| A1.S03.S05 | 994 | 50 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E4 E5 E14 (14) | 60 s / at a fire | NO | ES.<input>__TENURE_60m | yes |
| A1.S03.S06 | 995 | 51 | 16, 28 | 79, 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E3 E4 E5 E6 E7 E8 E10 E12 E14 E15 E16 (23) | 60 s / at a fire | NO | ES.<input>__tenure_min_n | yes |
| A1.S04.S01 | 996 | 46 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N8 E1 E2 E3 E4 E5 E6 E7 E8 E10 E11 E12 E13 E14 E15 E16 E17 E18 (28) | 60 s / at a fire | NO | ES.<input>__TENURE | yes |
| A1.S04.S02 | 997 | 47 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 N8 E1 E4 E5 E6 E7 E8 E9 E16 (20) | 60 s / at a fire | NO | ES.<input>__TENURE_2m | yes |
| A1.S04.S03 | 998 | 48 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E4 E5 E16 (14) | 60 s / at a fire | NO | ES.<input>__TENURE_5m | yes |
| A1.S04.S04 | 999 | 49 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E4 E5 (13) | 60 s / at a fire | NO | ES.<input>__TENURE_15m | yes |
| A1.S04.S05 | 1000 | 50 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E4 E5 E14 (14) | 60 s / at a fire | NO | ES.<input>__TENURE_60m | yes |
| A1.S04.S06 | 1001 | 51 | 16, 28 | 79, 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E3 E4 E5 E6 E7 E8 E10 E12 E14 E15 E16 (23) | 60 s / at a fire | NO | ES.<input>__tenure_min_n | yes |
| A1.S05.S01 | 1002 | 46 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N8 E1 E2 E3 E4 E5 E6 E7 E8 E10 E11 E12 E13 E14 E15 E16 E17 E18 (28) | 60 s / at a fire | NO | ES.<input>__TENURE | yes |
| A1.S05.S02 | 1003 | 47 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 N8 E1 E4 E5 E6 E7 E8 E9 E16 (20) | 60 s / at a fire | NO | ES.<input>__TENURE_2m | yes |
| A1.S05.S03 | 1004 | 48 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E4 E5 E16 (14) | 60 s / at a fire | NO | ES.<input>__TENURE_5m | yes |
| A1.S05.S04 | 1005 | 49 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E4 E5 (13) | 60 s / at a fire | NO | ES.<input>__TENURE_15m | yes |
| A1.S05.S05 | 1006 | 50 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E4 E5 E14 (14) | 60 s / at a fire | NO | ES.<input>__TENURE_60m | yes |
| A1.S05.S06 | 1007 | 51 | 16, 28 | 79, 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E3 E4 E5 E6 E7 E8 E10 E12 E14 E15 E16 (23) | 60 s / at a fire | NO | ES.<input>__tenure_min_n | yes |
| A1.S06.S01 | 1008 | 46 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N8 E1 E2 E3 E4 E5 E6 E7 E8 E10 E11 E12 E13 E14 E15 E16 E17 E18 (28) | 60 s / at a fire | NO | ES.<input>__TENURE | yes |
| A1.S06.S02 | 1009 | 47 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 N8 E1 E4 E5 E6 E7 E8 E9 E16 (20) | 60 s / at a fire | NO | ES.<input>__TENURE_2m | yes |
| A1.S06.S03 | 1010 | 48 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E4 E5 E16 (14) | 60 s / at a fire | NO | ES.<input>__TENURE_5m | yes |
| A1.S06.S04 | 1011 | 49 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E4 E5 (13) | 60 s / at a fire | NO | ES.<input>__TENURE_15m | yes |
| A1.S06.S05 | 1012 | 50 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E4 E5 E14 (14) | 60 s / at a fire | NO | ES.<input>__TENURE_60m | yes |
| A1.S06.S06 | 1013 | 51 | 16, 28 | 79, 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E3 E4 E5 E6 E7 E8 E10 E12 E14 E15 E16 (23) | 60 s / at a fire | NO | ES.<input>__tenure_min_n | yes |
| A1.S12.S01 | 1014 | 46 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N8 E1 E2 E3 E4 E5 E6 E7 E8 E10 E11 E12 E13 E14 E15 E16 E17 E18 (28) | 60 s / at a fire | NO | ES.<input>__TENURE | yes |
| A1.S12.S02 | 1015 | 47 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 N8 E1 E4 E5 E6 E7 E8 E9 E16 (20) | 60 s / at a fire | NO | ES.<input>__TENURE_2m | yes |
| A1.S12.S03 | 1016 | 48 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E4 E5 E16 (14) | 60 s / at a fire | NO | ES.<input>__TENURE_5m | yes |
| A1.S12.S04 | 1017 | 49 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E4 E5 (13) | 60 s / at a fire | NO | ES.<input>__TENURE_15m | yes |
| A1.S12.S05 | 1018 | 50 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E4 E5 E14 (14) | 60 s / at a fire | NO | ES.<input>__TENURE_60m | yes |
| A1.S12.S06 | 1019 | 51 | 16, 28 | 79, 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E3 E4 E5 E6 E7 E8 E10 E12 E14 E15 E16 (23) | 60 s / at a fire | NO | ES.<input>__tenure_min_n | yes |
| A1.S13.S01 | 1020 | 46 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N8 E1 E2 E3 E4 E5 E6 E7 E8 E10 E11 E12 E13 E14 E15 E16 E17 E18 (28) | 60 s / at a fire | NO | ES.<input>__TENURE | yes |
| A1.S13.S02 | 1021 | 47 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 N8 E1 E4 E5 E6 E7 E8 E9 E16 (20) | 60 s / at a fire | NO | ES.<input>__TENURE_2m | yes |
| A1.S13.S03 | 1022 | 48 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E4 E5 E16 (14) | 60 s / at a fire | NO | ES.<input>__TENURE_5m | yes |
| A1.S13.S04 | 1023 | 49 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E4 E5 (13) | 60 s / at a fire | NO | ES.<input>__TENURE_15m | yes |
| A1.S13.S05 | 1024 | 50 | 16, 28, 36 | 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E4 E5 E14 (14) | 60 s / at a fire | NO | ES.<input>__TENURE_60m | yes |
| A1.S13.S06 | 1025 | 51 | 16, 28 | 79, 99 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E3 E4 E5 E6 E7 E8 E10 E12 E14 E15 E16 (23) | 60 s / at a fire | NO | ES.<input>__tenure_min_n | yes |

Notes, each with its source:
- 48 of the 48 register names are built on 21 Jul.
- 48 names are built at the fires only, one row per fire (ruling 4 A of the same file: the shapes in the built days at the fires only), where the register's clock_needed says 60 s: A1.S01.S01, A1.S01.S02, A1.S01.S03, A1.S01.S04, A1.S01.S05, A1.S01.S06, A1.S02.S01, A1.S02.S02, A1.S02.S03, A1.S02.S04, A1.S02.S05, A1.S02.S06 and 36 more (the table).
- Fifths NO (register column fifths): 48 names: A1.S01.S01, A1.S01.S02, A1.S01.S03, A1.S01.S04, A1.S01.S05, A1.S01.S06, A1.S02.S01, A1.S02.S02, A1.S02.S03, A1.S02.S04, A1.S02.S05, A1.S02.S06 and 36 more (the table).
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 57 to 66)

- Part 2's headings: none in bold.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_SHAPE_TENURE_v2.py): prod_SHAPE_TENURE_v1 (NOT the edition in force: prod_SHAPE_TENURE_v2.py); prod_stamper_v2.
- Its driver work_DB2/drivers_v3/drive_db2_ruled_v1.py (sha16 on disk 193b740d31eebcd5) names: no producer code.
- Code of code/ it imports: l0b_fire_form_v1.py ddabd763d8519738, prod_SHAPE_TENURE_v1.py 160dc505412c21ea, prod_stamper_v2.py 3dbca3dc161f813a.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/SHAPE_TENURE.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 6881 | - |
| driver | drive_db2_ruled_v1.py | 193b740d31eebcd5 |
| driver | day_build_v25.py | be9535529946ec83 |
| edition | prod_SHAPE_TENURE_v2.py | 212d90acf50df851 |
| settings | - | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 57 to 66)

- Part 2's output lines: none in bold.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): SHAPE_TENURE.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/SHAPE_TENURE.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/SHAPE_TENURE.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/SHAPE_TENURE.manifest.tsv of each day folder: 2,614,800 rows, 48 names, 51 coins on 20260720; 2,613,936 rows, 48 names, 52 coins on 20260721; 9,144 rows, 48 names, 31 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming SHAPE_TENURE: 192, 279, 421, 641, 642, 643.

## 5. How it is computed (card part 3, lines 67 to 100)

- Part 3's headings: **Source.** line 69; **Processing.** line 71; **OPEN choices** line 85.
- In the code: 1 lines marked '# M:' (1 different names) in code/prod_SHAPE_TENURE_v2.py (grep).
- Lines of the card holding the word OPEN: 10, 76, 77, 79, 85.

## 6. Edge cases (card part 4, lines 101 to 155; registers/EDGES_SHAPE_TENURE_V3.tsv 274ae0137ce3cda1)

- 30 cases in EDGES_SHAPE_TENURE_V3.tsv: 12 shared input cases (N ids) and 18 own cases (E ids).
- Part 4's headings: **Shared input cases** line 105; **The shape's own cases:** line 122.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 156 to 229)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 160 | "each case planted as raw liquidation files (plant_A1_v1.py) and read through A1's day() and at(), or as a series, then through prod_SHAPE_TENURE_v1 (prove_SHAPE_TENURE_v1.py) / every setting the case " |
| T2 Two readings | 161 | "each case through the independent reading (oracle_SHAPE_TENURE_v1.py, on the input reading of oracle_SHAPE_SLOPE_v1.py), checked by edges_check_shape_v1.py / it equals the hand answer" |
| T3 Real day | 162 | "17 Sep 2026: the 8 test inputs (A1's day rows of 17 and 16 Sep), every coin and the market, every setting at every minute end / every row equals the reading's own loop on the same rows" |
| T4 Stamps and empties | 163 | "every row of T3 through stamp_rows / the 8 stamps filled; empty never 0; known_at never after as_of" |
| T5 Same bytes | 164 | "day() run twice on the same rows / the same hash" |
| T6 Levels | 165 | "from T3 / the scale per input written into part 1 (not run in edition 1)" |
| Breaks | 166 | "one rule of the producer changed in memory (prove_SHAPE_TENURE_v1.py --break) / every break fails some case" |
| T2 | 204 | "edges_check_v14 --producer SHAPE_TENURE --tag SHAPE_TENURE --card ../registers/CARD_SHAPE_TENURE_V3.md --selftest, job 6666 / in hb/FID.txt and the package return" |
| T1 | 205 | "work_FID/pair_fid_v4.py (4c3166c2f8672e38), job 6636: case E17 through prod_SHAPE_TENURE_v2 (P1 one fid per row, the planted fire's; P2 the two fires' rows equal but the fid; P3 the flags = join(the p" |
| T3 20260917 | 207 | "job 6631 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 9144 rows equal but the flag, t" |
| T3 20260720 | 208 | "job 6632 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 5520 rows equal but the flag, t" |
| T4 20260917 | 209 | "job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files / 9144 rows stamped, 0 refused, 0 without a fid: PASS" |
| T4 20260720 | 210 | "job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files / 5520 rows stamped, 0 refused, 0 without a fid: PASS" |
| T5 20260917 | 211 | "day() hash in job 6631, against the recorded T5 / 9b08654677858fd0 EQUAL (recorded 9b08654677858fd0); the written text 49bcfa0197d8f6a8 (the rebuild must give the same text)" |
| T5 20260720 | 212 | "day() hash in job 6632, against the recorded T5 / 82be9343f4ab6fe4 NO_T5 (recorded None); the written text df00c217fa4fbbe8 (the rebuild must give the same text)" |
| T2 | 219 | "edges_check_v14 --producer SHAPE_TENURE --tag SHAPE_TENURE --card ../registers/CARD_SHAPE_TENURE_V4.md --selftest, job 6802 / in hb/SH2.txt and the package return (run on this file)" |
| T1 new case | 220 | "work_SH2/t1_sh2_v1.py (61fa64b3413f3926), job 6790: case E18 planted by the prover, through prod_SHAPE_TENURE_v2 (day(), at(), fire_row()) and sh2_common_v1.assemble (S1 to S5) / T1 SH2 SHAPE_TENURE E" |
| T1 counted cases | 221 | "work_SH2/t1old_sh2_v1.py (e3e9a0690867c5c0), job 6790: every case of EDGES_SHAPE_TENURE_V3 but E17 and E18 (their own tools), through the prover's one() on prod_SHAPE_TENURE_v1 (edition 2's day() and " |
| T1 fire id case | 222 | "work_FID/pair_fid_v4.py (4c3166c2f8672e38), job 6790: case E17 on EDGES_SHAPE_TENURE_V3 / T1 FID SHAPE_TENURE E17: PASS (0 faults, 2.4 s); BREAK FB1 (the fid left out): 30 failures: CAUGHT; BREAK FB2 " |
| T3 20260917 | 223 | "job 6782: work_SH2/drive_sh2_SHAPE_TENURE_v1.py into a scratch root (its proof before the write), then work_SH2/t3_sh2_v2.py (4f6b81c539c5a771, written apart: the reading through the prover's own T3 c" |
| T3 20260720 | 224 | "job 6781: work_SH2/drive_sh2_SHAPE_TENURE_v1.py into a scratch root (its proof before the write), then work_SH2/t3_sh2_v2.py (4f6b81c539c5a771, written apart: the reading through the prover's own T3 c" |
| T4 | 225 | "the T3 jobs: every row of the written file through the producer's stamp_rows (the driver's P5 before the write, the checker's T4 on the file) / 17 Sep: 2514744 rows stamped, 0 bad; 20 Jul: 2614800 row" |
| T5 | 226 | "the driver's P2 (day() of each input hashed as the tests hash it) and P4 (the whole day again from the start, hashed in the writer's order) / 17 Sep computed 9b08654677858fd0, recorded 9b08654677858fd" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/check_file_SH1_v1.py | NOT IN code/ | 193 |
| code/drive_sh2_SHAPE_TENURE_v1.py | NOT IN code/ | 223, 224 |
| code/edges_check_shape_v1.py | 8bd9a23c6b4ad5c0 | 161, 169 |
| code/edges_check_v14.py | e19171305bb52189 | 169 |
| code/l0b_write_v1.py | 6f2f1dbd37ef68f7 | 193 |
| code/oracle_SHAPE_SLOPE_v1.py | d862a086b7f798d5 | 161 |
| code/oracle_SHAPE_TENURE_v1.py | 1ab8cd6917447c2d | 161 |
| code/oracle_SHAPE_TENURE_v2.py | 31610ae3b75d75cc | 169 |
| code/pair_fid_v4.py | NOT IN code/ | 205, 222 |
| code/plant_A1_v1.py | fb6b84d03c5897af | 160 |
| code/prod_A1_v2.py | c9f813ba60f4ac20 | 223, 224 |
| code/prove_SHAPE_TENURE_v1.py | 7bb8bccefe5a5382 | 160, 166 |
| code/sh1_common_v1.py | NOT IN code/ | 193 |
| code/t1_sh2_v1.py | NOT IN code/ | 220 |
| code/t1old_sh2_v1.py | NOT IN code/ | 221 |
| code/t3_fid_v4.py | NOT IN code/ | 207, 208 |
| code/t3_sh2_v2.py | NOT IN code/ | 223, 224 |
| code/t4_fid_v1.py | NOT IN code/ | 209, 210 |
| work_FID/pair_fid_v4.py | 4c3166c2f8672e38 | 205, 222 |
| work_FID/t3_fid_v4.py | c2a7c0c58c341f06 | 207, 208 |
| work_FID/t4_fid_v1.py | b32c2f67d5eafa11 | 209, 210 |
| work_SH1/RECORDED_T5_SHAPES_20260917.tsv | a26ec0912e7b3588 | 178 |
| work_SH1/drive_l0b_SHAPE_TENURE.py | 2364c78e1b8091bd | 193 |
| work_SH2/REPORT_SH2_V1.md | 55d8063dabf5e09c | 227 |
| work_SH2/drive_sh2_SHAPE_TENURE_v1.py | 6b4f877425bfbff2 | 223, 224 |
| work_SH2/t1_sh2_v1.py | 61fa64b3413f3926 | 220 |
| work_SH2/t1old_sh2_v1.py | e3e9a0690867c5c0 | 221 |
| work_SH2/t3_sh2_v2.py | 4f6b81c539c5a771 | 223, 224 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 6303 | orch1_20260817/runner/Q_V2/logs/6303_judge_l0b_SHAPE_TENURE.log; orch1_20260817/runner/Q_V2/logs/6303_judge_l0b_SHAPE_TENURE.status | 178 |
| 6631 | orch1_20260817/runner/Q_HEAVY/logs/6631_judge_FID_t3_SHAPE_TENURE_20260917.status; orch1_20260817/runner/Q_HEAVY/logs/6631_judge_FID_t3_SHAPE_TENURE_20260917.log | 207, 211 |
| 6632 | orch1_20260817/runner/Q_V3/logs/6632_judge_FID_t3_SHAPE_TENURE_20260720.status; orch1_20260817/runner/Q_V3/logs/6632_judge_FID_t3_SHAPE_TENURE_20260720.log | 208, 212 |
| 6636 | orch1_20260817/runner/Q_V3/logs/6636_judge_FID_t1_pairs.status; orch1_20260817/runner/Q_V3/logs/6636_judge_FID_t1_pairs.log | 205, 206 |
| 6659 | orch1_20260817/runner/Q_BUILD/logs/6659_judge_FID_t3tp_t4.status; orch1_20260817/runner/Q_BUILD/logs/6659_judge_FID_t3tp_t4.log | 209, 210 |
| 6666 | orch1_20260817/runner/Q_HEAVY/logs/6666_judge_FID_t2_cards.status; orch1_20260817/runner/Q_HEAVY/logs/6666_judge_FID_t2_cards.log | 204 |
| 6781 | orch1_20260817/runner/Q_V3/logs/6781_judge_SH2_t3_SHAPE_TENURE_20260720.status; orch1_20260817/runner/Q_V3/logs/6781_judge_SH2_t3_SHAPE_TENURE_20260720.log | 224, 227 |
| 6782 | orch1_20260817/runner/Q_JUDGE/logs/6782_judge_SH2_t3_SHAPE_TENURE_20260917.status; orch1_20260817/runner/Q_JUDGE/logs/6782_judge_SH2_t3_SHAPE_TENURE_20260917.log | 223 |
| 6790 | orch1_20260817/runner/Q_BUILD/logs/6790_judge_SH2_t1_shapes.status; orch1_20260817/runner/Q_BUILD/logs/6790_judge_SH2_t1_shapes.log | 220, 221, 222 |
| 6802 | orch1_20260817/runner/Q_JUDGE/logs/6802_judge_SH2_t2_cards.status; orch1_20260817/runner/Q_JUDGE/logs/6802_judge_SH2_t2_cards.log | 219 |

Heartbeat lines named: hb/FID.txt, hb/SH2.txt.

## 8. Interfaces: who reads SHAPE_TENURE, and how

| reader | what it reads | how | source |
|---|---|---|---|
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming SHAPE_TENURE: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- No producer edition in force, driver or V23 needs column reads SHAPE_TENURE: no producer reads it today.
- The engine: no file ARC read records the engine reading SHAPE_TENURE's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). SHAPE_TENURE's driver: work_DB2/drivers_v3/drive_db2_ruled_v1.py 193b740d31eebcd5, arguments 'registers/RULED_FIRES_V2.tsv 38f741a3a12a2d28 module ${DATA_DRIVE}/judge_scra', packs style script, MEM 2,100 MB (V23 row SHAPE_TENURE).
- The editions of SHAPE_TENURE in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_SHAPE_TENURE_v1.py | 160dc505412c21ea | 2026-10-04T22:26:49Z | older |
| code/prod_SHAPE_TENURE_v2.py | 212d90acf50df851 | 2026-10-05T13:29:01Z | in force (V23) |

- The days, from each day folder's parts/SHAPE_TENURE.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | SHAPE_TENURE.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | not built | - | - | - | - | - | - | yes |
| 20260707 | 20260707_r3 | not built | - | - | - | - | - | - | yes |
| 20260708 | 20260708_r3 | not built | - | - | - | - | - | - | yes |
| 20260709 | 20260709_r3 | not built | - | - | - | - | - | - | yes |
| 20260710 | 20260710_r3 | not built | - | - | - | - | - | - | yes |
| 20260711 | 20260711_r3 | not built | - | - | - | - | - | - | yes |
| 20260712 | 20260712_r3 | not built | - | - | - | - | - | - | yes |
| 20260713 | 20260713_r3 | not built | - | - | - | - | - | - | yes |
| 20260714 | 20260714_r3 | not built | - | - | - | - | - | - | yes |
| 20260715 | 20260715_r3 | not built | - | - | - | - | - | - | yes |
| 20260716 | 20260716_r3 | not built | - | - | - | - | - | - | yes |
| 20260717 | 20260717_r3 | not built | - | - | - | - | - | - | yes |
| 20260718 | 20260718_r3 | not built | - | - | - | - | - | - | yes |
| 20260719 | 20260719_r3 | not built | - | - | - | - | - | - | yes |
| 20260720 | 20260720_r3 | prod_SHAPE_TENURE_v2.py | 2,614,800 | 51 | 97391669879546fa | 82be9343f4ab6fe4 | NO_T5 | 2026-10-05T18:20:36Z | yes |
| 20260721 | 20260721_r5 | prod_SHAPE_TENURE_v2.py | 2,613,936 | 52 | b0c7de1498518f06 | 36c99f9009eada12 | NO_T5 | 2026-10-05T21:06:56Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_SHAPE_TENURE_v2.py | 9,144 | 31 | 87cec0c9a7457d49 | 9b08654677858fd0 | EQUAL | 2026-10-05T14:34:40Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. SHAPE_TENURE's baseline rows (what the push check will read)

The rows SHAPE_TENURE gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| SHAPE_TENURE architecture V1 | registers/ARCH_SHAPE_TENURE_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | SHAPE_TENURE's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing SHAPE_TENURE | the registers it names | - | - |
| SHAPE_TENURE card V4 | registers/CARD_SHAPE_TENURE_V4.md | d745d406699257db | 2026-10-05T18:16:10Z | T2 (edges_check_v14 --card) | card part 5 | SHAPE_TENURE's definition, five parts | before reading or changing SHAPE_TENURE | - | - | - |
| SHAPE_TENURE settings V1 | registers/SETTINGS_SHAPE_TENURE_V1.tsv | eab4451b70f7d3a5 | 2026-10-04T22:26:49Z | T1, T2 | card part 5 | the settings as data | read by the tests | - | - | - |
| SHAPE_TENURE edges V3 | registers/EDGES_SHAPE_TENURE_V3.tsv | 274ae0137ce3cda1 | 2026-10-05T17:53:29Z | T2 | card part 5 | the 30 edge cases as data | T1 and T2 | - | - | - |
| SHAPE_TENURE oracle_SHAPE_TENURE_v1.py | code/oracle_SHAPE_TENURE_v1.py | 1ab8cd6917447c2d | 2026-10-04T22:26:49Z | named in card part 5 | card part 5, lines 161 | oracle_SHAPE_TENURE_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 3 (test): THE INDEPENDENT READING OF CARD_SHAPE | the tests of card part 5 | - | - | - |
| SHAPE_TENURE oracle_SHAPE_TENURE_v2.py | code/oracle_SHAPE_TENURE_v2.py | 31610ae3b75d75cc | 2026-10-04T22:32:40Z | named in card part 5 | card part 5, lines 169 | oracle_SHAPE_TENURE_v2.py (the JUDGE lane, 4 Oct 2026). PAPER F258. Edition 2 = edition 1 (1ab8cd6917447c2d) with a fast | the tests of card part 5 | - | - | - |
| SHAPE_TENURE prod_SHAPE_TENURE_v1.py | code/prod_SHAPE_TENURE_v1.py | 160dc505412c21ea | 2026-10-04T22:26:49Z | - | - | prod_SHAPE_TENURE_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF SHAPE_TENURE, written  | history; never for a new build | - | - | - |
| SHAPE_TENURE prod_SHAPE_TENURE_v2.py | code/prod_SHAPE_TENURE_v2.py | 212d90acf50df851 | 2026-10-05T13:29:01Z | T1 to T5 (card part 5) | card part 5, lines 156 on | prod_SHAPE_TENURE_v2.py (FID, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_SHAPE_TENURE_v1.py 16 | the edition in force (L0B_EDITIONS_V23) | - | - | l0b_fire_form_v1, prod_SHAPE_TENURE_v1, prod_stamper_v2 |
| SHAPE_TENURE prove_SHAPE_TENURE_v1.py | code/prove_SHAPE_TENURE_v1.py | 7bb8bccefe5a5382 | 2026-10-04T22:26:49Z | named in card part 5 | card part 5, lines 160, 166 | prove_SHAPE_TENURE_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. Edition 1 = prove_SHAPE_BURST_v1.py (6c03913cc936bb4f | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v3/drive_db2_ruled_v1.py 193b740d31eebcd5; work_FID/pair_fid_v4.py 4c3166c2f8672e38; work_FID/t3_fid_v4.py c2a7c0c58c341f06; work_FID/t4_fid_v1.py b32c2f67d5eafa11; work_SH1/RECORDED_T5_SHAPES_20260917.tsv a26ec0912e7b3588; work_SH1/drive_l0b_SHAPE_TENURE.py 2364c78e1b8091bd; work_SH2/REPORT_SH2_V1.md 55d8063dabf5e09c; work_SH2/drive_sh2_SHAPE_TENURE_v1.py 6b4f877425bfbff2; work_SH2/t1_sh2_v1.py 61fa64b3413f3926; work_SH2/t1old_sh2_v1.py e3e9a0690867c5c0; work_SH2/t3_sh2_v2.py 4f6b81c539c5a771.
The shared pieces it runs on get their rows in the unit's SHARED table: code/l0b_fire_form_v1.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of SHAPE_TENURE (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 175 (2026-10-07T19:08:41Z, INSTALL): prod_SHAPE_TENURE_v4.py a681de736526120d; driver ${DATA_DRIVE}/judge_scratch/work_DB2/drivers_v3/drive_db2_ruled_v1.py 193b740d31eebcd5; card CARD_SHAPE_TENURE_V6.md 1e613488f4a5e140; status IN.

### 11a. Every installed row of SHAPE_TENURE, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 50 | 2026-10-07T00:39:53Z | SEED | prod_SHAPE_TENURE_v4.py | a681de736526120d | drive_db2_ruled_v1.py | 193b740d31eebcd5 | CARD_SHAPE_TENURE_V6.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V12: SH2 minute rows plus fire rows (cards CARD_SHAPE_TENURE_V4), through drive_db2_ruled_v1 module mode; V7: its own packs; V10: RULED_FIRES_V2 (21 Jul 100) |
| 115 | 2026-10-07T13:20:21Z | INSTALL | prod_SHAPE_TENURE_v4.py | a681de736526120d | drive_db2_ruled_v1.py | 193b740d31eebcd5 | CARD_SHAPE_TENURE_V6.md | IN | INSTALL PASS SHAPE_TENURE prod_SHAPE_TENURE_v4.py a681de736526120d jobs 8645; card CARD_SHAPE_TENURE_V6.md 1e613488f4a5e140 | A1E SPEED: 21 Jul r7 member was 131.1 s, cpu 323.3, peak 2290 MB; job 8898 on 21 Jul: 17.7 s wall, cpu 17.4, peak 1583 MB; T5 bodies EQUAL on 20 Jul r7 and 21 Jul r7 (the banner differs only by the writer: the test wrote with l0b_write_v1, the build writes with v2); needs PREP_SHAPE (its cache of D  ... |
| 175 | 2026-10-07T19:08:41Z | INSTALL | prod_SHAPE_TENURE_v4.py | a681de736526120d | drive_db2_ruled_v1.py | 193b740d31eebcd5 | CARD_SHAPE_TENURE_V6.md | IN | INSTALL PASS SHAPE_TENURE prod_SHAPE_TENURE_v4.py a681de736526120d jobs 8645; card CARD_SHAPE_TENURE_V6.md 1e613488f4a5e140 | JUDGE 7 Oct 2026 (FOR ALL): argv register RULED_FIRES_V2 38f741a3a12a2d28 -> RULED_FIRES_V3 58c2bde8d2e8fd5d (every day 22 Jul to 19 Sep ruled, job 9425); nothing else changed (row 115) |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_SHAPE_TENURE_v1.py | 160dc505412c21ea | never | prod_SHAPE_TENURE_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF SHAPE_TENURE, written from its card |
| prod_SHAPE_TENURE_v2.py | 212d90acf50df851 | never | prod_SHAPE_TENURE_v2.py (FID, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_SHAPE_TENURE_v1.py 160dc505412c21ea, imported |
| prod_SHAPE_TENURE_v3.py | a063a79f1fc5f77c | never | prod_SHAPE_TENURE_v3.py (A1E for the JUDGE, 6 Oct 2026, board gE; FOR A1E 21:52:59Z: one SHAPE chain fix, import-only). PAPER F258. EDITION 3 (the core) = edition 1 (prod_SHAPE_TENURE_v1.py 160dc505412c21ea) with ONLY its input layer |
| prod_SHAPE_TENURE_v4.py | a681de736526120d | 50, 115, 175 | prod_SHAPE_TENURE_v4.py (A1E for the JUDGE, 6 Oct 2026, board gE; FOR A1E 21:52:59Z: one SHAPE chain fix, import-only). PAPER F258. EDITION 4 (the wrapper) = edition 2 (prod_SHAPE_TENURE_v2.py 212d90acf50df851) with ONLY its core |

A new edition of SHAPE_TENURE adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
