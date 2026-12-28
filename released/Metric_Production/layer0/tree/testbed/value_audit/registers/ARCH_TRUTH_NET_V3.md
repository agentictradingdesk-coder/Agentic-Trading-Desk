# TRUTH_NET TRUTH_NET: the architecture document (edition 3)

Edition 3 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_TRUTH_NET_V2.md 07992ebc902f6fda with ONLY section 11 added (every edition of TRUTH_NET, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.


**Edition 2 of this document (HCK2 for the JUDGE, 6 Oct 2026, board gH; FOR ALL 21:41:50Z: an import-only edition comes with ARCH_<P>_V<n+1>.md naming its sha16 in section 0).** = ARCH_TRUTH_NET_V1.md (c35d4247ffba1df2) with section 0 naming the import-only edition code/prod_TRUTH_NET_v3.py (card edition 3): its edition 1 and edition 2 code in one file, with TRUTH_PATH loaded through code/edition_loader_v1.py (the edition in force), never prod_TRUTH_PATH_v1.py by name; no rule, setting, edge case or value changed (its card, part 5 at the end: IMPORT FAST PATH PASS, job 8621). Every section after section 0 is edition 1's, as written then (its producer and driver lines name the files in force then).

## 0. In force for the rebuild of 20 and 21 Jul (the import-only edition; its INSTALL PASS line in registers/CARD_TRUTH_NET_V3.md)

| piece | file | sha16 |
|---|---|---|
| card (edition 3, 248 lines) | registers/CARD_TRUTH_NET_V3.md | e3012a10a8a195c7 |
| settings | registers/SETTINGS_TRUTH_NET_V1.tsv | 61d76ca2742c151a |
| edge cases | registers/EDGES_TRUTH_NET_V2.tsv | affd115b91be9497 |
| producer | code/prod_TRUTH_NET_v3.py | 69ad3702fdbd8964 |
| the list of its names (160) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 10048 to 10207 | f0d591017d6df718 |
| day driver | work_HCK2/drivers/drive_fid_TRUTH_GN_v3.py | 7e88b217dd71b53e |
| its prover (the driver's digest) | code/prove_TRUTH_NET_v3.py | f14732d46ad73cd3 |
| the TRUTH_PATH prover | code/prove_TRUTH_PATH_v5.py | ba1d9393e0d39520 |
| the loader its imports go through | code/edition_loader_v1.py | 175ef84d1e97c41a |

Its pass: hb/HCK2.txt, the IMPORT FAST PATH (day() byte-equal to prod_TRUTH_NET_v2.py eacf3b9da1c64763 on 20 and 21 Jul, T5 the same hash twice), job 8621; the drivers' chain on test roots, job 8639.

## 1. What it is (card part 1, lines 8 to 117)

| question | card lines |
|---|---|
| What it is | 10 to 11 |
| What it is used for | 12 to 13 |
| How to read it | 14 to 19 |
| Who reads it today, and by what rule | 20 to 27 |
| The five decisions | 28 to 29 |
| The settings | 30 to 116 |
| The scale and the limits | 117 |

## 2. The metrics: 160 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 137 to 158). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_TRUTH_NET_V2.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/TRUTH_NET.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 10048 | 34 | 12 | - | N1a N1b N1c N2 N4 N5a N5b N8 E1 E2 E3 E4 E5 E6 E7 E8 E9 E10 E11 E12 E13 E14 E15 E16 E17 E18 E19 E21 E22 (29) | at a fire / at a fire | NO | net_fade_0.5_0.5_60 | yes |
| S01.quotes_off | 10049 | 34 | 12 | 125, 130, 150 | E18 (1) | at a fire / at a fire | NO | - | yes |
| S02 | 10050 | 35 | 12 | 125, 142 | N1a N1b N1c N2 N4 N5a N5b N8 E1 E2 E7 E8 E9 E15 E19 E20 E21 (17) | at a fire / at a fire | NO | net_fade_0.5_0.5_240 | yes |
| S02.quotes_off | 10051 | 35 | 12 | 125, 130, 142, 150 | N1a (1) | at a fire / at a fire | NO | - | yes |
| S03 | 10052 | 36 | 12 | 125, 142 | N8 E2 E14 E16 E21 (5) | at a fire / at a fire | NO | net_fade_0.5_0.75_60 | yes |
| S03.quotes_off | 10053 | 36 | 12 | 125, 130, 142, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S04 | 10054 | 37 | 12 | 125, 142 | E2 E21 (2) | at a fire / at a fire | NO | net_fade_0.5_0.75_240 | yes |
| S04.quotes_off | 10055 | 37 | 12 | 125, 130, 142, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S05 | 10056 | 38 | 12 | 125, 142 | E21 (1) | at a fire / at a fire | NO | net_fade_0.5_1_60 | yes |
| S05.quotes_off | 10057 | 38 | 12 | 125, 130, 142, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S06 | 10058 | 39 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_fade_0.5_1_240 | yes |
| S06.quotes_off | 10059 | 39 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S07 | 10060 | 40 | 12 | - | E13 E21 (2) | at a fire / at a fire | NO | net_fade_0.5_1.5_60 | yes |
| S07.quotes_off | 10061 | 40 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S08 | 10062 | 41 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_fade_0.5_1.5_240 | yes |
| S08.quotes_off | 10063 | 41 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S09 | 10064 | 42 | 12 | - | E13 E21 (2) | at a fire / at a fire | NO | net_fade_0.5_2_60 | yes |
| S09.quotes_off | 10065 | 42 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S10 | 10066 | 43 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_fade_0.5_2_240 | yes |
| S10.quotes_off | 10067 | 43 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S11 | 10068 | 44 | 12 | - | E1 E21 (2) | at a fire / at a fire | NO | net_fade_0.6_0.5_60 | yes |
| S11.quotes_off | 10069 | 44 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S12 | 10070 | 45 | 12 | - | E1 E21 (2) | at a fire / at a fire | NO | net_fade_0.6_0.5_240 | yes |
| S12.quotes_off | 10071 | 45 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S13 | 10072 | 46 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_fade_0.6_0.75_60 | yes |
| S13.quotes_off | 10073 | 46 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S14 | 10074 | 47 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_fade_0.6_0.75_240 | yes |
| S14.quotes_off | 10075 | 47 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S15 | 10076 | 48 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_fade_0.6_1_60 | yes |
| S15.quotes_off | 10077 | 48 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S16 | 10078 | 49 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_fade_0.6_1_240 | yes |
| S16.quotes_off | 10079 | 49 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S17 | 10080 | 50 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_fade_0.6_1.5_60 | yes |
| S17.quotes_off | 10081 | 50 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S18 | 10082 | 51 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_fade_0.6_1.5_240 | yes |
| S18.quotes_off | 10083 | 51 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S19 | 10084 | 52 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_fade_0.6_2_60 | yes |
| S19.quotes_off | 10085 | 52 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S20 | 10086 | 53 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_fade_0.6_2_240 | yes |
| S20.quotes_off | 10087 | 53 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S21 | 10088 | 54 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_fade_0.8_0.5_60 | yes |
| S21.quotes_off | 10089 | 54 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S22 | 10090 | 55 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_fade_0.8_0.5_240 | yes |
| S22.quotes_off | 10091 | 55 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S23 | 10092 | 56 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_fade_0.8_0.75_60 | yes |
| S23.quotes_off | 10093 | 56 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S24 | 10094 | 57 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_fade_0.8_0.75_240 | yes |
| S24.quotes_off | 10095 | 57 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S25 | 10096 | 58 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_fade_0.8_1_60 | yes |
| S25.quotes_off | 10097 | 58 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S26 | 10098 | 59 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_fade_0.8_1_240 | yes |
| S26.quotes_off | 10099 | 59 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S27 | 10100 | 60 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_fade_0.8_1.5_60 | yes |
| S27.quotes_off | 10101 | 60 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S28 | 10102 | 61 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_fade_0.8_1.5_240 | yes |
| S28.quotes_off | 10103 | 61 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S29 | 10104 | 62 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_fade_0.8_2_60 | yes |
| S29.quotes_off | 10105 | 62 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S30 | 10106 | 63 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_fade_0.8_2_240 | yes |
| S30.quotes_off | 10107 | 63 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S31 | 10108 | 64 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_fade_1_0.5_60 | yes |
| S31.quotes_off | 10109 | 64 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S32 | 10110 | 65 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_fade_1_0.5_240 | yes |
| S32.quotes_off | 10111 | 65 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S33 | 10112 | 66 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_fade_1_0.75_60 | yes |
| S33.quotes_off | 10113 | 66 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S34 | 10114 | 67 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_fade_1_0.75_240 | yes |
| S34.quotes_off | 10115 | 67 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S35 | 10116 | 68 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_fade_1_1_60 | yes |
| S35.quotes_off | 10117 | 68 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S36 | 10118 | 69 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_fade_1_1_240 | yes |
| S36.quotes_off | 10119 | 69 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S37 | 10120 | 70 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_fade_1_1.5_60 | yes |
| S37.quotes_off | 10121 | 70 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S38 | 10122 | 71 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_fade_1_1.5_240 | yes |
| S38.quotes_off | 10123 | 71 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S39 | 10124 | 72 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_fade_1_2_60 | yes |
| S39.quotes_off | 10125 | 72 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S40 | 10126 | 73 | 12 | - | N2 E21 (2) | at a fire / at a fire | NO | net_fade_1_2_240 | yes |
| S40.quotes_off | 10127 | 73 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S41 | 10128 | 74 | 12 | - | N1a N1b N2 E14 E16 E17 E21 E22 (8) | at a fire / at a fire | NO | net_ride_0.5_0.5_60 | yes |
| S41.quotes_off | 10129 | 74 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S42 | 10130 | 75 | 12 | - | N1b E21 (2) | at a fire / at a fire | NO | net_ride_0.5_0.5_240 | yes |
| S42.quotes_off | 10131 | 75 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S43 | 10132 | 76 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_0.5_0.75_60 | yes |
| S43.quotes_off | 10133 | 76 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S44 | 10134 | 77 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_0.5_0.75_240 | yes |
| S44.quotes_off | 10135 | 77 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S45 | 10136 | 78 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_0.5_1_60 | yes |
| S45.quotes_off | 10137 | 78 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S46 | 10138 | 79 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_0.5_1_240 | yes |
| S46.quotes_off | 10139 | 79 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S47 | 10140 | 80 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_0.5_1.5_60 | yes |
| S47.quotes_off | 10141 | 80 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S48 | 10142 | 81 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_0.5_1.5_240 | yes |
| S48.quotes_off | 10143 | 81 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S49 | 10144 | 82 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_0.5_2_60 | yes |
| S49.quotes_off | 10145 | 82 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S50 | 10146 | 83 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_0.5_2_240 | yes |
| S50.quotes_off | 10147 | 83 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S51 | 10148 | 84 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_0.6_0.5_60 | yes |
| S51.quotes_off | 10149 | 84 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S52 | 10150 | 85 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_0.6_0.5_240 | yes |
| S52.quotes_off | 10151 | 85 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S53 | 10152 | 86 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_0.6_0.75_60 | yes |
| S53.quotes_off | 10153 | 86 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S54 | 10154 | 87 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_0.6_0.75_240 | yes |
| S54.quotes_off | 10155 | 87 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S55 | 10156 | 88 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_0.6_1_60 | yes |
| S55.quotes_off | 10157 | 88 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S56 | 10158 | 89 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_0.6_1_240 | yes |
| S56.quotes_off | 10159 | 89 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S57 | 10160 | 90 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_0.6_1.5_60 | yes |
| S57.quotes_off | 10161 | 90 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S58 | 10162 | 91 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_0.6_1.5_240 | yes |
| S58.quotes_off | 10163 | 91 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S59 | 10164 | 92 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_0.6_2_60 | yes |
| S59.quotes_off | 10165 | 92 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S60 | 10166 | 93 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_0.6_2_240 | yes |
| S60.quotes_off | 10167 | 93 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S61 | 10168 | 94 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_0.8_0.5_60 | yes |
| S61.quotes_off | 10169 | 94 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S62 | 10170 | 95 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_0.8_0.5_240 | yes |
| S62.quotes_off | 10171 | 95 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S63 | 10172 | 96 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_0.8_0.75_60 | yes |
| S63.quotes_off | 10173 | 96 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S64 | 10174 | 97 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_0.8_0.75_240 | yes |
| S64.quotes_off | 10175 | 97 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S65 | 10176 | 98 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_0.8_1_60 | yes |
| S65.quotes_off | 10177 | 98 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S66 | 10178 | 99 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_0.8_1_240 | yes |
| S66.quotes_off | 10179 | 99 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S67 | 10180 | 100 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_0.8_1.5_60 | yes |
| S67.quotes_off | 10181 | 100 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S68 | 10182 | 101 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_0.8_1.5_240 | yes |
| S68.quotes_off | 10183 | 101 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S69 | 10184 | 102 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_0.8_2_60 | yes |
| S69.quotes_off | 10185 | 102 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S70 | 10186 | 103 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_0.8_2_240 | yes |
| S70.quotes_off | 10187 | 103 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S71 | 10188 | 104 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_1_0.5_60 | yes |
| S71.quotes_off | 10189 | 104 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S72 | 10190 | 105 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_1_0.5_240 | yes |
| S72.quotes_off | 10191 | 105 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S73 | 10192 | 106 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_1_0.75_60 | yes |
| S73.quotes_off | 10193 | 106 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S74 | 10194 | 107 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_1_0.75_240 | yes |
| S74.quotes_off | 10195 | 107 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S75 | 10196 | 108 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_1_1_60 | yes |
| S75.quotes_off | 10197 | 108 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S76 | 10198 | 109 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_1_1_240 | yes |
| S76.quotes_off | 10199 | 109 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S77 | 10200 | 110 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_1_1.5_60 | yes |
| S77.quotes_off | 10201 | 110 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S78 | 10202 | 111 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_1_1.5_240 | yes |
| S78.quotes_off | 10203 | 111 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S79 | 10204 | 112 | 12 | - | E21 (1) | at a fire / at a fire | NO | net_ride_1_2_60 | yes |
| S79.quotes_off | 10205 | 112 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |
| S80 | 10206 | 113 | 12 | - | N1a N2 E21 (3) | at a fire / at a fire | NO | net_ride_1_2_240 | yes |
| S80.quotes_off | 10207 | 113 | 12 | 125, 130, 150 | none (0) | at a fire / at a fire | NO | - | yes |

Notes, each with its source:
- 160 of the 160 register names are built on 21 Jul.
- Fifths NO (register column fifths): 160 names: S01, S01.quotes_off, S02, S02.quotes_off, S03, S03.quotes_off, S04, S04.quotes_off, S05, S05.quotes_off, S06, S06.quotes_off and 148 more (the table).
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 118 to 136)

- Part 2's headings: **Inputs** line 120; **Outputs** line 127.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_TRUTH_NET_v2.py): prod_TRUTH_NET_v1 (NOT the edition in force: prod_TRUTH_NET_v2.py); prod_stamper_v2.
- Its driver work_DB2/drivers_v3/drive_db2_ruled_v1.py (sha16 on disk 193b740d31eebcd5) names: no producer code.
- Code of code/ it imports: l0b_fire_form_v1.py ddabd763d8519738, prod_TRUTH_NET_v1.py c8ea830df625f4a1, prod_stamper_v2.py 3dbca3dc161f813a.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/TRUTH_NET.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 6881 | - |
| driver | drive_db2_ruled_v1.py | 193b740d31eebcd5 |
| driver | day_build_v25.py | be9535529946ec83 |
| edition | prod_TRUTH_NET_v2.py | eacf3b9da1c64763 |
| settings | - | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 118 to 136)

