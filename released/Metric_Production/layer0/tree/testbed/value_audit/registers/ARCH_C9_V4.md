# C9 range_register: the architecture document (edition 4)

Edition 4 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_C9_V3.md acfacc8563b8fc67 with ONLY section 11 added (every edition of C9, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

**Edition 2 (LYD for the JUDGE, 6 Oct 2026, board gL; FOR LYD 21:42:06Z, FOR ALL 21:41:50Z).** The import-only edition: code/prod_C9_v4.py (13094e38e366fa72) wraps code/prod_C9_v3.py, which loads C13 through code/edition_loader_v1.py instead of an older edition's file (card CARD_C9_V3.md, its first paragraph and part 5: THE FAST PATH, rows digest of the new edition equal to the in-force one on 20 and 21 Jul, jobs 8667 and 8651). Only section 0 changes. The card CARD_C9_V3.md has 2 lines inserted after line 1 against CARD_C9_V2.md (and part 5 longer): every card line number in sections 1 and later is the older card's, add 2 to read it in CARD_C9_V3.md.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.

**Edition 3 of this document (CLK for the JUDGE, 7 Oct 2026; FOR CLK 13:48:05Z; the owner, 6 Oct 2026: the architecture document is updated whenever a producer is modified).** It names in section 0 code/prod_C9_v5.py d8a46ee26caf5f20 (edition 2 of this document, registers/ARCH_C9_V2.md c9b6b33d8055e4a3, named prod_C9_v4.py 13094e38e366fa72) and the card edition 4. The only change: EDITIONS13 is an _Editions object (the named editions, and every edition of that producer with a row of PRODUCER_EDITIONS.tsv, through code/edition_loader_v1.rows()); read_part's banner check is unchanged. Sections 1 on are edition 2's text unchanged.

## 0. In force from the install (CLK's row file work_CLK/speed/install/ROW_C9_V4.tsv; the edition before: prod_C9_v4.py 13094e38e366fa72, row 18)

| piece | file | sha16 |
|---|---|---|
| card (edition 4, 220 lines) | registers/CARD_C9_V4.md | 0475da4281e68c35 |
| producer (a cut edition, its own driver) | code/prod_C9_v5.py | d8a46ee26caf5f20 |

Every other column of the row as row 18 (settings, needs, argv, links, memory). Its pass: the card's line 'INSTALL PASS C9 prod_C9_v5.py d8a46ee26caf5f20 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9102'.

## 1. What it is (card part 1, lines 8 to 65)

| question | card lines |
|---|---|
| What it is | 10 to 11 |
| What it is used for | 12 to 13 |
| How to read it | 14 to 21 |
| Who reads it today, and by what rule | 22 to 36 |
| The five decisions | 37 to 46 |
| The settings | 47 to 63 |
| The scale and the limits | 64 to 65 |

## 2. The metrics: 39 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 95 to 121). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_C9_V1.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/C9.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 455 | none | 12, 33, 51 | 72, 76, 116 | N1a N1b N1c N1d N1f N2 N4 N5 N5b N6 N8 E1 E201 E201b E202a E202b E203 E204 E205 E207 E211 E214 E219 E220 (24) | 60 s / 60 s | YES | - | yes |
| S02 | 456 | none | 12, 33, 52 | 72, 76, 116 | N1f N2 N7 E1 E201 E201b (6) | 60 s / 60 s | YES | - | yes |
| S03 | 457 | none | 12, 26, 53 | 72, 76, 116 | N1f N2 N4 N5 N6 E1 E201 E201b E202a E202b E205 E207 (12) | 60 s / 60 s | YES | - | yes |
| S04 | 458 | none | 12, 33, 54 | 72, 76, 116 | N1f N2 N3 E1 E201 E201b E203 E204 E206 (9) | 60 s / 60 s | YES | - | yes |
| S05 | 459 | none | 12, 33, 55 | 76 | N1f N2 E1 E201 E201b E203 E207 (7) | 60 s / 60 s | YES | - | yes |
| S06 | 460 | none | 12, 33, 56 | 76 | N1f N2 N3 N4 N5 E1 E201 E201b E202a E203 E204 E205 E206 (13) | 60 s / 60 s | YES | - | yes |
| S07 | 461 | none | 12, 33, 57 | 76 | N1f N2 N4 N6 E1 E201 E201b E202a E205 E207 (10) | 60 s / 60 s | YES | - | yes |
| S08 | 462 | none | 12, 29, 51 | 76 | N1f E1 E201 E202b E202c (5) | 60 s / 60 s | YES | - | yes |
| S09 | 463 | none | 12, 33, 52 | 76 | N1f E1 E201 (3) | 60 s / 60 s | YES | - | yes |
| S10 | 464 | none | 12, 26, 53 | 76 | N1f E1 E201 (3) | 60 s / 60 s | YES | - | yes |
| S11 | 465 | none | 12, 33, 54 | 76 | N1f E1 E201 (3) | 60 s / 60 s | YES | - | yes |
| S12 | 466 | none | 12, 33, 55 | 76 | N1f E1 E201 (3) | 60 s / 60 s | YES | - | yes |
| S13 | 467 | none | 12, 33, 56 | 76 | N1f E1 E201 E202b (4) | 60 s / 60 s | YES | - | yes |
| S14 | 468 | none | 12, 28, 57 | 76 | N1f E1 E201 (3) | 60 s / 60 s | YES | - | yes |
| S15 | 469 | none | 12, 28, 51 | 76 | N1f E1 E201 E202c (4) | 60 s / 60 s | YES | - | yes |
| S16 | 470 | none | 12, 26, 29, 30, 52 | 76 | N1f E1 E201 (3) | 60 s / 60 s | YES | - | yes |
| S17 | 471 | none | 12, 26, 53 | 76 | N1f E1 E201 (3) | 60 s / 60 s | YES | - | yes |
| S18 | 472 | none | 12, 26, 27, 54 | 76 | N1f E1 E201 (3) | 60 s / 60 s | YES | - | yes |
| S19 | 473 | none | 12, 27, 55 | 76 | N1f E1 E201 (3) | 60 s / 60 s | YES | - | yes |
| S20 | 474 | none | 12, 26, 27, 56 | 76 | N1f E1 E201 E202c (4) | 60 s / 60 s | YES | - | yes |
| S21 | 475 | none | 12, 28, 57 | 76 | N1f E1 E201 (3) | 60 s / 60 s | YES | - | yes |
| S22 | 476 | none | 12, 27, 58 | 76, 111 | N1a N1b N1c N1d N1e N1f N2 N7 E1 E201 E210 E211 E212 E213 E214 E215 E216 E217 E218 E220 (20) | 60 s / 60 s | YES | - | yes |
| S22.coverage | 477 | none | 12, 27, 58 | 76, 89, 111 | N1a N7 E201 (3) | 60 s / 60 s | NO | - | yes |
| S23 | 478 | none | 12, 33, 59 | 76, 111 | N1a N1d N1e N1f N2 N7 E1 E201 E210 E215 E217 (11) | 60 s / 60 s | YES | - | yes |
| S23.coverage | 479 | none | 12, 33, 59 | 76, 89, 111 | E201 (1) | 60 s / 60 s | NO | - | yes |
| S24 | 480 | none | 12, 33, 60 | 76, 111 | N1a N1e N1f N2 N7 E1 E201 E210 (8) | 60 s / 60 s | YES | - | yes |
| S24.coverage | 481 | none | 12, 33, 60 | 76, 89, 111 | E210 (1) | 60 s / 60 s | NO | - | yes |
| S25 | 482 | none | 12, 33, 58 | 76, 111 | N1f E1 E201 E210 (4) | 60 s / 60 s | YES | - | yes |
| S25.coverage | 483 | none | 12, 33, 58 | 76, 89, 111 | none (0) | 60 s / 60 s | NO | - | yes |
| S26 | 484 | none | 12, 33, 59 | 76, 111 | N1f E1 E201 E210 (4) | 60 s / 60 s | YES | - | yes |
| S26.coverage | 485 | none | 12, 33, 59 | 76, 89, 111 | none (0) | 60 s / 60 s | NO | - | yes |
| S27 | 486 | none | 12, 33, 60 | 76, 111 | N1f E1 E201 E210 (4) | 60 s / 60 s | YES | - | yes |
| S27.coverage | 487 | none | 12, 33, 60 | 76, 89, 111 | none (0) | 60 s / 60 s | NO | - | yes |
| S28 | 488 | none | 12, 29, 58 | 76, 111 | N1f E1 E201 (3) | 60 s / 60 s | YES | - | yes |
| S28.coverage | 489 | none | 12, 29, 58 | 76, 89, 111 | none (0) | 60 s / 60 s | NO | - | yes |
| S29 | 490 | none | 12, 31, 59 | 76, 111 | N1f E1 E201 (3) | 60 s / 60 s | YES | - | yes |
| S29.coverage | 491 | none | 12, 31, 59 | 76, 89, 111 | none (0) | 60 s / 60 s | NO | - | yes |
| S30 | 492 | none | 12, 33, 60 | 76, 111 | N1f E1 E201 (3) | 60 s / 60 s | YES | - | yes |
| S30.coverage | 493 | none | 12, 33, 60 | 76, 89, 111 | none (0) | 60 s / 60 s | NO | - | yes |

Notes, each with its source:
- 39 of the 39 register names are built on 21 Jul.
- Fifths NO (register column fifths): 9 names: S22.coverage, S23.coverage, S24.coverage, S25.coverage, S26.coverage, S27.coverage, S28.coverage, S29.coverage, S30.coverage.
- The register rows were written for prod_C9_v1.py; the edition in force is prod_C9_v2.py (V23).
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 66 to 94)

