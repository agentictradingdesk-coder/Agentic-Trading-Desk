# C1 price_return: the architecture document (edition 4)

Edition 4 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_C1_V3.md d99c21b36baf1153 with ONLY section 11 added (every edition of C1, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.


**Edition 2 of this document (ARC, 6 Oct 2026, FOR ARC 21:52:59Z, E1R (N) 21:49:49Z).** It names the edition of the rebuild of 20 and 21 Jul in section 0: code/prod_C1_v4.py cea2f4525d925542 (edition 1 of this document, registers/ARCH_C1_V1.md 72ffbf569848d32e, named prod_C1_v3.py 9e8be90c7710975f). Sections 1 to 10 below are edition 1's text unchanged: their card line numbers point to the card edition 1 named, not to registers/CARD_C1_V10.md; re-pointing them to this card is the next edition of this document (a gap, written). As implemented on 6 Oct 2026.

**Edition 3 of this document (CLK for the JUDGE, 7 Oct 2026; SPEED; the owner, 6 Oct 2026: the architecture document is updated whenever a producer is modified).** It names in section 0 the speed edition code/prod_C1_v5.py 0164fa25868ba78e (edition 2 of this document, registers/ARCH_C1_V2.md 7b20975fecd2a232, named prod_C1_v4.py cea2f4525d925542), its module code/pool_budget_v2.py 387efcfaa653891e, the card edition 11 and the driver v5. The method is unchanged except: _run takes budget_mb (pool_budget_v2.run, the expected peak of a coin from its book_ticker packs of D-1 and D); day() calls _rows_free (= _rows with each coin's non-market results deleted from its result dict once their rows are made). Sections 1 on are edition 1's text unchanged (a gap, written, as in edition 2).

## 0. In force from the speed install (CLK's row file work_CLK/speed/install/ROW_C1_V11.tsv; the edition before: prod_C1_v4.py cea2f4525d925542, row 10)

| piece | file | sha16 |
|---|---|---|
| card (edition 11, 330 lines) | registers/CARD_C1_V11.md | b421aa7dca7e030d |
| settings | registers/SETTINGS_C1_V3.tsv | 64e7ca8d275c7363 |
| edge cases | registers/EDGES_C1_V4.tsv | 81b2bac1b8cf25f1 |
| producer | code/prod_C1_v5.py | 0164fa25868ba78e |
| its coin scheduler | code/pool_budget_v2.py | 387efcfaa653891e |
| the list of its names (56) | registers/METRIC_CLOCK_FIFTHS_V2.tsv, lines 213 to 268 | f0d591017d6df718 |
| day driver | work_CLK/drivers/drive_l0b_C1_v5.py | bef782f3ab07cb4e |

Kind basic, needs -, MEM 6400 MB, cores 1.4 (the row; T5 job 9077: peak 5,762 MB plus 10 percent; cpu 85.7 s over day() 76.7 s, 76.9 over 62.0). Its pass: the card's line 'INSTALL PASS C1 prod_C1_v5.py 0164fa25868ba78e T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9076,9077,9107'.

## 1. What it is (card part 1, lines 11 to 83)

| question | card lines |
|---|---|
| What it is | 13 to 14 |
| What it is used for | 15 to 16 |
| How to read it | 17 to 23 |
| Who reads it today, and by what rule | 24 to 37 |
| The five decisions | 38 to 47 |
| The settings | 48 to 79 |
| The scale (measured from raw) | 80 to 81 |
| Limits (measured) | 82 to 83 |

## 2. The metrics: 56 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 118 to 159). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_C1_V3.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/C1.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 213 | 52 | 15, 36, 42, 44 | 114, 143 | E1 E2 E3 E10 E11 E13 E41 E45 E28 E54 E65 E33 E67 (13) | 5 s / 60 s | YES | EF.ef_ret_5s | yes |
| S01.quotes_off | 214 | 52 | 15, 36, 42, 44 | 113, 114, 141, 143 | none (0) | 5 s / 60 s | YES | - | yes |
| S02 | 215 | 53 | 15, 36, 42, 44 | 114, 143 | E1 E45 E28 E65 E33 (5) | 30 s / 60 s | YES | EF.ef_ret_30s | yes |
| S02.quotes_off | 216 | 53 | 15, 36, 42, 44 | 113, 114, 141, 143 | none (0) | 30 s / 60 s | YES | - | yes |
| S03 | 217 | 54 | 15, 36, 42, 44 | 114, 143 | E1 E28 E65 (3) | 60 s / 60 s | YES | EF.ef_ret_120s | yes |
| S03.quotes_off | 218 | 54 | 15, 36, 42, 44 | 113, 114, 141, 143 | none (0) | 60 s / 60 s | YES | - | yes |
| S04 | 219 | 55 | 15, 36, 42, 44 | 114, 143 | E1 E28 E65 (3) | 60 s / 60 s | YES | EF.ef_ret_15m | yes |
| S04.quotes_off | 220 | 55 | 15, 36, 42, 44 | 113, 114, 141, 143 | none (0) | 60 s / 60 s | YES | - | yes |
| S05 | 221 | 56 | 15, 36, 42, 44 | 114, 143 | E1 E28 E65 (3) | 60 s / 60 s | YES | EF.ef_ret_30m | yes |
| S05.quotes_off | 222 | 56 | 15, 36, 42, 44 | 113, 114, 141, 143 | none (0) | 60 s / 60 s | YES | - | yes |
| S06 | 223 | 57 | 15, 36, 42, 44 | 114, 143 | E1 E28 E65 (3) | 60 s / 60 s | YES | EF.ef_ret_60m | yes |
| S06.quotes_off | 224 | 57 | 15, 36, 42, 44 | 113, 114, 141, 143 | none (0) | 60 s / 60 s | YES | - | yes |
| S07 | 225 | 58 | 15, 20, 36, 42 | 114, 130, 143 | E1 E7 E28 E53 E65 (5) | 60 s / 60 s | YES | EF.ef_day_chg (O5) | yes |
| S07.quotes_off | 226 | 58 | 15, 20, 36, 42 | 113, 114, 130, 141, 143 | none (0) | 60 s / 60 s | YES | - | yes |
| S08 | 227 | 59 | 15, 36 | 133, 151 | E1 E10 E11 E13 E14 E15 E16 E17 E18 E19 E20 E52 E42 E28 (14) | 5 s / 60 s | YES | N.mid_slope_10s_bps (O4, ruled K) | yes |
| S08.quotes_off | 228 | 59 | 15, 36 | 113, 114, 133, 141, 143, 151 | none (0) | 5 s / 60 s | YES | - | yes |
| S09 | 229 | 60 | 15, 36 | 133, 151 | E1 E13 E40 E28 (4) | 30 s / 60 s | YES | N.mid_slope_30s_bps (O4, ruled K) | yes |
| S09.quotes_off | 230 | 60 | 15, 36 | 113, 114, 133, 141, 143, 151 | none (0) | 30 s / 60 s | YES | - | yes |
| S10 | 231 | 61 | 15, 36 | - | E1 E2 E3 E7 E8 E9 E10 E11 E12 E39 E13 E14 E15 E16 E17 E18 E19 E20 E51 E52 E40 E41 E42 E26 E63 E27 E36 E43 E44 E45 E38 E28 E54 E62 E21 E30 E61 E33 E46 E35 E47 E50 E67 E68 E73 (45) | 60 s / 60 s | YES | CUBE.ret_60s | yes |
| S10.quotes_off | 232 | 61 | 15, 36 | 113, 114, 141, 143 | E35 E47 (2) | 60 s / 60 s | YES | - | yes |
| S11 | 233 | 62 | 15, 34, 36 | - | E1 E12 E13 E42 E28 (5) | 60 s / 60 s | YES | CUBE.ret_300s; serves C5 (5 min) | yes |
| S11.quotes_off | 234 | 62 | 15, 34, 36 | 113, 114, 141, 143 | none (0) | 60 s / 60 s | YES | - | yes |
| S12 | 235 | 63 | 15, 36 | - | E1 E28 E66 E62 (4) | 60 s / 60 s | YES | F.own_ret15_pct; serves C2, C5 | yes |
| S12.quotes_off | 236 | 63 | 15, 36 | 113, 114, 141, 143 | none (0) | 60 s / 60 s | YES | - | yes |
| S13 | 237 | 64 | 15, 36 | - | E1 E28 E54 E66 E62 (5) | 60 s / 60 s | YES | F.own_ret60_pct; serves C2, C5 | yes |
| S13.quotes_off | 238 | 64 | 15, 36 | 113, 114, 141, 143 | none (0) | 60 s / 60 s | YES | - | yes |
| S14 | 239 | 65 | 15, 34, 36 | 90, 130, 152 | E1 E7 E36 E37 E38 E28 E54 E62 (8) | 60 s / 60 s | YES | none: serves C5 (disp_24h) | yes |
| S14.quotes_off | 240 | 65 | 15, 34, 36 | 90, 113, 114, 130, 141, 143, 152 | none (0) | 60 s / 60 s | YES | - | yes |
| S15 | 241 | 66 | 15, 21, 36, 46 | 137, 153 | E1 E28 E33 (3) | 60 s / 60 s | YES | EF.ef_btc_lead60 (O6) | yes |
| S15.quotes_off | 242 | 66 | 15, 21, 36, 46 | 113, 114, 137, 141, 143, 153 | none (0) | 60 s / 60 s | YES | - | yes |
| S16 | 243 | 67 | 15, 21, 28, 29, 30, 31, 32, 33, 46 | 137 | E1 E2 E3 E7 E9 E26 E27 E38 E28 E66 E62 E30 E61 E33 E35 E50 (16) | 60 s / 60 s | YES | btc_15m | yes |
| S16.quotes_off | 244 | 67 | 15, 21, 28, 29, 30, 31, 32, 33, 46 | 113, 114, 137, 141, 143 | E35 (1) | 60 s / 60 s | YES | - | yes |
| S17 | 245 | 68 | 15, 21, 28, 29, 32, 46 | 137 | E1 E28 E66 (3) | 60 s / 60 s | YES | btc_30m | yes |
| S17.quotes_off | 246 | 68 | 15, 21, 28, 29, 32, 46 | 113, 114, 137, 141, 143 | none (0) | 60 s / 60 s | YES | - | yes |
| S18 | 247 | 69 | 15, 21, 28, 29, 32, 33, 46 | 137 | E1 E28 E66 (3) | 60 s / 60 s | YES | btc_1h; serves C2 | yes |
| S18.quotes_off | 248 | 69 | 15, 21, 28, 29, 32, 33, 46 | 113, 114, 137, 141, 143 | none (0) | 60 s / 60 s | YES | - | yes |
| S19 | 249 | 70 | 15, 21, 29, 32, 33, 46 | 137 | E1 E28 E53 E66 (4) | 60 s / 60 s | YES | btc_3h | yes |
| S19.quotes_off | 250 | 70 | 15, 21, 29, 32, 33, 46 | 113, 114, 137, 141, 143 | none (0) | 60 s / 60 s | YES | - | yes |
| S20 | 251 | 71 | 15, 21, 28, 29, 32, 33, 46 | 137 | E1 E38 E28 E53 E54 E66 (6) | 60 s / 60 s | YES | btc_6h | yes |
| S20.quotes_off | 252 | 71 | 15, 21, 28, 29, 32, 33, 46 | 113, 114, 137, 141, 143 | none (0) | 60 s / 60 s | YES | - | yes |
| S21 | 253 | 72 | 15, 20, 21, 28, 29, 32, 33, 46 | 130, 137 | E1 E7 E8 E43 E44 E28 E53 E54 E66 E30 (10) | 60 s / 60 s | YES | btc_day | yes |
| S21.quotes_off | 254 | 72 | 15, 20, 21, 28, 29, 32, 33, 46 | 113, 114, 130, 137, 141, 143 | none (0) | 60 s / 60 s | YES | - | yes |
| S22 | 255 | 73 | 15, 21, 36, 46 | 136 | E1 E2 E9 E26 E27 E28 E21 E30 E61 E31 E56 E57 E58 E34 E59 E35 E50 (17) | 60 s / 60 s | YES | EF.ef_drift_5m | yes |
| S22.coverage | 256 | 73 | 15, 21, 36, 46 | 113, 136, 141 | E9 E26 E27 E21 E61 E31 E56 E34 E59 (9) | 60 s / 60 s | NO | - | yes |
| S22.quotes_off | 257 | 73 | 15, 21, 36, 46 | 113, 114, 136, 141, 143 | E35 (1) | 60 s / 60 s | YES | - | yes |
| S22.strict_off | 258 | 73 | 15, 21, 36, 46 | 113, 136, 141 | E26 E31 E57 E59 (4) | 60 s / 60 s | YES | - | yes |
| S23 | 259 | 74 | 15, 21, 36, 46 | 136 | E1 E28 E56 E34 (4) | 60 s / 60 s | YES | EF.ef_drift_15m | yes |
| S23.coverage | 260 | 74 | 15, 21, 36, 46 | 113, 136, 141 | none (0) | 60 s / 60 s | NO | - | yes |
| S23.quotes_off | 261 | 74 | 15, 21, 36, 46 | 113, 114, 136, 141, 143 | none (0) | 60 s / 60 s | YES | - | yes |
| S23.strict_off | 262 | 74 | 15, 21, 36, 46 | 113, 136, 141 | none (0) | 60 s / 60 s | YES | - | yes |
| S24 | 263 | 75 | 15, 21, 36, 46 | 136 | E1 E28 E56 E34 (4) | 60 s / 60 s | YES | EF.ef_drift_30m | yes |
| S24.coverage | 264 | 75 | 15, 21, 36, 46 | 113, 136, 141 | none (0) | 60 s / 60 s | NO | - | yes |
| S24.quotes_off | 265 | 75 | 15, 21, 36, 46 | 113, 114, 136, 141, 143 | none (0) | 60 s / 60 s | YES | - | yes |
| S24.strict_off | 266 | 75 | 15, 21, 36, 46 | 113, 136, 141 | none (0) | 60 s / 60 s | YES | - | yes |
| S25 | 267 | 76 | 15, 35 | 114, 143, 144 | E1 E28 E67 E68 E69 E70 E71 E72 E73 E74 E75 E76 E77 (13) | 60 s / 60 s | YES | g_ret_60s (WORDS ALARM-KIND; edition 7) | yes |
| S25.quotes_off | 268 | 76 | 15, 35 | 113, 114, 141, 143, 144 | E73 (1) | 60 s / 60 s | YES | - | yes |

Notes, each with its source:
- 56 of the 56 register names are built on 21 Jul.
- 8 names are ruled to 5, 15 or 30 s but built at 60 s today: S01, S01.quotes_off, S02, S02.quotes_off, S08, S08.quotes_off, S09, S09.quotes_off. They move to their own step after 20 Jul is complete (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100, ruling 3 B).
- Fifths NO (register column fifths): 3 names: S22.coverage, S23.coverage, S24.coverage.
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): section 7 "Built today on a JUDGE reading where the record has no words (values exist; the owner confirms or changes)": #59 "C1 N.mid_slope_10s_bps" kept (card line 9, 59, 151, setting S08); #60 "C1 N.mid_slope_30s_bps" kept (card line 9, 60, 151, setting S09).

## 3. Inputs (card part 2, lines 84 to 117)

- Part 2's headings: **Inputs** line 86; **Outputs** line 97.
- Producers it needs in a day build (V23 column needs, read from their built parts): -.
- Producer code its edition names (grep of code/prod_C1_v3.py): prod_C1_v1 (NOT the edition in force: prod_C1_v3.py); prod_C1_v2 (NOT the edition in force: prod_C1_v3.py); prod_stamper_v2.
- Its driver work_WIN/drive_l0b_C1_v3.py (sha16 on disk 1762d7a91c8dbe03) names: prod_C1_v3 (the edition in force).
- Code of code/ it imports: paths_v1.py e76599a8904cc60c, prod_reader_book_ticker_v2.py 188dc357dba91bd1, prod_reader_fire_list_v1.py bd163d9fe632c1b3, prod_reader_quotes_v2.py ffaced29df3c7b2c, prod_stamper_v2.py 3dbca3dc161f813a.
- Settings files its code names: SETTINGS_C1_V1.tsv, SETTINGS_C1_V2.tsv.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/C1.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 6881 | - |
| driver | drive_l0b_C1_v3.py | 1762d7a91c8dbe03 |
| driver | day_build_v25.py | be9535529946ec83 |
| edition | prod_C1_v3.py | 9e8be90c7710975f |
| settings | SETTINGS_C1_V2.tsv | eaa2f915fdab6d22 |
| marker | book_ticker_v2_20260719 | b1a76e4c47efc0bc |
| marker | book_ticker_v2_20260720 | a528b4c18de6212e |
| marker | book_ticker_v2_20260721 | 09b2a6c4ca82d979 |
| marker | quotes_v2_20260719 | a372d213623b435f |
| marker | quotes_v2_20260720 | 47c15cbddcedc911 |
| marker | quotes_v2_20260721 | 81d7b59c8c5944d3 |
| links | links_C1_6881_r2 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 84 to 117)

