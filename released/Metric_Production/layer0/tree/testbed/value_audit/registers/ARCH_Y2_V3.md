# Y2 track_record: the architecture document (edition 3)

Edition 3 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_Y2_V2.md 28c6ff8cd7eb6c4f with ONLY section 11 added (every edition of Y2, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.


**Edition 2 of this document (HCK2 for the JUDGE, 6 Oct 2026; FOR HCK2 22:22:56Z; FOR ALL 21:41:50Z: an import-only edition comes with ARCH_<P>_V<n+1>.md naming its sha16 in section 0).** = ARCH_Y2_V1.md (249c12df6febf6cc) with section 0 naming the import-only edition code/prod_Y2_v5.py (card edition 9): prod_Y2_v4.py line for line with Y1 loaded through code/edition_loader_v1.py (the edition in force), never prod_Y1_v4.py by name; no rule, setting, edge case or value changed (its card, part 5 at the end: IMPORT FAST PATH PASS, job 8673). Every section after section 0 is edition 1's, as written then.

## 0. In force for the rebuild of 20 and 21 Jul (the import-only edition; its INSTALL PASS line in registers/CARD_Y2_V9.md)

| piece | file | sha16 |
|---|---|---|
| card (edition 9, 247 lines) | registers/CARD_Y2_V9.md | 34916f3e0739e26f |
| settings | registers/SETTINGS_Y2_V2.tsv | efc1857d22f06afc |
| edge cases | registers/EDGES_Y2_V6.tsv | 0f470d31822036c9 |
| producer | code/prod_Y2_v5.py | 0a0e474dead7785f |
| the list of its names (15) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 10380 to 10394 | f0d591017d6df718 |
| day driver | work_HCK2/drivers/drive_day_Y2_v6.py | d2881b8028b3a749 |
| its prover (the driver's digest) | code/prove_Y2_v8.py | 6a7aaf39c21ac27a |
| the loader its Y1 import goes through | code/edition_loader_v1.py | 175ef84d1e97c41a |

Its pass: hb/HCK2.txt, the IMPORT FAST PATH (day() byte-equal to prod_Y2_v4.py c48d1f17b07c31ed on 20 and 21 Jul on the same Y1 rows, T5 the same hash twice), job 8673.

## 1. What it is (card part 1, lines 21 to 73)

| question | card lines |
|---|---|
| What it is | 23 to 24 |
| What it is used for | 25 to 26 |
| How to read it | 27 to 32 |
| Who reads it today, and by what rule | 33 to 39 |
| The five decisions | 40 to 49 |
| The scale and the limits | 50 to 51 |
| The settings | 52 to 73 |

## 2. The metrics: 15 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 101 to 130). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_Y2_V6.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/Y2.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 10380 | 56 | 25, 38 | 80, 103, 108, 127 | N1 N1a N2 N3 N4 N5 N7 N8 E11 E14 E15 E24 (12) | at a fire / at a fire | NO | W.n_earlier_resolved30_today | yes |
| S02 | 10381 | 57 | 25, 38, 44, 46 | 108 | N1 N1a N2 N3 N5 N7 E24 (7) | at a fire / at a fire | NO | W.share_earlier_paid30_today | yes |
| S03 | 10382 | 58 | 25, 38, 72 | 109, 118 | N1 N1a N5 E1 E2 E3 E11 E17 E18 E19 E21 E22 (12) | at a fire / at a fire | NO | ff_done_today_n, m12_ride_done_today_n | yes |
| S04 | 10383 | 59 | 25, 38, 44, 46 | 80, 103, 109, 111, 112, 127 | N1 N1a N5 E1 E2 (5) | at a fire / at a fire | NO | ff_done_mean_best | yes |
| S05 | 10384 | 60 | 25, 29, 38 | 80, 103, 109, 110, 118 | N1 N1a N5 E3 E4 E19 (6) | at a fire / at a fire | NO | m12_done_no_path_n | yes |
| S06 | 10385 | 61 | 25, 38 | 111 | N1 N1a N5 N6 E5 E6 E13 E24 (8) | at a fire / at a fire | NO | M.n_graded_hist | yes |
| S07 | 10386 | 62 | 25, 38, 44 | 112 | N1 N1a N5 N6 E5 E6 E7 (7) | at a fire / at a fire | NO | M.paid_share_5 | yes |
| S08 | 10387 | 63 | 25, 38, 44 | 112 | N1 N1a N5 E7 (4) | at a fire / at a fire | NO | M.paid_share_10 | yes |
| S09 | 10388 | 64 | 25, 38 | 113 | N1 N1a N4 N5 E8 E9 E10 E12 E14 (9) | at a fire / at a fire | NO | M.days_since_last | yes |
| S10 | 10389 | 65 | 25, 37, 46 | 114, 115, 118, 119, 128 | N1 N1a N5 E16 E17 E21 E22 (7) | at a fire / at a fire | NO | ff_done_stopped15_share | yes |
| S11 | 10390 | 66 | 25, 38, 46 | 118, 120, 128 | N1 N1a N5 E16 E18 E19 E20 E21 E23 (9) | at a fire / at a fire | NO | ff_done_mean_close_240 | yes |
| S12 | 10391 | 67 | 25, 38 | 118, 120, 128, 129 | N1 N1a N5 E16 E18 E19 E20 E21 E22 E23 (10) | at a fire / at a fire | NO | ff_done_sum_close_240 | yes |
| S13 | 10392 | 68 | 25, 38, 46 | 118, 121, 128 | N1 N1a N5 E16 E21 (5) | at a fire / at a fire | NO | m12_ride_done_mean_best | yes |
| S14 | 10393 | 69 | 25, 38, 46 | 118, 120, 128 | N1 N1a N5 E16 E18 E20 E21 E23 (8) | at a fire / at a fire | NO | m12_ride_done_mean_close_240 | yes |
| S15 | 10394 | 70 | 25, 38, 46 | 118, 119, 128 | N1 N1a N5 E16 E21 (5) | at a fire / at a fire | NO | m12_ride_done_stopped15_share | yes |

Notes, each with its source:
- 15 of the 15 register names are built on 21 Jul.
- Fifths NO (register column fifths): 15 names: S01, S02, S03, S04, S05, S06, S07, S08, S09, S10, S11, S12 and 3 more (the table).
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): section 1 "Read by a word family, or through a setting a chain reads (first)"; section 3 "Y2 track_record: 9 more numbers empty NOT_DEFINED (setting S10)": #1 "Y2 ff_done_stopped15_share" kept (card line 5, 9, 37, 65, 114, 128, setting S10); #26 "ff_done_mean_close_240" kept (card line 9, 66, 128, setting S11); #27 "ff_done_sum_close_240" kept (card line 9, 67, 128, setting S12); #28 "m12_ride_done_mean_best" kept (card line 9, 68, 128, setting S13); #29 "m12_ride_done_mean_close_240" kept (card line 9, 69, 128, setting S14); #30 "m12_ride_done_stopped15_share" kept (card line 9, 70, 128, setting S15); #31 "M.offer_decay_mean_10" dropped (card line 9, 114, 128); #32 "M.offer_decay_mean_5" dropped (card line 9, 114, 128); #33 "T.giveback_mean_5" dropped (card line 9, 114, 128); #34 "T.stop_share_decay_5" dropped (card line 9, 114, 128).

## 3. Inputs (card part 2, lines 74 to 100)

- Part 2's headings: **Inputs** line 76; **Outputs** line 83.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_Y2_v4.py): prod_Y1_v1 (NOT the edition in force: prod_Y1_v4.py); prod_Y1_v2 (NOT the edition in force: prod_Y1_v4.py); prod_Y1_v3 (NOT the edition in force: prod_Y1_v4.py); prod_Y1_v4 (the edition in force); prod_Y2_v1 (NOT the edition in force: prod_Y2_v4.py); prod_Y2_v2 (NOT the edition in force: prod_Y2_v4.py); prod_Y2_v3 (NOT the edition in force: prod_Y2_v4.py); prod_stamper_v2.
- Its driver work_WIN/drive_day_Y2_v4.py (sha16 on disk 23e2d098aa44f6b7) names: prod_Y1_v4 (the edition in force); prod_Y2_v4 (the edition in force).
- Code of code/ it imports: paths_v1.py e76599a8904cc60c, prod_Y1_v4.py cefddf0d25996312, prod_stamper_v2.py 3dbca3dc161f813a.
- Settings files its code names: SETTINGS_Y2_V1.tsv, SETTINGS_Y2_V2.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/Y2.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 6881 | - |
| driver | drive_day_Y2_v4.py | 23e2d098aa44f6b7 |
| driver | day_build_v25.py | be9535529946ec83 |
| edition | prod_Y2_v4.py | c48d1f17b07c31ed |
| settings | - | - |
| links | links_Y2_6881_r2 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 74 to 100)