- Part 2's headings: **Inputs** line 68; **Outputs** line 76.
- Producers it needs in a day build (V23 column needs, read from their built parts): C13,C13@-1.
- Producer code its edition names (grep of code/prod_C9_v2.py): prod_C10_v2 (the edition in force); prod_C13_v1 (NOT the edition in force: prod_C13_v2.py); prod_C13_v2 (the edition in force); prod_C9_v1 (NOT the edition in force: prod_C9_v2.py).
- Its driver ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/prod_C9_v2.py (sha16 on disk e4ae3036f86cea47) names: prod_C10_v2 (the edition in force); prod_C13_v1 (NOT the edition in force: prod_C13_v2.py); prod_C13_v2 (the edition in force); prod_C9_v1 (NOT the edition in force: prod_C9_v2.py); prod_C9_v2 (the edition in force).
- Code of code/ it imports: prod_C9_v1.py 5b29eefa9b6b374b, prove_C9_v1.py 467fd348776f1219.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/C9.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 7030 | - |
| driver | prod_C9_v2.py | e4ae3036f86cea47 |
| driver | day_build_v30.py | 8ffa5df3558da5a6 |
| edition | prod_C9_v2.py | e4ae3036f86cea47 |
| settings | SETTINGS_C9_V1.tsv | b6aabe0d8ce8cfc1 |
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
| links | links_C9_7030_r2 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 66 to 94)