- Part 2's output lines: **Outputs** line 127.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): TRUTH_NET.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/TRUTH_NET.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/TRUTH_NET.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/TRUTH_NET.manifest.tsv of each day folder: 18,400 rows, 160 names, 21 coins on 20260720; 16,000 rows, 160 names, 23 coins on 20260721; 34,080 rows, 160 names, 31 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming TRUTH_NET: 186, 219, 273, 408, 625.

## 5. How it is computed (card part 3, lines 137 to 158)

- Part 3's headings: **Source.** line 139; **Processing.** line 141; **Choices no record decides** line 153.
- In the code: 1 lines marked '# M:' (1 different names) in code/prod_TRUTH_NET_v2.py (grep).
- Lines of the card holding the word OPEN: 145, 146, 153, 154, 155.

## 6. Edge cases (card part 4, lines 159 to 208; registers/EDGES_TRUTH_NET_V2.tsv affd115b91be9497)

- 30 cases in EDGES_TRUTH_NET_V2.tsv: 8 shared input cases (N ids) and 22 own cases (E ids).
- Part 4's headings: **TRUTH_NET's own cases:** line 176.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 209 to 234)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 213 | "each case planted (code/plant_TR_v1.py), TRUTH_PATH run on it, its rows handed to TRUTH_NET (day(), or at() for read+) / every setting the case is about gives its exact answer, flags, stated stamps an" |
| T2 Two readings | 214 | "each case through the independent reading (code/oracle_TRUTH_NET_v1.py on oracle_TRUTH_PATH_v2's reading), before building: edges_check_v14.py --card / it equals the hand answer" |
| T3 Real day | 215 | "20260917: every fire of the positions list and of the engine list, fade and ride, all 80 plans and the quotes beside, against the reading run on the readers' rows (oracle_TRUTH_PATH_v2.reading_rows, t" |
| T4 Stamps and empties | 216 | "every value of T3 through stamp_rows / the 8 stamps filled; empty never 0; known_at never after as_of" |
| T5 Same bytes | 217 | "the day built twice / the same hash" |
| T6 Levels | 218 | "from T3 / the scale written into part 1" |
| T2 | 224 | "edges_check_v14 --producer TRUTH_NET --tag TRUTH_NET --card ../registers/CARD_TRUTH_NET_V2.md --selftest, job 6666 / in hb/FID.txt and the package return" |
| T1 | 225 | "work_FID/pair_fid_v4.py (4c3166c2f8672e38), job 6636: case E22 through prod_TRUTH_NET_v2 (P1 one fid per row, the planted fire's; P2 the two fires' rows equal but the fid; P3 the flags = join(the prod" |
| T3 20260917 | 227 | "job 6613 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 34080 rows equal but the flag, " |
| T3 20260720 | 228 | "job 6614 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 18400 rows equal but the flag, " |
| T4 20260917 | 229 | "job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files / 34080 rows stamped, 0 refused, 0 without a fid: PASS" |
| T4 20260720 | 230 | "job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files / 18400 rows stamped, 0 refused, 0 without a fid: PASS" |
| T5 20260917 | 231 | "day() hash in job 6613, against the recorded T5 / 1f0fc793ff162ae5 EQUAL (recorded 1f0fc793ff162ae5); the written text 0784ff81539a05c2 (the rebuild must give the same text)" |
| T5 20260720 | 232 | "day() hash in job 6614, against the recorded T5 / 86e1c116098f2c5e NO_T5 (recorded None); the written text e456c9c1a1fbeb76 (the rebuild must give the same text)" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 214 |
| code/oracle_TRUTH_NET_v1.py | 2806932553b8f453 | 214 |
| code/pair_fid_v4.py | NOT IN code/ | 225 |
| code/plant_TR_v1.py | 32f299222bc49051 | 213 |
| code/t3_fid_v4.py | NOT IN code/ | 227, 228 |
| code/t4_fid_v1.py | NOT IN code/ | 229, 230 |
| work_FID/pair_fid_v4.py | 4c3166c2f8672e38 | 225 |
| work_FID/t3_fid_v4.py | c2a7c0c58c341f06 | 227, 228 |
| work_FID/t4_fid_v1.py | b32c2f67d5eafa11 | 229, 230 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 6613 | orch1_20260817/runner/Q_V2/logs/6613_judge_FID_t3_TRUTH_NET_20260917.status; orch1_20260817/runner/Q_V2/logs/6613_judge_FID_t3_TRUTH_NET_20260917.log | 227, 231 |
| 6614 | orch1_20260817/runner/Q_HEAVY/logs/6614_judge_FID_t3_TRUTH_NET_20260720.status; orch1_20260817/runner/Q_HEAVY/logs/6614_judge_FID_t3_TRUTH_NET_20260720.log | 228, 232 |
| 6636 | orch1_20260817/runner/Q_V3/logs/6636_judge_FID_t1_pairs.status; orch1_20260817/runner/Q_V3/logs/6636_judge_FID_t1_pairs.log | 225, 226 |
| 6659 | orch1_20260817/runner/Q_BUILD/logs/6659_judge_FID_t3tp_t4.status; orch1_20260817/runner/Q_BUILD/logs/6659_judge_FID_t3tp_t4.log | 229, 230 |
| 6666 | orch1_20260817/runner/Q_HEAVY/logs/6666_judge_FID_t2_cards.status; orch1_20260817/runner/Q_HEAVY/logs/6666_judge_FID_t2_cards.log | 224 |

