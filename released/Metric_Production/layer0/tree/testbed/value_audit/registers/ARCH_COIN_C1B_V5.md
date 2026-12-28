# COIN_C1B m1_dial: the architecture document (edition 5)

Edition 5 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_COIN_C1B_V4.md 7ea073a3824785bb with ONLY section 11 added (every edition of COIN_C1B, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.

Edition 2 of this document (E1R for the JUDGE, 6 Oct 2026; FOR ALL 21:41:50Z and FOR E1R 21:49:49Z (N)): section 0 names the import-only edition 4 (8abba6c5c6b2de0c) and edition 2 (562a4cc1fcca1a7e); sections 1 to 10 are edition 1's text and point at card edition 3's lines, which card edition 4 keeps after its new edition-4 paragraph (line 3): re-pointing them is the next edition.

Edition 3 of this document (E1R for the JUDGE, 7 Oct 2026, board spR SPEED; FOR E1R 13:22:27Z (AG)): section 0 names edition 5 of the producer, code/prod_COIN_C1B_v5.py (2666441c6c483e68), its card edition 6 (registers/CARD_COIN_C1B_V6.md c1efdae707be81f7) and its row (work_E1R/spC1B/install/ROW_COIN_C1B_V6.tsv); every other line is edition 2's (card edition 6 keeps edition 5's lines after its new paragraph).

