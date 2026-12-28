# COIN_C1 coin_dial: the architecture document (edition 4)

Edition 4 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_COIN_C1_V3.md eeb6e409a041c611 with ONLY section 11 added (every edition of COIN_C1, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.

Edition 2 of this document (E1R for the JUDGE, 6 Oct 2026; FOR ALL 21:41:50Z and FOR E1R 21:49:49Z (N): ARCH_<P>_V<n+1>.md per edition change): section 0 names the import-only edition 4 (5fa4f8e00977a7b8) and edition 2 (b23a4dc5fcb64638); sections 1 to 10 are edition 1's text and point at card edition 3's lines, which card edition 4 keeps after its new edition-4 paragraph (line 3): re-pointing them is the next edition.

**Edition 3 of this document (CLK for the JUDGE, 7 Oct 2026; FOR CLK 13:48:05Z; the owner, 6 Oct 2026: the architecture document is updated whenever a producer is modified).** It names in section 0 code/prod_COIN_C1_v5.py 4d5813bbdd5a735e (edition 2 of this document, registers/ARCH_COIN_C1_V2.md feb343ee44cea112, named prod_COIN_C1_v4.py 5fa4f8e00977a7b8) and the card edition 6. The only change: EDITIONS13 is an _Editions object (the named editions, and every edition of that producer with a row of PRODUCER_EDITIONS.tsv, through code/edition_loader_v1.rows()); read_part's banner check is unchanged. Sections 1 on are edition 2's text unchanged.

## 0. In force from the install (CLK's row file work_CLK/speed/install/ROW_COIN_C1_V6.tsv; the edition before: prod_COIN_C1_v4.py 5fa4f8e00977a7b8, row 35)

| piece | file | sha16 |
|---|---|---|
| card (edition 6, 248 lines) | registers/CARD_COIN_C1_V6.md | 92d128e0a4abb2b3 |
| producer (a cut edition, its own driver) | code/prod_COIN_C1_v5.py | 4d5813bbdd5a735e |

Every other column of the row as row 35 (settings, needs, argv, links, memory). Its pass: the card's line 'INSTALL PASS COIN_C1 prod_COIN_C1_v5.py 4d5813bbdd5a735e T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9102'.

## 1. What it is (card part 1, lines 10 to 74)

| question | card lines |
|---|---|
| What it is (C1a) | 12 to 13 |
| What it is used for | 14 to 15 |
| How to read it | 16 to 22 |
| What it is (C1b, part 1 only) | 23 to 24 |
| Who reads it today, and by what rule | 25 to 36 |
| The five decisions | 37 to 46 |
| The settings | 47 to 72 |
| The scale and the limits | 73 to 74 |

## 2. The metrics: 9 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 106 to 134). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_COIN_C1_V1.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/COIN_C1.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 1060 | 51 | 12, 14, 17, 29, 30, 31, 32, 41, 71 | 87, 112, 113, 114, 115, 116, 117, 118, 120, 122, 133 | N1a N1b N1c N2 N3a N3b N3c N3d N4a N4b N5a N5b N6a N6b N7 N8 E1 E2 E3 E4 E5 E6 E7 E8 E9 E10 E12 E13 E14 E15 E16 E17 E18 E20 (34) | 60 s / 60 s | YES | c1_dial_2h | yes |
| S01.quotes_off | 1061 | 51 | 12, 14, 17, 29, 30, 31, 32, 41, 71 | 81, 87, 100, 112, 113, 114, 115, 116, 117, 118, 120, 122, 123, 126, 133 | E2 E10 (2) | 60 s / 60 s | YES | - | yes |
| S01.whole_window_off | 1062 | 51 | 12, 14, 17, 29, 30, 31, 32, 41, 71 | 87, 100, 112, 113, 114, 115, 116, 117, 118, 120, 122, 123, 133 | N3a N3c (2) | 60 s / 60 s | YES | - | yes |
| S02 | 1063 | 52 | 12, 14, 17, 33, 71 | 87, 112, 113, 114, 115, 116, 117, 120, 122, 133 | N1a N1b N1c N2 N3a N3b N3c N3d N4a N4b N5a N5b N6a N6b N7 N8 E1 E2 E4 E5 E6 E7 E8 E9 E10 E12 E13 E14 E15 E16 E17 E18 E20 (33) | 60 s / 60 s | YES | c1_dial_15m | yes |
| S02.quotes_off | 1064 | 52 | 12, 14, 17, 33, 71 | 81, 87, 100, 112, 113, 114, 115, 116, 117, 120, 122, 123, 126, 133 | E10 (1) | 60 s / 60 s | YES | - | yes |
| S02.whole_window_off | 1065 | 52 | 12, 14, 17, 33, 71 | 87, 100, 112, 113, 114, 115, 116, 117, 120, 122, 123, 133 | N3a N3c (2) | 60 s / 60 s | YES | - | yes |
| S03 | 1066 | 53 | 12, 14, 19, 32, 43, 71 | 87, 104, 113, 116, 117, 118, 133 | N1a N1b N1c N2 N3a N3b N3c N3d N4a N4b N5a N5b N6a N6b N7 N8 E1 E2 E3 E4 E5 E6 E7 E8 E9 E10 E12 E13 E14 E15 E16 E17 E18 E20 (34) | 60 s / 60 s | YES | c1_heat | yes |
| S03.quotes_off | 1067 | 53 | 12, 14, 19, 32, 43, 71 | 81, 87, 100, 104, 113, 116, 117, 118, 123, 126, 133 | E10 (1) | 60 s / 60 s | YES | - | yes |
| S03.whole_window_off | 1068 | 53 | 12, 14, 19, 32, 43, 71 | 87, 100, 104, 113, 116, 117, 118, 123, 133 | N3a (1) | 60 s / 60 s | YES | - | yes |

Notes, each with its source:
- 9 of the 9 register names are built on 21 Jul.
- The register rows were written for prod_COIN_C1_v1.py; the edition in force is prod_COIN_C1_v2.py (V23).
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 75 to 105)