- Part 2's output lines: **Outputs** line 76.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): C9.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/C9.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/C9.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/C9.manifest.tsv of each day folder: 1,537,920 rows, 39 names, 51 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721; 1,477,440 rows, 39 names, 49 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming C9: 157, 244, 545, 546, 547, 712.

## 5. How it is computed (card part 3, lines 95 to 121)

- Part 3's headings: **Source.** line 97; **Processing.** line 99; **OPEN choices** line 118.
- In the code: 13 lines marked '# M:' (13 different names) in code/prod_C9_v2.py (grep).
- Lines of the card holding the word OPEN: 101, 105, 118.

## 6. Edge cases (card part 4, lines 122 to 171; registers/EDGES_C9_V1.tsv fdef4b85b7c4fb14)

- 36 cases in EDGES_C9_V1.tsv: 14 shared input cases (N ids) and 22 own cases (E ids).
- Part 4's headings: **C9's own cases:** line 145.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 172 to 193)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 176 | "each case planted as real files (code/plant_Q1_v1.py, a new folder per run on the SSD), read through prod_C13_v1.py (D and D-1) and then prod_C9_v1.py: day() for a case read at m, at() for a case read" |
| T2 Two readings | 177 | "each case through the independent reading code/oracle_C9_v1.py (C13's reading oracle_C13_v2.py, then C9's rules; edges_check_v14.py --card, before building) / it equals the hand answer" |
| T3 Real day | 178 | "17 Sep 2026: every setting at every minute end, the coin settings of the 48 coins and the market / every value equals the independent reading on the day's rows (oracle_C9_v1.py on C13's trades reading" |
| T4 Stamps and empties | 179 | "every value of T3's day() / the 8 stamps filled; empty never 0; known_at never after as_of; the stamper refuses a value beside a reason and a known_at after as_of" |
| T5 Same bytes | 180 | "day() of 17 Sep run twice / the same hash" |
| T6 Levels | 181 | "from T3 / the scale written into part 1 (a later edition)" |
| T3 rows text (every line after the banne | 187 | "20 Jul: edition 2 0002c4bbfb3b05e0, the built part 0002c4bbfb3b05e0: SAME (4 coins of 20 Jul's roster not in 19 Jul's part computed by rule 17d). 17 Sep: 0e59bb9b3d692178 SAME (no 16 Sep part: the 48 " |
| T4 stamps | 188 | "20 Jul: 1,537,920 rows stamped, 0 faults; 17 Sep: 1,477,440 rows, 0 faults; the stamper refused 2 of 2 planted faults: PASS" |
| T5 same bytes | 189 | "day() twice: 20 Jul adb916409a8ff753 twice, 17 Sep c24e9c9609d59f28 twice: SAME. Rows digest (the manifest left out): 20 Jul e9ea694998c0c6ad, 17 Sep 72442363fd6bac49; set beside edition 1's rows dige" |
| Breaks of rule 17 (20 Jul) | 190 | "value read as float: CAUGHT (a crash, AttributeError: not counted case by case); stale inverted: CAUGHT; D-1 window one minute end short: CAUGHT" |
| T1 and T2 | 192 | "edition 1's day() is imported unchanged: its T1 cases run the same code; T1 again through edition 2 and T2 (edges_check_v14 --card on this card) by runner job, results in hb/DB2.txt" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 177 |
| code/oracle_C13_v2.py | 27bea52fad3c003b | 177 |
| code/oracle_C9_v1.py | c47c628de28123ce | 177, 178 |
| code/plant_Q1_v1.py | 516e6af50d095646 | 176 |
| code/prod_C13_v1.py | 87efdabe7b3d443a | 176 |
| code/prod_C9_v1.py | 5b29eefa9b6b374b | 176 |
| work_DB2/opt/c13cons_ | a name pattern in the card (the text goes on with '<'), not one file | 183 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 6857 | orch1_20260817/runner/Q_JUDGE/logs/6857_judge_DB2_opt_C13cons_v2_20260720.status; orch1_20260817/runner/Q_JUDGE/logs/6857_judge_DB2_opt_C13cons_v2_20260720.log | 183 |
| 6858 | orch1_20260817/runner/Q_BUILD/logs/6858_judge_DB2_opt_C13cons_v2_20260917.status; orch1_20260817/runner/Q_BUILD/logs/6858_judge_DB2_opt_C13cons_v2_20260917.log | 183 |
| 6859 | orch1_20260817/runner/Q_BUILD/logs/6859_judge_DB2_opt_old_C13cons_20260720.status; orch1_20260817/runner/Q_BUILD/logs/6859_judge_DB2_opt_old_C13cons_20260720.log | 189 |
| 6860 | orch1_20260817/runner/Q_BUILD/logs/6860_judge_DB2_opt_old_C13cons_20260917.log; orch1_20260817/runner/Q_BUILD/logs/6860_judge_DB2_opt_old_C13cons_20260917.status | 189 |

Heartbeat lines named: hb/DB2.txt.

## 8. Interfaces: who reads C9, and how

| reader | what it reads | how | source |
|---|---|---|---|
| FIFTHS (prod_FIFTHS_v6.py) | C9's built part | handed in by the day build | V23 row FIFTHS, column needs: C9 |
| HEALTH (prod_HEALTH_v5.py) | C9's built part | handed in by the day build | V23 row HEALTH, column needs: C9 |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming C9: 86.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading C9's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). C9's driver: code/prod_C9_v2.py e4ae3036f86cea47, arguments 'part_D=@C13:0 part_Dm1=@C13:-1 packs={PK} workers=8 digest=prove_C9_v1', packs style parts, MEM 2,000 MB (V23 row C9).
- The editions of C9 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_C9_v1.py | 5b29eefa9b6b374b | 2026-10-05T01:06:32Z | older |
| code/prod_C9_v2.py | e4ae3036f86cea47 | 2026-10-05T20:06:13Z | in force (V23) |

