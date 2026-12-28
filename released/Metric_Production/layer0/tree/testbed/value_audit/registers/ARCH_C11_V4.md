# C11 level_distance: the architecture document (edition 4)

Edition 4 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_C11_V3.md 89111ab940cd15e0 with ONLY section 11 added (every edition of C11, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

**Edition 2 (LYD for the JUDGE, 6 Oct 2026, board gL; FOR LYD 21:42:06Z, FOR ALL 21:41:50Z).** The import-only edition: code/prod_C11_v4.py (6a0cfad4d674faf1) wraps code/prod_C11_v3.py, which loads C13 through code/edition_loader_v1.py instead of an older edition's file (card CARD_C11_V3.md, its first paragraph and part 5: THE FAST PATH, rows digest of the new edition equal to the in-force one on 20 and 21 Jul, jobs 8667 and 8651). Only section 0 changes. The card CARD_C11_V3.md has 2 lines inserted after line 1 against CARD_C11_V2.md (and part 5 longer): every card line number in sections 1 and later is the older card's, add 2 to read it in CARD_C11_V3.md.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.

**Edition 3 of this document (CLK for the JUDGE, 7 Oct 2026; FOR CLK 13:48:05Z; the owner, 6 Oct 2026: the architecture document is updated whenever a producer is modified).** It names in section 0 code/prod_C11_v5.py 9a3a013dd3f910bd (edition 2 of this document, registers/ARCH_C11_V2.md fe66d3fd1123619a, named prod_C11_v4.py 6a0cfad4d674faf1) and the card edition 4. The only change: EDITIONS13 is an _Editions object (the named editions, and every edition of that producer with a row of PRODUCER_EDITIONS.tsv, through code/edition_loader_v1.rows()); read_part's banner check is unchanged. Sections 1 on are edition 2's text unchanged.

## 0. In force from the install (CLK's row file work_CLK/speed/install/ROW_C11_V4.tsv; the edition before: prod_C11_v4.py 6a0cfad4d674faf1, row 20)

| piece | file | sha16 |
|---|---|---|
| card (edition 4, 195 lines) | registers/CARD_C11_V4.md | d9b8ee9000c5ab14 |
| producer (a cut edition, its own driver) | code/prod_C11_v5.py | 9a3a013dd3f910bd |

Every other column of the row as row 20 (settings, needs, argv, links, memory). Its pass: the card's line 'INSTALL PASS C11 prod_C11_v5.py 9a3a013dd3f910bd T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9102'.

## 1. What it is (card part 1, lines 8 to 55)

| question | card lines |
|---|---|
| What it is | 10 to 11 |
| What it is used for | 12 to 13 |
| How to read it | 14 to 22 |
| Who reads it today, and by what rule | 23 to 30 |
| The five decisions | 31 to 40 |
| The settings | 41 to 53 |
| The scale and the limits | 54 to 55 |

## 2. The metrics: 8 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 85 to 109). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_C11_V1.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/C11.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 566 | 45 | 12, 27, 37 | 62, 93, 95, 102 | N1a N1b N1c N1d N1f N2 N3a N3b N4 N5 N5b N6 N8 E1 E401 E404 E405 E408 E409 E410 E411 (21) | 60 s / 60 s | YES | S.dist_dayhigh_pct | yes |
| S02 | 567 | 46 | 12, 27, 37 | 62, 93, 95, 102 | N1f N2 N4 E1 E401 E404 E408 (7) | 60 s / 60 s | YES | S.dist_daylow_pct | yes |
| S03 | 568 | 47 | 12, 27 | 62, 94, 102 | N1f N2 N4 N6 E1 E401 E403 (7) | 60 s / 60 s | YES | S.dist_dayhigh_atr | yes |
| S04 | 569 | 48 | 12, 27 | 94, 102 | N1f N2 E1 E401 (4) | 60 s / 60 s | YES | S.dist_daylow_atr | yes |
| S05 | 570 | 49 | 12, 27, 36 | 95 | N1f N2 E1 E401 E404 (5) | 60 s / 60 s | YES | S.dist_extreme_side_pct | yes |
| S06 | 571 | 50 | 12, 27, 37 | 96 | N1f N2 N3a N3b N4 N6 E1 E401 E402 (9) | 60 s / 60 s | YES | S.dist_pdhigh_pct | yes |
| S07 | 572 | 51 | 12, 27, 37 | 96 | N1f N2 N4 N6 E1 E401 E402 E403 (8) | 60 s / 60 s | YES | S.dist_pdlow_pct | yes |
| S08 | 573 | 52 | 12, 27, 36 | 96, 97 | N1f N2 N3a N3b N4 N6 E1 E401 E402 E403 E405 E408 (12) | 60 s / 60 s | NO | S.pd_extreme_crossed_side | yes |

Notes, each with its source:
- 8 of the 8 register names are built on 21 Jul.
- Fifths NO (register column fifths): 1 names: S08.
- The register rows were written for prod_C11_v1.py; the edition in force is prod_C11_v2.py (V23).
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 56 to 84)

