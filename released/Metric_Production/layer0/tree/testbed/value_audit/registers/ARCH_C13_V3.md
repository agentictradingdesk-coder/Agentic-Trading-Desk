# C13 minute_price: the architecture document (edition 3)

Edition 3 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_C13_V2.md 3234da6ac5cf4416 with ONLY section 11 added (every edition of C13, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.

**Edition 2 of this document (CLK for the JUDGE, 7 Oct 2026; board spC, FOR CLK 11:41:44Z and 12:31:06Z SPEED; the owner, 6 Oct 2026: the architecture document is updated whenever a producer is modified).** It names in section 0 the speed edition code/prod_C13_v3.py 50cb8805e367d376 (edition 1 of this document, registers/ARCH_C13_V1.md ed72c791d6661180, named prod_C13_v2.py 391178e37f7f9c76), its new module code/pool_budget_v2.py 387efcfaa653891e, the card edition 4 and the driver v3. The method is unchanged except where the producer holds data: Coin.book_at reads one day's pack at a time through Coin._one (the stands and the four values at the rows standing kept, the pack let go, the unread columns dropped at read); Coin.stand finds the last row standing by the least key from each row to the end (np.minimum.accumulate on the reversed keys, negated, one searchsorted) instead of an argsort and a running maximum; coin_job lets the trade arrays go after the trade rows; _run takes budget_mb and runs the coins through pool_budget_v2.run. Sections 1 to 10 below are edition 1's text unchanged (their card line numbers point to card edition 3; edition 4 adds lines at its start and end only: a line n of edition 3 is line n + 2 of edition 4).

## 0. In force from the speed install (CLK's row file work_CLK/speed/install/ROW_C13_V4.tsv; the edition before: prod_C13_v2.py 391178e37f7f9c76, row 22)

| piece | file | sha16 |
|---|---|---|
| card (edition 4, 223 lines) | registers/CARD_C13_V4.md | 69ff088d2b6c0376 |
| settings | registers/SETTINGS_C13_V1.tsv | f18a5e8dcea8a598 |
| edge cases (54) | registers/EDGES_C13_V1.tsv | 9f4dca30ddcdc130 |
| producer | code/prod_C13_v3.py | 50cb8805e367d376 |
| its coin scheduler | code/pool_budget_v2.py | 387efcfaa653891e |
| the list of its names (6) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 589 to 594 | f0d591017d6df718 |
| day driver | work_CLK/drivers/drive_l0b_C13_v3_day.py | f1abd958a34c7fb1 |

Kind basic, needs -, MEM 4500 MB, cores 2 (the row: kind, needs, mem_mb, cores; measured by T5 job 8999: peak 4,033 MB on 20 Jul plus 10 percent; cpu 50.4 s over day() 38.0 s). Its pass: the card's line 'INSTALL PASS C13 prod_C13_v3.py 50cb8805e367d376 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 8958,8999,9008'.

## 1. What it is (card part 1, lines 5 to 50)

| question | card lines |
|---|---|
| What it is | 7 to 8 |
| What it is used for | 9 to 10 |
| How to read it | 11 to 17 |
| Who reads it today, and by what rule | 18 to 26 |
| The five decisions | 27 to 36 |
| The settings | 37 to 48 |
| The scale and the limits | 49 to 50 |

## 2. The metrics: 6 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 85 to 121). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_C13_V1.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/C13.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 589 | 41 | 9, 23, 47 | 66, 73, 75, 96, 98, 105 | E1 E2 E3 E4 E7 E8 E9 E12 E15 E16 E17 E21 E22 E23 E24 E25 E26 E26a E28 E30 E32 E36 E37 E38 E40 E48 E50 E51 E61 E62 E63 E64 E65 E66 E67 E68 E69 E75 E85 E86 (40) | 60 s / 60 s | NO | m1_px, m5_px | yes |
| S02 | 590 | 42 | 9, 23 | 66, 73, 75, 97, 98, 105 | E1 E2 E3 E4 E7 E12 E21 E26 E28 E30 E32 E61 E64 E65 E85 (15) | 60 s / 60 s | NO | m1_hi | yes |
| S03 | 591 | 43 | 9, 23 | 66, 73, 75, 97, 98, 105 | E1 E4 E7 E12 E21 E26 E28 E30 E32 E61 E63 E65 (12) | 60 s / 60 s | NO | m1_lo | yes |
| S04 | 592 | 44 | 9, 23 | 66, 73, 75, 98, 105 | E1 E4 E22 E26 E28 E30 E32 E61 (8) | 60 s / 60 s | NO | m1_no_trade | yes |
| S05 | 593 | 45 | 9, 23, 47 | 66, 73, 75, 79, 106, 108, 110, 111, 113, 119 | E1 E4 E26 E28 E30 E50 E70 E71 E72 E73 E74 E75 E76 E77 E78 E79 E80 E81 E82 E83 E84 E85 (22) | 60 s / 60 s | NO | CUBE.mid, CUBE.tick_mid | yes |
| S05.quotes_off | 594 | 45 | 9, 23, 47 | 66, 73, 75, 79, 106, 108, 110, 111, 113, 119 | E83 E84 (2) | 60 s / 60 s | NO | - | yes |

Notes, each with its source:
- 6 of the 6 register names are built on 21 Jul.
- Fifths NO (register column fifths): 6 names: S01, S02, S03, S04, S05, S05.quotes_off.
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): section 7 "Built today on a JUDGE reading where the record has no words (values exist; the owner confirms or changes)": #69 "C13 CUBE.tick_mid" kept (card line 3, 45, 47, 119, setting S05).

