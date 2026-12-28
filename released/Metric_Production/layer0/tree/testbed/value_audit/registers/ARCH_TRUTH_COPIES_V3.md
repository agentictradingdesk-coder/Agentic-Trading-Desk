# TRUTH_COPIES TRUTH_COPIES: the architecture document (edition 3)

Edition 3 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_TRUTH_COPIES_V2.md 5bfe2b74d807ec52 with ONLY section 11 added (every edition of TRUTH_COPIES, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.


**Edition 2 of this document (ARC, 6 Oct 2026, board im and ad).** It names the import-only edition code/prod_TRUTH_COPIES_v5.py 952cf97439f0673e in section 0 (edition 1 of this document, registers/ARCH_TRUTH_COPIES_V1.md 09955ca8c0132f20, named code/prod_TRUTH_COPIES_v3.py 0b6fbc4506b26d5c). That edition changes only how TRUTH_COPIES loads other producers: through code/edition_loader_v1.py, the newest passed edition of each; every rule, value and name is the earlier edition's, proven byte-equal on 20 and 21 Jul (job 8644). Sections 1 to 10 below are edition 1's text unchanged; their card line numbers point to the card edition 1 named (the new card adds its edition paragraph after the title, so its lines are shifted; a gap, written). As implemented on 6 Oct 2026.

## 0. In force once installed: the import-only edition (board im, THE FAST PATH; job 8644 PASS)

| piece | file | sha16 |
|---|---|---|
| card (edition 8, 249 lines) | registers/CARD_TRUTH_COPIES_V8.md | bbe3efaefc622115 |
| settings | registers/SETTINGS_TRUTH_COPIES_V2.tsv | 573dd5a6090dd074 |
| edge cases | registers/EDGES_TRUTH_COPIES_V3.tsv | a21a21ff23acdeee |
| producer | code/prod_TRUTH_COPIES_v5.py | 952cf97439f0673e |
| its core (own lower edition, imported whole) | code/prod_TRUTH_COPIES_v4.py | 78b01d17ba15fca3 |
| the one loader | code/edition_loader_v1.py | 175ef84d1e97c41a |
| the list of its names (142) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 9830 to 9971 | f0d591017d6df718 |
| day driver | work_ARC/im_ed/drivers/drive_db2_TRUTH_COPIES_anyday_v3.py | 51e706643d870067 |

Its pass: the card's line 'INSTALL PASS TRUTH_COPIES prod_TRUTH_COPIES_v5.py 952cf97439f0673e IMPORT FAST PATH PASS jobs 8644' (work_ARC/imf/R8644.tsv).

## 1. What it is (card part 1, lines 20 to 55)

| question | card lines |
|---|---|
| What it is | 22 to 23 |
| What it is used for | 24 to 25 |
| How to read it | 26 to 31 |
| Who reads it today, and by what rule | 32 to 39 |
| The five decisions | 40 to 41 |
| The settings | 42 to 53 |
| The scale and the limits | 54 to 55 |

## 2. The metrics: 142 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 92 to 119). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_TRUTH_COPIES_V4.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/TRUTH_COPIES.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 9830 | none | 24, 46, 47, 48, 49, 50 | - | E1 E2 E3 E4 E5 E6 E7 E9 E10 E11 E13 E19 E20 E21 E22 E24 E26 N1a N4 N6 N8 E28 E33 (23) | at a fire / at a fire | NO | - | yes |
| S01.any_coin_off | 9831 | none | 24, 46, 47, 48, 49, 50 | 84, 118 | E2 E26 (2) | at a fire / at a fire | NO | - | yes |
| S02 | 9832 | none | 24, 46, 47, 48, 49 | - | E14 E24 (2) | at a fire / at a fire | NO | - | yes |
| S02.any_coin_off | 9833 | none | 24, 46, 47, 48, 49 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S03 | 9834 | none | 24, 46, 47, 48, 49, 50, 51 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S03.any_coin_off | 9835 | none | 24, 46, 47, 48, 49, 50, 51 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S04 | 9836 | none | 24, 47, 48, 49, 51 | - | E16 E24 E25 (3) | at a fire / at a fire | NO | - | yes |
| S04.any_coin_off | 9837 | none | 24, 47, 48, 49, 51 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S05 | 9838 | none | 24, 47, 48, 49, 51 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S05.any_coin_off | 9839 | none | 24, 47, 48, 49, 51 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S06 | 9840 | none | 24, 47, 48, 49, 51 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S06.any_coin_off | 9841 | none | 24, 47, 48, 49, 51 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S07 | 9842 | none | 24, 47, 48, 49, 51 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S07.any_coin_off | 9843 | none | 24, 47, 48, 49, 51 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S08 | 9844 | none | 24, 47, 48, 49, 51 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S08.any_coin_off | 9845 | none | 24, 47, 48, 49, 51 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S09 | 9846 | none | 24, 47, 48, 49 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S09.any_coin_off | 9847 | none | 24, 47, 48, 49 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S10 | 9848 | none | 24, 47, 48, 49 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S10.any_coin_off | 9849 | none | 24, 47, 48, 49 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S11 | 9850 | none | 24, 47, 48, 49 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S11.any_coin_off | 9851 | none | 24, 47, 48, 49 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S12 | 9852 | none | 24, 47, 48, 49, 50 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S12.any_coin_off | 9853 | none | 24, 47, 48, 49, 50 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S13 | 9854 | none | 24, 47, 48, 49, 50 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S13.any_coin_off | 9855 | none | 24, 47, 48, 49, 50 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S14 | 9856 | none | 24, 47, 48, 49, 50 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S14.any_coin_off | 9857 | none | 24, 47, 48, 49, 50 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S15 | 9858 | none | 24, 47, 49, 50 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S15.any_coin_off | 9859 | none | 24, 47, 49, 50 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S16 | 9860 | none | 24, 47, 49, 50 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S16.any_coin_off | 9861 | none | 24, 47, 49, 50 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S17 | 9862 | none | 24, 47, 49, 50 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S17.any_coin_off | 9863 | none | 24, 47, 49, 50 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S18 | 9864 | none | 24, 47, 49, 50 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S18.any_coin_off | 9865 | none | 24, 47, 49, 50 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S19 | 9866 | none | 24, 47, 49 | - | E16 E24 (2) | at a fire / at a fire | NO | - | yes |
| S19.any_coin_off | 9867 | none | 24, 47, 49 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S20 | 9868 | none | 24, 48, 49 | - | E15 E24 N1b N2 (4) | at a fire / at a fire | NO | - | yes |
| S20.any_coin_off | 9869 | none | 24, 48, 49 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S21 | 9870 | none | 24, 48, 49 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S21.any_coin_off | 9871 | none | 24, 48, 49 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S22 | 9872 | none | 24, 48, 49 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S22.any_coin_off | 9873 | none | 24, 48, 49 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S23 | 9874 | none | 24, 48 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S23.any_coin_off | 9875 | none | 24, 48 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S24 | 9876 | none | 24, 48 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S24.any_coin_off | 9877 | none | 24, 48 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S25 | 9878 | none | 24, 48 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S25.any_coin_off | 9879 | none | 24, 48 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S26 | 9880 | none | 24, 48 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S26.any_coin_off | 9881 | none | 24, 48 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S27 | 9882 | none | 24, 48 | - | E24 N1c (2) | at a fire / at a fire | NO | - | yes |
| S27.any_coin_off | 9883 | none | 24, 48 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S28 | 9884 | none | 24, 48 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S28.any_coin_off | 9885 | none | 24, 48 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S29 | 9886 | none | 24, 48 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S29.any_coin_off | 9887 | none | 24, 48 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S30 | 9888 | none | 24, 48 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S30.any_coin_off | 9889 | none | 24, 48 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S31 | 9890 | none | 24, 48 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S31.any_coin_off | 9891 | none | 24, 48 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S32 | 9892 | none | 24, 48 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S32.any_coin_off | 9893 | none | 24, 48 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S33 | 9894 | none | 24, 48 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S33.any_coin_off | 9895 | none | 24, 48 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S34 | 9896 | none | 24, 49 | - | E23 E24 N1d N5 (4) | at a fire / at a fire | NO | - | yes |
| S34.any_coin_off | 9897 | none | 24, 49 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S35 | 9898 | none | 24, 49 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S35.any_coin_off | 9899 | none | 24, 49 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S36 | 9900 | none | 24, 49 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S36.any_coin_off | 9901 | none | 24, 49 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S37 | 9902 | none | 24, 49 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S37.any_coin_off | 9903 | none | 24, 49 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S38 | 9904 | none | 24, 49 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S38.any_coin_off | 9905 | none | 24, 49 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S39 | 9906 | none | 24, 49 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S39.any_coin_off | 9907 | none | 24, 49 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S40 | 9908 | none | 24, 49 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S40.any_coin_off | 9909 | none | 24, 49 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S41 | 9910 | none | 24, 49 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S41.any_coin_off | 9911 | none | 24, 49 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S42 | 9912 | none | 24, 49 | - | E24 N1e N7 (3) | at a fire / at a fire | NO | - | yes |
| S42.any_coin_off | 9913 | none | 24, 49 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S43 | 9914 | none | 24, 49 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S43.any_coin_off | 9915 | none | 24, 49 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S44 | 9916 | none | 24, 49 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S44.any_coin_off | 9917 | none | 24, 49 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S45 | 9918 | none | 24, 49 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S45.any_coin_off | 9919 | none | 24, 49 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S46 | 9920 | none | 24, 49 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S46.any_coin_off | 9921 | none | 24, 49 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S47 | 9922 | none | 24, 49 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S47.any_coin_off | 9923 | none | 24, 49 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S48 | 9924 | none | 24, 49 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S48.any_coin_off | 9925 | none | 24, 49 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S49 | 9926 | none | 24, 49 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S49.any_coin_off | 9927 | none | 24, 49 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S50 | 9928 | none | 24, 49 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S50.any_coin_off | 9929 | none | 24, 49 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S51 | 9930 | none | 24, 49 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S51.any_coin_off | 9931 | none | 24, 49 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S52 | 9932 | none | 24, 49 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S52.any_coin_off | 9933 | none | 24, 49 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S53 | 9934 | none | 24, 49 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S53.any_coin_off | 9935 | none | 24, 49 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S54 | 9936 | none | 24, 49 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S54.any_coin_off | 9937 | none | 24, 49 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S55 | 9938 | none | 24, 49 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S55.any_coin_off | 9939 | none | 24, 49 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S56 | 9940 | none | 24, 50 | - | E17 E24 E29 E31 E32 (5) | at a fire / at a fire | NO | - | yes |
| S56.any_coin_off | 9941 | none | 24, 50 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S57 | 9942 | none | 24, 50 | - | E24 E29 E32 (3) | at a fire / at a fire | NO | - | yes |
| S57.any_coin_off | 9943 | none | 24, 50 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S58 | 9944 | none | 24, 50 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S58.any_coin_off | 9945 | none | 24, 50 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S59 | 9946 | none | 24, 50 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S59.any_coin_off | 9947 | none | 24, 50 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S60 | 9948 | none | 24, 50 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S60.any_coin_off | 9949 | none | 24, 50 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S61 | 9950 | none | 24, 50 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S61.any_coin_off | 9951 | none | 24, 50 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S62 | 9952 | none | 24, 50 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S62.any_coin_off | 9953 | none | 24, 50 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S63 | 9954 | none | 24, 50 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S63.any_coin_off | 9955 | none | 24, 50 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S64 | 9956 | none | 24, 50 | - | E17 E24 E29 (3) | at a fire / at a fire | NO | - | yes |
| S64.any_coin_off | 9957 | none | 24, 50 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S65 | 9958 | none | 24, 51 | - | E12 E24 E27 N5 E30 (5) | at a fire / at a fire | NO | - | yes |
| S65.any_coin_off | 9959 | none | 24, 51 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S66 | 9960 | none | 24, 51 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S66.any_coin_off | 9961 | none | 24, 51 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S67 | 9962 | none | 24, 51 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S67.any_coin_off | 9963 | none | 24, 51 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S68 | 9964 | none | 24, 51 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S68.any_coin_off | 9965 | none | 24, 51 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S69 | 9966 | none | 24, 51 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S69.any_coin_off | 9967 | none | 24, 51 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S70 | 9968 | none | 24, 51 | - | E24 (1) | at a fire / at a fire | NO | - | yes |
| S70.any_coin_off | 9969 | none | 24, 51 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |
| S71 | 9970 | 52 | 24 | - | E18 E24 (2) | at a fire / at a fire | NO | cf.ef_rs_coin_state | yes |
| S71.any_coin_off | 9971 | 52 | 24 | 84, 118 | none (0) | at a fire / at a fire | NO | - | yes |

Notes, each with its source:
- 142 of the 142 register names are built on 21 Jul.
- Fifths NO (register column fifths): 142 names: S01, S01.any_coin_off, S02, S02.any_coin_off, S03, S03.any_coin_off, S04, S04.any_coin_off, S05, S05.any_coin_off, S06, S06.any_coin_off and 130 more (the table).
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 56 to 91)