Heartbeat lines named: hb/FID.txt.

## 8. Interfaces: who reads TRUTH_NET, and how

| reader | what it reads | how | source |
|---|---|---|---|
| WORDS (prod_WORDS_v7.py) | TRUTH_NET's built part | handed in by the day build | V23 row WORDS, column needs: TRUTH_NET |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming TRUTH_NET: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading TRUTH_NET's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). TRUTH_NET's driver: work_DB2/drivers_v3/drive_db2_ruled_v1.py 193b740d31eebcd5, arguments 'registers/RULED_FIRES_V2.tsv 38f741a3a12a2d28 main ${DATA_DRIVE}/judge_scratc', packs style script, MEM 20,100 MB (V23 row TRUTH_NET).
- The editions of TRUTH_NET in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_TRUTH_NET_v1.py | c8ea830df625f4a1 | 2026-10-05T04:01:03Z | older |
| code/prod_TRUTH_NET_v2.py | eacf3b9da1c64763 | 2026-10-05T13:08:21Z | in force (V23) |

- The days, from each day folder's parts/TRUTH_NET.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | TRUTH_NET.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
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
| 20260720 | 20260720_r3 | prod_TRUTH_NET_v2.py | 18,400 | 21 | 05567116d5a827d8 | 86e1c116098f2c5e | NO_T5 | 2026-10-05T14:39:55Z | yes |
| 20260721 | 20260721_r5 | prod_TRUTH_NET_v2.py | 16,000 | 23 | 8f62e4b9bdca15e3 | da76a53f7ecfa7ba | NO_T5 | 2026-10-05T21:16:48Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_TRUTH_NET_v2.py | 34,080 | 31 | c6a214d290cf0cc5 | 1f0fc793ff162ae5 | EQUAL | 2026-10-05T14:36:48Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. TRUTH_NET's baseline rows (what the push check will read)

