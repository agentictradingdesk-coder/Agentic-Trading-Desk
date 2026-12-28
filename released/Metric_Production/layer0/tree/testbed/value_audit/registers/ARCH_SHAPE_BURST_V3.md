# SHAPE_BURST SHAPE_BURST: the architecture document (edition 3)

Edition 3 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_SHAPE_BURST_V2.md 83d4a804b5d085e2 with ONLY section 11 added (every edition of SHAPE_BURST, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

Edition 2 (A1E for the JUDGE, 6 Oct 2026, board gE; FOR A1E 21:52:59Z) = ARCH_SHAPE_BURST_V1.md (4ff7868beeb27df6, ARC) with a new section 0 naming the import-only edition and, beside it, the rebuild's seed edition; everything after it is edition 1 of this document, unchanged: its card line numbers are those of registers/CARD_SHAPE_BURST_V4.md; registers/CARD_SHAPE_BURST_V6.md holds those lines 4 lines lower from line 3 (its lines 3 to 6 are the edition lines of this edition and of the one before), with each edition's tests appended at its end.

## 0. In force (the edition installed by day_build_v37 --install; registers/PRODUCER_EDITIONS.tsv row SHAPE_BURST)

| piece | file | sha16 |
|---|---|---|
| card (edition 6, 276 lines) | registers/CARD_SHAPE_BURST_V6.md | f693514f5e9e47f5 |
| settings | registers/SETTINGS_SHAPE_BURST_V1.tsv | 14d949c1a9074a5f |
| edge cases (35) | registers/EDGES_SHAPE_BURST_V4.tsv | 53a3660f5f301743 |
| producer (the wrapper) | code/prod_SHAPE_BURST_v4.py | 7f455b35ef28304a |
| its core | code/prod_SHAPE_BURST_v3.py | c99617178421c46b |
| the input layer | code/prod_SHAPE_INPUT_v3.py (A1 through the loader, at the minute ends) | dabaccb2c2a437b9 |
| A1 | loaded through code/edition_loader_v1.py | 175ef84d1e97c41a |
| prover (the build's P3 reading and digest) | code/prove_SHAPE_BURST_v3.py | 6f181abab0dd54bc |
| day driver | work_DB2/drivers_v3/drive_db2_ruled_v1.py, module work_A1E/sh1_common_fid_v5.py 2c33ef2a6edcd561, chain work_A1E/sh2_common_v4.py 1b9fa40d1737ae35, driver work_A1E/drive_sh2_SHAPE_BURST_v4.py | 5788feb8792b4d7a |
| pass record | registers/CARD_SHAPE_BURST_V6.md line 275: INSTALL PASS SHAPE_BURST prod_SHAPE_BURST_v4.py 7f455b35ef28304a IMPORT FAST PATH PASS jobs 8645 | job 8645 exit 0 |
| the rebuild's seed edition (E1R's READY row, work_E1R/E1_ROWS_V10.tsv; installed by --install-seed before this one) | code/prod_SHAPE_BURST_v2.py | ac704ff9a45711fe |

MEM 4900 MB as in force (E1R row SHAPE_BURST); job 8645 ran the 5 kinds of a day in turn with A1 edition 5 inside, peak 3,314 MB.


ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.

## 0 (edition 1 of this document). In force then (registers/L0B_EDITIONS_V23.tsv 1ebab7f340067d30, row SHAPE_BURST)

| piece | file | sha16 |
|---|---|---|
| card (edition 4, 249 lines) | registers/CARD_SHAPE_BURST_V4.md | 251205d4c1f45e60 |
| settings | none named by V23 (the newest in registers/: SETTINGS_SHAPE_BURST_V1.tsv) | 14d949c1a9074a5f |
| edge cases (35) | registers/EDGES_SHAPE_BURST_V3.tsv | 5521c0659dbdf96f |
| producer | code/prod_SHAPE_BURST_v2.py | ac704ff9a45711fe |
| the list of its names (120) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 770 to 889 | f0d591017d6df718 |
| day driver | work_DB2/drivers_v3/drive_db2_ruled_v1.py | 193b740d31eebcd5 |

Kind above, needs -, status IN, MEM 4,900 MB, 327 s on 20 Jul (V23 row SHAPE_BURST: kind, needs, status, mem_mb, seconds_20jul).

Edition history: card lines 8.

## 1. What it is (card part 1, lines 12 to 61)

| question | card lines |
|---|---|
| What it is | 14 to 15 |
| What it is used for | 16 to 17 |
| How to read it | 18 to 24 |
| Who reads it today, and by what rule | 25 to 30 |
| Who reads the built day (edition 4, SH2: every reader checked) | 31 to 32 |
| The five decisions | 33 to 42 |
| The settings | 43 to 59 |
| The scale and the limits | 60 to 61 |

## 2. The metrics: 120 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 76 to 115). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_SHAPE_BURST_V3.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/SHAPE_BURST.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| A1.S01.S01 | 770 | 47 | 16, 29, 37, 39 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E3 E4 E9 E10 E12 E17 E18 E19 E20 E21 E22 E23 (24) | 60 s / at a fire | NO | ES.<input>__BURST | yes |
| A1.S01.S01.with_newest_off | 771 | 47 | 16, 29, 37, 39 | 64, 67, 69, 114 | E1 (1) | 60 s / at a fire | NO | - | yes |
| A1.S01.S02 | 772 | 48 | 16, 29, 37, 39 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 N8 E1 E2 E3 E4 E5 E9 E10 E11 E12 E13 E14 E15 E16 E17 E18 E19 (28) | 60 s / at a fire | NO | ES.<input>__BURST_2m | yes |
| A1.S01.S02.with_newest_off | 773 | 48 | 16, 29, 37, 39 | 64, 67, 69, 114 | N5 E1 E2 E5 E9 (5) | 60 s / at a fire | NO | - | yes |
| A1.S01.S03 | 774 | 49 | 16, 29, 37 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E4 E6 E10 E12 E14 (17) | 60 s / at a fire | NO | ES.<input>__BURST_5m | yes |
| A1.S01.S03.with_newest_off | 775 | 49 | 16, 29, 37 | 64, 67, 69, 114 | none (0) | 60 s / at a fire | NO | - | yes |
| A1.S01.S04 | 776 | 50 | 16, 29, 37 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E7 E10 E12 (15) | 60 s / at a fire | NO | ES.<input>__BURST_15m | yes |
| A1.S01.S04.with_newest_off | 777 | 50 | 16, 29, 37 | 64, 67, 69, 114 | none (0) | 60 s / at a fire | NO | - | yes |
| A1.S01.S05 | 778 | 51 | 16, 29, 37 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E8 E10 E12 E18 E20 (17) | 60 s / at a fire | NO | ES.<input>__BURST_60m | yes |
| A1.S01.S05.with_newest_off | 779 | 51 | 16, 29, 37 | 64, 67, 69, 114 | none (0) | 60 s / at a fire | NO | - | yes |
| A1.S01.S06 | 780 | 52 | 16, 29, 58 | 64, 67, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E3 E4 E9 E10 E12 E17 E20 (19) | 60 s / at a fire | NO | ES.<input>__burst_z_n | yes |
| A1.S01.S07 | 781 | 53 | 16, 29 | 67 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 E1 E2 E3 E4 E5 E9 E10 E12 E14 E15 E21 (22) | 60 s / at a fire | NO | ES.<input>__burst_z_2m_n | yes |
| A1.S01.S08 | 782 | 54 | 16, 29 | 67 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E4 E6 E10 E12 (16) | 60 s / at a fire | NO | ES.<input>__burst_z_5m_n | yes |
| A1.S01.S09 | 783 | 55 | 16, 29 | 67 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E7 E10 E12 (15) | 60 s / at a fire | NO | ES.<input>__burst_z_15m_n | yes |
| A1.S01.S10 | 784 | 56 | 16, 29 | 67 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E8 E10 E12 E20 (16) | 60 s / at a fire | NO | ES.<input>__burst_z_60m_n | yes |
| A1.S02.S01 | 785 | 47 | 16, 29, 37, 39 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E3 E4 E9 E10 E12 E17 E18 E19 E20 E21 E22 E23 (24) | 60 s / at a fire | NO | ES.<input>__BURST | yes |
| A1.S02.S01.with_newest_off | 786 | 47 | 16, 29, 37, 39 | 64, 67, 69, 114 | E1 (1) | 60 s / at a fire | NO | - | yes |
| A1.S02.S02 | 787 | 48 | 16, 29, 37, 39 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 N8 E1 E2 E3 E4 E5 E9 E10 E11 E12 E13 E14 E15 E16 E17 E18 E19 (28) | 60 s / at a fire | NO | ES.<input>__BURST_2m | yes |
| A1.S02.S02.with_newest_off | 788 | 48 | 16, 29, 37, 39 | 64, 67, 69, 114 | N5 E1 E2 E5 E9 (5) | 60 s / at a fire | NO | - | yes |
| A1.S02.S03 | 789 | 49 | 16, 29, 37 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E4 E6 E10 E12 E14 (17) | 60 s / at a fire | NO | ES.<input>__BURST_5m | yes |
| A1.S02.S03.with_newest_off | 790 | 49 | 16, 29, 37 | 64, 67, 69, 114 | none (0) | 60 s / at a fire | NO | - | yes |
| A1.S02.S04 | 791 | 50 | 16, 29, 37 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E7 E10 E12 (15) | 60 s / at a fire | NO | ES.<input>__BURST_15m | yes |
| A1.S02.S04.with_newest_off | 792 | 50 | 16, 29, 37 | 64, 67, 69, 114 | none (0) | 60 s / at a fire | NO | - | yes |
| A1.S02.S05 | 793 | 51 | 16, 29, 37 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E8 E10 E12 E18 E20 (17) | 60 s / at a fire | NO | ES.<input>__BURST_60m | yes |
| A1.S02.S05.with_newest_off | 794 | 51 | 16, 29, 37 | 64, 67, 69, 114 | none (0) | 60 s / at a fire | NO | - | yes |
| A1.S02.S06 | 795 | 52 | 16, 29, 58 | 64, 67, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E3 E4 E9 E10 E12 E17 E20 (19) | 60 s / at a fire | NO | ES.<input>__burst_z_n | yes |
| A1.S02.S07 | 796 | 53 | 16, 29 | 67 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 E1 E2 E3 E4 E5 E9 E10 E12 E14 E15 E21 (22) | 60 s / at a fire | NO | ES.<input>__burst_z_2m_n | yes |
| A1.S02.S08 | 797 | 54 | 16, 29 | 67 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E4 E6 E10 E12 (16) | 60 s / at a fire | NO | ES.<input>__burst_z_5m_n | yes |
| A1.S02.S09 | 798 | 55 | 16, 29 | 67 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E7 E10 E12 (15) | 60 s / at a fire | NO | ES.<input>__burst_z_15m_n | yes |
| A1.S02.S10 | 799 | 56 | 16, 29 | 67 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E8 E10 E12 E20 (16) | 60 s / at a fire | NO | ES.<input>__burst_z_60m_n | yes |
| A1.S03.S01 | 800 | 47 | 16, 29, 37, 39 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E3 E4 E9 E10 E12 E17 E18 E19 E20 E21 E22 E23 (24) | 60 s / at a fire | NO | ES.<input>__BURST | yes |
| A1.S03.S01.with_newest_off | 801 | 47 | 16, 29, 37, 39 | 64, 67, 69, 114 | E1 (1) | 60 s / at a fire | NO | - | yes |
| A1.S03.S02 | 802 | 48 | 16, 29, 37, 39 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 N8 E1 E2 E3 E4 E5 E9 E10 E11 E12 E13 E14 E15 E16 E17 E18 E19 (28) | 60 s / at a fire | NO | ES.<input>__BURST_2m | yes |
| A1.S03.S02.with_newest_off | 803 | 48 | 16, 29, 37, 39 | 64, 67, 69, 114 | N5 E1 E2 E5 E9 (5) | 60 s / at a fire | NO | - | yes |
| A1.S03.S03 | 804 | 49 | 16, 29, 37 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E4 E6 E10 E12 E14 (17) | 60 s / at a fire | NO | ES.<input>__BURST_5m | yes |
| A1.S03.S03.with_newest_off | 805 | 49 | 16, 29, 37 | 64, 67, 69, 114 | none (0) | 60 s / at a fire | NO | - | yes |
| A1.S03.S04 | 806 | 50 | 16, 29, 37 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E7 E10 E12 (15) | 60 s / at a fire | NO | ES.<input>__BURST_15m | yes |
| A1.S03.S04.with_newest_off | 807 | 50 | 16, 29, 37 | 64, 67, 69, 114 | none (0) | 60 s / at a fire | NO | - | yes |
| A1.S03.S05 | 808 | 51 | 16, 29, 37 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E8 E10 E12 E18 E20 (17) | 60 s / at a fire | NO | ES.<input>__BURST_60m | yes |
| A1.S03.S05.with_newest_off | 809 | 51 | 16, 29, 37 | 64, 67, 69, 114 | none (0) | 60 s / at a fire | NO | - | yes |
| A1.S03.S06 | 810 | 52 | 16, 29, 58 | 64, 67, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E3 E4 E9 E10 E12 E17 E20 (19) | 60 s / at a fire | NO | ES.<input>__burst_z_n | yes |
| A1.S03.S07 | 811 | 53 | 16, 29 | 67 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 E1 E2 E3 E4 E5 E9 E10 E12 E14 E15 E21 (22) | 60 s / at a fire | NO | ES.<input>__burst_z_2m_n | yes |
| A1.S03.S08 | 812 | 54 | 16, 29 | 67 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E4 E6 E10 E12 (16) | 60 s / at a fire | NO | ES.<input>__burst_z_5m_n | yes |
| A1.S03.S09 | 813 | 55 | 16, 29 | 67 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E7 E10 E12 (15) | 60 s / at a fire | NO | ES.<input>__burst_z_15m_n | yes |
| A1.S03.S10 | 814 | 56 | 16, 29 | 67 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E8 E10 E12 E20 (16) | 60 s / at a fire | NO | ES.<input>__burst_z_60m_n | yes |
| A1.S04.S01 | 815 | 47 | 16, 29, 37, 39 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E3 E4 E9 E10 E12 E17 E18 E19 E20 E21 E22 E23 (24) | 60 s / at a fire | NO | ES.<input>__BURST | yes |
| A1.S04.S01.with_newest_off | 816 | 47 | 16, 29, 37, 39 | 64, 67, 69, 114 | E1 (1) | 60 s / at a fire | NO | - | yes |
| A1.S04.S02 | 817 | 48 | 16, 29, 37, 39 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 N8 E1 E2 E3 E4 E5 E9 E10 E11 E12 E13 E14 E15 E16 E17 E18 E19 (28) | 60 s / at a fire | NO | ES.<input>__BURST_2m | yes |
| A1.S04.S02.with_newest_off | 818 | 48 | 16, 29, 37, 39 | 64, 67, 69, 114 | N5 E1 E2 E5 E9 (5) | 60 s / at a fire | NO | - | yes |
| A1.S04.S03 | 819 | 49 | 16, 29, 37 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E4 E6 E10 E12 E14 (17) | 60 s / at a fire | NO | ES.<input>__BURST_5m | yes |
| A1.S04.S03.with_newest_off | 820 | 49 | 16, 29, 37 | 64, 67, 69, 114 | none (0) | 60 s / at a fire | NO | - | yes |
| A1.S04.S04 | 821 | 50 | 16, 29, 37 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E7 E10 E12 (15) | 60 s / at a fire | NO | ES.<input>__BURST_15m | yes |
| A1.S04.S04.with_newest_off | 822 | 50 | 16, 29, 37 | 64, 67, 69, 114 | none (0) | 60 s / at a fire | NO | - | yes |
| A1.S04.S05 | 823 | 51 | 16, 29, 37 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E8 E10 E12 E18 E20 (17) | 60 s / at a fire | NO | ES.<input>__BURST_60m | yes |
| A1.S04.S05.with_newest_off | 824 | 51 | 16, 29, 37 | 64, 67, 69, 114 | none (0) | 60 s / at a fire | NO | - | yes |
| A1.S04.S06 | 825 | 52 | 16, 29, 58 | 64, 67, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E3 E4 E9 E10 E12 E17 E20 (19) | 60 s / at a fire | NO | ES.<input>__burst_z_n | yes |
| A1.S04.S07 | 826 | 53 | 16, 29 | 67 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 E1 E2 E3 E4 E5 E9 E10 E12 E14 E15 E21 (22) | 60 s / at a fire | NO | ES.<input>__burst_z_2m_n | yes |
| A1.S04.S08 | 827 | 54 | 16, 29 | 67 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E4 E6 E10 E12 (16) | 60 s / at a fire | NO | ES.<input>__burst_z_5m_n | yes |
| A1.S04.S09 | 828 | 55 | 16, 29 | 67 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E7 E10 E12 (15) | 60 s / at a fire | NO | ES.<input>__burst_z_15m_n | yes |
| A1.S04.S10 | 829 | 56 | 16, 29 | 67 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E8 E10 E12 E20 (16) | 60 s / at a fire | NO | ES.<input>__burst_z_60m_n | yes |
| A1.S05.S01 | 830 | 47 | 16, 29, 37, 39 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E3 E4 E9 E10 E12 E17 E18 E19 E20 E21 E22 E23 (24) | 60 s / at a fire | NO | ES.<input>__BURST | yes |
| A1.S05.S01.with_newest_off | 831 | 47 | 16, 29, 37, 39 | 64, 67, 69, 114 | E1 (1) | 60 s / at a fire | NO | - | yes |
| A1.S05.S02 | 832 | 48 | 16, 29, 37, 39 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 N8 E1 E2 E3 E4 E5 E9 E10 E11 E12 E13 E14 E15 E16 E17 E18 E19 (28) | 60 s / at a fire | NO | ES.<input>__BURST_2m | yes |
| A1.S05.S02.with_newest_off | 833 | 48 | 16, 29, 37, 39 | 64, 67, 69, 114 | N5 E1 E2 E5 E9 (5) | 60 s / at a fire | NO | - | yes |
| A1.S05.S03 | 834 | 49 | 16, 29, 37 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E4 E6 E10 E12 E14 (17) | 60 s / at a fire | NO | ES.<input>__BURST_5m | yes |
| A1.S05.S03.with_newest_off | 835 | 49 | 16, 29, 37 | 64, 67, 69, 114 | none (0) | 60 s / at a fire | NO | - | yes |
| A1.S05.S04 | 836 | 50 | 16, 29, 37 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E7 E10 E12 (15) | 60 s / at a fire | NO | ES.<input>__BURST_15m | yes |
| A1.S05.S04.with_newest_off | 837 | 50 | 16, 29, 37 | 64, 67, 69, 114 | none (0) | 60 s / at a fire | NO | - | yes |
| A1.S05.S05 | 838 | 51 | 16, 29, 37 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E8 E10 E12 E18 E20 (17) | 60 s / at a fire | NO | ES.<input>__BURST_60m | yes |
| A1.S05.S05.with_newest_off | 839 | 51 | 16, 29, 37 | 64, 67, 69, 114 | none (0) | 60 s / at a fire | NO | - | yes |
| A1.S05.S06 | 840 | 52 | 16, 29, 58 | 64, 67, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E3 E4 E9 E10 E12 E17 E20 (19) | 60 s / at a fire | NO | ES.<input>__burst_z_n | yes |
| A1.S05.S07 | 841 | 53 | 16, 29 | 67 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 E1 E2 E3 E4 E5 E9 E10 E12 E14 E15 E21 (22) | 60 s / at a fire | NO | ES.<input>__burst_z_2m_n | yes |
| A1.S05.S08 | 842 | 54 | 16, 29 | 67 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E4 E6 E10 E12 (16) | 60 s / at a fire | NO | ES.<input>__burst_z_5m_n | yes |
| A1.S05.S09 | 843 | 55 | 16, 29 | 67 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E7 E10 E12 (15) | 60 s / at a fire | NO | ES.<input>__burst_z_15m_n | yes |
| A1.S05.S10 | 844 | 56 | 16, 29 | 67 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E8 E10 E12 E20 (16) | 60 s / at a fire | NO | ES.<input>__burst_z_60m_n | yes |
| A1.S06.S01 | 845 | 47 | 16, 29, 37, 39 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E3 E4 E9 E10 E12 E17 E18 E19 E20 E21 E22 E23 (24) | 60 s / at a fire | NO | ES.<input>__BURST | yes |
| A1.S06.S01.with_newest_off | 846 | 47 | 16, 29, 37, 39 | 64, 67, 69, 114 | E1 (1) | 60 s / at a fire | NO | - | yes |
| A1.S06.S02 | 847 | 48 | 16, 29, 37, 39 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 N8 E1 E2 E3 E4 E5 E9 E10 E11 E12 E13 E14 E15 E16 E17 E18 E19 (28) | 60 s / at a fire | NO | ES.<input>__BURST_2m | yes |
| A1.S06.S02.with_newest_off | 848 | 48 | 16, 29, 37, 39 | 64, 67, 69, 114 | N5 E1 E2 E5 E9 (5) | 60 s / at a fire | NO | - | yes |
| A1.S06.S03 | 849 | 49 | 16, 29, 37 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E4 E6 E10 E12 E14 (17) | 60 s / at a fire | NO | ES.<input>__BURST_5m | yes |
| A1.S06.S03.with_newest_off | 850 | 49 | 16, 29, 37 | 64, 67, 69, 114 | none (0) | 60 s / at a fire | NO | - | yes |
| A1.S06.S04 | 851 | 50 | 16, 29, 37 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E7 E10 E12 (15) | 60 s / at a fire | NO | ES.<input>__BURST_15m | yes |
| A1.S06.S04.with_newest_off | 852 | 50 | 16, 29, 37 | 64, 67, 69, 114 | none (0) | 60 s / at a fire | NO | - | yes |
| A1.S06.S05 | 853 | 51 | 16, 29, 37 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E8 E10 E12 E18 E20 (17) | 60 s / at a fire | NO | ES.<input>__BURST_60m | yes |
| A1.S06.S05.with_newest_off | 854 | 51 | 16, 29, 37 | 64, 67, 69, 114 | none (0) | 60 s / at a fire | NO | - | yes |
| A1.S06.S06 | 855 | 52 | 16, 29, 58 | 64, 67, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E3 E4 E9 E10 E12 E17 E20 (19) | 60 s / at a fire | NO | ES.<input>__burst_z_n | yes |
| A1.S06.S07 | 856 | 53 | 16, 29 | 67 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 E1 E2 E3 E4 E5 E9 E10 E12 E14 E15 E21 (22) | 60 s / at a fire | NO | ES.<input>__burst_z_2m_n | yes |
| A1.S06.S08 | 857 | 54 | 16, 29 | 67 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E4 E6 E10 E12 (16) | 60 s / at a fire | NO | ES.<input>__burst_z_5m_n | yes |
| A1.S06.S09 | 858 | 55 | 16, 29 | 67 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E7 E10 E12 (15) | 60 s / at a fire | NO | ES.<input>__burst_z_15m_n | yes |
| A1.S06.S10 | 859 | 56 | 16, 29 | 67 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E8 E10 E12 E20 (16) | 60 s / at a fire | NO | ES.<input>__burst_z_60m_n | yes |
| A1.S12.S01 | 860 | 47 | 16, 29, 37, 39 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E3 E4 E9 E10 E12 E17 E18 E19 E20 E21 E22 E23 (24) | 60 s / at a fire | NO | ES.<input>__BURST | yes |
| A1.S12.S01.with_newest_off | 861 | 47 | 16, 29, 37, 39 | 64, 67, 69, 114 | E1 (1) | 60 s / at a fire | NO | - | yes |
| A1.S12.S02 | 862 | 48 | 16, 29, 37, 39 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 N8 E1 E2 E3 E4 E5 E9 E10 E11 E12 E13 E14 E15 E16 E17 E18 E19 (28) | 60 s / at a fire | NO | ES.<input>__BURST_2m | yes |
| A1.S12.S02.with_newest_off | 863 | 48 | 16, 29, 37, 39 | 64, 67, 69, 114 | N5 E1 E2 E5 E9 (5) | 60 s / at a fire | NO | - | yes |
| A1.S12.S03 | 864 | 49 | 16, 29, 37 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E4 E6 E10 E12 E14 (17) | 60 s / at a fire | NO | ES.<input>__BURST_5m | yes |
| A1.S12.S03.with_newest_off | 865 | 49 | 16, 29, 37 | 64, 67, 69, 114 | none (0) | 60 s / at a fire | NO | - | yes |
| A1.S12.S04 | 866 | 50 | 16, 29, 37 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E7 E10 E12 (15) | 60 s / at a fire | NO | ES.<input>__BURST_15m | yes |
| A1.S12.S04.with_newest_off | 867 | 50 | 16, 29, 37 | 64, 67, 69, 114 | none (0) | 60 s / at a fire | NO | - | yes |
| A1.S12.S05 | 868 | 51 | 16, 29, 37 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E8 E10 E12 E18 E20 (17) | 60 s / at a fire | NO | ES.<input>__BURST_60m | yes |
| A1.S12.S05.with_newest_off | 869 | 51 | 16, 29, 37 | 64, 67, 69, 114 | none (0) | 60 s / at a fire | NO | - | yes |
| A1.S12.S06 | 870 | 52 | 16, 29, 58 | 64, 67, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E3 E4 E9 E10 E12 E17 E20 (19) | 60 s / at a fire | NO | ES.<input>__burst_z_n | yes |
| A1.S12.S07 | 871 | 53 | 16, 29 | 67 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 E1 E2 E3 E4 E5 E9 E10 E12 E14 E15 E21 (22) | 60 s / at a fire | NO | ES.<input>__burst_z_2m_n | yes |
| A1.S12.S08 | 872 | 54 | 16, 29 | 67 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E4 E6 E10 E12 (16) | 60 s / at a fire | NO | ES.<input>__burst_z_5m_n | yes |
| A1.S12.S09 | 873 | 55 | 16, 29 | 67 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E7 E10 E12 (15) | 60 s / at a fire | NO | ES.<input>__burst_z_15m_n | yes |
| A1.S12.S10 | 874 | 56 | 16, 29 | 67 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E8 E10 E12 E20 (16) | 60 s / at a fire | NO | ES.<input>__burst_z_60m_n | yes |
| A1.S13.S01 | 875 | 47 | 16, 29, 37, 39 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E3 E4 E9 E10 E12 E17 E18 E19 E20 E21 E22 E23 (24) | 60 s / at a fire | NO | ES.<input>__BURST | yes |
| A1.S13.S01.with_newest_off | 876 | 47 | 16, 29, 37, 39 | 64, 67, 69, 114 | E1 (1) | 60 s / at a fire | NO | - | yes |
| A1.S13.S02 | 877 | 48 | 16, 29, 37, 39 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 N8 E1 E2 E3 E4 E5 E9 E10 E11 E12 E13 E14 E15 E16 E17 E18 E19 (28) | 60 s / at a fire | NO | ES.<input>__BURST_2m | yes |
| A1.S13.S02.with_newest_off | 878 | 48 | 16, 29, 37, 39 | 64, 67, 69, 114 | N5 E1 E2 E5 E9 (5) | 60 s / at a fire | NO | - | yes |
| A1.S13.S03 | 879 | 49 | 16, 29, 37 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E4 E6 E10 E12 E14 (17) | 60 s / at a fire | NO | ES.<input>__BURST_5m | yes |
| A1.S13.S03.with_newest_off | 880 | 49 | 16, 29, 37 | 64, 67, 69, 114 | none (0) | 60 s / at a fire | NO | - | yes |
| A1.S13.S04 | 881 | 50 | 16, 29, 37 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E7 E10 E12 (15) | 60 s / at a fire | NO | ES.<input>__BURST_15m | yes |
| A1.S13.S04.with_newest_off | 882 | 50 | 16, 29, 37 | 64, 67, 69, 114 | none (0) | 60 s / at a fire | NO | - | yes |
| A1.S13.S05 | 883 | 51 | 16, 29, 37 | 64, 67, 69, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E8 E10 E12 E18 E20 (17) | 60 s / at a fire | NO | ES.<input>__BURST_60m | yes |
| A1.S13.S05.with_newest_off | 884 | 51 | 16, 29, 37 | 64, 67, 69, 114 | none (0) | 60 s / at a fire | NO | - | yes |
| A1.S13.S06 | 885 | 52 | 16, 29, 58 | 64, 67, 114 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E3 E4 E9 E10 E12 E17 E20 (19) | 60 s / at a fire | NO | ES.<input>__burst_z_n | yes |
| A1.S13.S07 | 886 | 53 | 16, 29 | 67 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 N7 E1 E2 E3 E4 E5 E9 E10 E12 E14 E15 E21 (22) | 60 s / at a fire | NO | ES.<input>__burst_z_2m_n | yes |
| A1.S13.S08 | 887 | 54 | 16, 29 | 67 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E4 E6 E10 E12 (16) | 60 s / at a fire | NO | ES.<input>__burst_z_5m_n | yes |
| A1.S13.S09 | 888 | 55 | 16, 29 | 67 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E7 E10 E12 (15) | 60 s / at a fire | NO | ES.<input>__burst_z_15m_n | yes |
| A1.S13.S10 | 889 | 56 | 16, 29 | 67 | N1a N1b N1c N1d N1e N1f N2 N4 N5 N6 E1 E2 E8 E10 E12 E20 (16) | 60 s / at a fire | NO | ES.<input>__burst_z_60m_n | yes |

Notes, each with its source:
- 120 of the 120 register names are built on 21 Jul.
- 120 names are built at the fires only, one row per fire (ruling 4 A of the same file: the shapes in the built days at the fires only), where the register's clock_needed says 60 s: A1.S01.S01, A1.S01.S01.with_newest_off, A1.S01.S02, A1.S01.S02.with_newest_off, A1.S01.S03, A1.S01.S03.with_newest_off, A1.S01.S04, A1.S01.S04.with_newest_off, A1.S01.S05, A1.S01.S05.with_newest_off, A1.S01.S06, A1.S01.S07 and 108 more (the table).
- Fifths NO (register column fifths): 120 names: A1.S01.S01, A1.S01.S01.with_newest_off, A1.S01.S02, A1.S01.S02.with_newest_off, A1.S01.S03, A1.S01.S03.with_newest_off, A1.S01.S04, A1.S01.S04.with_newest_off, A1.S01.S05, A1.S01.S05.with_newest_off, A1.S01.S06, A1.S01.S07 and 108 more (the table).
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 62 to 75)

