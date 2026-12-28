# BOOKLEAN book_lean: the architecture document (edition 3)

Edition 3 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_BOOKLEAN_V2.md d8338b11bb4de918 with ONLY section 11 added (every edition of BOOKLEAN, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.


**Edition 2 of this document (ARC, 6 Oct 2026, board im and ad).** It names the import-only edition code/prod_BOOKLEAN_v4.py 5f23840e89e5cc2f in section 0 (edition 1 of this document, registers/ARCH_BOOKLEAN_V1.md 6f2ab7f15a2d7976, named code/prod_BOOKLEAN_v2.py 503b834aa1488df3). That edition changes only how BOOKLEAN loads other producers: through code/edition_loader_v1.py, the newest passed edition of each; every rule, value and name is the earlier edition's, proven byte-equal on 20 and 21 Jul (job 8636). Sections 1 to 10 below are edition 1's text unchanged; their card line numbers point to the card edition 1 named (the new card adds its edition paragraph after the title, so its lines are shifted; a gap, written). As implemented on 6 Oct 2026.

## 0. In force once installed: the import-only edition (board im, THE FAST PATH; job 8636 PASS)

| piece | file | sha16 |
|---|---|---|
| card (edition 4, 194 lines) | registers/CARD_BOOKLEAN_V4.md | e74c6fc48f061f82 |
| settings | none | - |
| edge cases | registers/EDGES_BOOKLEAN_V1.tsv | 153f5496adfba021 |
| producer | code/prod_BOOKLEAN_v4.py | 5f23840e89e5cc2f |
| its core (own lower edition, imported whole) | code/prod_BOOKLEAN_v3.py | 5c8d09661f7f7d9c |
| the one loader | code/edition_loader_v1.py | 175ef84d1e97c41a |
| the list of its names (2) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 1058 to 1059 | f0d591017d6df718 |
| day driver | work_ARC/im_ed/drivers/drive_db2_BOOKLEAN_anyday_v2.py | 155c158c42bd9ef6 |

Its pass: the card's line 'INSTALL PASS BOOKLEAN prod_BOOKLEAN_v4.py 5f23840e89e5cc2f IMPORT FAST PATH PASS jobs 8636' (work_ARC/imf/R8636.tsv).

## 1. What it is (card part 1, lines 10 to 41)

| question | card lines |
|---|---|
| What it is | 12 to 13 |
| What it is used for | 14 to 15 |
| How to read it | 16 to 20 |
| Who reads it today | 21 to 22 |
| The five decisions | 23 to 32 |
| The settings | 33 to 39 |
| The scale and the limits | 40 to 41 |

## 2. The metrics: 2 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 72 to 92). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_BOOKLEAN_V2.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/BOOKLEAN.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 1058 | 37 | 14, 27, 28, 31 | 52, 79, 80, 82, 88 | E1 E2 E3 E4 E5 E6 E7 N1a N1b N1c N1d N2 N2a N3a N3b N3c N4 N4a N5 N8 E8 E9 E10 E11 E12 E13 E14 E15 (28) | at a fire / at a fire | NO | BOOKLEAN_OUR_WAY | yes |
| S02 | 1059 | 38 | 14, 18 | 52, 79, 80, 81, 88 | E1 E2 E3 E4 E5 E6 E7 N1a N1b N1c N1d N2 N2a N3a N3b N5 E8 E9 E15 (19) | at a fire / at a fire | NO | none: the number S01 is read from (OPEN-2) | yes |

Notes, each with its source:
- 2 of the 2 register names are built on 21 Jul.
- Fifths NO (register column fifths): 2 names: S01, S02.
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): section 6 "The 8 one-of-a-kind numbers (REST_CLASSES_V1 class other, rule O9), never looked at": #50 "COIN (one of a kind) BOOKLEAN_OUR_WAY" kept (card line 8, 37, setting S01).

## 3. Inputs (card part 2, lines 42 to 71)

