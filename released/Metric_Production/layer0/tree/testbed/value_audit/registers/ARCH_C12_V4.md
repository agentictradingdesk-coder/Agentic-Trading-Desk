# C12 impulse_pullback: the architecture document (edition 4)

Edition 4 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_C12_V3.md bef45aa8146194a1 with ONLY section 11 added (every edition of C12, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.


**Edition 2 of this document (ARC, 6 Oct 2026, FOR ARC 21:52:59Z, E1R (N) 21:49:49Z).** It names the edition of the rebuild of 20 and 21 Jul in section 0: code/prod_C12_v3.py f0138edb15d9f820 (edition 1 of this document, registers/ARCH_C12_V1.md ba5a229f4af2203b, named prod_C12_v2.py 88c8ec8e7a8b5eb8). Sections 1 to 10 below are edition 1's text unchanged: their card line numbers point to the card edition 1 named, not to registers/CARD_C12_V4.md; re-pointing them to this card is the next edition of this document (a gap, written). As implemented on 6 Oct 2026.

**Edition 3 of this document (CLK for the JUDGE, 7 Oct 2026; board spC, SPEED; the owner, 6 Oct 2026: the architecture document is updated whenever a producer is modified).** It names in section 0 the speed edition code/prod_C12_v4.py 2955da51976c9ea4 (edition 2 of this document, registers/ARCH_C12_V2.md b485039a629448ce, named prod_C12_v3.py f0138edb15d9f820), its new module code/pool_budget_v2.py 387efcfaa653891e, the card edition 5 and the driver v4. The method is unchanged except: changes() reads D-1 and D one day and one column at a time (ch[1:] |= c[1:] != c[:-1] per column; the boundary row compared at the common scale with Python integers) and returns their concatenation; day(..., budget_mb) runs the coins through pool_budget_v2.run. Sections 1 to 10 below are edition 1's text unchanged (a gap, written, as in edition 2).

## 0. In force from the speed install (CLK's row file work_CLK/speed/install/ROW_C12_V5.tsv; the edition before: prod_C12_v3.py f0138edb15d9f820)

| piece | file | sha16 |
|---|---|---|
| card (edition 5, 213 lines) | registers/CARD_C12_V5.md | 280a1b7f4998e57e |
| settings | registers/SETTINGS_C12_V3.tsv | 1378d2bf4f85cb14 |
| edge cases | registers/EDGES_C12_V3.tsv | 3c165b338d01aef3 |
| producer | code/prod_C12_v4.py | 2955da51976c9ea4 |
| its coin scheduler | code/pool_budget_v2.py | 387efcfaa653891e |
| the list of its names (15) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 574 to 588 | f0d591017d6df718 |
| day driver | work_CLK/drivers/drive_l0b_C12_v4_day.py | 985747dcc64d6f95 |

Kind basic, needs -, MEM 10300 MB, cores 2.2 (the row; measured by T5 job 8889: peak 9,334 MB on 20 Jul plus 10 percent; cpu 85.5 s over day() 38.1 s). Its pass: the card's line 'INSTALL PASS C12 prod_C12_v4.py 2955da51976c9ea4 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 8926,8889,9015'.

## 1. What it is (card part 1, lines 9 to 47)

| question | card lines |
|---|---|
| What it is | 11 to 12 |
| What it is used for | 13 to 14 |
| How to read it | 15 to 20 |
| Who reads it today, and by what rule | 21 to 28 |
| The five decisions | 29 to 38 |
| The settings | 39 to 45 |
| The scale and the limits | 46 to 47 |

## 2. The metrics: 15 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 81 to 103). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_C12_V2.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/C12.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 574 | 43 | 13, 16, 25, 33 | 76, 88 | E1 E2 E3 E4 E7 E8 E9 E16 E21 E21a E26 E28 E30 E36 E38 E40 E47 E48 E49 E50 E60 E61 E62 E63 E64 E65 E66 E67 E68 E68a E69 E70 E71 E72 E79 (35) | 5 s / 60 s | YES | N.tick_rate_5s | yes |
| S01.quotes_off | 575 | 43 | 13, 16, 25, 33 | 76, 88, 96 | E26 E79 (2) | 5 s / 60 s | YES | - | yes |
| S02 | 576 | 44 | 13, 16, 25, 33 | 76, 88 | E1 E4 E16 E28 E30 E50 E60 E61 E66 E70 E71 E72 E79 (13) | 30 s / 60 s | YES | N.tick_rate_30s | yes |
| S02.quotes_off | 577 | 44 | 13, 16, 25, 33 | 76, 88, 96 | E79 (1) | 30 s / 60 s | YES | - | yes |
| S03 | 578 | none | 13, 39 | 79, 92 | E1 E28 (2) | DROPPED (not built) / NOT IN THE 20 JUL ROWS | NO | - | no |
| S04 | 579 | none | 13, 39 | 79, 92 | E1 E28 (2) | DROPPED (not built) / NOT IN THE 20 JUL ROWS | NO | - | no |
| S05 | 580 | none | 13, 39 | 79, 92 | E1 E28 (2) | DROPPED (not built) / NOT IN THE 20 JUL ROWS | NO | - | no |
| S06 | 581 | none | 13, 39 | 79, 92 | E1 E28 (2) | DROPPED (not built) / NOT IN THE 20 JUL ROWS | NO | - | no |
| S07 | 582 | none | 13, 39 | 79, 92 | E1 E28 (2) | DROPPED (not built) / NOT IN THE 20 JUL ROWS | NO | - | no |
| S08 | 583 | none | 13, 39 | 79, 92 | E1 E28 (2) | DROPPED (not built) / NOT IN THE 20 JUL ROWS | NO | - | no |
| S09 | 584 | none | 13, 39 | 79, 92 | E1 E28 (2) | DROPPED (not built) / NOT IN THE 20 JUL ROWS | NO | - | no |
| S10 | 585 | none | 13, 39 | 79, 92 | E1 E28 (2) | DROPPED (not built) / NOT IN THE 20 JUL ROWS | NO | - | no |
| S11 | 586 | none | 13, 39 | 79, 92 | E1 E28 (2) | DROPPED (not built) / NOT IN THE 20 JUL ROWS | NO | - | no |
| S12 | 587 | none | 13, 39 | 79, 92 | E1 E28 (2) | DROPPED (not built) / NOT IN THE 20 JUL ROWS | NO | - | no |
| S13 | 588 | none | 13, 39 | 79, 92 | E1 E28 (2) | DROPPED (not built) / NOT IN THE 20 JUL ROWS | NO | - | no |

Notes, each with its source:
- 4 of the 15 register names are built on 21 Jul; not built: S03, S04, S05, S06, S07, S08, S09, S10, S11, S12, S13.
- 4 names are ruled to 5, 15 or 30 s but built at 60 s today: S01, S01.quotes_off, S02, S02.quotes_off. They move to their own step after 20 Jul is complete (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100, ruling 3 B).
- 11 names have a ruled clock other than the clock built today: S03, S04, S05, S06, S07, S08, S09, S10, S11, S12, S13 (the register's column clock_why, on each name's row, says why).
- Fifths NO (register column fifths): 11 names: S03, S04, S05, S06, S07, S08, S09, S10, S11, S12, S13.
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): section 4 "C12 impulse_pullback: 11 numbers empty NO_DEFINITION (settings S03 to S13)": #35 "P.impulse_bps" dropped (not named in the card); #36 "P.impulse_dur_s" dropped (not named in the card); #37 "P.impulse_speed_bps_s" dropped (not named in the card); #38 "P.impulse_accel" dropped (not named in the card); #39 "P.impulse_legs" dropped (not named in the card); #40 "P.last_bar_share" dropped (not named in the card); #41 "P.retrace_share" dropped (not named in the card); #42 "P.s_since_extreme" dropped (not named in the card); #43 "Q.best_failed_push_share" dropped (not named in the card); #44 "Q.failed_pushes" dropped (not named in the card); #45 "Q.pullback_share" dropped (not named in the card).