- Part 2's headings: **Inputs** line 64; **Outputs** line 66.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_SHAPE_BURST_v2.py): prod_SHAPE_BURST_v1 (NOT the edition in force: prod_SHAPE_BURST_v2.py); prod_stamper_v2.
- Its driver work_DB2/drivers_v3/drive_db2_ruled_v1.py (sha16 on disk 193b740d31eebcd5) names: no producer code.
- Code of code/ it imports: l0b_fire_form_v1.py ddabd763d8519738, prod_SHAPE_BURST_v1.py ce75e69f7d0a7ab5, prod_stamper_v2.py 3dbca3dc161f813a.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/SHAPE_BURST.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 6881 | - |
| driver | drive_db2_ruled_v1.py | 193b740d31eebcd5 |
| driver | day_build_v25.py | be9535529946ec83 |
| edition | prod_SHAPE_BURST_v2.py | ac704ff9a45711fe |
| settings | - | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 62 to 75)

- Part 2's output lines: **Outputs** line 66.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): SHAPE_BURST.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/SHAPE_BURST.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/SHAPE_BURST.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/SHAPE_BURST.manifest.tsv of each day folder: 6,537,000 rows, 120 names, 51 coins on 20260720; 6,534,840 rows, 120 names, 52 coins on 20260721; 22,860 rows, 120 names, 31 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming SHAPE_BURST: 83, 105, 191, 278, 421, 427, 638, 639, 640.

