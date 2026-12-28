# D5 liquidity_latch: the architecture document (edition 5)

Edition 5 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_D5_V4.md 75633d649a05b473 with ONLY section 11 added (every edition of D5, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

**Edition 4 of this document (ARC, 7 Oct 2026, the BANNER SCAN).** It names the producer edition prod_D5_v6.py in section 0. Edition 3 of this document (registers/ARCH_D5_V3.md b397aa386daa3220) follows unchanged.

## 0. In force from this install (the reader edition of the BANNER SCAN)

| piece | file | sha16 |
|---|---|---|
| card (edition 6) | registers/CARD_D5_V6.md | 54ebb10481720298 |
| producer | code/prod_D5_v6.py | a09a53ce9f37e842 |
| its edition before (every line but the list) | code/prod_D5_v5.py | 05d4c0c8ed014b3d |

Its pass: job 9130.


ARC for the JUDGE, 6 Oct 2026, PAPER F258. Edition 3 of this document (E1R, 7 Oct 2026, SPEED): section 0 names edition 5 of the producer; every other line is edition 2's (the card's lines 1 to 180 are edition 4's, unchanged). Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.


**Edition 2 of this document (ARC, 6 Oct 2026, board im and ad).** It names the import-only edition code/prod_D5_v4.py 29fe9ba33e368cc8 in section 0 (edition 1 of this document, registers/ARCH_D5_V1.md 6c10a1d55ddfe965, named code/prod_D5_v1.py 6c761f169848bf00). That edition changes only how D5 loads other producers: through code/edition_loader_v1.py; every rule, value and name is the earlier edition's, proven byte-equal on 20 and 21 Jul (job 8646). Sections 1 to 10 below are edition 1's text unchanged; their card line numbers point to the card edition 1 named (a gap, written). As implemented on 6 Oct 2026.

## 0. In force once installed: edition 5, the cut edition (E1R, 7 Oct 2026, board spR, SPEED; job 9024 PASS)

| piece | file | sha16 |
|---|---|---|
| card (edition 5, 203 lines: edition 4 + rule 14) | registers/CARD_D5_V5.md | 1e390999f0600b6d |
| settings | registers/SETTINGS_D5_V1.tsv | 5f112d9711f541e2 |
| edge cases | registers/EDGES_D5_V1.tsv | 66ed2b1d0788a3ad |
| producer (edition 5: rule 14, D2 and D3 from their parts) | code/prod_D5_v5.py | 05d4c0c8ed014b3d |
| the one loader | code/edition_loader_v1.py | 175ef84d1e97c41a |
| the list of its names (2) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 684 to 685 | f0d591017d6df718 |
| day driver (packs style parts: the producer's run_day on the parts of D2 and D3 of D-1 and D) | code/prod_D5_v5.py | 05d4c0c8ed014b3d |

Its pass: the card's line 'INSTALL PASS D5 prod_D5_v5.py 05d4c0c8ed014b3d T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9024' (E1R, 7 Oct 2026, SPEED; edition 4's: 'INSTALL PASS D5 prod_D5_v4.py 29fe9ba33e368cc8 IMPORT FAST PATH PASS jobs 8646'). Needs D2 and D3 (their parts of D).

## 1. What it is (card part 1, lines 5 to 45)

| question | card lines |
|---|---|
| What it is | 7 to 8 |
| What it is used for | 9 to 10 |
| How to read it | 11 to 16 |
| Who reads it today, and by what rule | 17 to 27 |
| The five decisions | 28 to 37 |
| The settings | 38 to 43 |
| The scale and the limits | 44 to 45 |

## 2. The metrics: 2 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 76 to 101). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_D5_V1.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/D5.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 684 | 42 | 9, 21, 22, 23, 24, 32, 34, 36 | 58, 71, 91 | N1a N1b N1c N1d N1e N1f N1g N1h N2 N3a N3b N3c N3d N3e N3f N4a N4b N5 N6 N8 E1 E2 E3 E4 E5 E6 E7 E8 E9 E10 E11 E12 E13 E14 E15 E16 E17 E18 E19 E20 E21 (41) | 60 s / 60 s | NO | liq_latch | yes |
| S01.quotes_off | 685 | 42 | 9, 21, 22, 23, 24, 32, 34, 36 | 52, 53, 58, 71, 91 | E15 (1) | 60 s / 60 s | NO | - | yes |

Notes, each with its source:
- 2 of the 2 register names are built on 21 Jul.
- Fifths NO (register column fifths): 2 names: S01, S01.quotes_off.
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 46 to 75)