- Part 2's headings: **Inputs** line 58; **Outputs** line 66.
- Producers it needs in a day build (V23 column needs, read from their built parts): C13,C13@-1.
- Producer code its edition names (grep of code/prod_C11_v2.py): prod_C10_v2 (the edition in force); prod_C11_v1 (NOT the edition in force: prod_C11_v2.py); prod_C13_v1 (NOT the edition in force: prod_C13_v2.py); prod_C13_v2 (the edition in force).
- Its driver ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/prod_C11_v2.py (sha16 on disk 2f6862733cabf8bc) names: prod_C10_v2 (the edition in force); prod_C11_v1 (NOT the edition in force: prod_C11_v2.py); prod_C11_v2 (the edition in force); prod_C13_v1 (NOT the edition in force: prod_C13_v2.py); prod_C13_v2 (the edition in force).
- Code of code/ it imports: prod_C11_v1.py fb99dca5e0bc155e, prove_C11_v1.py 935722721e06c94a.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/C11.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 7030 | - |
| driver | prod_C11_v2.py | 2f6862733cabf8bc |
| driver | day_build_v30.py | 8ffa5df3558da5a6 |
| edition | prod_C11_v2.py | 2f6862733cabf8bc |
| settings | SETTINGS_C11_V1.tsv | 4b2ee29e0bbdeb1b |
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
| links | links_C11_7030_r2 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 56 to 84)

- Part 2's output lines: **Outputs** line 66.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): C11.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/C11.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/C11.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/C11.manifest.tsv of each day folder: 576,000 rows, 8 names, 50 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721; 552,960 rows, 8 names, 48 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming C11: 159, 246, 551, 552, 712.

## 5. How it is computed (card part 3, lines 85 to 109)

- Part 3's headings: **Source.** line 87; **Processing.** line 89; **OPEN choices** line 104.
- In the code: 13 lines marked '# M:' (13 different names) in code/prod_C11_v2.py (grep).
- Lines of the card holding the word OPEN: 6, 90, 94, 95, 97, 104.

## 6. Edge cases (card part 4, lines 110 to 146; registers/EDGES_C11_V1.tsv 1ef0d9041104ce9f)