## 5. How it is computed (card part 3, lines 76 to 115)

- Part 3's headings: **Source.** line 78; **Processing.** line 80; **OPEN choices** line 98.
- In the code: 1 lines marked '# M:' (1 different names) in code/prod_SHAPE_BURST_v2.py (grep).
- Lines of the card holding the word OPEN: 10, 69, 84, 85, 86, 87, 89, 90, 94, 95, 98.

## 6. Edge cases (card part 4, lines 116 to 175; registers/EDGES_SHAPE_BURST_V3.tsv 5521c0659dbdf96f)

- 35 cases in EDGES_SHAPE_BURST_V3.tsv: 12 shared input cases (N ids) and 23 own cases (E ids).
- Part 4's headings: **Shared input cases** line 120; **The shape's own cases:** line 137.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 176 to 249)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 180 | "each case planted as raw liquidation files (plant_A1_v1.py) and read through A1's day() and at(), or as a series, then through prod_SHAPE_BURST_v1 (prove_SHAPE_BURST_v1.py) / every setting the case is" |
| T2 Two readings | 181 | "each case through the independent reading (oracle_SHAPE_BURST_v1.py, on the input reading of oracle_SHAPE_SLOPE_v1.py), checked by edges_check_shape_v1.py / it equals the hand answer" |
| T3 Real day | 182 | "17 Sep 2026: the 8 test inputs (A1's day rows of 17 and 16 Sep), every coin and the market, every setting and the variant at every minute end / every row equals the reading's recompute on the same row" |
| T4 Stamps and empties | 183 | "every row of T3 through stamp_rows / the 8 stamps filled; empty never 0; known_at never after as_of" |
| T5 Same bytes | 184 | "day() run twice on the same rows / the same hash" |
| T6 Levels | 185 | "from T3 / the scale per input written into part 1 (not run in edition 1)" |
| Breaks | 186 | "one rule of the producer changed in memory (prove_SHAPE_BURST_v1.py --break) / every break fails some case" |
| T2 | 224 | "edges_check_v14 --producer SHAPE_BURST --tag SHAPE_BURST --card ../registers/CARD_SHAPE_BURST_V3.md --selftest, job 6666 / in hb/FID.txt and the package return" |
| T1 | 225 | "work_FID/pair_fid_v4.py (4c3166c2f8672e38), job 6636: case E22 through prod_SHAPE_BURST_v2 (P1 one fid per row, the planted fire's; P2 the two fires' rows equal but the fid; P3 the flags = join(the pr" |
| T3 20260917 | 227 | "job 6629 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 22860 rows equal but the flag, " |
| T3 20260720 | 228 | "job 6630 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 13800 rows equal but the flag, " |
| T4 20260917 | 229 | "job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files / 22860 rows stamped, 0 refused, 0 without a fid: PASS" |
| T4 20260720 | 230 | "job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files / 13800 rows stamped, 0 refused, 0 without a fid: PASS" |
| T5 20260917 | 231 | "day() hash in job 6629, against the recorded T5 / 7d55d074682d42bd EQUAL (recorded 7d55d074682d42bd); the written text b4f59d9a80521a28 (the rebuild must give the same text)" |
| T5 20260720 | 232 | "day() hash in job 6630, against the recorded T5 / e9eac89dcc8b36c9 NO_T5 (recorded None); the written text 10fb76fee4fe2782 (the rebuild must give the same text)" |
| T2 | 239 | "edges_check_v14 --producer SHAPE_BURST --tag SHAPE_BURST --card ../registers/CARD_SHAPE_BURST_V4.md --selftest, job 6802 / in hb/SH2.txt and the package return (run on this file)" |
| T1 new case | 240 | "work_SH2/t1_sh2_v1.py (61fa64b3413f3926), job 6790: case E23 planted by the prover, through prod_SHAPE_BURST_v2 (day(), at(), fire_row()) and sh2_common_v1.assemble (S1 to S5) / T1 SH2 SHAPE_BURST E23" |
| T1 counted cases | 241 | "work_SH2/t1old_sh2_v1.py (e3e9a0690867c5c0), job 6790: every case of EDGES_SHAPE_BURST_V3 but E22 and E23 (their own tools), through the prover's one() on prod_SHAPE_BURST_v1 (edition 2's day() and at" |
| T1 fire id case | 242 | "work_FID/pair_fid_v4.py (4c3166c2f8672e38), job 6790: case E22 on EDGES_SHAPE_BURST_V3 / T1 FID SHAPE_BURST E22: PASS (0 faults, 3.3 s); BREAK FB1 (the fid left out): 75 failures: CAUGHT; BREAK FB2 (t" |
| T3 20260917 | 243 | "job 6778: work_SH2/drive_sh2_SHAPE_BURST_v1.py into a scratch root (its proof before the write), then work_SH2/t3_sh2_v2.py (4f6b81c539c5a771, written apart: the reading through the prover's own T3 co" |
| T3 20260720 | 244 | "job 6777: work_SH2/drive_sh2_SHAPE_BURST_v1.py into a scratch root (its proof before the write), then work_SH2/t3_sh2_v2.py (4f6b81c539c5a771, written apart: the reading through the prover's own T3 co" |
| T4 | 245 | "the T3 jobs: every row of the written file through the producer's stamp_rows (the driver's P5 before the write, the checker's T4 on the file) / 17 Sep: 6286860 rows stamped, 0 bad; 20 Jul: 6537000 row" |
| T5 | 246 | "the driver's P2 (day() of each input hashed as the tests hash it) and P4 (the whole day again from the start, hashed in the writer's order) / 17 Sep computed 7d55d074682d42bd, recorded 7d55d074682d42b" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/check_file_SH1_v1.py | NOT IN code/ | 213 |
| code/drive_sh2_SHAPE_BURST_v1.py | NOT IN code/ | 243, 244 |
| code/edges_check_shape_v1.py | 8bd9a23c6b4ad5c0 | 181, 189 |
| code/l0b_write_v1.py | 6f2f1dbd37ef68f7 | 213 |
| code/oracle_SHAPE_BURST_v1.py | 07adf46adca10937 | 181 |
| code/oracle_SHAPE_SLOPE_v1.py | d862a086b7f798d5 | 181 |
| code/pair_fid_v4.py | NOT IN code/ | 225, 242 |
| code/plant_A1_v1.py | fb6b84d03c5897af | 180 |
| code/prod_A1_v2.py | c9f813ba60f4ac20 | 243, 244 |
| code/prove_SHAPE_BURST_v1.py | 6c03913cc936bb4f | 180, 186 |
| code/sh1_common_v1.py | NOT IN code/ | 213 |
| code/t1_sh2_v1.py | NOT IN code/ | 240 |
| code/t1old_sh2_v1.py | NOT IN code/ | 241 |
| code/t3_fid_v4.py | NOT IN code/ | 227, 228 |
| code/t3_sh2_v2.py | NOT IN code/ | 243, 244 |
| code/t4_fid_v1.py | NOT IN code/ | 229, 230 |
| work_FID/pair_fid_v4.py | 4c3166c2f8672e38 | 225, 242 |
| work_FID/t3_fid_v4.py | c2a7c0c58c341f06 | 227, 228 |
| work_FID/t4_fid_v1.py | b32c2f67d5eafa11 | 229, 230 |
| work_SH1/RECORDED_T5_SHAPES_20260917.tsv | a26ec0912e7b3588 | 198 |
| work_SH1/drive_l0b_SHAPE_BURST.py | 16057d9865dbfda0 | 213 |
| work_SH2/REPORT_SH2_V1.md | 55d8063dabf5e09c | 247 |
| work_SH2/drive_sh2_SHAPE_BURST_v1.py | e5c7d230513d1341 | 243, 244 |
| work_SH2/t1_sh2_v1.py | 61fa64b3413f3926 | 240 |
| work_SH2/t1old_sh2_v1.py | e3e9a0690867c5c0 | 241 |
| work_SH2/t3_sh2_v2.py | 4f6b81c539c5a771 | 243, 244 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 6301 | orch1_20260817/runner/Q_V1/logs/6301_judge_l0b_SHAPE_BURST.status; orch1_20260817/runner/Q_V1/logs/6301_judge_l0b_SHAPE_BURST.log | 198 |
| 6629 | orch1_20260817/runner/Q_V2/logs/6629_judge_FID_t3_SHAPE_BURST_20260917.status; orch1_20260817/runner/Q_V2/logs/6629_judge_FID_t3_SHAPE_BURST_20260917.log | 227, 231 |
| 6630 | orch1_20260817/runner/Q_FAST/logs/6630_judge_FID_t3_SHAPE_BURST_20260720.status; orch1_20260817/runner/Q_FAST/logs/6630_judge_FID_t3_SHAPE_BURST_20260720.log | 228, 232 |
| 6636 | orch1_20260817/runner/Q_V3/logs/6636_judge_FID_t1_pairs.status; orch1_20260817/runner/Q_V3/logs/6636_judge_FID_t1_pairs.log | 225, 226 |
| 6659 | orch1_20260817/runner/Q_BUILD/logs/6659_judge_FID_t3tp_t4.status; orch1_20260817/runner/Q_BUILD/logs/6659_judge_FID_t3tp_t4.log | 229, 230 |
| 6666 | orch1_20260817/runner/Q_HEAVY/logs/6666_judge_FID_t2_cards.status; orch1_20260817/runner/Q_HEAVY/logs/6666_judge_FID_t2_cards.log | 224 |
| 6777 | orch1_20260817/runner/Q_HEAVY/logs/6777_judge_SH2_t3_SHAPE_BURST_20260720.status; orch1_20260817/runner/Q_HEAVY/logs/6777_judge_SH2_t3_SHAPE_BURST_20260720.log | 244, 247 |
| 6778 | orch1_20260817/runner/Q_V2/logs/6778_judge_SH2_t3_SHAPE_BURST_20260917.log; orch1_20260817/runner/Q_V2/logs/6778_judge_SH2_t3_SHAPE_BURST_20260917.status | 243 |
| 6790 | orch1_20260817/runner/Q_BUILD/logs/6790_judge_SH2_t1_shapes.status; orch1_20260817/runner/Q_BUILD/logs/6790_judge_SH2_t1_shapes.log | 240, 241, 242 |
| 6802 | orch1_20260817/runner/Q_JUDGE/logs/6802_judge_SH2_t2_cards.status; orch1_20260817/runner/Q_JUDGE/logs/6802_judge_SH2_t2_cards.log | 239 |

