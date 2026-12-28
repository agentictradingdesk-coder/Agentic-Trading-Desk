# C2 relative_return: the architecture document (edition 5)

Edition 5 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_C2_V4.md 756410b444229652 with ONLY section 11 added (every edition of C2, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

**Edition 3 (LYD for the JUDGE, 6 Oct 2026, board gL; FOR LYD 21:42:06Z, FOR ALL 21:41:50Z).** The import-only edition: code/prod_C2_v6.py (3c627b044115e4aa) wraps code/prod_C2_v5.py, which loads C1 through code/edition_loader_v1.py instead of an older edition's file (card CARD_C2_V8.md, its first paragraph and part 5: THE FAST PATH, rows digest of the new edition equal to the in-force one on 20 and 21 Jul, jobs 8651 and 8667). Only section 0 changes. Edition 3 of this document replaces edition 2 (ARCH_C2_V2.md aaa288d0783c2436) only to name card edition 8 (the C1 edition 4 proof, job 8667). The card CARD_C2_V8.md has 4 lines inserted after line 1 against CARD_C2_V6.md (2 in card edition 7, 2 in 8) (and part 5 longer): every card line number in sections 1 and later is the older card's, add 4 to read it in CARD_C2_V8.md.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.

**Edition 4 of this document (CLK for the JUDGE, 7 Oct 2026; the owner, 6 Oct 2026: the architecture document is updated whenever a producer is modified).** It names in section 0 code/prod_C2_v7.py 416a7ceb83d2d1fd (edition 3 of this document, registers/ARCH_C2_V3.md 2c763039c3e243c0, named prod_C2_v6.py 3c627b044115e4aa) and the card edition 9. The only change: EDITIONS_C1 is an _Editions object (the named editions, and every edition of C1 with a row of PRODUCER_EDITIONS.tsv, through code/edition_loader_v1.rows()); read_part's banner check is unchanged. Sections 1 on are edition 3's text unchanged.

## 0. In force from the install (CLK's row file work_CLK/speed/install/ROW_C2_V9.tsv; the edition before: prod_C2_v6.py 3c627b044115e4aa, row 11)

| piece | file | sha16 |
|---|---|---|
| card (edition 9, 237 lines) | registers/CARD_C2_V9.md | 4177e235d1fee76e |
| producer (a cut edition, its own driver) | code/prod_C2_v7.py | 416a7ceb83d2d1fd |

Every other column of the row as row 11 but argv's digest (prod_C2_v7). Its pass: the card's line 'INSTALL PASS C2 prod_C2_v7.py 416a7ceb83d2d1fd T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9119'.

## 1. What it is (card part 1, lines 8 to 61)

| question | card lines |
|---|---|
| What it is | 10 to 11 |
| What it is used for | 12 to 13 |
| How to read it | 14 to 20 |
| Who reads it today, and by what rule | 21 to 32 |
| The five decisions | 33 to 42 |
| The settings | 43 to 57 |
| The scale (measured from raw) | 58 to 59 |
| Limits (measured) | 60 to 61 |

## 2. The metrics: 30 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 91 to 119). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_C2_V2.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/C2.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 269 | 47 | 12, 15, 19, 31, 38 | 97, 106, 108, 114 | N1c N2 N4 N5 E1 E2 E16 E17 E20 (9) | 60 s / 60 s | YES | EF.ef_ll_catchup (O1, ruled K) | yes |
| S01.quotes_off | 270 | 47 | 12, 15, 19, 31, 38 | 68, 85, 97, 106, 108, 109, 111, 114 | E2 (1) | 60 s / 60 s | YES | - | yes |
| S02 | 271 | 48 | 12, 31 | 98, 99, 106 | N1a N1c N1d N2 N4 N5 N7 N8 E1 E3 E4 E9 E12 E14 E15 E16 E17 E18 E20 E21 (20) | 60 s / 60 s | YES | F.basket_ret15_pct | yes |
| S02.coverage | 272 | 48 | 12, 31 | 85, 98, 99, 106, 109 | N1a N7 E3 E16 (4) | 60 s / 60 s | NO | - | yes |
| S02.quotes_off | 273 | 48 | 12, 31 | 68, 85, 98, 99, 106, 109, 111 | E14 (1) | 60 s / 60 s | YES | - | yes |
| S02.strict_off | 274 | 48 | 12, 31 | 85, 98, 99, 106, 109 | N1a N1d N7 (3) | 60 s / 60 s | YES | - | yes |
| S03 | 275 | 49 | 12, 31 | 98, 99, 106 | N1d N2 N6 E1 E3 (5) | 60 s / 60 s | YES | F.basket_ret60_pct | yes |
| S03.coverage | 276 | 49 | 12, 31 | 85, 98, 99, 106, 109 | N6 (1) | 60 s / 60 s | NO | - | yes |
| S03.quotes_off | 277 | 49 | 12, 31 | 68, 85, 98, 99, 106, 109, 111 | none (0) | 60 s / 60 s | YES | - | yes |
| S03.strict_off | 278 | 49 | 12, 31 | 85, 98, 99, 106, 109 | none (0) | 60 s / 60 s | YES | - | yes |
| S04 | 279 | 50 | 12, 15, 31, 38, 41 | 99, 106 | N1a N1b N1c N2 N4 N5 N6 N8 E1 E3 E4 E14 E15 E17 (14) | 60 s / 60 s | YES | F.resid15_pct | yes |
| S04.quotes_off | 280 | 50 | 12, 15, 31, 38, 41 | 68, 85, 99, 106, 109, 111 | E14 (1) | 60 s / 60 s | YES | - | yes |
| S05 | 281 | 51 | 12, 31, 38, 41 | 99, 106 | N2 N6 E1 E3 (4) | 60 s / 60 s | YES | F.resid60_pct | yes |
| S05.quotes_off | 282 | 51 | 12, 31, 38, 41 | 68, 85, 99, 106, 109, 111 | none (0) | 60 s / 60 s | YES | - | yes |
| S06 | 283 | 52 | 12, 16, 18, 31, 39 | 100, 106, 117 | N1a N2 E1 E4 E5 E6 E7 E18 E19 E20 (10) | 60 s / 60 s | YES | F.same_dir_share15 | yes |
| S06.quotes_off | 284 | 52 | 12, 16, 18, 31, 39 | 68, 85, 100, 106, 109, 111, 117 | none (0) | 60 s / 60 s | YES | - | yes |
| S07 | 285 | 53 | 12, 18, 31, 39 | 100, 106, 117 | N2 E1 E5 E6 E7 (5) | 60 s / 60 s | YES | F.same_dir_share60 | yes |
| S07.quotes_off | 286 | 53 | 12, 18, 31, 39 | 68, 85, 100, 106, 109, 111, 117 | none (0) | 60 s / 60 s | YES | - | yes |
| S08 | 287 | 54 | 12, 15, 25, 26, 28, 41 | 101, 102, 106 | N1a N1b N1c N2 N3a N3b N4 N5 N6 N7 N8 E1 E8 E9 E10 E11 E14 E15 E16 E18 E19 E21 (22) | 60 s / 60 s | YES | alt_excess_1h | yes |
| S08.coverage | 288 | 54 | 12, 15, 25, 26, 28, 41 | 85, 98, 101, 102, 106, 109 | N7 E8 (2) | 60 s / 60 s | NO | - | yes |
| S08.quotes_off | 289 | 54 | 12, 15, 25, 26, 28, 41 | 68, 85, 101, 102, 106, 109, 111 | E14 (1) | 60 s / 60 s | YES | - | yes |
| S08.strict_off | 290 | 54 | 12, 15, 25, 26, 28, 41 | 85, 101, 102, 106, 109 | N7 (1) | 60 s / 60 s | YES | - | yes |
| S09 | 291 | 55 | 12, 16, 27, 29, 41 | 101, 103, 106 | N2 N3a N3b N7 E1 E8 E9 E10 E18 (9) | 60 s / 60 s | YES | share_near_btc | yes |
| S09.coverage | 292 | 55 | 12, 16, 27, 29, 41 | 85, 98, 101, 103, 106, 109 | none (0) | 60 s / 60 s | NO | - | yes |
| S09.quotes_off | 293 | 55 | 12, 16, 27, 29, 41 | 68, 85, 101, 103, 106, 109, 111 | none (0) | 60 s / 60 s | YES | - | yes |
| S09.strict_off | 294 | 55 | 12, 16, 27, 29, 41 | 85, 101, 103, 106, 109 | none (0) | 60 s / 60 s | YES | - | yes |
| S10 | 295 | 56 | 12, 16, 30, 41 | 68, 96, 97, 101, 104, 106, 111 | N2 N3a N3b N7 E1 E8 E9 E10 E18 (9) | 60 s / 60 s | YES | share_under_btc | yes |
| S10.coverage | 296 | 56 | 12, 16, 30, 41 | 68, 85, 96, 97, 98, 101, 104, 106, 109, 111 | none (0) | 60 s / 60 s | NO | - | yes |
| S10.quotes_off | 297 | 56 | 12, 16, 30, 41 | 68, 85, 96, 97, 101, 104, 106, 109, 111 | none (0) | 60 s / 60 s | YES | - | yes |
| S10.strict_off | 298 | 56 | 12, 16, 30, 41 | 68, 85, 96, 97, 101, 104, 106, 109, 111 | none (0) | 60 s / 60 s | YES | - | yes |

Notes, each with its source:
- 30 of the 30 register names are built on 21 Jul.
- Fifths NO (register column fifths): 5 names: S02.coverage, S03.coverage, S08.coverage, S09.coverage, S10.coverage.
- The register rows were written for prod_C2_v3.py; the edition in force is prod_C2_v4.py (V23).
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): section 7 "Built today on a JUDGE reading where the record has no words (values exist; the owner confirms or changes)": #61 "C2 EF.ef_ll_catchup" kept (card line 6, 47, 114, setting S01).

