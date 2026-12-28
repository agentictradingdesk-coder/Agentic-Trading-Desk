# C8 candle_anatomy: the architecture document (edition 4)

Edition 4 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_C8_V3.md 122056ffcb79a1e4 with ONLY section 11 added (every edition of C8, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

**Edition 2 (LYD for the JUDGE, 6 Oct 2026, board gL; FOR LYD 21:42:06Z, FOR ALL 21:41:50Z).** The import-only edition: code/prod_C8_v4.py (f817cb95dbaf5642) wraps code/prod_C8_v3.py, which loads C13 through code/edition_loader_v1.py instead of an older edition's file (card CARD_C8_V3.md, its first paragraph and part 5: THE FAST PATH, rows digest of the new edition equal to the in-force one on 20 and 21 Jul, jobs 8667 and 8651). Only section 0 changes. The card CARD_C8_V3.md has 2 lines inserted after line 1 against CARD_C8_V2.md (and part 5 longer): every card line number in sections 1 and later is the older card's, add 2 to read it in CARD_C8_V3.md.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.

**Edition 3 of this document (CLK for the JUDGE, 7 Oct 2026; FOR CLK 13:48:05Z; the owner, 6 Oct 2026: the architecture document is updated whenever a producer is modified).** It names in section 0 code/prod_C8_v5.py 5980ca1bc6cfc6a3 (edition 2 of this document, registers/ARCH_C8_V2.md 6c69b1ed02197b5e, named prod_C8_v4.py f817cb95dbaf5642) and the card edition 4. The only change: EDITIONS13 is an _Editions object (the named editions, and every edition of that producer with a row of PRODUCER_EDITIONS.tsv, through code/edition_loader_v1.rows()); read_part's banner check is unchanged. Sections 1 on are edition 2's text unchanged.

## 0. In force from the install (CLK's row file work_CLK/speed/install/ROW_C8_V4.tsv; the edition before: prod_C8_v4.py f817cb95dbaf5642, row 17)

| piece | file | sha16 |
|---|---|---|
| card (edition 4, 213 lines) | registers/CARD_C8_V4.md | b633116f20c822c2 |
| producer (a cut edition, its own driver) | code/prod_C8_v5.py | 5980ca1bc6cfc6a3 |

Every other column of the row as row 17 (settings, needs, argv, links, memory). Its pass: the card's line 'INSTALL PASS C8 prod_C8_v5.py 5980ca1bc6cfc6a3 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9102'.

## 1. What it is (card part 1, lines 8 to 57)

| question | card lines |
|---|---|
| What it is | 10 to 11 |
| What it is used for | 12 to 13 |
| How to read it | 14 to 21 |
| Who reads it today, and by what rule | 22 to 32 |
| The five decisions | 33 to 42 |
| The settings | 43 to 55 |
| The scale and the limits | 56 to 57 |

## 2. The metrics: 9 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 89 to 115). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_C8_V1.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/C8.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 446 | 47 | 12, 15, 29, 41 | 64, 70, 94, 95, 96, 100, 110 | N1a N1b N1c N1d N1f N2 N4a N4b N5 N5b N6 N8 E1 E101 E102 E103 E104 E105 E106 E110 E111 E114 E119 E120 (24) | 60 s / 60 s | YES | m3_wick_share, coin.m3_wick_share, coin.m3_wick_share@m0 | yes |
| S02 | 447 | 48 | 12, 16, 29, 38, 41 | 64, 70, 77, 94, 97, 100, 110 | N1a N1f N2 N4a N4b N5 N6 E1 E101 E102 E103 E104 E105 E106 E107 E110 (16) | 60 s / 60 s | YES | m3_body_share, coin.m3_body_share, coin.m3_body_share@m0 | yes |
| S03 | 448 | 49 | 12, 17, 29 | 64, 70, 94, 98, 100, 110 | N1a N1f N2 N4a N4b N5 N6 N8 E1 E101 E102 E103 E104 E105 E106 E110 (16) | 60 s / 60 s | YES | m3_range_pct, coin.m3_range_pct, coin.m3_range_pct@m0 | yes |
| S04 | 449 | 50 | 12, 27, 39 | 64, 70, 103, 110 | N1a N1b N1c N1d N1e N1f N2 N5 N7a N7b N7c E1 E101 E108 E109 E110 E111 E112 E113 E114 E115 E116 E120 (23) | 60 s / 60 s | YES | m3_mkt_wick_share_median, m3_mkt_wick_share_median@m0 | yes |
| S04.coverage | 450 | 50 | 12, 27, 39 | 64, 70, 83, 103, 110 | N1a N7a N7b E101 E108 (5) | 60 s / 60 s | NO | - | yes |
| S05 | 451 | 51 | 12, 29 | 70, 103 | N1a N1e N1f N2 N7b N7c E1 E101 (8) | 60 s / 60 s | YES | m3_mkt_body_share_median, m3_mkt_body_share_median@m0 | yes |
| S05.coverage | 452 | 51 | 12, 29 | 70, 83, 103 | none (0) | 60 s / 60 s | NO | - | yes |
| S06 | 453 | 52 | 12, 26, 39 | 70, 103 | N1a N1d N1e N1f N2 N5 N7a N7b N7c E1 E101 E108 E109 E111 E115 (15) | 60 s / 60 s | YES | m3_mkt_range_pct_median, m3_mkt_range_pct_median@m0 | yes |
| S06.coverage | 454 | 52 | 12, 26, 39 | 70, 83, 103 | N2 N7a N7c E101 E108 E109 (6) | 60 s / 60 s | NO | - | yes |

Notes, each with its source:
- 9 of the 9 register names are built on 21 Jul.
- Fifths NO (register column fifths): 3 names: S04.coverage, S05.coverage, S06.coverage.
- The register rows were written for prod_C8_v1.py; the edition in force is prod_C8_v2.py (V23).
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 58 to 88)

