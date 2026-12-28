# A6 liq_ladder: the architecture document (edition 3)

Edition 3 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_A6_V2.md 377d9891648402a7 with ONLY section 11 added (every edition of A6, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Edition 2 (E1R for the JUDGE, 7 Oct 2026, board spR, SPEED): section 0 names the edition in force, prod_A6_v3.py, its card edition 4 and its build (a cut edition, packs style parts); every other line is edition 1's (the card's lines 1 to 219 are edition 3's, unchanged). Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.

## 0. In force (registers/L0B_EDITIONS_V23.tsv 1ebab7f340067d30, row A6)

| piece | file | sha16 |
|---|---|---|
| card (edition 4, 244 lines: edition 3 + part 5b, rules 18 and 19) | registers/CARD_A6_V4.md | 21f831e73fc07bdb |
| settings | registers/SETTINGS_A6_V1.tsv | 370f026055fbedbd |
| edge cases (36) | registers/EDGES_A6_V2.tsv | 51449cadd7d0307c |
| producer (edition 4 of the card: rules 18 and 19) | code/prod_A6_v3.py | 5163a44563bc5f15 |
| the T5 digest of the build | code/digest_A6_v1.py | e0ac3d0dffa1938d |
| the list of its names (74) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 74 to 147 | f0d591017d6df718 |
| day driver (packs style parts: the producer's run_day, E2's parts of D-14 to D) | code/prod_A6_v3.py | 5163a44563bc5f15 |

Kind basic, needs -, status IN, MEM 18,300 MB, 61.7 s on 20 Jul (V23 row A6: kind, needs, status, mem_mb, seconds_20jul).

Edition history: card lines 3; edition 4: card part 5b (prod_A6_v3.py: E2 from its parts, rule 18; the passed days leave the caches, rule 19; needs E2; jobs 8968, 9005). The row: work_E1R/spA6/install/ROW_A6_V3.tsv.

## 1. What it is (card part 1, lines 7 to 99)

| question | card lines |
|---|---|
| What it is | 9 to 10 |
| What it is used for | 11 to 12 |
| How to read it | 13 to 19 |
| Who reads it today, and by what rule | 20 to 31 |
| The five decisions | 32 to 41 |
| The settings | 42 to 97 |
| The scale and the limits: | 98 to 99 |

## 2. The metrics: 74 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 120 to 154). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_A6_V2.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/A6.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 74 | 46 | 11 | 113 | E1 E2 E3 E7 E28 E30 E36 E49 E50 N1 N2 N4 N5 N6 N8 E60 E61 E62 E63 E64 E65 E66 E68 E71 E72 E74 E75 E76 E77 E80 (30) | 60 s / 60 s | YES | m1_long_1pct_usd, coin.m1_long_1pct_usd | yes |
| S02 | 75 | 47 | 11 | 106, 113, 118, 122, 127, 137 | E1 E28 E30 N2 E60 E61 E64 E74 (8) | 60 s / 60 s | YES | m1_long_1pct_share, coin.m1_long_1pct_share | yes |
| S03 | 76 | 48 | 11 | 113 | E1 E28 E30 E60 E62 E66 E75 (7) | 60 s / 60 s | YES | m1_long_2pct_usd, coin.m1_long_2pct_usd | yes |
| S04 | 77 | 49 | 11 | 113 | E1 E28 E30 E60 (4) | 60 s / 60 s | YES | m1_long_2pct_share, coin.m1_long_2pct_share | yes |
| S05 | 78 | 50 | 11 | 113 | E1 E28 E30 E60 (4) | 60 s / 60 s | YES | m1_long_3pct_usd, coin.m1_long_3pct_usd | yes |
| S06 | 79 | 51 | 11 | 113 | E1 E28 E30 E60 (4) | 60 s / 60 s | YES | m1_long_3pct_share, coin.m1_long_3pct_share | yes |
| S07 | 80 | 52 | 11 | 113 | E1 E28 E30 E60 E62 E66 E75 (7) | 60 s / 60 s | YES | m1_long_5pct_usd, coin.m1_long_5pct_usd | yes |
| S08 | 81 | 53 | 11 | 113 | E1 E28 E30 E60 (4) | 60 s / 60 s | YES | m1_long_5pct_share, coin.m1_long_5pct_share | yes |
| S09 | 82 | 54 | 11 | 113 | E1 E28 E30 E60 E62 E64 E67 E75 (8) | 60 s / 60 s | YES | m1_short_1pct_usd, coin.m1_short_1pct_usd | yes |
| S10 | 83 | 55 | 11 | 113 | E1 E28 E30 E60 E64 (5) | 60 s / 60 s | YES | m1_short_1pct_share, coin.m1_short_1pct_share | yes |
| S11 | 84 | 56 | 11 | 113 | E1 E28 E30 E60 E75 (5) | 60 s / 60 s | YES | m1_short_2pct_usd, coin.m1_short_2pct_usd | yes |
| S12 | 85 | 57 | 11 | 113 | E1 E28 E30 E60 (4) | 60 s / 60 s | YES | m1_short_2pct_share, coin.m1_short_2pct_share | yes |
| S13 | 86 | 58 | 11 | 113 | E1 E28 E30 E60 E75 (5) | 60 s / 60 s | YES | m1_short_3pct_usd, coin.m1_short_3pct_usd | yes |
| S14 | 87 | 59 | 11 | 113 | E1 E28 E30 E60 (4) | 60 s / 60 s | YES | m1_short_3pct_share, coin.m1_short_3pct_share | yes |
| S15 | 88 | 60 | 11 | 113 | E1 E28 E30 E60 E75 (5) | 60 s / 60 s | YES | m1_short_5pct_usd, coin.m1_short_5pct_usd | yes |
| S16 | 89 | 61 | 11 | 113 | E1 E28 E30 E60 (4) | 60 s / 60 s | YES | m1_short_5pct_share, coin.m1_short_5pct_share | yes |
| S17 | 90 | 62 | 11 | 113 | E1 E28 E30 N2 E60 E61 E64 E65 (8) | 60 s / 60 s | NO | m1_placed_share, coin.m1_placed_share | yes |
| S18 | 91 | 63 | 11 | 113 | E1 E28 E30 E64 E73 (5) | 60 s / 60 s | YES | m1_prints_long_n | yes |
| S19 | 92 | 64 | 11 | 113 | E1 E28 E30 E67 (4) | 60 s / 60 s | YES | m1_prints_short_n | yes |
| S20 | 93 | 65 | 11, 40 | 113 | E1 E28 E30 E64 E65 E66 E67 (7) | 60 s / 60 s | YES | m1_prints_matched_n | yes |
| S21 | 94 | 66 | 11, 40 | 113 | E1 E28 E30 E64 E65 E66 E67 (7) | 60 s / 60 s | YES | m1_prints_level_reached_n | yes |
| S22 | 95 | 67 | 11 | 113 | E1 E28 E30 E62 E63 (5) | 60 s / 60 s | YES | m1_crossed_long_units | yes |
| S23 | 96 | 68 | 11 | 113 | E1 E28 E30 (3) | 60 s / 60 s | YES | m1_crossed_short_units | yes |
| S24 | 97 | 69 | 11 | 113 | E1 E2 E3 E28 E30 E50 N5 E60 E61 E62 E65 E74 (12) | 60 s / 60 s | YES | m1_added_units | yes |
| S25 | 98 | 70 | 11, 96 | 113, 136 | E1 E28 E30 E50 N1 N6 E60 E69 E70 E72 E76 E77 E78 E79 E80 (15) | 60 s / 60 s | YES | m1_mkt_long_1pct_usd_sum | yes |
| S25.coverage | 99 | 70 | 11, 96 | 113, 114, 136 | E28 N1 N6 E60 E72 E78 E80 (7) | 60 s / 60 s | NO | - | yes |
| S26 | 100 | 71 | 11, 96 | 113, 136 | E1 E28 E30 E60 (4) | 60 s / 60 s | YES | m1_mkt_long_1pct_usd_median | yes |
| S26.coverage | 101 | 71 | 11, 96 | 113, 114, 136 | none (0) | 60 s / 60 s | NO | - | yes |
| S27 | 102 | 72 | 11, 96 | 113, 136 | E1 E28 E30 E60 (4) | 60 s / 60 s | YES | m1_mkt_long_1pct_share_median | yes |
| S27.coverage | 103 | 72 | 11, 96 | 113, 114, 136 | none (0) | 60 s / 60 s | NO | - | yes |
| S28 | 104 | 73 | 11, 24, 96 | 113, 136 | E1 E28 E30 (3) | 60 s / 60 s | YES | m1_mkt_long_2pct_usd_sum | yes |
| S28.coverage | 105 | 73 | 11, 24, 96 | 113, 114, 136 | none (0) | 60 s / 60 s | NO | - | yes |
| S29 | 106 | 74 | 11, 96 | 113, 136 | E1 E28 E30 (3) | 60 s / 60 s | YES | m1_mkt_long_2pct_usd_median | yes |
| S29.coverage | 107 | 74 | 11, 96 | 113, 114, 136 | none (0) | 60 s / 60 s | NO | - | yes |
| S30 | 108 | 75 | 11, 96 | 113, 136 | E1 E28 E30 (3) | 60 s / 60 s | YES | m1_mkt_long_2pct_share_median | yes |
| S30.coverage | 109 | 75 | 11, 96 | 113, 114, 136 | none (0) | 60 s / 60 s | NO | - | yes |
| S31 | 110 | 76 | 11, 24, 25, 96 | 113, 136 | E1 E28 E30 (3) | 60 s / 60 s | YES | m1_mkt_long_3pct_usd_sum | yes |
| S31.coverage | 111 | 76 | 11, 24, 25, 96 | 113, 114, 136 | none (0) | 60 s / 60 s | NO | - | yes |
| S32 | 112 | 77 | 11, 96 | 113, 136 | E1 E28 E30 (3) | 60 s / 60 s | YES | m1_mkt_long_3pct_usd_median | yes |
| S32.coverage | 113 | 77 | 11, 96 | 113, 114, 136 | none (0) | 60 s / 60 s | NO | - | yes |
| S33 | 114 | 78 | 11, 26, 96 | 113, 136 | E1 E28 E30 (3) | 60 s / 60 s | YES | m1_mkt_long_3pct_share_median | yes |
| S33.coverage | 115 | 78 | 11, 26, 96 | 113, 114, 136 | none (0) | 60 s / 60 s | NO | - | yes |
| S34 | 116 | 79 | 11, 96 | 113, 136 | E1 E28 E30 (3) | 60 s / 60 s | YES | m1_mkt_long_5pct_usd_sum | yes |
| S34.coverage | 117 | 79 | 11, 96 | 113, 114, 136 | none (0) | 60 s / 60 s | NO | - | yes |
| S35 | 118 | 80 | 11, 96 | 113, 136 | E1 E28 E30 (3) | 60 s / 60 s | YES | m1_mkt_long_5pct_usd_median | yes |
| S35.coverage | 119 | 80 | 11, 96 | 113, 114, 136 | none (0) | 60 s / 60 s | NO | - | yes |
| S36 | 120 | 81 | 11, 24, 25, 96 | 113, 136 | E1 E28 E30 (3) | 60 s / 60 s | YES | m1_mkt_long_5pct_share_median | yes |
| S36.coverage | 121 | 81 | 11, 24, 25, 96 | 113, 114, 136 | none (0) | 60 s / 60 s | NO | - | yes |
| S37 | 122 | 82 | 11, 96 | 113, 136 | E1 E28 E30 (3) | 60 s / 60 s | YES | m1_mkt_short_1pct_usd_sum | yes |
| S37.coverage | 123 | 82 | 11, 96 | 113, 114, 136 | none (0) | 60 s / 60 s | NO | - | yes |
| S38 | 124 | 83 | 11, 96 | 113, 136 | E1 E28 E30 (3) | 60 s / 60 s | YES | m1_mkt_short_1pct_usd_median | yes |
| S38.coverage | 125 | 83 | 11, 96 | 113, 114, 136 | none (0) | 60 s / 60 s | NO | - | yes |
| S39 | 126 | 84 | 11, 96 | 113, 136 | E1 E28 E30 (3) | 60 s / 60 s | YES | m1_mkt_short_1pct_share_median | yes |
| S39.coverage | 127 | 84 | 11, 96 | 113, 114, 136 | none (0) | 60 s / 60 s | NO | - | yes |
| S40 | 128 | 85 | 11, 96 | 113, 136 | E1 E28 E30 (3) | 60 s / 60 s | YES | m1_mkt_short_2pct_usd_sum | yes |
| S40.coverage | 129 | 85 | 11, 96 | 113, 114, 136 | none (0) | 60 s / 60 s | NO | - | yes |
| S41 | 130 | 86 | 11, 96 | 113, 136 | E1 E28 E30 (3) | 60 s / 60 s | YES | m1_mkt_short_2pct_usd_median | yes |
| S41.coverage | 131 | 86 | 11, 96 | 113, 114, 136 | none (0) | 60 s / 60 s | NO | - | yes |
| S42 | 132 | 87 | 11, 96 | 113, 136 | E1 E28 E30 (3) | 60 s / 60 s | YES | m1_mkt_short_2pct_share_median | yes |
| S42.coverage | 133 | 87 | 11, 96 | 113, 114, 136 | none (0) | 60 s / 60 s | NO | - | yes |
| S43 | 134 | 88 | 11, 96 | 113, 136 | E1 E28 E30 (3) | 60 s / 60 s | YES | m1_mkt_short_3pct_usd_sum | yes |
| S43.coverage | 135 | 88 | 11, 96 | 113, 114, 136 | none (0) | 60 s / 60 s | NO | - | yes |
| S44 | 136 | 89 | 11, 96 | 113, 136 | E1 E28 E30 (3) | 60 s / 60 s | YES | m1_mkt_short_3pct_usd_median | yes |
| S44.coverage | 137 | 89 | 11, 96 | 113, 114, 136 | none (0) | 60 s / 60 s | NO | - | yes |
| S45 | 138 | 90 | 11, 27, 96 | 113, 136 | E1 E28 E30 (3) | 60 s / 60 s | YES | m1_mkt_short_3pct_share_median | yes |
| S45.coverage | 139 | 90 | 11, 27, 96 | 113, 114, 136 | none (0) | 60 s / 60 s | NO | - | yes |
| S46 | 140 | 91 | 11, 96 | 113, 136 | E1 E28 E30 (3) | 60 s / 60 s | YES | m1_mkt_short_5pct_usd_sum | yes |
| S46.coverage | 141 | 91 | 11, 96 | 113, 114, 136 | none (0) | 60 s / 60 s | NO | - | yes |
| S47 | 142 | 92 | 11, 25, 96 | 113, 136 | E1 E28 E30 (3) | 60 s / 60 s | YES | m1_mkt_short_5pct_usd_median | yes |
| S47.coverage | 143 | 92 | 11, 25, 96 | 113, 114, 136 | none (0) | 60 s / 60 s | NO | - | yes |
| S48 | 144 | 93 | 11, 96 | 113, 136 | E1 E28 E30 (3) | 60 s / 60 s | YES | m1_mkt_short_5pct_share_median | yes |
| S48.coverage | 145 | 93 | 11, 96 | 113, 114, 136 | none (0) | 60 s / 60 s | NO | - | yes |
| S49 | 146 | 94 | 11, 96 | 113, 136 | E1 E28 E30 E50 E60 E69 (6) | 60 s / 60 s | NO | m1_mkt_placed_share_median | yes |
| S49.coverage | 147 | 94 | 11, 96 | 113, 114, 136 | none (0) | 60 s / 60 s | NO | - | yes |

Notes, each with its source:
- 74 of the 74 register names are built on 21 Jul.
- Fifths NO (register column fifths): 27 names: S17, S25.coverage, S26.coverage, S27.coverage, S28.coverage, S29.coverage, S30.coverage, S31.coverage, S32.coverage, S33.coverage, S34.coverage, S35.coverage and 15 more (the table).
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 100 to 119)