- Part 2's headings: **Inputs** line 77; **Outputs** line 87.
- Producers it needs in a day build (V23 column needs, read from their built parts): C13,C13@-1.
- Producer code its edition names (grep of code/prod_COIN_C1_v2.py): prod_C13_v1 (NOT the edition in force: prod_C13_v2.py); prod_C13_v2 (the edition in force); prod_COIN_C1_v1 (NOT the edition in force: prod_COIN_C1_v2.py).
- Its driver ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/prod_COIN_C1_v2.py (sha16 on disk b23a4dc5fcb64638) names: prod_C13_v1 (NOT the edition in force: prod_C13_v2.py); prod_C13_v2 (the edition in force); prod_COIN_C1_v1 (NOT the edition in force: prod_COIN_C1_v2.py); prod_COIN_C1_v2 (the edition in force).
- Code of code/ it imports: prod_COIN_C1_v1.py 2b552f127b0c4f3c.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/COIN_C1.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 7030 | - |
| driver | prod_COIN_C1_v2.py | b23a4dc5fcb64638 |
| driver | day_build_v30.py | 8ffa5df3558da5a6 |
| edition | prod_COIN_C1_v2.py | b23a4dc5fcb64638 |
| settings | - | - |
| links | links_COIN_C1_7030_r2 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 75 to 105)

- Part 2's output lines: **Outputs** line 87.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): COIN_C1.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/COIN_C1.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/COIN_C1.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/COIN_C1.manifest.tsv of each day folder: 648,000 rows, 9 names, 50 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721; 622,080 rows, 9 names, 48 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming COIN_C1: 78, 174, 261, 331, 409, 589, 590, 712.

## 5. How it is computed (card part 3, lines 106 to 134)

