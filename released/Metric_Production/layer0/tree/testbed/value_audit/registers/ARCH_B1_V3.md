# B1 taker_flow: the architecture document (edition 3)

Edition 3 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_B1_V2.md 94bab3ed4e0f9b0c with ONLY section 11 added (every edition of B1, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.


**Edition 2 of this document (ARC, 6 Oct 2026, FOR ARC 21:52:59Z, E1R (N) 21:49:49Z).** It names the edition of the rebuild of 20 and 21 Jul in section 0: code/prod_B1_v3.py efc2bc5223eb88e8 (edition 1 of this document, registers/ARCH_B1_V1.md 50e11e24f469c390, named prod_B1_v2.py e09b3e6c8dc80095). Sections 1 to 10 below are edition 1's text unchanged: their card line numbers point to the card edition 1 named, not to registers/CARD_B1_V7.md; re-pointing them to this card is the next edition of this document (a gap, written). As implemented on 6 Oct 2026.

## 0. In force for the rebuild of 20 and 21 Jul (E1R's draft row: work_E1R/E1_ROWS_V9.tsv 8af61fcff0421b7d, member B1, state READY)

| piece | file | sha16 |
|---|---|---|
| card (edition 7, 312 lines) | registers/CARD_B1_V7.md | 4a44d707cd2440fe |
| settings | registers/SETTINGS_B1_V2.tsv | b408ba789fbe9674 |
| edge cases | registers/EDGES_B1_V4.tsv | 438ca4040007edbb |
| producer | code/prod_B1_v3.py | efc2bc5223eb88e8 |
| the list of its names (35) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 164 to 198 | f0d591017d6df718 |
| day driver | work_CLK/drivers/drive_l0b_B1v3_day.py | 2d02fa684207f24a |

Kind basic, needs -, MEM 6900 MB, cores 1.9 (the row: kind, needs, mem_mb, cores). Its pass: hb/CLK.txt 15:39:56Z 'CLK TESTS PASS B1 edition 7' (T2, T1 69 of 69, breaks 3 of 3, T3, T4, T5; jobs 8379, 8389).

## 1. What it is (card part 1, lines 5 to 111)

| question | card lines |
|---|---|
| What it is | 7 to 8 |
| What it is used for | 9 to 10 |
| How to read it | 11 to 20 |
| Who reads it today, and by what rule | 21 to 37 |
| The five decisions | 38 to 47 |
| The settings | 48 to 79 |
| The scale and the limits (measured, 17 Sep 2026, T6) | 80 to 111 |

## 2. The metrics: 35 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 142 to 186). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_B1_V3.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/B1.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 164 | 52 | 7, 9, 18, 34, 76, 84 | 124, 155, 161, 163, 172 | E1 E4 E5 E14 E22 E23 E26 E28 E30 E36 E38 E40 E50 E51 E301 E317 E322 (17) | 60 s / 60 s | YES | m9_taker_buy_usd, coin.m9_taker_buy_usd | yes |
| S02 | 165 | 53 | 7, 9, 18, 33, 34, 46, 76, 85 | 124, 155, 161, 163, 172 | E1 E2 E3 E7 E9 E12 E14 E15 E16 E28 E32 E46 E301 E328 (14) | 60 s / 60 s | YES | m9_taker_sell_usd, coin.m9_taker_sell_usd | yes |
| S03 | 166 | 54 | 7, 9, 13, 34, 43, 73, 86, 107 | 124, 137, 156, 161, 177 | E1 E3 E14 E22 E28 E301 E302 E311 E323 E328 (10) | 60 s / 60 s | YES | EF.ef_total_cvd | yes |
| S03.seen_at_e_off | 167 | 54 | 7, 9, 13, 34, 43, 73, 86, 107 | 124, 137, 156, 161, 177 | none (0) | 60 s / 60 s | YES | - | yes |
| S04 | 168 | 55 | 7, 9, 13, 14, 19, 34, 43, 75, 87, 90, 107, 110 | 124, 137, 156, 158, 161, 167, 177, 179 | E1 E2 E3 E4 E5 E7 E14 E21 E22 E23 E28 E30 E32 E36 E50 E301 E302 E303 E305 E306 E311 E317 E318 E319 E322 E323 E328 E331 (28) | 60 s / 60 s | YES | EF.ef_cvd_whale_usd_300s_25k_trades, EF.ef_whale_cvd | yes |
| S04.seen_at_e_off | 169 | 55 | 7, 9, 13, 14, 19, 34, 43, 75, 87, 90, 107, 110 | 124, 137, 156, 158, 161, 167, 177, 179 | E5 E23 E317 E322 (4) | 60 s / 60 s | YES | - | yes |
| S05 | 170 | 56 | 7, 9, 13, 34, 43, 88, 107 | 124, 137, 156, 161, 177 | E1 E14 E28 E301 E302 E303 E304 E311 E323 (9) | 60 s / 60 s | YES | EF.ef_retail_cvd | yes |
| S05.seen_at_e_off | 171 | 56 | 7, 9, 13, 34, 43, 88, 107 | 124, 137, 156, 161, 177 | none (0) | 60 s / 60 s | YES | - | yes |
| S06 | 172 | 57 | 7, 9, 14, 34, 43, 89, 104, 105, 107, 110 | 118, 124, 137, 157, 161, 167, 168, 177, 178 | E1 E28 E301 E302 E303 E304 E305 E318 E322 E324 E325 E328 E331 (13) | 60 s / 60 s | YES | EF.ef_cvd_whale_usd_1000t_25k_aggapprox | yes |
| S06.seen_at_e_off | 173 | 57 | 7, 9, 14, 34, 43, 89, 104, 105, 107, 110 | 118, 124, 137, 157, 161, 167, 168, 177, 178 | E322 E324 E325 (3) | 60 s / 60 s | YES | - | yes |
| S07 | 174 | 58 | 7, 9, 19, 34, 43, 90, 107 | 124, 137, 158, 161, 167, 177, 179 | E1 E28 E301 E306 E319 E323 E331 (7) | 60 s / 60 s | YES | EF.ef_whale_cvd_d | yes |
| S07.seen_at_e_off | 175 | 58 | 7, 9, 19, 34, 43, 90, 107 | 124, 137, 158, 161, 167, 177, 179 | none (0) | 60 s / 60 s | YES | - | yes |
| S08 | 176 | 59 | 7, 9, 15, 34, 91, 107 | 124, 137, 159, 161, 164, 177, 180 | E1 E28 E301 E307 E323 (5) | 60 s / 60 s | YES | (the coin input of S12) | yes |
| S08.seen_at_e_off | 177 | 59 | 7, 9, 15, 34, 91, 107 | 124, 137, 159, 161, 164, 177, 180 | none (0) | 60 s / 60 s | YES | - | yes |
| S09 | 178 | 60 | 7, 9, 34, 92 | 124, 160, 161, 181 | E1 E14 E28 E301 E310 E328 (6) | 5 s / 60 s | YES | EF.ef_flow_rate_5s | yes |
| S10 | 179 | 61 | 7, 9, 18, 34, 96, 109 | 124, 163, 172 | E1 E2 E4 E5 E6 E22 E28 E29 E30 E31 E33 E39 E40 E50 E51 E301 (16) | 60 s / 60 s | YES | m9_mkt_taker_buy_usd | yes |
| S10.coverage | 180 | 61 | 7, 9, 18, 34, 96, 109 | 124, 137, 163, 164, 172 | E2 E4 E22 E29 E31 E33 E39 (7) | 60 s / 60 s | NO | - | yes |
| S11 | 181 | 62 | 7, 9, 18, 33, 34, 46, 97, 109 | 124, 163, 172 | E1 E2 E3 E9 E15 E16 E28 E29 E31 E32 E301 E321 (12) | 60 s / 60 s | YES | m9_mkt_taker_sell_usd | yes |
| S11.coverage | 182 | 62 | 7, 9, 18, 33, 34, 46, 97, 109 | 124, 137, 163, 164, 172 | E15 (1) | 60 s / 60 s | NO | - | yes |
| S12 | 183 | 63 | 7, 9, 15, 25, 26, 27, 28, 42, 44, 46, 78, 98, 109 | 124, 131, 164, 165, 171, 182 | E1 E6 E28 E30 E301 E307 E308 E312 E313 E314 E326 E328 E329 E330 (14) | 60 s / 60 s | YES | taker | yes |
| S12.coverage | 184 | 63 | 7, 9, 15, 25, 26, 27, 28, 42, 44, 46, 78, 98, 109 | 124, 131, 137, 163, 164, 165, 171, 182 | E301 E307 E308 E328 E329 (5) | 60 s / 60 s | NO | - | yes |
| S13 | 185 | 64 | 7, 9, 16, 18, 29, 42, 78, 99 | 118, 124, 131, 140, 165, 166, 171, 172, 174, 182, 184 | E1 E28 E30 E50 E301 E312 E313 E314 E320 E326 E329 E330 (12) | 60 s / 60 s | YES | taker_drift | yes |
| S13.coverage | 186 | 64 | 7, 9, 16, 18, 29, 42, 78, 99 | 118, 124, 131, 137, 140, 163, 164, 165, 166, 171, 172, 174, 182, 184 | none (0) | 60 s / 60 s | NO | - | yes |
| S14 | 187 | 65 | 7, 9, 16, 18, 27, 28, 30, 31, 42, 78, 100 | 124, 131, 166, 172, 174, 182, 184 | E1 E28 E301 E312 E313 E326 E330 (7) | 60 s / 60 s | YES | taker_shift | yes |
| S14.coverage | 188 | 65 | 7, 9, 16, 18, 27, 28, 30, 31, 42, 78, 100 | 124, 131, 137, 163, 164, 166, 172, 174, 182, 184 | none (0) | 60 s / 60 s | NO | - | yes |
| S15 | 189 | 66 | 7, 9, 17, 25, 26, 29, 32, 43, 46, 78, 101 | 124, 167 | E1 E28 E301 E316 E328 (5) | 60 s / 60 s | YES | whale_net | yes |
| S15.coverage | 190 | 66 | 7, 9, 17, 25, 26, 29, 32, 43, 46, 78, 101 | 124, 137, 163, 164, 167 | E28 E301 E316 E328 (4) | 60 s / 60 s | NO | - | yes |
| S16 | 191 | 67 | 7, 9, 17, 34, 43, 78, 102 | 124, 167 | E1 E28 E301 E315 E316 E318 E322 E327 E328 E331 (10) | 60 s / 60 s | YES | whale_net_1000t | yes |
| S16.coverage | 192 | 67 | 7, 9, 17, 34, 43, 78, 102 | 124, 137, 163, 164, 167 | E318 E322 (2) | 60 s / 60 s | NO | - | yes |
| S17 | 193 | 68 | 7, 9, 17, 31, 43, 74, 78, 103 | 124, 167 | E1 E28 E301 E306 E323 (5) | 60 s / 60 s | YES | whale_flow, whale_flow_1000t | yes |
| S17.coverage | 194 | 68 | 7, 9, 17, 31, 43, 74, 78, 103 | 124, 137, 163, 164, 167 | E323 (1) | 60 s / 60 s | NO | - | yes |
| S18 | 195 | 69 | 7, 9, 18, 34, 104 | 124, 168, 172, 185 | E1 E28 E301 E315 E327 E331 (6) | 60 s / 60 s | YES | EF.ef_dl_whale_p10 | yes |
| S18.coverage | 196 | 69 | 7, 9, 18, 34, 104 | 124, 137, 163, 164, 168, 172, 185 | E315 E327 E331 (3) | 60 s / 60 s | NO | - | yes |
| S19 | 197 | 70 | 7, 9, 17, 18, 34, 105 | 124, 168, 172 | E1 E28 E301 E315 E327 E331 (6) | 60 s / 60 s | YES | EF.ef_dl_whale_sold_share | yes |
| S19.coverage | 198 | 70 | 7, 9, 17, 18, 34, 105 | 124, 137, 163, 164, 168, 172 | none (0) | 60 s / 60 s | NO | - | yes |

Notes, each with its source:
- 35 of the 35 register names are built on 21 Jul.
- 1 names are ruled to 5, 15 or 30 s but built at 60 s today: S09. They move to their own step after 20 Jul is complete (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100, ruling 3 B).
- Fifths NO (register column fifths): 10 names: S10.coverage, S11.coverage, S12.coverage, S13.coverage, S14.coverage, S15.coverage, S16.coverage, S17.coverage, S18.coverage, S19.coverage.
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 112 to 141)