## 3. Inputs (card part 2, lines 62 to 90)

- Part 2's headings: **Inputs** line 64; **Outputs** line 72.
- Producers it needs in a day build (V23 column needs, read from their built parts): C1.
- Producer code its edition names (grep of code/prod_C2_v4.py): prod_C1_v1 (NOT the edition in force: prod_C1_v3.py); prod_C1_v2 (NOT the edition in force: prod_C1_v3.py); prod_C1_v3 (the edition in force); prod_C2_v3 (NOT the edition in force: prod_C2_v4.py).
- Its driver ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/prod_C2_v4.py (sha16 on disk 18e2fee1567bcc6a) names: prod_C1_v1 (NOT the edition in force: prod_C1_v3.py); prod_C1_v2 (NOT the edition in force: prod_C1_v3.py); prod_C1_v3 (the edition in force); prod_C2_v3 (NOT the edition in force: prod_C2_v4.py); prod_C2_v4 (the edition in force).
- Code of code/ it imports: prod_C2_v3.py da1607c49d784855.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/C2.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 7030 | - |
| driver | prod_C2_v4.py | 18e2fee1567bcc6a |
| driver | day_build_v30.py | 8ffa5df3558da5a6 |
| edition | prod_C2_v4.py | 18e2fee1567bcc6a |
| settings | SETTINGS_C2_V1.tsv | 8648289df127fa30 |
| marker | book_ticker_v2_20260719 | b1a76e4c47efc0bc |
| marker | book_ticker_v2_20260720 | a528b4c18de6212e |
| marker | book_ticker_v2_20260721 | 09b2a6c4ca82d979 |
| marker | quotes_v2_20260719 | a372d213623b435f |
| marker | quotes_v2_20260720 | 47c15cbddcedc911 |
| marker | quotes_v2_20260721 | 81d7b59c8c5944d3 |
| links | links_C2_7030_r2 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 62 to 90)