- Part 2's headings: **Inputs** line 58; **Outputs.** line 71.
- Producers it needs in a day build (V23 column needs, read from their built parts): COIN_C2,PREP_TCC1C3,PREP_TCC1B,PREP_TC4.
- Producer code its edition names (grep of code/prod_TRUTH_COPIES_v3.py): prod_TRUTH_COPIES_v2 (NOT the edition in force: prod_TRUTH_COPIES_v3.py); prod_stamper_v2.
- Its driver work_DB2/drivers_v3/drive_db2_TRUTH_COPIES_anyday_v1.py (sha16 on disk fa85ce051cff15b6) names: prod_COIN_C2_v2 (the edition in force); prod_TRUTH_COPIES_v2 (NOT the edition in force: prod_TRUTH_COPIES_v3.py); prod_TRUTH_COPIES_v3 (the edition in force).
- Code of code/ it imports: l0b_fire_form_v1.py ddabd763d8519738, prod_TRUTH_COPIES_v2.py ef622f6a0e24fdf5, prod_stamper_v2.py 3dbca3dc161f813a.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/TRUTH_COPIES.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 7030 | - |
| driver | drive_db2_TRUTH_COPIES_anyday_v1.py | fa85ce051cff15b6 |
| driver | day_build_v30.py | 8ffa5df3558da5a6 |
| edition | prod_TRUTH_COPIES_v3.py | 0b6fbc4506b26d5c |
| settings | - | - |
| links | links_TRUTH_COPIES_7030_r2 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 56 to 91)

