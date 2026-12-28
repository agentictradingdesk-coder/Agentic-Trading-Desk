# SHAPE_SLOPE SHAPE_SLOPE: the architecture document (edition 3)

Edition 3 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_SHAPE_SLOPE_V2.md 635a92d35bbc35c3 with ONLY section 11 added (every edition of SHAPE_SLOPE, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

Edition 2 (A1E for the JUDGE, 6 Oct 2026, board gE; FOR A1E 21:52:59Z) = ARCH_SHAPE_SLOPE_V1.md (aeb36016ebfb1560, ARC) with a new section 0 naming the import-only edition and, beside it, the rebuild's seed edition; everything after it is edition 1 of this document, unchanged: its card line numbers are those of registers/CARD_SHAPE_SLOPE_V5.md; registers/CARD_SHAPE_SLOPE_V7.md holds those lines 4 lines lower from line 3 (its lines 3 to 6 are the edition lines of this edition and of the one before), with each edition's tests appended at its end.

## 0. In force (the edition installed by day_build_v37 --install; registers/PRODUCER_EDITIONS.tsv row SHAPE_SLOPE)

| piece | file | sha16 |
|---|---|---|
| card (edition 7, 297 lines) | registers/CARD_SHAPE_SLOPE_V7.md | 65e54e80649e8571 |
| settings | registers/SETTINGS_SHAPE_SLOPE_V1.tsv | 816b94dca7b3e259 |
| edge cases (32) | registers/EDGES_SHAPE_SLOPE_V4.tsv | a5e2fed9930065d3 |
| producer (the wrapper) | code/prod_SHAPE_SLOPE_v4.py | fcccd41926fbbd7a |
| its core | code/prod_SHAPE_SLOPE_v3.py | b2b15fbe5e6911c3 |
| the input layer | code/prod_SHAPE_INPUT_v3.py (A1 through the loader, at the minute ends) | dabaccb2c2a437b9 |
| A1 | loaded through code/edition_loader_v1.py | 175ef84d1e97c41a |
| prover (the build's P3 reading and digest) | code/prove_SHAPE_SLOPE_v3.py | aa0c74178a916244 |
| day driver | work_DB2/drivers_v3/drive_db2_ruled_v1.py, module work_A1E/sh1_common_fid_v5.py 2c33ef2a6edcd561, chain work_A1E/sh2_common_v4.py 1b9fa40d1737ae35, driver work_A1E/drive_sh2_SHAPE_SLOPE_v4.py | f3f3ab6ec69b6ec8 |
| pass record | registers/CARD_SHAPE_SLOPE_V7.md line 296: INSTALL PASS SHAPE_SLOPE prod_SHAPE_SLOPE_v4.py fcccd41926fbbd7a IMPORT FAST PATH PASS jobs 8645 | job 8645 exit 0 |
| the rebuild's seed edition (E1R's READY row, work_E1R/E1_ROWS_V10.tsv; installed by --install-seed before this one) | code/prod_SHAPE_SLOPE_v2.py | 5052471c53405c1e |

MEM 3200 MB as in force (E1R row SHAPE_SLOPE); job 8645 ran the 5 kinds of a day in turn with A1 edition 5 inside, peak 3,314 MB.


ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.

## 0 (edition 1 of this document). In force then (registers/L0B_EDITIONS_V23.tsv 1ebab7f340067d30, row SHAPE_SLOPE)

| piece | file | sha16 |
|---|---|---|
| card (edition 5, 270 lines) | registers/CARD_SHAPE_SLOPE_V5.md | feafa3d03c3a2144 |
| settings | none named by V23 (the newest in registers/: SETTINGS_SHAPE_SLOPE_V1.tsv) | 816b94dca7b3e259 |
| edge cases (32) | registers/EDGES_SHAPE_SLOPE_V3.tsv | 0b2bfa95afb76612 |
| producer | code/prod_SHAPE_SLOPE_v2.py | 5052471c53405c1e |
| the list of its names (64) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 914 to 977 | f0d591017d6df718 |
| day driver | work_DB2/drivers_v3/drive_db2_ruled_v1.py | 193b740d31eebcd5 |

Kind above, needs -, status IN, MEM 3,200 MB, 198 s on 20 Jul (V23 row SHAPE_SLOPE: kind, needs, status, mem_mb, seconds_20jul).

Edition history: card lines 8, 12.

## 1. What it is (card part 1, lines 14 to 57)

| question | card lines |
|---|---|
| What it is | 16 to 17 |
| What it is used for | 18 to 19 |
| How to read it | 20 to 26 |
| Who reads it today, and by what rule | 27 to 32 |
| Who reads the built day (edition 5, SH2: every reader checked) | 33 to 34 |
| The five decisions | 35 to 44 |
| The settings | 45 to 55 |
| The scale and the limits | 56 to 57 |

## 2. The metrics: 64 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 101 to 138). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_SHAPE_SLOPE_V3.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/SHAPE_SLOPE.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| A1.S01.S01 | 914 | 49 | 18, 31, 39, 41 | 70, 137 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 N8 E1 E2 E3 E5 E6 E7 E8 E9 E10 E11 E12 E13 E14 E15 E16 E17 E18 E19 E20 (31) | 60 s / at a fire | NO | ES.<input>__SLOPE_2m | yes |
| A1.S01.S01.endtoend_off | 915 | 49 | 18, 31, 39, 41 | 70, 137 | E1 E2 (2) | 60 s / at a fire | NO | - | yes |
| A1.S01.S02 | 916 | 50 | 18, 31, 39 | 71, 137 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 N8 E1 E2 E3 E5 E6 E7 E10 E11 E13 E14 E15 E17 (24) | 60 s / at a fire | NO | ES.<input>__SLOPE_5m | yes |
| A1.S01.S02.endtoend_off | 917 | 50 | 18, 31, 39 | 71, 137 | N4 E1 E2 E3 E11 (5) | 60 s / at a fire | NO | - | yes |
| A1.S01.S03 | 918 | 51 | 18, 31, 41 | 72, 137 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 E1 E2 E3 E4 E5 E6 E11 E17 (19) | 60 s / at a fire | NO | ES.<input>__SLOPE_15m | yes |
| A1.S01.S03.endtoend_off | 919 | 51 | 18, 31, 41 | 72, 137 | N4 E1 E4 (3) | 60 s / at a fire | NO | - | yes |
| A1.S01.S04 | 920 | 52 | 18, 31, 41 | 73, 137 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 E1 E2 E3 E4 E5 E6 E11 E12 E16 E17 E18 (22) | 60 s / at a fire | NO | ES.<input>__SLOPE_60m | yes |
| A1.S01.S04.endtoend_off | 921 | 52 | 18, 31, 41 | 73, 137 | N4 E1 E5 (3) | 60 s / at a fire | NO | - | yes |
| A1.S02.S01 | 922 | 49 | 18, 31, 39, 41 | 70, 137 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 N8 E1 E2 E3 E5 E6 E7 E8 E9 E10 E11 E12 E13 E14 E15 E16 E17 E18 E19 E20 (31) | 60 s / at a fire | NO | ES.<input>__SLOPE_2m | yes |
| A1.S02.S01.endtoend_off | 923 | 49 | 18, 31, 39, 41 | 70, 137 | E1 E2 (2) | 60 s / at a fire | NO | - | yes |
| A1.S02.S02 | 924 | 50 | 18, 31, 39 | 71, 137 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 N8 E1 E2 E3 E5 E6 E7 E10 E11 E13 E14 E15 E17 (24) | 60 s / at a fire | NO | ES.<input>__SLOPE_5m | yes |
| A1.S02.S02.endtoend_off | 925 | 50 | 18, 31, 39 | 71, 137 | N4 E1 E2 E3 E11 (5) | 60 s / at a fire | NO | - | yes |
| A1.S02.S03 | 926 | 51 | 18, 31, 41 | 72, 137 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 E1 E2 E3 E4 E5 E6 E11 E17 (19) | 60 s / at a fire | NO | ES.<input>__SLOPE_15m | yes |
| A1.S02.S03.endtoend_off | 927 | 51 | 18, 31, 41 | 72, 137 | N4 E1 E4 (3) | 60 s / at a fire | NO | - | yes |
| A1.S02.S04 | 928 | 52 | 18, 31, 41 | 73, 137 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 E1 E2 E3 E4 E5 E6 E11 E12 E16 E17 E18 (22) | 60 s / at a fire | NO | ES.<input>__SLOPE_60m | yes |
| A1.S02.S04.endtoend_off | 929 | 52 | 18, 31, 41 | 73, 137 | N4 E1 E5 (3) | 60 s / at a fire | NO | - | yes |
| A1.S03.S01 | 930 | 49 | 18, 31, 39, 41 | 70, 137 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 N8 E1 E2 E3 E5 E6 E7 E8 E9 E10 E11 E12 E13 E14 E15 E16 E17 E18 E19 E20 (31) | 60 s / at a fire | NO | ES.<input>__SLOPE_2m | yes |
| A1.S03.S01.endtoend_off | 931 | 49 | 18, 31, 39, 41 | 70, 137 | E1 E2 (2) | 60 s / at a fire | NO | - | yes |
| A1.S03.S02 | 932 | 50 | 18, 31, 39 | 71, 137 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 N8 E1 E2 E3 E5 E6 E7 E10 E11 E13 E14 E15 E17 (24) | 60 s / at a fire | NO | ES.<input>__SLOPE_5m | yes |
| A1.S03.S02.endtoend_off | 933 | 50 | 18, 31, 39 | 71, 137 | N4 E1 E2 E3 E11 (5) | 60 s / at a fire | NO | - | yes |
| A1.S03.S03 | 934 | 51 | 18, 31, 41 | 72, 137 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 E1 E2 E3 E4 E5 E6 E11 E17 (19) | 60 s / at a fire | NO | ES.<input>__SLOPE_15m | yes |
| A1.S03.S03.endtoend_off | 935 | 51 | 18, 31, 41 | 72, 137 | N4 E1 E4 (3) | 60 s / at a fire | NO | - | yes |
| A1.S03.S04 | 936 | 52 | 18, 31, 41 | 73, 137 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 E1 E2 E3 E4 E5 E6 E11 E12 E16 E17 E18 (22) | 60 s / at a fire | NO | ES.<input>__SLOPE_60m | yes |
| A1.S03.S04.endtoend_off | 937 | 52 | 18, 31, 41 | 73, 137 | N4 E1 E5 (3) | 60 s / at a fire | NO | - | yes |
| A1.S04.S01 | 938 | 49 | 18, 31, 39, 41 | 70, 137 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 N8 E1 E2 E3 E5 E6 E7 E8 E9 E10 E11 E12 E13 E14 E15 E16 E17 E18 E19 E20 (31) | 60 s / at a fire | NO | ES.<input>__SLOPE_2m | yes |
| A1.S04.S01.endtoend_off | 939 | 49 | 18, 31, 39, 41 | 70, 137 | E1 E2 (2) | 60 s / at a fire | NO | - | yes |
| A1.S04.S02 | 940 | 50 | 18, 31, 39 | 71, 137 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 N8 E1 E2 E3 E5 E6 E7 E10 E11 E13 E14 E15 E17 (24) | 60 s / at a fire | NO | ES.<input>__SLOPE_5m | yes |
| A1.S04.S02.endtoend_off | 941 | 50 | 18, 31, 39 | 71, 137 | N4 E1 E2 E3 E11 (5) | 60 s / at a fire | NO | - | yes |
| A1.S04.S03 | 942 | 51 | 18, 31, 41 | 72, 137 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 E1 E2 E3 E4 E5 E6 E11 E17 (19) | 60 s / at a fire | NO | ES.<input>__SLOPE_15m | yes |
| A1.S04.S03.endtoend_off | 943 | 51 | 18, 31, 41 | 72, 137 | N4 E1 E4 (3) | 60 s / at a fire | NO | - | yes |
| A1.S04.S04 | 944 | 52 | 18, 31, 41 | 73, 137 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 E1 E2 E3 E4 E5 E6 E11 E12 E16 E17 E18 (22) | 60 s / at a fire | NO | ES.<input>__SLOPE_60m | yes |
| A1.S04.S04.endtoend_off | 945 | 52 | 18, 31, 41 | 73, 137 | N4 E1 E5 (3) | 60 s / at a fire | NO | - | yes |
| A1.S05.S01 | 946 | 49 | 18, 31, 39, 41 | 70, 137 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 N8 E1 E2 E3 E5 E6 E7 E8 E9 E10 E11 E12 E13 E14 E15 E16 E17 E18 E19 E20 (31) | 60 s / at a fire | NO | ES.<input>__SLOPE_2m | yes |
| A1.S05.S01.endtoend_off | 947 | 49 | 18, 31, 39, 41 | 70, 137 | E1 E2 (2) | 60 s / at a fire | NO | - | yes |
| A1.S05.S02 | 948 | 50 | 18, 31, 39 | 71, 137 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 N8 E1 E2 E3 E5 E6 E7 E10 E11 E13 E14 E15 E17 (24) | 60 s / at a fire | NO | ES.<input>__SLOPE_5m | yes |
| A1.S05.S02.endtoend_off | 949 | 50 | 18, 31, 39 | 71, 137 | N4 E1 E2 E3 E11 (5) | 60 s / at a fire | NO | - | yes |
| A1.S05.S03 | 950 | 51 | 18, 31, 41 | 72, 137 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 E1 E2 E3 E4 E5 E6 E11 E17 (19) | 60 s / at a fire | NO | ES.<input>__SLOPE_15m | yes |
| A1.S05.S03.endtoend_off | 951 | 51 | 18, 31, 41 | 72, 137 | N4 E1 E4 (3) | 60 s / at a fire | NO | - | yes |
| A1.S05.S04 | 952 | 52 | 18, 31, 41 | 73, 137 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 E1 E2 E3 E4 E5 E6 E11 E12 E16 E17 E18 (22) | 60 s / at a fire | NO | ES.<input>__SLOPE_60m | yes |
| A1.S05.S04.endtoend_off | 953 | 52 | 18, 31, 41 | 73, 137 | N4 E1 E5 (3) | 60 s / at a fire | NO | - | yes |
| A1.S06.S01 | 954 | 49 | 18, 31, 39, 41 | 70, 137 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 N8 E1 E2 E3 E5 E6 E7 E8 E9 E10 E11 E12 E13 E14 E15 E16 E17 E18 E19 E20 (31) | 60 s / at a fire | NO | ES.<input>__SLOPE_2m | yes |
| A1.S06.S01.endtoend_off | 955 | 49 | 18, 31, 39, 41 | 70, 137 | E1 E2 (2) | 60 s / at a fire | NO | - | yes |
| A1.S06.S02 | 956 | 50 | 18, 31, 39 | 71, 137 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 N8 E1 E2 E3 E5 E6 E7 E10 E11 E13 E14 E15 E17 (24) | 60 s / at a fire | NO | ES.<input>__SLOPE_5m | yes |
| A1.S06.S02.endtoend_off | 957 | 50 | 18, 31, 39 | 71, 137 | N4 E1 E2 E3 E11 (5) | 60 s / at a fire | NO | - | yes |
| A1.S06.S03 | 958 | 51 | 18, 31, 41 | 72, 137 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 E1 E2 E3 E4 E5 E6 E11 E17 (19) | 60 s / at a fire | NO | ES.<input>__SLOPE_15m | yes |
| A1.S06.S03.endtoend_off | 959 | 51 | 18, 31, 41 | 72, 137 | N4 E1 E4 (3) | 60 s / at a fire | NO | - | yes |
| A1.S06.S04 | 960 | 52 | 18, 31, 41 | 73, 137 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 E1 E2 E3 E4 E5 E6 E11 E12 E16 E17 E18 (22) | 60 s / at a fire | NO | ES.<input>__SLOPE_60m | yes |
| A1.S06.S04.endtoend_off | 961 | 52 | 18, 31, 41 | 73, 137 | N4 E1 E5 (3) | 60 s / at a fire | NO | - | yes |
| A1.S12.S01 | 962 | 49 | 18, 31, 39, 41 | 70, 137 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 N8 E1 E2 E3 E5 E6 E7 E8 E9 E10 E11 E12 E13 E14 E15 E16 E17 E18 E19 E20 (31) | 60 s / at a fire | NO | ES.<input>__SLOPE_2m | yes |
| A1.S12.S01.endtoend_off | 963 | 49 | 18, 31, 39, 41 | 70, 137 | E1 E2 (2) | 60 s / at a fire | NO | - | yes |
| A1.S12.S02 | 964 | 50 | 18, 31, 39 | 71, 137 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 N8 E1 E2 E3 E5 E6 E7 E10 E11 E13 E14 E15 E17 (24) | 60 s / at a fire | NO | ES.<input>__SLOPE_5m | yes |
| A1.S12.S02.endtoend_off | 965 | 50 | 18, 31, 39 | 71, 137 | N4 E1 E2 E3 E11 (5) | 60 s / at a fire | NO | - | yes |
| A1.S12.S03 | 966 | 51 | 18, 31, 41 | 72, 137 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 E1 E2 E3 E4 E5 E6 E11 E17 (19) | 60 s / at a fire | NO | ES.<input>__SLOPE_15m | yes |
| A1.S12.S03.endtoend_off | 967 | 51 | 18, 31, 41 | 72, 137 | N4 E1 E4 (3) | 60 s / at a fire | NO | - | yes |
| A1.S12.S04 | 968 | 52 | 18, 31, 41 | 73, 137 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 E1 E2 E3 E4 E5 E6 E11 E12 E16 E17 E18 (22) | 60 s / at a fire | NO | ES.<input>__SLOPE_60m | yes |
| A1.S12.S04.endtoend_off | 969 | 52 | 18, 31, 41 | 73, 137 | N4 E1 E5 (3) | 60 s / at a fire | NO | - | yes |
| A1.S13.S01 | 970 | 49 | 18, 31, 39, 41 | 70, 137 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 N8 E1 E2 E3 E5 E6 E7 E8 E9 E10 E11 E12 E13 E14 E15 E16 E17 E18 E19 E20 (31) | 60 s / at a fire | NO | ES.<input>__SLOPE_2m | yes |
| A1.S13.S01.endtoend_off | 971 | 49 | 18, 31, 39, 41 | 70, 137 | E1 E2 (2) | 60 s / at a fire | NO | - | yes |
| A1.S13.S02 | 972 | 50 | 18, 31, 39 | 71, 137 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 N8 E1 E2 E3 E5 E6 E7 E10 E11 E13 E14 E15 E17 (24) | 60 s / at a fire | NO | ES.<input>__SLOPE_5m | yes |
| A1.S13.S02.endtoend_off | 973 | 50 | 18, 31, 39 | 71, 137 | N4 E1 E2 E3 E11 (5) | 60 s / at a fire | NO | - | yes |
| A1.S13.S03 | 974 | 51 | 18, 31, 41 | 72, 137 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 E1 E2 E3 E4 E5 E6 E11 E17 (19) | 60 s / at a fire | NO | ES.<input>__SLOPE_15m | yes |
| A1.S13.S03.endtoend_off | 975 | 51 | 18, 31, 41 | 72, 137 | N4 E1 E4 (3) | 60 s / at a fire | NO | - | yes |
| A1.S13.S04 | 976 | 52 | 18, 31, 41 | 73, 137 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 E1 E2 E3 E4 E5 E6 E11 E12 E16 E17 E18 (22) | 60 s / at a fire | NO | ES.<input>__SLOPE_60m | yes |
| A1.S13.S04.endtoend_off | 977 | 52 | 18, 31, 41 | 73, 137 | N4 E1 E5 (3) | 60 s / at a fire | NO | - | yes |

Notes, each with its source:
- 64 of the 64 register names are built on 21 Jul.
- 64 names are built at the fires only, one row per fire (ruling 4 A of the same file: the shapes in the built days at the fires only), where the register's clock_needed says 60 s: A1.S01.S01, A1.S01.S01.endtoend_off, A1.S01.S02, A1.S01.S02.endtoend_off, A1.S01.S03, A1.S01.S03.endtoend_off, A1.S01.S04, A1.S01.S04.endtoend_off, A1.S02.S01, A1.S02.S01.endtoend_off, A1.S02.S02, A1.S02.S02.endtoend_off and 52 more (the table).
- Fifths NO (register column fifths): 64 names: A1.S01.S01, A1.S01.S01.endtoend_off, A1.S01.S02, A1.S01.S02.endtoend_off, A1.S01.S03, A1.S01.S03.endtoend_off, A1.S01.S04, A1.S01.S04.endtoend_off, A1.S02.S01, A1.S02.S01.endtoend_off, A1.S02.S02, A1.S02.S02.endtoend_off and 52 more (the table).
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 58 to 100)