- Part 2's output lines: **Outputs** line 72.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): C2.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/C2.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/C2.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/C2.manifest.tsv of each day folder: 748,800 rows, 30 names, 51 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721; 720,000 rows, 30 names, 49 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming C2: 107, 150, 237, 527, 528, 529, 712.

## 5. How it is computed (card part 3, lines 91 to 119)

- Part 3's headings: **Source.** line 93; **Processing.** line 95; **OPEN choices** line 113.
- In the code: 7 lines marked '# M:' (7 different names) in code/prod_C2_v4.py (grep).
- Lines of the card holding the word OPEN: 113.

## 6. Edge cases (card part 4, lines 120 to 165; registers/EDGES_C2_V2.tsv 333aec64cf5b5587)

- 32 cases in EDGES_C2_V2.tsv: 12 shared input cases (N ids) and 20 own cases (E ids).
- Part 4's headings: **The input cases (C2 is built on C1):** line 124; **C2's own cases:** line 141.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 166 to 206)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 170 | "each case planted as files (plant_Q2_v1.py), C1 then C2 run on them (prove_C2_v3.py on prod_C1_v2.py and prod_C2_v3.py; edition 3: prove_C2_v1.py and v2 on prod_C1_v1.py) / every setting the case is a" |
| T2 Two readings | 171 | "each case through the independent reading (oracle_C2_v3.py, on oracle_C1_v5's reading of C1; edition 3: oracle_C2_v1.py and v2), with edges_check_v14.py --card / it equals the hand answer" |
| T3 Real days | 172 | "17 Sep: every setting for 3 coins and the market at every minute end, recomputed apart from C1's day rows by the reading's rules / every value equal, or the difference explained to the row" |
| T4 Stamps and empties | 173 | "every row of a day / the 8 stamps filled; empty never 0; known_at never after as_of" |
| T5 Same bytes | 174 | "day() run twice on the same C1 rows / the same hash" |
| T6 Levels | 175 | "from T3 / the scale written into part 1" |
| T3 rows text (every line after the banne | 200 | "20 Jul: 34d350d249bb2c29 SAME; 17 Sep: 44b6a2646c07c016 SAME" |
| T4 stamps | 201 | "20 Jul 748,800 rows, 17 Sep 720,000 rows stamped, 0 faults: PASS" |
| T5 same bytes | 202 | "day() twice: 20 Jul 92ca2e5eee6e2030 twice, 17 Sep 78c49eeb3ecbee1b twice: SAME; that rows digest (edition 3's own T5, h45: the rows only) EQUALS the built parts' T5 on both days (17 Sep: the recorded" |
| Breaks of rule 16 (20 Jul) | 203 | "value read as float: CAUGHT; S18 left out of the names read: CAUGHT; the day before's C1 part given as D's: REFUSED (rule 16a): CAUGHT" |
| T1 and T2 | 205 | "edition 3's day() is imported unchanged: its T1 cases run the same code; T1 again (prove_C2_v3) and T2 (edges_check_v14 --card on this card) by runner job, results in hb/DB2.txt" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 171, 178, 188 |
| code/oracle_C1_v5.py | 732d52a1cdc33a5e | 187 |
| code/oracle_C2_v1.py | e11ad17ee09a84c1 | 171, 178 |
| code/oracle_C2_v2.py | 2cfa3fed4577a16e | 178 |
| code/oracle_C2_v3.py | c17b9414c930d5f6 | 171, 187 |
| code/plant_Q2_v1.py | 78340aea0c1b50a9 | 170 |
| code/prod_C1_v1.py | e06d875acb82843a | 170, 177 |
| code/prod_C1_v2.py | 886a2386d3473095 | 170, 187 |
| code/prod_C2_v2.py | ca4e8fdef4b8e4d8 | 177 |
| code/prod_C2_v3.py | da1607c49d784855 | 170, 187 |
| code/prove_C2_v1.py | b973ddab2cf573a5 | 170 |
| code/prove_C2_v3.py | 71152ef058ae0864 | 170, 187 |
| work_DB2/opt/c2v4_6882 | DIR | 196 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 5024 | orch1_20260817/runner/Q_JUDGE/logs/5024_judge_C2_t1_breaks_t3.status; orch1_20260817/runner/Q_JUDGE/logs/5024_judge_C2_t1_breaks_t3.log | 177 |
| 6017 | orch1_20260817/runner/Q_HEAVY/logs/6017_judge_P1A_C2v3_tests.status; orch1_20260817/runner/Q_HEAVY/logs/6017_judge_P1A_C2v3_tests.log | 187 |
| 6057 | orch1_20260817/runner/Q_V2/logs/6057_judge_l0b_C2.log; orch1_20260817/runner/Q_V2/logs/6057_judge_l0b_C2.status | 194 |
| 6058 | orch1_20260817/runner/Q_FAST/logs/6058_judge_l0b_C2_20260720.log; orch1_20260817/runner/Q_FAST/logs/6058_judge_l0b_C2_20260720.status | 194 |
| 6882 | orch1_20260817/runner/Q_V3/logs/6882_judge_DB2_opt_C2v4.log; orch1_20260817/runner/Q_V3/logs/6882_judge_DB2_opt_C2v4.status | 196 |

Heartbeat lines named: hb/DB2.txt.

## 8. Interfaces: who reads C2, and how

| reader | what it reads | how | source |
|---|---|---|---|
| FIFTHS (prod_FIFTHS_v6.py) | C2's built part | handed in by the day build | V23 row FIFTHS, column needs: C2 |
| WORDS (prod_WORDS_v7.py) | C2's built part | handed in by the day build | V23 row WORDS, column needs: C2 |
| HEALTH (prod_HEALTH_v5.py) | C2's built part | handed in by the day build | V23 row HEALTH, column needs: C2 |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming C2: 63, 64, 83, 86.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading C2's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). C2's driver: code/prod_C2_v4.py 18e2fee1567bcc6a, arguments 'part_C1=@C1:0 workers=8 digest=prod_C2_v4', packs style parts, MEM 1,500 MB (V23 row C2).
- The editions of C2 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_C2_v1.py | d4c7887991e3702a | 2026-10-05T00:49:09Z | older |
| code/prod_C2_v2.py | ca4e8fdef4b8e4d8 | 2026-10-05T01:18:31Z | older |
| code/prod_C2_v3.py | da1607c49d784855 | 2026-10-05T09:39:27Z | older |
| code/prod_C2_v4.py | 18e2fee1567bcc6a | 2026-10-05T20:56:59Z | in force (V23) |