## 3. Inputs (card part 2, lines 51 to 84)

- Part 2's headings: **Inputs** line 53; **Outputs** line 66.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_C13_v2.py): prod_C13_v1 (NOT the edition in force: prod_C13_v2.py); prod_stamper_v2.
- Its driver work_DB2/drivers_v1/drive_l0b_C13_v2_day.py (sha16 on disk 109a89a0ef430a51) names: prod_C13_v1 (NOT the edition in force: prod_C13_v2.py); prod_C13_v2 (the edition in force).
- Code of code/ it imports: paths_v1.py e76599a8904cc60c, prod_reader_book_ticker_v2.py 188dc357dba91bd1, prod_reader_liquidations_v7.py 7b8d28b2543fe3cf, prod_reader_quotes_v2.py ffaced29df3c7b2c, prod_reader_trades_v1.py 926b7ff5dfa16411, prod_stamper_v2.py 3dbca3dc161f813a.
- Settings files its code names: SETTINGS_C13_V1.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/C13.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 7030 | - |
| driver | drive_l0b_C13_v2_day.py | 109a89a0ef430a51 |
| driver | day_build_v30.py | 8ffa5df3558da5a6 |
| edition | prod_C13_v2.py | 391178e37f7f9c76 |
| settings | SETTINGS_C13_V1.tsv | f18a5e8dcea8a598 |
| marker | trades_v1_20260720 | 6756a55419bd73cc |
| marker | trades_v1_20260721 | 582e6d2232dab31f |
| marker | liquidations_v7_20260719 | d75ae6edcbc1089e |
| marker | liquidations_v7_20260720 | 6c10695656086fd1 |
| marker | liquidations_v7_20260721 | f26674416f6489b1 |
| marker | book_ticker_v2_20260720 | a528b4c18de6212e |
| marker | book_ticker_v2_20260721 | 09b2a6c4ca82d979 |
| marker | quotes_v2_20260720 | 47c15cbddcedc911 |
| marker | quotes_v2_20260721 | 81d7b59c8c5944d3 |
| links | links_C13_7030_r2 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 51 to 84)

- Part 2's output lines: **Outputs** line 66.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): C13.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/C13.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/C13.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/C13.manifest.tsv of each day folder: 432,000 rows, 6 names, 50 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721; 414,720 rows, 6 names, 48 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming C13: 161, 248, 455, 554, 555.

## 5. How it is computed (card part 3, lines 85 to 121)

- Part 3's headings: **Source.** line 87; **Processing.** line 93; **OPEN choices** line 117.
- In the code: 41 lines marked '# M:' (41 different names) in code/prod_C13_v2.py (grep).
- Lines of the card holding the word OPEN: 98, 106, 117.

## 6. Edge cases (card part 4, lines 122 to 189; registers/EDGES_C13_V1.tsv 9f4dca30ddcdc130)