- 23 cases in EDGES_C11_V1.tsv: 13 shared input cases (N ids) and 10 own cases (E ids).
- Part 4's headings: **C11's own cases:** line 132.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 147 to 168)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 151 | "each case planted as real files (code/plant_Q1_v2.py, a new folder per run on the SSD), read through prod_C13_v1.py (D-1 and D) and then prod_C11_v1.py: day() for a case read at m, at() for a case rea" |
| T2 Two readings | 152 | "each case through the independent reading code/oracle_C11_v1.py (C13's reading oracle_C13_v3.py, then C11's rules; edges_check_v14.py --card, before building) / it equals the hand answer" |
| T3 Real day | 153 | "17 Sep 2026: every setting of the 48 coins at every minute end / every value equals the independent reading on the day's rows (oracle_C11_v1.py on C13's trades reading of every roster coin, 16 and 17 " |
| T4 Stamps and empties | 154 | "every value of T3's day() / the 8 stamps filled; empty never 0; known_at never after as_of; the stamper refuses a value beside a reason and a known_at after as_of" |
| T5 Same bytes | 155 | "day() of 17 Sep run twice / the same hash" |
| T6 Levels | 156 | "from T3 / the scale written into part 1 (a later edition)" |
| T3 rows text (every line after the banne | 162 | "20 Jul: edition 2 0528ba719e49cd87, the built part 0528ba719e49cd87: SAME (4 coins of 20 Jul's roster not in 19 Jul's part computed by rule 13d). 17 Sep: 0e58a5363c6fa5c7 SAME (no 16 Sep part: the 48 " |
| T4 stamps | 163 | "20 Jul: 576,000 rows stamped, 0 faults; 17 Sep: 552,960 rows, 0 faults; the stamper refused 2 of 2 planted faults: PASS" |
| T5 same bytes | 164 | "day() twice: 20 Jul 28ff32fc9f12ea05 twice, 17 Sep e69ef3861cd12daf twice: SAME. Rows digest (the manifest left out): 20 Jul b265bb981bc7f01b, 17 Sep e5bc0a44bdcad0a2; set beside edition 1's rows dige" |
| Breaks of rule 13 (20 Jul) | 165 | "value read as float: CAUGHT; stale inverted: CAUGHT; D-1 window one minute end short: CAUGHT" |
| T1 and T2 | 167 | "edition 1's day() is imported unchanged: its T1 cases run the same code; T1 again through edition 2 and T2 (edges_check_v14 --card on this card) by runner job, results in hb/DB2.txt" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 152 |
| code/oracle_C11_v1.py | da569c9bfd2b8e79 | 152, 153 |
| code/oracle_C13_v3.py | b1c756e0024bc2a1 | 152 |
| code/plant_Q1_v2.py | ed3fdffe3f368d16 | 151 |
| code/prod_C11_v1.py | fb99dca5e0bc155e | 151 |
| code/prod_C13_v1.py | 87efdabe7b3d443a | 151 |
| work_DB2/opt/c13cons_ | a name pattern in the card (the text goes on with '<'), not one file | 158 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 6857 | orch1_20260817/runner/Q_JUDGE/logs/6857_judge_DB2_opt_C13cons_v2_20260720.status; orch1_20260817/runner/Q_JUDGE/logs/6857_judge_DB2_opt_C13cons_v2_20260720.log | 158 |
| 6858 | orch1_20260817/runner/Q_BUILD/logs/6858_judge_DB2_opt_C13cons_v2_20260917.status; orch1_20260817/runner/Q_BUILD/logs/6858_judge_DB2_opt_C13cons_v2_20260917.log | 158 |
| 6859 | orch1_20260817/runner/Q_BUILD/logs/6859_judge_DB2_opt_old_C13cons_20260720.status; orch1_20260817/runner/Q_BUILD/logs/6859_judge_DB2_opt_old_C13cons_20260720.log | 164 |
| 6860 | orch1_20260817/runner/Q_BUILD/logs/6860_judge_DB2_opt_old_C13cons_20260917.log; orch1_20260817/runner/Q_BUILD/logs/6860_judge_DB2_opt_old_C13cons_20260917.status | 164 |

Heartbeat lines named: hb/DB2.txt.

## 8. Interfaces: who reads C11, and how

| reader | what it reads | how | source |
|---|---|---|---|
| FIFTHS (prod_FIFTHS_v6.py) | C11's built part | handed in by the day build | V23 row FIFTHS, column needs: C11 |
| HEALTH (prod_HEALTH_v5.py) | C11's built part | handed in by the day build | V23 row HEALTH, column needs: C11 |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming C11: 86.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading C11's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). C11's driver: code/prod_C11_v2.py 2f6862733cabf8bc, arguments 'part_D=@C13:0 part_Dm1=@C13:-1 packs={PK} workers=8 digest=prove_C11_v1', packs style parts, MEM 2,000 MB (V23 row C11).
- The editions of C11 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_C11_v1.py | fb99dca5e0bc155e | 2026-10-05T02:43:55Z | older |
| code/prod_C11_v2.py | 2f6862733cabf8bc | 2026-10-05T20:06:13Z | in force (V23) |