- Part 2's headings: **Inputs** line 60; **Outputs** line 70.
- Producers it needs in a day build (V23 column needs, read from their built parts): C13,C13@-1.
- Producer code its edition names (grep of code/prod_C8_v2.py): prod_C10_v2 (the edition in force); prod_C13_v1 (NOT the edition in force: prod_C13_v2.py); prod_C13_v2 (the edition in force); prod_C8_v1 (NOT the edition in force: prod_C8_v2.py).
- Its driver ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/prod_C8_v2.py (sha16 on disk e13f31b8fc809141) names: prod_C10_v2 (the edition in force); prod_C13_v1 (NOT the edition in force: prod_C13_v2.py); prod_C13_v2 (the edition in force); prod_C8_v1 (NOT the edition in force: prod_C8_v2.py); prod_C8_v2 (the edition in force).
- Code of code/ it imports: prod_C8_v1.py 60f419fcc995bf17, prove_C8_v1.py d559f5303e3fb04f.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/C8.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 7030 | - |
| driver | prod_C8_v2.py | e13f31b8fc809141 |
| driver | day_build_v30.py | 8ffa5df3558da5a6 |
| edition | prod_C8_v2.py | e13f31b8fc809141 |
| settings | SETTINGS_C8_V1.tsv | 390a912c2e59a825 |
| marker | trades_v1_20260719 | 5def5aa6b41db128 |
| marker | trades_v1_20260720 | 6756a55419bd73cc |
| marker | trades_v1_20260721 | 582e6d2232dab31f |
| marker | liquidations_v7_20260718 | 27d087ce11d61579 |
| marker | liquidations_v7_20260719 | d75ae6edcbc1089e |
| marker | liquidations_v7_20260720 | 6c10695656086fd1 |
| marker | liquidations_v7_20260721 | f26674416f6489b1 |
| marker | book_ticker_v2_20260720 | a528b4c18de6212e |
| marker | book_ticker_v2_20260721 | 09b2a6c4ca82d979 |
| marker | quotes_v2_20260720 | 47c15cbddcedc911 |
| marker | quotes_v2_20260721 | 81d7b59c8c5944d3 |
| links | links_C8_7030_r2 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 58 to 88)