- Part 2's output lines: **Outputs** line 97.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): C1.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/C1.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/C1.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/C1.manifest.tsv of each day folder: 2,197,440 rows, 56 names, 51 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721; 2,111,040 rows, 56 names, 49 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming C1: 149, 206, 210, 236, 523, 524, 525, 526.

## 5. How it is computed (card part 3, lines 118 to 159)

- Part 3's headings: **Source.** line 120; **Processing.** line 127; **OPEN choices** line 148.
- In the code: 47 lines marked '# M:' (47 different names) in code/prod_C1_v3.py (grep).
- Lines of the card holding the word OPEN: 148.

## 6. Edge cases (card part 4, lines 160 to 243; registers/EDGES_C1_V3.tsv aa2e02503f4974a7)

- 63 cases in EDGES_C1_V3.tsv: 0 shared input cases (N ids) and 63 own cases (E ids).
- Part 4's headings: **The stream cases (book_ticker):** line 164; **C1's own cases:** line 201.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 244 to 286)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 248 | "each case planted as files (plant_Q2_v1.py), run through the producer (prove_C1_v3.py on prod_C1_v2.py; edition 4: prove_C1_v1.py and v2 on prod_C1_v1.py) / every setting the case is about gives its e" |
| T2 Two readings | 249 | "each case through the independent reading (oracle_C1_v5.py; edition 4: oracle_C1_v1.py to v4), with edges_check_v14.py --card / it equals the hand answer" |
| T3 Real days | 250 | "17 Sep (then 28 Jul, 19 Aug): every setting for 3 coins at every minute end, against the independent reading run on the day's rows (on the runner) / every value equal, or the difference explained to t" |
| T4 Stamps and empties | 251 | "every row of a day / the 8 stamps filled; empty never 0; known_at never after as_of" |
| T5 Same bytes | 252 | "day() run twice / the same hash" |
| T6 Levels | 253 | "from T3 / the scale written into part 1" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/drive_l0b_C1_v3.py | NOT IN code/ | 283 |
| code/edges_check_v14.py | e19171305bb52189 | 249, 255, 258, 268, 277 |
| code/oracle_C1_v1.py | 28b0cadc8ff6f32a | 249 |
| code/oracle_C1_v3.py | 6945d446a79eae62 | 258 |
| code/oracle_C1_v4.py | 316fa970f5266774 | 258 |
| code/oracle_C1_v5.py | 732d52a1cdc33a5e | 249, 267 |
| code/oracle_C1_v6.py | 292866179fc44187 | 255, 276 |
| code/plant_Q2_v1.py | 78340aea0c1b50a9 | 248 |
| code/plant_Q2_v3.py | bb182c79985eade0 | 255, 276 |
| code/prod_C1_v1.py | e06d875acb82843a | 248, 257 |
| code/prod_C1_v2.py | 886a2386d3473095 | 248, 267 |
| code/prod_C1_v3.py | 9e8be90c7710975f | 255, 276 |
| code/prove_C1_v1.py | e3619afe915dcea0 | 248 |
| code/prove_C1_v3.py | c10f02f0d76d5857 | 248, 267 |
| code/prove_C1_v4.py | 582f9ac73cd543a5 | 255, 276, 278 |
| work_WIN/JOB6590.log | 7c750586b0538bbd | 280 |
| work_WIN/drive_l0b_C1_v3.py | 1762d7a91c8dbe03 | 283 |
| work_WIN/scr2 | DIR | 277 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 5011 | orch1_20260817/runner/Q_JUDGE/logs/5011_judge_C1_t1_breaks_t3.status; orch1_20260817/runner/Q_JUDGE/logs/5011_judge_C1_t1_breaks_t3.log | 257 |
| 5014 | orch1_20260817/runner/Q_JUDGE/logs/5014_judge_C1_t3_market_fix.log; orch1_20260817/runner/Q_JUDGE/logs/5014_judge_C1_t3_market_fix.status | 257 |
| 6016 | orch1_20260817/runner/Q_JUDGE/logs/6016_judge_P1A_C1v2_tests.log; orch1_20260817/runner/Q_JUDGE/logs/6016_judge_P1A_C1v2_tests.status | 267 |
| 6055 | orch1_20260817/runner/Q_V1/logs/6055_judge_l0b_C1.log; orch1_20260817/runner/Q_V1/logs/6055_judge_l0b_C1.status | 274 |
| 6056 | orch1_20260817/runner/Q_V2/logs/6056_judge_l0b_C1_20260720.status; orch1_20260817/runner/Q_V2/logs/6056_judge_l0b_C1_20260720.log | 274 |
| 6590 | orch1_20260817/runner/Q_BUILD/logs/6590_judge_WIN_C1v3_tests.status; orch1_20260817/runner/Q_BUILD/logs/6590_judge_WIN_C1v3_tests.log | 277, 279, 280 |
| 6608 | orch1_20260817/runner/Q_BUILD/logs/6608_judge_l0b_C1.status; orch1_20260817/runner/Q_BUILD/logs/6608_judge_l0b_C1.log | 283 |
| 6609 | orch1_20260817/runner/Q_V2/logs/6609_judge_l0b_C1_20260720.status; orch1_20260817/runner/Q_V2/logs/6609_judge_l0b_C1_20260720.log | 282, 283 |