- Part 2's headings: **Inputs** line 60; **Outputs** line 79.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_SHAPE_SLOPE_v2.py): prod_SHAPE_SLOPE_v1 (NOT the edition in force: prod_SHAPE_SLOPE_v2.py); prod_stamper_v2.
- Its driver work_DB2/drivers_v3/drive_db2_ruled_v1.py (sha16 on disk 193b740d31eebcd5) names: no producer code.
- Code of code/ it imports: l0b_fire_form_v1.py ddabd763d8519738, prod_SHAPE_SLOPE_v1.py 505ef3d641d8b12d, prod_stamper_v2.py 3dbca3dc161f813a.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/SHAPE_SLOPE.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 6881 | - |
| driver | drive_db2_ruled_v1.py | 193b740d31eebcd5 |
| driver | day_build_v25.py | be9535529946ec83 |
| edition | prod_SHAPE_SLOPE_v2.py | 5052471c53405c1e |
| settings | - | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 58 to 100)

- Part 2's output lines: **Outputs** line 79.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): SHAPE_SLOPE.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/SHAPE_SLOPE.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/SHAPE_SLOPE.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/SHAPE_SLOPE.manifest.tsv of each day folder: 3,486,400 rows, 64 names, 51 coins on 20260720; 3,485,248 rows, 64 names, 52 coins on 20260721; 12,192 rows, 64 names, 31 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming SHAPE_SLOPE: 189, 213, 276, 421, 422, 428, 632, 633, 634.