The rows TRUTH_NET gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| TRUTH_NET architecture V1 | registers/ARCH_TRUTH_NET_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | TRUTH_NET's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing TRUTH_NET | the registers it names | - | - |
| TRUTH_NET card V2 | registers/CARD_TRUTH_NET_V2.md | 6a81c6e1e55f89f5 | 2026-10-05T14:23:49Z | T2 (edges_check_v14 --card) | card part 5 | TRUTH_NET's definition, five parts | before reading or changing TRUTH_NET | - | - | - |
| TRUTH_NET settings V1 | registers/SETTINGS_TRUTH_NET_V1.tsv | 61d76ca2742c151a | 2026-10-05T03:39:01Z | T1, T2 | card part 5 | the settings as data | read by the tests | - | - | - |
| TRUTH_NET edges V2 | registers/EDGES_TRUTH_NET_V2.tsv | affd115b91be9497 | 2026-10-05T13:47:54Z | T2 | card part 5 | the 30 edge cases as data | T1 and T2 | - | - | - |
| TRUTH_NET oracle_TRUTH_NET_v1.py | code/oracle_TRUTH_NET_v1.py | 2806932553b8f453 | 2026-10-05T03:44:48Z | named in card part 5 | card part 5, lines 214 | oracle_TRUTH_NET_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test), T2: THE INDEPENDENT READING OF TRUTH_NET | the tests of card part 5 | - | - | - |
| TRUTH_NET prod_TRUTH_NET_v1.py | code/prod_TRUTH_NET_v1.py | c8ea830df625f4a1 | 2026-10-05T04:01:03Z | - | - | prod_TRUTH_NET_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF TRUTH_NET, written from i | history; never for a new build | - | - | - |
| TRUTH_NET prod_TRUTH_NET_v2.py | code/prod_TRUTH_NET_v2.py | eacf3b9da1c64763 | 2026-10-05T13:08:21Z | T1 to T5 (card part 5) | card part 5, lines 209 on | prod_TRUTH_NET_v2.py (FID, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_TRUTH_NET_v1.py c8ea830d | the edition in force (L0B_EDITIONS_V23) | - | - | l0b_fire_form_v1, prod_TRUTH_NET_v1, prod_stamper_v2 |
| TRUTH_NET prove_TRUTH_NET_v1.py | code/prove_TRUTH_NET_v1.py | 8401f9a7fcf8b5a8 | 2026-10-05T04:01:03Z | - | - | prove_TRUTH_NET_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test) of TRUTH_NET, the form of prove_TRUTH_GRAD | not named by the card in force or V23 | - | - | - |
| TRUTH_NET prove_TRUTH_NET_v2.py | code/prove_TRUTH_NET_v2.py | ad2571966ca50fd1 | 2026-10-05T04:06:00Z | - | - | prove_TRUTH_NET_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. Edition 2 = edition 1 (8401f9a7fcf8b5a8) whose T3 stoppe | not named by the card in force or V23 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v3/drive_db2_ruled_v1.py 193b740d31eebcd5; work_FID/pair_fid_v4.py 4c3166c2f8672e38; work_FID/t3_fid_v4.py c2a7c0c58c341f06; work_FID/t4_fid_v1.py b32c2f67d5eafa11.
The shared pieces it runs on get their rows in the unit's SHARED table: code/l0b_fire_form_v1.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of TRUTH_NET (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 178 (2026-10-07T19:08:41Z, INSTALL): prod_TRUTH_NET_v3.py 69ad3702fdbd8964; driver ${DATA_DRIVE}/judge_scratch/work_DB2/drivers_v3/drive_db2_ruled_v1.py 193b740d31eebcd5; card CARD_TRUTH_NET_V4.md 3f79a132f2d8c3b7; status IN.