Heartbeat lines named: hb/FID.txt, hb/SH2.txt.

## 8. Interfaces: who reads SHAPE_BURST, and how

| reader | what it reads | how | source |
|---|---|---|---|
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming SHAPE_BURST: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- No producer edition in force, driver or V23 needs column reads SHAPE_BURST: no producer reads it today.
- The engine: no file ARC read records the engine reading SHAPE_BURST's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). SHAPE_BURST's driver: work_DB2/drivers_v3/drive_db2_ruled_v1.py 193b740d31eebcd5, arguments 'registers/RULED_FIRES_V2.tsv 38f741a3a12a2d28 module ${DATA_DRIVE}/judge_scra', packs style script, MEM 4,900 MB (V23 row SHAPE_BURST).
- The editions of SHAPE_BURST in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_SHAPE_BURST_v1.py | ce75e69f7d0a7ab5 | 2026-10-04T22:08:55Z | older |
| code/prod_SHAPE_BURST_v2.py | ac704ff9a45711fe | 2026-10-05T13:29:01Z | in force (V23) |

- The days, from each day folder's parts/SHAPE_BURST.manifest.tsv (read 2026-10-06T10:35:56Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | SHAPE_BURST.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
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
| 20260720 | 20260720_r3 | prod_SHAPE_BURST_v2.py | 6,537,000 | 51 | b87fb3438f635ee8 | e9eac89dcc8b36c9 | NO_T5 | 2026-10-05T18:23:11Z | yes |
| 20260721 | 20260721_r5 | prod_SHAPE_BURST_v2.py | 6,534,840 | 52 | fd327df7766b6e54 | e64ec59fc983dbda | NO_T5 | 2026-10-05T21:08:35Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_SHAPE_BURST_v2.py | 22,860 | 31 | ee992fdc5e38f31b | 7d55d074682d42bd | EQUAL | 2026-10-05T14:35:05Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. SHAPE_BURST's baseline rows (what the push check will read)