- Part 2's headings: **Inputs** line 114; **Outputs** line 124.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_B1_v2.py): prod_B1_v1 (NOT the edition in force: prod_B1_v2.py); prod_stamper_v2.
- Its driver work_DB2/drivers_v2/drive_l0b_B1_day.py (sha16 on disk 256c50b33fc2b99c) names: prod_B1_v2 (the edition in force).
- Its driver's NEEDS lines: "# DB2 (5 Oct 2026, 14:2xZ): ${DATA_DRIVE}/judge_scratch/work_DB2/drivers_v1/drive_l0b_B1_day.py cb4e5242cd02f12b with NEEDS widened to registers/L0B_READER_MAP_V1.tsv (the days the producer reads; 17 Jul job 6641: this driver's reader built 50 liquidations_v6 packs of a day from the raw files, th" / "NEEDS = {'trades_v1': [-1, 0], 'reader_v6': [-2, -1, 0]}" / "for rdir, offs in sorted(NEEDS.items()):".
- Code of code/ it imports: paths_v1.py e76599a8904cc60c, prod_reader_liquidations_v6.py 8566228f82a32839, prod_reader_trades_v1.py 926b7ff5dfa16411, prod_stamper_v2.py 3dbca3dc161f813a.
- Settings files its code names: SETTINGS_B1_V1.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/B1.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 7030 | - |
| driver | drive_l0b_B1_day.py | 256c50b33fc2b99c |
| driver | day_build_v30.py | 8ffa5df3558da5a6 |
| edition | prod_B1_v2.py | e09b3e6c8dc80095 |
| settings | SETTINGS_B1_V1.tsv | ca1a560c7f52523e |
| marker | trades_v1_20260720 | 6756a55419bd73cc |
| marker | trades_v1_20260721 | 582e6d2232dab31f |
| marker | liquidations_v6_20260719 | ab1b3c97ffb1e426 |
| marker | liquidations_v6_20260720 | fb6bab549056ee7e |
| marker | liquidations_v6_20260721 | 55feee6a80f492da |
| links | packs_7030_B1_20260721 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 112 to 141)