- Part 2's output lines: **Outputs.** line 71.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): TRUTH_COPIES.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/TRUTH_COPIES.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/TRUTH_COPIES.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/TRUTH_COPIES.manifest.tsv of each day folder: 8,378 rows, 142 names, 19 coins on 20260720; 9,585 rows, 142 names, 20 coins on 20260721; 18,815 rows, 142 names, 31 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming TRUTH_COPIES: 188, 275, 304, 408, 630, 631.

## 5. How it is computed (card part 3, lines 92 to 119)

- Part 3's headings: **Source.** line 94; **Processing.** line 96; **Choices no record decides** line 111.
- In the code: 2 lines marked '# M:' (2 different names) in code/prod_TRUTH_COPIES_v3.py (grep).
- Lines of the card holding the word OPEN: 8, 10, 99, 101, 102, 106, 112, 113, 114, 115, 116, 201.

## 6. Edge cases (card part 4, lines 120 to 182; registers/EDGES_TRUTH_COPIES_V4.tsv 6b679a1f8fe091ec)

- 43 cases in EDGES_TRUTH_COPIES_V4.tsv: 11 shared input cases (N ids) and 32 own cases (E ids).
- Part 4's headings: **Shared by every producer built on another producer (the input cases).** line 124; **TRUTH_COPIES's own cases.** line 140.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 183 to 238)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 187 | "each case of registers/EDGES_TRUTH_COPIES_V3.tsv (42) planted as the producers' rows and the reader's pack (code/prove_TRUTH_COPIES_v2.py, in memory; COIN_C5's rows keyed E:<fid>), run through code/pr" |
| T2 Two readings | 188 | "each case through the independent reading code/oracle_TRUTH_COPIES_v2.py: edges_check_v14.py --producer TRUTH_COPIES --tag TRUTH_COPIES --card ../registers/CARD_TRUTH_COPIES_V5.md --selftest / ALL EXP" |
| Breaks | 189 | "one rule changed in the producer's source, recompiled in the process that runs the cases (no pool) / each break fails" |
| T3 Real day | 190 | "20260917 and 20260720 on the runner (work_P2B/t3_TC_v2.py 61458f88903dd060 and t3_TC_v3.py 465b33ea2fdd7bc7, the same recompute reading a .jsonl.gz too): the copied producers' rows (COIN_C1, C1B, C2, " |
| T4 Stamps and empties | 191 | "every value of T3 through stamp_rows / the 8 stamps filled; empty never 0; known_at never after as_of" |
| T5 Same bytes | 192 | "day() twice on the same inputs / the same hash" |
| T6 Levels | 193 | "from T3 / the counts written here (a copy has the copied producer's scale)" |
| T2 | 199 | "edges_check_v14.py (e19171305bb52189) --producer TRUTH_COPIES --tag TRUTH_COPIES --card --selftest with oracle_TRUTH_COPIES_v2.py 2dbde0777bdc2446, EDGES_TRUTH_COPIES_V3.tsv a21a21ff23acdeee, SETTINGS" |
| T1 | 200 | "python3 prove_TRUTH_COPIES_v2.py (0a2f6e4d3a717192; code/, in memory, no pool) on prod_TRUTH_COPIES_v2.py ef622f6a0e24fdf5: T1 TRUTH_COPIES: 42 cases (EDGES_TRUTH_COPIES_V3.tsv): PASS" |
| Breaks | 201 | "12, each one line of the producer's source replaced and the module compiled anew in the one process that runs every case: mode_filter_off caught (E4); cusum_filter_off (E28); bad_dup_kept (E7); roster" |
| T3 17 Sep | 202 | "runner job 6071 (37 s, rc 0, peak RSS 10,878,074,880 bytes): the raw layer2_fires_20260917.jsonl read with json: 213 EXHAUSTION CUSUM fires (3,379 rows of other modes; 0 bad, 0 repeated), 124 minutes " |
| T3 20 Jul | 203 | "runner job 6081 (6 s, rc 0; job 6072 stopped in the recompute, not the producer: t3_TC_v2 opened layer2_fires_20260720.jsonl, which is .jsonl.gz; t3_TC_v3 reads both): 115 EXHAUSTION CUSUM fires (2,17" |
| T4 | 204 | "18,815 rows (17 Sep) and 8,378 (20 Jul) through stamp_rows: 0 refused: PASS" |
| T5 | 205 | "day() twice on the same inputs: 7f87bd9b9e9f3d3c twice (17 Sep), c41f12130d0f7c3c twice (20 Jul): SAME, PASS" |
| T6 17 Sep | 207 | "the copies at the 124 minutes (the copied producers' own states): COIN_C1 372 values; COIN_C1B 1,984 values; COIN_C2 292 values, 1,428 FEW_VALUES, 16 NO_WAVE; COIN_C3 2,728 values; COIN_C10 3 values, " |
| T6 20 Jul | 208 | "the 59 minutes: COIN_C1 177 values; COIN_C1B 944; COIN_C2 126 values, 696 FEW_VALUES, 4 NO_WAVE; COIN_C3 1,298; COIN_C10 354 LEADER (all); COIN_C5 235 values, 294 NO_CARD, 2 FIRST_TODAY; EF 59 NO_INPU" |
| T3 17 Sep | 215 | "runner job 6357 (work_P2B/t3_TC_v3.py 465b33ea2fdd7bc7, 6 s, rc 0, peak 2,652 MB): COIN_C2 from the edition 2 build's pickle work_CC2/rows_C2v2_20260917/COIN_C2.pkl 43c83aa855fad788 (its digest 771c23" |
| T3 20 Jul | 216 | "runner job 6416 (17 s, rc 0, peak 2,549 MB): COIN_C2 from work_CC2/rows_C2v2_20260720/COIN_C2.pkl 29e36a1fda92fce3 (digest 5ddc2f46b86f1c40 = COIN_C2 v2's T5 of 20 Jul, job 6356); the other rows as ed" |
| T4 | 217 | "18,815 rows (17 Sep) and 8,378 (20 Jul) through stamp_rows: 0 refused: PASS" |
| T5 | 218 | "day() twice on the same inputs: de5e5d41e843d210 twice (17 Sep), f3a84ee039e074fb twice (20 Jul): SAME, PASS" |
| T6 17 Sep | 219 | "the 124 minutes: COIN_C2 984 values, 728 NO_WAVE, 24 FEW_VALUES (edition 5 on COIN_C2 edition 1: 292 values, 16 NO_WAVE, 1,428 FEW_VALUES); every other copy as edition 5 (COIN_C1 372; COIN_C1B 1,984; " |
| T6 20 Jul | 220 | "the 59 minutes: COIN_C2 448 values, 360 NO_WAVE, 18 FEW_VALUES (edition 5: 126, 4, 696); every other copy as edition 5 (COIN_C1 177; COIN_C1B 944; COIN_C3 1,298; COIN_C10 354 LEADER; COIN_C5 235 value" |
| T2 | 228 | "edges_check_v14 --producer TRUTH_COPIES --tag TRUTH_COPIES --card ../registers/CARD_TRUTH_COPIES_V7.md --selftest, job 6666 / in hb/FID.txt and the package return" |
| T1 | 229 | "work_FID/pair_fid_v4.py (4c3166c2f8672e38), job 6636: case E33 through prod_TRUTH_COPIES_v3 (P1 one fid per row, the planted fire's; P2 the two fires' rows equal but the fid; P3 the flags = join(the p" |
| T3 20260917 | 231 | "job 6621 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 18815 rows equal but the flag, " |
| T3 20260720 | 232 | "job 6622 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 8378 rows equal but the flag, t" |
| T4 20260917 | 233 | "job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files / 18815 rows stamped, 0 refused, 0 without a fid: PASS" |
| T4 20260720 | 234 | "job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files / 8378 rows stamped, 0 refused, 0 without a fid: PASS" |
| T5 20260917 | 235 | "day() hash in job 6621, against the recorded T5 / de5e5d41e843d210 EQUAL (recorded de5e5d41e843d210); the written text 07dc3e18e457d1e6 (the rebuild must give the same text)" |
| T5 20260720 | 236 | "day() hash in job 6622, against the recorded T5 / f3a84ee039e074fb EQUAL (recorded f3a84ee039e074fb); the written text b077d44cd3fe8cb2 (the rebuild must give the same text)" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/check_c1b_pickle_v1.py | NOT IN code/ | 209 |
| code/drive_l0b_TRUTH_COPIES_v4.py | NOT IN code/ | 221 |
| code/edges_check_v14.py | e19171305bb52189 | 188, 199 |
| code/oracle_TRUTH_COPIES_v2.py | 2dbde0777bdc2446 | 188, 199 |
| code/pair_fid_v4.py | NOT IN code/ | 229 |
| code/prod_TRUTH_COPIES_v2.py | ef622f6a0e24fdf5 | 187, 200 |
| code/prove_TRUTH_COPIES_v2.py | 0a2f6e4d3a717192 | 187, 200 |
| code/t3_TC_v2.py | NOT IN code/ | 190 |
| code/t3_TC_v3.py | NOT IN code/ | 190, 215 |
| code/t3_fid_v4.py | NOT IN code/ | 231, 232 |
| code/t4_fid_v1.py | NOT IN code/ | 233, 234 |
| work_CC2/JOB6360.log | bfa9b8105c6b9c30 | 222 |
| work_CC2/drive_l0b_TRUTH_COPIES_v4.py | 11fdb4e8800a6a5d | 221 |
| work_CC2/rows_C2v2_20260720/COIN_C2.pkl | 29e36a1fda92fce3 | 216 |
| work_CC2/rows_C2v2_20260917/COIN_C2.pkl | 43c83aa855fad788 | 215 |
| work_FID/pair_fid_v4.py | 4c3166c2f8672e38 | 229 |
| work_FID/t3_fid_v4.py | c2a7c0c58c341f06 | 231, 232 |
| work_FID/t4_fid_v1.py | b32c2f67d5eafa11 | 233, 234 |
| work_P2B/check_c1b_pickle_v1.py | 6c1b2c4449af4eaf | 209 |
| work_P2B/t3_TC_v2.py | 61458f88903dd060 | 190 |
| work_P2B/t3_TC_v3.py | 465b33ea2fdd7bc7 | 215 |
| work_TC/rows_20260917 | DIR | 209, 215 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 5115 | orch1_20260817/runner/Q_V1/logs/5115_judge_TC_rows.status; orch1_20260817/runner/Q_V1/logs/5115_judge_TC_rows.log | 209 |
| 5129 | orch1_20260817/runner/Q_V2/logs/5129_judge_TC_c1b.log; orch1_20260817/runner/Q_V2/logs/5129_judge_TC_c1b.status | 209 |
| 5974 | orch1_20260817/runner/Q_HEAVY/logs/5974_judge_P2B_TCin_c1c3_20260720.log; orch1_20260817/runner/Q_HEAVY/logs/5974_judge_P2B_TCin_c1c3_20260720.status | 203, 216 |
| 5975 | orch1_20260817/runner/Q_FAST/logs/5975_judge_P2B_TCin_c1b_20260720.status; orch1_20260817/runner/Q_FAST/logs/5975_judge_P2B_TCin_c1b_20260720.log | 216 |
| 6071 | orch1_20260817/runner/Q_FAST/logs/6071_judge_P2B_TCv2_t3_20260917.status; orch1_20260817/runner/Q_FAST/logs/6071_judge_P2B_TCv2_t3_20260917.log | 202, 215 |
| 6072 | orch1_20260817/runner/Q_V2/logs/6072_judge_P2B_TCv2_t3_20260720.status; orch1_20260817/runner/Q_V2/logs/6072_judge_P2B_TCv2_t3_20260720.log | 203 |
| 6081 | orch1_20260817/runner/Q_JUDGE/logs/6081_judge_P2B_TCv2_t3b_20260720.log; orch1_20260817/runner/Q_JUDGE/logs/6081_judge_P2B_TCv2_t3b_20260720.status | 203 |
| 6086 | orch1_20260817/runner/Q_BUILD/logs/6086_judge_l0b_TRUTH_COPIES.status; orch1_20260817/runner/Q_BUILD/logs/6086_judge_l0b_TRUTH_COPIES.log | 209 |
| 6131 | orch1_20260817/runner/Q_V2/logs/6131_judge_P2B_C1B_pickle_check.log; orch1_20260817/runner/Q_V2/logs/6131_judge_P2B_C1B_pickle_check.status | 209 |
| 6355 | orch1_20260817/runner/Q_V3/logs/6355_judge_l0b_COIN_C2.log; orch1_20260817/runner/Q_V3/logs/6355_judge_l0b_COIN_C2.status | 215 |
| 6356 | orch1_20260817/runner/Q_HEAVY/logs/6356_judge_l0b_COIN_C2_20260720.log; orch1_20260817/runner/Q_HEAVY/logs/6356_judge_l0b_COIN_C2_20260720.status | 216 |
| 6357 | orch1_20260817/runner/Q_HEAVY/logs/6357_judge_CC2_TCv2_t3_20260917.status; orch1_20260817/runner/Q_HEAVY/logs/6357_judge_CC2_TCv2_t3_20260917.log | 215, 221 |
| 6359 | orch1_20260817/runner/Q_HEAVY/logs/6359_judge_l0b_TRUTH_COPIES.status; orch1_20260817/runner/Q_HEAVY/logs/6359_judge_l0b_TRUTH_COPIES.log | 221 |
| 6360 | orch1_20260817/runner/Q_FAST/logs/6360_judge_l0b_TRUTH_COPIES_20260720.status; orch1_20260817/runner/Q_FAST/logs/6360_judge_l0b_TRUTH_COPIES_20260720.log | 222 |
| 6416 | orch1_20260817/runner/Q_FAST/logs/6416_judge_CC2_TCv2_t3_20260720.log; orch1_20260817/runner/Q_FAST/logs/6416_judge_CC2_TCv2_t3_20260720.status | 216, 222 |
| 6621 | orch1_20260817/runner/Q_V1/logs/6621_judge_FID_t3_TRUTH_COPIES_20260917.status; orch1_20260817/runner/Q_V1/logs/6621_judge_FID_t3_TRUTH_COPIES_20260917.log | 231, 235 |
| 6622 | orch1_20260817/runner/Q_V2/logs/6622_judge_FID_t3_TRUTH_COPIES_20260720.log; orch1_20260817/runner/Q_V2/logs/6622_judge_FID_t3_TRUTH_COPIES_20260720.status | 232, 236 |
| 6636 | orch1_20260817/runner/Q_V3/logs/6636_judge_FID_t1_pairs.status; orch1_20260817/runner/Q_V3/logs/6636_judge_FID_t1_pairs.log | 229, 230 |
| 6659 | orch1_20260817/runner/Q_BUILD/logs/6659_judge_FID_t3tp_t4.status; orch1_20260817/runner/Q_BUILD/logs/6659_judge_FID_t3tp_t4.log | 233, 234 |
| 6666 | orch1_20260817/runner/Q_HEAVY/logs/6666_judge_FID_t2_cards.status; orch1_20260817/runner/Q_HEAVY/logs/6666_judge_FID_t2_cards.log | 228 |