The rows SHAPE_BURST gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| SHAPE_BURST architecture V1 | registers/ARCH_SHAPE_BURST_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | SHAPE_BURST's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing SHAPE_BURST | the registers it names | - | - |
| SHAPE_BURST card V4 | registers/CARD_SHAPE_BURST_V4.md | 251205d4c1f45e60 | 2026-10-05T18:16:10Z | T2 (edges_check_v14 --card) | card part 5 | SHAPE_BURST's definition, five parts | before reading or changing SHAPE_BURST | - | - | - |
| SHAPE_BURST settings V1 | registers/SETTINGS_SHAPE_BURST_V1.tsv | 14d949c1a9074a5f | 2026-10-04T22:08:55Z | T1, T2 | card part 5 | the settings as data | read by the tests | - | - | - |
| SHAPE_BURST edges V3 | registers/EDGES_SHAPE_BURST_V3.tsv | 5521c0659dbdf96f | 2026-10-05T17:53:29Z | T2 | card part 5 | the 35 edge cases as data | T1 and T2 | - | - | - |
| SHAPE_BURST oracle_SHAPE_BURST_v1.py | code/oracle_SHAPE_BURST_v1.py | 07adf46adca10937 | 2026-10-04T22:08:55Z | named in card part 5 | card part 5, lines 181 | oracle_SHAPE_BURST_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 3 (test): THE INDEPENDENT READING OF CARD_SHAPE_ | the tests of card part 5 | - | - | - |
| SHAPE_BURST prod_SHAPE_BURST_v1.py | code/prod_SHAPE_BURST_v1.py | ce75e69f7d0a7ab5 | 2026-10-04T22:08:55Z | - | - | prod_SHAPE_BURST_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF SHAPE_BURST, written fr | history; never for a new build | - | - | - |
| SHAPE_BURST prod_SHAPE_BURST_v2.py | code/prod_SHAPE_BURST_v2.py | ac704ff9a45711fe | 2026-10-05T13:29:01Z | T1 to T5 (card part 5) | card part 5, lines 176 on | prod_SHAPE_BURST_v2.py (FID, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_SHAPE_BURST_v1.py ce75 | the edition in force (L0B_EDITIONS_V23) | - | - | l0b_fire_form_v1, prod_SHAPE_BURST_v1, prod_stamper_v2 |
| SHAPE_BURST prove_SHAPE_BURST_v1.py | code/prove_SHAPE_BURST_v1.py | 6c03913cc936bb4f | 2026-10-04T22:08:55Z | named in card part 5 | card part 5, lines 180, 186 | prove_SHAPE_BURST_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. Edition 1 = prove_SHAPE_SLOPE_v1.py (128a6a2b3cce8e16) | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v3/drive_db2_ruled_v1.py 193b740d31eebcd5; work_FID/pair_fid_v4.py 4c3166c2f8672e38; work_FID/t3_fid_v4.py c2a7c0c58c341f06; work_FID/t4_fid_v1.py b32c2f67d5eafa11; work_SH1/RECORDED_T5_SHAPES_20260917.tsv a26ec0912e7b3588; work_SH1/drive_l0b_SHAPE_BURST.py 16057d9865dbfda0; work_SH2/REPORT_SH2_V1.md 55d8063dabf5e09c; work_SH2/drive_sh2_SHAPE_BURST_v1.py e5c7d230513d1341; work_SH2/t1_sh2_v1.py 61fa64b3413f3926; work_SH2/t1old_sh2_v1.py e3e9a0690867c5c0; work_SH2/t3_sh2_v2.py 4f6b81c539c5a771.
The shared pieces it runs on get their rows in the unit's SHARED table: code/l0b_fire_form_v1.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of SHAPE_BURST (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 172 (2026-10-07T19:08:40Z, INSTALL): prod_SHAPE_BURST_v4.py 7f455b35ef28304a; driver ${DATA_DRIVE}/judge_scratch/work_DB2/drivers_v3/drive_db2_ruled_v1.py 193b740d31eebcd5; card CARD_SHAPE_BURST_V6.md f693514f5e9e47f5; status IN.

### 11a. Every installed row of SHAPE_BURST, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 49 | 2026-10-07T00:39:53Z | SEED | prod_SHAPE_BURST_v4.py | 7f455b35ef28304a | drive_db2_ruled_v1.py | 193b740d31eebcd5 | CARD_SHAPE_BURST_V6.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V12: SH2 minute rows plus fire rows (cards CARD_SHAPE_BURST_V4), through drive_db2_ruled_v1 module mode; V7: its own packs; V10: RULED_FIRES_V2 (21 Jul 100) |
| 114 | 2026-10-07T13:20:21Z | INSTALL | prod_SHAPE_BURST_v4.py | 7f455b35ef28304a | drive_db2_ruled_v1.py | 193b740d31eebcd5 | CARD_SHAPE_BURST_V6.md | IN | INSTALL PASS SHAPE_BURST prod_SHAPE_BURST_v4.py 7f455b35ef28304a jobs 8645; card CARD_SHAPE_BURST_V6.md f693514f5e9e47f5 | A1E SPEED: 21 Jul r7 member was 247.3 s, cpu 412.6, peak 3051 MB; job 8898 on 21 Jul: 46.5 s wall, cpu 45.9, peak 3227 MB; T5 bodies EQUAL on 20 Jul r7 and 21 Jul r7 (the banner differs only by the writer: the test wrote with l0b_write_v1, the build writes with v2); needs PREP_SHAPE (its cache of D  ... |
| 172 | 2026-10-07T19:08:40Z | INSTALL | prod_SHAPE_BURST_v4.py | 7f455b35ef28304a | drive_db2_ruled_v1.py | 193b740d31eebcd5 | CARD_SHAPE_BURST_V6.md | IN | INSTALL PASS SHAPE_BURST prod_SHAPE_BURST_v4.py 7f455b35ef28304a jobs 8645; card CARD_SHAPE_BURST_V6.md f693514f5e9e47f5 | JUDGE 7 Oct 2026 (FOR ALL): argv register RULED_FIRES_V2 38f741a3a12a2d28 -> RULED_FIRES_V3 58c2bde8d2e8fd5d (every day 22 Jul to 19 Sep ruled, job 9425); nothing else changed (row 114) |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_SHAPE_BURST_v1.py | ce75e69f7d0a7ab5 | never | prod_SHAPE_BURST_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF SHAPE_BURST, written from its card |
| prod_SHAPE_BURST_v2.py | ac704ff9a45711fe | never | prod_SHAPE_BURST_v2.py (FID, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_SHAPE_BURST_v1.py ce75e69f7d0a7ab5, imported |
| prod_SHAPE_BURST_v3.py | c99617178421c46b | never | prod_SHAPE_BURST_v3.py (A1E for the JUDGE, 6 Oct 2026, board gE; FOR A1E 21:52:59Z: one SHAPE chain fix, import-only). PAPER F258. EDITION 3 (the core) = edition 1 (prod_SHAPE_BURST_v1.py ce75e69f7d0a7ab5) with ONLY its input layer |
| prod_SHAPE_BURST_v4.py | 7f455b35ef28304a | 49, 114, 172 | prod_SHAPE_BURST_v4.py (A1E for the JUDGE, 6 Oct 2026, board gE; FOR A1E 21:52:59Z: one SHAPE chain fix, import-only). PAPER F258. EDITION 4 (the wrapper) = edition 2 (prod_SHAPE_BURST_v2.py ac704ff9a45711fe) with ONLY its core |

A new edition of SHAPE_BURST adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