- Part 2's output lines: **Outputs** line 70.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): C8.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/C8.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/C8.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/C8.manifest.tsv of each day folder: 224,640 rows, 9 names, 51 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721; 216,000 rows, 9 names, 49 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming C8: 156, 243, 542, 543, 544, 712.

## 5. How it is computed (card part 3, lines 89 to 115)

- Part 3's headings: **Source.** line 91; **Processing.** line 93; **OPEN choices** line 112.
- In the code: 13 lines marked '# M:' (13 different names) in code/prod_C8_v2.py (grep).
- Lines of the card holding the word OPEN: 99, 100, 112.

## 6. Edge cases (card part 4, lines 116 to 164; registers/EDGES_C8_V1.tsv 92fd13b2c951b390)

- 35 cases in EDGES_C8_V1.tsv: 16 shared input cases (N ids) and 19 own cases (E ids).
- Part 4's headings: **C8's own cases:** line 141.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 165 to 186)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 169 | "each case planted as real files (code/plant_Q1_v1.py, a new folder per run on the SSD), read through prod_C13_v1.py and then prod_C8_v1.py (C13's rows as its inputs): day() for a case read at m, at() " |
| T2 Two readings | 170 | "each case through the independent reading code/oracle_C8_v1.py (C13's reading oracle_C13_v2.py, then C8's rules; edges_check_v14.py --card, before building) / it equals the hand answer" |
| T3 Real day | 171 | "17 Sep 2026: every setting at every minute end, the coin settings for BTC, ETH and PENGU, the market settings over the whole roster / every value equals the independent reading run on the day's rows (" |
| T4 Stamps and empties | 172 | "every value of T3's day() / the 8 stamps filled; empty never 0; known_at never after as_of; the stamper refuses a value beside a reason and a known_at after as_of" |
| T5 Same bytes | 173 | "day() of 17 Sep run twice / the same hash" |
| T6 Levels | 174 | "from T3 / the scale written into part 1 (a later edition)" |
| T3 rows text (every line after the banne | 180 | "20 Jul: edition 2 9fca672bc41198af, the built part 9fca672bc41198af: SAME (4 coins of 20 Jul's roster not in 19 Jul's part computed by rule 17d). 17 Sep: a42b04f1a0f582c7 SAME (no 16 Sep part: the 48 " |
| T4 stamps | 181 | "20 Jul: 224,640 rows stamped, 0 faults; 17 Sep: 216,000 rows, 0 faults; the stamper refused 2 of 2 planted faults: PASS" |
| T5 same bytes | 182 | "day() twice: 20 Jul f59759b1795037cb twice, 17 Sep 8ba9b3661304dbc9 twice: SAME. Rows digest (the manifest left out): 20 Jul a05665ba35ff8760, 17 Sep cfba0dae456e2e03; set beside edition 1's rows dige" |
| Breaks of rule 17 (20 Jul) | 183 | "value read as float: CAUGHT (a crash, AttributeError: not counted case by case); stale inverted: CAUGHT; no D-1 minute end: CAUGHT" |
| T1 and T2 | 185 | "edition 1's day() is imported unchanged: its T1 cases run the same code; T1 again through edition 2 and T2 (edges_check_v14 --card on this card) by runner job, results in hb/DB2.txt" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 170 |
| code/oracle_C13_v2.py | 27bea52fad3c003b | 170 |
| code/oracle_C8_v1.py | 1b5b75fd5ffc9a87 | 170, 171 |
| code/plant_Q1_v1.py | 516e6af50d095646 | 169 |
| code/prod_C13_v1.py | 87efdabe7b3d443a | 169 |
| code/prod_C8_v1.py | 60f419fcc995bf17 | 169 |
| work_DB2/opt/c13cons_ | a name pattern in the card (the text goes on with '<'), not one file | 176 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 6857 | orch1_20260817/runner/Q_JUDGE/logs/6857_judge_DB2_opt_C13cons_v2_20260720.status; orch1_20260817/runner/Q_JUDGE/logs/6857_judge_DB2_opt_C13cons_v2_20260720.log | 176 |
| 6858 | orch1_20260817/runner/Q_BUILD/logs/6858_judge_DB2_opt_C13cons_v2_20260917.status; orch1_20260817/runner/Q_BUILD/logs/6858_judge_DB2_opt_C13cons_v2_20260917.log | 176 |
| 6859 | orch1_20260817/runner/Q_BUILD/logs/6859_judge_DB2_opt_old_C13cons_20260720.status; orch1_20260817/runner/Q_BUILD/logs/6859_judge_DB2_opt_old_C13cons_20260720.log | 182 |
| 6860 | orch1_20260817/runner/Q_BUILD/logs/6860_judge_DB2_opt_old_C13cons_20260917.log; orch1_20260817/runner/Q_BUILD/logs/6860_judge_DB2_opt_old_C13cons_20260917.status | 182 |

Heartbeat lines named: hb/DB2.txt.

## 8. Interfaces: who reads C8, and how

| reader | what it reads | how | source |
|---|---|---|---|
| FIFTHS (prod_FIFTHS_v6.py) | C8's built part | handed in by the day build | V23 row FIFTHS, column needs: C8 |
| HEALTH (prod_HEALTH_v5.py) | C8's built part | handed in by the day build | V23 row HEALTH, column needs: C8 |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming C8: 86.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading C8's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). C8's driver: code/prod_C8_v2.py e13f31b8fc809141, arguments 'part_D=@C13:0 part_Dm1=@C13:-1 packs={PK} workers=8 digest=prove_C8_v1', packs style parts, MEM 2,000 MB (V23 row C8).
- The editions of C8 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_C8_v1.py | 60f419fcc995bf17 | 2026-10-05T00:30:42Z | older |
| code/prod_C8_v2.py | e13f31b8fc809141 | 2026-10-05T20:06:13Z | in force (V23) |