- 54 cases in EDGES_C13_V1.tsv: 0 shared input cases (N ids) and 54 own cases (E ids).
- Part 4's headings: **Shared: the trades stream cases of A1's card, by id, with C13's answers** line 126; **C13's own cases:** line 159.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 190 to 211)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 194 | "each case planted as real files (code/plant_Q1_v1.py, a new folder per run on the SSD), run through prod_C13_v2.py (edition 1: prod_C13_v1.py): day() for a case read at m, at() for a case read at a fi" |
| T2 Two readings | 195 | "each case through the independent reading code/oracle_C13_v4.py (edition 1: oracle_C13_v1.py to v3; edges_check_v14.py --card, before building) / it equals the hand answer" |
| T3 Real day | 196 | "17 Sep 2026, 3 coins (BTC, ETH and the roster's last coin), every setting and S05.quotes_off at every minute end / every value equals the independent reading run on the day's rows (oracle_C13_v4.py, t" |
| T4 Stamps and empties | 197 | "every value of T3 / the 8 stamps filled; empty never 0; known_at never after as_of; the stamper refuses a value beside a reason and a known_at after as_of" |
| T5 Same bytes | 198 | "day() of 17 Sep run twice / the same hash" |
| T6 Levels | 199 | "from T3 / the scale written into part 1 (a later edition)" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 195, 204 |
| code/oracle_C13_v1.py | 3882e5a731469d5f | 195 |
| code/oracle_C13_v2.py | 27bea52fad3c003b | 196 |
| code/oracle_C13_v4.py | 3c094c8f9c50ff4a | 195, 196, 203 |
| code/plant_Q1_v1.py | 516e6af50d095646 | 194 |
| code/prod_C13_v1.py | 87efdabe7b3d443a | 194 |
| code/prod_C13_v2.py | 391178e37f7f9c76 | 194, 203 |
| code/prove_C13_v3.py | 9453d0fd962be7a8 | 203 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 5008 | orch1_20260817/runner/Q_JUDGE/logs/5008_judge_C13_t1_breaks_t3.log; orch1_20260817/runner/Q_JUDGE/logs/5008_judge_C13_t1_breaks_t3.status | 201 |
| 5054 | orch1_20260817/runner/Q_JUDGE/logs/5054_judge_Q1_edges_recheck.status; orch1_20260817/runner/Q_JUDGE/logs/5054_judge_Q1_edges_recheck.log | 201 |
| 5092 | orch1_20260817/runner/Q_HEAVY/logs/5092_judge_l0b_C13.log; orch1_20260817/runner/Q_HEAVY/logs/5092_judge_l0b_C13.status | 201 |
| 5984 | orch1_20260817/runner/Q_V1/logs/5984_judge_P1A_C13v2_tests.log; orch1_20260817/runner/Q_V1/logs/5984_judge_P1A_C13v2_tests.status | 203 |
| 6005 | orch1_20260817/runner/Q_FAST/logs/6005_judge_l0b_C13.status; orch1_20260817/runner/Q_FAST/logs/6005_judge_l0b_C13.log | 210 |
| 6006 | orch1_20260817/runner/Q_HEAVY/logs/6006_judge_l0b_C13_20260720.log; orch1_20260817/runner/Q_HEAVY/logs/6006_judge_l0b_C13_20260720.status | 210 |

## 8. Interfaces: who reads C13, and how