## 5. How it is computed (card part 3, lines 101 to 138)

- Part 3's headings: **Source.** line 103; **Processing.** line 105; **OPEN choices** line 122.
- In the code: 1 lines marked '# M:' (1 different names) in code/prod_SHAPE_SLOPE_v2.py (grep).
- Lines of the card holding the word OPEN: 10, 94, 107, 108, 110, 111, 112, 114, 118, 119, 122.

## 6. Edge cases (card part 4, lines 139 to 195; registers/EDGES_SHAPE_SLOPE_V3.tsv 0b2bfa95afb76612)

- 32 cases in EDGES_SHAPE_SLOPE_V3.tsv: 12 shared input cases (N ids) and 20 own cases (E ids).
- Part 4's headings: **Shared input cases** line 143; **The shape's own cases:** line 160.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 196 to 270)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 200 | "each case planted as raw liquidation files (plant_A1_v1.py) and read through A1's day() and at(), or as a series, then through prod_SHAPE_SLOPE_v1 (prove_SHAPE_SLOPE_v1.py) / every setting the case is" |
| T2 Two readings | 201 | "each case through the independent reading (oracle_SHAPE_SLOPE_v1.py, on oracle_A1_v1.a1() for the input), checked by edges_check_shape_v1.py (edges_check_v10.py with one change: it sorts the case ids " |
| T3 Real day | 202 | "17 Sep 2026: the 8 test inputs (A1's day rows of 17 and 16 Sep), every coin and the market, every setting and variant at every minute end / every row equals the reading's recompute on the same rows, w" |
| T4 Stamps and empties | 203 | "every row of T3 through stamp_rows / the 8 stamps filled; empty never 0; known_at never after as_of; the stamper refuses a value beside a reason and a known_at after as_of" |
| T5 Same bytes | 204 | "day() run twice on the same rows / the same hash" |
| T6 Levels | 205 | "from T3 / the scale per input written into part 1 (not run in edition 1)" |
| Breaks | 206 | "one rule of the producer changed in memory (prove_SHAPE_SLOPE_v1.py --break) / every break fails some case" |
| T2 | 245 | "edges_check_v14 --producer SHAPE_SLOPE --tag SHAPE_SLOPE --card ../registers/CARD_SHAPE_SLOPE_V4.md --selftest, job 6666 / in hb/FID.txt and the package return" |
| T1 | 246 | "work_FID/pair_fid_v4.py (4c3166c2f8672e38), job 6636: case E19 through prod_SHAPE_SLOPE_v2 (P1 one fid per row, the planted fire's; P2 the two fires' rows equal but the fid; P3 the flags = join(the pr" |
| T3 20260917 | 248 | "job 6625 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 12192 rows equal but the flag, " |
| T3 20260720 | 249 | "job 6626 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 7360 rows equal but the flag, t" |
| T4 20260917 | 250 | "job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files / 12192 rows stamped, 0 refused, 0 without a fid: PASS" |
| T4 20260720 | 251 | "job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files / 7360 rows stamped, 0 refused, 0 without a fid: PASS" |
| T5 20260917 | 252 | "day() hash in job 6625, against the recorded T5 / 636b8f372f3cfa62 EQUAL (recorded 636b8f372f3cfa62); the written text c09409ee1e6951d2 (the rebuild must give the same text)" |
| T5 20260720 | 253 | "day() hash in job 6626, against the recorded T5 / a65082ecd93e0564 NO_T5 (recorded None); the written text 50f4c6c564cb5653 (the rebuild must give the same text)" |
| T2 | 260 | "edges_check_v14 --producer SHAPE_SLOPE --tag SHAPE_SLOPE --card ../registers/CARD_SHAPE_SLOPE_V5.md --selftest, job 6802 / in hb/SH2.txt and the package return (run on this file)" |
| T1 new case | 261 | "work_SH2/t1_sh2_v1.py (61fa64b3413f3926), job 6790: case E20 planted by the prover, through prod_SHAPE_SLOPE_v2 (day(), at(), fire_row()) and sh2_common_v1.assemble (S1 to S5) / T1 SH2 SHAPE_SLOPE E20" |
| T1 counted cases | 262 | "work_SH2/t1old_sh2_v1.py (e3e9a0690867c5c0), job 6790: every case of EDGES_SHAPE_SLOPE_V3 but E19 and E20 (their own tools), through the prover's one() on prod_SHAPE_SLOPE_v1 (edition 2's day() and at" |
| T1 fire id case | 263 | "work_FID/pair_fid_v4.py (4c3166c2f8672e38), job 6790: case E19 on EDGES_SHAPE_SLOPE_V3 / T1 FID SHAPE_SLOPE E19: PASS (0 faults, 2.5 s); BREAK FB1 (the fid left out): 40 failures: CAUGHT; BREAK FB2 (t" |
| T3 20260917 | 264 | "job 6780: work_SH2/drive_sh2_SHAPE_SLOPE_v1.py into a scratch root (its proof before the write), then work_SH2/t3_sh2_v2.py (4f6b81c539c5a771, written apart: the reading through the prover's own T3 co" |
| T3 20260720 | 265 | "job 6779: work_SH2/drive_sh2_SHAPE_SLOPE_v1.py into a scratch root (its proof before the write), then work_SH2/t3_sh2_v2.py (4f6b81c539c5a771, written apart: the reading through the prover's own T3 co" |
| T4 | 266 | "the T3 jobs: every row of the written file through the producer's stamp_rows (the driver's P5 before the write, the checker's T4 on the file) / 17 Sep: 3352992 rows stamped, 0 bad; 20 Jul: 3486400 row" |
| T5 | 267 | "the driver's P2 (day() of each input hashed as the tests hash it) and P4 (the whole day again from the start, hashed in the writer's order) / 17 Sep computed 636b8f372f3cfa62, recorded 636b8f372f3cfa6" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/check_file_SH1_v1.py | NOT IN code/ | 234 |
| code/drive_sh2_SHAPE_SLOPE_v1.py | NOT IN code/ | 264, 265 |
| code/edges_check_shape_v1.py | 8bd9a23c6b4ad5c0 | 201, 210 |
| code/edges_check_v10.py | d6b578d2a0a39f88 | 201, 210 |
| code/l0b_write_v1.py | 6f2f1dbd37ef68f7 | 234 |
| code/oracle_SHAPE_SLOPE_v1.py | d862a086b7f798d5 | 201 |
| code/pair_fid_v4.py | NOT IN code/ | 246, 263 |
| code/plant_A1_v1.py | fb6b84d03c5897af | 200 |
| code/prod_A1_v2.py | c9f813ba60f4ac20 | 264, 265 |
| code/prove_SHAPE_SLOPE_v1.py | 128a6a2b3cce8e16 | 200, 206 |
| code/sh1_common_v1.py | NOT IN code/ | 234 |
| code/t1_sh2_v1.py | NOT IN code/ | 261 |
| code/t1old_sh2_v1.py | NOT IN code/ | 262 |
| code/t3_fid_v4.py | NOT IN code/ | 248, 249 |
| code/t3_sh2_v2.py | NOT IN code/ | 264, 265 |
| code/t4_fid_v1.py | NOT IN code/ | 250, 251 |
| work_FID/pair_fid_v4.py | 4c3166c2f8672e38 | 246, 263 |
| work_FID/t3_fid_v4.py | c2a7c0c58c341f06 | 248, 249 |
| work_FID/t4_fid_v1.py | b32c2f67d5eafa11 | 250, 251 |
| work_SH1/RECORDED_T5_SHAPES_20260917.tsv | a26ec0912e7b3588 | 219 |
| work_SH1/drive_l0b_SHAPE_SLOPE.py | 37071b72acdf0133 | 234 |
| work_SH2/REPORT_SH2_V1.md | 55d8063dabf5e09c | 268 |
| work_SH2/drive_sh2_SHAPE_SLOPE_v1.py | 8ea4bc6d633d83a5 | 264, 265 |
| work_SH2/t1_sh2_v1.py | 61fa64b3413f3926 | 261 |
| work_SH2/t1old_sh2_v1.py | e3e9a0690867c5c0 | 262 |
| work_SH2/t3_sh2_v2.py | 4f6b81c539c5a771 | 264, 265 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 6297 | orch1_20260817/runner/Q_FAST/logs/6297_judge_l0b_SHAPE_SLOPE.log; orch1_20260817/runner/Q_FAST/logs/6297_judge_l0b_SHAPE_SLOPE.status | 219 |
| 6625 | orch1_20260817/runner/Q_V3/logs/6625_judge_FID_t3_SHAPE_SLOPE_20260917.status; orch1_20260817/runner/Q_V3/logs/6625_judge_FID_t3_SHAPE_SLOPE_20260917.log | 248, 252 |
| 6626 | orch1_20260817/runner/Q_FAST/logs/6626_judge_FID_t3_SHAPE_SLOPE_20260720.status; orch1_20260817/runner/Q_FAST/logs/6626_judge_FID_t3_SHAPE_SLOPE_20260720.log | 249, 253 |
| 6636 | orch1_20260817/runner/Q_V3/logs/6636_judge_FID_t1_pairs.status; orch1_20260817/runner/Q_V3/logs/6636_judge_FID_t1_pairs.log | 246, 247 |
| 6659 | orch1_20260817/runner/Q_BUILD/logs/6659_judge_FID_t3tp_t4.status; orch1_20260817/runner/Q_BUILD/logs/6659_judge_FID_t3tp_t4.log | 250, 251 |
| 6666 | orch1_20260817/runner/Q_HEAVY/logs/6666_judge_FID_t2_cards.status; orch1_20260817/runner/Q_HEAVY/logs/6666_judge_FID_t2_cards.log | 245 |
| 6779 | orch1_20260817/runner/Q_V3/logs/6779_judge_SH2_t3_SHAPE_SLOPE_20260720.log; orch1_20260817/runner/Q_V3/logs/6779_judge_SH2_t3_SHAPE_SLOPE_20260720.status | 265, 268 |
| 6780 | orch1_20260817/runner/Q_JUDGE/logs/6780_judge_SH2_t3_SHAPE_SLOPE_20260917.status; orch1_20260817/runner/Q_JUDGE/logs/6780_judge_SH2_t3_SHAPE_SLOPE_20260917.log | 264 |
| 6790 | orch1_20260817/runner/Q_BUILD/logs/6790_judge_SH2_t1_shapes.status; orch1_20260817/runner/Q_BUILD/logs/6790_judge_SH2_t1_shapes.log | 261, 262, 263 |
| 6802 | orch1_20260817/runner/Q_JUDGE/logs/6802_judge_SH2_t2_cards.status; orch1_20260817/runner/Q_JUDGE/logs/6802_judge_SH2_t2_cards.log | 260 |