## 8. Interfaces: who reads C1, and how

| reader | what it reads | how | source |
|---|---|---|---|
| C5 (prod_C5_v2.py) | the code of prod_C1_v2 (an import) | prod_C5_v2.py imports prod_C1_v2: NOT the edition in force (prod_C1_v3.py); which of its functions it calls is not checked here |  grep of prod_C5_v2.py |
| C2 (prod_C2_v4.py) | C1's built part | handed in by the day build | V23 row C2, column needs: C1 |
| FIFTHS (prod_FIFTHS_v6.py) | C1's built part | handed in by the day build | V23 row FIFTHS, column needs: C1 |
| HEALTH (prod_HEALTH_v5.py) | C1's built part | handed in by the day build | V23 row HEALTH, column needs: C1 |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- Name only, no import line (a docstring, a comment or a string; nothing read through it): the edition or driver of C2, C5, WORDS names prod_C1_v1, prod_C1_v2, prod_C1_v3.
- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming C1: 86.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading C1's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). C1's driver: work_WIN/drive_l0b_C1_v3.py 1762d7a91c8dbe03, arguments '{D}', packs style job_links, MEM 14,800 MB (V23 row C1).
- The editions of C1 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_C1_v1.py | e06d875acb82843a | 2026-10-04T23:48:34Z | older |
| code/prod_C1_v2.py | 886a2386d3473095 | 2026-10-05T09:28:02Z | older |
| code/prod_C1_v3.py | 9e8be90c7710975f | 2026-10-05T13:32:42Z | in force (V23) |