- The days, from each day folder's parts/C9.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | C9.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_C9_v2.py | 1,537,920 | 51 | 9c16a0a56e650220 | ba2ee18fc2a2ed52 | NO_T5 | 2026-10-05T23:59:47Z | yes |
| 20260707 | 20260707_r3 | prod_C9_v2.py | 1,537,920 | 51 | 1e9ab761504b9a97 | 2fad5eaa03e9e44c | NO_T5 | 2026-10-05T23:57:24Z | yes |
| 20260708 | 20260708_r3 | prod_C9_v2.py | 1,537,920 | 51 | b33d2ee47e68f6c3 | 65bdee588ec81790 | NO_T5 | 2026-10-05T23:58:45Z | yes |
| 20260709 | 20260709_r3 | prod_C9_v2.py | 1,537,920 | 51 | 4d3e522df8b26718 | bbbffd0c0f74b719 | NO_T5 | 2026-10-05T23:59:20Z | yes |
| 20260710 | 20260710_r3 | prod_C9_v2.py | 1,537,920 | 51 | dd5a77568210a757 | caebc17f6ba36c0a | NO_T5 | 2026-10-06T00:00:07Z | yes |
| 20260711 | 20260711_r3 | prod_C9_v2.py | 1,537,920 | 51 | 5853bb7ccf9146b2 | c69745106fbe44b2 | NO_T5 | 2026-10-06T00:00:17Z | yes |
| 20260712 | 20260712_r3 | prod_C9_v2.py | 1,537,920 | 51 | c151f17b1f4c7ba5 | 9194ddbc09f23b1b | NO_T5 | 2026-10-06T00:00:35Z | yes |
| 20260713 | 20260713_r3 | prod_C9_v2.py | 1,537,920 | 51 | 105c84a579fe54ef | c264772ef37ad0c7 | NO_T5 | 2026-10-06T00:01:02Z | yes |
| 20260714 | 20260714_r3 | prod_C9_v2.py | 1,537,920 | 51 | a70226156fc8e2ef | dad72696147931a1 | NO_T5 | 2026-10-06T00:01:28Z | yes |
| 20260715 | 20260715_r3 | prod_C9_v2.py | 1,537,920 | 51 | f425abe81e2dc9f4 | 41b1dce8d4d9d41c | NO_T5 | 2026-10-06T00:01:52Z | yes |
| 20260716 | 20260716_r3 | prod_C9_v2.py | 1,537,920 | 51 | 1e47efb446155f0b | e2a6d8aab58428d3 | NO_T5 | 2026-10-06T00:02:17Z | yes |
| 20260717 | 20260717_r3 | prod_C9_v2.py | 1,537,920 | 51 | 040806fee7513453 | bd0abc830ca87d03 | NO_T5 | 2026-10-06T00:02:47Z | yes |
| 20260718 | 20260718_r3 | prod_C9_v2.py | 1,537,920 | 51 | 7ca3c35feb48eed5 | 897f233679732aae | NO_T5 | 2026-10-06T00:03:10Z | yes |
| 20260719 | 20260719_r3 | prod_C9_v2.py | 1,537,920 | 51 | 44a412f397c933b2 | 284b677211a114fe | NO_T5 | 2026-10-06T00:03:22Z | yes |
| 20260720 | 20260720_r3 | prod_C9_v2.py | 1,537,920 | 51 | 0bcf992ad82f9b7e | 7b7a38af80115fe0 | NO_T5 | 2026-10-06T00:20:53Z | yes |
| 20260721 | 20260721_r5 | prod_C9_v2.py | 1,537,920 | 51 | a69948746ec21e93 | 8814fe5345024e9d | NO_T5 | 2026-10-06T00:37:08Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_C9_v1.py | 1,477,440 | 49 | a05d011da0dace7f | 530acdbb7f6ba2a8 | EQUAL | 2026-10-05T06:05:13Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. C9's baseline rows (what the push check will read)