- Part 2's output lines: **Outputs** line 83.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): Y2.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/Y2.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/Y2.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/Y2.manifest.tsv of each day folder: 1,725 rows, 15 names, 21 coins on 20260720; 1,500 rows, 15 names, 23 coins on 20260721; 3,195 rows, 15 names, 31 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming Y2: 107, 181, 214, 268, 408, 608, 609.

## 5. How it is computed (card part 3, lines 101 to 130)

- Part 3's headings: **Source.** line 103; **Processing.** line 105; **Choices no record decides** line 124.
- In the code: 26 lines marked '# M:' (26 different names) in code/prod_Y2_v4.py (grep).
- Lines of the card holding the word OPEN: 7, 9, 11, 19, 108, 111, 112, 120, 124, 125, 126, 127, 128, 129, 216.

## 6. Edge cases (card part 4, lines 131 to 179; registers/EDGES_Y2_V6.tsv 0f470d31822036c9)

- 33 cases in EDGES_Y2_V6.tsv: 9 shared input cases (N ids) and 24 own cases (E ids).
- Part 4's headings: **Shared input cases (Y2 is built on Y1):** line 135; **Y2's own cases:** line 149.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 180 to 233)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 184 | "each case's Y1 rows (built by code/prove_Y2_v4.py from the plant grammar of code/oracle_Y2_v3.py) handed to the producer: day(D, inputs) and the row of the case's fire, or at() / every setting the cas" |
| T2 Two readings | 185 | "each case through the independent reading (code/oracle_Y2_v3.py), before building: edges_check_v14.py --card / it equals the hand answer" |
| T3 Real day | 186 | "17 Sep (20260917): Y1's rows of 16 and 17 Sep (prod_Y1_v3.day), every setting at every engine CUSUM EXHAUSTION fire of 17 Sep, against the independent reading on the same Y1 rows / every value equal, " |
| T4 Stamps and empties | 187 | "every value of T3 through stamp_rows / the 8 stamps filled; empty never 0; known_at never after as_of" |
| T5 Same bytes | 188 | "the day built twice / the same hash" |
| T6 Levels | 189 | "from T3 / the scale written (part 1)" |
| T2 | 197 | "edges_check_v14.py --producer Y2 --tag Y2 --card ../registers/CARD_Y2_V4.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES Y2: 24 cases, 10 settings: PASS (0.0 s)" |
| T1 | 198 | "prove_Y2_v3.py --root $HOME/mnt/WDBLACK/judge_scratch/plants_Y2_r5: T1 Y2: 24 cases planted as Y1 rows and run through prod_Y2_v2 (938ccdd985ae62cc) from EDGES_Y2_V3.tsv: PASS (0.0 s). The same 24 cas" |
| Breaks | 199 | "one process, the break compiled into the module that runs (Y2's T1 has no pool), over all 24 cases, plants_Y2_r5_b_<name>: KNOWN (rule 2: a value known 1 s after tf counted): CAUGHT, 6 failures; EARLY" |
| T3 | 200 | "day(20260917): 10 names, 2,130 rows = 10 settings x 213 engine CUSUM EXHAUSTION fires (Y1 v2's E rows of 17 Sep; the history holds 484 fades, 271 of 16 Sep and 213 of 17 Sep). 2,130 values against ora" |
| T4 | 201 | "2,130 values stamped, 0 stamps wrong; the stamper refused 2 of 2 planted faults: PASS (5130 and 5288)" |
| T5 | 202 | "day() twice: 0f3d29d4ca2dac57 and 0f3d29d4ca2dac57: SAME (5130 and 5288 give the same hash)" |
| T6 | 205 | "not run in this edition" |
| T2 | 214 | "edges_check_v14.py --producer Y2 --tag Y2 --card ../registers/CARD_Y2_V5.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES Y2: 32 cases, 15 settings: PASS (0.0 s), against oracle_Y2_v3.py 14023c1a" |
| T1 | 215 | "prove_Y2_v4.py (e26b0df8b19125bc) --root plants_Y2_r6: 32 cases planted as Y1 rows and run through prod_Y2_v3 (3f2f155427b901c0) from EDGES_Y2_V5.tsv: PASS (0.0 s)" |
| Breaks | 216 | "one process, the break compiled into the module that runs (Y2's T1 has no pool), over all 32 cases (plants_Y2_r6_b_<name>): KNOWN (rule 2, a value known 1 s after tf counted) 8 failures; EARLY (rule 2" |
| T3 | 217 | "20260917 (runner job 6018, rc 0, 535 s; packs: links to work_FL/packs_Y2v2_5130): Y1 v3's day(20260916) and day(20260917), 271 and 213 engine CUSUM EXHAUSTION fires, 532.7 s; Y2's day(): 15 names, 3,1" |
| T4 | 218 | "17 Sep 3,195 values stamped, 20 Jul 1,725, 0 stamps wrong; the stamper refused 2 of 2 planted faults on each day: PASS" |
| T5 | 219 | "day(20260917) twice: c82cdf16784032c6 and c82cdf16784032c6: SAME; day(20260720) twice: cdf5c39a3039eef1 and cdf5c39a3039eef1: SAME (Y2's day() 0.16 s and 0.05 s from Y1's rows)" |
| T6 | 221 | "not run in this edition" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/drive_l0b_Y2_v4.py | NOT IN code/ | 231 |
| code/edges_check_v14.py | e19171305bb52189 | 185, 191, 197, 214, 225 |
| code/oracle_Y2_v3.py | 14023c1a53a817bb | 184, 185, 214 |
| code/oracle_Y2_v4.py | 222253cdb788abeb | 191, 225 |
| code/prod_Y2_v4.py | c48d1f17b07c31ed | 191 |
| code/prove_Y2_v2.py | 6e04a263d0dd49bd | 193 |
| code/prove_Y2_v3.py | 6458b9c96e64e8ed | 193, 198 |
| code/prove_Y2_v4.py | e26b0df8b19125bc | 184, 215 |
| code/prove_Y2_v5.py | NOT IN code/ | 191 |
| code/prove_Y2_v6.py | af23654cb74427e1 | 226, 227 |
| code/prove_Y2_v7.py | 47201bb6c44d562f | 224, 226 |
| code/y2_split_v1.py | NOT IN code/ | 193 |
| work_FL/JOB5130.log | 8c4763676e8fd5b0 | 193 |
| work_FL/brk_y2_list3.py | 540f526263588345 | 199 |
| work_FL/packs_Y2v2_5130 | DIR | 217 |
| work_FL/y2_split_v1.py | 59c46cef7563088b | 193 |
| work_WIN/JOB6711.log | 9c496c368e797fa2 | 228 |
| work_WIN/drive_l0b_Y2_v4.py | ab4c9748ed5119aa | 231 |
| work_WIN/scr3 | DIR | 225 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 5123 | orch1_20260817/runner/Q_JUDGE/logs/5123_judge_Y1v2_t3.log; orch1_20260817/runner/Q_JUDGE/logs/5123_judge_Y1v2_t3.status | 200 |
| 5130 | orch1_20260817/runner/Q_BUILD/logs/5130_judge_Y2v2_t3.log; orch1_20260817/runner/Q_BUILD/logs/5130_judge_Y2v2_t3.status | 193 |
| 5288 | orch1_20260817/runner/Q_HEAVY/logs/5288_judge_Y2v3_t3split.log; orch1_20260817/runner/Q_HEAVY/logs/5288_judge_Y2v3_t3split.status | 193 |
| 5990 | orch1_20260817/runner/Q_JUDGE/logs/5990_judge_P2A_Y1v3_t3_20260720.log; orch1_20260817/runner/Q_JUDGE/logs/5990_judge_P2A_Y1v3_t3_20260720.status | 217 |
| 6014 | orch1_20260817/runner/Q_FAST/logs/6014_judge_P2A_Y1v3_t3b_20260917.status; orch1_20260817/runner/Q_FAST/logs/6014_judge_P2A_Y1v3_t3b_20260917.log | 217 |
| 6015 | orch1_20260817/runner/Q_V2/logs/6015_judge_P2A_Y1v3_t3b_20260720.status; orch1_20260817/runner/Q_V2/logs/6015_judge_P2A_Y1v3_t3b_20260720.log | 217 |
| 6018 | orch1_20260817/runner/Q_V1/logs/6018_judge_P2A_Y2v3_t3_20260917.log; orch1_20260817/runner/Q_V1/logs/6018_judge_P2A_Y2v3_t3_20260917.status | 217, 220 |
| 6019 | orch1_20260817/runner/Q_V3/logs/6019_judge_P2A_Y2v3_t3_20260720.log; orch1_20260817/runner/Q_V3/logs/6019_judge_P2A_Y2v3_t3_20260720.status | 217, 220 |
| 6661 | orch1_20260817/runner/Q_HEAVY/logs/6661_judge_WIN_Y2v4_t3_20260917.status; orch1_20260817/runner/Q_HEAVY/logs/6661_judge_WIN_Y2v4_t3_20260917.log | 224 |
| 6662 | orch1_20260817/runner/Q_V1/logs/6662_judge_WIN_Y2v4_t3_20260720.status; orch1_20260817/runner/Q_V1/logs/6662_judge_WIN_Y2v4_t3_20260720.log | 224 |
| 6711 | orch1_20260817/runner/Q_JUDGE/logs/6711_judge_WIN_Y2v4_t3b_20260917.log; orch1_20260817/runner/Q_JUDGE/logs/6711_judge_WIN_Y2v4_t3b_20260917.status | 228 |
| 6712 | orch1_20260817/runner/Q_BUILD/logs/6712_judge_WIN_Y2v4_t3b_20260720.status; orch1_20260817/runner/Q_BUILD/logs/6712_judge_WIN_Y2v4_t3b_20260720.log | 228 |
| 6718 | orch1_20260817/runner/Q_JUDGE/logs/6718_judge_l0b_Y2_20260720.status; orch1_20260817/runner/Q_JUDGE/logs/6718_judge_l0b_Y2_20260720.log | 231 |
| 6722 | orch1_20260817/runner/Q_JUDGE/logs/6722_judge_l0b_Y2.status; orch1_20260817/runner/Q_JUDGE/logs/6722_judge_l0b_Y2.log | 231 |