- The days, from each day folder's parts/C1.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | C1.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_C1_v3.py | 2,197,440 | 51 | 91df542e672dafdb | aed8aa4c9f5a5789 | NO_T5 | 2026-10-05T15:39:22Z | yes |
| 20260707 | 20260707_r3 | prod_C1_v3.py | 2,197,440 | 51 | a4cea92b6c7ca7ef | c8b84d8ee04c2abf | NO_T5 | 2026-10-05T15:57:34Z | yes |
| 20260708 | 20260708_r3 | prod_C1_v3.py | 2,197,440 | 51 | edfd6689dd9d4de2 | 9a94251743404a61 | NO_T5 | 2026-10-05T16:17:21Z | yes |
| 20260709 | 20260709_r3 | prod_C1_v3.py | 2,197,440 | 51 | 906f85b4f182edd9 | d5de52fc086c3b73 | NO_T5 | 2026-10-05T16:42:41Z | yes |
| 20260710 | 20260710_r3 | prod_C1_v3.py | 2,197,440 | 51 | 5b041364b667ec5a | d9541d62b43f46c7 | NO_T5 | 2026-10-05T18:57:26Z | yes |
| 20260711 | 20260711_r3 | prod_C1_v3.py | 2,197,440 | 51 | 074c78fecb732ac4 | 3f3b8bc659772a68 | NO_T5 | 2026-10-05T19:03:01Z | yes |
| 20260712 | 20260712_r3 | prod_C1_v3.py | 2,197,440 | 51 | 2587b9cdfcf97e6e | 8c5f44b6650a6afd | NO_T5 | 2026-10-05T19:08:03Z | yes |
| 20260713 | 20260713_r3 | prod_C1_v3.py | 2,197,440 | 51 | 137b52fd4e85bf75 | 5e692654d928d2fc | NO_T5 | 2026-10-05T19:12:55Z | yes |
| 20260714 | 20260714_r3 | prod_C1_v3.py | 2,197,440 | 51 | 5667100ea36c945d | 305a1eaee67e0f85 | NO_T5 | 2026-10-05T19:18:03Z | yes |
| 20260715 | 20260715_r3 | prod_C1_v3.py | 2,197,440 | 51 | 8dd5fe101b3e482d | d3c7490b4a91538d | NO_T5 | 2026-10-05T19:23:37Z | yes |
| 20260716 | 20260716_r3 | prod_C1_v3.py | 2,197,440 | 51 | 82cc89d833a1a2a7 | a75d776a22cca19b | NO_T5 | 2026-10-05T19:29:16Z | yes |
| 20260717 | 20260717_r3 | prod_C1_v3.py | 2,197,440 | 51 | f152756d96f27101 | 0f11f110520dd23d | NO_T5 | 2026-10-05T19:34:41Z | yes |
| 20260718 | 20260718_r3 | prod_C1_v3.py | 2,197,440 | 51 | cfd28661552e3f86 | 2b9482850dc4f6de | NO_T5 | 2026-10-05T19:40:06Z | yes |
| 20260719 | 20260719_r3 | prod_C1_v3.py | 2,197,440 | 51 | 4f4bf8681f8d6d1b | 0092f7de9e5cefee | NO_T5 | 2026-10-05T18:28:10Z | yes |
| 20260720 | 20260720_r3 | prod_C1_v3.py | 2,197,440 | 51 | fb3fb4b48ca95506 | c4dea253a6f26b3f | NO_T5 | 2026-10-05T14:18:45Z | yes |
| 20260721 | 20260721_r5 | prod_C1_v3.py | 2,197,440 | 51 | be1a5b7f5626b6c6 | 353dea5be1e9c787 | NO_T5 | 2026-10-05T21:18:22Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_C1_v3.py | 2,111,040 | 49 | 4b7efa73e89f86a6 | ac4588a156984e32 | EQUAL | 2026-10-05T14:11:24Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. C1's baseline rows (what the push check will read)