- The days, from each day folder's parts/C11.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | C11.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_C11_v2.py | 576,000 | 50 | 1cc57141ff722c46 | d808c0f5d8eafa00 | NO_T5 | 2026-10-05T23:59:07Z | yes |
| 20260707 | 20260707_r3 | prod_C11_v2.py | 576,000 | 50 | 6241c7ccb12d1cc9 | 8ff126f101ffc97d | NO_T5 | 2026-10-05T23:57:15Z | yes |
| 20260708 | 20260708_r3 | prod_C11_v2.py | 576,000 | 50 | 053dc008a441d65c | 15637bcd04f77061 | NO_T5 | 2026-10-05T23:58:40Z | yes |
| 20260709 | 20260709_r3 | prod_C11_v2.py | 576,000 | 50 | 480a5eb30e703e14 | e83a51d2c0923b26 | NO_T5 | 2026-10-05T23:59:08Z | yes |
| 20260710 | 20260710_r3 | prod_C11_v2.py | 576,000 | 50 | 8061f080fe27b0ec | 4d99e2f64c7e6e21 | NO_T5 | 2026-10-05T23:59:57Z | yes |
| 20260711 | 20260711_r3 | prod_C11_v2.py | 576,000 | 50 | 23ad9bc97959941c | 932d30ddf3df973b | NO_T5 | 2026-10-06T00:00:10Z | yes |
| 20260712 | 20260712_r3 | prod_C11_v2.py | 576,000 | 50 | 18068efc509fcbdb | e71963642caf67fc | NO_T5 | 2026-10-06T00:00:29Z | yes |
| 20260713 | 20260713_r3 | prod_C11_v2.py | 576,000 | 50 | f73056853cbcca80 | cbaee26c2b252ccf | NO_T5 | 2026-10-06T00:00:57Z | yes |
| 20260714 | 20260714_r3 | prod_C11_v2.py | 576,000 | 50 | c847563718ddb282 | adecc6d9ac2aa681 | NO_T5 | 2026-10-06T00:01:23Z | yes |
| 20260715 | 20260715_r3 | prod_C11_v2.py | 576,000 | 50 | 7fddccf859d3b9c8 | bb0b9a1752c61c0c | NO_T5 | 2026-10-06T00:01:47Z | yes |
| 20260716 | 20260716_r3 | prod_C11_v2.py | 576,000 | 50 | 5f7f352d1bed2f37 | 211263be8152187f | NO_T5 | 2026-10-06T00:02:11Z | yes |
| 20260717 | 20260717_r3 | prod_C11_v2.py | 576,000 | 50 | a6a2eebf3f6801d6 | 0001808feef49133 | NO_T5 | 2026-10-06T00:02:41Z | yes |
| 20260718 | 20260718_r3 | prod_C11_v2.py | 576,000 | 50 | 061bc61ff63b04dc | 3c28d3ebe8c0cb5c | NO_T5 | 2026-10-06T00:03:01Z | yes |
| 20260719 | 20260719_r3 | prod_C11_v2.py | 576,000 | 50 | 3f3983eef4109be7 | 90db4cb109e59f84 | NO_T5 | 2026-10-06T00:03:15Z | yes |
| 20260720 | 20260720_r3 | prod_C11_v2.py | 576,000 | 50 | f39dacdba8487d03 | 0977f086ab896755 | NO_T5 | 2026-10-06T00:20:57Z | yes |
| 20260721 | 20260721_r5 | prod_C11_v2.py | 576,000 | 50 | 9dbe2693d9741298 | c7628e5caf97419e | NO_T5 | 2026-10-06T00:37:03Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_C11_v1.py | 552,960 | 48 | 27490ae788bf3c83 | 04faeb45ba41db27 | EQUAL | 2026-10-05T06:05:04Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. C11's baseline rows (what the push check will read)

The rows C11 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| C11 architecture V1 | registers/ARCH_C11_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | C11's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing C11 | the registers it names | - | - |
| C11 card V2 | registers/CARD_C11_V2.md | 18576a7747d6d23d | 2026-10-05T20:11:39Z | T2 (edges_check_v14 --card) | card part 5 | C11's definition, five parts | before reading or changing C11 | - | - | - |
| C11 settings V1 | registers/SETTINGS_C11_V1.tsv | 4b2ee29e0bbdeb1b | 2026-10-05T02:35:03Z | T1, T2 | card part 5 | the settings as data | read by code/prod_C11_v2.py | - | - | - |
| C11 edges V1 | registers/EDGES_C11_V1.tsv | 1ef0d9041104ce9f | 2026-10-05T02:35:03Z | T2 | card part 5 | the 23 edge cases as data | T1 and T2 | - | - | - |
| C11 oracle_C11_v1.py | code/oracle_C11_v1.py | da569c9bfd2b8e79 | 2026-10-05T02:41:16Z | named in card part 5 | card part 5, lines 152, 153 | oracle_C11_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3, THE INDEPENDENT READING OF C11 level_distance, writte | the tests of card part 5 | - | - | - |
| C11 prod_C11_v1.py | code/prod_C11_v1.py | fb99dca5e0bc155e | 2026-10-05T02:43:55Z | - | - | prod_C11_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C11 level_distance, written fro | history; never for a new build | - | - | - |
| C11 prod_C11_v2.py | code/prod_C11_v2.py | 2f6862733cabf8bc | 2026-10-05T20:06:13Z | T1 to T5 (card part 5) | card part 5, lines 147 on | prod_C11_v2.py (DB2 for the JUDGE, board 4g, 5 Oct 2026). PAPER F258. C11, EDITION 2: edition 1 (prod_C11_v1.py fb99dca5 | the edition in force (L0B_EDITIONS_V23) | - | - | prod_C11_v1, prove_C11_v1 |
| C11 prove_C11_v1.py | code/prove_C11_v1.py | 935722721e06c94a | 2026-10-05T02:46:43Z | - | - | prove_C11_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test) of C11 level_distance: a copy of prove_C10_v1.py | not named by the card in force or V23 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/prod_C11_v2.py 2f6862733cabf8bc.
The shared pieces it runs on get their rows in the unit's SHARED table: code/prove_C11_v1.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of C11 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 144 (2026-10-07T14:00:18Z, INSTALL): prod_C11_v5.py 9a3a013dd3f910bd; driver ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/prod_C11_v5.py 9a3a013dd3f910bd; card CARD_C11_V4.md d9b8ee9000c5ab14; status IN.