- Part 2's output lines: **Outputs** line 124.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): B1.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/B1.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/B1.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/B1.manifest.tsv of each day folder: 1,108,800 rows, 35 names, 51 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721; 1,065,600 rows, 35 names, 49 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming B1: 146, 210, 233, 514, 515, 516.

## 5. How it is computed (card part 3, lines 142 to 186)

- Part 3's headings: **Source.** line 144; **Processing.** line 152; **Open choices, ruled by the JUDGE (applied; for the owner).** line 176.
- In the code: 58 lines marked '# M:' (57 different names) in code/prod_B1_v2.py (grep).
- Lines of the card holding the word OPEN: -.

## 6. Edge cases (card part 4, lines 187 to 259; registers/EDGES_B1_V3.tsv 747ec2c486016594)

- 59 cases in EDGES_B1_V3.tsv: 0 shared input cases (N ids) and 59 own cases (E ids).
- Part 4's headings: **Shared: the stream cases of A1's card, by A1's id, with B1's answers.** line 191; **B1's own cases: every boundary of rules 1 to 22.** line 225.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 260 to 285)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 264 | "each case of EDGES_B1_V3.tsv planted as real files (plant_B_v2.py) and run through prod_B1_v2.py (prove_B1_v2.py): day() at m, at() at a fire / every target gives its exact answer, flags, stated stamp" |
| T2 Two readings | 265 | "each case through oracle_B1_v1.py (edges_check_v10.py --selftest) / it equals the hand answer" |
| T3 Real day | 266 | "17 Sep 2026: S01 to S09 and their variants for BTC, ETH and ATOM at every minute end, against a recompute on the raw rows; the market settings recomputed from every coin's exact values / every value e" |
| T4 Stamps and empties | 267 | "every value of the day through stamp_rows / the 8 stamps filled; empty never 0; known_at never after as_of" |
| T5 Same bytes | 268 | "the day built twice / the same hash" |
| T6 Scale | 269 | "from T3 / the scale written into part 1 (the next edition)" |
| T2 | 277 | "edges_check_v10.py and edges_check_v14.py --card CARD_B1_V4.md (and CARD_B1_V5.md) --selftest: ALL EXPECTATIONS HOLD; EDGES B1: 59 cases, 19 settings: PASS (26.8 s and 27.1 s; 28.3 s and 28.4 s); befo" |
| T1 | 278 | "prove_B1_v2.py --root plants_B1_r3 --workers 3: the 59 cases of EDGES_B1_V3.tsv planted (24.3 s), PASS (71.3 s); before, the 56 cases of EDGES_B1_V2.tsv PASS (65.7 s, plants_B1_r2). Edition 1 of the p" |
| Breaks | 279 | "11 of 11 caught (prod_B1_v2): rule 4 the whale floor strictly over 25,000 (6 failures, E301); rule 12 the even median the upper middle (1, E307); rule 13 the spread without 1.4826 (4, E312 and E326); " |
| T3 | 280 | "17 Sep: S01 to S09 and the six seen_at_e_off of BTC, ETH and ATOM at every minute end against t3_B1.py (the raw rows read apart with pandas, the dollars exact from the strings; alive and thin by oracl" |
| T4 | 281 | "1,065,600 rows stamped, 50 empty, 0 faults; the stamper refuses a value beside a reason, an empty value without one and a known_at after as_of" |
| T5 | 282 | "day() twice: 02d7a6c0d728acc8 and 02d7a6c0d728acc8: the same" |
| Time | 283 | "day(20260917): 1,065,600 rows in 17.6 s with 3 workers (48 coins, 145 source files)" |
| T6 | 284 | "part 1, the scale" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v10.py | d6b578d2a0a39f88 | 265, 277 |
| code/edges_check_v14.py | e19171305bb52189 | 277 |
| code/oracle_B1_v1.py | fa20078a41ba5d22 | 265 |
| code/plant_B_v2.py | fb1fadb5ca5534a9 | 264 |
| code/prod_B1_v2.py | e09b3e6c8dc80095 | 264 |
| code/prove_B1_v1.py | bbd866d1a8aa45f3 | 278 |
| code/prove_B1_v2.py | 5cc71886846945b9 | 264, 278 |