The rows C1 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| C1 architecture V1 | registers/ARCH_C1_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | C1's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing C1 | the registers it names | - | - |
| C1 card V9 | registers/CARD_C1_V9.md | 8ccb6e5303103e1e | 2026-10-05T14:25:16Z | T2 (edges_check_v14 --card) | card part 5 | C1's definition, five parts | before reading or changing C1 | - | - | - |
| C1 settings V2 | registers/SETTINGS_C1_V2.tsv | eaa2f915fdab6d22 | 2026-10-05T13:25:21Z | T1, T2 | card part 5 | the settings as data | read by code/prod_C1_v3.py | - | - | - |
| C1 edges V3 | registers/EDGES_C1_V3.tsv | aa2e02503f4974a7 | 2026-10-05T13:31:02Z | T2 | card part 5 | the 63 edge cases as data | T1 and T2 | - | - | - |
| C1 oracle_C1_v1.py | code/oracle_C1_v1.py | 28b0cadc8ff6f32a | 2026-10-04T23:39:59Z | named in card part 5 | card part 5, lines 249 | oracle_C1_v1.py (the Q2 lane for the JUDGE, 5 Oct 2026). PAPER F258. STEP 3 (test): THE INDEPENDENT READING OF C1 price_ | the tests of card part 5 | - | - | - |
| C1 oracle_C1_v2.py | code/oracle_C1_v2.py | 7e0e5f047f1583e2 | 2026-10-04T23:41:25Z | - | - | oracle_C1_v2.py (the Q2 lane for the JUDGE, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (oracle_C1_v1.py) with two ch | not named by the card in force or V23 | - | - | - |
| C1 oracle_C1_v3.py | code/oracle_C1_v3.py | 6945d446a79eae62 | 2026-10-04T23:41:59Z | named in card part 5 | card part 5, lines 258 | oracle_C1_v3.py (the Q2 lane for the JUDGE, 5 Oct 2026). PAPER F258. EDITION 3 = edition 2 (oracle_C1_v2.py) with its fa | the tests of card part 5 | - | - | - |
| C1 oracle_C1_v4.py | code/oracle_C1_v4.py | 316fa970f5266774 | 2026-10-05T00:16:19Z | named in card part 5 | card part 5, lines 258 | oracle_C1_v4.py (the Q2 lane for the JUDGE, 5 Oct 2026). PAPER F258. EDITION 4 = edition 3 (oracle_C1_v3.py) with the re | the tests of card part 5 | - | - | - |
| C1 oracle_C1_v5.py | code/oracle_C1_v5.py | 732d52a1cdc33a5e | 2026-10-05T09:28:02Z | named in card part 5 | card part 5, lines 249, 267 | oracle_C1_v5.py (P1A for the JUDGE, 5 Oct 2026). PAPER F258. EDITION 5 = edition 4 (316fa970f5266774) for CARD_C1_V5.md  | the tests of card part 5 | - | - | - |
| C1 oracle_C1_v6.py | code/oracle_C1_v6.py | 292866179fc44187 | 2026-10-05T13:31:02Z | named in card part 5 | card part 5, lines 255, 276 | oracle_C1_v6.py (WIN, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 6 = edition 5 (732d52a1cdc33a5e) for CARD_C1_V7.m | the tests of card part 5 | - | - | - |
| C1 prod_C1_v1.py | code/prod_C1_v1.py | e06d875acb82843a | 2026-10-04T23:48:34Z | - | - | prod_C1_v1.py (the Q2 lane for the JUDGE, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C1 price_return, writ | history; never for a new build | - | - | - |
| C1 prod_C1_v2.py | code/prod_C1_v2.py | 886a2386d3473095 | 2026-10-05T09:28:02Z | - | - | prod_C1_v2.py (P1A for the JUDGE, 5 Oct 2026; edition 2 = prod_C1_v1.py e06d875acb82843a for CARD_C1_V5.md: the owner's  | history; never for a new build | - | - | - |
| C1 prod_C1_v3.py | code/prod_C1_v3.py | 9e8be90c7710975f | 2026-10-05T13:32:42Z | T1 to T5 (card part 5) | card part 5, lines 244 on | prod_C1_v3.py (WIN, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = prod_C1_v2.py (886a2386d3473095) for registers/ | the edition in force (L0B_EDITIONS_V23) | - | - | paths_v1, prod_reader_book_ticker_v2, prod_reader_fire_list_v1, prod_reader_quotes_v2, prod_stamper_v2 |
| C1 prove_C1_v1.py | code/prove_C1_v1.py | e3619afe915dcea0 | 2026-10-04T23:54:06Z | named in card part 5 | card part 5, lines 248 | prove_C1_v1.py (the Q2 lane for the JUDGE, 5 Oct 2026). PAPER F258. STEP 3 (test) of C1 price_return: = prove_A1_v2.py f | the tests of card part 5 | - | - | - |
| C1 prove_C1_v2.py | code/prove_C1_v2.py | cbee28e726342c64 | 2026-10-05T00:16:19Z | - | - | prove_C1_v2.py (the Q2 lane for the JUDGE, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prove_C1_v1.py) whose T3 gave | not named by the card in force or V23 | - | - | - |
| C1 prove_C1_v3.py | code/prove_C1_v3.py | c10f02f0d76d5857 | 2026-10-05T09:28:02Z | named in card part 5 | card part 5, lines 248, 267 | prove_C1_v3.py (P1A for the JUDGE, 5 Oct 2026). PAPER F258. EDITION 3 = edition 2 (cbee28e726342c64) on the producer of  | the tests of card part 5 | - | - | - |
| C1 prove_C1_v4.py | code/prove_C1_v4.py | 582f9ac73cd543a5 | 2026-10-05T13:38:10Z | named in card part 5 | card part 5, lines 255, 276, 278 | prove_C1_v4.py (WIN, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 4 = prove_C1_v3.py (c10f02f0d76d5857) for prod_C1_ | the tests of card part 5 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver work_WIN/drive_l0b_C1_v3.py 1762d7a91c8dbe03; work_WIN/JOB6590.log 7c750586b0538bbd; work_WIN/drive_l0b_C1_v3.py 1762d7a91c8dbe03.
The shared pieces it runs on get their rows in the unit's SHARED table: code/paths_v1.py, code/prod_reader_book_ticker_v2.py, code/prod_reader_fire_list_v1.py, code/prod_reader_quotes_v2.py, code/prod_stamper_v2.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of C1 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 149 (2026-10-07T14:07:26Z, INSTALL): prod_C1_v5.py 0164fa25868ba78e; driver ${DATA_DRIVE}/judge_scratch/work_CLK/drivers/drive_l0b_C1_v5.py bef782f3ab07cb4e; card CARD_C1_V11.md b421aa7dca7e030d; status IN.

### 11a. Every installed row of C1, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 10 | 2026-10-07T00:39:53Z | SEED | prod_C1_v4.py | cea2f4525d925542 | drive_l0b_C1_v4.py | a91ab87083f7c5ec | CARD_C1_V10.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | V6: the newest C1 (WIN 14:23Z, S25 g_ret_60s); was prod_C1_v2.py 886a2386d3473095 |
| 149 | 2026-10-07T14:07:26Z | INSTALL | prod_C1_v5.py | 0164fa25868ba78e | drive_l0b_C1_v5.py | bef782f3ab07cb4e | CARD_C1_V11.md | IN | INSTALL PASS C1 prod_C1_v5.py 0164fa25868ba78e jobs 9076,9077,9107; card CARD_C1_V11.md b421aa7dca7e030d | SPEED edition (CLK, 7 Oct 2026): prod_C1_v5 = v4 with the same values from less memory (CARD_C1_V11); T5 job 9077: 19 Jul 5541713692c06d5a and 20 Jul b4d121eff09c1f27, the finals byte for byte; peak 5.8 GB (pool 8834: 16.4 GB); the edition before: V6: the newest C1 (WIN 14:23Z, S25 g_ret_60s); was p ... |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_C1_v1.py | e06d875acb82843a | never | prod_C1_v1.py (the Q2 lane for the JUDGE, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C1 price_return, written from its |
| prod_C1_v2.py | 886a2386d3473095 | never | prod_C1_v2.py (P1A for the JUDGE, 5 Oct 2026; edition 2 = prod_C1_v1.py e06d875acb82843a for CARD_C1_V5.md: the owner's ruling 5 of 5 Oct 2026 keeps |
| prod_C1_v3.py | 9e8be90c7710975f | never | prod_C1_v3.py (WIN, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = prod_C1_v2.py (886a2386d3473095) for registers/CARD_C1_V7.md and |
| prod_C1_v4.py | cea2f4525d925542 | 10 | prod_C1_v4.py (CLK for the JUDGE, 6 Oct 2026, board p4). PAPER F258. EDITION 4 = edition 3 (prod_C1_v3.py 9e8be90c7710975f) + RULE 18 of |
| prod_C1_v5.py | 0164fa25868ba78e | 149 | prod_C1_v5.py (CLK for the JUDGE, 7 Oct 2026 13:3xZ, DRAFT; FOR CLK 12:31:06Z and 13:23:53Z SPEED: a peak of 6 GB at most, the output |
| prod_C1_v6.py | 2162c3c8238769d1 | never | prod_C1_v6.py (LIVE4 for the JUDGE, 7 Oct 2026; FOR LIVE4 18:18:26Z (1) and FOR ALL 18:37:09Z: with CLK silent, LIVE4 takes the |

A new edition of C1 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