### 11a. Every installed row of TRUTH_NET, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 44 | 2026-10-07T00:39:53Z | SEED | prod_TRUTH_NET_v3.py | 69ad3702fdbd8964 | drive_db2_ruled_v1.py | 193b740d31eebcd5 | CARD_TRUTH_NET_V3.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V7: TRUTH_PATH v1 of D inside; V8: its own run id; V10: RULED_FIRES_V2 (21 Jul 100) |
| 90 | 2026-10-07T12:19:51Z | INSTALL | prod_TRUTH_NET_v3.py | 69ad3702fdbd8964 | drive_db2_ruled_v1.py | 193b740d31eebcd5 | CARD_TRUTH_NET_V4.md | IN | INSTALL PASS TRUTH_NET prod_TRUTH_NET_v3.py 69ad3702fdbd8964 jobs 8621,8857,8874; card CARD_TRUTH_NET_V4.md 3f79a132f2d8c3b7 | V7: TRUTH_PATH v1 of D inside; V8: its own run id; V10: RULED_FIRES_V2 (21 Jul 100) |
| 178 | 2026-10-07T19:08:41Z | INSTALL | prod_TRUTH_NET_v3.py | 69ad3702fdbd8964 | drive_db2_ruled_v1.py | 193b740d31eebcd5 | CARD_TRUTH_NET_V4.md | IN | INSTALL PASS TRUTH_NET prod_TRUTH_NET_v3.py 69ad3702fdbd8964 jobs 8621,8857,8874; card CARD_TRUTH_NET_V4.md 3f79a132f2d8c3b7 | JUDGE 7 Oct 2026 (FOR ALL): argv register RULED_FIRES_V2 38f741a3a12a2d28 -> RULED_FIRES_V3 58c2bde8d2e8fd5d (every day 22 Jul to 19 Sep ruled, job 9425); nothing else changed (row 90) |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_TRUTH_NET_v1.py | c8ea830df625f4a1 | never | prod_TRUTH_NET_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF TRUTH_NET, written from its card |
| prod_TRUTH_NET_v2.py | eacf3b9da1c64763 | never | prod_TRUTH_NET_v2.py (FID, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_TRUTH_NET_v1.py c8ea830df625f4a1, |
| prod_TRUTH_NET_v3.py | 69ad3702fdbd8964 | 44, 90, 178 | prod_TRUTH_NET_v3.py (HCK2 for the JUDGE, 6 Oct 2026, board gH; PAPER F258). EDITION 3, IMPORT ONLY (FOR ALL 21:41:50Z, |

A new edition of TRUTH_NET adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