No runner job is named in part 5: the receipt of each result is the card's own part 5 (written by the lane that ran the tests).

## 8. Interfaces: who reads B1, and how

| reader | what it reads | how | source |
|---|---|---|---|
| PREP_LVF_A2 (fill_LV5_v1.py) | the code of prod_B1_v2 (an import) | fill_LV5_v1.py imports prod_B1_v2: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_A4 (fill_LV5_v1.py) | the code of prod_B1_v2 (an import) | fill_LV5_v1.py imports prod_B1_v2: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_B1 (fill_LV5_v1.py) | the code of prod_B1_v2 (an import) | fill_LV5_v1.py imports prod_B1_v2: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_C4C6 (fill_LV5_v1.py) | the code of prod_B1_v2 (an import) | fill_LV5_v1.py imports prod_B1_v2: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_C5 (fill_LV5_v1.py) | the code of prod_B1_v2 (an import) | fill_LV5_v1.py imports prod_B1_v2: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_D2 (fill_LV5_v1.py) | the code of prod_B1_v2 (an import) | fill_LV5_v1.py imports prod_B1_v2: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_D3 (fill_LV5_v1.py) | the code of prod_B1_v2 (an import) | fill_LV5_v1.py imports prod_B1_v2: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_D4 (fill_LV5_v1.py) | the code of prod_B1_v2 (an import) | fill_LV5_v1.py imports prod_B1_v2: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_E1 (fill_LV5_v1.py) | the code of prod_B1_v2 (an import) | fill_LV5_v1.py imports prod_B1_v2: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_E3 (fill_LV5_v1.py) | the code of prod_B1_v2 (an import) | fill_LV5_v1.py imports prod_B1_v2: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_Y3 (fill_LV5_v1.py) | the code of prod_B1_v2 (an import) | fill_LV5_v1.py imports prod_B1_v2: the edition in force |  grep of fill_LV5_v1.py |
| FIFTHS (prod_FIFTHS_v6.py) | B1's built part | handed in by the day build | V23 row FIFTHS, column needs: B1 |
| HEALTH (prod_HEALTH_v5.py) | B1's built part | handed in by the day build | V23 row HEALTH, column needs: B1 |
| LEVELS, through PREP_LVF_B1 (fill_LV5_v1.py) | B1's values for the LEVELS fill | the PREP row runs before LEVELS in the day build | V23 rows PREP_LVF_B1 and LEVELS, column needs |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- Name only, no import line (a docstring, a comment or a string; nothing read through it): the edition or driver of LEVELS names prod_B1_v2.
- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming B1: 86.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading B1's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). B1's driver: work_DB2/drivers_v2/drive_l0b_B1_day.py 256c50b33fc2b99c, arguments '{D} {J}', packs style driver_links, MEM 3,400 MB (V23 row B1).
- The editions of B1 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_B1_v1.py | 8a1c03da73cf8ce2 | 2026-10-04T22:20:37Z | older |
| code/prod_B1_v2.py | e09b3e6c8dc80095 | 2026-10-04T23:51:46Z | in force (V23) |