- Part 2's headings: **Inputs** line 48; **Outputs** line 58.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_D5_v1.py): prod_D2_v1 (the edition in force); prod_D3_v2 (NOT the edition in force: prod_D3_v3.py); prod_stamper_v2.
- Its driver work_DB2/drivers_v1/drive_l0b_D5_day.py (sha16 on disk 1d2a8d169f6f5850) names: prod_D5_v1 (the edition in force).
- Code of code/ it imports: paths_v1.py e76599a8904cc60c, prod_D2_v1.py cba24c4137322f2b, prod_D3_v2.py 87212b0fca4b0a1c, prod_stamper_v2.py 3dbca3dc161f813a.
- Settings files its code names: SETTINGS_D5_V1.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/D5.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 6098 | - |
| driver | drive_l0b_D5_day.py | 1d2a8d169f6f5850 |
| driver | day_build_v1.py | 9b5d541bf4ee0dbc |
| edition | prod_D5_v1.py | 6c761f169848bf00 |
| settings | SETTINGS_D5_V1.tsv | 5f112d9711f541e2 |
| marker | book_snapshot_25_v1_20260719 | 24d59e98c762204c |
| marker | book_snapshot_25_v1_20260720 | 337c2923dd206c13 |
| marker | book_snapshot_25_v1_20260721 | a58bf2fcdab227f4 |
| marker | quotes_v2_20260719 | a372d213623b435f |
| marker | quotes_v2_20260720 | 47c15cbddcedc911 |
| marker | quotes_v2_20260721 | 81d7b59c8c5944d3 |
| marker | book_ticker_v2_20260719 | b1a76e4c47efc0bc |
| marker | book_ticker_v2_20260720 | a528b4c18de6212e |
| marker | book_ticker_v2_20260721 | 09b2a6c4ca82d979 |
| links | packs_D5_20260721 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 46 to 75)

- Part 2's output lines: **Outputs** line 58.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): D5.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/D5.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/D5.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/D5.manifest.tsv of each day folder: 2,880 rows, 2 names, 1 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721, 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming D5: 166, 201, 253, 563.

## 5. How it is computed (card part 3, lines 76 to 101)

- Part 3's headings: **Source.** line 78; **Processing.** line 80; **OPEN choices** line 95.
- In the code: 20 lines marked '# M:' (20 different names) in code/prod_D5_v1.py (grep).
- Lines of the card holding the word OPEN: 95.

## 6. Edge cases (card part 4, lines 102 to 158; registers/EDGES_D5_V1.tsv 66ed2b1d0788a3ad)

- 41 cases in EDGES_D5_V1.tsv: 20 shared input cases (N ids) and 21 own cases (E ids).
- Part 4's headings: **Shared with every producer built on another (the N cases):** line 106; **D5's own cases (every boundary of part 3):** line 133.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 159 to 169)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 | 163 | "every case of part 4 through the producer: its rows built from the plant by code/plant_Q4_v5.py and passed to prod_D5_v1.day(D, inputs) (a case at m) or at(e, inputs) (a fire); the value, the stated s" |
| T2 | 164 | "the independent reading oracle_D5_v1.py (from this card only) gives every hand answer: edges_check_v14.py --producer D5 --tag D5 --card ../registers/CARD_D5_V1.md --selftest prints ALL EXPECTATIONS HO" |
| T3 | 165 | "on 17 Sep 2026 (D-1 16 Sep), on the runner: S01 and its quotes beside at the 1,440 minute ends from prod_D5_v1.day(D) (its inputs from prod_D2_v1 and prod_D3_v2) against oracle_D5_v1.real_day: the lat" |
| T4 | 166 | "every row stamped (the 8 stamps), a value never beside a reason, empty never 0, known_at never after as_of, max_staleness 30 s" |
| T5 | 167 | "day(D) twice: the same sha16" |
| T6 | 168 | "the scale and the limits written into part 1: the share of minutes latched, the longest hold" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 164 |
| code/oracle_D5_v1.py | 236ed0b04f0262b0 | 164 |
| code/plant_Q4_v5.py | e847566868f6fda8 | 163 |