- Part 2's headings: **Inputs** line 44; **Outputs** line 52.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_BOOKLEAN_v2.py): prod_BOOKLEAN_v1 (NOT the edition in force: prod_BOOKLEAN_v2.py); prod_stamper_v2.
- Its driver work_DB2/drivers_v3/drive_db2_BOOKLEAN_anyday_v1.py (sha16 on disk 2f492d0bf1a1d95a) names: prod_BOOKLEAN_v1 (NOT the edition in force: prod_BOOKLEAN_v2.py); prod_BOOKLEAN_v2 (the edition in force); prod_Y1_v3 (NOT the edition in force: prod_Y1_v4.py).
- Code of code/ it imports: l0b_fire_form_v1.py ddabd763d8519738, prod_BOOKLEAN_v1.py 6a93bf47336a2b71, prod_stamper_v2.py 3dbca3dc161f813a.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/BOOKLEAN.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 6881 | - |
| driver | drive_db2_BOOKLEAN_anyday_v1.py | 2f492d0bf1a1d95a |
| driver | day_build_v25.py | be9535529946ec83 |
| edition | prod_BOOKLEAN_v2.py | 503b834aa1488df3 |
| settings | - | - |
| links | links_BOOKLEAN_6881_r2 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 42 to 71)

- Part 2's output lines: **Outputs** line 52.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): BOOKLEAN.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/BOOKLEAN.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/BOOKLEAN.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/BOOKLEAN.manifest.tsv of each day folder: 230 rows, 2 names, 21 coins on 20260720; 200 rows, 2 names, 23 coins on 20260721; 426 rows, 2 names, 31 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming BOOKLEAN: 107, 183, 214, 219, 270, 310, 408, 612, 613.

## 5. How it is computed (card part 3, lines 72 to 92)

- Part 3's headings: **Source.** line 74; **Processing.** line 76; **Choices no record decides** line 86.
- In the code: 2 lines marked '# M:' (2 different names) in code/prod_BOOKLEAN_v2.py (grep).
- Lines of the card holding the word OPEN: 6, 38, 86, 87, 88, 89.

## 6. Edge cases (card part 4, lines 93 to 144; registers/EDGES_BOOKLEAN_V2.tsv 7d1ac8323e239d0a)