- The days, from each day folder's parts/B1.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | B1.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_B1_v2.py | 1,108,800 | 51 | ef855f3d638201c7 | 6649088de6aebb36 | NO_T5 | 2026-10-05T23:11:53Z | yes |
| 20260707 | 20260707_r3 | prod_B1_v2.py | 1,108,800 | 51 | 688e89788d678330 | 41711fd630dc5b79 | NO_T5 | 2026-10-05T23:11:54Z | yes |
| 20260708 | 20260708_r3 | prod_B1_v2.py | 1,108,800 | 51 | 445a8d94568679e9 | 3c801733237d8c6e | NO_T5 | 2026-10-05T23:11:53Z | yes |
| 20260709 | 20260709_r3 | prod_B1_v2.py | 1,108,800 | 51 | fab8d9535141c5d7 | baaf732d49124736 | NO_T5 | 2026-10-05T23:11:52Z | yes |
| 20260710 | 20260710_r3 | prod_B1_v2.py | 1,108,800 | 51 | 954b0e5b31a009ed | f8149b96f2e11672 | NO_T5 | 2026-10-05T23:11:52Z | yes |
| 20260711 | 20260711_r3 | prod_B1_v2.py | 1,108,800 | 51 | dda0fd35fef7c2be | 27ec97f11b4b35cf | NO_T5 | 2026-10-05T23:11:51Z | yes |
| 20260712 | 20260712_r3 | prod_B1_v2.py | 1,108,800 | 51 | 6d2824682f4e39cc | f87572737951c23c | NO_T5 | 2026-10-05T23:11:51Z | yes |
| 20260713 | 20260713_r3 | prod_B1_v2.py | 1,108,800 | 51 | 773cefd7551b4bf7 | ba8c59c98de5f2bf | NO_T5 | 2026-10-05T23:11:52Z | yes |
| 20260714 | 20260714_r3 | prod_B1_v2.py | 1,108,800 | 51 | 17ddee2ca40f9f5f | 2bcf4cfcb73ecd44 | NO_T5 | 2026-10-05T23:11:52Z | yes |
| 20260715 | 20260715_r3 | prod_B1_v2.py | 1,108,800 | 51 | 6ad17d16557990e1 | c395c00f47e64e7e | NO_T5 | 2026-10-05T23:11:52Z | yes |
| 20260716 | 20260716_r3 | prod_B1_v2.py | 1,108,800 | 51 | fc897c4d8254b984 | 312af1d4dca23af3 | NO_T5 | 2026-10-05T23:11:52Z | yes |
| 20260717 | 20260717_r3 | prod_B1_v2.py | 1,108,800 | 51 | 3f4712d0ceef4c0c | aae272d79bc5d2dc | NO_T5 | 2026-10-05T23:11:52Z | yes |
| 20260718 | 20260718_r3 | prod_B1_v2.py | 1,108,800 | 51 | 3fb2e22c196bbd9e | 7fa5058b09185f96 | NO_T5 | 2026-10-05T23:11:51Z | yes |
| 20260719 | 20260719_r3 | prod_B1_v2.py | 1,108,800 | 51 | 73b2e0e78db30d3a | d5ef49bd45dcd08f | NO_T5 | 2026-10-05T23:11:51Z | yes |
| 20260720 | 20260720_r3 | prod_B1_v2.py | 1,108,800 | 51 | 0d2d73d721be5fb2 | 040edadcc00eb65d | NO_T5 | 2026-10-06T00:14:12Z | yes |
| 20260721 | 20260721_r5 | prod_B1_v2.py | 1,108,800 | 51 | 23a49de2b2366a53 | c4c8bfbac3ee90e7 | NO_T5 | 2026-10-06T00:27:39Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_B1_v2.py | 1,065,600 | 49 | 2e8df88e67066095 | 02d7a6c0d728acc8 | EQUAL | 2026-10-05T05:50:20Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. B1's baseline rows (what the push check will read)