The rows C9 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| C9 architecture V1 | registers/ARCH_C9_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | C9's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing C9 | the registers it names | - | - |
| C9 card V2 | registers/CARD_C9_V2.md | 2b8533fdb7e91793 | 2026-10-05T20:11:39Z | T2 (edges_check_v14 --card) | card part 5 | C9's definition, five parts | before reading or changing C9 | - | - | - |
| C9 settings V1 | registers/SETTINGS_C9_V1.tsv | b6aabe0d8ce8cfc1 | 2026-10-05T00:53:11Z | T1, T2 | card part 5 | the settings as data | read by code/prod_C9_v2.py | - | - | - |
| C9 edges V1 | registers/EDGES_C9_V1.tsv | fdef4b85b7c4fb14 | 2026-10-05T00:54:50Z | T2 | card part 5 | the 36 edge cases as data | T1 and T2 | - | - | - |
| C9 oracle_C9_v1.py | code/oracle_C9_v1.py | c47c628de28123ce | 2026-10-05T00:58:09Z | named in card part 5 | card part 5, lines 177, 178 | oracle_C9_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3, THE INDEPENDENT READING OF C9 range_register, written  | the tests of card part 5 | - | - | - |
| C9 oracle_C9_v2.py | code/oracle_C9_v2.py | 18f56b30a0e31d6b | 2026-10-05T00:59:16Z | - | - | oracle_C9_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 with the planted trade rows kept for one | not named by the card in force or V23 | - | - | - |
| C9 prod_C9_v1.py | code/prod_C9_v1.py | 5b29eefa9b6b374b | 2026-10-05T01:06:32Z | - | - | prod_C9_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C9 range_register, written from  | history; never for a new build | - | - | - |
| C9 prod_C9_v2.py | code/prod_C9_v2.py | e4ae3036f86cea47 | 2026-10-05T20:06:13Z | T1 to T5 (card part 5) | card part 5, lines 172 on | prod_C9_v2.py (DB2 for the JUDGE, board 4g, 5 Oct 2026). PAPER F258. C9, EDITION 2: edition 1 (prod_C9_v1.py 5b29eefa9b6 | the edition in force (L0B_EDITIONS_V23) | - | - | prod_C9_v1, prove_C9_v1 |
| C9 prove_C9_v1.py | code/prove_C9_v1.py | 467fd348776f1219 | 2026-10-05T01:08:47Z | - | - | prove_C9_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test) of C9 range_register: a copy of prove_C8_v1.py (d | not named by the card in force or V23 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/prod_C9_v2.py e4ae3036f86cea47.
The shared pieces it runs on get their rows in the unit's SHARED table: code/prove_C9_v1.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of C9 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 142 (2026-10-07T14:00:18Z, INSTALL): prod_C9_v5.py d8a46ee26caf5f20; driver ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/prod_C9_v5.py d8a46ee26caf5f20; card CARD_C9_V4.md 0475da4281e68c35; status IN.

### 11a. Every installed row of C9, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 18 | 2026-10-07T00:39:53Z | SEED | prod_C9_v4.py | 13094e38e366fa72 | prod_C9_v4.py | 13094e38e366fa72 | CARD_C9_V3.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | LYD gL: import-only edition of prod_C9_v2.py (FOR LYD 21:42:06Z): rows digest equal to the in-force edition and to the finals' t5_hash on 20 and 21 Jul (jobs 8667,8651); V13: cut of prod_C9_v1.py (CARD_C9_V2.md 2b8533fdb7e91793: C13 read from its built parts, rows byte for byte the same: jobs 6842,  ... |
| 142 | 2026-10-07T14:00:18Z | INSTALL | prod_C9_v5.py | d8a46ee26caf5f20 | prod_C9_v5.py | d8a46ee26caf5f20 | CARD_C9_V4.md | IN | INSTALL PASS C9 prod_C9_v5.py d8a46ee26caf5f20 jobs 9102; card CARD_C9_V4.md 0475da4281e68c35 | EDITIONS edition (CLK, 7 Oct 2026): prod_C9_v5 = v4 reading the parts of every installed edition of C13 (CARD CARD_C9_V4.md); T5 job 9102 on C13 v3's parts: 20 Jul a26d2571602e4ea3, the final byte for byte; the edition before: LYD gL: import-only edition of prod_C9_v2.py (FOR LYD 21:42:06Z): rows di ... |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_C9_v1.py | 5b29eefa9b6b374b | never | prod_C9_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C9 range_register, written from its card |
| prod_C9_v2.py | e4ae3036f86cea47 | never | prod_C9_v2.py (DB2 for the JUDGE, board 4g, 5 Oct 2026). PAPER F258. C9, EDITION 2: edition 1 (prod_C9_v1.py 5b29eefa9b6b374b: its |
| prod_C9_v3.py | 2adf496d20e1b288 | never | prod_C9_v3.py (LYD for the JUDGE, 6 Oct 2026, board gL, FOR LYD 21:42:06Z: IMPORT-ONLY EDITION 3 = prod_C9_v1.py 5b29eefa9b6b374b with ONLY its producer import through code/edition_loader_v1.py, C13 = EL.load('C13'); no rule, line or name changed). Edition 1: prod_C9_v1.py (the JUDGE lane, 5 Oct 202 ... |
| prod_C9_v4.py | 13094e38e366fa72 | 18 | prod_C9_v4.py (LYD for the JUDGE, 6 Oct 2026, board gL: IMPORT-ONLY EDITION 4 = prod_C9_v2.py e4ae3036f86cea47 (in force) with ONLY its imports changed: prod_C9_v3 (= edition 1 with C13 through code/edition_loader_v1.py) for prod_C9_v1, prove_C9_v2 for prove_C9_v1; nothing else). Edition 2: prod_C9_ ... |
| prod_C9_v5.py | d8a46ee26caf5f20 | 142 | prod_C9_v5.py EDITION 5 (CLK for the JUDGE, 7 Oct 2026 14:0xZ, PAPER F258; FOR CLK 13:48:05Z: C13 v3 installed, row 94, its parts refused by the |

A new edition of C9 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