No runner job is named in part 5: the receipt of each result is the card's own part 5 (written by the lane that ran the tests).

## 8. Interfaces: who reads D5, and how

| reader | what it reads | how | source |
|---|---|---|---|
| WORDS (prod_WORDS_v7.py) | D5's built part | handed in by the day build | V23 row WORDS, column needs: D5 |
| HEALTH (prod_HEALTH_v5.py) | D5's built part | handed in by the day build | V23 row HEALTH, column needs: D5 |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming D5: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading D5's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). D5's driver: work_DB2/drivers_v1/drive_l0b_D5_day.py 1d2a8d169f6f5850, arguments '{D}', packs style driver_dir, MEM 20,500 MB (V23 row D5).
- The editions of D5 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_D5_v1.py | 6c761f169848bf00 | 2026-10-05T04:16:12Z | in force (V23) |

- The days, from each day folder's parts/D5.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | D5.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_D5_v1.py | 2,880 | 1 | b77dc0c54ece1a80 | ecd8b192d0cd669e | NO_T5 | 2026-10-05T15:37:17Z | yes |
| 20260707 | 20260707_r3 | prod_D5_v1.py | 2,880 | 1 | f53c5ba0adbb3a5e | bdb2e0056a8c369f | NO_T5 | 2026-10-05T15:55:28Z | yes |
| 20260708 | 20260708_r3 | prod_D5_v1.py | 2,880 | 1 | 4feb59b18a13e7b8 | 5ab415d1ea939110 | NO_T5 | 2026-10-05T16:15:17Z | yes |
| 20260709 | 20260709_r3 | prod_D5_v1.py | 2,880 | 1 | d1a2a48094c42f69 | 4c981400ed513785 | NO_T5 | 2026-10-05T16:39:00Z | yes |
| 20260710 | 20260710_r3 | prod_D5_v1.py | 2,880 | 1 | b474e47237e9be3e | 270bef636faabf28 | NO_T5 | 2026-10-05T16:50:55Z | yes |
| 20260711 | 20260711_r3 | prod_D5_v1.py | 2,880 | 1 | c8fc97f3ed89a229 | e9633137f61fa852 | NO_T5 | 2026-10-05T16:27:38Z | yes |
| 20260712 | 20260712_r3 | prod_D5_v1.py | 2,880 | 1 | c0129f43a2302d43 | fdbbef19d3c2921a | NO_T5 | 2026-10-05T16:05:39Z | yes |
| 20260713 | 20260713_r3 | prod_D5_v1.py | 2,880 | 1 | 71bc586a506a2e1c | 676c595c8fd3e7a4 | NO_T5 | 2026-10-05T15:37:16Z | yes |
| 20260714 | 20260714_r3 | prod_D5_v1.py | 2,880 | 1 | 55a65cae5bdeff82 | d1ad820b6a27b134 | NO_T5 | 2026-10-05T15:21:01Z | yes |
| 20260715 | 20260715_r3 | prod_D5_v1.py | 2,880 | 1 | 08e615dd9f32b995 | f749f8af8e75f9a3 | NO_T5 | 2026-10-05T15:07:24Z | yes |
| 20260716 | 20260716_r3 | prod_D5_v1.py | 2,880 | 1 | 63e3f51db11b353d | 8d3c08f83345eaba | NO_T5 | 2026-10-05T14:54:02Z | yes |
| 20260717 | 20260717_r3 | prod_D5_v1.py | 2,880 | 1 | 913d5606ddf7e6a1 | caf274a9d059e99b | NO_T5 | 2026-10-05T14:18:16Z | yes |
| 20260718 | 20260718_r3 | prod_D5_v1.py | 2,880 | 1 | ed604a196754f397 | fb6f75475002e70a | NO_T5 | 2026-10-05T14:03:50Z | yes |
| 20260719 | 20260719_r3 | prod_D5_v1.py | 2,880 | 1 | 05b3db3fe294fe21 | bca9f16315aae29d | NO_T5 | 2026-10-05T14:01:49Z | yes |
| 20260720 | 20260720_r3 | prod_D5_v1.py | 2,880 | 1 | d7d18c754ad15940 | 59fe154ee5d41744 | NO_T5 | 2026-10-05T07:21:19Z | yes |
| 20260721 | 20260721_r5 | prod_D5_v1.py | 2,880 | 1 | 9927d3225988f07d | 8ec8c7ee81ba8058 | NO_T5 | 2026-10-05T10:25:59Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_D5_v1.py | 2,880 | 1 | 03787ad55811a581 | ba2fca416f9b4e67 | EQUAL | 2026-10-05T06:17:21Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. D5's baseline rows (what the push check will read)