## 8. Interfaces: who reads Y2, and how

| reader | what it reads | how | source |
|---|---|---|---|
| WORDS (prod_WORDS_v7.py) | Y2's built part | handed in by the day build | V23 row WORDS, column needs: Y2 |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming Y2: -.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading Y2's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). Y2's driver: work_WIN/drive_day_Y2_v4.py 23e2d098aa44f6b7, arguments '{D}', packs style script, MEM 13,000 MB (V23 row Y2).
- The editions of Y2 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_Y2_v1.py | 3d6cb81a17982683 | 2026-10-05T01:26:56Z | older |
| code/prod_Y2_v2.py | 938ccdd985ae62cc | 2026-10-05T06:13:12Z | older |
| code/prod_Y2_v3.py | 3f2f155427b901c0 | 2026-10-05T09:36:21Z | older |
| code/prod_Y2_v4.py | c48d1f17b07c31ed | 2026-10-05T14:18:11Z | in force (V23) |

- The days, from each day folder's parts/Y2.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | Y2.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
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
| 20260720 | 20260720_r3 | prod_Y2_v4.py | 1,725 | 21 | 92451c407f8c76e3 | 8ce6d2965d58254b | EQUAL | 2026-10-05T15:14:21Z | yes |
| 20260721 | 20260721_r5 | prod_Y2_v4.py | 1,500 | 23 | ab7562025d419ea6 | 14c1a0b036826e69 | NO_T5 | 2026-10-05T21:14:49Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_Y2_v4.py | 3,195 | 31 | bca263103cebd7a8 | cd30f9a4c4095411 | EQUAL | 2026-10-05T15:20:22Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. Y2's baseline rows (what the push check will read)

