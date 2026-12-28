# COIN_C10 leader_grade: the architecture document (edition 4)

Edition 4 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_COIN_C10_V3.md bc7ea876c102265c with ONLY section 11 added (every edition of COIN_C10, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.


**Edition 3 of this document (ARC, 7 Oct 2026, board spX).** It names the edition 7 of the producer in section 0: code/prod_COIN_C10_v7.py ba23ebfa92de3168 (the lean Top, memory only; card registers/CARD_COIN_C10_V9.md 058f73619c64cd02). Edition 2 of this document (registers/ARCH_COIN_C10_V2.md 9399ad0b3ef51c42) named code/prod_COIN_C10_v6.py 80ffb4d89b37914d, which edition 7 imports whole. Everything after this paragraph is edition 2's text unchanged.

## 0. In force from this install (the speed edition 7)

| piece | file | sha16 |
|---|---|---|
| card (edition 9) | registers/CARD_COIN_C10_V9.md | 058f73619c64cd02 |
| producer | code/prod_COIN_C10_v7.py | ba23ebfa92de3168 |
| its core (imported) | code/prod_COIN_C10_v6.py | 80ffb4d89b37914d |
| day driver | work_ARC/speed/c10/drive_fid_COIN_C10_v5.py | 029644e9af641d8b |
| prover of edition 7 | work_ARC/speed/c10/code2/prove_COIN_C10_v3.py | 16ab3013fcb00260 |

Its pass: job 9085. Edition 2 of this document follows.

**Edition 2 of this document (ARC, 6 Oct 2026, board im and ad).** It names the import-only edition code/prod_COIN_C10_v6.py 80ffb4d89b37914d in section 0 (edition 1 of this document, registers/ARCH_COIN_C10_V1.md 5fce6ae95ea3310b, named code/prod_COIN_C10_v3.py 3dd1b9f0b84cdee3). That edition changes only how COIN_C10 loads other producers: through code/edition_loader_v1.py; every rule, value and name is the earlier edition's, proven byte-equal on 20 and 21 Jul (job 8647). Sections 1 to 10 below are edition 1's text unchanged; their card line numbers point to the card edition 1 named (a gap, written). As implemented on 6 Oct 2026.

## 0. In force once installed: the import-only edition (board im, THE FAST PATH; job 8647 PASS)

| piece | file | sha16 |
|---|---|---|
| card (edition 7, 260 lines) | registers/CARD_COIN_C10_V7.md | dae8b9dbcb57e697 |
| settings | none | - |
| edge cases | registers/EDGES_COIN_C10_V3.tsv | d129f9832c20770d |
| producer | code/prod_COIN_C10_v6.py | 80ffb4d89b37914d |
| its core (own lower edition, imported whole) | code/prod_COIN_C10_v5.py | e40069dabf99efd1 |
| the one loader | code/edition_loader_v1.py | 175ef84d1e97c41a |
| the list of its names (18) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 1221 to 1238 | f0d591017d6df718 |
| day driver | work_ARC/im_ed/drivers/drive_fid_COIN_C10_v3.py | fdfd3d18d22fd835 |

Its pass: the card's line 'INSTALL PASS COIN_C10 prod_COIN_C10_v6.py 80ffb4d89b37914d IMPORT FAST PATH PASS jobs 8647'.

## 1. What it is (card part 1, lines 16 to 67)

| question | card lines |
|---|---|
| What it is | 18 to 19 |
| What it is used for | 20 to 21 |
| How to read it | 22 to 29 |
| Who reads it today, and by what rule | 30 to 38 |
| The five decisions | 39 to 48 |
| The settings | 49 to 65 |
| The scale and the limits | 66 to 67 |

## 2. The metrics: 18 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 101 to 130). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_COIN_C10_V4.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/COIN_C10.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 1221 | 53 | 20, 47 | 77, 80, 87, 111, 115, 119 | N5 E1 E2 E5 E7 E8 E9 E10 E11 E17 E18 E19 E20 E23 E24 E25 E27 E28 E29 E30 E31 E32 (22) | at a fire / at a fire | NO | c10_leader | yes |
| S02 | 1222 | 54 | 20 | 80, 87, 111 | E1 E2 E3 (3) | at a fire / at a fire | NO | c10_leader_side | yes |
| S03 | 1223 | 55 | 20, 47, 49 | 80, 87, 111 | N4 N5 E1 E2 E4 E5 E6 E7 E8 E12 E28 E30 E33 (13) | at a fire / at a fire | NO | c10_secs_after_leader | yes |
| S04 | 1224 | 56 | 20, 23, 49 | 80, 87, 89, 93, 113, 116, 117 | N4 N5 N8 E1 E2 E3 E4 E5 E6 E7 E8 E9 E11 E12 E13 E14 E15 E16 E17 E18 E19 E20 E21 E22 E23 E24 E25 E26 E27 E28 E30 E31 E33 (33) | at a fire / at a fire | NO | c10_leader_move_pp | yes |
| S04.quotes_off | 1225 | 56 | 20, 23, 49 | 77, 80, 87, 89, 93, 113, 116, 117, 119 | E21 (1) | at a fire / at a fire | NO | - | yes |
| S05 | 1226 | 57 | 20, 23, 34, 43, 45, 49 | 80, 87, 89, 93, 113, 114, 115, 117 | N4 E1 E2 E3 E4 E21 E22 (7) | at a fire / at a fire | NO | c10_leader_move_for | yes |
| S05.quotes_off | 1227 | 57 | 20, 23, 34, 43, 45, 49 | 77, 80, 87, 89, 93, 113, 114, 115, 117, 119 | E21 (1) | at a fire / at a fire | NO | - | yes |
| S06 | 1228 | 58 | 20, 49 | 80, 87, 89, 93, 115, 117 | N4 E1 E2 E3 E11 E16 E26 (7) | at a fire / at a fire | NO | c10_leader_move_dial | yes |
| S06.quotes_off | 1229 | 58 | 20, 49 | 77, 80, 87, 89, 93, 115, 117, 119 | none (0) | at a fire / at a fire | NO | - | yes |
| S07 | 1230 | 59 | 20, 34, 45, 49 | 80, 87, 89, 93, 114, 117 | N4 E1 E2 E3 E4 E5 E6 E14 E15 E16 (10) | at a fire / at a fire | NO | c10_leader_mfe_pp | yes |
| S07.quotes_off | 1231 | 59 | 20, 34, 45, 49 | 77, 80, 87, 89, 93, 114, 117, 119 | none (0) | at a fire / at a fire | NO | - | yes |
| S08 | 1232 | 60 | 20, 34, 49 | 80, 87, 89, 93, 108, 114, 117 | N4 E1 E2 E3 E4 E6 E14 E15 E16 (9) | at a fire / at a fire | NO | c10_leader_mae_pp | yes |
| S08.quotes_off | 1233 | 60 | 20, 34, 49 | 77, 80, 87, 89, 93, 108, 114, 117, 119 | none (0) | at a fire / at a fire | NO | - | yes |
| S09 | 1234 | 61 | 20 | 80, 87, 89, 93, 108, 114, 117 | N4 N5 N8 E1 E2 E4 E5 E6 E14 E15 E16 E19 E25 (13) | at a fire / at a fire | NO | c10_n | yes |
| S09.quotes_off | 1235 | 61 | 20 | 77, 80, 87, 89, 93, 108, 114, 117, 119 | none (0) | at a fire / at a fire | NO | - | yes |
| S10 | 1236 | 62 | 20, 44, 49 | 80, 87, 108, 111 | N5 E1 E2 E3 E5 E7 E8 E20 (8) | at a fire / at a fire | NO | c10_same_side, c10_same_side_w | yes |
| S11 | 1237 | 63 | 20, 25, 49 | 80, 87, 108, 116 | N5 E1 E2 E5 E6 E7 E8 E10 E11 E17 E18 E19 E30 E31 E32 E33 (16) | at a fire / at a fire | NO | c10_known, c10_known_w | yes |
| S12 | 1238 | 64 | 20, 25, 66 | 80, 87, 116 | N5 E1 E2 E5 E7 E8 E10 E11 E12 E17 E18 E23 E24 E27 E31 E32 E33 E34 (18) | at a fire / at a fire | NO | c10_reason | yes |

Notes, each with its source:
- 18 of the 18 register names are built on 21 Jul.
- Fifths NO (register column fifths): 18 names: S01, S02, S03, S04, S04.quotes_off, S05, S05.quotes_off, S06, S06.quotes_off, S07, S07.quotes_off, S08 and 6 more (the table).
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 68 to 100)