| reader | what it reads | how | source |
|---|---|---|---|
| COIN_C10 (prod_COIN_C10_v3.py) | the code of prod_C13_v1 (an import) | drive_fid_COIN_C10_v2.py imports prod_C13_v1: NOT the edition in force (prod_C13_v2.py); which of its functions it calls is not checked here |  grep of drive_fid_COIN_C10_v2.py |
| COIN_C2 (prod_COIN_C2_v2.py) | the code of prod_C13_v1 (an import) | prod_COIN_C2_v2.py imports prod_C13_v1: NOT the edition in force (prod_C13_v2.py); which of its functions it calls is not checked here |  grep of prod_COIN_C2_v2.py |
| PREP_TC4 (prod_TRUTH_COPIES_v2.py) | the code of prod_C13_v1 (an import) | prod_TRUTH_COPIES_v2.py imports prod_C13_v1: NOT the edition in force (prod_C13_v2.py); which of its functions it calls is not checked here |  grep of prod_TRUTH_COPIES_v2.py |
| PREP_TCC1B (prod_COIN_C1B_v1.py) | the code of prod_C13_v1 (an import) | rows_TCin_v1.py imports prod_C13_v1: NOT the edition in force (prod_C13_v2.py); which of its functions it calls is not checked here |  grep of rows_TCin_v1.py |
| PREP_TCC1C3 (prod_COIN_C3_v1.py) | the code of prod_C13_v1 (an import) | prod_COIN_C3_v1.py imports prod_C13_v1: NOT the edition in force (prod_C13_v2.py); which of its functions it calls is not checked here |  grep of prod_COIN_C3_v1.py |
| PREP_TCC1C3 (prod_COIN_C3_v1.py) | the code of prod_C13_v1 (an import) | rows_TCin_v1.py imports prod_C13_v1: NOT the edition in force (prod_C13_v2.py); which of its functions it calls is not checked here |  grep of rows_TCin_v1.py |
| C8 (prod_C8_v2.py) | C13's built part (D-1 too) | handed in by the day build | V23 row C8, column needs: C13,C13@-1 |
| C9 (prod_C9_v2.py) | C13's built part (D-1 too) | handed in by the day build | V23 row C9, column needs: C13,C13@-1 |
| C10 (prod_C10_v2.py) | C13's built part (D-1 too) | handed in by the day build | V23 row C10, column needs: C13,C13@-1 |
| C11 (prod_C11_v2.py) | C13's built part (D-1 too) | handed in by the day build | V23 row C11, column needs: C13,C13@-1 |
| COIN_C1 (prod_COIN_C1_v2.py) | C13's built part (D-1 too) | handed in by the day build | V23 row COIN_C1, column needs: C13,C13@-1 |
| COIN_C3 (prod_COIN_C3_v2.py) | C13's built part (D-1 too) | handed in by the day build | V23 row COIN_C3, column needs: C13,C13@-1 |
| WORDS (prod_WORDS_v7.py) | C13's built part | handed in by the day build | V23 row WORDS, column needs: C13 |
| HEALTH (prod_HEALTH_v5.py) | C13's built part | handed in by the day build | V23 row HEALTH, column needs: C13 |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- Name only, no import line (a docstring, a comment or a string; nothing read through it): the edition or driver of C10, C11, C8, C9, COIN_C1, COIN_C3 names prod_C13_v1, prod_C13_v2.
- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming C13: 86.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading C13's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). C13's driver: work_DB2/drivers_v1/drive_l0b_C13_v2_day.py 109a89a0ef430a51, arguments '{D}', packs style job_links, MEM 24,400 MB (V23 row C13).
- The editions of C13 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_C13_v1.py | 87efdabe7b3d443a | 2026-10-04T23:40:41Z | older |
| code/prod_C13_v2.py | 391178e37f7f9c76 | 2026-10-05T09:23:28Z | in force (V23) |