## 3. Inputs (card part 2, lines 48 to 80)

- Part 2's headings: **Inputs** line 50; **Outputs** line 61.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_C12_v2.py): prod_C12_v1 (NOT the edition in force: prod_C12_v2.py); prod_C4_v1 (the edition in force); prod_stamper_v2.
- Its driver work_DB2/drivers_v1/drive_l0b_C12_v2_day.py (sha16 on disk cc87e3cd1d439053) names: prod_C12_v1 (NOT the edition in force: prod_C12_v2.py); prod_C12_v2 (the edition in force).
- Code of code/ it imports: prod_C4_v1.py 9540eb256ac9d200.
- Settings files its code names: SETTINGS_C12_V2.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/C12.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 6102 | - |
| driver | drive_l0b_C12_v2_day.py | cc87e3cd1d439053 |
| driver | day_build_v1.py | 9b5d541bf4ee0dbc |
| edition | prod_C12_v2.py | 88c8ec8e7a8b5eb8 |
| settings | SETTINGS_C12_V2.tsv | 6f097ea99e348e53 |
| marker | book_ticker_v2_20260719 | b1a76e4c47efc0bc |
| marker | book_ticker_v2_20260720 | a528b4c18de6212e |
| marker | book_ticker_v2_20260721 | 09b2a6c4ca82d979 |
| marker | quotes_v2_20260719 | a372d213623b435f |
| marker | quotes_v2_20260720 | 47c15cbddcedc911 |
| marker | quotes_v2_20260721 | 81d7b59c8c5944d3 |
| links | pn_C12_6102 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 48 to 80)