### 11a. Every installed row of C11, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 20 | 2026-10-07T00:39:53Z | SEED | prod_C11_v4.py | 6a0cfad4d674faf1 | prod_C11_v4.py | 6a0cfad4d674faf1 | CARD_C11_V3.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | LYD gL: import-only edition of prod_C11_v2.py (FOR LYD 21:42:06Z): rows digest equal to the in-force edition and to the finals' t5_hash on 20 and 21 Jul (jobs 8667,8651); V13: cut of prod_C11_v1.py (CARD_C11_V2.md 18576a7747d6d23d: C13 read from its built parts, rows byte for byte the same: jobs 684 ... |
| 144 | 2026-10-07T14:00:18Z | INSTALL | prod_C11_v5.py | 9a3a013dd3f910bd | prod_C11_v5.py | 9a3a013dd3f910bd | CARD_C11_V4.md | IN | INSTALL PASS C11 prod_C11_v5.py 9a3a013dd3f910bd jobs 9102; card CARD_C11_V4.md d9b8ee9000c5ab14 | EDITIONS edition (CLK, 7 Oct 2026): prod_C11_v5 = v4 reading the parts of every installed edition of C13 (CARD CARD_C11_V4.md); T5 job 9102 on C13 v3's parts: 20 Jul 022f58caccdd1fff, the final byte for byte; the edition before: LYD gL: import-only edition of prod_C11_v2.py (FOR LYD 21:42:06Z): rows ... |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_C11_v1.py | fb99dca5e0bc155e | never | prod_C11_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C11 level_distance, written from its card |
| prod_C11_v2.py | 2f6862733cabf8bc | never | prod_C11_v2.py (DB2 for the JUDGE, board 4g, 5 Oct 2026). PAPER F258. C11, EDITION 2: edition 1 (prod_C11_v1.py fb99dca5e0bc155e: its |
| prod_C11_v3.py | aadf2404d260d521 | never | prod_C11_v3.py (LYD for the JUDGE, 6 Oct 2026, board gL, FOR LYD 21:42:06Z: IMPORT-ONLY EDITION 3 = prod_C11_v1.py fb99dca5e0bc155e with ONLY its producer import through code/edition_loader_v1.py, C13 = EL.load('C13'); no rule, line or name changed). Edition 1: prod_C11_v1.py (the JUDGE lane, 5 Oct  ... |
| prod_C11_v4.py | 6a0cfad4d674faf1 | 20 | prod_C11_v4.py (LYD for the JUDGE, 6 Oct 2026, board gL: IMPORT-ONLY EDITION 4 = prod_C11_v2.py 2f6862733cabf8bc (in force) with ONLY its imports changed: prod_C11_v3 (= edition 1 with C13 through code/edition_loader_v1.py) for prod_C11_v1, prove_C11_v2 for prove_C11_v1; nothing else). Edition 2: pr ... |
| prod_C11_v5.py | 9a3a013dd3f910bd | 144 | prod_C11_v5.py EDITION 5 (CLK for the JUDGE, 7 Oct 2026 14:0xZ, PAPER F258; FOR CLK 13:48:05Z: C13 v3 installed, row 94, its parts refused by the |

A new edition of C11 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