- The days, from each day folder's parts/C13.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | C13.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_C13_v2.py | 432,000 | 50 | 8b0efb1b707a2d31 | 7568fddfeae628ac | NO_T5 | 2026-10-05T23:55:17Z | yes |
| 20260707 | 20260707_r3 | prod_C13_v2.py | 432,000 | 50 | 0de0ae2c6ab0bb47 | 67d58d2e86de3a5d | NO_T5 | 2026-10-05T23:56:44Z | yes |
| 20260708 | 20260708_r3 | prod_C13_v2.py | 432,000 | 50 | 2c61f66607329b35 | 302ed3f8b7035e91 | NO_T5 | 2026-10-05T23:58:15Z | yes |
| 20260709 | 20260709_r3 | prod_C13_v2.py | 432,000 | 50 | 8e864f0e6b8c1e14 | 05806775124a3b41 | NO_T5 | 2026-10-05T23:59:02Z | yes |
| 20260710 | 20260710_r3 | prod_C13_v2.py | 432,000 | 50 | b829e5b7013331b9 | 410961e8c0249e0e | NO_T5 | 2026-10-05T23:59:41Z | yes |
| 20260711 | 20260711_r3 | prod_C13_v2.py | 432,000 | 50 | 5022767e48896e55 | c956b8841e967837 | NO_T5 | 2026-10-05T23:59:58Z | yes |
| 20260712 | 20260712_r3 | prod_C13_v2.py | 432,000 | 50 | 4c1089ec37ecf0a0 | 52ed5597f5a90f2b | NO_T5 | 2026-10-06T00:00:16Z | yes |
| 20260713 | 20260713_r3 | prod_C13_v2.py | 432,000 | 50 | 545b334ea0ea7efd | 8b7cdaebeacbf5b6 | NO_T5 | 2026-10-06T00:00:47Z | yes |
| 20260714 | 20260714_r3 | prod_C13_v2.py | 432,000 | 50 | 3fdd89e311e19dde | 80662a2f7cfb2252 | NO_T5 | 2026-10-06T00:01:13Z | yes |
| 20260715 | 20260715_r3 | prod_C13_v2.py | 432,000 | 50 | 4ac01e577755f5ac | b774e17162081077 | NO_T5 | 2026-10-06T00:01:36Z | yes |
| 20260716 | 20260716_r3 | prod_C13_v2.py | 432,000 | 50 | af3574743d512f4b | 6d1d1a1056bd2504 | NO_T5 | 2026-10-06T00:02:01Z | yes |
| 20260717 | 20260717_r3 | prod_C13_v2.py | 432,000 | 50 | bc088e8b34ce6a81 | a7c63e4e4488528e | NO_T5 | 2026-10-06T00:02:31Z | yes |
| 20260718 | 20260718_r3 | prod_C13_v2.py | 432,000 | 50 | d0b8f1adec3fb570 | 6f5c00f1042a46c9 | NO_T5 | 2026-10-06T00:02:49Z | yes |
| 20260719 | 20260719_r3 | prod_C13_v2.py | 432,000 | 50 | b756ceb8c844dc9b | a5b53c173c3ea926 | NO_T5 | 2026-10-06T00:03:03Z | yes |
| 20260720 | 20260720_r3 | prod_C13_v2.py | 432,000 | 50 | 24f0e32f63aee96f | 57bbc8aaf513a6b8 | NO_T5 | 2026-10-06T00:20:43Z | yes |
| 20260721 | 20260721_r5 | prod_C13_v2.py | 432,000 | 50 | 90ea7e0d17a2a51f | b091d9c453b1c9d9 | NO_T5 | 2026-10-06T00:36:55Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_C13_v2.py | 414,720 | 48 | a1fecbd6fd5b2f78 | 142625ef4079a3fe | EQUAL | 2026-10-05T09:39:27Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. C13's baseline rows (what the push check will read)