- 28 cases in EDGES_BOOKLEAN_V2.tsv: 13 shared input cases (N ids) and 15 own cases (E ids).
- Part 4's headings: **Shared input cases (BOOKLEAN is built on D2):** line 97; **BOOKLEAN's own cases:** line 117.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 145 to 183)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 149 | "each case planted (code/prove_BOOKLEAN_v1.py: the fire list items as files by plant_Y_v4.py, the d2 items handed in as inputs={'D2': ...}) and run through prod_BOOKLEAN_v1.py: day() and the row of the" |
| T2 Two readings | 150 | "each case through the independent reading code/oracle_BOOKLEAN_v1.py: edges_check_v14.py --card / it equals the hand answer" |
| T3 Real day | 151 | "17 Sep (20260917) and 20 Jul (20260720): every engine CUSUM EXHAUSTION fire of the coins sampled (the 4 with the most fires, and every coin off the roster), against oracle_BOOKLEAN_v1.real(): the fire" |
| T4 Stamps and empties | 152 | "every value of T3 through stamp_rows / the 8 stamps filled; empty never a word; known_at never after as_of" |
| T5 Same bytes | 153 | "the day built twice / the same hash" |
| T6 Levels | 154 | "from T3 / the scale written (part 1)" |
| T2 | 160 | "edges_check_v14.py --producer BOOKLEAN --tag BOOKLEAN --card ../registers/CARD_BOOKLEAN_V1.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES BOOKLEAN: 27 cases, 2 settings: PASS (0.0 s), against o" |
| T1 | 161 | "prove_BOOKLEAN_v1.py (df39e720aed02c73) --root plants_BOOKLEAN_r1: 27 cases planted (3.6 s) and run through prod_BOOKLEAN_v1 (6a93bf47336a2b71) from EDGES_BOOKLEAN_V1.tsv: PASS (4.9 s)" |
| Breaks | 162 | "one process, the break compiled into the module that runs, over all 27 cases (plants_BOOKLEAN_r1_b_<name>): LEAN (rule 6, WITH and AGAINST swapped) 14 failures; ZERO (rule 6, no BALANCED) 2; OFF (rule" |
| T3 | 163 | "20260917 (runner job 6135, rc 0; packs: links to work_FL/packs_Y2v2_5130): day() 2 names, 426 rows = 2 x 213 engine CUSUM EXHAUSTION fires, 54 sources, 84.0 s; the coins HYPE, FIL, ETH, UNI (the most " |
| T4 | 164 | "17 Sep 426 values stamped, 20 Jul 230, 0 stamps wrong; the stamper refused 2 of 2 planted faults on each day: PASS" |
| T5 | 165 | "day(20260917) twice: e720efcab4a216ae and e720efcab4a216ae: SAME (84.0 s and 13.7 s); day(20260720) twice: 8f69b82a9543b6aa and 8f69b82a9543b6aa: SAME (59.2 s and 10.1 s)" |
| T6 | 167 | "not run in this edition" |
| T2 | 173 | "edges_check_v14 --producer BOOKLEAN --tag BOOKLEAN --card ../registers/CARD_BOOKLEAN_V3.md --selftest, job 6666 / in hb/FID.txt and the package return" |
| T1 | 174 | "work_FID/pair_fid_v4.py (4c3166c2f8672e38), job 6636: case E15 through prod_BOOKLEAN_v2 (P1 one fid per row, the planted fire's; P2 the two fires' rows equal but the fid; P3 the flags = join(the produ" |
| T3 20260917 | 176 | "job 6615 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 426 rows equal but the flag, th" |
| T3 20260720 | 177 | "job 6616 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 230 rows equal but the flag, th" |
| T4 20260917 | 178 | "job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files / 426 rows stamped, 0 refused, 0 without a fid: PASS" |
| T4 20260720 | 179 | "job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files / 230 rows stamped, 0 refused, 0 without a fid: PASS" |
| T5 20260917 | 180 | "day() hash in job 6615, against the recorded T5 / e720efcab4a216ae EQUAL (recorded e720efcab4a216ae); the written text 405f9d272e9268aa (the rebuild must give the same text)" |
| T5 20260720 | 181 | "day() hash in job 6616, against the recorded T5 / 8f69b82a9543b6aa EQUAL (recorded 8f69b82a9543b6aa); the written text 8e732d91298b9886 (the rebuild must give the same text)" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 150, 160 |
| code/oracle_BOOKLEAN_v1.py | 27110a2541a40792 | 150, 160 |
| code/pair_fid_v4.py | NOT IN code/ | 174 |
| code/plant_Y_v4.py | d715849629dc40cb | 149 |
| code/prod_BOOKLEAN_v1.py | 6a93bf47336a2b71 | 149 |
| code/prove_BOOKLEAN_v1.py | df39e720aed02c73 | 149, 161 |
| code/t3_fid_v4.py | NOT IN code/ | 176, 177 |
| code/t4_fid_v1.py | NOT IN code/ | 178, 179 |
| work_FID/pair_fid_v4.py | 4c3166c2f8672e38 | 174 |
| work_FID/t3_fid_v4.py | c2a7c0c58c341f06 | 176, 177 |
| work_FID/t4_fid_v1.py | b32c2f67d5eafa11 | 178, 179 |
| work_FL/packs_Y2v2_5130 | DIR | 163 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 6135 | orch1_20260817/runner/Q_JUDGE/logs/6135_judge_P2A_BOOKLEAN_t3_20260917.status; orch1_20260817/runner/Q_JUDGE/logs/6135_judge_P2A_BOOKLEAN_t3_20260917.log | 163, 166 |
| 6136 | orch1_20260817/runner/Q_FAST/logs/6136_judge_P2A_BOOKLEAN_t3_20260720.log; orch1_20260817/runner/Q_FAST/logs/6136_judge_P2A_BOOKLEAN_t3_20260720.status | 163, 166 |
| 6615 | orch1_20260817/runner/Q_JUDGE/logs/6615_judge_FID_t3_BOOKLEAN_20260917.status; orch1_20260817/runner/Q_JUDGE/logs/6615_judge_FID_t3_BOOKLEAN_20260917.log | 176, 180 |
| 6616 | orch1_20260817/runner/Q_JUDGE/logs/6616_judge_FID_t3_BOOKLEAN_20260720.status; orch1_20260817/runner/Q_JUDGE/logs/6616_judge_FID_t3_BOOKLEAN_20260720.log | 177, 181 |
| 6636 | orch1_20260817/runner/Q_V3/logs/6636_judge_FID_t1_pairs.status; orch1_20260817/runner/Q_V3/logs/6636_judge_FID_t1_pairs.log | 174, 175 |
| 6659 | orch1_20260817/runner/Q_BUILD/logs/6659_judge_FID_t3tp_t4.status; orch1_20260817/runner/Q_BUILD/logs/6659_judge_FID_t3tp_t4.log | 178, 179 |
| 6666 | orch1_20260817/runner/Q_HEAVY/logs/6666_judge_FID_t2_cards.status; orch1_20260817/runner/Q_HEAVY/logs/6666_judge_FID_t2_cards.log | 173 |