- Part 2's output lines: **Outputs** line 61.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): C12.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/C12.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/C12.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/C12.manifest.tsv of each day folder: 288,000 rows, 4 names, 50 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721; 276,480 rows, 4 names, 48 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming C12: 160, 202, 210, 247, 553.

## 5. How it is computed (card part 3, lines 81 to 103)

- Part 3's headings: **Source.** line 83; **Processing.** line 85; **OPEN choices** line 99.
- In the code: 19 lines marked '# M:' (19 different names) in code/prod_C12_v2.py (grep).
- Lines of the card holding the word OPEN: 99.

## 6. Edge cases (card part 4, lines 104 to 152; registers/EDGES_C12_V2.tsv b348a28fb5a1006d)

- 35 cases in EDGES_C12_V2.tsv: 0 shared input cases (N ids) and 35 own cases (E ids).
- Part 4's headings: **Shared: A1's stream cases, by A1's ids, planted on the book_ticker stream:** line 108; **C12's own cases:** line 133.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 153 to 174)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 157 | "each case planted as real files (plant_Q3_v1.py), run through the producer (prove_C12_v4.py on prod_C12_v2.py; edition 1: prove_C12_v3.py on prod_C12_v1.py) / every exact answer, flag, stated stamp an" |
| T2 Two readings | 158 | "each case through oracle_C12_v4.py (edition 1: oracle_C12_v3.py): edges_check_v14.py --card --selftest / ALL EXPECTATIONS HOLD; EDGES PASS" |
| Breaks | 159 | "one rule changed in memory (the window start, received by, the repeated top, the bad row passed over) / every break fails a case" |
| T3 Real day | 160 | "17 Sep: S01, S02 and the quotes beside, every minute end, for 3 coins, against oracle_C12_v4.real_day on the runner (edition 1: oracle_C12_v3) / equal; every difference explained" |
| T4 Stamps and empties | 161 | "every value through stamp_rows / the 8 stamps filled; empty never 0; known_at never after as_of" |
| T5 Same bytes | 162 | "day() run twice on 17 Sep / the same hash" |
| T6 Levels | 163 | "from T3 / the scale written into part 1 (a later edition)" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 158, 166 |
| code/oracle_C12_v3.py | d5329bd7beacb3a2 | 158 |
| code/oracle_C12_v4.py | 9f35288b9ba17b58 | 158, 165 |
| code/plant_Q3_v1.py | 7642150e5ba76d44 | 157 |
| code/prod_C12_v1.py | cfddc722c57a7ef3 | 157 |
| code/prod_C12_v2.py | 88c8ec8e7a8b5eb8 | 157, 165 |
| code/prove_C12_v3.py | 87340c07d1853898 | 157 |
| code/prove_C12_v4.py | a3e6c51572875fe7 | 157, 165 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 5982 | orch1_20260817/runner/Q_V3/logs/5982_judge_P1A_C12v2_tests.log; orch1_20260817/runner/Q_V3/logs/5982_judge_P1A_C12v2_tests.status | 165 |
| 6001 | orch1_20260817/runner/Q_FAST/logs/6001_judge_l0b_C12.status; orch1_20260817/runner/Q_FAST/logs/6001_judge_l0b_C12.log | 173 |
| 6002 | orch1_20260817/runner/Q_HEAVY/logs/6002_judge_l0b_C12_20260720.status; orch1_20260817/runner/Q_HEAVY/logs/6002_judge_l0b_C12_20260720.log | 173 |