The rows C13 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| C13 architecture V1 | registers/ARCH_C13_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | C13's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing C13 | the registers it names | - | - |
| C13 card V3 | registers/CARD_C13_V3.md | 31397049ec05cd5a | 2026-10-05T10:10:02Z | T2 (edges_check_v14 --card) | card part 5 | C13's definition, five parts | before reading or changing C13 | - | - | - |
| C13 settings V1 | registers/SETTINGS_C13_V1.tsv | f18a5e8dcea8a598 | 2026-10-04T22:52:02Z | T1, T2 | card part 5 | the settings as data | read by code/prod_C13_v2.py | - | - | - |
| C13 edges V1 | registers/EDGES_C13_V1.tsv | 9f4dca30ddcdc130 | 2026-10-04T22:57:52Z | T2 | card part 5 | the 54 edge cases as data | T1 and T2 | - | - | - |
| C13 oracle_C13_v1.py | code/oracle_C13_v1.py | 3882e5a731469d5f | 2026-10-04T23:25:58Z | named in card part 5 | card part 5, lines 195 | oracle_C13_v1.py (the JUDGE lane, 4 to 5 Oct 2026). PAPER F258. STEP 3, THE INDEPENDENT READING OF C13 minute_price, wri | the tests of card part 5 | - | - | - |
| C13 oracle_C13_v2.py | code/oracle_C13_v2.py | 27bea52fad3c003b | 2026-10-04T23:28:09Z | named in card part 5 | card part 5, lines 196 | oracle_C13_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (3882e5a731469d5f) with every reading k | the tests of card part 5 | - | - | - |
| C13 oracle_C13_v3.py | code/oracle_C13_v3.py | b1c756e0024bc2a1 | 2026-10-05T01:19:19Z | - | - | oracle_C13_v3.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = edition 2 (27bea52fad3c003b) with two plant items | not named by the card in force or V23 | - | - | - |
| C13 oracle_C13_v4.py | code/oracle_C13_v4.py | 3c094c8f9c50ff4a | 2026-10-05T09:23:28Z | named in card part 5 | card part 5, lines 195, 196, 203 | oracle_C13_v4.py (P1A for the JUDGE, 5 Oct 2026). PAPER F258. EDITION 4 = edition 3 (b1c756e0024bc2a1) for CARD_C13_V2.m | the tests of card part 5 | - | - | - |
| C13 prod_C13_v1.py | code/prod_C13_v1.py | 87efdabe7b3d443a | 2026-10-04T23:40:41Z | - | - | prod_C13_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C13 minute_price, written from  | history; never for a new build | - | - | - |
| C13 prod_C13_v2.py | code/prod_C13_v2.py | 391178e37f7f9c76 | 2026-10-05T09:23:28Z | T1 to T5 (card part 5) | card part 5, lines 190 on | prod_C13_v2.py (P1A for the JUDGE, 5 Oct 2026; edition 2 = prod_C13_v1.py 87efdabe7b3d443a for CARD_C13_V2.md: the owner | the edition in force (L0B_EDITIONS_V23) | - | - | paths_v1, prod_reader_book_ticker_v2, prod_reader_liquidations_v7, prod_reader_quotes_v2, prod_reader_trades_v1, prod_stamper_v2 |
| C13 prove_C13_v1.py | code/prove_C13_v1.py | dd607578c94fae44 | 2026-10-04T23:41:08Z | - | - | prove_C13_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. A copy of prove_A1_v2.py (the A1 T1) for C13 minute_price: the | not named by the card in force or V23 | - | - | - |
| C13 prove_C13_v2.py | code/prove_C13_v2.py | e59bd508da8c4ce4 | 2026-10-04T23:45:27Z | - | - | prove_C13_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (dd607578c94fae44) with three runs added | not named by the card in force or V23 | - | - | - |
| C13 prove_C13_v3.py | code/prove_C13_v3.py | 9453d0fd962be7a8 | 2026-10-05T09:23:28Z | named in card part 5 | card part 5, lines 203 | prove_C13_v3.py (P1A for the JUDGE, 5 Oct 2026). PAPER F258. EDITION 3 = edition 2 (e59bd508da8c4ce4) on the producer of | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v1/drive_l0b_C13_v2_day.py 109a89a0ef430a51.
The shared pieces it runs on get their rows in the unit's SHARED table: code/paths_v1.py, code/prod_reader_book_ticker_v2.py, code/prod_reader_liquidations_v7.py, code/prod_reader_quotes_v2.py, code/prod_reader_trades_v1.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of C13 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 94 (2026-10-07T13:03:53Z, INSTALL): prod_C13_v3.py 50cb8805e367d376; driver ${DATA_DRIVE}/judge_scratch/work_CLK/drivers/drive_l0b_C13_v3_day.py f1abd958a34c7fb1; card CARD_C13_V4.md 69ff088d2b6c0376; status IN.

### 11a. Every installed row of C13, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 22 | 2026-10-07T00:39:53Z | SEED | prod_C13_v2.py | 391178e37f7f9c76 | drive_l0b_C13_v2_day.py | 109a89a0ef430a51 | CARD_C13_V3.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | - |
| 94 | 2026-10-07T13:03:53Z | INSTALL | prod_C13_v3.py | 50cb8805e367d376 | drive_l0b_C13_v3_day.py | f1abd958a34c7fb1 | CARD_C13_V4.md | IN | INSTALL PASS C13 prod_C13_v3.py 50cb8805e367d376 jobs 8958,8999,9008; card CARD_C13_V4.md 69ff088d2b6c0376 | SPEED edition (CLK, 7 Oct 2026): prod_C13_v3 = v2 with the same values from less memory and CPU (CARD_C13_V4); T5 job 8999: 19 Jul f6419791fbf9d4c2 and 20 Jul 26fd9e45c5e22f0c, the finals byte for byte; cpu 38.2 / 50.4 s; the edition before: - |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_C13_v1.py | 87efdabe7b3d443a | never | prod_C13_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C13 minute_price, written from its card |
| prod_C13_v2.py | 391178e37f7f9c76 | 22 | prod_C13_v2.py (P1A for the JUDGE, 5 Oct 2026; edition 2 = prod_C13_v1.py 87efdabe7b3d443a for CARD_C13_V2.md: the owner's ruling 5 of 5 Oct 2026 keeps CUBE.tick_mid as S05, the mid of the top in force at the minute end; no line of code changed). PAPER F258. STEP 2 (build): THE PRODUCER OF C13 minut ... |
| prod_C13_v3.py | 50cb8805e367d376 | 94 | prod_C13_v3.py (CLK for the JUDGE, 7 Oct 2026 12:4xZ, DRAFT; FOR CLK 11:41:44Z SPEED: the memory first, the output byte-identical). PAPER F258. |

A new edition of C13 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
