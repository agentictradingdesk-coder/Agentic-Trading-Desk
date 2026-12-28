# C6 market_motion: the architecture document (edition 3)

Edition 3 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_C6_V2.md 6994b109beba7825 with ONLY section 11 added (every edition of C6, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.

**Edition 2 of this document (CLK for the JUDGE, 7 Oct 2026; SPEED; the owner, 6 Oct 2026: the architecture document is updated whenever a producer is modified).** It names in section 0 the cut edition code/prod_C6_v5.py c4ba277f91dd6372 (prod_C6_v4.py 5a1774d9b7116f73 plus V1, V2, C7 = V3.V1, V3.V2, V3.C7 for its readers) (edition 1 of this document, registers/ARCH_C6_V1.md 82c6767d967b2556, named prod_C6_v3.py 5a720484f537ddf0), the card edition 5 and its row (style parts, needs C7, argv part_C7=@C7:0 packs_new=- workers=8 digest=digest_rows_v1, links mklinks:-2:0). The method is unchanged except where C7's rows come from: run_day reads C7's built part (read_part: banner, an edition of C7 with a row, the text sha16 against parts/C7.manifest.tsv; restore: the 8 fields as C7 gave them) and calls prod_C6_v3.day(D, packs_new, workers, inputs={'C7': {D: rows}, 'manifest': the part's line}); prod_C6_v2's day then skips prod_C7_v1.day. Sections 1 on are edition 1's text unchanged (their card line numbers point to card edition 4: a line n of edition 4 is line n + 3 of edition 5).

## 0. In force from the speed install (CLK's row file work_CLK/speed/install/ROW_C6_V5.tsv; the edition before: prod_C6_v3.py 5a720484f537ddf0, row 15)

| piece | file | sha16 |
|---|---|---|
| card (edition 5, 352 lines) | registers/CARD_C6_V5.md | 961767ab40b1bd39 |
| settings | registers/SETTINGS_C6_V2.tsv | ca847d981b0838f6 |
| edge cases (90) | registers/EDGES_C6_V4.tsv | 734d8fc4b3eefd39 |
| producer (the cut edition, its own driver) | code/prod_C6_v5.py | c4ba277f91dd6372 |
| the edition it imports whole | code/prod_C6_v3.py | 5a720484f537ddf0 |
| the list of its names (26) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 405 to 430 | f0d591017d6df718 |

Kind basic, needs C7, MEM 11700 MB, cores 0.9 (the row; T5 job 9091 on edition 4: peak 10,556 MB plus 10 percent, job 9132 on edition 5: 10,109 and 7,893 MB; cpu 41.2 s over 47.3 s). Its pass: the card's line 'INSTALL PASS C6 prod_C6_v5.py c4ba277f91dd6372 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9132,9115,9107,9091'.

## 1. What it is (card part 1, lines 7 to 90)

| question | card lines |
|---|---|
| What it is | 9 to 10 |
| What it is used for | 11 to 12 |
| How to read it | 13 to 22 |
| Who reads it today, and by what rule | 23 to 44 |
| The five decisions | 45 to 54 |
| The settings | 55 to 71 |
| The scale and the limits | 72 to 90 |

## 2. The metrics: 26 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 127 to 183). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_C6_V4.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/C6.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 405 | 59 | 11, 14, 20, 27, 29, 32, 49, 76 | 108, 122, 132, 134, 140, 151, 152, 153, 155 | E1 E2 E3 E4 E7 E26 E28 E36 E50 E60 E61 E62 E63 E64 E67 E68 E75 E79 (18) | 60 s / 60 s | YES | vel | yes |
| S01.quotes_off | 406 | 59 | 11, 14, 20, 27, 29, 32, 49, 76 | 101, 108, 122, 132, 134, 140, 148, 151, 152, 153, 155 | E79 (1) | 60 s / 60 s | YES | - | yes |
| S02 | 407 | 60 | 11, 14, 20, 27, 28, 29, 30, 49, 51, 77 | 108, 122, 132, 135, 140, 151, 152, 153, 155 | E1 E28 E60 E62 E63 E64 E68 E72 (8) | 60 s / 60 s | YES | accel | yes |
| S02.quotes_off | 408 | 60 | 11, 14, 20, 27, 28, 29, 30, 49, 51, 77 | 101, 108, 122, 132, 135, 140, 148, 151, 152, 153, 155 | none (0) | 60 s / 60 s | YES | - | yes |
| S03 | 409 | 61 | 11, 15, 20, 27, 28, 31, 49, 51, 78, 88 | 108, 122, 132, 136, 140, 151, 152, 153, 155, 172 | E1 E28 E38 E60 E64 E72 (6) | 60 s / 60 s | YES | accel_z | yes |
| S03.mad_off | 410 | 61 | 11, 15, 20, 27, 28, 31, 49, 51, 78, 88 | 108, 122, 132, 136, 140, 151, 152, 153, 155, 172, 173 | E64 (1) | 60 s / 60 s | YES | - | yes |
| S03.quotes_off | 411 | 61 | 11, 15, 20, 27, 28, 31, 49, 51, 78, 88 | 101, 108, 122, 132, 136, 140, 148, 151, 152, 153, 155, 172 | none (0) | 60 s / 60 s | YES | - | yes |
| S04 | 412 | 62 | 11, 15, 20, 27, 28, 36, 37, 50, 79 | 101, 108, 122, 132, 137, 140, 142, 148, 151, 152, 153, 155, 172 | E1 E4 E28 E60 E64 (5) | 60 s / 60 s | YES | stretch_z | yes |
| S04.mad_off | 413 | 62 | 11, 15, 20, 27, 28, 36, 37, 50, 79 | 101, 108, 122, 132, 137, 140, 142, 148, 151, 152, 153, 155, 172, 173 | E64 (1) | 60 s / 60 s | YES | - | yes |
| S04.quotes_off | 414 | 62 | 11, 15, 20, 27, 28, 36, 37, 50, 79 | 101, 108, 122, 132, 137, 140, 142, 148, 151, 152, 153, 155, 172 | none (0) | 60 s / 60 s | YES | - | yes |
| S05 | 415 | 63 | 11, 16, 20, 29, 33, 39, 50, 80 | 108, 122, 132, 138, 140, 151, 152, 153, 155, 174 | E1 E2 E3 E4 E7 E8 E9 E16 E26 E28 E30 E36 E38 E47 E48 E49 E50 E60 E61 E64 E67 E68 E68a E69 E72 E75 E79 (27) | 60 s / 60 s | YES | pos_6h | yes |
| S05.quotes_off | 416 | 63 | 11, 16, 20, 29, 33, 39, 50, 80 | 101, 108, 122, 132, 138, 140, 148, 151, 152, 153, 155, 174 | E26 E79 (2) | 60 s / 60 s | YES | - | yes |
| S06 | 417 | 64 | 11, 16, 20, 41, 53, 81 | 108, 122, 132, 139, 140, 151, 152, 153, 155, 174 | E1 E2 E3 E4 E7 E8 E16 E28 E40 E47 E48 E49 E60 E61 E62 E64 E67 E68 E68a E69 E70 E71 E75 (23) | 60 s / 60 s | YES | run_min | yes |
| S06.first_off | 418 | 64 | 11, 16, 20, 41, 53, 81 | 108, 122, 132, 139, 140, 151, 152, 153, 155, 174, 175 | E28 E60 E64 E69 (4) | 60 s / 60 s | YES | - | yes |
| S06.quotes_off | 419 | 64 | 11, 16, 20, 41, 53, 81 | 101, 108, 122, 132, 139, 140, 148, 151, 152, 153, 155, 174 | none (0) | 60 s / 60 s | YES | - | yes |
| S07 | 420 | 65 | 11, 18, 20, 38, 40, 53, 82 | 101, 102, 108, 122, 141, 142, 148, 151, 152, 153, 155, 161, 163 | E1 E9 E28 E48 E50 E75 N1a N1b N1c N1d N1e N1f N1g N1h N1i N1j N1k N1l N2a N2b N3a N3b N3c N3d N4 N5 N7 N8 E90 E91 E92 E93 E94 E95 (34) | 60 s / 60 s | YES | heat | yes |
| S07.quotes_off | 421 | 65 | 11, 18, 20, 38, 40, 53, 82 | 101, 102, 108, 122, 141, 142, 148, 151, 152, 153, 155, 161, 163 | E95 (1) | 60 s / 60 s | YES | - | yes |
| S08 | 422 | 66 | 11, 17, 20, 33, 34, 35, 51, 83, 88 | 98, 100, 108, 122, 140, 149, 150, 151, 152, 153, 155 | E1 E21 E28 E30 E50 E81 E82 E83 E84 E85 E86 E87 (12) | 60 s / 60 s | YES | persist_h | yes |
| S08.ceil_off | 423 | 66 | 11, 17, 20, 33, 34, 35, 51, 83, 88 | 98, 100, 108, 122, 140, 149, 150, 151, 152, 153, 155, 177 | E83 (1) | 60 s / 60 s | YES | - | yes |
| S08.quotes_off | 424 | 66 | 11, 17, 20, 33, 34, 35, 51, 83, 88 | 98, 100, 101, 108, 122, 140, 148, 149, 150, 151, 152, 153, 155 | E86 (1) | 60 s / 60 s | YES | - | yes |
| S09 | 425 | 67 | 11, 39, 43, 84 | 116, 157 | E1 E28 E50 E100 E101 E102 E120 (7) | once a day / 60 s | NO | pos_top | yes |
| S10 | 426 | 68 | 11, 39, 43, 85 | 116, 158 | E1 E28 E50 E100 E101 E102 (6) | once a day / 60 s | NO | pos_bottom | yes |
| S11 | 427 | 69 | 11, 40, 43, 86 | 102, 105, 116, 122, 159, 161, 181 | E1 E28 E50 E100 E101 E103 E104 E105 E106 E107 E108 E109 E110 E111 E112 E113 E114 E115 E116 E117 E118 E119 E120 E121 (24) | once a day / 60 s | NO | hot_heat | yes |
| S11.interp_off | 428 | 69 | 11, 40, 43, 86 | 102, 105, 116, 122, 159, 161, 166, 181, 182 | E100 E101 E103 E106 E107 E108 E109 E110 E111 E112 E113 E114 E115 E117 E119 (15) | once a day / 60 s | NO | - | yes |
| S12 | 429 | 70 | 11, 40, 43, 86 | 102, 105, 116, 122, 159, 161, 181 | E1 E28 E50 E100 E103 E116 E117 E118 (8) | once a day / 60 s | NO | hot_dial_2h | yes |
| S12.interp_off | 430 | 70 | 11, 40, 43, 86 | 102, 105, 116, 122, 159, 161, 166, 181, 182 | E116 E117 (2) | once a day / 60 s | NO | - | yes |

Notes, each with its source:
- 26 of the 26 register names are built on 21 Jul.
- 6 names have a ruled clock other than the clock built today: S09, S10, S11, S11.interp_off, S12, S12.interp_off (the register's column clock_why, on each name's row, says why).
- Fifths NO (register column fifths): 6 names: S09, S10, S11, S11.interp_off, S12, S12.interp_off.
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): section 1 "Read by a word family, or through a setting a chain reads (first)": #5 "C6 (label floor) pos_top" kept (card line 3, 39, 43, 67, 84, 157, setting S09); #6 "C6 (label floor) pos_bottom" kept (card line 3, 39, 43, 68, 85, 158, setting S10); #7 "C6 (label floor) hot_heat" kept (card line 3, 40, 43, 69, 86, 159, setting S11); #8 "C6 (label floor) hot_dial_2h" kept (card line 3, 40, 43, 70, 86, 159, setting S12).

## 3. Inputs (card part 2, lines 91 to 126)

- Part 2's headings: **Inputs** line 93; **Outputs** line 107.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_C6_v3.py): prod_C6_v2 (NOT the edition in force: prod_C6_v3.py).
- Its driver work_DB2/drivers_v1/drive_l0b_C6v3_day.py (sha16 on disk e8fcafef59a92357) names: prod_C6_v1 (NOT the edition in force: prod_C6_v3.py); prod_C6_v2 (NOT the edition in force: prod_C6_v3.py); prod_C6_v3 (the edition in force); prod_C7_v1 (the edition in force).
- Code of code/ it imports: prod_C6_v2.py ebca56b53e19db5b.
- Settings files its code names: SETTINGS_C6_V2.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/C6.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 6881 | - |
| driver | drive_l0b_C6v3_day.py | e8fcafef59a92357 |
| driver | day_build_v25.py | be9535529946ec83 |
| edition | prod_C6_v3.py | 5a720484f537ddf0 |
| settings | SETTINGS_C6_V2.tsv | ca847d981b0838f6 |
| marker | book_ticker_v2_20260719 | b1a76e4c47efc0bc |
| marker | book_ticker_v2_20260720 | a528b4c18de6212e |
| marker | book_ticker_v2_20260721 | 09b2a6c4ca82d979 |
| marker | quotes_v2_20260719 | a372d213623b435f |
| marker | quotes_v2_20260720 | 47c15cbddcedc911 |
| marker | quotes_v2_20260721 | 81d7b59c8c5944d3 |
| links | pn_C6_6881_r2 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 91 to 126)

- Part 2's output lines: **Outputs** line 107.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): C6.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/C6.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/C6.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/C6.manifest.tsv of each day folder: 37,440 rows, 26 names, 2 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721, 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming C6: 154, 206, 212, 241, 537, 538, 539.

## 5. How it is computed (card part 3, lines 127 to 183)

- Part 3's headings: **Source.** line 129; **Processing.** line 131; **OPEN choices** line 169.
- In the code: 21 lines marked '# M:' (21 different names) in code/prod_C6_v3.py (grep).
- Lines of the card holding the word OPEN: 5, 169.

## 6. Edge cases (card part 4, lines 184 to 297; registers/EDGES_C6_V4.tsv 734d8fc4b3eefd39)

- 90 cases in EDGES_C6_V4.tsv: 22 shared input cases (N ids) and 68 own cases (E ids).
- Part 4's headings: **Shared: A1's stream cases, by A1's ids, planted on BTC's book_ticker** line 188; **C6's own cases:** line 212; **Heat (S07), built on C7: the input cases (N, STEP1_LEAN_SKILL_V3 part 4) and its** line 238; **The label floors (S09 to S12), edition 4.** line 271.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 298 to 339)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 302 | "each case planted as real book_ticker and quotes files (plant_Q3_v1.py), run through the producer (edition 3: prove_C6_v3.py through prod_C6_v2.py, C7's rows computed by prod_C7_v1 on the same planted" |
| T2 Two readings | 303 | "each case through the independent reading (edition 3: oracle_C6_v4.py, oracle_C6_v3 for S01 to S06 and S08, heat from the C7 reading oracle_C7_v2, in decimals): edges_check_v14.py --card --selftest / " |
| Breaks | 304 | "one rule of the producer changed in memory (the samples of the robust z, its 1.4826, the last time at the low, the tenth's size, the 30 minutes of accel; edition 3: heat's order of reasons, its roundi" |
| T3 Real day | 305 | "17 Sep: every setting and variant at every minute end against the reading's rules on the day's rows (oracle_C6_v2.real_day, on the runner; edition 3: oracle_C6_v4.real_day, oracle_C6_v3's rows with S0" |
| T4 Stamps and empties | 306 | "every value of T3 through stamp_rows / the 8 stamps filled; empty never 0; known_at never after as_of" |
| T5 Same bytes | 307 | "day() run twice on 17 Sep (edition 3: once with C7's rows as the argument, once with C6 calling C7 itself) / the same hash, the manifests equal" |
| T6 Levels | 308 | "from T3 / the scale written into part 1 (a later edition)" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 303, 311, 321, 331 |
| code/oracle_C6_v4.py | 8c048cfe1b95e642 | 303, 321 |
| code/oracle_C6_v5.py | 82754cda13c99af7 | 331 |
| code/plant_Q3_v1.py | 7642150e5ba76d44 | 302 |
| code/prod_C6_v2.py | ebca56b53e19db5b | 302 |
| code/prove_C6_v1.py | fe6543c9f35f66c0 | 312, 313 |
| code/prove_C6_v3.py | 958ed15f0c774863 | 302, 322 |
| code/prove_C6_v4.py | eb827a5f0647974e | 332 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 5031 | orch1_20260817/runner/Q_JUDGE/logs/5031_judge_C6_realday.status; orch1_20260817/runner/Q_JUDGE/logs/5031_judge_C6_realday.log | 315 |
| 5090 | orch1_20260817/runner/Q_FAST/logs/5090_judge_C6H_t1_breaks.log; orch1_20260817/runner/Q_FAST/logs/5090_judge_C6H_t1_breaks.status | 322 |
| 5091 | orch1_20260817/runner/Q_JUDGE/logs/5091_judge_C6H_realday.status; orch1_20260817/runner/Q_JUDGE/logs/5091_judge_C6H_realday.log | 324 |
| 6011 | orch1_20260817/runner/Q_V1/logs/6011_judge_C6_t2_t1_breaks1.status; orch1_20260817/runner/Q_V1/logs/6011_judge_C6_t2_t1_breaks1.log | 331, 332 |
| 6012 | orch1_20260817/runner/Q_JUDGE/logs/6012_judge_C6_t1_breaks2.status; orch1_20260817/runner/Q_JUDGE/logs/6012_judge_C6_t1_breaks2.log | 332 |
| 6013 | orch1_20260817/runner/Q_HEAVY/logs/6013_judge_C6_realday.log; orch1_20260817/runner/Q_HEAVY/logs/6013_judge_C6_realday.status | 334, 336 |
| 6032 | orch1_20260817/runner/Q_JUDGE/logs/6032_judge_l0b_C6_20260720.log; orch1_20260817/runner/Q_JUDGE/logs/6032_judge_l0b_C6_20260720.status | 338 |
| 6033 | orch1_20260817/runner/Q_V2/logs/6033_judge_l0b_C6.status; orch1_20260817/runner/Q_V2/logs/6033_judge_l0b_C6.log | 338 |

## 8. Interfaces: who reads C6, and how

| reader | what it reads | how | source |
|---|---|---|---|
| PREP_LVF_A2 (fill_LV5_v1.py) | the code of prod_C6_v3 (an import) | fill_LV5_v1.py imports prod_C6_v3: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_A4 (fill_LV5_v1.py) | the code of prod_C6_v3 (an import) | fill_LV5_v1.py imports prod_C6_v3: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_B1 (fill_LV5_v1.py) | the code of prod_C6_v3 (an import) | fill_LV5_v1.py imports prod_C6_v3: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_C4C6 (fill_LV5_v1.py) | the code of prod_C6_v3 (an import) | fill_LV5_v1.py imports prod_C6_v3: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_C5 (fill_LV5_v1.py) | the code of prod_C6_v3 (an import) | fill_LV5_v1.py imports prod_C6_v3: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_D2 (fill_LV5_v1.py) | the code of prod_C6_v3 (an import) | fill_LV5_v1.py imports prod_C6_v3: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_D3 (fill_LV5_v1.py) | the code of prod_C6_v3 (an import) | fill_LV5_v1.py imports prod_C6_v3: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_D4 (fill_LV5_v1.py) | the code of prod_C6_v3 (an import) | fill_LV5_v1.py imports prod_C6_v3: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_E1 (fill_LV5_v1.py) | the code of prod_C6_v3 (an import) | fill_LV5_v1.py imports prod_C6_v3: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_E3 (fill_LV5_v1.py) | the code of prod_C6_v3 (an import) | fill_LV5_v1.py imports prod_C6_v3: the edition in force |  grep of fill_LV5_v1.py |
| PREP_LVF_Y3 (fill_LV5_v1.py) | the code of prod_C6_v3 (an import) | fill_LV5_v1.py imports prod_C6_v3: the edition in force |  grep of fill_LV5_v1.py |
| FIFTHS (prod_FIFTHS_v6.py) | C6's built part | handed in by the day build | V23 row FIFTHS, column needs: C6 |
| HEALTH (prod_HEALTH_v5.py) | C6's built part | handed in by the day build | V23 row HEALTH, column needs: C6 |
| LEVELS, through PREP_LVF_C4C6 (fill_LV5_v1.py) | C6's values for the LEVELS fill | the PREP row runs before LEVELS in the day build | V23 rows PREP_LVF_C4C6 and LEVELS, column needs |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- Name only, no import line (a docstring, a comment or a string; nothing read through it): the edition or driver of LEVELS names prod_C6_v3.
- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming C6: 8, 36.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading C6's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). C6's driver: work_DB2/drivers_v1/drive_l0b_C6v3_day.py e8fcafef59a92357, arguments '{D} {PN}', packs style pn, MEM 14,100 MB (V23 row C6).
- The editions of C6 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_C6_v1.py | 5d2e3bd78c0a7d9e | 2026-10-05T01:08:11Z | older |
| code/prod_C6_v2.py | ebca56b53e19db5b | 2026-10-05T05:40:57Z | older |
| code/prod_C6_v3.py | 5a720484f537ddf0 | 2026-10-05T09:25:16Z | in force (V23) |

- The days, from each day folder's parts/C6.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | C6.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_C6_v3.py | 37,440 | 2 | e832886dd8b4936c | 819d291919ef8ccb | NO_T5 | 2026-10-05T15:34:53Z | yes |
| 20260707 | 20260707_r3 | prod_C6_v3.py | 37,440 | 2 | a7b26f029020182b | 4124ffce105b0439 | NO_T5 | 2026-10-05T15:55:21Z | yes |
| 20260708 | 20260708_r3 | prod_C6_v3.py | 37,440 | 2 | 789e3e8d9ba182c3 | e42a12ab5845b07f | NO_T5 | 2026-10-05T16:15:08Z | yes |
| 20260709 | 20260709_r3 | prod_C6_v3.py | 37,440 | 2 | 7f349c0c6b24f93f | 6411820072e1c9dd | NO_T5 | 2026-10-05T16:35:10Z | yes |
| 20260710 | 20260710_r3 | prod_C6_v3.py | 37,440 | 2 | d6545750d9890665 | 8f08b5e51a88c669 | NO_T5 | 2026-10-05T16:50:20Z | yes |
| 20260711 | 20260711_r3 | prod_C6_v3.py | 37,440 | 2 | e845a462808b756e | 4d4b3f47182dd57c | NO_T5 | 2026-10-05T16:25:47Z | yes |
| 20260712 | 20260712_r3 | prod_C6_v3.py | 37,440 | 2 | f29bb7f2722197a3 | d73e3488f1c0e09b | NO_T5 | 2026-10-05T16:03:56Z | yes |
| 20260713 | 20260713_r3 | prod_C6_v3.py | 37,440 | 2 | 1fabf57b81aaf352 | 01d20a3e735a7c76 | NO_T5 | 2026-10-05T15:34:44Z | yes |
| 20260714 | 20260714_r3 | prod_C6_v3.py | 37,440 | 2 | 4e0a9f4316f381d6 | 9e122b92efe1dcfa | NO_T5 | 2026-10-05T15:20:04Z | yes |
| 20260715 | 20260715_r3 | prod_C6_v3.py | 37,440 | 2 | 9f816b5b28c1be56 | 7ba5d854bb9ce9e1 | NO_T5 | 2026-10-05T15:06:16Z | yes |
| 20260716 | 20260716_r3 | prod_C6_v3.py | 37,440 | 2 | 3c939e8572216ab8 | 2cea3b1572fc3091 | NO_T5 | 2026-10-05T14:50:09Z | yes |
| 20260717 | 20260717_r3 | prod_C6_v3.py | 37,440 | 2 | 64015ad4d73735d9 | f2d7e069f8251617 | NO_T5 | 2026-10-05T14:15:11Z | yes |
| 20260718 | 20260718_r3 | prod_C6_v3.py | 37,440 | 2 | c103005f09f46d2b | 3b2c95e6be47b2f2 | NO_T5 | 2026-10-05T13:56:43Z | yes |
| 20260719 | 20260719_r3 | prod_C6_v3.py | 37,440 | 2 | ab794f613acb5330 | 69b1e7eab0ac0db9 | NO_T5 | 2026-10-05T13:53:06Z | yes |
| 20260720 | 20260720_r3 | prod_C6_v3.py | 37,440 | 2 | 54d9148ca0950df1 | 935d23a5cdaaa66d | NO_T5 | 2026-10-05T10:16:57Z | yes |
| 20260721 | 20260721_r5 | prod_C6_v3.py | 37,440 | 2 | 1e79e6553e3ab230 | 81e5a0d60ac257d3 | NO_T5 | 2026-10-05T21:07:06Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_C6_v3.py | 37,440 | 2 | 8d67ebb627bfc0bf | 0981aff029e86ec6 | EQUAL | 2026-10-05T10:07:04Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. C6's baseline rows (what the push check will read)

The rows C6 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| C6 architecture V1 | registers/ARCH_C6_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | C6's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing C6 | the registers it names | - | - |
| C6 card V4 | registers/CARD_C6_V4.md | 14e8e4f75b954c8c | 2026-10-05T10:10:44Z | T2 (edges_check_v14 --card) | card part 5 | C6's definition, five parts | before reading or changing C6 | - | - | - |
| C6 settings V2 | registers/SETTINGS_C6_V2.tsv | ca847d981b0838f6 | 2026-10-05T09:23:52Z | T1, T2 | card part 5 | the settings as data | read by code/prod_C6_v3.py | - | - | - |
| C6 edges V4 | registers/EDGES_C6_V4.tsv | 734d8fc4b3eefd39 | 2026-10-05T09:35:56Z | T2 | card part 5 | the 90 edge cases as data | T1 and T2 | - | - | - |
| C6 oracle_C6_v1.py | code/oracle_C6_v1.py | 9b26c4521db04dbb | 2026-10-05T00:56:44Z | - | - | oracle_C6_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test), the independent reading of C6 market_motion, wr | not named by the card in force or V23 | - | - | - |
| C6 oracle_C6_v2.py | code/oracle_C6_v2.py | cdd24990c0fd2bbc | 2026-10-05T01:02:12Z | - | - | oracle_C6_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (9b26c4521db04dbb) with stretch_z comput | not named by the card in force or V23 | - | - | - |
| C6 oracle_C6_v3.py | code/oracle_C6_v3.py | a06bb7f5a3dd6a8c | 2026-10-05T01:15:48Z | - | - | oracle_C6_v3.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = edition 2 (cdd24990c0fd2bbc) + real_day(), the sam | not named by the card in force or V23 | - | - | - |
| C6 oracle_C6_v4.py | code/oracle_C6_v4.py | 8c048cfe1b95e642 | 2026-10-05T05:40:57Z | named in card part 5 | card part 5, lines 303, 321 | oracle_C6_v4.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 4 = edition 3 (a06bb7f5a3dd6a8c, imported as it is: pa | the tests of card part 5 | - | - | - |
| C6 oracle_C6_v5.py | code/oracle_C6_v5.py | 82754cda13c99af7 | 2026-10-05T09:35:56Z | named in card part 5 | card part 5, lines 331 | oracle_C6_v5.py (P1B for the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 5 = edition 4 (oracle_C6_v4.py 8c048cfe1b95e64 | the tests of card part 5 | - | - | - |
| C6 prod_C6_v1.py | code/prod_C6_v1.py | 5d2e3bd78c0a7d9e | 2026-10-05T01:08:11Z | - | - | prod_C6_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C6 market_motion, written from i | history; never for a new build | - | - | - |
| C6 prod_C6_v2.py | code/prod_C6_v2.py | ebca56b53e19db5b | 2026-10-05T05:40:57Z | - | - | prod_C6_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build), EDITION 2 OF THE PRODUCER OF C6 market_motion, w | history; never for a new build | - | - | - |
| C6 prod_C6_v3.py | code/prod_C6_v3.py | 5a720484f537ddf0 | 2026-10-05T09:25:16Z | T1 to T5 (card part 5) | card part 5, lines 298 on | prod_C6_v3.py (P1B for the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build), EDITION 3 OF THE PRODUCER OF C6 market_m | the edition in force (L0B_EDITIONS_V23) | - | - | prod_C6_v2 |
| C6 prove_C6_v1.py | code/prove_C6_v1.py | fe6543c9f35f66c0 | 2026-10-05T01:09:00Z | named in card part 5 | card part 5, lines 312, 313 | prove_C6_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. prove_C4_v1.py (9acf809c2f1bdbe5) for C6 market_motion: prod_C6 | the tests of card part 5 | - | - | - |
| C6 prove_C6_v2.py | code/prove_C6_v2.py | b5bb012313b05c26 | 2026-10-05T01:16:24Z | - | - | prove_C6_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (fe6543c9f35f66c0) + --real D: day() run | not named by the card in force or V23 | - | - | - |
| C6 prove_C6_v3.py | code/prove_C6_v3.py | 958ed15f0c774863 | 2026-10-05T05:44:19Z | named in card part 5 | card part 5, lines 302, 322 | prove_C6_v3.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = prove_C6_v2.py (b5bb012313b05c26) for prod_C6_v2.py | the tests of card part 5 | - | - | - |
| C6 prove_C6_v4.py | code/prove_C6_v4.py | eb827a5f0647974e | 2026-10-05T09:39:09Z | named in card part 5 | card part 5, lines 332 | prove_C6_v4.py (P1B for the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 4 = prove_C6_v3.py (958ed15f0c774863) for prod_ | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_DB2/drivers_v1/drive_l0b_C6v3_day.py e8fcafef59a92357.
The shared pieces it runs on get their rows in the unit's SHARED table: none; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of C6 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 165 (2026-10-07T17:39:31Z, INSTALL): prod_C6_v5.py c4ba277f91dd6372; driver ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/prod_C6_v5.py c4ba277f91dd6372; card CARD_C6_V5.md 961767ab40b1bd39; status IN.

### 11a. Every installed row of C6, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 15 | 2026-10-07T00:39:53Z | SEED | prod_C6_v3.py | 5a720484f537ddf0 | drive_l0b_C6v3_day.py | e8fcafef59a92357 | CARD_C6_V4.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | NEWEST edition (V3): edition prod_C6_v3.py (P1B; the same call as drive_l0b_C6v3.py) |
| 157 | 2026-10-07T14:38:22Z | INSTALL | prod_C6_v5.py | c4ba277f91dd6372 | prod_C6_v5.py | c4ba277f91dd6372 | CARD_C6_V5.md | IN | INSTALL PASS C6 prod_C6_v5.py c4ba277f91dd6372 jobs 9132,9115,9107,9091; card CARD_C6_V5.md 961767ab40b1bd39 | SPEED cut edition (CLK, 7 Oct 2026): prod_C6_v5 = v3 with C7 read from its built part, and V1 for fill_LV5_v10 (CARD_C6_V5); T5 job 9132: 19 Jul 9e65ce6345c00711 and 20 Jul ec03c2d56f3840c6, the finals byte for byte; cpu 42.8 / 46.4 s; readers job 9132 ALL PASS; the edition before: NEWEST edition (V ... |
| 165 | 2026-10-07T17:39:31Z | INSTALL | prod_C6_v5.py | c4ba277f91dd6372 | prod_C6_v5.py | c4ba277f91dd6372 | CARD_C6_V5.md | IN | INSTALL PASS C6 prod_C6_v5.py c4ba277f91dd6372 jobs 9132,9115,9107,9091; card CARD_C6_V5.md 961767ab40b1bd39 | CLK: C6 v5 with 4 workers (row 157 had 8: peak 21,106 MB in r11; test pool 9353: rc 0, 4.7 s, cpu 11.7 s, 5,732 MB); the same code, edition, card and values |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_C6_v1.py | 5d2e3bd78c0a7d9e | never | prod_C6_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C6 market_motion, written from its card |
| prod_C6_v2.py | ebca56b53e19db5b | never | prod_C6_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build), EDITION 2 OF THE PRODUCER OF C6 market_motion, written from |
| prod_C6_v3.py | 5a720484f537ddf0 | 15 | prod_C6_v3.py (P1B for the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build), EDITION 3 OF THE PRODUCER OF C6 market_motion, |
| prod_C6_v5.py | c4ba277f91dd6372 | 157, 165 | prod_C6_v5.py (CLK for the JUDGE, 7 Oct 2026 14:2xZ; FOR CLK 14:05:59Z: each new edition goes in with its readers). EDITION 5 = |

A new edition of C6 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