Heartbeat lines named: hb/FID.txt.

## 8. Interfaces: who reads BOOKLEAN, and how

| reader | what it reads | how | source |
|---|---|---|---|
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming BOOKLEAN: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- No producer edition in force, driver or V23 needs column reads BOOKLEAN: no producer reads it today.
- The engine: no file ARC read records the engine reading BOOKLEAN's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). BOOKLEAN's driver: work_DB2/drivers_v3/drive_db2_BOOKLEAN_anyday_v1.py 2f492d0bf1a1d95a, arguments '{D} - {PK} {J} -', packs style script, MEM 6,100 MB (V23 row BOOKLEAN).
- The editions of BOOKLEAN in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_BOOKLEAN_v1.py | 6a93bf47336a2b71 | 2026-10-05T10:19:06Z | older |
| code/prod_BOOKLEAN_v2.py | 503b834aa1488df3 | 2026-10-05T13:22:14Z | in force (V23) |

- The days, from each day folder's parts/BOOKLEAN.manifest.tsv (read 2026-10-06T10:35:56Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | BOOKLEAN.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | not built | - | - | - | - | - | - | yes |
| 20260707 | 20260707_r3 | not built | - | - | - | - | - | - | yes |
| 20260708 | 20260708_r3 | not built | - | - | - | - | - | - | yes |
| 20260709 | 20260709_r3 | not built | - | - | - | - | - | - | yes |
| 20260710 | 20260710_r3 | not built | - | - | - | - | - | - | yes |
| 20260711 | 20260711_r3 | not built | - | - | - | - | - | - | yes |
| 20260712 | 20260712_r3 | not built | - | - | - | - | - | - | yes |
| 20260713 | 20260713_r3 | not built | - | - | - | - | - | - | yes |
| 20260714 | 20260714_r3 | not built | - | - | - | - | - | - | yes |
| 20260715 | 20260715_r3 | not built | - | - | - | - | - | - | yes |
| 20260716 | 20260716_r3 | not built | - | - | - | - | - | - | yes |
| 20260717 | 20260717_r3 | not built | - | - | - | - | - | - | yes |
| 20260718 | 20260718_r3 | not built | - | - | - | - | - | - | yes |
| 20260719 | 20260719_r3 | not built | - | - | - | - | - | - | yes |
| 20260720 | 20260720_r3 | prod_BOOKLEAN_v2.py | 230 | 21 | ba61a765f4a06d94 | 8f69b82a9543b6aa | EQUAL | 2026-10-05T14:35:21Z | yes |
| 20260721 | 20260721_r5 | prod_BOOKLEAN_v2.py | 200 | 23 | 749c0ee908f60a99 | 7327df0d679402f9 | NO_T5 | 2026-10-05T21:11:41Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_BOOKLEAN_v2.py | 426 | 31 | aaa486ed0416dcac | e720efcab4a216ae | EQUAL | 2026-10-05T14:33:37Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. BOOKLEAN's baseline rows (what the push check will read)