The rows Y2 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| Y2 architecture V1 | registers/ARCH_Y2_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | Y2's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing Y2 | the registers it names | - | - |
| Y2 card V8 | registers/CARD_Y2_V8.md | dd71583efa8f3466 | 2026-10-05T15:23:53Z | T2 (edges_check_v14 --card) | card part 5 | Y2's definition, five parts | before reading or changing Y2 | - | - | - |
| Y2 settings V2 | registers/SETTINGS_Y2_V2.tsv | efc1857d22f06afc | 2026-10-05T09:34:57Z | T1, T2 | card part 5 | the settings as data | read by code/prod_Y2_v4.py | - | - | - |
| Y2 edges V6 | registers/EDGES_Y2_V6.tsv | 0f470d31822036c9 | 2026-10-05T14:17:36Z | T2 | card part 5 | the 33 edge cases as data | T1 and T2 | - | - | - |
| Y2 _quarantine_WIN/prove_Y2_v5.py.syntax_error_docstring | code/_quarantine_WIN/prove_Y2_v5.py.syntax_error_docstring | d58953e6ad061a2c | 2026-10-05T14:19:15Z | - | - | prove_Y2_v5.py (WIN, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 5 = prove_Y2_v4.py for prod_Y2_v4 on prod_Y1_v4 (C | not named by the card in force or V23 | - | - | - |
| Y2 oracle_Y2_v1.py | code/oracle_Y2_v1.py | e04b377aa27ff68b | 2026-10-05T01:25:06Z | - | - | oracle_Y2_v1.py (the JUDGE lane F, 5 Oct 2026). PAPER F258. STEP 3 (test): THE INDEPENDENT READING OF Y2 track_record, w | not named by the card in force or V23 | - | - | - |
| Y2 oracle_Y2_v2.py | code/oracle_Y2_v2.py | e1acc51b32d58f47 | 2026-10-05T06:13:12Z | - | - | oracle_Y2_v2.py (the JUDGE lane FL, 5 Oct 2026). EDITION 2 = oracle_Y2_v1.py on the owner's fire-list ruling (5 Oct 2026 | not named by the card in force or V23 | - | - | - |
| Y2 oracle_Y2_v3.py | code/oracle_Y2_v3.py | 14023c1a53a817bb | 2026-10-05T09:36:21Z | named in card part 5 | card part 5, lines 184, 185, 214 | oracle_Y2_v3.py (P2A, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = oracle_Y2_v2.py on the owner's ruling 5 of 5  | the tests of card part 5 | - | - | - |
| Y2 oracle_Y2_v4.py | code/oracle_Y2_v4.py | 222253cdb788abeb | 2026-10-05T14:19:15Z | named in card part 5 | card part 5, lines 191, 225 | oracle_Y2_v4.py (WIN, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 4 = oracle_Y2_v3.py with the plant item of CARD_Y | the tests of card part 5 | - | - | - |
| Y2 prod_Y2_v1.py | code/prod_Y2_v1.py | 3d6cb81a17982683 | 2026-10-05T01:26:56Z | - | - | prod_Y2_v1.py (the JUDGE lane F, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF Y2 track_record, written from  | history; never for a new build | - | - | - |
| Y2 prod_Y2_v2.py | code/prod_Y2_v2.py | 938ccdd985ae62cc | 2026-10-05T06:13:12Z | - | - | prod_Y2_v2.py (the JUDGE lane FL, 5 Oct 2026). EDITION 2 = prod_Y2_v1.py on the owner's fire-list ruling (5 Oct 2026, 04 | history; never for a new build | - | - | - |
| Y2 prod_Y2_v3.py | code/prod_Y2_v3.py | 3f2f155427b901c0 | 2026-10-05T09:36:21Z | - | - | prod_Y2_v3.py (P2A, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = prod_Y2_v2.py (938ccdd985ae62cc) on the owner's | history; never for a new build | - | - | - |
| Y2 prod_Y2_v4.py | code/prod_Y2_v4.py | c48d1f17b07c31ed | 2026-10-05T14:18:11Z | T1 to T5 (card part 5) | card part 5, lines 180 on | prod_Y2_v4.py (WIN, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 4 = prod_Y2_v3.py (3f2f155427b901c0) on THE FIRE ID | the edition in force (L0B_EDITIONS_V23) | - | - | paths_v1, prod_Y1_v4, prod_stamper_v2 |
| Y2 prove_Y2_v1.py | code/prove_Y2_v1.py | bd13495cefc60420 | 2026-10-05T01:26:56Z | - | - | prove_Y2_v1.py (the JUDGE lane F, 5 Oct 2026). PAPER F258. STEP 3 (test) OF Y2 track_record; a copy of prove_Z1_v1.py wi | not named by the card in force or V23 | - | - | - |
| Y2 prove_Y2_v2.py | code/prove_Y2_v2.py | 6e04a263d0dd49bd | 2026-10-05T06:13:12Z | named in card part 5 | card part 5, lines 193 | prove_Y2_v2.py (the JUDGE lane FL, 5 Oct 2026). EDITION 2 = prove_Y2_v1.py on the owner's fire-list ruling (5 Oct 2026,  | the tests of card part 5 | - | - | - |
| Y2 prove_Y2_v3.py | code/prove_Y2_v3.py | 6458b9c96e64e8ed | 2026-10-05T06:54:00Z | named in card part 5 | card part 5, lines 193, 198 | prove_Y2_v3.py (the JUDGE lane FL, 5 Oct 2026). PAPER F258. EDITION 3 = prove_Y2_v2.py (6e04a263d0dd49bd) with its lines | the tests of card part 5 | - | - | - |
| Y2 prove_Y2_v4.py | code/prove_Y2_v4.py | e26b0df8b19125bc | 2026-10-05T09:36:50Z | named in card part 5 | card part 5, lines 184, 215 | prove_Y2_v4.py (P2A, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 4 = prove_Y2_v3.py (6458b9c96e64e8ed) for prod_Y2_ | the tests of card part 5 | - | - | - |
| Y2 prove_Y2_v6.py | code/prove_Y2_v6.py | af23654cb74427e1 | 2026-10-05T14:19:37Z | named in card part 5 | card part 5, lines 226, 227 | prove_Y2_v6.py (WIN, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 6 = prove_Y2_v4.py for prod_Y2_v4 on prod_Y1_v4 (C | the tests of card part 5 | - | - | - |
| Y2 prove_Y2_v7.py | code/prove_Y2_v7.py | 47201bb6c44d562f | 2026-10-05T14:42:02Z | named in card part 5 | card part 5, lines 224, 226 | prove_Y2_v7.py (WIN, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 7 = prove_Y2_v6.py (af23654cb74427e1) with its two | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_WIN/drive_day_Y2_v4.py 23e2d098aa44f6b7; work_FL/JOB5130.log 8c4763676e8fd5b0; work_FL/brk_y2_list3.py 540f526263588345; work_FL/y2_split_v1.py 59c46cef7563088b; work_WIN/JOB6711.log 9c496c368e797fa2; work_WIN/drive_l0b_Y2_v4.py ab4c9748ed5119aa.
The shared pieces it runs on get their rows in the unit's SHARED table: code/paths_v1.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of Y2 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 119 (2026-10-07T13:20:22Z, INSTALL): prod_Y2_v5.py 0a0e474dead7785f; driver ${DATA_DRIVE}/judge_scratch/work_A1E/speed/y/drive_day_Y2_v7.py 0f7adafad7d2d541; card CARD_Y2_V9.md 34916f3e0739e26f; status IN.

### 11a. Every installed row of Y2, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 52 | 2026-10-07T00:39:53Z | SEED | prod_Y2_v5.py | 0a0e474dead7785f | drive_day_Y2_v6.py | d2881b8028b3a749 | CARD_Y2_V9.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V27 (DB2, board drv): driver edition, tests 8502 (37-coin root 20 Jul: rc 0, 1,725 rows, 21 coins, T5 beside, NO_T5) and 8516 (real root: rows f75107cee73395be = 20260720_r4; T5 63ec1506da34e066 is NOT the recorded 8ce6d2965d58254b even here: edition 4 would stop today on the real root too); V7: WIN ... |
| 119 | 2026-10-07T13:20:22Z | INSTALL | prod_Y2_v5.py | 0a0e474dead7785f | drive_day_Y2_v7.py | 0f7adafad7d2d541 | CARD_Y2_V9.md | IN | INSTALL PASS Y2 prod_Y2_v5.py 0a0e474dead7785f jobs 8673; card CARD_Y2_V9.md 34916f3e0739e26f | A1E SPEED: 21 Jul r7 was 119.4 s, cpu 58.1, peak 11,659 MB; job 8912: 0.57 s, cpu 0.49, peak 110 MB; T5 bodies EQUAL 20 Jul r7 f75107cee73395be, 21 Jul r7 b5c4685df19e4674 |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_Y2_v1.py | 3d6cb81a17982683 | never | prod_Y2_v1.py (the JUDGE lane F, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF Y2 track_record, written from its card |
| prod_Y2_v2.py | 938ccdd985ae62cc | never | prod_Y2_v2.py (the JUDGE lane FL, 5 Oct 2026). EDITION 2 = prod_Y2_v1.py on the owner's fire-list ruling (5 Oct 2026, 04:40 UTC): the fires are the engine's CUSUM EXHAUSTION triggers, Y1 edition 3's E:<fid> rows (prod_Y1_v2); the replay is never read; Y1's positions beside ('<S>.positions_off') are  ... |
| prod_Y2_v3.py | 3f2f155427b901c0 | never | prod_Y2_v3.py (P2A, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = prod_Y2_v2.py (938ccdd985ae62cc) on the owner's ruling 5 of 5 Oct 2026 08:50Z (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100; DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52 rows 1, 26 to 34), from |
| prod_Y2_v4.py | c48d1f17b07c31ed | never | prod_Y2_v4.py (WIN, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 4 = prod_Y2_v3.py (3f2f155427b901c0) on THE FIRE ID FORM, from |
| prod_Y2_v5.py | 0a0e474dead7785f | 52, 119 | prod_Y2_v5.py (HCK2 for the JUDGE, 6 Oct 2026; PAPER F258). EDITION 5, IMPORT ONLY (FOR HCK2 22:22:56Z; FOR ALL 21:41:50Z) = |

A new edition of Y2 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