- The days, from each day folder's parts/C8.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | C8.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_C8_v2.py | 224,640 | 51 | bd560ffd823fcbf3 | c65c6e8fa6bee19b | NO_T5 | 2026-10-06T00:03:12Z | yes |
| 20260707 | 20260707_r3 | prod_C8_v2.py | 224,640 | 51 | 3092414390c9dd8e | 2a1f159dd5ee13db | NO_T5 | 2026-10-05T23:57:26Z | yes |
| 20260708 | 20260708_r3 | prod_C8_v2.py | 224,640 | 51 | c8a7b65392d35158 | bf21a008c1fc6edf | NO_T5 | 2026-10-05T23:58:36Z | yes |
| 20260709 | 20260709_r3 | prod_C8_v2.py | 224,640 | 51 | e6fdeb667ff66b1a | b36c5fcd99a9b198 | NO_T5 | 2026-10-05T23:59:11Z | yes |
| 20260710 | 20260710_r3 | prod_C8_v2.py | 224,640 | 51 | 6a8322a6c2413a33 | 80954d89d1b902f7 | NO_T5 | 2026-10-05T23:59:52Z | yes |
| 20260711 | 20260711_r3 | prod_C8_v2.py | 224,640 | 51 | 7260f3ad071509f7 | f63c198dd5e803b4 | NO_T5 | 2026-10-06T00:00:03Z | yes |
| 20260712 | 20260712_r3 | prod_C8_v2.py | 224,640 | 51 | d12f7cfe151ef144 | 185b5a4b83c181cc | NO_T5 | 2026-10-06T00:00:24Z | yes |
| 20260713 | 20260713_r3 | prod_C8_v2.py | 224,640 | 51 | 577be77dbec03aba | 0658de577d7e3760 | NO_T5 | 2026-10-06T00:00:52Z | yes |
| 20260714 | 20260714_r3 | prod_C8_v2.py | 224,640 | 51 | 065b70b298469a53 | 8f1f7be1d6015d59 | NO_T5 | 2026-10-06T00:01:18Z | yes |
| 20260715 | 20260715_r3 | prod_C8_v2.py | 224,640 | 51 | c760b78a4814efb2 | 09b443ee60e3f16e | NO_T5 | 2026-10-06T00:01:42Z | yes |
| 20260716 | 20260716_r3 | prod_C8_v2.py | 224,640 | 51 | dadd6103f6b3bca8 | 05aba66778025f5e | NO_T5 | 2026-10-06T00:02:06Z | yes |
| 20260717 | 20260717_r3 | prod_C8_v2.py | 224,640 | 51 | 3759f2cd466a760c | a2cdc1c1634786bc | NO_T5 | 2026-10-06T00:02:36Z | yes |
| 20260718 | 20260718_r3 | prod_C8_v2.py | 224,640 | 51 | d557f0b4d494d253 | 0a05bfb5d5b5f05f | NO_T5 | 2026-10-06T00:02:56Z | yes |
| 20260719 | 20260719_r3 | prod_C8_v2.py | 224,640 | 51 | a9518f97c914f333 | b82c4a0899b02951 | NO_T5 | 2026-10-06T00:03:15Z | yes |
| 20260720 | 20260720_r3 | prod_C8_v2.py | 224,640 | 51 | 2b0f6bb6d1dfd80b | dd4a4591e1e07c20 | NO_T5 | 2026-10-06T00:21:06Z | yes |
| 20260721 | 20260721_r5 | prod_C8_v2.py | 224,640 | 51 | 5f3355df757404cd | 057173aee162ba49 | NO_T5 | 2026-10-06T00:36:59Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_C8_v1.py | 216,000 | 49 | 8d734f924f17e6d5 | df81bdc8c182fc80 | EQUAL | 2026-10-05T06:06:43Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. C8's baseline rows (what the push check will read)