The rows D5 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| D5 architecture V1 | registers/ARCH_D5_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | D5's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing D5 | the registers it names | - | - |
| D5 card V1 | registers/CARD_D5_V1.md | 45ef41c0cb8c3c3b | 2026-10-05T04:02:35Z | T2 (edges_check_v14 --card) | card part 5 | D5's definition, five parts | before reading or changing D5 | - | - | - |
| D5 settings V1 | registers/SETTINGS_D5_V1.tsv | 5f112d9711f541e2 | 2026-10-05T04:11:05Z | T1, T2 | card part 5 | the settings as data | read by code/prod_D5_v1.py | - | - | - |
| D5 edges V1 | registers/EDGES_D5_V1.tsv | 66ed2b1d0788a3ad | 2026-10-05T04:11:05Z | T2 | card part 5 | the 41 edge cases as data | T1 and T2 | - | - | - |
| D5 oracle_D5_v1.py | code/oracle_D5_v1.py | 236ed0b04f0262b0 | 2026-10-05T04:11:05Z | named in card part 5 | card part 5, lines 164 | oracle_D5_v1.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 3 (test), T2 and T3: THE INDEPENDENT READING OF | the tests of card part 5 | - | - | - |
| D5 oracle_D5_v2.py | code/oracle_D5_v2.py | 0c389fcd7e116b69 | 2026-10-05T04:36:44Z | - | - | oracle_D5_v2.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 3 (test), T3. Edition 2 = edition 1 (oracle_D5_ | not named by the card in force or V23 | - | - | - |
| D5 prod_D5_v1.py | code/prod_D5_v1.py | 6c761f169848bf00 | 2026-10-05T04:16:12Z | T1 to T5 (card part 5) | card part 5, lines 159 on | prod_D5_v1.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF D5 liquidity_latch, wr | the edition in force (L0B_EDITIONS_V23) | - | - | paths_v1, prod_D2_v1, prod_D3_v2, prod_stamper_v2 |
| D5 prove_D5_v1.py | code/prove_D5_v1.py | 6fc66e5e93c8bff7 | 2026-10-05T04:16:12Z | - | - | prove_D5_v1.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 3 (test), T1: EVERY EDGE CASE OF D5 THROUGH ITS  | not named by the card in force or V23 | - | - | - |
| D5 prove_D5_v2.py | code/prove_D5_v2.py | 1f0616014d4fb5fa | 2026-10-05T04:18:57Z | - | - | prove_D5_v2.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 3 (test) of D5 on a real day: T3, T4, T5, the nu | not named by the card in force or V23 | - | - | - |
| D5 prove_D5_v3.py | code/prove_D5_v3.py | 18e8b741ebb9d3d8 | 2026-10-05T04:36:44Z | - | - | prove_D5_v3.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. = prove_D5_v2.py (1f0616014d4fb5fa) with the reading | not named by the card in force or V23 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v1/drive_l0b_D5_day.py 1d2a8d169f6f5850.
The shared pieces it runs on get their rows in the unit's SHARED table: code/paths_v1.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of D5 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 160 (2026-10-07T15:56:15Z, INSTALL): prod_D5_v6.py a09a53ce9f37e842; driver ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/prod_D5_v6.py a09a53ce9f37e842; card CARD_D5_V6.md 54ebb10481720298; status IN.

### 11a. Every installed row of D5, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 27 | 2026-10-07T00:39:53Z | SEED | prod_D5_v4.py | 29fe9ba33e368cc8 | drive_l0b_D5_v4_day.py | 031b6b2d8d221353 | CARD_D5_V4.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | - |
| 103 | 2026-10-07T13:08:46Z | INSTALL | prod_D5_v5.py | 05d4c0c8ed014b3d | prod_D5_v5.py | 05d4c0c8ed014b3d | CARD_D5_V5.md | IN | INSTALL PASS D5 prod_D5_v5.py 05d4c0c8ed014b3d jobs 9024; card CARD_D5_V5.md 1e390999f0600b6d | cut of prod_D5_v4.py (CARD_D5_V5.md, rule 14 of prod_D5_v3.py): T5 bodies SAME 20 Jul r7 d59cc7e7f046c5c8 and 19 Jul r6 a7fa3b74eedb27f3 (job 9024); D2 and D3 of D-1 and D from their parts |
| 151 | 2026-10-07T14:13:38Z | INSTALL | prod_D5_v6.py | a09a53ce9f37e842 | prod_D5_v6.py | a09a53ce9f37e842 | CARD_D5_V6.md | IN | INSTALL PASS D5 prod_D5_v6.py a09a53ce9f37e842 jobs 9130; card CARD_D5_V6.md 54ebb10481720298 | cut of prod_D5_v4.py (CARD_D5_V5.md, rule 14 of prod_D5_v3.py): T5 bodies SAME 20 Jul r7 d59cc7e7f046c5c8 and 19 Jul r6 a7fa3b74eedb27f3 (job 9024); D2 and D3 of D-1 and D from their parts |
| 160 | 2026-10-07T15:56:15Z | INSTALL | prod_D5_v6.py | a09a53ce9f37e842 | prod_D5_v6.py | a09a53ce9f37e842 | CARD_D5_V6.md | IN | INSTALL PASS D5 prod_D5_v6.py a09a53ce9f37e842 jobs 9130; card CARD_D5_V6.md 54ebb10481720298 | cut of prod_D5_v4.py (CARD_D5_V5.md, rule 14 of prod_D5_v3.py): T5 bodies SAME 20 Jul r7 d59cc7e7f046c5c8 and 19 Jul r6 a7fa3b74eedb27f3 (job 9024); D2 and D3 of D-1 and D from their parts |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_D5_v1.py | 6c761f169848bf00 | never | prod_D5_v1.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF D5 liquidity_latch, written from its |
| prod_D5_v2.py | 8e1232ca248e7e79 | never | prod_D5_v2.py (DB2 for the JUDGE, OPT (b), 6 Oct 2026). PAPER F258. D5, EDITION 2: edition 1 (prod_D5_v1.py 6c761f169848bf00: its |
| prod_D5_v3.py | 245f264d84f2eec5 | never | prod_D5_v3.py (DB2 for the JUDGE, OPT (b), 6 Oct 2026). PAPER F258. D5, EDITION 3 = edition 2 (prod_D5_v2.py 8e1232ca248e7e79, never |
| prod_D5_v4.py | 29fe9ba33e368cc8 | 27 | prod_D5_v4.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 4 = edition 1 (prod_D5_v1.py 6c761f169848bf00, the edition |
| prod_D5_v5.py | 05d4c0c8ed014b3d | 103 | prod_D5_v5.py (E1R for the JUDGE, 7 Oct 2026, board spR; FOR E1R 12:31:06Z (2), SPEED). PAPER F258. EDITION 5 = prod_D5_v4.py |
| prod_D5_v6.py | a09a53ce9f37e842 | 151, 160 | prod_D5_v6.py EDITION 6 (ARC for the JUDGE, 7 Oct 2026, PAPER F258; FOR ARC 14:00:37Z, the BANNER SCAN: D2 v2 installed, row 147, |

A new edition of D5 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