The rows B1 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| B1 architecture V1 | registers/ARCH_B1_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | B1's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing B1 | the registers it names | - | - |
| B1 card V6 | registers/CARD_B1_V6.md | 2e15c931d1bbc7ef | 2026-10-05T00:57:11Z | T2 (edges_check_v14 --card) | card part 5 | B1's definition, five parts | before reading or changing B1 | - | - | - |
| B1 settings V1 | registers/SETTINGS_B1_V1.tsv | ca1a560c7f52523e | 2026-10-04T22:06:52Z | T1, T2 | card part 5 | the settings as data | read by code/prod_B1_v2.py | - | - | - |
| B1 edges V3 | registers/EDGES_B1_V3.tsv | 747ec2c486016594 | 2026-10-05T00:47:42Z | T2 | card part 5 | the 59 edge cases as data | T1 and T2 | - | - | - |
| B1 oracle_B1_v1.py | code/oracle_B1_v1.py | fa20078a41ba5d22 | 2026-10-04T22:06:52Z | named in card part 5 | card part 5, lines 265 | oracle_B1_v1.py (the JUDGE, 5 Oct 2026). PAPER F258. STEP 3 (test): THE INDEPENDENT READING OF B1 taker_flow (CARD_B1_V1 | the tests of card part 5 | - | - | - |
| B1 prod_B1_v1.py | code/prod_B1_v1.py | 8a1c03da73cf8ce2 | 2026-10-04T22:20:37Z | - | - | prod_B1_v1.py (the JUDGE, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF B1 taker_flow, written from its card  | history; never for a new build | - | - | - |
| B1 prod_B1_v2.py | code/prod_B1_v2.py | e09b3e6c8dc80095 | 2026-10-04T23:51:46Z | T1 to T5 (card part 5) | card part 5, lines 260 on | prod_B1_v2.py (the JUDGE, 5 Oct 2026). PAPER F258. Edition 2 = edition 1 (8a1c03da73cf8ce2) with the rows of D-1 kept as | the edition in force (L0B_EDITIONS_V23) | - | - | paths_v1, prod_reader_liquidations_v6, prod_reader_trades_v1, prod_stamper_v2 |
| B1 prove_B1_v1.py | code/prove_B1_v1.py | bbd866d1a8aa45f3 | 2026-10-04T22:20:37Z | named in card part 5 | card part 5, lines 278 | prove_B1_v1.py (the JUDGE, 5 Oct 2026). PAPER F258. Edition 1 = a copy of prove_A1_v2.py (1b8bc7000655f7f8) with the pro | the tests of card part 5 | - | - | - |
| B1 prove_B1_v2.py | code/prove_B1_v2.py | 5cc71886846945b9 | 2026-10-04T23:51:46Z | named in card part 5 | card part 5, lines 264, 278 | prove_B1_v2.py (the JUDGE, 5 Oct 2026). PAPER F258. Edition 2 = edition 1 (bbd866d1a8aa45f3) with the producer import pr | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v2/drive_l0b_B1_day.py 256c50b33fc2b99c.
The shared pieces it runs on get their rows in the unit's SHARED table: code/paths_v1.py, code/prod_reader_liquidations_v6.py, code/prod_reader_trades_v1.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of B1 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 7 (2026-10-07T00:39:53Z, SEED): prod_B1_v3.py efc2bc5223eb88e8; driver ${DATA_DRIVE}/judge_scratch/work_CLK/drivers/drive_l0b_B1v3_day.py 2d02fa684207f24a; card CARD_B1_V7.md 4a44d707cd2440fe; status IN.

### 11a. Every installed row of B1, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 7 | 2026-10-07T00:39:53Z | SEED | prod_B1_v3.py | efc2bc5223eb88e8 | drive_l0b_B1v3_day.py | 2d02fa684207f24a | CARD_B1_V7.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V3: WORK work_DAYB/links -> work_DB2/links; V5: NEEDS widened (no pack built from the raw files when the shared one is there) |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_B1_v1.py | 8a1c03da73cf8ce2 | never | prod_B1_v1.py (the JUDGE, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF B1 taker_flow, written from its card registers/CARD_B1_V1.md |
| prod_B1_v2.py | e09b3e6c8dc80095 | never | prod_B1_v2.py (the JUDGE, 5 Oct 2026). PAPER F258. Edition 2 = edition 1 (8a1c03da73cf8ce2) with the rows of D-1 kept as CARD_B1_V2.md part 2 says: those stamped in its last 2 h 10 min (7,800 s; edition 1 kept 7,500 s, enough for every window) and its last 3,000 rows, all of D-1 when it has 3,000 ro ... |
| prod_B1_v3.py | efc2bc5223eb88e8 | 7 | prod_B1_v3.py (CLK for the JUDGE, 6 Oct 2026, board p4). PAPER F258. EDITION 3 = edition 2 (prod_B1_v2.py e09b3e6c8dc80095) + RULE 23 of |

A new edition of B1 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