Edition 4 of this document (E1R for the JUDGE, 7 Oct 2026; FOR E1R 14:05:59Z (1)): section 0 names edition 6 of the producer, code/prod_COIN_C1B_v6.py (b769096464f2b6e4: rule 15a's editions named or with a register row), its card edition 7 (registers/CARD_COIN_C1B_V7.md 16ea1c431492b281) and its row (work_E1R/spC1B6/install/ROW_COIN_C1B_V7.tsv); every other line is edition 3's.

## 0. In force (registers/PRODUCER_EDITIONS.tsv, the row COIN_C1B that day_build --install writes from work_E1R/spC1B6/install/ROW_COIN_C1B_V7.tsv)

| piece | file | sha16 |
|---|---|---|
| card (edition 7: edition 6 with the producer edition 6; edition 6 was registers/CARD_COIN_C1B_V6.md c1efdae707be81f7) | registers/CARD_COIN_C1B_V7.md | 16ea1c431492b281 |
| settings | registers/SETTINGS_COIN_C1B_V1.tsv | 4cc1de7c11b4b83c |
| edge cases (33) | registers/EDGES_COIN_C1B_V1.tsv | 8ab0539acaddc15d |
| producer (edition 6: edition 5 with rule 15a's editions named or with a register row) | code/prod_COIN_C1B_v6.py | b769096464f2b6e4 |
| edition 5 (in force before, row 136) | code/prod_COIN_C1B_v5.py | 2666441c6c483e68 |
| edition 4 (row 102) | code/prod_COIN_C1B_v4.py | 8abba6c5c6b2de0c |
| edition 3 (its text is edition 5's first part) | code/prod_COIN_C1B_v3.py | dfb8b9d9514749c3 |
| the T5 digest of the build | code/digest_COIN_C1B_v1.py | 53ee74a031e29eaf |
| the list of its names (16) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 1069 to 1084 | f0d591017d6df718 |
| day driver (packs style parts: the producer's run_day; parts of E2 D-14 to D, COIN_C1 and A6 of D) | code/prod_COIN_C1B_v6.py | b769096464f2b6e4 |

Kind above, needs COIN_C1,A6,E2, status IN, MEM 18,300 MB, 77.1 s on 20 Jul at 4 workers (job 9089; edition 6 job 9135: 75.9 s; the row's argv runs 8 workers).

Edition history: card lines 3 (edition 7: the producer edition 6; job 9135), then edition 6 (the producer edition 5; jobs 8682, 9089) and edition 5's lines after it.

## 1. What it is (card part 1, lines 9 to 65)

| question | card lines |
|---|---|
| What it is | 11 to 12 |
| What it is used for | 13 to 14 |
| How to read it | 15 to 21 |
| Who reads it today, and by what rule | 22 to 30 |
| The five decisions | 31 to 40 |
| The settings | 41 to 63 |
| The scale and the limits: | 64 to 65 |

## 2. The metrics: 16 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 98 to 128). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_COIN_C1B_V1.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/COIN_C1B.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 1069 | 45 | 11, 13, 27, 62 | 73, 74, 96, 100, 105, 108, 113, 117, 123, 126 | N1a N1b N1c N1d N1e N1f N1g N1h N2a N2b N4 N5 N6a N6b N7 N8 E1 E1b E2 E3 E4 E7 E8 E9 E10 E11 E12 E13 E14 E15 (30) | 60 s / 60 s | YES | c1_long_05dial_usd | yes |
| S02 | 1070 | 46 | 13, 27, 62 | 72, 73, 100, 104, 108, 111, 113, 117 | E2 E3 E4 E5 E6 E7 E8 E9 E12 E16 (10) | 60 s / 60 s | YES | c1_long_1dial_usd | yes |
| S03 | 1071 | 47 | 13, 27, 62 | 73, 108, 113, 117 | E2 E7 E8 (3) | 60 s / 60 s | YES | c1_long_2dial_usd | yes |
| S04 | 1072 | 48 | 13, 27, 62 | 73, 108, 113, 117 | N2b N4 N5 N8 E2 E7 (6) | 60 s / 60 s | YES | c1_long_3dial_usd | yes |
| S05 | 1073 | 49 | 13, 27, 62 | 73, 100, 108, 113, 117 | N2a N2b E2 E3 E4 E11 (6) | 60 s / 60 s | YES | c1_long_05dial_share | yes |
| S06 | 1074 | 50 | 13, 27, 62 | 73, 108, 113, 117 | E2 (1) | 60 s / 60 s | YES | c1_long_1dial_share | yes |
| S07 | 1075 | 51 | 13, 27, 62 | 73, 108, 113, 117 | E2 E7 (2) | 60 s / 60 s | YES | c1_long_2dial_share | yes |
| S08 | 1076 | 52 | 13, 27, 62 | 73, 108, 113, 117 | E2 E7 (2) | 60 s / 60 s | YES | c1_long_3dial_share | yes |
| S09 | 1077 | 53 | 13, 27, 62 | 73, 108, 113, 117 | N1f N2a N2b N5 E2 E3 E4 E8 (8) | 60 s / 60 s | YES | c1_short_05dial_usd | yes |
| S10 | 1078 | 54 | 13, 27, 62 | 73, 108, 113, 117 | E2 E5 E6 E8 E9 (5) | 60 s / 60 s | YES | c1_short_1dial_usd | yes |
| S11 | 1079 | 55 | 13, 27, 62 | 73, 108, 113, 117 | E2 E9 (2) | 60 s / 60 s | YES | c1_short_2dial_usd | yes |
| S12 | 1080 | 56 | 13, 27, 62 | 73, 108, 113, 117 | N2b N4 E2 E7 (4) | 60 s / 60 s | YES | c1_short_3dial_usd | yes |
| S13 | 1081 | 57 | 13, 27, 62 | 73, 108, 113, 117 | N2a E2 (2) | 60 s / 60 s | YES | c1_short_05dial_share | yes |
| S14 | 1082 | 58 | 13, 27, 62 | 73, 108, 113, 117 | E2 E5 E6 (3) | 60 s / 60 s | YES | c1_short_1dial_share | yes |
| S15 | 1083 | 59 | 13, 27, 62 | 73, 108, 113, 117 | E2 (1) | 60 s / 60 s | YES | c1_short_2dial_share | yes |
| S16 | 1084 | 60 | 13, 27, 62 | 73, 108, 113, 117 | N1a N1e N2b E1 E1b E2 E7 E15 (8) | 60 s / 60 s | YES | c1_short_3dial_share | yes |

Notes, each with its source:
- 16 of the 16 register names are built on 21 Jul.
- The register rows were written for prod_COIN_C1B_v1.py; the edition in force is prod_COIN_C1B_v2.py (V23).
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 66 to 97)

- Part 2's headings: **Inputs** line 68; **Outputs** line 79.
- Producers it needs in a day build (V23 column needs, read from their built parts): COIN_C1,A6.
- Producer code its edition names (grep of code/prod_COIN_C1B_v2.py): prod_A6_v1 (the edition in force); prod_COIN_C1B_v1 (NOT the edition in force: prod_COIN_C1B_v2.py); prod_COIN_C1_v1 (NOT the edition in force: prod_COIN_C1_v2.py); prod_COIN_C1_v2 (the edition in force); prod_E2_v1 (the edition in force).
- Its driver ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/prod_COIN_C1B_v2.py (sha16 on disk 562a4cc1fcca1a7e) names: prod_A6_v1 (the edition in force); prod_COIN_C1B_v1 (NOT the edition in force: prod_COIN_C1B_v2.py); prod_COIN_C1B_v2 (the edition in force); prod_COIN_C1_v1 (NOT the edition in force: prod_COIN_C1_v2.py); prod_COIN_C1_v2 (the edition in force); prod_E2_v1 (the edition in force).
- Code of code/ it imports: prod_COIN_C1B_v1.py 401928b97b5b5688.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/COIN_C1B.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 7030 | - |
| driver | prod_COIN_C1B_v2.py | 562a4cc1fcca1a7e |
| driver | day_build_v30.py | 8ffa5df3558da5a6 |
| edition | prod_COIN_C1B_v2.py | 562a4cc1fcca1a7e |
| settings | - | - |
| links | links_COIN_C1B_7030_r2 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 66 to 97)

- Part 2's output lines: **Outputs** line 79.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): COIN_C1B.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/COIN_C1B.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/COIN_C1B.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/COIN_C1B.manifest.tsv of each day folder: 1,152,000 rows, 16 names, 50 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721; 1,105,920 rows, 16 names, 48 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming COIN_C1B: 78, 79, 175, 262, 331, 409, 591, 592, 712.

## 5. How it is computed (card part 3, lines 98 to 128)

- Part 3's headings: **Source.** line 100; **Processing.** line 102; **Open choices (OPEN: rule A applied, listed for the owner; B beside).** line 119.
- In the code: 10 lines marked '# M:' (10 different names) in code/prod_COIN_C1B_v2.py (grep).
- Lines of the card holding the word OPEN: 3, 5, 18, 62, 92, 105, 107, 109, 113, 119, 120, 121, 122, 123, 124, 125, 126, 127.

## 6. Edge cases (card part 4, lines 129 to 175; registers/EDGES_COIN_C1B_V1.tsv 8ab0539acaddc15d)

- 33 cases in EDGES_COIN_C1B_V1.tsv: 16 shared input cases (N ids) and 17 own cases (E ids).
- Part 4's headings: **COIN_C1B's own cases.** line 154.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 176 to 211)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 180 | "each case planted as real files (code/plant_CO3_v1.py, a new folder per run on the SSD: $HOME/mnt/WDBLACK/judge_scratch/plants_COIN_C1B_r<n>), run through code/prod_COIN_C1B_v1.py: day() at m, at() at" |
| T2 Two readings | 181 | "each case through the independent reading code/oracle_COIN_C1B_v1.py (its own window sums by plain loops over the bins of A6's independent ladder, oracle_A6_v1, and the dial of COIN_C1's independent r" |
| Breaks | 182 | "one rule changed in memory in every worker: the price's own bin counted, the edge bin left out, the dial read as a fraction (x x d, not x x d / 100), the dial's reason before the ladder's, the known_a" |
| T3 Real day | 183 | "20260917, BTC, ETH and the roster's last coin, every setting at every minute end, on the runner: day() on A6's chain from 3 Sep with A6's rows passed (rule 11: A6's rows equal cell by cell), against t" |
| T4 Stamps and empties | 184 | "every value of the day / the 8 stamps filled through stamp_rows; empty never 0; known_at never after as_of" |
| T5 Same bytes | 185 | "day() of 20260917 run twice / the same hash" |
| T6 Levels | 186 | "from T3 / the per-coin scale written into part 1 (a later edition, through LEVELS)" |
| T2 | 192 | "edges_check_v14.py --producer COIN_C1B --tag COIN_C1B --card ../registers/CARD_COIN_C1B_V1.md --selftest: its 8 planted faults each caught, SELFTEST: ALL EXPECTATIONS HOLD; EDGES COIN_C1B: 33 cases, 1" |
| T1 | 193 | "T1 COIN_C1B: 33 cases planted (23.5 s) and run through prod_COIN_C1B_v1 from EDGES_COIN_C1B_V1.tsv: PASS (55.2 s; 8 workers; root ${DATA_DRIVE}/judge_scratch/plants_COIN_C1B_r1)" |
| Breaks | 194 | "6, each applied in the parent and in every worker (the Pool initializer), each replacing the one function that holds its rule (dial_windows, value_row or gate, which day() and at() both call): own_bin" |
| T3 | 195 | "20260917, BTC, PEPE and HYPE (the run's coins: the plan above named BTC, ETH and the roster's last coin, PENGU; ETH and PENGU were not run), S01 to S16 at the 1,440 minute ends: 69,120 values against " |
| T4 | 196 | "1,105,920 rows stamped through stamp_rows, 0 faults (the 8 stamps filled, empty never 0, known_at never after as_of): PASS; the stamper, through stamp_rows, refused 3 of 3 planted faults (a value besi" |
| T5 | 197 | "day() of 20260917 twice on the same inputs: 8fd85ac039b0061a and 8fd85ac039b0061a: SAME, PASS (45.5 s)" |
| T6 | 199 | "not run: the per-coin scale is LEVELS' (a later edition)" |
| T3 rows text (every line after the banne | 205 | "20 Jul: 22012862d41a4972 SAME; 17 Sep: f7829fd07eeeca78 SAME (17 Sep: no E2 part of 3 to 16 Sep, 14 E2 days computed by rule 15c)" |
| T4 stamps | 206 | "20 Jul 1,152,000 rows, 17 Sep 1,105,920 rows stamped, 0 faults: PASS" |
| T5 same bytes | 207 | "digest(out, man) EQUAL to the built part's t5_hash: 20 Jul d497a20858ee6e67, 17 Sep 8fd85ac039b0061a (the manifest is edition 1's, rule 15e); day() twice the same digest: SAME on both days; rows diges" |
| Breaks of rule 15 (20 Jul) | 208 | "A6 values read as float: REFUSED by rule 11, CAUGHT; E2 part of D-1 given as D: REFUSED by rule 15a, CAUGHT; E2 values read as float: NOT CAUGHT (the rows digest stays 31ec0b420d6c4c02: COIN_C1B's val" |
| T1 and T2 | 210 | "edition 1's day() is imported unchanged: its T1 cases run the same code; T1 again and T2 (edges_check_v14 --card on this card) by runner job, results in hb/DB2.txt" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 181, 192 |
| code/oracle_COIN_C1B_v1.py | 93540c4472cbb039 | 181 |
| code/oracle_COIN_C1B_v2.py | f2461f0599305db9 | 192 |
| code/plant_CO3_v1.py | 5239bcfe9a1a42e1 | 180 |
| code/prod_COIN_C1B_v1.py | 401928b97b5b5688 | 180 |
| code/prove_COIN_C1B_v1.py | 7949bf48b3a9e58c | 180 |
| work_CO3/JOB5079.log | 5a1bd774d3b5a2b0 | 188 |
| work_DB2/opt/JOB6976.log | 919a7df4742e658e | 201 |
| work_DB2/opt/c1bv2_6976 | DIR | 201 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 5079 | orch1_20260817/runner/Q_JUDGE/logs/5079_judge_COIN_C1B_tests.log; orch1_20260817/runner/Q_JUDGE/logs/5079_judge_COIN_C1B_tests.status | 188 |
| 6976 | orch1_20260817/runner/Q_FAST/logs/6976_judge_DB2_opt_COINC1Bv2.status; orch1_20260817/runner/Q_FAST/logs/6976_judge_DB2_opt_COINC1Bv2.log | 201 |

Heartbeat lines named: hb/DB2.txt.

## 8. Interfaces: who reads COIN_C1B, and how

| reader | what it reads | how | source |
|---|---|---|---|
| PREP_TC4 (prod_TRUTH_COPIES_v2.py) | the code of prod_COIN_C1B_v1 (an import) | prod_TRUTH_COPIES_v2.py imports prod_COIN_C1B_v1: NOT the edition in force (prod_COIN_C1B_v2.py); which of its functions it calls is not checked here |  grep of prod_TRUTH_COPIES_v2.py |
| PREP_TCC1B (prod_COIN_C1B_v1.py) | the code of prod_COIN_C1B_v1 (an import) | rows_TCin_v1.py imports prod_COIN_C1B_v1: NOT the edition in force (prod_COIN_C1B_v2.py); which of its functions it calls is not checked here |  grep of rows_TCin_v1.py |
| PREP_TCC1C3 (prod_COIN_C3_v1.py) | the code of prod_COIN_C1B_v1 (an import) | rows_TCin_v1.py imports prod_COIN_C1B_v1: NOT the edition in force (prod_COIN_C1B_v2.py); which of its functions it calls is not checked here |  grep of rows_TCin_v1.py |
| FIFTHS (prod_FIFTHS_v6.py) | COIN_C1B's built part | handed in by the day build | V23 row FIFTHS, column needs: COIN_C1B |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- Name only, no import line (a docstring, a comment or a string; nothing read through it): the edition or driver of PREP_TCC1B names prod_COIN_C1B_v1.
- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming COIN_C1B: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading COIN_C1B's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). COIN_C1B's driver: code/prod_COIN_C1B_v2.py 562a4cc1fcca1a7e, arguments 'part_C1=@COIN_C1:0 part_A6=@A6:0 packs={PK} workers=8 e2_0=@E2:0 e2_1=@E2:-1 e2_2=@E2:-2 e2_3=@E2:-3 e2_4=@E2:-4 e2_5=@E2:-5 e2_6=@E2:-6 e2_7=@E2:-7 e2_8=@E2:-8', packs style parts, MEM 6,300 MB (V23 row COIN_C1B).
- The editions of COIN_C1B in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_COIN_C1B_v1.py | 401928b97b5b5688 | 2026-10-05T04:59:22Z | older |
| code/prod_COIN_C1B_v2.py | 562a4cc1fcca1a7e | 2026-10-05T21:30:55Z | in force (V23) |

- The days, from each day folder's parts/COIN_C1B.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | COIN_C1B.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_COIN_C1B_v1.py | 1,152,000 | 50 | d4eb73d03fd6c769 | ae6912b669c19c0d | NO_T5 | 2026-10-05T23:17:34Z | yes |
| 20260707 | 20260707_r3 | prod_COIN_C1B_v1.py | 1,152,000 | 50 | 8605175d9036a03f | ab0ddc9ef83cd388 | NO_T5 | 2026-10-05T23:20:47Z | yes |
| 20260708 | 20260708_r3 | prod_COIN_C1B_v1.py | 1,152,000 | 50 | bb86c4fac3e37c79 | 998aa96b9906462b | NO_T5 | 2026-10-05T23:24:09Z | yes |
| 20260709 | 20260709_r3 | prod_COIN_C1B_v1.py | 1,152,000 | 50 | 7e715428ecbcc9af | 444da45cc9640e1c | NO_T5 | 2026-10-05T23:27:13Z | yes |
| 20260710 | 20260710_r3 | prod_COIN_C1B_v1.py | 1,152,000 | 50 | 0821c0777aae6279 | 716d6b60ed8bec67 | NO_T5 | 2026-10-05T23:30:05Z | yes |
| 20260711 | 20260711_r3 | prod_COIN_C1B_v1.py | 1,152,000 | 50 | 49f4a3b4b699c2c1 | 6850370c94c61ee2 | NO_T5 | 2026-10-05T23:32:43Z | yes |
| 20260712 | 20260712_r3 | prod_COIN_C1B_v1.py | 1,152,000 | 50 | 8be72765b1451800 | 925fe210080e1d64 | NO_T5 | 2026-10-05T23:35:22Z | yes |
| 20260713 | 20260713_r3 | prod_COIN_C1B_v1.py | 1,152,000 | 50 | 241d5cc935883fbf | fe5c089722744e31 | NO_T5 | 2026-10-05T23:38:01Z | yes |
| 20260714 | 20260714_r3 | prod_COIN_C1B_v1.py | 1,152,000 | 50 | c6c03f01409bc003 | 6962659ec67bc6dd | NO_T5 | 2026-10-05T23:40:51Z | yes |
| 20260715 | 20260715_r3 | prod_COIN_C1B_v1.py | 1,152,000 | 50 | b53da76ab6b74b6f | 33165e00fa2d5823 | NO_T5 | 2026-10-05T23:43:41Z | yes |
| 20260716 | 20260716_r3 | prod_COIN_C1B_v1.py | 1,152,000 | 50 | 1cf1abe8c659e415 | 033a92ab994f60e4 | NO_T5 | 2026-10-05T23:46:31Z | yes |
| 20260717 | 20260717_r3 | prod_COIN_C1B_v1.py | 1,152,000 | 50 | 7156291e3d896c49 | 24e4f186d76e3f61 | NO_T5 | 2026-10-05T23:49:27Z | yes |
| 20260718 | 20260718_r3 | prod_COIN_C1B_v1.py | 1,152,000 | 50 | 3ef56c9703b02c7a | e5eea70a9876a491 | NO_T5 | 2026-10-05T23:52:05Z | yes |
| 20260719 | 20260719_r3 | prod_COIN_C1B_v1.py | 1,152,000 | 50 | 1fdcf4f4302c663a | 7305e43c4f19221b | NO_T5 | 2026-10-05T23:54:32Z | yes |
| 20260720 | 20260720_r3 | prod_COIN_C1B_v2.py | 1,152,000 | 50 | 6764a64df35c0644 | a0a98bde3c9c2fca | NO_T5 | 2026-10-06T00:21:54Z | yes |
| 20260721 | 20260721_r5 | prod_COIN_C1B_v2.py | 1,152,000 | 50 | 35b21a5fb517cd8c | 671a91523ab028f7 | NO_T5 | 2026-10-06T00:37:57Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_COIN_C1B_v1.py | 1,105,920 | 48 | 600a867652db1391 | 8fd85ac039b0061a | EQUAL | 2026-10-05T07:08:50Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. COIN_C1B's baseline rows (what the push check will read)

The rows COIN_C1B gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| COIN_C1B architecture V1 | registers/ARCH_COIN_C1B_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | COIN_C1B's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing COIN_C1B | the registers it names | - | - |
| COIN_C1B card V3 | registers/CARD_COIN_C1B_V3.md | 29036d7504045042 | 2026-10-05T23:13:20Z | T2 (edges_check_v14 --card) | card part 5 | COIN_C1B's definition, five parts | before reading or changing COIN_C1B | - | - | - |
| COIN_C1B settings V1 | registers/SETTINGS_COIN_C1B_V1.tsv | 4cc1de7c11b4b83c | 2026-10-05T04:30:12Z | T1, T2 | card part 5 | the settings as data | read by the tests | - | - | - |
| COIN_C1B edges V1 | registers/EDGES_COIN_C1B_V1.tsv | 8ab0539acaddc15d | 2026-10-05T04:31:21Z | T2 | card part 5 | the 33 edge cases as data | T1 and T2 | - | - | - |
| COIN_C1B oracle_COIN_C1B_v1.py | code/oracle_COIN_C1B_v1.py | 93540c4472cbb039 | 2026-10-05T04:33:17Z | named in card part 5 | card part 5, lines 181 | oracle_COIN_C1B_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test), T2: THE INDEPENDENT READING OF COIN_C1B m | the tests of card part 5 | - | - | - |
| COIN_C1B oracle_COIN_C1B_v2.py | code/oracle_COIN_C1B_v2.py | f2461f0599305db9 | 2026-10-05T04:59:22Z | named in card part 5 | card part 5, lines 192 | oracle_COIN_C1B_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test), T3. Edition 2 = edition 1 (oracle_COIN_C1 | the tests of card part 5 | - | - | - |
| COIN_C1B prod_COIN_C1B_v1.py | code/prod_COIN_C1B_v1.py | 401928b97b5b5688 | 2026-10-05T04:59:22Z | - | - | prod_COIN_C1B_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF COIN_C1B m1_dial, the ladd | history; never for a new build | - | - | - |
| COIN_C1B prod_COIN_C1B_v2.py | code/prod_COIN_C1B_v2.py | 562a4cc1fcca1a7e | 2026-10-05T21:30:55Z | T1 to T5 (card part 5) | card part 5, lines 176 on | prod_COIN_C1B_v2.py (DB2 for the JUDGE, board 4g, 5 Oct 2026). PAPER F258. COIN_C1B m1_dial, EDITION 2: edition 1 | the edition in force (L0B_EDITIONS_V23) | - | - | prod_COIN_C1B_v1 |
| COIN_C1B prove_COIN_C1B_v1.py | code/prove_COIN_C1B_v1.py | 7949bf48b3a9e58c | 2026-10-05T04:59:22Z | named in card part 5 | card part 5, lines 180 | prove_COIN_C1B_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test) of COIN_C1B m1_dial, made from prove_A6_v3. | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/prod_COIN_C1B_v2.py 562a4cc1fcca1a7e; work_CO3/JOB5079.log 5a1bd774d3b5a2b0; work_DB2/opt/JOB6976.log 919a7df4742e658e.
The shared pieces it runs on get their rows in the unit's SHARED table: none; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of COIN_C1B (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 152 (2026-10-07T14:22:30Z, INSTALL): prod_COIN_C1B_v6.py b769096464f2b6e4; driver ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/prod_COIN_C1B_v6.py b769096464f2b6e4; card CARD_COIN_C1B_V7.md 16ea1c431492b281; status IN.

### 11a. Every installed row of COIN_C1B, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 37 | 2026-10-07T00:39:53Z | SEED | prod_COIN_C1B_v4.py | 8abba6c5c6b2de0c | prod_COIN_C1B_v4.py | 8abba6c5c6b2de0c | CARD_COIN_C1B_V4.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V19: cut of prod_COIN_C1B_v1.py (edition 1 imported unchanged; CARD_COIN_C1B_V3.md rule 15): job 6976 ROWS TEXT SAME 20 Jul 22012862d41a4972 and 17 Sep f7829fd07eeeca78, digest(out, man) EQUAL to the built t5_hash d497a20858ee6e67 and 8fd85ac039b0061a, day() twice SAME; rows digests 31ec0b420d6c4c02 ... |
| 102 | 2026-10-07T13:06:51Z | INSTALL | prod_COIN_C1B_v4.py | 8abba6c5c6b2de0c | prod_COIN_C1B_v4.py | 8abba6c5c6b2de0c | CARD_COIN_C1B_V5.md | IN | INSTALL PASS COIN_C1B prod_COIN_C1B_v4.py 8abba6c5c6b2de0c jobs 8682,8943; card CARD_COIN_C1B_V5.md 32bcb01691a4a994 | V19: cut of prod_COIN_C1B_v1.py (edition 1 imported unchanged; CARD_COIN_C1B_V3.md rule 15): job 6976 ROWS TEXT SAME 20 Jul 22012862d41a4972 and 17 Sep f7829fd07eeeca78, digest(out, man) EQUAL to the built t5_hash d497a20858ee6e67 and 8fd85ac039b0061a, day() twice SAME; rows digests 31ec0b420d6c4c02 ... |
| 136 | 2026-10-07T13:47:43Z | INSTALL | prod_COIN_C1B_v5.py | 2666441c6c483e68 | prod_COIN_C1B_v5.py | 2666441c6c483e68 | CARD_COIN_C1B_V6.md | IN | INSTALL PASS COIN_C1B prod_COIN_C1B_v5.py 2666441c6c483e68 jobs 8682,9089; card CARD_COIN_C1B_V6.md c1efdae707be81f7 | E1R V spR: edition 5 (CARD_COIN_C1B_V6.md): T5 bodies SAME 20 Jul r7 with the finals' parts de0bd966f95b7af2, 20 Jul with A6 v3's part de0bd966f95b7af2, 19 Jul r6 with A6 v3's part 9003ff63d5186e8e and with the finals' parts 9003ff63d5186e8e (job 9089); E2 of D-14 to D, COIN_C1 and A6 from their par ... |
| 152 | 2026-10-07T14:22:30Z | INSTALL | prod_COIN_C1B_v6.py | b769096464f2b6e4 | prod_COIN_C1B_v6.py | b769096464f2b6e4 | CARD_COIN_C1B_V7.md | IN | INSTALL PASS COIN_C1B prod_COIN_C1B_v6.py b769096464f2b6e4 jobs 8682,9089,9135; card CARD_COIN_C1B_V7.md 16ea1c431492b281 | E1R: edition 6 (CARD_COIN_C1B_V7.md): T5 bodies SAME 20 Jul r7 with the finals' parts de0bd966f95b7af2, 20 Jul with COIN_C1 v5's and A6 v3's parts de0bd966f95b7af2, 19 Jul r6 with A6 v3's 9003ff63d5186e8e and with the finals' 9003ff63d5186e8e (job 9135). Before: E1R V spR: edition 5 (CARD_COIN_C1B_V ... |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_COIN_C1B_v1.py | 401928b97b5b5688 | never | prod_COIN_C1B_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF COIN_C1B m1_dial, the ladder in dial |
| prod_COIN_C1B_v2.py | 562a4cc1fcca1a7e | never | prod_COIN_C1B_v2.py (DB2 for the JUDGE, board 4g, 5 Oct 2026). PAPER F258. COIN_C1B m1_dial, EDITION 2: edition 1 |
| prod_COIN_C1B_v3.py | dfb8b9d9514749c3 | never | prod_COIN_C1B_v3.py EDITION 3 (E1R for the JUDGE, 6 Oct 2026, PAPER F258; FOR ALL 21:41:50Z THE IMPORT FIX SPLIT, FOR E1R 21:42:06Z): IMPORT-ONLY edition = |
| prod_COIN_C1B_v4.py | 8abba6c5c6b2de0c | 37, 102 | prod_COIN_C1B_v4.py EDITION 4 (E1R for the JUDGE, 6 Oct 2026, PAPER F258; FOR ALL 21:41:50Z THE IMPORT FIX SPLIT, FOR E1R 21:42:06Z): IMPORT-ONLY edition = |
| prod_COIN_C1B_v5.py | 2666441c6c483e68 | 136 | prod_COIN_C1B_v5.py EDITION 5 (E1R for the JUDGE, 7 Oct 2026, PAPER F258; board spR, SPEED): = prod_COIN_C1B_v3.py dfb8b9d9514749c3 (its every |
| prod_COIN_C1B_v6.py | b769096464f2b6e4 | 152 | prod_COIN_C1B_v6.py EDITION 6 (E1R for the JUDGE, 7 Oct 2026, PAPER F258; FOR E1R 14:05:59Z (1): COIN_C1 v5 installed, row 145, its parts refused |

A new edition of COIN_C1B adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
