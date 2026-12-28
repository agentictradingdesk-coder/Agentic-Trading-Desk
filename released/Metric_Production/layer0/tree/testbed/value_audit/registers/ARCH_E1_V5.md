# E1 funding: the architecture document (edition 5)

Edition 5 of this document (BED for the JUDGE, 8 Oct 2026, PAPER F258; BED 18:31:51Z) = ARCH_E1_V4.md 3c2cda61a86fceb7 with ONLY section 0's card row (CARD_E1_V9), its fill row (code/fill_LV5_v16.py: BED's first name, fill_LV5_v4.py, is LYD's edition 4's) and its tests line's line numbers. CARD_E1_V9.md holds CARD_E1_V8's text unchanged from its line 7: CARD_E1_V8's line L is CARD_E1_V9's line L + 6, CARD_E1_V7's line L is CARD_E1_V9's line L + 39, and CARD_E1_V5's line L is CARD_E1_V9's line L + 163. Edition 4's words follow.

Edition 4 of this document (BED for the JUDGE, 8 Oct 2026, PAPER F258; the JUDGE 18:10:51Z (1)) = ARCH_E1_V3.md e7396154fed9890f with ONLY section 0 changed for CARD_E1_V8 (T2 closed, the INSTALL PASS line): its card row, two rows added (edition 3's cases and their planter) and its tests line. CARD_E1_V8.md holds CARD_E1_V7's text unchanged from its line 34: CARD_E1_V7's line L is CARD_E1_V8's line L + 33, so section 0b's pointers (CARD_E1_V7's lines) are CARD_E1_V8's lines 33 further on, and CARD_E1_V5's line L is CARD_E1_V8's line L + 157. Edition 3's words follow.

Edition 3 of this document (BED for the JUDGE, 8 Oct 2026, PAPER F258; E1 producer edition 3: the JUDGE 16:32:56Z, 17:12:16Z (2)) = ARCH_E1_V2.md 681ce3f151fd08b0 with ONLY section 0 for producer edition 3 and section 0b, what edition 3 changes, pointed to CARD_E1_V7's lines. Sections 1 to 11 below are edition 2's text, unchanged. They describe producer edition 2, which edition 3 imports whole (its rules 1 to 22), and their card lines are CARD_E1_V5.md's (c53fb1e79bdb1e67). CARD_E1_V7.md holds CARD_E1_V5's text unchanged from its line 125: CARD_E1_V5's line L is CARD_E1_V7's line L + 124.

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder.

## 0. In force once installed (producer edition 3; the install is the JUDGE's, after layer 0's last SEAL)