- Part 2's headings: **Inputs** line 102; **Outputs** line 113.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_A6_v1.py): prod_E2_v1 (the edition in force); prod_stamper_v2.
- Its driver work_DB2/drivers_v1/drive_l0b_A6_day_v2.py (sha16 on disk be99e76754f86e70) names: prod_A6_v1 (the edition in force).
- Its driver's NEEDS lines: "NEEDS = {'trades_v1': [-15, -14, -13, -12, -11, -10, -9, -8, -7, -6, -5, -4, -3, -2, -1, 0], 'reader_v7': [-15, -14, -13, -12, -11, -10, -9, -8, -7, -6, -5, -4, -3, -2, -1, 0], 'derivative_ticker_v2': [-15, -14, -13, -12, -11, -10, -9, -8, -7, -6, -5, -4, -3, -2, -1, 0], 'hl_derivative_ticker_v1': [" / "for rdir, offs in sorted(NEEDS.items()):".
- Code of code/ it imports: paths_v1.py e76599a8904cc60c, prod_E2_v1.py b4a4448d6add1351, prod_reader_liquidations_v7.py 7b8d28b2543fe3cf, prod_reader_trades_v1.py 926b7ff5dfa16411, prod_stamper_v2.py 3dbca3dc161f813a.
- Settings files its code names: SETTINGS_A6_V1.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/A6.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 7030 | - |
| driver | drive_l0b_A6_day_v2.py | be99e76754f86e70 |
| driver | day_build_v30.py | 8ffa5df3558da5a6 |
| edition | prod_A6_v1.py | 16bd067192e6707a |
| settings | SETTINGS_A6_V1.tsv | 370f026055fbedbd |
| marker | trades_v1_20260706 | a21877469a367bf4 |
| marker | trades_v1_20260707 | 4e37997c08f230bc |
| marker | trades_v1_20260708 | c29c904b8a156988 |
| marker | trades_v1_20260709 | e64a94cd6b58adcc |
| marker | trades_v1_20260710 | 8a3dd0eb12f66ea1 |
| marker | trades_v1_20260711 | 7d42d832a4ecfee9 |
| marker | trades_v1_20260712 | 3888403f9899eee0 |
| marker | trades_v1_20260713 | ccf9f196c9a13b40 |
| marker | trades_v1_20260714 | 318c7b876d6dae9e |
| marker | trades_v1_20260715 | 1bfea8070e974c07 |
| marker | trades_v1_20260716 | 4930cb0e97158557 |
| marker | trades_v1_20260717 | 51ba6927af8452a1 |
| marker | trades_v1_20260718 | 9867fbd526200a34 |
| marker | trades_v1_20260719 | 5def5aa6b41db128 |
| marker | trades_v1_20260720 | 6756a55419bd73cc |
| marker | trades_v1_20260721 | 582e6d2232dab31f |
| marker | liquidations_v7_20260706 | 9afc0c955013046d |
| marker | liquidations_v7_20260707 | 9e039ea63f5c0af4 |
| marker | liquidations_v7_20260708 | 0bcdf42af2edf0e3 |
| marker | liquidations_v7_20260709 | d99905e12568e85d |
| marker | liquidations_v7_20260710 | 7af7fb89baa129b6 |
| marker | liquidations_v7_20260711 | 2421c0cef51b9d54 |
| marker | liquidations_v7_20260712 | 0c2df4ff831b1ece |
| marker | liquidations_v7_20260713 | ffe48acefb054bf0 |
| marker | liquidations_v7_20260714 | 1fb905d4dbf039fb |
| marker | liquidations_v7_20260715 | 603c7fa88e1c737a |
| marker | liquidations_v7_20260716 | bf0554923f388e00 |
| marker | liquidations_v7_20260717 | c2c31352b506aeef |
| marker | liquidations_v7_20260718 | 27d087ce11d61579 |
| marker | liquidations_v7_20260719 | d75ae6edcbc1089e |
| marker | liquidations_v7_20260720 | 6c10695656086fd1 |
| marker | liquidations_v7_20260721 | f26674416f6489b1 |
| marker | derivative_ticker_v2_20260706 | 1cf04e2d7562afaa |
| marker | derivative_ticker_v2_20260707 | 560d20b2c0687c1b |
| marker | derivative_ticker_v2_20260708 | fc7a904a0db5d557 |
| ... | 46 more rows in the file | - |