- Part 2's headings: **Inputs** line 70; **Outputs** line 80.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_COIN_C10_v3.py): prod_COIN_C10_v2 (NOT the edition in force: prod_COIN_C10_v3.py); prod_stamper_v2.
- Its driver work_FID/drive_fid_COIN_C10_v2.py (sha16 on disk ec53695bcf61b9bd) names: prod_C13_v1 (NOT the edition in force: prod_C13_v2.py); prod_COIN_C10_v2 (NOT the edition in force: prod_COIN_C10_v3.py); prod_COIN_C10_v3 (the edition in force); prod_COIN_C1_v1 (NOT the edition in force: prod_COIN_C1_v2.py).
- Code of code/ it imports: l0b_fire_form_v1.py ddabd763d8519738, prod_COIN_C10_v2.py 0cd515c49a3d1b0a, prod_stamper_v2.py 3dbca3dc161f813a.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/COIN_C10.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 7030 | - |
| driver | drive_fid_COIN_C10_v2.py | ec53695bcf61b9bd |
| driver | day_build_v30.py | 8ffa5df3558da5a6 |
| edition | prod_COIN_C10_v3.py | 3dd1b9f0b84cdee3 |
| settings | - | - |
| links | links_COIN_C10_7030_r2 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 68 to 100)