Heartbeat lines named: hb/FID.txt, hb/SH2.txt.

## 8. Interfaces: who reads SHAPE_SLOPE, and how

| reader | what it reads | how | source |
|---|---|---|---|
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming SHAPE_SLOPE: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- No producer edition in force, driver or V23 needs column reads SHAPE_SLOPE: no producer reads it today.
- The engine: no file ARC read records the engine reading SHAPE_SLOPE's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). SHAPE_SLOPE's driver: work_DB2/drivers_v3/drive_db2_ruled_v1.py 193b740d31eebcd5, arguments 'registers/RULED_FIRES_V2.tsv 38f741a3a12a2d28 module ${DATA_DRIVE}/judge_scra', packs style script, MEM 3,200 MB (V23 row SHAPE_SLOPE).
- The editions of SHAPE_SLOPE in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_SHAPE_SLOPE_v1.py | 505ef3d641d8b12d | 2026-10-04T20:52:07Z | older |
| code/prod_SHAPE_SLOPE_v2.py | 5052471c53405c1e | 2026-10-05T13:29:01Z | in force (V23) |

- The days, from each day folder's parts/SHAPE_SLOPE.manifest.tsv (read 2026-10-06T10:35:56Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | SHAPE_SLOPE.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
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
| 20260720 | 20260720_r3 | prod_SHAPE_SLOPE_v2.py | 3,486,400 | 51 | ac9958a5b3e54a55 | a65082ecd93e0564 | NO_T5 | 2026-10-05T18:21:07Z | yes |
| 20260721 | 20260721_r5 | prod_SHAPE_SLOPE_v2.py | 3,485,248 | 52 | caa34d0d3f97001e | 5b8fe2be1154c4b9 | NO_T5 | 2026-10-05T21:09:18Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_SHAPE_SLOPE_v2.py | 12,192 | 31 | 6e1be6848458b563 | 636b8f372f3cfa62 | EQUAL | 2026-10-05T14:33:28Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. SHAPE_SLOPE's baseline rows (what the push check will read)