- Part 3's headings: **Source.** line 108; **Processing.** line 110; **OPEN choices** line 128.
- In the code: 8 lines marked '# M:' (8 different names) in code/prod_COIN_C1_v2.py (grep).
- Lines of the card holding the word OPEN: 6, 113, 114, 115, 122, 128, 129, 130, 131, 132, 133.

## 6. Edge cases (card part 4, lines 135 to 182; registers/EDGES_COIN_C1_V1.tsv 90dba79f5d35beca)

- 34 cases in EDGES_COIN_C1_V1.tsv: 16 shared input cases (N ids) and 18 own cases (E ids).
- Part 4's headings: **Shared: the input cases of a producer built on another (C13's S05), with C1's an** line 139; **COIN_C1's own cases.** line 160.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 183 to 217)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 187 | "each case planted as real files (code/plant_CO1_v1.py, a new folder per run on the SSD, $HOME/mnt/WDBLACK/judge_scratch/plants_COIN_C1_r1), run through prod_COIN_C1_v1.py on C13's rows of the planted " |
| T2 Two readings | 188 | "each case through the independent reading code/oracle_COIN_C1_v1.py (written from this card, never from the producer), before building: edges_check_v14.py --producer COIN_C1 --tag COIN_C1 --card ../re" |
| Breaks | 189 | "one rule of the producer changed in memory (the window's first minute, the coverage floor, the rounding, the order of the reasons), over the T1 plants / every break fails" |
| T3 Real day | 190 | "20260917, 3 coins (BTC, ETH and the roster's last coin), every setting and its variants at every minute end, on the runner / every value equals the independent reading run on C13's rows of the day (or" |
| T4 Stamps and empties | 191 | "every value of the day / the 8 stamps filled; empty never 0; known_at never after as_of; the stamper refuses a value beside a reason and a known_at after as_of" |
| T5 Same bytes | 192 | "day() of 20260917 run twice / the same hash" |
| T6 Levels | 193 | "from T3 / the scale written into part 1 (a later edition, through LEVELS)" |
| T2 | 199 | "edges_check_v14.py --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES COIN_C1: 34 cases, 3 settings: PASS (0.5 s)" |
| T1 | 200 | "T1 COIN_C1: 34 cases planted (8.5 s) and run through prod_COIN_C1_v1 from EDGES_COIN_C1_V1.tsv: PASS (14.4 s)" |
| Breaks | 201 | "window_start (each window one close longer): FAIL, caught (9 differences in 5 cases); cov_floor (61 of 120, 9 of 15): caught (6 in 3); round_half_even: caught (1 in 1, E7 0.000062); reason_order (SHOR" |
| T3 | 202 | "20260917, BTC, ETH, PENGU: S01 to S03 and their two variants at 1,440 minute ends each (27 series): 0 differences against oracle_COIN_C1_v1.day_rows on C13's rows; no value empty; the middle values S0" |
| T4 | 203 | "622,080 rows stamped, 0 faults; the stamper refused 2 of 2 planted faults: PASS" |
| T5 | 204 | "day() on C13's rows and day() with no inputs (C13 inside): 0df79375956872e7 twice: SAME, PASS" |
| T3 rows text (every line after the banne | 211 | "20 Jul: 1613b514b2739be7 SAME; 17 Sep: b68e9e20449f3200 SAME (no 16 Sep part: C13 of 16 Sep computed by rule 16d)" |
| T4 stamps | 212 | "20 Jul 648,000 rows, 17 Sep 622,080 rows stamped, 0 faults; the stamper refused 2 of 2 planted faults: PASS" |
| T5 same bytes | 213 | "day() twice: 20 Jul d32e8a0eea616b25 twice, 17 Sep 47242ba46a790ea5 twice: SAME. Rows digest EQUAL to edition 1's computed the old way: 20 Jul 7089fdd44a12c2b3, 17 Sep cff50fbf79d3938f (job 6862, 6863" |
| Breaks of rule 16 (20 Jul) | 214 | "the coins in the file's order (alphabetical): the rows text stays the same but the rows digest differs: CAUGHT; value read as float: CAUGHT; D's part given as D-1: REFUSED (rule 16a): CAUGHT" |
| T1 and T2 | 216 | "edition 1's day() is imported unchanged: its T1 cases run the same code; T1 again and T2 (edges_check_v14 --card on this card) by runner job, results in hb/DB2.txt" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 188, 199 |
| code/oracle_COIN_C1_v1.py | 83067bf0b30672d0 | 188, 190 |
| code/plant_CO1_v1.py | f6d03c355c13d408 | 187 |
| code/prod_COIN_C1_v1.py | 2b552f127b0c4f3c | 187 |
| code/prove_COIN_C1_v1.py | c12632500a23da53 | 187 |
| work_CO1/JOB5047.log | NOT FOUND under ${DATA_DRIVE}/judge_scratch | 195 |
| work_DB2/opt/coinc1c3_ | a name pattern in the card (the text goes on with '<'), not one file | 207 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 5047 | orch1_20260817/runner/Q_JUDGE/logs/5047_judge_COIN_C1_t1_breaks_t3.log; orch1_20260817/runner/Q_JUDGE/logs/5047_judge_COIN_C1_t1_breaks_t3.status | 195 |
| 5052 | orch1_20260817/runner/Q_JUDGE/logs/5052_judge_COIN_C3_t1_breaks_t3.status; orch1_20260817/runner/Q_JUDGE/logs/5052_judge_COIN_C3_t1_breaks_t3.log | 202 |
| 6862 | orch1_20260817/runner/Q_HEAVY/logs/6862_judge_DB2_opt_COINC1C3_v2_20260720.log; orch1_20260817/runner/Q_HEAVY/logs/6862_judge_DB2_opt_COINC1C3_v2_20260720.status | 207, 213 |
| 6863 | orch1_20260817/runner/Q_V2/logs/6863_judge_DB2_opt_COINC1C3_v2_20260917.status; orch1_20260817/runner/Q_V2/logs/6863_judge_DB2_opt_COINC1C3_v2_20260917.log | 207, 213 |

Heartbeat lines named: hb/DB2.txt.

## 8. Interfaces: who reads COIN_C1, and how

| reader | what it reads | how | source |
|---|---|---|---|
| COIN_C10 (prod_COIN_C10_v3.py) | the code of prod_COIN_C1_v1 (an import) | drive_fid_COIN_C10_v2.py imports prod_COIN_C1_v1: NOT the edition in force (prod_COIN_C1_v2.py); which of its functions it calls is not checked here |  grep of drive_fid_COIN_C10_v2.py |
| PREP_TC4 (prod_TRUTH_COPIES_v2.py) | the code of prod_COIN_C1_v1 (an import) | prod_TRUTH_COPIES_v2.py imports prod_COIN_C1_v1: NOT the edition in force (prod_COIN_C1_v2.py); which of its functions it calls is not checked here |  grep of prod_TRUTH_COPIES_v2.py |
| PREP_TCC1B (prod_COIN_C1B_v1.py) | the code of prod_COIN_C1_v1 (an import) | prod_COIN_C1B_v1.py imports prod_COIN_C1_v1: NOT the edition in force (prod_COIN_C1_v2.py); which of its functions it calls is not checked here |  grep of prod_COIN_C1B_v1.py |
| PREP_TCC1B (prod_COIN_C1B_v1.py) | the code of prod_COIN_C1_v1 (an import) | rows_TCin_v1.py imports prod_COIN_C1_v1: NOT the edition in force (prod_COIN_C1_v2.py); which of its functions it calls is not checked here |  grep of rows_TCin_v1.py |
| PREP_TCC1C3 (prod_COIN_C3_v1.py) | the code of prod_COIN_C1_v1 (an import) | prod_COIN_C3_v1.py imports prod_COIN_C1_v1: NOT the edition in force (prod_COIN_C1_v2.py); which of its functions it calls is not checked here |  grep of prod_COIN_C3_v1.py |
| PREP_TCC1C3 (prod_COIN_C3_v1.py) | the code of prod_COIN_C1_v1 (an import) | rows_TCin_v1.py imports prod_COIN_C1_v1: NOT the edition in force (prod_COIN_C1_v2.py); which of its functions it calls is not checked here |  grep of rows_TCin_v1.py |
| COIN_C3 (prod_COIN_C3_v2.py) | COIN_C1's built part | handed in by the day build | V23 row COIN_C3, column needs: COIN_C1 |
| COIN_C1B (prod_COIN_C1B_v2.py) | COIN_C1's built part | handed in by the day build | V23 row COIN_C1B, column needs: COIN_C1 |
| FIFTHS (prod_FIFTHS_v6.py) | COIN_C1's built part | handed in by the day build | V23 row FIFTHS, column needs: COIN_C1 |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- Name only, no import line (a docstring, a comment or a string; nothing read through it): the edition or driver of COIN_C1B, COIN_C3 names prod_COIN_C1_v1, prod_COIN_C1_v2.
- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming COIN_C1: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading COIN_C1's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). COIN_C1's driver: code/prod_COIN_C1_v2.py b23a4dc5fcb64638, arguments 'part_D=@C13:0 part_Dm1=@C13:-1 workers=8 digest=prove_COIN_C1_v1', packs style parts, MEM 2,500 MB (V23 row COIN_C1).
- The editions of COIN_C1 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_COIN_C1_v1.py | 2b552f127b0c4f3c | 2026-10-05T02:34:46Z | older |
| code/prod_COIN_C1_v2.py | b23a4dc5fcb64638 | 2026-10-05T20:13:27Z | in force (V23) |

- The days, from each day folder's parts/COIN_C1.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | COIN_C1.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_COIN_C1_v2.py | 648,000 | 50 | c4d86da10d8f3e59 | 3504112690b82e50 | NO_T5 | 2026-10-05T23:56:48Z | yes |
| 20260707 | 20260707_r3 | prod_COIN_C1_v2.py | 648,000 | 50 | c6ab6ac84a46e104 | 192f32eea939487c | NO_T5 | 2026-10-05T23:57:10Z | yes |
| 20260708 | 20260708_r3 | prod_COIN_C1_v2.py | 648,000 | 50 | 6a2ed39933ffe4a8 | ba7a8487daaa839f | NO_T5 | 2026-10-05T23:58:42Z | yes |
| 20260709 | 20260709_r3 | prod_COIN_C1_v2.py | 648,000 | 50 | 183321fc4338a02a | d8f7d12f3c15ef85 | NO_T5 | 2026-10-05T23:59:17Z | yes |
| 20260710 | 20260710_r3 | prod_COIN_C1_v2.py | 648,000 | 50 | 0c8505adc2749a52 | 269a3406e17a15fe | NO_T5 | 2026-10-05T23:59:59Z | yes |
| 20260711 | 20260711_r3 | prod_COIN_C1_v2.py | 648,000 | 50 | e245697d91b77b33 | 252d3451419d400c | NO_T5 | 2026-10-06T00:00:13Z | yes |
| 20260712 | 20260712_r3 | prod_COIN_C1_v2.py | 648,000 | 50 | fa40246b7b18a1f1 | 00062320f36db524 | NO_T5 | 2026-10-06T00:00:32Z | yes |
| 20260713 | 20260713_r3 | prod_COIN_C1_v2.py | 648,000 | 50 | b2b02483da8ce895 | 51327494ab65b3a9 | NO_T5 | 2026-10-06T00:00:58Z | yes |
| 20260714 | 20260714_r3 | prod_COIN_C1_v2.py | 648,000 | 50 | 8138a17dce1a9318 | 70cabdf5c3eca0c1 | NO_T5 | 2026-10-06T00:01:25Z | yes |
| 20260715 | 20260715_r3 | prod_COIN_C1_v2.py | 648,000 | 50 | d0dbdc22333e37c3 | 09872fee76017976 | NO_T5 | 2026-10-06T00:01:49Z | yes |
| 20260716 | 20260716_r3 | prod_COIN_C1_v2.py | 648,000 | 50 | 92060490370f40c3 | e534da9d856e864b | NO_T5 | 2026-10-06T00:02:13Z | yes |
| 20260717 | 20260717_r3 | prod_COIN_C1_v2.py | 648,000 | 50 | db150b710bf4f7fd | de0846d678b77a53 | NO_T5 | 2026-10-06T00:02:43Z | yes |
| 20260718 | 20260718_r3 | prod_COIN_C1_v2.py | 648,000 | 50 | db7e9ad7241963d9 | c3f9ce098549978b | NO_T5 | 2026-10-06T00:03:03Z | yes |
| 20260719 | 20260719_r3 | prod_COIN_C1_v2.py | 648,000 | 50 | 2c5ae63488febeb5 | 6ddcd0bd1e1a7311 | NO_T5 | 2026-10-06T00:03:18Z | yes |
| 20260720 | 20260720_r3 | prod_COIN_C1_v2.py | 648,000 | 50 | ad8f27c841cbbad8 | 7089fdd44a12c2b3 | NO_T5 | 2026-10-06T00:21:06Z | yes |
| 20260721 | 20260721_r5 | prod_COIN_C1_v2.py | 648,000 | 50 | 7aa032c88d8a7a29 | 74459121d771c59d | NO_T5 | 2026-10-06T00:37:05Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_COIN_C1_v1.py | 622,080 | 48 | 6cd45a5c2781f59b | 0df79375956872e7 | EQUAL | 2026-10-05T07:05:11Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. COIN_C1's baseline rows (what the push check will read)

The rows COIN_C1 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| COIN_C1 architecture V1 | registers/ARCH_COIN_C1_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | COIN_C1's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing COIN_C1 | the registers it names | - | - |
| COIN_C1 card V3 | registers/CARD_COIN_C1_V3.md | 8487ccf39d8731cc | 2026-10-05T20:45:39Z | T2 (edges_check_v14 --card) | card part 5 | COIN_C1's definition, five parts | before reading or changing COIN_C1 | - | - | - |
| COIN_C1 settings V1 | registers/SETTINGS_COIN_C1_V1.tsv | fb358e48f420e53a | 2026-10-05T01:50:42Z | T1, T2 | card part 5 | the settings as data | read by the tests | - | - | - |
| COIN_C1 edges V1 | registers/EDGES_COIN_C1_V1.tsv | 90dba79f5d35beca | 2026-10-05T02:19:32Z | T2 | card part 5 | the 34 edge cases as data | T1 and T2 | - | - | - |
| COIN_C1 oracle_COIN_C1_v1.py | code/oracle_COIN_C1_v1.py | 83067bf0b30672d0 | 2026-10-05T02:19:32Z | named in card part 5 | card part 5, lines 188, 190 | oracle_COIN_C1_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test), T2 and T3: THE INDEPENDENT READING OF COIN | the tests of card part 5 | - | - | - |
| COIN_C1 prod_COIN_C1_v1.py | code/prod_COIN_C1_v1.py | 2b552f127b0c4f3c | 2026-10-05T02:34:46Z | - | - | prod_COIN_C1_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF COIN_C1 coin_dial, C1a (S01 | history; never for a new build | - | - | - |
| COIN_C1 prod_COIN_C1_v2.py | code/prod_COIN_C1_v2.py | b23a4dc5fcb64638 | 2026-10-05T20:13:27Z | T1 to T5 (card part 5) | card part 5, lines 183 on | prod_COIN_C1_v2.py (DB2 for the JUDGE, board 4g, 5 Oct 2026). PAPER F258. COIN_C1 coin_dial, EDITION 2: edition 1 (prod_ | the edition in force (L0B_EDITIONS_V23) | - | - | prod_COIN_C1_v1 |
| COIN_C1 prove_COIN_C1_v1.py | code/prove_COIN_C1_v1.py | c12632500a23da53 | 2026-10-05T02:34:46Z | named in card part 5 | card part 5, lines 187 | prove_COIN_C1_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test) of COIN_C1 (C1a): a copy of prove_C13_v2.py  | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/prod_COIN_C1_v2.py b23a4dc5fcb64638.
The shared pieces it runs on get their rows in the unit's SHARED table: none; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of COIN_C1 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 145 (2026-10-07T14:00:19Z, INSTALL): prod_COIN_C1_v5.py 4d5813bbdd5a735e; driver ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/prod_COIN_C1_v5.py 4d5813bbdd5a735e; card CARD_COIN_C1_V6.md 92d128e0a4abb2b3; status IN.

### 11a. Every installed row of COIN_C1, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 35 | 2026-10-07T00:39:53Z | SEED | prod_COIN_C1_v4.py | 5fa4f8e00977a7b8 | prod_COIN_C1_v4.py | 5fa4f8e00977a7b8 | CARD_COIN_C1_V5.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V14: cut of prod_COIN_C1_v1.py (CARD_COIN_C1_V3.md 8487ccf39d8731cc: inputs read from their built parts, rows byte for byte the same: jobs 6862, 6863, 6876); B20 any-day driver, in place (C13 v1 of D-1 and D inside) E1R V18: digest=digest_rows_v1 (FOR E1R 21:52:59Z (M): no producer import; equal to  ... |
| 145 | 2026-10-07T14:00:19Z | INSTALL | prod_COIN_C1_v5.py | 4d5813bbdd5a735e | prod_COIN_C1_v5.py | 4d5813bbdd5a735e | CARD_COIN_C1_V6.md | IN | INSTALL PASS COIN_C1 prod_COIN_C1_v5.py 4d5813bbdd5a735e jobs 9102; card CARD_COIN_C1_V6.md 92d128e0a4abb2b3 | EDITIONS edition (CLK, 7 Oct 2026): prod_COIN_C1_v5 = v4 reading the parts of every installed edition of C13 (CARD CARD_COIN_C1_V6.md); T5 job 9102 on C13 v3's parts: 20 Jul 0171b40bd3083748, the final byte for byte; the edition before: V14: cut of prod_COIN_C1_v1.py (CARD_COIN_C1_V3.md 8487ccf39d87 ... |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_COIN_C1_v1.py | 2b552f127b0c4f3c | never | prod_COIN_C1_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF COIN_C1 coin_dial, C1a (S01 c1_dial_2h, |
| prod_COIN_C1_v2.py | b23a4dc5fcb64638 | never | prod_COIN_C1_v2.py (DB2 for the JUDGE, board 4g, 5 Oct 2026). PAPER F258. COIN_C1 coin_dial, EDITION 2: edition 1 (prod_COIN_C1_v1.py |
| prod_COIN_C1_v3.py | 104644d81e9bed5f | never | prod_COIN_C1_v3.py EDITION 3 (E1R for the JUDGE, 6 Oct 2026, PAPER F258; FOR ALL 21:41:50Z THE IMPORT FIX SPLIT, FOR E1R 21:42:06Z): IMPORT-ONLY edition = |
| prod_COIN_C1_v4.py | 5fa4f8e00977a7b8 | 35 | prod_COIN_C1_v4.py EDITION 4 (E1R for the JUDGE, 6 Oct 2026, PAPER F258; FOR ALL 21:41:50Z THE IMPORT FIX SPLIT, FOR E1R 21:42:06Z): IMPORT-ONLY edition = |
| prod_COIN_C1_v5.py | 4d5813bbdd5a735e | 145 | prod_COIN_C1_v5.py EDITION 5 (CLK for the JUDGE, 7 Oct 2026 14:0xZ, PAPER F258; FOR CLK 13:48:05Z: C13 v3 installed, row 94, its parts refused by the |

A new edition of COIN_C1 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