The rows C8 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| C8 architecture V1 | registers/ARCH_C8_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | C8's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing C8 | the registers it names | - | - |
| C8 card V2 | registers/CARD_C8_V2.md | 49c353e88382177f | 2026-10-05T20:11:39Z | T2 (edges_check_v14 --card) | card part 5 | C8's definition, five parts | before reading or changing C8 | - | - | - |
| C8 settings V1 | registers/SETTINGS_C8_V1.tsv | 390a912c2e59a825 | 2026-10-05T00:05:42Z | T1, T2 | card part 5 | the settings as data | read by code/prod_C8_v2.py | - | - | - |
| C8 edges V1 | registers/EDGES_C8_V1.tsv | 92fd13b2c951b390 | 2026-10-05T00:11:25Z | T2 | card part 5 | the 35 edge cases as data | T1 and T2 | - | - | - |
| C8 oracle_C8_v1.py | code/oracle_C8_v1.py | 1b5b75fd5ffc9a87 | 2026-10-05T00:19:14Z | named in card part 5 | card part 5, lines 170, 171 | oracle_C8_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3, THE INDEPENDENT READING OF C8 candle_anatomy, written  | the tests of card part 5 | - | - | - |
| C8 oracle_C8_v2.py | code/oracle_C8_v2.py | c7055958545c83d6 | 2026-10-05T00:23:38Z | - | - | oracle_C8_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (1b5b75fd5ffc9a87) with the planted worl | not named by the card in force or V23 | - | - | - |
| C8 prod_C8_v1.py | code/prod_C8_v1.py | 60f419fcc995bf17 | 2026-10-05T00:30:42Z | - | - | prod_C8_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C8 candle_anatomy, written from  | history; never for a new build | - | - | - |
| C8 prod_C8_v2.py | code/prod_C8_v2.py | e13f31b8fc809141 | 2026-10-05T20:06:13Z | T1 to T5 (card part 5) | card part 5, lines 165 on | prod_C8_v2.py (DB2 for the JUDGE, board 4g, 5 Oct 2026). PAPER F258. C8, EDITION 2: edition 1 (prod_C8_v1.py 60f419fcc99 | the edition in force (L0B_EDITIONS_V23) | - | - | prod_C8_v1, prove_C8_v1 |
| C8 prove_C8_v1.py | code/prove_C8_v1.py | d559f5303e3fb04f | 2026-10-05T00:37:05Z | - | - | prove_C8_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test) of C8 candle_anatomy: a copy of prove_C13_v2.py ( | not named by the card in force or V23 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/prod_C8_v2.py e13f31b8fc809141.
The shared pieces it runs on get their rows in the unit's SHARED table: code/prove_C8_v1.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of C8 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 141 (2026-10-07T14:00:18Z, INSTALL): prod_C8_v5.py 5980ca1bc6cfc6a3; driver ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/prod_C8_v5.py 5980ca1bc6cfc6a3; card CARD_C8_V4.md b633116f20c822c2; status IN.

### 11a. Every installed row of C8, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 17 | 2026-10-07T00:39:53Z | SEED | prod_C8_v4.py | f817cb95dbaf5642 | prod_C8_v4.py | f817cb95dbaf5642 | CARD_C8_V3.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | LYD gL: import-only edition of prod_C8_v2.py (FOR LYD 21:42:06Z): rows digest equal to the in-force edition and to the finals' t5_hash on 20 and 21 Jul (jobs 8667,8651); V13: cut of prod_C8_v1.py (CARD_C8_V2.md 49c353e88382177f: C13 read from its built parts, rows byte for byte the same: jobs 6842,  ... |
| 141 | 2026-10-07T14:00:18Z | INSTALL | prod_C8_v5.py | 5980ca1bc6cfc6a3 | prod_C8_v5.py | 5980ca1bc6cfc6a3 | CARD_C8_V4.md | IN | INSTALL PASS C8 prod_C8_v5.py 5980ca1bc6cfc6a3 jobs 9102; card CARD_C8_V4.md b633116f20c822c2 | EDITIONS edition (CLK, 7 Oct 2026): prod_C8_v5 = v4 reading the parts of every installed edition of C13 (CARD CARD_C8_V4.md); T5 job 9102 on C13 v3's parts: 20 Jul eafc231a33bf9c53, the final byte for byte; the edition before: LYD gL: import-only edition of prod_C8_v2.py (FOR LYD 21:42:06Z): rows di ... |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_C8_v1.py | 60f419fcc995bf17 | never | prod_C8_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C8 candle_anatomy, written from its card |
| prod_C8_v2.py | e13f31b8fc809141 | never | prod_C8_v2.py (DB2 for the JUDGE, board 4g, 5 Oct 2026). PAPER F258. C8, EDITION 2: edition 1 (prod_C8_v1.py 60f419fcc995bf17: its |
| prod_C8_v3.py | b27205d5f2283d74 | never | prod_C8_v3.py (LYD for the JUDGE, 6 Oct 2026, board gL, FOR LYD 21:42:06Z: IMPORT-ONLY EDITION 3 = prod_C8_v1.py 60f419fcc995bf17 with ONLY its producer import through code/edition_loader_v1.py, C13 = EL.load('C13'); no rule, line or name changed). Edition 1: prod_C8_v1.py (the JUDGE lane, 5 Oct 202 ... |
| prod_C8_v4.py | f817cb95dbaf5642 | 17 | prod_C8_v4.py (LYD for the JUDGE, 6 Oct 2026, board gL: IMPORT-ONLY EDITION 4 = prod_C8_v2.py e13f31b8fc809141 (in force) with ONLY its imports changed: prod_C8_v3 (= edition 1 with C13 through code/edition_loader_v1.py) for prod_C8_v1, prove_C8_v2 for prove_C8_v1; nothing else). Edition 2: prod_C8_ ... |
| prod_C8_v5.py | 5980ca1bc6cfc6a3 | 141 | prod_C8_v5.py EDITION 5 (CLK for the JUDGE, 7 Oct 2026 14:0xZ, PAPER F258; FOR CLK 13:48:05Z: C13 v3 installed, row 94, its parts refused by the |

A new edition of C8 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