## 8. Interfaces: who reads C12, and how

| reader | what it reads | how | source |
|---|---|---|---|
| FIFTHS (prod_FIFTHS_v6.py) | C12's built part | handed in by the day build | V23 row FIFTHS, column needs: C12 |
| HEALTH (prod_HEALTH_v5.py) | C12's built part | handed in by the day build | V23 row HEALTH, column needs: C12 |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming C12: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading C12's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). C12's driver: work_DB2/drivers_v1/drive_l0b_C12_v2_day.py cc87e3cd1d439053, arguments '{D} {PN}', packs style pn, MEM 19,600 MB (V23 row C12).
- The editions of C12 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_C12_v1.py | cfddc722c57a7ef3 | 2026-10-05T01:25:19Z | older |
| code/prod_C12_v2.py | 88c8ec8e7a8b5eb8 | 2026-10-05T09:17:41Z | in force (V23) |

- The days, from each day folder's parts/C12.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | C12.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_C12_v2.py | 288,000 | 50 | c76f98d469bee4d8 | 71828b9e7a6c3113 | NO_T5 | 2026-10-05T15:42:40Z | yes |
| 20260707 | 20260707_r3 | prod_C12_v2.py | 288,000 | 50 | db985996ef35abb5 | 2c023cd879df7991 | NO_T5 | 2026-10-05T16:03:52Z | yes |
| 20260708 | 20260708_r3 | prod_C12_v2.py | 288,000 | 50 | 720abb943a6e7924 | 0000a8d9fb3350a9 | NO_T5 | 2026-10-05T16:22:41Z | yes |
| 20260709 | 20260709_r3 | prod_C12_v2.py | 288,000 | 50 | 119f2eefa9aa3edc | db1373957916c386 | NO_T5 | 2026-10-05T16:49:23Z | yes |
| 20260710 | 20260710_r3 | prod_C12_v2.py | 288,000 | 50 | 033864e4e6f311ae | 8e342ae753f9a905 | NO_T5 | 2026-10-05T16:57:51Z | yes |
| 20260711 | 20260711_r3 | prod_C12_v2.py | 288,000 | 50 | b2ba2297e8a9f711 | e3df4f794b6c5f79 | NO_T5 | 2026-10-05T16:42:39Z | yes |
| 20260712 | 20260712_r3 | prod_C12_v2.py | 288,000 | 50 | 2488744d224f8225 | 95edef5adcdf84fe | NO_T5 | 2026-10-05T16:18:20Z | yes |
| 20260713 | 20260713_r3 | prod_C12_v2.py | 288,000 | 50 | 6696a805c0b0a1b1 | db1fee87eba63478 | NO_T5 | 2026-10-05T15:54:53Z | yes |
| 20260714 | 20260714_r3 | prod_C12_v2.py | 288,000 | 50 | 2ddba1ee777b87d5 | 5e8a6d872058823d | NO_T5 | 2026-10-05T15:28:23Z | yes |
| 20260715 | 20260715_r3 | prod_C12_v2.py | 288,000 | 50 | 73e8d2ff375da0e8 | 868cf3e9472a1f87 | NO_T5 | 2026-10-05T15:16:41Z | yes |
| 20260716 | 20260716_r3 | prod_C12_v2.py | 288,000 | 50 | 93a2c6ed7b242aaf | 91cc691000ec6af2 | NO_T5 | 2026-10-05T15:01:52Z | yes |
| 20260717 | 20260717_r3 | prod_C12_v2.py | 288,000 | 50 | 01bd465bc9344019 | ed169dd256abf9db | NO_T5 | 2026-10-05T14:25:40Z | yes |
| 20260718 | 20260718_r3 | prod_C12_v2.py | 288,000 | 50 | 77cb5458c469175f | 1f5672509769edcf | NO_T5 | 2026-10-05T14:00:59Z | yes |
| 20260719 | 20260719_r3 | prod_C12_v2.py | 288,000 | 50 | bcac225a0b7daef9 | 159b9a71912b51fd | NO_T5 | 2026-10-05T14:00:15Z | yes |
| 20260720 | 20260720_r3 | prod_C12_v2.py | 288,000 | 50 | 0b7629e4ddfb4ddb | 8990437691f91eef | NO_T5 | 2026-10-05T09:37:13Z | yes |
| 20260721 | 20260721_r5 | prod_C12_v2.py | 288,000 | 50 | 9f8161b1e7624f3f | 125c54f48bbb64c5 | NO_T5 | 2026-10-05T10:26:00Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_C12_v2.py | 276,480 | 48 | 858927a088ed2182 | 392f9a28292c273a | EQUAL | 2026-10-05T09:37:16Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. C12's baseline rows (what the push check will read)