- Part 2's output lines: **Outputs** line 80.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): COIN_C10.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/COIN_C10.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/COIN_C10.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/COIN_C10.manifest.tsv of each day folder: 2,070 rows, 18 names, 21 coins on 20260720; 1,800 rows, 18 names, 23 coins on 20260721; 3,834 rows, 18 names, 31 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming COIN_C10: 179, 214, 266, 408, 602, 603, 604.

## 5. How it is computed (card part 3, lines 101 to 130)

- Part 3's headings: **Source.** line 103; **Processing.** line 105; **OPEN choices** line 122.
- In the code: 1 lines marked '# M:' (1 different names) in code/prod_COIN_C10_v3.py (grep).
- Lines of the card holding the word OPEN: 8, 10, 12, 26, 28, 93, 106, 107, 109, 112, 113, 122, 123, 124, 125, 126, 127.

## 6. Edge cases (card part 4, lines 131 to 189; registers/EDGES_COIN_C10_V4.tsv 34890c0f12fc1db3)

- 37 cases in EDGES_COIN_C10_V4.tsv: 3 shared input cases (N ids) and 34 own cases (E ids).
- Part 4's headings: **Shared: the input cases of a producer built on others, with C10's answers.** line 135; **COIN_C10's own cases.** line 145.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 190 to 249)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 194 | "each case of registers/EDGES_COIN_C10_V3.tsv (36; edition 3's run: EDGES_COIN_C10_V2.tsv, 35) planted as real files (code/plant_CO1_v1.py, a new folder per run on the SSD: ${DATA_DRIVE}/judge_scrat" |
| T2 Two readings | 195 | "each case through code/oracle_COIN_C10_v2.py (from this card): edges_check_v14.py --producer COIN_C10 --tag COIN_C10 --card ../registers/CARD_COIN_C10_V4.md --selftest / ALL EXPECTATIONS HOLD and EDGE" |
| Breaks | 196 | "one rule changed in memory (the leader's second counted, the tie by the file order, QUOTE_MIN, the book received-by rule, the open count, an IGNITION row taken as a follower, the leader from every CUS" |
| T3 Real day | 197 | "20260917 on the runner: every fire of the engine's list (the value) and of the positions (beside) / every value equals the independent reading run on the day's rows (oracle_COIN_C10_v2.py: plain loops" |
| T4 Stamps and empties | 198 | "every value of the day / the 8 stamps filled; empty never 0; known_at never after as_of" |
| T5 Same bytes | 199 | "day() of 20260917, the engine's list, twice / the same hash" |
| T6 Levels | 200 | "from T3 / the scale written into part 1 (a later edition, the fires baseline the keyed card names)" |
| T2 | 206 | "edges_check_v14.py (e19171305bb52189) --producer COIN_C10 --tag COIN_C10 --card ../registers/CARD_COIN_C10_V4.md --selftest with oracle_COIN_C10_v2.py, EDGES_COIN_C10_V3.tsv, SETTINGS_COIN_C10_V1.tsv " |
| T1 | 207 | "T1 COIN_C10: 36 cases planted (46.3 s, ${DATA_DRIVE}/judge_scratch/plants_COIN_C10_r3) and run through prod_COIN_C10_v2 (0cd515c49a3d1b0a) from EDGES_COIN_C10_V3.tsv: PASS (78.1 s); E33 (ruling 17)" |
| Breaks | 208 | "the 7 of job 5953 over the 36 cases, each FAIL, caught: own_second 9 differences in 3 cases; tie_file_order 2 in 1; quote_min 5 in 1; book_stamped 46 in 19; n_closed 1 in 1; mode 3 in 1; leader_mode 3" |
| T3, T4, T5 | 209 | "the producer is unchanged, so job 5953's results below stand: T3 17 Sep 0 differences (engine 213 fires, positions 109), T4 PASS, T5 bbb3a51581ee33fb twice" |
| T2 | 215 | "edges_check_v14.py (e19171305bb52189) --producer COIN_C10 --tag COIN_C10 --card ../registers/CARD_COIN_C10_V3.md --selftest with oracle_COIN_C10_v2.py 3beea08d9cac9765, EDGES_COIN_C10_V2.tsv d661f2073" |
| T1 | 216 | "T1 COIN_C10: 35 cases planted (16.7 s) and run through prod_COIN_C10_v2 (0cd515c49a3d1b0a) from EDGES_COIN_C10_V2.tsv: PASS (34.5 s), plants ${DATA_DRIVE}/judge_scratch/plants_COIN_C10_r2" |
| Breaks | 217 | "7, each FAIL, caught: own_second (rule 4) 9 differences in 3 cases (E7, E10, E32); tie_file_order (rule 4) 2 in 1 (E9); quote_min (rule 5, half a second) 5 in 1 (E5); book_stamped (rule 7) 45 in 18; n" |
| T3 | 218 | "20260917 (C13 of 16 and 17 Sep and COIN_C1 of 17 Sep in 127.4 s). The engine's list: 213 fires, 3,834 rows, day() 23.7 s with 8 workers; every setting and its quotes twin (18 series) against oracle_CO" |
| T4 | 219 | "3,834 rows of the engine's list stamped, 0 faults; the stamper refused 2 of 2 planted faults: PASS" |
| T5 | 220 | "day() of the engine's list twice: bbb3a51581ee33fb and bbb3a51581ee33fb: SAME, PASS" |
| T6 | 221 | "the counts written into part 1" |
| T2 | 227 | "edges_check_v14.py --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES COIN_C10: 29 cases, 12 settings: PASS (0.5 s)" |
| T1 | 228 | "T1 COIN_C10: 29 cases planted (9.5 s) and run through prod_COIN_C10_v1 from EDGES_COIN_C10_V1.tsv: PASS (16.6 s)" |
| Breaks | 229 | "own_second (the follower's own second in the leader's window): FAIL, caught (7 differences in 2 cases); tie_file_order: caught (2 in 1, E9 CCC); quote_min (half a second): caught (5 in 1, E5); book_st" |
| T3 | 230 | "20260917 (C13 of 16 and 17 Sep and COIN_C1 in 94.6 s). Positions: 109 fires, KNOWN 77, LEADER 21, OWN_COIN_LED 11. Engine: 2,385 fires, KNOWN 936, LEADER 1,196, OWN_COIN_LED 105, NO_FILE 148 (leaders " |
| T4 | 231 | "62,280 rows of the replay stamped, 0 faults; the stamper refused 2 of 2 planted faults: PASS" |
| T5 | 232 | "day() of the replay twice: 61b3c5a8e9908cde twice: SAME, PASS" |
| T2 | 239 | "edges_check_v14 --producer COIN_C10 --tag COIN_C10 --card ../registers/CARD_COIN_C10_V5.md --selftest, job 6704 / in hb/FID.txt and the package return" |
| T1 | 240 | "work_FID/pair_fid_v4.py (4c3166c2f8672e38), job 6636: case E34 through prod_COIN_C10_v3 (P1 one fid per row, the planted fire's; P2 the two fires' rows equal but the fid; P3 the flags = join(the produ" |
| T3 20260917 | 242 | "job 6643 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 3834 rows equal but the flag, t" |
| T3 20260720 | 243 | "job 6644 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 2070 rows equal but the flag, t" |
| T4 20260917 | 244 | "the workspace 14:33Z (work_FID/t4_fid_v1.py on the written day of the T3 job): every row through prod_stamper_v2 with this edition's producer files / 3834 rows stamped, 0 refused, 0 without a fid: PAS" |
| T4 20260720 | 245 | "the workspace 14:33Z (work_FID/t4_fid_v1.py on the written day of the T3 job): every row through prod_stamper_v2 with this edition's producer files / 2070 rows stamped, 0 refused, 0 without a fid: PAS" |
| T5 20260917 | 246 | "day() hash in job 6643, against the recorded T5 / bbb3a51581ee33fb EQUAL (recorded bbb3a51581ee33fb); the written text 2a434f3226cecead (the rebuild must give the same text)" |
| T5 20260720 | 247 | "day() hash in job 6644, against the recorded T5 / cc4fd48f84b1c7e1 NO_T5 (recorded None); the written text c0cb780c66a81b71 (the rebuild must give the same text)" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 195, 206, 215, 227 |
| code/oracle_COIN_C10_v2.py | 3beea08d9cac9765 | 195, 197, 202, 206, 211, 215 |
| code/pair_fid_v4.py | NOT IN code/ | 240 |
| code/plant_CO1_v1.py | f6d03c355c13d408 | 194, 202, 211 |
| code/prod_COIN_C10_v2.py | 0cd515c49a3d1b0a | 194, 202, 211 |
| code/prod_Y3_v2.py | 82787e0d8a5d16d7 | 211 |
| code/prove_COIN_C10_v2.py | 915349e4bfccfc0a | 194, 202, 211 |
| code/t3_fid_v4.py | NOT IN code/ | 242, 243 |
| code/t4_fid_v1.py | NOT IN code/ | 244, 245 |
| work_CO1/JOB5063.log | NOT FOUND under ${DATA_DRIVE}/judge_scratch | 223 |
| work_FID/pair_fid_v4.py | 4c3166c2f8672e38 | 240 |
| work_FID/t3_fid_v4.py | c2a7c0c58c341f06 | 242, 243 |
| work_FID/t4_fid_v1.py | b32c2f67d5eafa11 | 244, 245 |
| work_FL/JOB5953.log | 5e07f10211b9a430 | 211 |
| work_P2B/JOB6003.log | 4a78921dee814244 | 202 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 5063 | orch1_20260817/runner/Q_JUDGE/logs/5063_judge_COIN_C10_t1_breaks_t3.log; orch1_20260817/runner/Q_JUDGE/logs/5063_judge_COIN_C10_t1_breaks_t3.status | 223 |
| 5953 | orch1_20260817/runner/Q_FAST/logs/5953_judge_C10v2_t1_breaks_t3.log; orch1_20260817/runner/Q_FAST/logs/5953_judge_C10v2_t1_breaks_t3.status | 194, 202, 208, 209, 211 |
| 6003 | orch1_20260817/runner/Q_V2/logs/6003_judge_P2B_C10v4_t1_breaks.log; orch1_20260817/runner/Q_V2/logs/6003_judge_P2B_C10v4_t1_breaks.status | 202 |
| 6636 | orch1_20260817/runner/Q_V3/logs/6636_judge_FID_t1_pairs.status; orch1_20260817/runner/Q_V3/logs/6636_judge_FID_t1_pairs.log | 240, 241 |
| 6643 | orch1_20260817/runner/Q_JUDGE/logs/6643_judge_FID_t3_COIN_C10_20260917.log; orch1_20260817/runner/Q_JUDGE/logs/6643_judge_FID_t3_COIN_C10_20260917.status | 242, 246 |
| 6644 | orch1_20260817/runner/Q_FAST/logs/6644_judge_FID_t3_COIN_C10_20260720.log; orch1_20260817/runner/Q_FAST/logs/6644_judge_FID_t3_COIN_C10_20260720.status | 243, 247 |
| 6704 | orch1_20260817/runner/Q_V1/logs/6704_judge_FID_t2_COIN_C10.status; orch1_20260817/runner/Q_V1/logs/6704_judge_FID_t2_COIN_C10.log | 239 |

Heartbeat lines named: hb/FID.txt.

## 8. Interfaces: who reads COIN_C10, and how

| reader | what it reads | how | source |
|---|---|---|---|
| PREP_TC4 (prod_TRUTH_COPIES_v2.py) | the code of prod_COIN_C10_v2 (an import) | prod_TRUTH_COPIES_v2.py imports prod_COIN_C10_v2: NOT the edition in force (prod_COIN_C10_v3.py); which of its functions it calls is not checked here |  grep of prod_TRUTH_COPIES_v2.py |
| PREP_TC4 (prod_TRUTH_COPIES_v2.py) | the code of prod_COIN_C10_v2 (an import) | t3_TC_v3.py imports prod_COIN_C10_v2: NOT the edition in force (prod_COIN_C10_v3.py); which of its functions it calls is not checked here |  grep of t3_TC_v3.py |
| PREP_TCC1B (prod_COIN_C1B_v1.py) | the code of prod_COIN_C10_v2 (an import) | rows_TCin_v1.py imports prod_COIN_C10_v2: NOT the edition in force (prod_COIN_C10_v3.py); which of its functions it calls is not checked here |  grep of rows_TCin_v1.py |
| PREP_TCC1C3 (prod_COIN_C3_v1.py) | the code of prod_COIN_C10_v2 (an import) | rows_TCin_v1.py imports prod_COIN_C10_v2: NOT the edition in force (prod_COIN_C10_v3.py); which of its functions it calls is not checked here |  grep of rows_TCin_v1.py |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- Name only, no import line (a docstring, a comment or a string; nothing read through it): the edition or driver of PREP_TC4 names prod_COIN_C10_v1.
- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming COIN_C10: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading COIN_C10's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). COIN_C10's driver: work_FID/drive_fid_COIN_C10_v2.py ec53695bcf61b9bd, arguments '- 8 prod_COIN_C10_v3.py prove_COIN_C10_v2.py {D} -', packs style script, MEM 17,000 MB (V23 row COIN_C10).
- The editions of COIN_C10 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_COIN_C10_v1.py | 51b6cb2c66b69f2c | 2026-10-05T03:35:04Z | older |
| code/prod_COIN_C10_v2.py | 0cd515c49a3d1b0a | 2026-10-05T07:00:42Z | older |
| code/prod_COIN_C10_v3.py | 3dd1b9f0b84cdee3 | 2026-10-05T13:22:14Z | in force (V23) |

- The days, from each day folder's parts/COIN_C10.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | COIN_C10.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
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
| 20260720 | 20260720_r3 | prod_COIN_C10_v3.py | 2,070 | 21 | ee75dfdface01b67 | cc4fd48f84b1c7e1 | NO_T5 | 2026-10-06T00:19:07Z | yes |
| 20260721 | 20260721_r5 | prod_COIN_C10_v3.py | 1,800 | 23 | 9ab5642c1faef1c3 | 19f0ecc5e154e5bb | NO_T5 | 2026-10-06T00:34:55Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_COIN_C10_v3.py | 3,834 | 31 | d35b6a653bdc33c1 | bbb3a51581ee33fb | EQUAL | 2026-10-05T14:39:25Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. COIN_C10's baseline rows (what the push check will read)

The rows COIN_C10 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| COIN_C10 architecture V1 | registers/ARCH_COIN_C10_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | COIN_C10's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing COIN_C10 | the registers it names | - | - |
| COIN_C10 card V5 | registers/CARD_COIN_C10_V5.md | 2fbf3ba98e7aec28 | 2026-10-05T14:34:54Z | T2 (edges_check_v14 --card) | card part 5 | COIN_C10's definition, five parts | before reading or changing COIN_C10 | - | - | - |
| COIN_C10 settings V1 | registers/SETTINGS_COIN_C10_V1.tsv | e39ce60fdb8ea7ba | 2026-10-05T03:22:14Z | T1, T2 | card part 5 | the settings as data | read by the tests | - | - | - |
| COIN_C10 edges V4 | registers/EDGES_COIN_C10_V4.tsv | 34890c0f12fc1db3 | 2026-10-05T13:47:54Z | T2 | card part 5 | the 37 edge cases as data | T1 and T2 | - | - | - |
| COIN_C10 oracle_COIN_C10_v1.py | code/oracle_COIN_C10_v1.py | 92feb5edcecbc81f | 2026-10-05T03:29:42Z | - | - | oracle_COIN_C10_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test), T2 and T3: THE INDEPENDENT READING OF COI | not named by the card in force or V23 | - | - | - |
| COIN_C10 oracle_COIN_C10_v2.py | code/oracle_COIN_C10_v2.py | 3beea08d9cac9765 | 2026-10-05T07:00:42Z | named in card part 5 | card part 5, lines 195, 197, 202, 206, 211, 215 | oracle_COIN_C10_v2.py (the JUDGE lane FL, 5 Oct 2026). PAPER F258. EDITION 2 = oracle_COIN_C10_v1.py (92feb5edcecbc81f)  | the tests of card part 5 | - | - | - |
| COIN_C10 prod_COIN_C10_v1.py | code/prod_COIN_C10_v1.py | 51b6cb2c66b69f2c | 2026-10-05T03:35:04Z | - | - | prod_COIN_C10_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF COIN_C10 leader_grade, wri | history; never for a new build | - | - | - |
| COIN_C10 prod_COIN_C10_v2.py | code/prod_COIN_C10_v2.py | 0cd515c49a3d1b0a | 2026-10-05T07:00:42Z | - | - | prod_COIN_C10_v2.py (the JUDGE lane FL, 5 Oct 2026). PAPER F258. EDITION 2 = prod_COIN_C10_v1.py (51b6cb2c66b69f2c) on t | history; never for a new build | - | - | - |
| COIN_C10 prod_COIN_C10_v3.py | code/prod_COIN_C10_v3.py | 3dd1b9f0b84cdee3 | 2026-10-05T13:22:14Z | T1 to T5 (card part 5) | card part 5, lines 190 on | prod_COIN_C10_v3.py (FID, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = edition 2 (prod_COIN_C10_v2.py 0cd515c49a | the edition in force (L0B_EDITIONS_V23) | - | - | l0b_fire_form_v1, prod_COIN_C10_v2, prod_stamper_v2 |
| COIN_C10 prove_COIN_C10_v1.py | code/prove_COIN_C10_v1.py | 861da95e66daad6c | 2026-10-05T03:35:04Z | - | - | prove_COIN_C10_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test) of COIN_C10: prove_COIN_C1_v1.py (T1, BREAK | not named by the card in force or V23 | - | - | - |
| COIN_C10 prove_COIN_C10_v2.py | code/prove_COIN_C10_v2.py | 915349e4bfccfc0a | 2026-10-05T07:01:14Z | named in card part 5 | card part 5, lines 194, 202, 211 | prove_COIN_C10_v2.py (the JUDGE lane FL, 5 Oct 2026). PAPER F258. EDITION 2 = prove_COIN_C10_v1.py (861da95e66daad6c) on | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_FID/drive_fid_COIN_C10_v2.py ec53695bcf61b9bd; work_FID/pair_fid_v4.py 4c3166c2f8672e38; work_FID/t3_fid_v4.py c2a7c0c58c341f06; work_FID/t4_fid_v1.py b32c2f67d5eafa11; work_FL/JOB5953.log 5e07f10211b9a430; work_P2B/JOB6003.log 4a78921dee814244.
The shared pieces it runs on get their rows in the unit's SHARED table: code/l0b_fire_form_v1.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of COIN_C10 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 150 (2026-10-07T14:13:38Z, INSTALL): prod_COIN_C10_v7.py ba23ebfa92de3168; driver ${DATA_DRIVE}/judge_scratch/work_ARC/banner/code2/drive_fid_COIN_C10_v6.py 479db4e9e760b03c; card CARD_COIN_C10_V10.md a274d2aeedf3f24d; status IN.

### 11a. Every installed row of COIN_C10, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 46 | 2026-10-07T00:39:53Z | SEED | prod_COIN_C10_v6.py | 80ffb4d89b37914d | drive_fid_COIN_C10_v3.py | fdfd3d18d22fd835 | CARD_COIN_C10_V7.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V7: FID's driver, in place: '-' = no recorded T5 (day() twice, the same hash); C13 of D-1 and D and COIN_C1 of D inside |
| 91 | 2026-10-07T12:53:36Z | INSTALL | prod_COIN_C10_v6.py | 80ffb4d89b37914d | drive_fid_COIN_C10_v4.py | 4b1bc1d1c8eded2e | CARD_COIN_C10_V8.md | IN | INSTALL PASS COIN_C10 prod_COIN_C10_v6.py 80ffb4d89b37914d jobs 8647,8942; card CARD_COIN_C10_V8.md 554a7eaf810a54be | V7: FID's driver, in place: '-' = no recorded T5 (day() twice, the same hash); C13 of D-1 and D and COIN_C1 of D inside; V spX (ARC 7 Oct): driver edition 4, COIN_C1 from its built part |
| 137 | 2026-10-07T13:51:26Z | INSTALL | prod_COIN_C10_v7.py | ba23ebfa92de3168 | drive_fid_COIN_C10_v5.py | 029644e9af641d8b | CARD_COIN_C10_V9.md | IN | INSTALL PASS COIN_C10 prod_COIN_C10_v7.py ba23ebfa92de3168 jobs 8647,8942,9085; card CARD_COIN_C10_V9.md 058f73619c64cd02 | V7: FID's driver, in place: '-' = no recorded T5 (day() twice, the same hash); C13 of D-1 and D and COIN_C1 of D inside; V spX (ARC 7 Oct): driver edition 4, COIN_C1 from its built part |
| 150 | 2026-10-07T14:13:38Z | INSTALL | prod_COIN_C10_v7.py | ba23ebfa92de3168 | drive_fid_COIN_C10_v6.py | 479db4e9e760b03c | CARD_COIN_C10_V10.md | IN | INSTALL PASS COIN_C10 prod_COIN_C10_v7.py ba23ebfa92de3168 jobs 9129; card CARD_COIN_C10_V10.md a274d2aeedf3f24d | V7: FID's driver, in place: '-' = no recorded T5 (day() twice, the same hash); C13 of D-1 and D and COIN_C1 of D inside; V spX (ARC 7 Oct): driver edition 4, COIN_C1 from its built part |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_COIN_C10_v1.py | 51b6cb2c66b69f2c | never | prod_COIN_C10_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF COIN_C10 leader_grade, written from its |
| prod_COIN_C10_v2.py | 0cd515c49a3d1b0a | never | prod_COIN_C10_v2.py (the JUDGE lane FL, 5 Oct 2026). PAPER F258. EDITION 2 = prod_COIN_C10_v1.py (51b6cb2c66b69f2c) on the owner's |
| prod_COIN_C10_v3.py | 3dd1b9f0b84cdee3 | never | prod_COIN_C10_v3.py (FID, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = edition 2 (prod_COIN_C10_v2.py 0cd515c49a3d1b0a, imported |
| prod_COIN_C10_v4.py | 40be66d3669c3628 | never | prod_COIN_C10_v4.py (DB2 for the JUDGE, OPT (c), 6 Oct 2026). PAPER F258. COIN_C10, EDITION 4: edition 3 (prod_COIN_C10_v3.py |
| prod_COIN_C10_v5.py | e40069dabf99efd1 | never | prod_COIN_C10_v5.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 5, THE CORE = edition 2 (prod_COIN_C10_v2.py 0cd515c49a3d1b0a) |
| prod_COIN_C10_v6.py | 80ffb4d89b37914d | 46, 91 | prod_COIN_C10_v6.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 6 = edition 3 (prod_COIN_C10_v3.py 3dd1b9f0b84cdee3) with ONLY |
| prod_COIN_C10_v7.py | ba23ebfa92de3168 | 137, 150 | prod_COIN_C10_v7.py (ARC for the JUDGE, 7 Oct 2026, board spX, PLAN_v98 goal 11; FOR ARC 12:52:20Z 'the lean Top (6 GB)'). PAPER F258. |

A new edition of COIN_C10 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