Heartbeat lines named: hb/FID.txt.

## 8. Interfaces: who reads TRUTH_COPIES, and how

| reader | what it reads | how | source |
|---|---|---|---|
| PREP_TC4 (prod_TRUTH_COPIES_v2.py) | the code of prod_TRUTH_COPIES_v2 (an import) | t3_TC_v3.py imports prod_TRUTH_COPIES_v2: NOT the edition in force (prod_TRUTH_COPIES_v3.py); which of its functions it calls is not checked here |  grep of t3_TC_v3.py |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- Name only, no import line (a docstring, a comment or a string; nothing read through it): the edition or driver of PREP_TC4 names prod_TRUTH_COPIES_v1, prod_TRUTH_COPIES_v2.
- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming TRUTH_COPIES: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading TRUTH_COPIES's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). TRUTH_COPIES's driver: work_DB2/drivers_v3/drive_db2_TRUTH_COPIES_anyday_v1.py fa85ce051cff15b6, arguments '{D} - {PKL}/rows_C2v2_{D},{PKL}/rows_TCin_c1c3_{D},{PKL}/rows_TCin_c1b_{D} {PKL}/rows_TC4_{D} -', packs style script, MEM 4,000 MB (V23 row TRUTH_COPIES).
- The editions of TRUTH_COPIES in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_TRUTH_COPIES_v1.py | 5d51f6620435d997 | 2026-10-05T06:06:26Z | older |
| code/prod_TRUTH_COPIES_v2.py | ef622f6a0e24fdf5 | 2026-10-05T10:07:14Z | older |
| code/prod_TRUTH_COPIES_v3.py | 0b6fbc4506b26d5c | 2026-10-05T13:22:14Z | in force (V23) |