- The days, from each day folder's parts/C2.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | C2.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_C2_v4.py | 748,800 | 51 | 9502bc277ff6eadf | b654ac60a7eb9095 | NO_T5 | 2026-10-05T23:00:48Z | yes |
| 20260707 | 20260707_r3 | prod_C2_v4.py | 748,800 | 51 | 8457813c48d9efa8 | c1607c78d86ba981 | NO_T5 | 2026-10-05T23:02:15Z | yes |
| 20260708 | 20260708_r3 | prod_C2_v4.py | 748,800 | 51 | 109d24475618f08b | cad873db8b13a7bb | NO_T5 | 2026-10-05T23:03:44Z | yes |
| 20260709 | 20260709_r3 | prod_C2_v4.py | 748,800 | 51 | 56d1588c03dcd5d6 | 354c652144c1916b | NO_T5 | 2026-10-05T23:05:02Z | yes |
| 20260710 | 20260710_r3 | prod_C2_v4.py | 748,800 | 51 | ace989537227efc6 | 0ab88237ad715656 | NO_T5 | 2026-10-05T23:06:13Z | yes |
| 20260711 | 20260711_r3 | prod_C2_v4.py | 748,800 | 51 | 2893140fa35e3496 | 8ec99ff954e538f6 | NO_T5 | 2026-10-05T23:07:23Z | yes |
| 20260712 | 20260712_r3 | prod_C2_v4.py | 748,800 | 51 | 83de94754dba5742 | b9eaf6a072a96552 | NO_T5 | 2026-10-05T23:08:27Z | yes |
| 20260713 | 20260713_r3 | prod_C2_v4.py | 748,800 | 51 | 24bfb4793de8ca1a | 9a8c8a373b6b6bdb | NO_T5 | 2026-10-05T23:09:30Z | yes |
| 20260714 | 20260714_r3 | prod_C2_v4.py | 748,800 | 51 | 7b0649ea274ae4de | 0452a20dd7a9f530 | NO_T5 | 2026-10-05T23:10:38Z | yes |
| 20260715 | 20260715_r3 | prod_C2_v4.py | 748,800 | 51 | 90621898c0b97dce | fa548419840eb83b | NO_T5 | 2026-10-05T23:15:14Z | yes |
| 20260716 | 20260716_r3 | prod_C2_v4.py | 748,800 | 51 | 1aae80981f33dea8 | 09fd49b294d7bba4 | NO_T5 | 2026-10-05T23:16:57Z | yes |
| 20260717 | 20260717_r3 | prod_C2_v4.py | 748,800 | 51 | 6bdb9b2187ace1d4 | c2320b93829d74ae | NO_T5 | 2026-10-05T23:16:58Z | yes |
| 20260718 | 20260718_r3 | prod_C2_v4.py | 748,800 | 51 | 1bd343d86e78fc2d | 2badac09d7cf6763 | NO_T5 | 2026-10-05T23:16:58Z | yes |
| 20260719 | 20260719_r3 | prod_C2_v4.py | 748,800 | 51 | 4f5e9168a58e7547 | 155c1c2a5edad542 | NO_T5 | 2026-10-05T23:16:58Z | yes |
| 20260720 | 20260720_r3 | prod_C2_v4.py | 748,800 | 51 | 2e5d542b6c168720 | 92ca2e5eee6e2030 | EQUAL | 2026-10-06T02:58:54Z | yes |
| 20260721 | 20260721_r5 | prod_C2_v4.py | 748,800 | 51 | f69ef3453f9e6c35 | 3a41e4a5bf275478 | NO_T5 | 2026-10-06T00:28:30Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_C2_v3.py | 720,000 | 49 | cfa6474c197a0eda | 78c49eeb3ecbee1b | EQUAL | 2026-10-05T10:10:16Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. C2's baseline rows (what the push check will read)