| piece | file | sha16 |
|---|---|---|
| card (register edition 9, 431 lines) | registers/CARD_E1_V9.md | 530157c1c90ebb98 |
| settings | registers/SETTINGS_E1_V3.tsv | 2c3575526423aa5f |
| planted tests, rules 23 to 28 (20 checks) | code/test_E1_v3.py | 1e1248296fd4814a |
| edge cases, rules 1 to 22 (72) | registers/EDGES_E1_V3.tsv | 49daca9686b46bbd |
| edge cases, rules 23 to 27 (23: E110 to E132, T2 at the file level) | registers/EDGES_E1_V4.tsv | 8d1a6e511eb9ae08 |
| their planter (Binance's 504 hours: bnbase, bnhole) | work_BED/plant_E_v5.py (where the JUDGE places it) | 697c5bd0400edc7b |
| producer | code/prod_E1_v3.py | 853f31ca8f4257ef |
| its core, imported whole and checked by its sha16 | code/prod_E1_v2.py | c308421889b31bb7 |
| day driver | work_BED/drive_l0b_E1v3_day.py (where the JUDGE places it) | 079533f216c125b0 |
| LEVELS' fill of S07 (member PREP_LVF_E1; its card registers/CARD_FILL_LV5_V8.md) | code/fill_LV5_v16.py; driver work_BED/prep_db2_lvfill_v16.py 4bfb89b8fc45dcd8; folder work_LV5/fill/E1_546f0639d0bcc39b | 7136fe6ecf5938f7 |
| the list of its names | registers/METRIC_CLOCK_FIFTHS_V2.tsv: edition 2's 16 names; the 7 .hl_off names are not listed (FIFTHS class F05) | f0d591017d6df718 |

The member's row as edition 2's: kind basic, needs -, env VOLAT_PACKS and VOLAT_FOR (the phase-1 root), links mklinks:-23:0, which covers the Binance ticker of D-22 to D that edition 3 reads. Measured: a day in 62 to 107 s with 2 workers on 37 coins, peak 971 MB (job 10123); the pool's 8 workers are measured at the first pool.

Tests (CARD_E1_V9 lines 11 to 36, and its lines 49 to 59, which are CARD_E1_V7's 10 to 20): T1 jobs 10108 and 10138; T2 PASS, LAYERS' two halves (the function level, and job 10138 at the file level); T3 jobs 10123 (against the built days) and 10108; T4 and T5 job 10123. The INSTALL PASS line: CARD_E1_V9 line 34, jobs 10108, 10123 and 10138.

## 0b. What edition 3 changes, pointed

| what | CARD_E1_V7 lines |
|---|---|
| the corrections of register edition 7 | 5 to 8 |
| part 5's results of edition 3 | 10 to 21 |
| the pass (days and members) | 23 to 27 |
| what edition 3 rests on (the owner's words, the JUDGE's rulings, the measure 10029) | 37 to 46 |
| the code | 48 |
| part 1: the settings S05 to S08 on Binance, the .hl_off names, how to read S07, the table | 52 to 66 |
| part 2: the inputs (open_interest, index_price, D-22 to D), the silence level 61.0 s, the flags MISSING_HOURS and MISSING | 68 to 74 |
| part 3: rules 23 to 28 | 76 to 94 |
| part 4: the planted tests, and T2 OPEN | 96 to 113 |
| part 5 as written in register edition 6 | 115 to 122 |

## 1. What it is (card part 1, lines 13 to 74)

| question | card lines |
|---|---|
| What it is | 15 to 16 |
| What it is used for | 17 to 18 |
| How to read it | 19 to 27 |
| Who reads it today, and by what rule | 28 to 43 |
| The five decisions | 44 to 55 |
| The settings | 56 to 72 |
| The scale and the limits: | 73 to 74 |

## 2. The metrics: 16 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 109 to 151). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_E1_V3.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/E1.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 686 | 60 | 17, 20, 23, 40, 54, 71 | 89, 97, 103, 122, 125, 133, 148, 150 | E1 E2 E3 E7 E8 E9 E16 E21 E26 E28 E30 E32 E36 E38 E47 E48 E49 E50 E60 E61 E62 E63 E64 E65 E66 E67 E68 E69 E91 E92 E93 E94 E104 E108 (34) | 60 s / 60 s | YES | EF.ef_funding_bn_8h | yes |
| S01.any_age_off | 687 | 60 | 17, 20, 23, 40, 54, 71 | 89, 97, 103, 122, 125, 133, 148, 150 | E48 E64 E69 (3) | 60 s / 60 s | YES | - | yes |
| S01.own_interval_off | 688 | 60 | 17, 20, 23, 40, 54, 71 | 89, 97, 103, 122, 125, 133, 142, 148, 150 | E60 E66 E67 E93 E104 (5) | 60 s / 60 s | YES | - | yes |
| S02 | 689 | 61 | 17, 21, 23, 40, 49, 54, 71 | 89, 126, 133 | E1 E2 E3 E16 E28 E30 E32 E38 E48 E61 E62 E63 E64 E68 (14) | 60 s / 60 s | NO | L.funding_against_side | yes |
| S03 | 690 | 62 | 17, 39, 71 | 89, 127, 133 | E1 E7 E8 E9 E16 E28 E30 E32 E36 E48 E60 E65 E66 E67 E69 E91 E92 E93 E94 E103 E109 (21) | AT_TIMES each funding settle (the coin's funding_timestamp, every 8 h or 4 h) / 60 s | NO | none (Z3 reads it) | yes |
| S04 | 691 | 63 | 17, 39 | 89, 124, 133 | E1 E7 E16 E28 E30 E32 E36 E48 E60 E65 E66 E67 E92 E93 E103 E107 E109 (17) | AT_TIMES each funding settle (the last step of funding_timestamp) / 60 s | NO | none (S01 and Z3 read it) | yes |
| S05 | 692 | 64 | 17, 24, 40, 54, 71 | 89, 97, 103, 128, 130, 132, 133, 134 | E1 E7 E17 E28 E30 E31 E39 E40 E50 E70 E71 E72 E73 E74 E75 E76 E78 E79 E80 E81 E83 E90 (22) | 60 s / 60 s | YES | MV_FUNDING_BASE.agg | yes |
| S05.coverage | 693 | 64 | 17, 24, 40, 54, 71 | 89, 97, 103, 128, 129, 130, 132, 133, 134 | E17 E28 E31 E39 E70 E78 (6) | 60 s / 60 s | NO | - | yes |
| S06 | 694 | 65 | 17, 40, 54, 71 | 89, 97, 103, 129, 132, 133, 134 | E1 E7 E9 E16 E17 E21 E26 E28 E30 E31 E39 E40 E70 E71 E72 E76 E77 E78 E79 E80 E81 E82 E90 (23) | 60 s / 60 s | YES | funding | yes |
| S06.coverage | 695 | 65 | 17, 40, 54, 71 | 89, 97, 103, 129, 132, 133, 134 | E17 E26 E28 E31 E39 E70 E77 E78 (8) | 60 s / 60 s | NO | - | yes |
| S07 | 696 | 66 | 17, 25, 32, 33, 34, 35, 36, 37, 38, 49, 50, 52, 54, 71 | 82, 89, 97, 103, 107, 130, 131, 132, 133 | E1 E28 E30 E83 E84 E85 E86 E87 E88 E89 E90 (11) | 60 s / 60 s | YES | funding_z | yes |
| S07.partial_base_off | 697 | 66 | 17, 25, 32, 33, 34, 35, 36, 37, 38, 49, 50, 52, 54, 71 | 82, 89, 97, 103, 107, 130, 131, 132, 133 | E28 E86 E87 (3) | 60 s / 60 s | YES | - | yes |
| S08 | 698 | 67 | 17, 25, 40, 51, 54, 71 | 82, 89, 97, 131, 132, 133, 147 | E1 E28 E30 E50 E83 E84 E85 E86 E87 E88 E89 E90 (12) | 60 s / 60 s | YES | funding_persist_h | yes |
| S09 | 10426 | 68 | 15, 17, 23, 40, 71 | 89, 97, 103, 137, 138, 139, 150 | E1 E28 E30 E32 E36 E48 E50 E60 E66 E67 E68 E92 E93 E94 E95 E96 E97 E98 E99 E100 E101 E102 E103 E104 E105 E106 E107 E108 E109 (29) | 60 s / 60 s | YES | none (edition 2: the rate paid at the settle) | yes |
| S09.in_force_at_settle_off | 10427 | 68 | 15, 17, 23, 40, 71 | 89, 97, 103, 137, 138, 139, 150 | E95 E99 E100 E101 E105 E108 (6) | 60 s / 60 s | YES | - | yes |
| S10 | 10428 | 69 | 15, 17, 23, 40, 71 | 89, 97, 136, 137, 139 | E1 E28 E30 E32 E36 E48 E60 E66 E67 E68 E92 E93 E94 E95 E96 E97 E98 E99 E100 E101 E102 E103 E104 E105 E106 E107 E108 E109 (28) | 60 s / 60 s | NO | none (edition 2) | yes |

Notes, each with its source:
- 16 of the 16 register names are built on 21 Jul.
- 2 names have a ruled clock other than the clock built today: S03, S04 (the register's column clock_why, on each name's row, says why).
- Fifths NO (register column fifths): 6 names: S02, S03, S04, S05.coverage, S06.coverage, S10.
- The register rows were written for prod_E1_v1.py; the edition in force is prod_E1_v2.py (V23).
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 75 to 108)

- Part 2's headings: **Inputs** line 77; **Outputs** line 88.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_E1_v2.py): prod_E1_v1 (NOT the edition in force: prod_E1_v2.py); prod_stamper_v2.
- Its driver work_E1F/drive_l0b_E1v2_day.py (sha16 on disk 488e6a3126443583) names: prod_E1_v2 (the edition in force).
- Code of code/ it imports: prod_E1_v1.py b9d01d805c0a25f0, prod_stamper_v2.py 3dbca3dc161f813a.
- Settings files its code names: SETTINGS_E1_V2.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/E1.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 6881 | - |
| driver | drive_l0b_E1v2_day.py | 488e6a3126443583 |
| driver | day_build_v25.py | be9535529946ec83 |
| edition | prod_E1_v2.py | c308421889b31bb7 |
| settings | SETTINGS_E1_V2.tsv | 4a6ca80589c0b7e1 |
| marker | derivative_ticker_v2_20260720 | 8820d20bfc7b3146 |
| marker | derivative_ticker_v2_20260721 | 93dbfdfa15fd438f |
| marker | hl_derivative_ticker_v1_20260628 | 743480d65665d800 |
| marker | hl_derivative_ticker_v1_20260628_v2 | 27fbed86fff1b660 |
| marker | hl_derivative_ticker_v1_20260629 | 0500c2537392de7f |
| marker | hl_derivative_ticker_v1_20260629_v2 | dfcffe64961c1c82 |
| marker | hl_derivative_ticker_v1_20260630 | 44c611fa59ede38a |
| marker | hl_derivative_ticker_v1_20260630_v2 | b8509d1561f2a524 |
| marker | hl_derivative_ticker_v1_20260701 | d2740860b1e6d1e8 |
| marker | hl_derivative_ticker_v1_20260701_v2 | 1afdbe7a5bd78a2d |
| marker | hl_derivative_ticker_v1_20260702 | 7c21bbe52f82c199 |
| marker | hl_derivative_ticker_v1_20260702_v2 | 69b1cf9add3530d1 |
| marker | hl_derivative_ticker_v1_20260703 | 674d98ae2268258f |
| marker | hl_derivative_ticker_v1_20260703_v2 | 4dc864f493a1df34 |
| marker | hl_derivative_ticker_v1_20260704 | 12c0d2ac6eda53d1 |
| marker | hl_derivative_ticker_v1_20260704_v2 | 0d29f52ccaacfe52 |
| marker | hl_derivative_ticker_v1_20260705 | b3482334ba8ecb65 |
| marker | hl_derivative_ticker_v1_20260705_v2 | 02d7191751d5c7e9 |
| marker | hl_derivative_ticker_v1_20260706 | f82c071b3bedc955 |
| marker | hl_derivative_ticker_v1_20260706_v2 | 72f6fbdb582de638 |
| marker | hl_derivative_ticker_v1_20260707 | 9c135facf94c0836 |
| marker | hl_derivative_ticker_v1_20260707_v2 | ecd0b33a9a2572a7 |
| marker | hl_derivative_ticker_v1_20260708 | 7a989dce7614d9ea |
| marker | hl_derivative_ticker_v1_20260708_v2 | 2d6d785019371b22 |
| marker | hl_derivative_ticker_v1_20260709 | 5c3516ceba0704ff |
| marker | hl_derivative_ticker_v1_20260709_v2 | a5d39f5c61be1445 |
| marker | hl_derivative_ticker_v1_20260710 | 40ca49cc76d69e75 |
| marker | hl_derivative_ticker_v1_20260710_v2 | 2b69b4d0246d5d6c |
| marker | hl_derivative_ticker_v1_20260711 | a7f144be2452d599 |
| marker | hl_derivative_ticker_v1_20260711_v2 | a9d5eae899b65534 |
| marker | hl_derivative_ticker_v1_20260712 | 22522efd062a189f |
| marker | hl_derivative_ticker_v1_20260712_v2 | 0abfb537eb0795d3 |
| marker | hl_derivative_ticker_v1_20260713 | 37d4c73391dbb528 |
| marker | hl_derivative_ticker_v1_20260713_v2 | ba182be39e3f4429 |
| marker | hl_derivative_ticker_v1_20260714 | 2c770e9e0248fe88 |
| ... | 16 more rows in the file | - |

## 4. Outputs (card part 2, lines 75 to 108)

- Part 2's output lines: **Outputs** line 88.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): E1.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/E1.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/E1.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/E1.manifest.tsv of each day folder: 658,080 rows, 16 names, 51 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721; 632,160 rows, 16 names, 49 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming E1: 107, 167, 211, 254, 448, 465, 564, 565, 566, 567, 568, 664, 665, 666, 667, 668, 669.

## 5. How it is computed (card part 3, lines 109 to 151)

- Part 3's headings: **Source.** line 111; **Processing.** line 117; **Open choices (OPEN: the recommended one first, applied).** line 141.
- In the code: 20 lines marked '# M:' (20 different names) in code/prod_E1_v2.py (grep).
- Lines of the card holding the word OPEN: 23, 25, 71, 107, 125, 126, 128, 130, 131, 137, 141, 233.

## 6. Edge cases (card part 4, lines 152 to 239; registers/EDGES_E1_V3.tsv 49daca9686b46bbd)

- 72 cases in EDGES_E1_V3.tsv: 0 shared input cases (N ids) and 72 own cases (E ids).
- Part 4's headings: **E1's own cases:** line 185.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 240 to 269)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 244 | "each case planted as real files (code/plant_E_v2.py), run through code/prod_E1_v2.py: day() at m, at() at a fire (code/prove_E1_v2.py) / every setting the case is about gives its exact answer, flags, " |
| T2 Two readings | 245 | "each case through the independent reading (code/oracle_E1_v4.py), before building: code/edges_check_v14.py --card / it equals the hand answer; the checker's self-test holds" |
| T3 Real days | 246 | "17 Sep 2026, 20 and 21 Jul 2026: S09, S10 and S09.in_force_at_settle_off of every roster coin at every minute end against the independent reading of rules 19 to 21 on the raw files (oracle_E1_v4.real_" |
| T4 Stamps and empties | 247 | "every value of the real day / the 8 stamps filled through stamp_rows; empty never 0; known_at never after as_of" |
| T5 Same bytes | 248 | "day() of 17 Sep run twice / the same hash" |
| T6 Levels | 249 | "from T3 / the per-coin and market scale written into part 1 (not in this pass)" |
| T2 | 257 | "job 6772: code/edges_check_v14.py (e19171305bb52189) --producer E1 --tag E1 --card ../registers/CARD_E1_V3.md --selftest, reading code/oracle_E1_v4.py (fa83d8db03262d34), EDGES_E1_V3.tsv (49daca9686b4" |
| T1 | 258 | "job 6772: code/prove_E1_v2.py (bdfbd0a1412cda78): 72 cases planted by code/plant_E_v2.py (511b40627f83843a) and run through prod_E1_v2: PASS (141.1 s; plants ${DATA_DRIVE}/judge_scratch/work_E1F/pl" |
| Breaks | 259 | "job 6772: 16 of 16 caught, each applied in every worker (a Pool initializer; edition 2's rules by one line of prod_E1_v2.py replaced and recompiled in each process): edition 1's level62 (3 differences" |
| T3 20 Jul | 260 | "job 6774: S01 to S08 (the 13 names of edition 1) equal row for row to edition 1's built file volat_l0b/20260720/E1.tsv.gz (442,080 rows, 0 differ); S09, S10 and S09.in_force_at_settle_off of the 50 ro" |
| T3 21 Jul | 261 | "job 6774: S01 to S08 equal to volat_l0b/20260721/E1.tsv.gz (442,080 rows, 0 differ); 216,000 values of S09, S10 and the variant, 0 differ; history: 201 settles, 201 named, S09 equal at 201 of 201, 72," |
| T3 17 Sep | 262 | "job 6774: S01 to S08 equal to volat_l0b/20260917/E1.tsv.gz (424,800 rows, 0 differ); 207,360 values of S09, S10 and the variant on 48 coins, 0 differ (no Binance history held for Sep)" |
| T3 28 Jul | 263 | "job 6774 (F10's late 08:00 settle, S09 and S10 only, code/t3_settle_only: work_E1F/t3_settle_only_v1.py 0fc260f98807ffb8): 207,360 values on 48 coins, 0 differ; S09 at the minute ends: 57,580 valued, " |
| T4 | 264 | "job 6774: every row stamped through stamp_rows, 0 faults: 658,080 rows on 20 Jul, 658,080 on 21 Jul, 632,160 on 17 Sep" |
| T5 | 265 | "job 6774: day() twice the same hash (prove_E1_v2.digest): 20 Jul fb2fee885fb5a7af, 21 Jul b5bd1e80533948d9, 17 Sep 9946db39b5ed1f7f" |
| T6 | 268 | "not in this pass" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 245, 257 |
| code/fetch_hist_v1.py | NOT IN code/ | 267 |
| code/hist_check_v2.py | NOT IN code/ | 267 |
| code/oracle_E1_v4.py | fa83d8db03262d34 | 245, 257 |
| code/plant_E_v2.py | 511b40627f83843a | 244, 258 |
| code/prod_E1_v1.py | b9d01d805c0a25f0 | 253 |
| code/prod_E1_v2.py | c308421889b31bb7 | 244, 253, 259 |
| code/prove_E1_v2.py | bdfbd0a1412cda78 | 244, 258 |
| code/scan_settles_v2.py | NOT IN code/ | 266 |
| code/t3_settle_only_v1.py | NOT IN code/ | 263 |
| work_E1F/fetch_hist_v1.py | 8c009a81ed5b5b46 | 267 |
| work_E1F/hist/FETCH_20260728.tsv | b1503ea3015c81e4 | 267 |
| work_E1F/plants_T1_r1 | DIR | 258 |
| work_E1F/scan_settles_v2.py | 657cac67142ae616 | 266 |
| work_E1F/t3_settle_only_v1.py | 0fc260f98807ffb8 | 263 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 6742 | orch1_20260817/runner/Q_BUILD/logs/6742_judge_E1F_scan_settles.log; orch1_20260817/runner/Q_BUILD/logs/6742_judge_E1F_scan_settles.status | 266 |
| 6772 | orch1_20260817/runner/Q_V2/logs/6772_judge_E1F_T2_T1_breaks.status; orch1_20260817/runner/Q_V2/logs/6772_judge_E1F_T2_T1_breaks.log | 257, 258, 259 |
| 6774 | orch1_20260817/runner/Q_FAST/logs/6774_judge_E1F_T3_real.status; orch1_20260817/runner/Q_FAST/logs/6774_judge_E1F_T3_real.log | 260, 261, 262, 263, 264, 265 |
| 6799 | orch1_20260817/runner/Q_V3/logs/6799_judge_E1F_hist_check.status; orch1_20260817/runner/Q_V3/logs/6799_judge_E1F_hist_check.log | 267 |

## 8. Interfaces: who reads E1, and how

| reader | what it reads | how | source |
|---|---|---|---|
| PREP_LVF_A2 (fill_LV5_v1.py) | the code of prod_E1_v1 (an import) | fill_LV5_v1.py imports prod_E1_v1: NOT the edition in force (prod_E1_v2.py); which of its functions it calls is not checked here |  grep of fill_LV5_v1.py |
| PREP_LVF_A4 (fill_LV5_v1.py) | the code of prod_E1_v1 (an import) | fill_LV5_v1.py imports prod_E1_v1: NOT the edition in force (prod_E1_v2.py); which of its functions it calls is not checked here |  grep of fill_LV5_v1.py |
| PREP_LVF_B1 (fill_LV5_v1.py) | the code of prod_E1_v1 (an import) | fill_LV5_v1.py imports prod_E1_v1: NOT the edition in force (prod_E1_v2.py); which of its functions it calls is not checked here |  grep of fill_LV5_v1.py |
| PREP_LVF_C4C6 (fill_LV5_v1.py) | the code of prod_E1_v1 (an import) | fill_LV5_v1.py imports prod_E1_v1: NOT the edition in force (prod_E1_v2.py); which of its functions it calls is not checked here |  grep of fill_LV5_v1.py |
| PREP_LVF_C5 (fill_LV5_v1.py) | the code of prod_E1_v1 (an import) | fill_LV5_v1.py imports prod_E1_v1: NOT the edition in force (prod_E1_v2.py); which of its functions it calls is not checked here |  grep of fill_LV5_v1.py |
| PREP_LVF_D2 (fill_LV5_v1.py) | the code of prod_E1_v1 (an import) | fill_LV5_v1.py imports prod_E1_v1: NOT the edition in force (prod_E1_v2.py); which of its functions it calls is not checked here |  grep of fill_LV5_v1.py |
| PREP_LVF_D3 (fill_LV5_v1.py) | the code of prod_E1_v1 (an import) | fill_LV5_v1.py imports prod_E1_v1: NOT the edition in force (prod_E1_v2.py); which of its functions it calls is not checked here |  grep of fill_LV5_v1.py |
| PREP_LVF_D4 (fill_LV5_v1.py) | the code of prod_E1_v1 (an import) | fill_LV5_v1.py imports prod_E1_v1: NOT the edition in force (prod_E1_v2.py); which of its functions it calls is not checked here |  grep of fill_LV5_v1.py |
| PREP_LVF_E1 (fill_LV5_v1.py) | the code of prod_E1_v1 (an import) | fill_LV5_v1.py imports prod_E1_v1: NOT the edition in force (prod_E1_v2.py); which of its functions it calls is not checked here |  grep of fill_LV5_v1.py |
| PREP_LVF_E3 (fill_LV5_v1.py) | the code of prod_E1_v1 (an import) | fill_LV5_v1.py imports prod_E1_v1: NOT the edition in force (prod_E1_v2.py); which of its functions it calls is not checked here |  grep of fill_LV5_v1.py |
| PREP_LVF_Y3 (fill_LV5_v1.py) | the code of prod_E1_v1 (an import) | fill_LV5_v1.py imports prod_E1_v1: NOT the edition in force (prod_E1_v2.py); which of its functions it calls is not checked here |  grep of fill_LV5_v1.py |
| Z3 (prod_Z3_v1.py) | the code of prod_E1_v1 (an import) | drive_l0b_Z3_day.py imports prod_E1_v1: NOT the edition in force (prod_E1_v2.py); which of its functions it calls is not checked here |  grep of drive_l0b_Z3_day.py |
| Z3 (prod_Z3_v1.py) | the code of prod_E1_v1 (an import) | prod_Z3_v1.py imports prod_E1_v1: NOT the edition in force (prod_E1_v2.py); which of its functions it calls is not checked here |  grep of prod_Z3_v1.py |
| FIFTHS (prod_FIFTHS_v6.py) | E1's built part | handed in by the day build | V23 row FIFTHS, column needs: E1 |
| HEALTH (prod_HEALTH_v5.py) | E1's built part | handed in by the day build | V23 row HEALTH, column needs: E1 |
| LEVELS, through PREP_LVF_E1 (fill_LV5_v1.py) | E1's values for the LEVELS fill | the PREP row runs before LEVELS in the day build | V23 rows PREP_LVF_E1 and LEVELS, column needs |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- Name only, no import line (a docstring, a comment or a string; nothing read through it): the edition or driver of LEVELS names prod_E1_v1.
- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming E1: 86.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading E1's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). E1's driver: work_E1F/drive_l0b_E1v2_day.py 488e6a3126443583, arguments '{D} {T5}', packs style script, MEM 4,800 MB (V23 row E1).
- The editions of E1 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_E1_v1.py | b9d01d805c0a25f0 | 2026-10-05T00:08:04Z | older |
| code/prod_E1_v2.py | c308421889b31bb7 | 2026-10-05T17:44:31Z | in force (V23) |

- The days, from each day folder's parts/E1.manifest.tsv (read 2026-10-06T10:35:56Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | E1.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_E1_v2.py | 658,080 | 51 | e666588e359e88e4 | 6599e7da32ad1ff1 | NO_T5 | 2026-10-05T23:11:03Z | yes |
| 20260707 | 20260707_r3 | prod_E1_v2.py | 658,080 | 51 | 57e522b57de97607 | 474760c682a95454 | NO_T5 | 2026-10-05T23:11:03Z | yes |
| 20260708 | 20260708_r3 | prod_E1_v2.py | 658,080 | 51 | bdc8798e2f78485b | 5a8237fe1ae3e574 | NO_T5 | 2026-10-05T23:11:03Z | yes |
| 20260709 | 20260709_r3 | prod_E1_v2.py | 658,080 | 51 | 380eb91d55510778 | 79abbcc24dab8630 | NO_T5 | 2026-10-05T23:11:03Z | yes |
| 20260710 | 20260710_r3 | prod_E1_v2.py | 658,080 | 51 | 6a91c6c0af6c163c | cd66bfcbe197f58d | NO_T5 | 2026-10-05T23:11:03Z | yes |
| 20260711 | 20260711_r3 | prod_E1_v2.py | 658,080 | 51 | 48d9b350e89a427e | 473f77f89556b441 | NO_T5 | 2026-10-05T23:11:03Z | yes |
| 20260712 | 20260712_r3 | prod_E1_v2.py | 658,080 | 51 | 0d9bc88c4648e6a4 | ce2c514c0e16955a | NO_T5 | 2026-10-05T23:11:03Z | yes |
| 20260713 | 20260713_r3 | prod_E1_v2.py | 658,080 | 51 | ad080e43457cd751 | 82ab22c7ea0cf265 | NO_T5 | 2026-10-05T23:11:03Z | yes |
| 20260714 | 20260714_r3 | prod_E1_v2.py | 658,080 | 51 | abb5419ff6d17daf | bc35e5bec122e7db | NO_T5 | 2026-10-05T23:11:03Z | yes |
| 20260715 | 20260715_r3 | prod_E1_v2.py | 658,080 | 51 | 4cb06c7e73cbd2f9 | 0421ee4ffb18e68e | NO_T5 | 2026-10-05T23:11:03Z | yes |
| 20260716 | 20260716_r3 | prod_E1_v2.py | 658,080 | 51 | 1319dfa3ee898f12 | 168434537f519629 | NO_T5 | 2026-10-05T23:11:03Z | yes |
| 20260717 | 20260717_r3 | prod_E1_v2.py | 658,080 | 51 | c00ed7c641290c43 | 97634878e378edaa | NO_T5 | 2026-10-05T23:11:03Z | yes |
| 20260718 | 20260718_r3 | prod_E1_v2.py | 658,080 | 51 | bcb2702985850a98 | 3a078dc3598541ae | NO_T5 | 2026-10-05T23:11:03Z | yes |
| 20260719 | 20260719_r3 | prod_E1_v2.py | 658,080 | 51 | bed134795e54cba5 | 4a5e2b584a01b3cd | NO_T5 | 2026-10-05T23:11:03Z | yes |
| 20260720 | 20260720_r3 | prod_E1_v2.py | 658,080 | 51 | 287a6eff536d80a7 | fb2fee885fb5a7af | EQUAL | 2026-10-05T18:11:08Z | yes |
| 20260721 | 20260721_r5 | prod_E1_v2.py | 658,080 | 51 | a19c52c9f8fc0a05 | b5bd1e80533948d9 | EQUAL | 2026-10-05T21:06:40Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_E1_v2.py | 632,160 | 49 | 27d68226d22ef53f | 9946db39b5ed1f7f | EQUAL | 2026-10-05T18:11:36Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. E1's baseline rows (what the push check will read)

The rows E1 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| E1 architecture V1 | registers/ARCH_E1_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | E1's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing E1 | the registers it names | - | - |
| E1 card V5 | registers/CARD_E1_V5.md | c53fb1e79bdb1e67 | 2026-10-05T18:13:21Z | T2 (edges_check_v14 --card) | card part 5 | E1's definition, five parts | before reading or changing E1 | - | - | - |
| E1 settings V2 | registers/SETTINGS_E1_V2.tsv | 4a6ca80589c0b7e1 | 2026-10-05T17:23:39Z | T1, T2 | card part 5 | the settings as data | read by code/prod_E1_v2.py | - | - | - |
| E1 edges V3 | registers/EDGES_E1_V3.tsv | 49daca9686b46bbd | 2026-10-05T17:41:15Z | T2 | card part 5 | the 72 edge cases as data | T1 and T2 | - | - | - |
| E1 oracle_E1_v1.py | code/oracle_E1_v1.py | f4ae259eeb272e2f | 2026-10-04T23:49:34Z | - | - | oracle_E1_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test), T2: THE INDEPENDENT READING OF E1 funding, writ | not named by the card in force or V23 | - | - | - |
| E1 oracle_E1_v2.py | code/oracle_E1_v2.py | effdfd1f20eefc80 | 2026-10-04T23:51:47Z | - | - | oracle_E1_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (f4ae259eeb272e2f) with S05's cache kept | not named by the card in force or V23 | - | - | - |
| E1 oracle_E1_v3.py | code/oracle_E1_v3.py | 596c295b6dbf4664 | 2026-10-05T00:35:05Z | - | - | oracle_E1_v3.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test), T3. Edition 3 = edition 2 (oracle_E1_v2.py, imp | not named by the card in force or V23 | - | - | - |
| E1 oracle_E1_v4.py | code/oracle_E1_v4.py | fa83d8db03262d34 | 2026-10-05T17:44:31Z | named in card part 5 | card part 5, lines 245, 257 | oracle_E1_v4.py (E1F, the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test) of E1 edition 2. Edition 4 = edition 3 (ora | the tests of card part 5 | - | - | - |
| E1 prod_E1_v1.py | code/prod_E1_v1.py | b9d01d805c0a25f0 | 2026-10-05T00:08:04Z | - | - | prod_E1_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF E1 funding, written from its car | history; never for a new build | - | - | - |
| E1 prod_E1_v2.py | code/prod_E1_v2.py | c308421889b31bb7 | 2026-10-05T17:44:31Z | T1 to T5 (card part 5) | card part 5, lines 240 on | prod_E1_v2.py (E1F, the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): E1 funding EDITION 2, written from register | the edition in force (L0B_EDITIONS_V23) | - | - | prod_E1_v1, prod_stamper_v2 |
| E1 prove_E1_v1.py | code/prove_E1_v1.py | ff42c1ad8891b09c | 2026-10-05T00:14:58Z | - | - | prove_E1_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test) of E1 funding, made from prove_E2_v1.py (affdfdde | not named by the card in force or V23 | - | - | - |
| E1 prove_E1_v2.py | code/prove_E1_v2.py | bdfbd0a1412cda78 | 2026-10-05T17:44:31Z | named in card part 5 | card part 5, lines 244, 258 | prove_E1_v2.py (E1F, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = prove_E1_v1.py (ff42c1ad8891b09c) for prod_E1_ | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_E1F/drive_l0b_E1v2_day.py 488e6a3126443583; work_E1F/fetch_hist_v1.py 8c009a81ed5b5b46; work_E1F/hist/FETCH_20260728.tsv b1503ea3015c81e4; work_E1F/scan_settles_v2.py 657cac67142ae616; work_E1F/t3_settle_only_v1.py 0fc260f98807ffb8.
The shared pieces it runs on get their rows in the unit's SHARED table: code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of E1 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 28 (2026-10-07T00:39:53Z, SEED): prod_E1_v2.py c308421889b31bb7; driver ${DATA_DRIVE}/judge_scratch/work_E1F/drive_l0b_E1v2_day.py 488e6a3126443583; card CARD_E1_V5.md c53fb1e79bdb1e67; status IN.

### 11a. Every installed row of E1, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 28 | 2026-10-07T00:39:53Z | SEED | prod_E1_v2.py | c308421889b31bb7 | drive_l0b_E1v2_day.py | 488e6a3126443583 | CARD_E1_V5.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V11: E1 edition 2 (E1F PACKAGE DONE 18:16:19Z; S09 the rate applied at the last settle, S10); was prod_E1_v1.py b9d01d805c0a25f0 |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_E1_v1.py | b9d01d805c0a25f0 | never | prod_E1_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF E1 funding, written from its card |
| prod_E1_v2.py | c308421889b31bb7 | 28 | prod_E1_v2.py (E1F, the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): E1 funding EDITION 2, written from registers/CARD_E1_V2.md |

A new edition of E1 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