The rows C12 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| C12 architecture V1 | registers/ARCH_C12_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | C12's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing C12 | the registers it names | - | - |
| C12 card V3 | registers/CARD_C12_V3.md | 5053c38aac1e8785 | 2026-10-05T10:10:02Z | T2 (edges_check_v14 --card) | card part 5 | C12's definition, five parts | before reading or changing C12 | - | - | - |
| C12 settings V2 | registers/SETTINGS_C12_V2.tsv | 6f097ea99e348e53 | 2026-10-05T09:16:51Z | T1, T2 | card part 5 | the settings as data | read by code/prod_C12_v2.py | - | - | - |
| C12 edges V2 | registers/EDGES_C12_V2.tsv | b348a28fb5a1006d | 2026-10-05T09:16:51Z | T2 | card part 5 | the 35 edge cases as data | T1 and T2 | - | - | - |
| C12 oracle_C12_v1.py | code/oracle_C12_v1.py | 86669771fa6a1160 | 2026-10-05T01:22:35Z | - | - | oracle_C12_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test), the independent reading of C12 impulse_pullbac | not named by the card in force or V23 | - | - | - |
| C12 oracle_C12_v2.py | code/oracle_C12_v2.py | a9c3814dc03122c6 | 2026-10-05T01:26:25Z | - | - | oracle_C12_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (86669771fa6a1160) + real_day(), the | not named by the card in force or V23 | - | - | - |
| C12 oracle_C12_v3.py | code/oracle_C12_v3.py | d5329bd7beacb3a2 | 2026-10-05T01:26:38Z | named in card part 5 | card part 5, lines 158 | oracle_C12_v3.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = edition 2 (a9c3814dc03122c6) with DAY defined (ed | the tests of card part 5 | - | - | - |
| C12 oracle_C12_v4.py | code/oracle_C12_v4.py | 9f35288b9ba17b58 | 2026-10-05T09:17:41Z | named in card part 5 | card part 5, lines 158, 165 | oracle_C12_v4.py (P1A for the JUDGE, 5 Oct 2026). PAPER F258. EDITION 4 = edition 3 (d5329bd7beacb3a2) for CARD_C12_V2.m | the tests of card part 5 | - | - | - |
| C12 prod_C12_v1.py | code/prod_C12_v1.py | cfddc722c57a7ef3 | 2026-10-05T01:25:19Z | - | - | prod_C12_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C12 impulse_pullback, written f | history; never for a new build | - | - | - |
| C12 prod_C12_v2.py | code/prod_C12_v2.py | 88c8ec8e7a8b5eb8 | 2026-10-05T09:17:41Z | T1 to T5 (card part 5) | card part 5, lines 153 on | prod_C12_v2.py (P1A for the JUDGE, 5 Oct 2026; edition 2 = prod_C12_v1.py cfddc722c57a7ef3 with S03 to S13 dropped by th | the edition in force (L0B_EDITIONS_V23) | - | - | prod_C4_v1 |
| C12 prove_C12_v1.py | code/prove_C12_v1.py | 403b3618f91d5101 | 2026-10-05T01:25:19Z | - | - | prove_C12_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. prove_C4_v1.py (9acf809c2f1bdbe5) for C12 impulse_pullback: pr | not named by the card in force or V23 | - | - | - |
| C12 prove_C12_v2.py | code/prove_C12_v2.py | 92dd8fe26f2a5b4f | 2026-10-05T01:26:57Z | - | - | prove_C12_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (403b3618f91d5101) + --real D: day() run | not named by the card in force or V23 | - | - | - |
| C12 prove_C12_v3.py | code/prove_C12_v3.py | 87340c07d1853898 | 2026-10-05T02:12:50Z | named in card part 5 | card part 5, lines 157 | prove_C12_v3.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = edition 2 (92dd8fe26f2a5b4f) reading the roster th | the tests of card part 5 | - | - | - |
| C12 prove_C12_v4.py | code/prove_C12_v4.py | a3e6c51572875fe7 | 2026-10-05T09:17:41Z | named in card part 5 | card part 5, lines 157, 165 | prove_C12_v4.py (P1A for the JUDGE, 5 Oct 2026). PAPER F258. EDITION 4 = edition 3 (87340c07d1853898) on the producer of | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v1/drive_l0b_C12_v2_day.py cc87e3cd1d439053.
The shared pieces it runs on get their rows in the unit's SHARED table: none; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of C12 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 104 (2026-10-07T13:09:33Z, INSTALL): prod_C12_v4.py 2955da51976c9ea4; driver ${DATA_DRIVE}/judge_scratch/work_CLK/drivers/drive_l0b_C12_v4_day.py 985747dcc64d6f95; card CARD_C12_V5.md 280a1b7f4998e57e; status IN.

### 11a. Every installed row of C12, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 | 2026-10-07T00:39:53Z | SEED | prod_C12_v3.py | f0138edb15d9f820 | drive_l0b_C12_v3_day.py | 2959566be23257e9 | CARD_C12_V4.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | - |
| 104 | 2026-10-07T13:09:33Z | INSTALL | prod_C12_v4.py | 2955da51976c9ea4 | drive_l0b_C12_v4_day.py | 985747dcc64d6f95 | CARD_C12_V5.md | IN | INSTALL PASS C12 prod_C12_v4.py 2955da51976c9ea4 jobs 8926,8889,9015; card CARD_C12_V5.md 280a1b7f4998e57e | SPEED edition (CLK, 7 Oct 2026): prod_C12_v4 = v3 with the same values from less memory (CARD_C12_V5); T5 job 8889: 19 Jul 87cd3987015721a2 and 20 Jul 36d0a94cb5d7b4e6, the finals byte for byte; cpu 70.9 / 85.5 s; the edition before: - |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_C12_v1.py | cfddc722c57a7ef3 | never | prod_C12_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C12 impulse_pullback, written from its card |
| prod_C12_v2.py | 88c8ec8e7a8b5eb8 | never | prod_C12_v2.py (P1A for the JUDGE, 5 Oct 2026; edition 2 = prod_C12_v1.py cfddc722c57a7ef3 with S03 to S13 dropped by the owner's ruling 5 of 5 Oct 2026: SETTINGS_C12_V2.tsv, rule 7 and its two lines gone; S01, S02 and every other line unchanged). PAPER F258. STEP 2 (build): THE PRODUCER OF C12 impu ... |
| prod_C12_v3.py | f0138edb15d9f820 | 21 | prod_C12_v3.py (CLK for the JUDGE, 6 Oct 2026, board p4). PAPER F258. EDITION 3 = edition 2 (prod_C12_v2.py 88c8ec8e7a8b5eb8) + RULE 13 of |
| prod_C12_v4.py | 2955da51976c9ea4 | 104 | prod_C12_v4.py (CLK for the JUDGE, 7 Oct 2026 11:3xZ, DRAFT; FOR CLK 11:05:18Z SPEED: the memory first, the output byte-identical). PAPER F258. |

A new edition of C12 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