The rows SHAPE_SLOPE gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| SHAPE_SLOPE architecture V1 | registers/ARCH_SHAPE_SLOPE_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | SHAPE_SLOPE's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing SHAPE_SLOPE | the registers it names | - | - |
| SHAPE_SLOPE card V5 | registers/CARD_SHAPE_SLOPE_V5.md | feafa3d03c3a2144 | 2026-10-05T18:16:10Z | T2 (edges_check_v14 --card) | card part 5 | SHAPE_SLOPE's definition, five parts | before reading or changing SHAPE_SLOPE | - | - | - |
| SHAPE_SLOPE settings V1 | registers/SETTINGS_SHAPE_SLOPE_V1.tsv | 816b94dca7b3e259 | 2026-10-04T20:52:07Z | T1, T2 | card part 5 | the settings as data | read by the tests | - | - | - |
| SHAPE_SLOPE edges V3 | registers/EDGES_SHAPE_SLOPE_V3.tsv | 0b2bfa95afb76612 | 2026-10-05T17:53:29Z | T2 | card part 5 | the 32 edge cases as data | T1 and T2 | - | - | - |
| SHAPE_SLOPE oracle_SHAPE_SLOPE_v1.py | code/oracle_SHAPE_SLOPE_v1.py | d862a086b7f798d5 | 2026-10-04T20:52:07Z | named in card part 5 | card part 5, lines 201 | oracle_SHAPE_SLOPE_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 3 (test): THE INDEPENDENT READING OF CARD_SHAPE_ | the tests of card part 5 | - | - | - |
| SHAPE_SLOPE prod_SHAPE_SLOPE_v1.py | code/prod_SHAPE_SLOPE_v1.py | 505ef3d641d8b12d | 2026-10-04T20:52:07Z | - | - | prod_SHAPE_SLOPE_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF SHAPE_SLOPE, written fr | history; never for a new build | - | - | - |
| SHAPE_SLOPE prod_SHAPE_SLOPE_v2.py | code/prod_SHAPE_SLOPE_v2.py | 5052471c53405c1e | 2026-10-05T13:29:01Z | T1 to T5 (card part 5) | card part 5, lines 196 on | prod_SHAPE_SLOPE_v2.py (FID, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_SHAPE_SLOPE_v1.py 505e | the edition in force (L0B_EDITIONS_V23) | - | - | l0b_fire_form_v1, prod_SHAPE_SLOPE_v1, prod_stamper_v2 |
| SHAPE_SLOPE prove_SHAPE_SLOPE_v1.py | code/prove_SHAPE_SLOPE_v1.py | 128a6a2b3cce8e16 | 2026-10-04T20:52:07Z | named in card part 5 | card part 5, lines 200, 206 | prove_SHAPE_SLOPE_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 3 (test) of SHAPE_SLOPE, a copy of prove_A1_v2.py | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v3/drive_db2_ruled_v1.py 193b740d31eebcd5; work_FID/pair_fid_v4.py 4c3166c2f8672e38; work_FID/t3_fid_v4.py c2a7c0c58c341f06; work_FID/t4_fid_v1.py b32c2f67d5eafa11; work_SH1/RECORDED_T5_SHAPES_20260917.tsv a26ec0912e7b3588; work_SH1/drive_l0b_SHAPE_SLOPE.py 37071b72acdf0133; work_SH2/REPORT_SH2_V1.md 55d8063dabf5e09c; work_SH2/drive_sh2_SHAPE_SLOPE_v1.py 8ea4bc6d633d83a5; work_SH2/t1_sh2_v1.py 61fa64b3413f3926; work_SH2/t1old_sh2_v1.py e3e9a0690867c5c0; work_SH2/t3_sh2_v2.py 4f6b81c539c5a771.
The shared pieces it runs on get their rows in the unit's SHARED table: code/l0b_fire_form_v1.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of SHAPE_SLOPE (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 174 (2026-10-07T19:08:41Z, INSTALL): prod_SHAPE_SLOPE_v4.py fcccd41926fbbd7a; driver ${DATA_DRIVE}/judge_scratch/work_DB2/drivers_v3/drive_db2_ruled_v1.py 193b740d31eebcd5; card CARD_SHAPE_SLOPE_V7.md 65e54e80649e8571; status IN.

### 11a. Every installed row of SHAPE_SLOPE, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 47 | 2026-10-07T00:39:53Z | SEED | prod_SHAPE_SLOPE_v4.py | fcccd41926fbbd7a | drive_db2_ruled_v1.py | 193b740d31eebcd5 | CARD_SHAPE_SLOPE_V7.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V12: SH2 minute rows plus fire rows (cards CARD_SHAPE_SLOPE_V5), through drive_db2_ruled_v1 module mode; V7: its own packs; V10: RULED_FIRES_V2 (21 Jul 100) |
| 112 | 2026-10-07T13:20:21Z | INSTALL | prod_SHAPE_SLOPE_v4.py | fcccd41926fbbd7a | drive_db2_ruled_v1.py | 193b740d31eebcd5 | CARD_SHAPE_SLOPE_V7.md | IN | INSTALL PASS SHAPE_SLOPE prod_SHAPE_SLOPE_v4.py fcccd41926fbbd7a jobs 8645; card CARD_SHAPE_SLOPE_V7.md 65e54e80649e8571 | A1E SPEED: 21 Jul r7 member was 172.8 s, cpu 311.3, peak 2588 MB; job 8898 on 21 Jul: 19.0 s wall, cpu 18.6, peak 2333 MB; T5 bodies EQUAL on 20 Jul r7 and 21 Jul r7 (the banner differs only by the writer: the test wrote with l0b_write_v1, the build writes with v2); needs PREP_SHAPE (its cache of D  ... |
| 174 | 2026-10-07T19:08:41Z | INSTALL | prod_SHAPE_SLOPE_v4.py | fcccd41926fbbd7a | drive_db2_ruled_v1.py | 193b740d31eebcd5 | CARD_SHAPE_SLOPE_V7.md | IN | INSTALL PASS SHAPE_SLOPE prod_SHAPE_SLOPE_v4.py fcccd41926fbbd7a jobs 8645; card CARD_SHAPE_SLOPE_V7.md 65e54e80649e8571 | JUDGE 7 Oct 2026 (FOR ALL): argv register RULED_FIRES_V2 38f741a3a12a2d28 -> RULED_FIRES_V3 58c2bde8d2e8fd5d (every day 22 Jul to 19 Sep ruled, job 9425); nothing else changed (row 112) |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_SHAPE_SLOPE_v1.py | 505ef3d641d8b12d | never | prod_SHAPE_SLOPE_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF SHAPE_SLOPE, written from its card |
| prod_SHAPE_SLOPE_v2.py | 5052471c53405c1e | never | prod_SHAPE_SLOPE_v2.py (FID, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_SHAPE_SLOPE_v1.py 505ef3d641d8b12d, imported |
| prod_SHAPE_SLOPE_v3.py | b2b15fbe5e6911c3 | never | prod_SHAPE_SLOPE_v3.py (A1E for the JUDGE, 6 Oct 2026, board gE; FOR A1E 21:52:59Z: one SHAPE chain fix, import-only). PAPER F258. EDITION 3 (the core) = edition 1 (prod_SHAPE_SLOPE_v1.py 505ef3d641d8b12d) with ONLY its input layer |
| prod_SHAPE_SLOPE_v4.py | fcccd41926fbbd7a | 47, 112, 174 | prod_SHAPE_SLOPE_v4.py (A1E for the JUDGE, 6 Oct 2026, board gE; FOR A1E 21:52:59Z: one SHAPE chain fix, import-only). PAPER F258. EDITION 4 (the wrapper) = edition 2 (prod_SHAPE_SLOPE_v2.py 5052471c53405c1e) with ONLY its core |

A new edition of SHAPE_SLOPE adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