The rows BOOKLEAN gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| BOOKLEAN architecture V1 | registers/ARCH_BOOKLEAN_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | BOOKLEAN's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing BOOKLEAN | the registers it names | - | - |
| BOOKLEAN card V3 | registers/CARD_BOOKLEAN_V3.md | b0e83e3c4280e5bf | 2026-10-05T14:23:49Z | T2 (edges_check_v14 --card) | card part 5 | BOOKLEAN's definition, five parts | before reading or changing BOOKLEAN | - | - | - |
| BOOKLEAN settings V1 | registers/SETTINGS_BOOKLEAN_V1.tsv | a5645a2fcf545ce2 | 2026-10-05T10:08:56Z | T1, T2 | card part 5 | the settings as data | read by the tests | - | - | - |
| BOOKLEAN edges V2 | registers/EDGES_BOOKLEAN_V2.tsv | 7d1ac8323e239d0a | 2026-10-05T13:47:54Z | T2 | card part 5 | the 28 edge cases as data | T1 and T2 | - | - | - |
| BOOKLEAN oracle_BOOKLEAN_v1.py | code/oracle_BOOKLEAN_v1.py | 27110a2541a40792 | 2026-10-05T10:17:24Z | named in card part 5 | card part 5, lines 150, 160 | oracle_BOOKLEAN_v1.py (P2A, the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test): THE INDEPENDENT READING OF BOOKLEAN  | the tests of card part 5 | - | - | - |
| BOOKLEAN prod_BOOKLEAN_v1.py | code/prod_BOOKLEAN_v1.py | 6a93bf47336a2b71 | 2026-10-05T10:19:06Z | - | - | prod_BOOKLEAN_v1.py (P2A, the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF BOOKLEAN book_lean, w | history; never for a new build | - | - | - |
| BOOKLEAN prod_BOOKLEAN_v2.py | code/prod_BOOKLEAN_v2.py | 503b834aa1488df3 | 2026-10-05T13:22:14Z | T1 to T5 (card part 5) | card part 5, lines 145 on | prod_BOOKLEAN_v2.py (FID, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_BOOKLEAN_v1.py 6a93bf4733 | the edition in force (L0B_EDITIONS_V23) | - | - | l0b_fire_form_v1, prod_BOOKLEAN_v1, prod_stamper_v2 |
| BOOKLEAN prove_BOOKLEAN_v1.py | code/prove_BOOKLEAN_v1.py | df39e720aed02c73 | 2026-10-05T10:25:39Z | named in card part 5 | card part 5, lines 149, 161 | prove_BOOKLEAN_v1.py (P2A, the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test) OF BOOKLEAN book_lean; the form of pro | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v3/drive_db2_BOOKLEAN_anyday_v1.py 2f492d0bf1a1d95a; work_FID/pair_fid_v4.py 4c3166c2f8672e38; work_FID/t3_fid_v4.py c2a7c0c58c341f06; work_FID/t4_fid_v1.py b32c2f67d5eafa11.
The shared pieces it runs on get their rows in the unit's SHARED table: code/l0b_fire_form_v1.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of BOOKLEAN (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 92 (2026-10-07T12:58:35Z, INSTALL): prod_BOOKLEAN_v4.py 5f23840e89e5cc2f; driver ${DATA_DRIVE}/judge_scratch/work_A1E/speed/y/drive_db2_BOOKLEAN_anyday_v3.py 4d44aaa69c481021; card CARD_BOOKLEAN_V4.md e74c6fc48f061f82; status IN.

### 11a. Every installed row of BOOKLEAN, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 45 | 2026-10-07T00:39:53Z | SEED | prod_BOOKLEAN_v4.py | 5f23840e89e5cc2f | drive_db2_BOOKLEAN_anyday_v2.py | 155c158c42bd9ef6 | CARD_BOOKLEAN_V4.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V7: its packs: links of packs_l0b D-1 to D+1 (FID used P2A's packs_BL_l0b_<D>); its FIDMAP file in work_DB2/drivers_v3 |
| 92 | 2026-10-07T12:58:35Z | INSTALL | prod_BOOKLEAN_v4.py | 5f23840e89e5cc2f | drive_db2_BOOKLEAN_anyday_v3.py | 4d44aaa69c481021 | CARD_BOOKLEAN_V4.md | IN | INSTALL PASS BOOKLEAN prod_BOOKLEAN_v4.py 5f23840e89e5cc2f jobs 8636; card CARD_BOOKLEAN_V4.md e74c6fc48f061f82 | A1E SPEED: 21 Jul r7 was 52.9 s, cpu 29.9, peak 5,831 MB; job 8912: 30.3 s, cpu 14.4, peak 6,435 MB; T5 bodies EQUAL 20 Jul r7 bfadddf6905b9ad3, 21 Jul r7 858d41fe3952cc92 |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_BOOKLEAN_v1.py | 6a93bf47336a2b71 | never | prod_BOOKLEAN_v1.py (P2A, the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF BOOKLEAN book_lean, written from its card |
| prod_BOOKLEAN_v2.py | 503b834aa1488df3 | never | prod_BOOKLEAN_v2.py (FID, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_BOOKLEAN_v1.py 6a93bf47336a2b71, imported |
| prod_BOOKLEAN_v3.py | 5c8d09661f7f7d9c | never | prod_BOOKLEAN_v3.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 3, THE CORE = edition 1 (prod_BOOKLEAN_v1.py 6a93bf47336a2b71) |
| prod_BOOKLEAN_v4.py | 5f23840e89e5cc2f | 45, 92 | prod_BOOKLEAN_v4.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 4 = edition 2 (prod_BOOKLEAN_v2.py 503b834aa1488df3) with ONLY |

A new edition of BOOKLEAN adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