- The days, from each day folder's parts/TRUTH_COPIES.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | TRUTH_COPIES.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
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
| 20260720 | 20260720_r3 | prod_TRUTH_COPIES_v3.py | 8,378 | 19 | 4d0a267404eefa0c | b69c0052aa1e8096 | NO_T5 | 2026-10-06T00:20:22Z | yes |
| 20260721 | 20260721_r5 | prod_TRUTH_COPIES_v3.py | 9,585 | 20 | 83cc9a177ffa3a66 | cb8b6ff3ed368ab1 | NO_T5 | 2026-10-06T00:37:06Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_TRUTH_COPIES_v3.py | 18,815 | 31 | 0b5d77e21ff9295b | de5e5d41e843d210 | EQUAL | 2026-10-05T14:32:34Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. TRUTH_COPIES's baseline rows (what the push check will read)

The rows TRUTH_COPIES gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| TRUTH_COPIES architecture V1 | registers/ARCH_TRUTH_COPIES_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | TRUTH_COPIES's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing TRUTH_COPIES | the registers it names | - | - |
| TRUTH_COPIES card V7 | registers/CARD_TRUTH_COPIES_V7.md | b4894fa76b60bef9 | 2026-10-05T14:23:49Z | T2 (edges_check_v14 --card) | card part 5 | TRUTH_COPIES's definition, five parts | before reading or changing TRUTH_COPIES | - | - | - |
| TRUTH_COPIES settings V2 | registers/SETTINGS_TRUTH_COPIES_V2.tsv | 573dd5a6090dd074 | 2026-10-05T10:07:14Z | T1, T2 | card part 5 | the settings as data | read by the tests | - | - | - |
| TRUTH_COPIES edges V4 | registers/EDGES_TRUTH_COPIES_V4.tsv | 6b679a1f8fe091ec | 2026-10-05T13:47:54Z | T2 | card part 5 | the 43 edge cases as data | T1 and T2 | - | - | - |
| TRUTH_COPIES oracle_TRUTH_COPIES_v1.py | code/oracle_TRUTH_COPIES_v1.py | 60baf5f4d7f09535 | 2026-10-05T06:02:25Z | - | - | oracle_TRUTH_COPIES_v1.py (the JUDGE lane, agent TC, 5 Oct 2026). PAPER F258. STEP 3 (test), T2: THE INDEPENDENT READING | not named by the card in force or V23 | - | - | - |
| TRUTH_COPIES oracle_TRUTH_COPIES_v2.py | code/oracle_TRUTH_COPIES_v2.py | 2dbde0777bdc2446 | 2026-10-05T10:07:14Z | named in card part 5 | card part 5, lines 188, 199 | oracle_TRUTH_COPIES_v2.py (the JUDGE lane P2B, 5 Oct 2026). PAPER F258. EDITION 2 = oracle_TRUTH_COPIES_v1.py (60baf5f4d | the tests of card part 5 | - | - | - |
| TRUTH_COPIES prod_TRUTH_COPIES_v1.py | code/prod_TRUTH_COPIES_v1.py | 5d51f6620435d997 | 2026-10-05T06:06:26Z | - | - | prod_TRUTH_COPIES_v1.py (the JUDGE lane, agent TC, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF TRUTH_COPIES | history; never for a new build | - | - | - |
| TRUTH_COPIES prod_TRUTH_COPIES_v2.py | code/prod_TRUTH_COPIES_v2.py | ef622f6a0e24fdf5 | 2026-10-05T10:07:14Z | - | - | prod_TRUTH_COPIES_v2.py (the JUDGE lane P2B, 5 Oct 2026). PAPER F258. EDITION 2 = prod_TRUTH_COPIES_v1.py (5d51f6620435d | history; never for a new build | - | - | - |
| TRUTH_COPIES prod_TRUTH_COPIES_v3.py | code/prod_TRUTH_COPIES_v3.py | 0b6fbc4506b26d5c | 2026-10-05T13:22:14Z | T1 to T5 (card part 5) | card part 5, lines 183 on | prod_TRUTH_COPIES_v3.py (FID, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = edition 2 (prod_TRUTH_COPIES_v2.py ef | the edition in force (L0B_EDITIONS_V23) | - | - | l0b_fire_form_v1, prod_TRUTH_COPIES_v2, prod_stamper_v2 |
| TRUTH_COPIES prove_TRUTH_COPIES_v1.py | code/prove_TRUTH_COPIES_v1.py | 91166ed2160ff95b | 2026-10-05T06:10:24Z | - | - | prove_TRUTH_COPIES_v1.py (the JUDGE lane, agent TC, 5 Oct 2026). PAPER F258. STEP 3 (test) of TRUTH_COPIES: | not named by the card in force or V23 | - | - | - |
| TRUTH_COPIES prove_TRUTH_COPIES_v2.py | code/prove_TRUTH_COPIES_v2.py | 0a2f6e4d3a717192 | 2026-10-05T10:07:14Z | named in card part 5 | card part 5, lines 187, 200 | prove_TRUTH_COPIES_v2.py (the JUDGE lane P2B, 5 Oct 2026). PAPER F258. EDITION 2 = prove_TRUTH_COPIES_v1.py (91166ed2160 | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v3/drive_db2_TRUTH_COPIES_anyday_v1.py fa85ce051cff15b6; work_CC2/JOB6360.log bfa9b8105c6b9c30; work_CC2/drive_l0b_TRUTH_COPIES_v4.py 11fdb4e8800a6a5d; work_CC2/rows_C2v2_20260720/COIN_C2.pkl 29e36a1fda92fce3; work_CC2/rows_C2v2_20260917/COIN_C2.pkl 43c83aa855fad788; work_FID/pair_fid_v4.py 4c3166c2f8672e38; work_FID/t3_fid_v4.py c2a7c0c58c341f06; work_FID/t4_fid_v1.py b32c2f67d5eafa11; work_P2B/check_c1b_pickle_v1.py 6c1b2c4449af4eaf; work_P2B/t3_TC_v2.py 61458f88903dd060; work_P2B/t3_TC_v3.py 465b33ea2fdd7bc7.
The shared pieces it runs on get their rows in the unit's SHARED table: code/l0b_fire_form_v1.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of TRUTH_COPIES (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 97 (2026-10-07T13:06:50Z, INSTALL): prod_TRUTH_COPIES_v5.py 952cf97439f0673e; driver ${DATA_DRIVE}/judge_scratch/work_ARC/speed/tc6/drive_db2_TRUTH_COPIES_anyday_v4.py 8bc6d7da7da67ed2; card CARD_TRUTH_COPIES_V9.md 85a72448f9539dc0; status IN.

### 11a. Every installed row of TRUTH_COPIES, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 63 | 2026-10-07T00:39:53Z | SEED | prod_TRUTH_COPIES_v5.py | 952cf97439f0673e | drive_db2_TRUTH_COPIES_anyday_v3.py | 51e706643d870067 | CARD_TRUTH_COPIES_V8.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V27 (DB2, board drv): driver edition, test 8525 (A real root, job 7028 pickles: COIN_C2 EQUAL 5ddc2f46b86f1c40, rows e5eceb7ceee16ab4 = 20260720_r4, digest b69c0052aa1e8096 = its t5_hash; B 37-coin root with a planted COIN_C2 pickle (AAVE removed): DIFFERENT printed beside, rc 0, written); V8: gen_d ... |
| 97 | 2026-10-07T13:06:50Z | INSTALL | prod_TRUTH_COPIES_v5.py | 952cf97439f0673e | drive_db2_TRUTH_COPIES_anyday_v4.py | 8bc6d7da7da67ed2 | CARD_TRUTH_COPIES_V9.md | IN | INSTALL PASS TRUTH_COPIES prod_TRUTH_COPIES_v5.py 952cf97439f0673e jobs 8644,8894; card CARD_TRUTH_COPIES_V9.md 85a72448f9539dc0 | V27 (DB2, board drv): driver edition, test 8525 (A real root, job 7028 pickles: COIN_C2 EQUAL 5ddc2f46b86f1c40, rows e5eceb7ceee16ab4 = 20260720_r4, digest b69c0052aa1e8096 = its t5_hash; B 37-coin root with a planted COIN_C2 pickle (AAVE removed): DIFFERENT printed beside, rc 0, written); V8: gen_d ... |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_TRUTH_COPIES_v1.py | 5d51f6620435d997 | never | prod_TRUTH_COPIES_v1.py (the JUDGE lane, agent TC, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF TRUTH_COPIES, the 71 |
| prod_TRUTH_COPIES_v2.py | ef622f6a0e24fdf5 | never | prod_TRUTH_COPIES_v2.py (the JUDGE lane P2B, 5 Oct 2026). PAPER F258. EDITION 2 = prod_TRUTH_COPIES_v1.py (5d51f6620435d997) from |
| prod_TRUTH_COPIES_v3.py | 0b6fbc4506b26d5c | never | prod_TRUTH_COPIES_v3.py (FID, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = edition 2 (prod_TRUTH_COPIES_v2.py ef622f6a0e24fdf5, imported |
| prod_TRUTH_COPIES_v4.py | 78b01d17ba15fca3 | never | prod_TRUTH_COPIES_v4.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 4, THE CORE = edition 2 (prod_TRUTH_COPIES_v2.py |
| prod_TRUTH_COPIES_v5.py | 952cf97439f0673e | 63, 97 | prod_TRUTH_COPIES_v5.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 5 = edition 3 (prod_TRUTH_COPIES_v3.py 0b6fbc4506b26d5c) |

A new edition of TRUTH_COPIES adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