## 4. Outputs (card part 2, lines 100 to 119)

- Part 2's output lines: **Outputs** line 113.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): A6.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/A6.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/A6.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/A6.manifest.tsv of each day folder: 1,800,000 rows, 74 names, 51 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721; 1,730,880 rows, 74 names, 49 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming A6: 144, 175, 231, 509, 510.

## 5. How it is computed (card part 3, lines 120 to 154)

- Part 3's headings: **Source.** line 122; **Processing.** line 124.
- In the code: 49 lines marked '# M:' (48 different names) in code/prod_A6_v1.py (grep).
- Lines of the card holding the word OPEN: 15, 102, 114, 128, 130, 132, 138, 143.

## 6. Edge cases (card part 4, lines 155 to 206; registers/EDGES_A6_V2.tsv 51449cadd7d0307c)

- 36 cases in EDGES_A6_V2.tsv: 6 shared input cases (N ids) and 30 own cases (E ids).
- Part 4's headings: **Shared with every producer built on another (N cases) and A1's stream cases (by** line 159; **A6's own cases:** line 181.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 207 to 219)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 211 | "each case planted as real files (code/plant_E_v3.py), run through code/prod_A6_v1.py: day() at m, at() at a fire (code/prove_A6_v1.py) / every setting the case is about gives its exact answer, flags, " |
| T2 Two readings | 212 | "each case through the independent reading (code/oracle_A6_v1.py, its own ladder on oracle_E2_v1's reading of the open interest), before building: code/edges_check_v14.py --card / it equals the hand an" |
| T3 Real day | 213 | "17 Sep 2026: every setting of 3 coins (BTC, PEPE as 1000PEPEUSDT, HYPE) and the market, at every minute end, the chain from 3 Sep / every value equals the independent ladder (oracle_A6) run on the sam" |
| T4 Stamps and empties | 214 | "every value of the real day / the 8 stamps filled through stamp_rows; empty never 0; known_at never after as_of" |
| T5 Same bytes | 215 | "day() of 17 Sep run twice / the same hash" |
| T6 Levels | 216 | "from T3 / the per-coin and market scale written into part 1 (not in this pass)" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 212 |
| code/oracle_A6_v1.py | 8465d6eb3f93d8fc | 212 |
| code/plant_E_v3.py | ca26dab3d666ddd0 | 211 |
| code/prod_A6_v1.py | 16bd067192e6707a | 211 |
| code/prove_A6_v1.py | 921b6d26c38ec793 | 211 |

No runner job is named in part 5: the receipt of each result is the card's own part 5 (written by the lane that ran the tests).

## 8. Interfaces: who reads A6, and how

| reader | what it reads | how | source |
|---|---|---|---|
| PREP_TCC1B (prod_COIN_C1B_v1.py) | the code of prod_A6_v1 (an import) | prod_COIN_C1B_v1.py imports prod_A6_v1: the edition in force |  grep of prod_COIN_C1B_v1.py |
| PREP_TCC1B (prod_COIN_C1B_v1.py) | the code of prod_A6_v1 (an import) | rows_TCin_v1.py imports prod_A6_v1: the edition in force |  grep of rows_TCin_v1.py |
| PREP_TCC1C3 (prod_COIN_C3_v1.py) | the code of prod_A6_v1 (an import) | rows_TCin_v1.py imports prod_A6_v1: the edition in force |  grep of rows_TCin_v1.py |
| COIN_C1B (prod_COIN_C1B_v2.py) | A6's built part | handed in by the day build | V23 row COIN_C1B, column needs: A6 |
| FIFTHS (prod_FIFTHS_v6.py) | A6's built part | handed in by the day build | V23 row FIFTHS, column needs: A6 |
| HEALTH (prod_HEALTH_v5.py) | A6's built part | handed in by the day build | V23 row HEALTH, column needs: A6 |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- Name only, no import line (a docstring, a comment or a string; nothing read through it): the edition or driver of COIN_C1B names prod_A6_v1.
- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming A6: 86.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading A6's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). A6's driver: work_DB2/drivers_v1/drive_l0b_A6_day_v2.py be99e76754f86e70, arguments '{D} {J}', packs style driver_links, MEM 18,300 MB (V23 row A6).
- The editions of A6 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_A6_v1.py | 16bd067192e6707a | 2026-10-05T01:29:43Z | in force (V23) |
| code/prod_A6_v2.py | f9fe8d3de4b9a071 | 2026-10-05T21:48:34Z | newer, not named by V23 (not in force) |

- The days, from each day folder's parts/A6.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | A6.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_A6_v1.py | 1,800,000 | 51 | ff48c662aeeeeac9 | a247a438687d107b | NO_T5 | 2026-10-05T23:01:01Z | yes |
| 20260707 | 20260707_r3 | prod_A6_v1.py | 1,800,000 | 51 | 59c99c32fec494f9 | 6e2764b2eca92463 | NO_T5 | 2026-10-05T23:01:02Z | yes |
| 20260708 | 20260708_r3 | prod_A6_v1.py | 1,800,000 | 51 | 626237f4c6803993 | 2f813b5094d5d577 | NO_T5 | 2026-10-05T23:03:11Z | yes |
| 20260709 | 20260709_r3 | prod_A6_v1.py | 1,800,000 | 51 | eac35f6d845c2e66 | e98546f3ce531915 | NO_T5 | 2026-10-05T23:03:11Z | yes |
| 20260710 | 20260710_r3 | prod_A6_v1.py | 1,800,000 | 51 | 4e15535d540ea917 | 3661b3f9906be7c9 | NO_T5 | 2026-10-05T23:04:49Z | yes |
| 20260711 | 20260711_r3 | prod_A6_v1.py | 1,800,000 | 51 | 56f3d95c84a40193 | a2da2c85a3312a08 | NO_T5 | 2026-10-05T23:04:50Z | yes |
| 20260712 | 20260712_r3 | prod_A6_v1.py | 1,800,000 | 51 | 938ec96e403fdb00 | 710d567a3931025d | NO_T5 | 2026-10-05T23:06:16Z | yes |
| 20260713 | 20260713_r3 | prod_A6_v1.py | 1,800,000 | 51 | 3d3905378a8d518b | a848318cc5d9e665 | NO_T5 | 2026-10-05T23:06:16Z | yes |
| 20260714 | 20260714_r3 | prod_A6_v1.py | 1,800,000 | 51 | 03196edd1bb22a12 | 3fbbf5d951b69632 | NO_T5 | 2026-10-05T23:07:39Z | yes |
| 20260715 | 20260715_r3 | prod_A6_v1.py | 1,800,000 | 51 | 51c53f8e5134f39f | 272fc93c37acb3c5 | NO_T5 | 2026-10-05T23:07:41Z | yes |
| 20260716 | 20260716_r3 | prod_A6_v1.py | 1,800,000 | 51 | ec697084e1d985e0 | 0d95156993dde706 | NO_T5 | 2026-10-05T23:09:01Z | yes |
| 20260717 | 20260717_r3 | prod_A6_v1.py | 1,800,000 | 51 | ae74a5888255b622 | 93d63c78af3057eb | NO_T5 | 2026-10-05T23:09:02Z | yes |
| 20260718 | 20260718_r3 | prod_A6_v1.py | 1,800,000 | 51 | 2677ba05075a11ab | 684e89d37e801259 | NO_T5 | 2026-10-05T23:10:22Z | yes |
| 20260719 | 20260719_r3 | prod_A6_v1.py | 1,800,000 | 51 | 2291cfc350713bec | d4ec87925a6d63fa | NO_T5 | 2026-10-05T23:10:26Z | yes |
| 20260720 | 20260720_r3 | prod_A6_v1.py | 1,800,000 | 51 | 2a46af56ae6c45d4 | 1cc432b20a7ac091 | NO_T5 | 2026-10-06T00:15:15Z | yes |
| 20260721 | 20260721_r5 | prod_A6_v1.py | 1,800,000 | 51 | 71840a27cf1fb83c | 84dd25465add8706 | NO_T5 | 2026-10-06T00:29:06Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_A6_v1.py | 1,730,880 | 49 | 5fb337e6aec2e18e | 14b88ccc0bded087 | EQUAL | 2026-10-05T05:57:10Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. A6's baseline rows (what the push check will read)

The rows A6 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| A6 architecture V1 | registers/ARCH_A6_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | A6's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing A6 | the registers it names | - | - |
| A6 card V3 | registers/CARD_A6_V3.md | 360c937339458727 | 2026-10-05T01:20:24Z | T2 (edges_check_v14 --card) | card part 5 | A6's definition, five parts | before reading or changing A6 | - | - | - |
| A6 settings V1 | registers/SETTINGS_A6_V1.tsv | 370f026055fbedbd | 2026-10-05T01:15:48Z | T1, T2 | card part 5 | the settings as data | read by code/prod_A6_v1.py | - | - | - |
| A6 edges V2 | registers/EDGES_A6_V2.tsv | 51449cadd7d0307c | 2026-10-05T01:20:24Z | T2 | card part 5 | the 36 edge cases as data | T1 and T2 | - | - | - |
| A6 oracle_A6_v1.py | code/oracle_A6_v1.py | 8465d6eb3f93d8fc | 2026-10-05T01:21:34Z | named in card part 5 | card part 5, lines 212 | oracle_A6_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test), T2: THE INDEPENDENT READING OF A6 liq_ladder, w | the tests of card part 5 | - | - | - |
| A6 oracle_A6_v2.py | code/oracle_A6_v2.py | c61d61b23b79ccaf | 2026-10-05T01:48:10Z | - | - | oracle_A6_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test), T3. Edition 2 = edition 1 (oracle_A6_v1.py, imp | not named by the card in force or V23 | - | - | - |
| A6 prod_A6_v1.py | code/prod_A6_v1.py | 16bd067192e6707a | 2026-10-05T01:29:43Z | T1 to T5 (card part 5) | card part 5, lines 207 on | prod_A6_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF A6 liq_ladder, written from its  | the edition in force (L0B_EDITIONS_V23) | - | - | paths_v1, prod_E2_v1, prod_reader_liquidations_v7, prod_reader_trades_v1, prod_stamper_v2 |
| A6 prod_A6_v2.py | code/prod_A6_v2.py | f9fe8d3de4b9a071 | 2026-10-05T21:48:34Z | - | - | prod_A6_v2.py (DB2 for the JUDGE, board 4g, 5 Oct 2026). PAPER F258. A6, EDITION 2: edition 1 (prod_A6_v1.py 16bd067192e | not in force (newer than V23's edition) | - | - | - |
| A6 prove_A6_v1.py | code/prove_A6_v1.py | 921b6d26c38ec793 | 2026-10-05T01:29:43Z | named in card part 5 | card part 5, lines 211 | prove_A6_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test) of A6 liq_ladder, made from prove_E2_v1.py (affdf | the tests of card part 5 | - | - | - |
| A6 prove_A6_v2.py | code/prove_A6_v2.py | 3b9e723173ad9ed6 | 2026-10-05T01:33:09Z | - | - | prove_A6_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prove_A6_v1.py) with A PACK FOLDER PER C | not named by the card in force or V23 | - | - | - |
| A6 prove_A6_v3.py | code/prove_A6_v3.py | 7ebcd7e29a9d3f43 | 2026-10-05T01:48:10Z | - | - | prove_A6_v3.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = edition 2 (prove_A6_v2.py) whose real day hands the | not named by the card in force or V23 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v1/drive_l0b_A6_day_v2.py be99e76754f86e70.
The shared pieces it runs on get their rows in the unit's SHARED table: code/paths_v1.py, code/prod_reader_liquidations_v7.py, code/prod_reader_trades_v1.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of A6 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 96 (2026-10-07T13:06:35Z, INSTALL): prod_A6_v3.py 5163a44563bc5f15; driver ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/prod_A6_v3.py 5163a44563bc5f15; card CARD_A6_V4.md 21f831e73fc07bdb; status IN.

### 11a. Every installed row of A6, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 2026-10-07T00:39:53Z | SEED | prod_A6_v1.py | 16bd067192e6707a | drive_l0b_A6_day_v2.py | be99e76754f86e70 | CARD_A6_V3.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V3: WORK work_DAYB/links -> work_DB2/links |
| 96 | 2026-10-07T13:06:35Z | INSTALL | prod_A6_v3.py | 5163a44563bc5f15 | prod_A6_v3.py | 5163a44563bc5f15 | CARD_A6_V4.md | IN | INSTALL PASS A6 prod_A6_v3.py 5163a44563bc5f15 jobs 8968,9005; card CARD_A6_V4.md 21f831e73fc07bdb | cut of prod_A6_v1.py (CARD_A6_V4.md part 5b, rules 18 and 19): T5 bodies SAME 20 Jul r7 d49e354926b5618b and 19 Jul r6 bc78a01e872dcc5e (job 9005); E2 of D-14 to D from its parts |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_A6_v1.py | 16bd067192e6707a | 5 | prod_A6_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF A6 liq_ladder, written from its card |
| prod_A6_v2.py | f9fe8d3de4b9a071 | never | prod_A6_v2.py (DB2 for the JUDGE, board 4g, 5 Oct 2026). PAPER F258. A6, EDITION 2: edition 1 (prod_A6_v1.py 16bd067192e6707a: its |
| prod_A6_v3.py | 5163a44563bc5f15 | 96 | prod_A6_v3.py (E1R for the JUDGE, 7 Oct 2026, board spR; FOR E1R 12:31:06Z (2), SPEED). PAPER F258. EDITION 3 = prod_A6_v1.py |

A new edition of A6 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