The rows C2 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| C2 architecture V1 | registers/ARCH_C2_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | C2's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing C2 | the registers it names | - | - |
| C2 card V6 | registers/CARD_C2_V6.md | edb861aa025e3450 | 2026-10-05T21:20:29Z | T2 (edges_check_v14 --card) | card part 5 | C2's definition, five parts | before reading or changing C2 | - | - | - |
| C2 settings V1 | registers/SETTINGS_C2_V1.tsv | 8648289df127fa30 | 2026-10-05T00:38:27Z | T1, T2 | card part 5 | the settings as data | read by code/prod_C2_v4.py | - | - | - |
| C2 edges V2 | registers/EDGES_C2_V2.tsv | 333aec64cf5b5587 | 2026-10-05T01:18:31Z | T2 | card part 5 | the 32 edge cases as data | T1 and T2 | - | - | - |
| C2 oracle_C2_v1.py | code/oracle_C2_v1.py | e11ad17ee09a84c1 | 2026-10-05T00:46:39Z | named in card part 5 | card part 5, lines 171, 178 | oracle_C2_v1.py (the Q2 lane for the JUDGE, 5 Oct 2026). PAPER F258. STEP 3 (test): THE INDEPENDENT READING OF C2 relati | the tests of card part 5 | - | - | - |
| C2 oracle_C2_v2.py | code/oracle_C2_v2.py | 2cfa3fed4577a16e | 2026-10-05T01:18:31Z | named in card part 5 | card part 5, lines 178 | oracle_C2_v2.py (the Q2 lane for the JUDGE, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 with an empty market value st | the tests of card part 5 | - | - | - |
| C2 oracle_C2_v3.py | code/oracle_C2_v3.py | c17b9414c930d5f6 | 2026-10-05T09:39:27Z | named in card part 5 | card part 5, lines 171, 187 | oracle_C2_v3.py (P1A for the JUDGE, 5 Oct 2026). PAPER F258. EDITION 3 = edition 2 (2cfa3fed4577a16e) for CARD_C2_V4.md  | the tests of card part 5 | - | - | - |
| C2 prod_C2_v1.py | code/prod_C2_v1.py | d4c7887991e3702a | 2026-10-05T00:49:09Z | - | - | prod_C2_v1.py (the Q2 lane for the JUDGE, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C2 relative_return, w | history; never for a new build | - | - | - |
| C2 prod_C2_v2.py | code/prod_C2_v2.py | ca4e8fdef4b8e4d8 | 2026-10-05T01:18:31Z | - | - | prod_C2_v2.py (the Q2 lane for the JUDGE, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_C2_v1.py) with an empty m | history; never for a new build | - | - | - |
| C2 prod_C2_v3.py | code/prod_C2_v3.py | da1607c49d784855 | 2026-10-05T09:39:27Z | - | - | prod_C2_v3.py (P1A for the JUDGE, 5 Oct 2026). PAPER F258. EDITION 3 = edition 2 (ca4e8fdef4b8e4d8) for CARD_C2_V4.md (t | history; never for a new build | - | - | - |
| C2 prod_C2_v4.py | code/prod_C2_v4.py | 18e2fee1567bcc6a | 2026-10-05T20:56:59Z | T1 to T5 (card part 5) | card part 5, lines 166 on | prod_C2_v4.py (DB2 for the JUDGE, board 4g, 5 Oct 2026). PAPER F258. C2 relative_return, EDITION 4: edition 3 (prod_C2_v | the edition in force (L0B_EDITIONS_V23) | - | - | prod_C2_v3 |
| C2 prove_C2_v1.py | code/prove_C2_v1.py | b973ddab2cf573a5 | 2026-10-05T00:54:14Z | named in card part 5 | card part 5, lines 170 | prove_C2_v1.py (the Q2 lane for the JUDGE, 5 Oct 2026). PAPER F258. STEP 3 (test) of C2 relative_return, = prove_C1_v2.p | the tests of card part 5 | - | - | - |
| C2 prove_C2_v2.py | code/prove_C2_v2.py | 60332f60cff4560e | 2026-10-05T01:18:31Z | - | - | prove_C2_v2.py (the Q2 lane for the JUDGE, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 run on prod_C2_v2.py. STEP 3 ( | not named by the card in force or V23 | - | - | - |
| C2 prove_C2_v3.py | code/prove_C2_v3.py | 71152ef058ae0864 | 2026-10-05T09:39:27Z | named in card part 5 | card part 5, lines 170, 187 | prove_C2_v3.py (P1A for the JUDGE, 5 Oct 2026). PAPER F258. EDITION 3 = edition 2 (60332f60cff4560e) run on prod_C1_v2.p | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/prod_C2_v4.py 18e2fee1567bcc6a.
The shared pieces it runs on get their rows in the unit's SHARED table: none; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of C2 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 148 (2026-10-07T14:07:26Z, INSTALL): prod_C2_v7.py 416a7ceb83d2d1fd; driver ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/prod_C2_v7.py 416a7ceb83d2d1fd; card CARD_C2_V9.md 4177e235d1fee76e; status IN.

### 11a. Every installed row of C2, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 11 | 2026-10-07T00:39:53Z | SEED | prod_C2_v6.py | 3c627b044115e4aa | prod_C2_v6.py | 3c627b044115e4aa | CARD_C2_V8.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | LYD gL: import-only edition of prod_C2_v4.py (FOR LYD 21:42:06Z): rows digest equal to the in-force edition and to the finals' t5_hash on 20 and 21 Jul (jobs 8651,8667); V16: cut of prod_C2_v3.py (CARD_C2_V6.md edb861aa025e3450: C1 read from its built part, rows byte for byte the same: jobs 6882, 69 ... |
| 148 | 2026-10-07T14:07:26Z | INSTALL | prod_C2_v7.py | 416a7ceb83d2d1fd | prod_C2_v7.py | 416a7ceb83d2d1fd | CARD_C2_V9.md | IN | INSTALL PASS C2 prod_C2_v7.py 416a7ceb83d2d1fd jobs 9119; card CARD_C2_V9.md 4177e235d1fee76e | EDITIONS edition (CLK, 7 Oct 2026): prod_C2_v7 = v6 reading the parts of every installed edition of C1 (CARD_C2_V9); T5 job 9119 on C1 v5 part: 20 Jul 19d4bf7c9a635abd, the final byte for byte; the edition before: LYD gL: import-only edition of prod_C2_v4.py (FOR LYD 21:42:06Z): rows digest equal to ... |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_C2_v1.py | d4c7887991e3702a | never | prod_C2_v1.py (the Q2 lane for the JUDGE, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C2 relative_return, written from its |
| prod_C2_v2.py | ca4e8fdef4b8e4d8 | never | prod_C2_v2.py (the Q2 lane for the JUDGE, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_C2_v1.py) with an empty market value |
| prod_C2_v3.py | da1607c49d784855 | never | prod_C2_v3.py (P1A for the JUDGE, 5 Oct 2026). PAPER F258. EDITION 3 = edition 2 (ca4e8fdef4b8e4d8) for CARD_C2_V4.md (the owner's ruling 5 of |
| prod_C2_v4.py | 18e2fee1567bcc6a | never | prod_C2_v4.py (DB2 for the JUDGE, board 4g, 5 Oct 2026). PAPER F258. C2 relative_return, EDITION 4: edition 3 (prod_C2_v3.py |
| prod_C2_v5.py | 63cd8350ba5cef9c | never | prod_C2_v5.py (LYD for the JUDGE, 6 Oct 2026, board gL, FOR LYD 21:42:06Z: IMPORT-ONLY EDITION 5 = prod_C2_v3.py da1607c49d784855 with ONLY its producer import through code/edition_loader_v1.py, C1 = EL.load('C1') for prod_C1_v2; no rule, line or name changed; what it uses of C1 (roster, day_start,  ... |
| prod_C2_v6.py | 3c627b044115e4aa | 11 | prod_C2_v6.py (LYD for the JUDGE, 6 Oct 2026, board gL: IMPORT-ONLY EDITION 6 = prod_C2_v4.py 18e2fee1567bcc6a (in force) with its imports changed (prod_C2_v5, the import-only core, for prod_C2_v3) and ONE line more: rule 16a also takes a C1 part of prod_C1_v4.py (the in-force C1, row 10), whose row ... |
| prod_C2_v7.py | 416a7ceb83d2d1fd | 148 | prod_C2_v7.py EDITION 7 (CLK for the JUDGE, 7 Oct 2026 14:1xZ, PAPER F258; the speed edition prod_C1_v5 would be refused by the editions list): |

A new edition of C2 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
