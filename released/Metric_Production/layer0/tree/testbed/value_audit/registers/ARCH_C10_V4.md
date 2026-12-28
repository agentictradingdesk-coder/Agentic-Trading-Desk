# C10 price_legs: the architecture document (edition 4)

Edition 4 of this document (the JUDGE, 7 Oct 2026, PAPER F258) = ARCH_C10_V3.md e3a38852b2bbefb5 with ONLY section 11 added (every edition of C10, the owner 21:05 Berlin). Sections 0 to 10 are unchanged.

**Edition 2 (LYD for the JUDGE, 6 Oct 2026, board gL; FOR LYD 21:42:06Z, FOR ALL 21:41:50Z).** The import-only edition: code/prod_C10_v4.py (ace19a10e3946800) wraps code/prod_C10_v3.py, which loads C13 through code/edition_loader_v1.py instead of an older edition's file (card CARD_C10_V3.md, its first paragraph and part 5: THE FAST PATH, rows digest of the new edition equal to the in-force one on 20 and 21 Jul, jobs 8667 and 8651). Only section 0 changes. The card CARD_C10_V3.md has 2 lines inserted after line 1 against CARD_C10_V2.md (and part 5 longer): every card line number in sections 1 and later is the older card's, add 2 to read it in CARD_C10_V3.md.

ARC for the JUDGE, 6 Oct 2026, PAPER F258. Board PLAN_v58 item 4b. The form: registers/ARCH_A1_V1.md 9539daf3e0259a9b (the template; its section 13 ruled 6 Oct 10:1xZ, choices 1 to 5 A).

How to read this file: it points, it never defines; every definition is a line of the card, given by its line number; every fact names its source (a file with its sha16, a line, a job, a folder). A gap is written as a gap. Paths as in ARCH_A1_V1.md: code/ and registers/ of testbed/value_audit; work_<lane>/ is ${DATA_DRIVE}/judge_scratch/work_<lane>/; volat_l0b/<D> is the day's final folder. Written by one-off shell commands from the files named; no generator file is saved.

**Edition 3 of this document (CLK for the JUDGE, 7 Oct 2026; FOR CLK 13:48:05Z; the owner, 6 Oct 2026: the architecture document is updated whenever a producer is modified).** It names in section 0 code/prod_C10_v5.py fbf38a2bed1ee9c1 (edition 2 of this document, registers/ARCH_C10_V2.md c377c292213a432a, named prod_C10_v4.py ace19a10e3946800) and the card edition 4. The only change: EDITIONS13 is an _Editions object (the named editions, and every edition of that producer with a row of PRODUCER_EDITIONS.tsv, through code/edition_loader_v1.rows()); read_part's banner check is unchanged. Sections 1 on are edition 2's text unchanged.

## 0. In force from the install (CLK's row file work_CLK/speed/install/ROW_C10_V4.tsv; the edition before: prod_C10_v4.py ace19a10e3946800, row 19)

| piece | file | sha16 |
|---|---|---|
| card (edition 4, 225 lines) | registers/CARD_C10_V4.md | 547b306cc4eb09f3 |
| producer (a cut edition, its own driver) | code/prod_C10_v5.py | fbf38a2bed1ee9c1 |

Every other column of the row as row 19 (settings, needs, argv, links, memory). Its pass: the card's line 'INSTALL PASS C10 prod_C10_v5.py fbf38a2bed1ee9c1 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9102'.

## 1. What it is (card part 1, lines 8 to 70)

| question | card lines |
|---|---|
| What it is | 10 to 11 |
| What it is used for | 12 to 13 |
| How to read it | 14 to 21 |
| Who reads it today, and by what rule | 22 to 32 |
| The five decisions | 33 to 42 |
| The settings | 43 to 68 |
| The scale and the limits | 69 to 70 |

## 2. The metrics: 72 names in the register, each pointed to its card lines

Every name follows the card's processing rules (part 3, lines 100 to 131). Columns, each from its file:
- register line: its row in registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718 (kind, unit, scope, clock, fifths, purpose, sources);
- definition: the line of its setting in the card's settings table;
- purpose: the card's "What it is used for" line, then the other part 1 lines that name the setting ("S01 to S06" names each of them);
- named in parts 2 and 3: the lines that name the setting, and for a variant the lines that name its word (for example strict_off);
- edge cases: the cases of EDGES_C10_V1.tsv whose targets column names the setting; for a variant, the cases whose variants column states it (its code, for example V-COV for .coverage);
- clock ruled / built: the register's columns clock_needed and clock_today;
- old names: the setting row's old-names column (the old record's names; never a source of a value);
- built 21 Jul: the name is in the name list of volat_l0b/20260721 (20260721_r5), parts/C10.manifest.tsv.

| name | register line | definition: card line | purpose: card lines | named in parts 2 and 3: card lines | edge cases (count) | clock ruled / built | fifths | old names | built 21 Jul |
|---|---|---|---|---|---|---|---|---|---|
| S01 | 494 | none | 12, 47 | 77, 81, 124 | N1a N1b N1c N1d N1f N2 N6 E1 E301 E303 E310 E315 E316 (13) | 60 s / 60 s | NO | - | yes |
| S02 | 495 | none | 12, 48 | 77, 81, 124 | N1f N2 N6 E1 E301 (5) | 60 s / 60 s | YES | - | yes |
| S03 | 496 | none | 12, 49 | 77, 81, 124 | N1f N2 E1 E301 (4) | 60 s / 60 s | YES | - | yes |
| S04 | 497 | none | 12, 50 | 77, 81 | N1f N2 E1 E301 (4) | 60 s / 60 s | YES | - | yes |
| S05 | 498 | none | 12, 51 | 81 | N1f N2 E1 E301 (4) | 60 s / 60 s | NO | - | yes |
| S06 | 499 | none | 12, 52 | 81 | N1f N2 E1 E301 (4) | 60 s / 60 s | YES | - | yes |
| S07 | 500 | none | 12, 53 | 81 | N1f N2 N6 E1 E301 (5) | 60 s / 60 s | YES | - | yes |
| S08 | 501 | none | 12, 54 | 81 | N1f N2 E1 E301 (4) | 60 s / 60 s | YES | - | yes |
| S09 | 502 | none | 12, 55 | 81 | N1f N2 E1 E301 (4) | 60 s / 60 s | YES | - | yes |
| S10 | 503 | none | 12, 56 | 81 | N1f N2 E1 E301 (4) | 60 s / 60 s | YES | - | yes |
| S11 | 504 | none | 12, 57 | 81 | N1f N2 E1 E301 (4) | 60 s / 60 s | YES | - | yes |
| S12 | 505 | none | 12, 58 | 81 | N1f N2 E1 E301 (4) | 60 s / 60 s | YES | - | yes |
| S13 | 506 | none | 12, 59 | 81 | N1f N2 E1 E301 (4) | 60 s / 60 s | YES | - | yes |
| S14 | 507 | none | 12, 60 | 81 | N1f N2 E1 E301 (4) | 60 s / 60 s | YES | - | yes |
| S15 | 508 | none | 12, 47 | 81 | N1f N3a N3b N4 N5 N5b N7 N8 E1 E301 E302 E304 E306 E307 E309 E313 (16) | 60 s / 60 s | NO | - | yes |
| S16 | 509 | none | 12, 48 | 81 | N1f N3a N3b N4 N5 E1 E301 E302 E304 E306 E307 (11) | 60 s / 60 s | YES | - | yes |
| S17 | 510 | none | 12, 49 | 81 | N1f N3a N4 N5 N8 E1 E301 E302 E304 E306 (10) | 60 s / 60 s | YES | - | yes |
| S18 | 511 | none | 12, 50 | 81 | N1f N3a N3b N4 N5 N7 E1 E301 E302 E303 E304 E305 E306 E309 (14) | 60 s / 60 s | YES | - | yes |
| S19 | 512 | none | 12, 51 | 81 | N1f E1 E301 E302 E307 (5) | 60 s / 60 s | NO | - | yes |
| S20 | 513 | none | 12, 52 | 81 | N1f N3a N3b N4 N7 E1 E301 E302 E305 E306 E307 (11) | 60 s / 60 s | YES | - | yes |
| S21 | 514 | none | 12, 53 | 81 | N1f N4 E1 E301 E307 (5) | 60 s / 60 s | YES | - | yes |
| S22 | 515 | none | 12, 54 | 81 | N1f N3a N4 E1 E301 E302 E306 (7) | 60 s / 60 s | YES | - | yes |
| S23 | 516 | none | 12, 55 | 81 | N1f N3a N4 E1 E301 E302 E306 (7) | 60 s / 60 s | YES | - | yes |
| S24 | 517 | none | 12, 56 | 81 | N1f N3a N4 E1 E301 E302 E306 E312 (8) | 60 s / 60 s | YES | - | yes |
| S25 | 518 | none | 12, 57 | 81 | N1f E1 E301 E306 (4) | 60 s / 60 s | YES | - | yes |
| S26 | 519 | none | 12, 58 | 81 | N1f E1 E301 E306 (4) | 60 s / 60 s | YES | - | yes |
| S27 | 520 | none | 12, 59 | 81 | N1f N4 E1 E301 E302 E306 E307 (7) | 60 s / 60 s | YES | - | yes |
| S28 | 521 | none | 12, 60 | 81 | N1f N4 E1 E301 E302 E306 E307 (7) | 60 s / 60 s | YES | - | yes |
| S29 | 522 | none | 12, 47 | 81 | N1f N3a E1 E301 (4) | 60 s / 60 s | NO | - | yes |
| S30 | 523 | none | 12, 48 | 81 | N1f E1 E301 (3) | 60 s / 60 s | YES | - | yes |
| S31 | 524 | none | 12, 49 | 81 | N1f E1 E301 (3) | 60 s / 60 s | YES | - | yes |
| S32 | 525 | none | 12, 50 | 81 | N1f N3a E1 E301 E303 (5) | 60 s / 60 s | YES | - | yes |
| S33 | 526 | none | 12, 27, 51 | 81 | N1f E1 E301 (3) | 60 s / 60 s | NO | - | yes |
| S34 | 527 | none | 12, 52 | 81 | N1f E1 E301 (3) | 60 s / 60 s | YES | - | yes |
| S35 | 528 | none | 12, 53 | 81 | N1f E1 E301 (3) | 60 s / 60 s | YES | - | yes |
| S36 | 529 | none | 12, 54 | 81 | N1f E1 E301 (3) | 60 s / 60 s | YES | - | yes |
| S37 | 530 | none | 12, 55 | 81 | N1f E1 E301 (3) | 60 s / 60 s | YES | - | yes |
| S38 | 531 | none | 12, 56 | 81 | N1f E1 E301 (3) | 60 s / 60 s | YES | - | yes |
| S39 | 532 | none | 12, 57 | 81 | N1f E1 E301 (3) | 60 s / 60 s | YES | - | yes |
| S40 | 533 | none | 12, 58 | 81 | N1f E1 E301 (3) | 60 s / 60 s | YES | - | yes |
| S41 | 534 | none | 12, 59 | 81 | N1f E1 E301 (3) | 60 s / 60 s | YES | - | yes |
| S42 | 535 | none | 12, 60 | 81 | N1f E1 E301 (3) | 60 s / 60 s | YES | - | yes |
| S43 | 536 | none | 12, 26, 61 | 81, 120 | N1a N1b N1d N1e N1f E1 E316 (7) | 60 s / 60 s | YES | - | yes |
| S43.coverage | 537 | none | 12, 26, 61 | 81, 94, 120 | none (0) | 60 s / 60 s | NO | - | yes |
| S44 | 538 | none | 12, 62 | 81, 120 | N1a N1e N1f E1 (4) | 60 s / 60 s | YES | - | yes |
| S44.coverage | 539 | none | 12, 62 | 81, 94, 120 | N1a (1) | 60 s / 60 s | NO | - | yes |
| S45 | 540 | none | 12, 63 | 81, 120 | N1f E1 (2) | 60 s / 60 s | YES | - | yes |
| S45.coverage | 541 | none | 12, 63 | 81, 94, 120 | none (0) | 60 s / 60 s | NO | - | yes |
| S46 | 542 | none | 12, 64 | 81, 120 | N1f E1 (2) | 60 s / 60 s | YES | - | yes |
| S46.coverage | 543 | none | 12, 64 | 81, 94, 120 | none (0) | 60 s / 60 s | NO | - | yes |
| S47 | 544 | none | 12, 65 | 81, 120 | N1f E1 (2) | 60 s / 60 s | YES | - | yes |
| S47.coverage | 545 | none | 12, 65 | 81, 94, 120 | none (0) | 60 s / 60 s | NO | - | yes |
| S48 | 546 | none | 12, 61 | 81, 120 | N1f E1 E306 E313 (4) | 60 s / 60 s | YES | - | yes |
| S48.coverage | 547 | none | 12, 61 | 81, 94, 120 | none (0) | 60 s / 60 s | NO | - | yes |
| S49 | 548 | none | 12, 62 | 81, 120 | N1f N7 E1 E306 (4) | 60 s / 60 s | YES | - | yes |
| S49.coverage | 549 | none | 12, 62 | 81, 94, 120 | N7 (1) | 60 s / 60 s | NO | - | yes |
| S50 | 550 | none | 12, 63 | 81, 120 | N1f E1 E306 E312 (4) | 60 s / 60 s | YES | - | yes |
| S50.coverage | 551 | none | 12, 63 | 81, 94, 120 | none (0) | 60 s / 60 s | NO | - | yes |
| S51 | 552 | none | 12, 64 | 81, 120 | N1f E1 E306 (3) | 60 s / 60 s | YES | - | yes |
| S51.coverage | 553 | none | 12, 64 | 81, 94, 120 | none (0) | 60 s / 60 s | NO | - | yes |
| S52 | 554 | none | 12, 65 | 81, 120 | N1f E1 E306 (3) | 60 s / 60 s | YES | - | yes |
| S52.coverage | 555 | none | 12, 65 | 81, 94, 120 | E306 (1) | 60 s / 60 s | NO | - | yes |
| S53 | 556 | none | 12, 61 | 81, 120 | N1f E1 (2) | 60 s / 60 s | YES | - | yes |
| S53.coverage | 557 | none | 12, 61 | 81, 94, 120 | none (0) | 60 s / 60 s | NO | - | yes |
| S54 | 558 | none | 12, 62 | 81, 120 | N1f E1 (2) | 60 s / 60 s | YES | - | yes |
| S54.coverage | 559 | none | 12, 62 | 81, 94, 120 | none (0) | 60 s / 60 s | NO | - | yes |
| S55 | 560 | none | 12, 63 | 81, 120 | N1f E1 (2) | 60 s / 60 s | YES | - | yes |
| S55.coverage | 561 | none | 12, 63 | 81, 94, 120 | none (0) | 60 s / 60 s | NO | - | yes |
| S56 | 562 | none | 12, 64 | 81, 120 | N1f E1 (2) | 60 s / 60 s | YES | - | yes |
| S56.coverage | 563 | none | 12, 64 | 81, 94, 120 | none (0) | 60 s / 60 s | NO | - | yes |
| S57 | 564 | none | 12, 65 | 81, 120 | N1f E1 (2) | 60 s / 60 s | YES | - | yes |
| S57.coverage | 565 | none | 12, 65 | 81, 94, 120 | none (0) | 60 s / 60 s | NO | - | yes |

Notes, each with its source:
- 72 of the 72 register names are built on 21 Jul.
- Fifths NO (register column fifths): 21 names: S01, S05, S15, S19, S29, S33, S43.coverage, S44.coverage, S45.coverage, S46.coverage, S47.coverage, S48.coverage and 9 more (the table).
- The register rows were written for prod_C10_v1.py; the edition in force is prod_C10_v2.py (V23).
- Ruling 5 (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52, ruled: keep 23, drop 48, as each row marks): no row of that file is this producer's.

## 3. Inputs (card part 2, lines 71 to 99)

- Part 2's headings: **Inputs** line 73; **Outputs** line 81.
- Producers it needs in a day build (V23 column needs, read from their built parts): C13,C13@-1.
- Producer code its edition names (grep of code/prod_C10_v2.py): prod_C10_v1 (NOT the edition in force: prod_C10_v2.py); prod_C13_v1 (NOT the edition in force: prod_C13_v2.py); prod_C13_v2 (the edition in force).
- Its driver ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/prod_C10_v2.py (sha16 on disk e6faa060e5a51ad0) names: prod_C10_v1 (NOT the edition in force: prod_C10_v2.py); prod_C10_v2 (the edition in force); prod_C13_v1 (NOT the edition in force: prod_C13_v2.py); prod_C13_v2 (the edition in force).
- Code of code/ it imports: prod_C10_v1.py f7b5e8edc14510ed, prove_C10_v1.py 84ec4fe59d5bd1e1.
- The inputs of the 21 Jul final (volat_l0b/20260721 = 20260721_r5, parts/C10.inputs.tsv):

| kind | name | sha16 |
|---|---|---|
| job | 7030 | - |
| driver | prod_C10_v2.py | e6faa060e5a51ad0 |
| driver | day_build_v30.py | 8ffa5df3558da5a6 |
| edition | prod_C10_v2.py | e6faa060e5a51ad0 |
| settings | SETTINGS_C10_V1.tsv | 8d53b17bfa8e6b04 |
| marker | trades_v1_20260719 | 5def5aa6b41db128 |
| marker | trades_v1_20260720 | 6756a55419bd73cc |
| marker | trades_v1_20260721 | 582e6d2232dab31f |
| marker | liquidations_v7_20260718 | 27d087ce11d61579 |
| marker | liquidations_v7_20260719 | d75ae6edcbc1089e |
| marker | liquidations_v7_20260720 | 6c10695656086fd1 |
| marker | liquidations_v7_20260721 | f26674416f6489b1 |
| marker | book_ticker_v2_20260720 | a528b4c18de6212e |
| marker | book_ticker_v2_20260721 | 09b2a6c4ca82d979 |
| marker | quotes_v2_20260720 | 47c15cbddcedc911 |
| marker | quotes_v2_20260721 | 81d7b59c8c5944d3 |
| links | links_C10_7030_r2 | - |
| writer | l0b_write_v2.py | 42623d6e674bd988 |

## 4. Outputs (card part 2, lines 71 to 99)

- Part 2's output lines: **Outputs** line 81.
- Files of a built day, in volat_l0b/<D> (the form: registers/UI_DATA_INTERFACE_V2.md d11555ed2dc665d1, section 2): C10.tsv.gz (header 'name coin as_of_us value known_at_us stale empty_reason flags'); parts/C10.manifest.tsv (edition, rows, names, coins, file sha16, t5_hash, verdict, the name list); parts/C10.inputs.tsv; by_coin/<COIN>.tsv.gz; MANIFEST_<D>.tsv and SEAL_<D>.tsv.
- Size, from parts/C10.manifest.tsv of each day folder: 3,067,200 rows, 72 names, 51 coins on 20260706, 20260707, 20260708, 20260709, 20260710, 20260711, 20260712, 20260713, 20260714, 20260715, 20260716, 20260717, 20260718, 20260719, 20260720, 20260721; 2,946,240 rows, 72 names, 49 coins on 20260917.
- registers/UI_DATA_INTERFACE_V2.md lines naming C10: 158, 245, 548, 549, 550, 712.

## 5. How it is computed (card part 3, lines 100 to 131)

- Part 3's headings: **Source.** line 102; **Processing.** line 104; **OPEN choices** line 126.
- In the code: 12 lines marked '# M:' (12 different names) in code/prod_C10_v2.py (grep).
- Lines of the card holding the word OPEN: 107, 108, 120, 126.

## 6. Edge cases (card part 4, lines 132 to 176; registers/EDGES_C10_V1.tsv 008bd46bc49a4073)

- 29 cases in EDGES_C10_V1.tsv: 15 shared input cases (N ids) and 14 own cases (E ids).
- Part 4's headings: **C10's own cases:** line 158.
- Per name: section 2, column edge cases.
- The check: code/edges_check_v14.py e19171305bb52189 with --card (case ids E<n> or N<n>).

## 7. Tests (card part 5, lines 177 to 198)

The test rows of part 5 (the first cell, its line, and the card's words, quoted, cut at 200 characters):

| test | card line | the card says |
|---|---|---|
| T1 Edge cases | 181 | "each case planted as real files (code/plant_Q1_v2.py, a new folder per run on the SSD), read through prod_C13_v1.py (D-1 and D) and then prod_C10_v1.py: day() for a case read at m, at() for a case rea" |
| T2 Two readings | 182 | "each case through the independent reading code/oracle_C10_v1.py (C13's reading oracle_C13_v3.py, then C10's rules; edges_check_v14.py --card, before building) / it equals the hand answer" |
| T3 Real day | 183 | "17 Sep 2026: every setting at every minute end, the coin settings of the 48 coins and the market / every value equals the independent reading on the day's rows (oracle_C10_v1.py on C13's trades readin" |
| T4 Stamps and empties | 184 | "every value of T3's day() / the 8 stamps filled; empty never 0; known_at never after as_of; the stamper refuses a value beside a reason and a known_at after as_of" |
| T5 Same bytes | 185 | "day() of 17 Sep run twice / the same hash" |
| T6 Levels | 186 | "from T3 / the scale written into part 1 (a later edition)" |
| T3 rows text against the built part | 192 | "20 Jul: edition 2 62694f558135a228, the built part (edition 1) 62694f558135a228: SAME (C13 parts of 20 and 19 Jul read, text 093f4ce6c9d922ef and 4b6fbe8e7aa9e41e as their manifests; 4 coins of 20 Jul" |
| T4 stamps | 193 | "20 Jul: 3,067,200 rows stamped, 0 faults, the stamper refused 2 of 2 planted faults: PASS" |
| T5 same bytes | 194 | "day() twice: 20 Jul 2be98b9664fb2569 twice, 17 Sep e72bc4a2c55f8a98 twice: SAME. The rows digest (manifest left out) 20 Jul c99fefa4441a490b, 17 Sep 159a2dfc37b2722e; the full digest differs from edit" |
| Breaks of rule 20 (20 Jul) | 195 | "value read as float: CAUGHT; stale inverted: CAUGHT; D-1 window 1,439 minute ends: CAUGHT" |
| T1 and T2 | 197 | "edition 1's day() is imported unchanged: its T1 cases run the same code; T1 again through edition 2 and T2 (edges_check_v14 --card on this card) filed as runner jobs, results in hb/DB2.txt and work_DB" |

Files part 5 names, with their sha16 on disk today:

| file | sha16 | card lines |
|---|---|---|
| code/edges_check_v14.py | e19171305bb52189 | 182 |
| code/oracle_C10_v1.py | 17828c5fcad11b99 | 182, 183 |
| code/oracle_C13_v3.py | b1c756e0024bc2a1 | 182 |
| code/plant_Q1_v2.py | ed3fdffe3f368d16 | 181 |
| code/prod_C10_v1.py | f7b5e8edc14510ed | 181 |
| code/prod_C13_v1.py | 87efdabe7b3d443a | 181 |
| work_DB2/OPT_REPORT_V1.md | e05505f16e82882a | 197 |
| work_DB2/opt/c10v2_ | a name pattern in the card (the text goes on with '<'), not one file | 188 |

Runner jobs part 5 names, and their logs:

| job | log | card lines |
|---|---|---|
| 6842 | orch1_20260817/runner/Q_FAST/logs/6842_judge_DB2_opt_C10v2_20260720.log; orch1_20260817/runner/Q_FAST/logs/6842_judge_DB2_opt_C10v2_20260720.status | 188 |
| 6843 | orch1_20260817/runner/Q_HEAVY/logs/6843_judge_DB2_opt_C10v2_20260917.status; orch1_20260817/runner/Q_HEAVY/logs/6843_judge_DB2_opt_C10v2_20260917.log | 188 |

Heartbeat lines named: hb/DB2.txt.

## 8. Interfaces: who reads C10, and how

| reader | what it reads | how | source |
|---|---|---|---|
| FIFTHS (prod_FIFTHS_v6.py) | C10's built part | handed in by the day build | V23 row FIFTHS, column needs: C10 |
| HEALTH (prod_HEALTH_v5.py) | C10's built part | handed in by the day build | V23 row HEALTH, column needs: C10 |
| the UI | every name, per coin | u2_read.py 9e36daa49433e596 reads volat_l0b/<D> (by_coin/) | L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 line 32; UI_EVERY_METRIC_V1.md 10d26a8e60f7f1b8 (20 and 21 Jul: 44,245 of 44,245 producer and name pairs found) |

- Name only, no import line (a docstring, a comment or a string; nothing read through it): the edition or driver of C11, C8, C9 names prod_C10_v2.
- registers/L0B_READERS_AUDIT_V1.md a2c7aea1c2de2448 lines naming C10: 86.
- An import row says which edition's code the reader loads; ARCH_A1_V1.md and registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5 show what such a row can mean for the values (A1).
- The card's own readers: part 1, "Who reads it today" (section 1).
- The engine: no file ARC read records the engine reading C10's built files (as ARCH_A1_V1.md section 8).

## 9. Build and days

- Every build and rebuild goes through code/day_build_v32.py f531637918e240c6 on the editions register (registers/DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71). C10's driver: code/prod_C10_v2.py e6faa060e5a51ad0, arguments 'part_D=@C13:0 part_Dm1=@C13:-1 packs={PK} workers=8 digest=prove_C10_v1', packs style parts, MEM 2,600 MB (V23 row C10).
- The editions of C10 in code/:

| file | sha16 | written UTC | status |
|---|---|---|---|
| code/prod_C10_v1.py | f7b5e8edc14510ed | 2026-10-05T02:15:16Z | older |
| code/prod_C10_v2.py | e6faa060e5a51ad0 | 2026-10-05T19:55:24Z | in force (V23) |

- The days, from each day folder's parts/C10.manifest.tsv (read 2026-10-06T10:35:55Z; a final is the folder volat_l0b/<D> points to):

| day | folder | edition | rows | coins | C10.tsv.gz sha16 | t5_hash | verdict | written UTC | sealed |
|---|---|---|---|---|---|---|---|---|---|
| 20260706 | 20260706_r3 | prod_C10_v2.py | 3,067,200 | 51 | 5859c355574e20fe | 4b5dcce29f3d72e2 | NO_T5 | 2026-10-05T23:55:37Z | yes |
| 20260707 | 20260707_r3 | prod_C10_v2.py | 3,067,200 | 51 | 7cdb4aa99c43536e | 3ae34b08b291671a | NO_T5 | 2026-10-05T23:57:03Z | yes |
| 20260708 | 20260708_r3 | prod_C10_v2.py | 3,067,200 | 51 | d113ce2422044b18 | ac8638b4861cd240 | NO_T5 | 2026-10-05T23:58:41Z | yes |
| 20260709 | 20260709_r3 | prod_C10_v2.py | 3,067,200 | 51 | 5559d7200ed95032 | 8d82c826f8e8193c | NO_T5 | 2026-10-05T23:59:33Z | yes |
| 20260710 | 20260710_r3 | prod_C10_v2.py | 3,067,200 | 51 | d19a6317297612a8 | 16daf08528fdda61 | NO_T5 | 2026-10-06T00:00:32Z | yes |
| 20260711 | 20260711_r3 | prod_C10_v2.py | 3,067,200 | 51 | 348565e78d1f6d3b | 0ce3ca9beca89049 | NO_T5 | 2026-10-06T00:00:38Z | yes |
| 20260712 | 20260712_r3 | prod_C10_v2.py | 3,067,200 | 51 | e34c578aec2711aa | 02a36420d5069814 | NO_T5 | 2026-10-06T00:00:48Z | yes |
| 20260713 | 20260713_r3 | prod_C10_v2.py | 3,067,200 | 51 | 250c6fe32107e38d | a1fd77bde7aa82de | NO_T5 | 2026-10-06T00:01:15Z | yes |
| 20260714 | 20260714_r3 | prod_C10_v2.py | 3,067,200 | 51 | 2ce166669bca7735 | 3b3ded1634567962 | NO_T5 | 2026-10-06T00:01:43Z | yes |
| 20260715 | 20260715_r3 | prod_C10_v2.py | 3,067,200 | 51 | 4256f3d6e7c3f880 | 9d39b707d678cafe | NO_T5 | 2026-10-06T00:02:09Z | yes |
| 20260716 | 20260716_r3 | prod_C10_v2.py | 3,067,200 | 51 | 119cc16fd8755cce | c20019e2ca63bf14 | NO_T5 | 2026-10-06T00:02:29Z | yes |
| 20260717 | 20260717_r3 | prod_C10_v2.py | 3,067,200 | 51 | 12f80a2be2860b6b | 0edccaa9990cc1dd | NO_T5 | 2026-10-06T00:03:07Z | yes |
| 20260718 | 20260718_r3 | prod_C10_v2.py | 3,067,200 | 51 | ea82be8d70fe8cc7 | a42193843c3d2b40 | NO_T5 | 2026-10-06T00:03:27Z | yes |
| 20260719 | 20260719_r3 | prod_C10_v2.py | 3,067,200 | 51 | 4c46265a024b0961 | 66e624e8e27892c0 | NO_T5 | 2026-10-06T00:03:34Z | yes |
| 20260720 | 20260720_r3 | prod_C10_v2.py | 3,067,200 | 51 | e3aefbc26c8ca3f1 | df2c03ff59282bde | NO_T5 | 2026-10-06T00:21:02Z | yes |
| 20260721 | 20260721_r5 | prod_C10_v2.py | 3,067,200 | 51 | 63de26a78c5f6fcd | bcdbfeca306e56a4 | NO_T5 | 2026-10-06T00:37:21Z | yes |
| 20260722 | 20260722 | not built | - | - | - | - | - | - | no |
| 20260917 | 20260917 | prod_C10_v1.py | 2,946,240 | 49 | 3ba58d5e522f144b | b5a327b79e6b5eb8 | EQUAL | 2026-10-05T06:03:28Z | no (no SEAL file) |

- NO_T5: no test hash is recorded for that day; EQUAL: the day's hash equals the recorded T5 (UI_DATA_INTERFACE_V2 line 106).

## 10. C10's baseline rows (what the push check will read)

The rows C10 gets in the s2 table of the unit testbed/value_audit/ARCHITECTURE.md (ARCH_A1_V1.md section 12, form A, ruled). Sealed UTC = the file's modification time (stat, UTC). The first row is this file; its sha16 is written in the unit table, as a file cannot hold its own hash.

| piece | path (from this folder) | sha16 | sealed UTC | test that proves it | receipt | does | use when | reads | writes | calls |
|---|---|---|---|---|---|---|---|---|---|---|
| C10 architecture V1 | registers/ARCH_C10_V1.md | (in the unit table) | (when written) | the owner's ruling of the form (ARCH_A1_V1.md section 13, ruled 6 Oct 10:1xZ) | hb/ARC.txt, ARC PACKAGE DONE | C10's architecture: every name to its card lines; inputs, outputs, edge cases, tests, readers, days | before reading or changing C10 | the registers it names | - | - |
| C10 card V2 | registers/CARD_C10_V2.md | 2ee4df6dea3dc84f | 2026-10-05T20:01:23Z | T2 (edges_check_v14 --card) | card part 5 | C10's definition, five parts | before reading or changing C10 | - | - | - |
| C10 settings V1 | registers/SETTINGS_C10_V1.tsv | 8d53b17bfa8e6b04 | 2026-10-05T01:40:52Z | T1, T2 | card part 5 | the settings as data | read by code/prod_C10_v2.py | - | - | - |
| C10 edges V1 | registers/EDGES_C10_V1.tsv | 008bd46bc49a4073 | 2026-10-05T01:40:52Z | T2 | card part 5 | the 29 edge cases as data | T1 and T2 | - | - | - |
| C10 oracle_C10_v1.py | code/oracle_C10_v1.py | 17828c5fcad11b99 | 2026-10-05T01:59:48Z | named in card part 5 | card part 5, lines 182, 183 | oracle_C10_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3, THE INDEPENDENT READING OF C10 price_legs, written fr | the tests of card part 5 | - | - | - |
| C10 prod_C10_v1.py | code/prod_C10_v1.py | f7b5e8edc14510ed | 2026-10-05T02:15:16Z | - | - | prod_C10_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C10 price_legs, written from it | history; never for a new build | - | - | - |
| C10 prod_C10_v2.py | code/prod_C10_v2.py | e6faa060e5a51ad0 | 2026-10-05T19:55:24Z | T1 to T5 (card part 5) | card part 5, lines 177 on | prod_C10_v2.py (DB2 for the JUDGE, board 4g, 5 Oct 2026). PAPER F258. C10 price_legs, EDITION 2: edition 1 (prod_C10_v1. | the edition in force (L0B_EDITIONS_V23) | - | - | prod_C10_v1, prove_C10_v1 |
| C10 prove_C10_v1.py | code/prove_C10_v1.py | 84ec4fe59d5bd1e1 | 2026-10-05T02:22:05Z | - | - | prove_C10_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test) of C10 price_legs: a copy of prove_C9_v1.py (467 | not named by the card in force or V23 | - | - | - |

Not rows (outside the repo, on the WDBLACK drive; ARCH_A1_V1.md open choice 3 A): the driver ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/prod_C10_v2.py e6faa060e5a51ad0; work_DB2/OPT_REPORT_V1.md e05505f16e82882a.
The shared pieces it runs on get their rows in the unit's SHARED table: code/prove_C10_v1.py; the checker code/edges_check_v14.py and the builder code/day_build_v32.py.

## 11. Every edition of C10 (the baseline of 7 Oct 2026)

Generated 2026-10-07T19:17Z by work_JUDGE/docs/arch_baseline_v3.py 28c116384d02e97a from registers/PRODUCER_EDITIONS.tsv b8cfa057f77ef30c (its 179 rows) and code/. The same rows are in REGISTER.tsv (editions.*).

**In force:** row 143 (2026-10-07T14:00:18Z, INSTALL): prod_C10_v5.py fbf38a2bed1ee9c1; driver ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/prod_C10_v5.py fbf38a2bed1ee9c1; card CARD_C10_V4.md 547b306cc4eb09f3; status IN.

### 11a. Every installed row of C10, oldest first

| row | installed (UTC) | kind | edition | sha16 | driver | driver sha16 | card | status | the installer's pass record | the newest part of the row's note |
|---|---|---|---|---|---|---|---|---|---|---|
| 19 | 2026-10-07T00:39:53Z | SEED | prod_C10_v4.py | ace19a10e3946800 | prod_C10_v4.py | ace19a10e3946800 | CARD_C10_V3.md | IN | SEED L0B_EDITIONS_E1_DRAFT_V8.tsv 176debbdb7a95b5a READY (E1R: Wed Oct 7 00:31:39 UTC 2026 E) | LYD gL: import-only edition of prod_C10_v2.py (FOR LYD 21:42:06Z): rows digest equal to the in-force edition on 20 and 21 Jul (21 Jul also = the final's t5_hash; 20 Jul's record df2c03ff59282bde is not reproduced by the in-force code today, 0bdae80b292a6220 in-force and new alike) (jobs 8667,8651);  ... |
| 143 | 2026-10-07T14:00:18Z | INSTALL | prod_C10_v5.py | fbf38a2bed1ee9c1 | prod_C10_v5.py | fbf38a2bed1ee9c1 | CARD_C10_V4.md | IN | INSTALL PASS C10 prod_C10_v5.py fbf38a2bed1ee9c1 jobs 9102; card CARD_C10_V4.md 547b306cc4eb09f3 | EDITIONS edition (CLK, 7 Oct 2026): prod_C10_v5 = v4 reading the parts of every installed edition of C13 (CARD CARD_C10_V4.md); T5 job 9102 on C13 v3's parts: 20 Jul b5e6ced63ab8d944, the final byte for byte; the edition before: LYD gL: import-only edition of prod_C10_v2.py (FOR LYD 21:42:06Z): rows ... |

### 11b. Every code file of its edition family in code/ (installed or not)

| file | sha16 | installed in rows | the file's own first line |
|---|---|---|---|
| prod_C10_v1.py | f7b5e8edc14510ed | never | prod_C10_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C10 price_legs, written from its card |
| prod_C10_v2.py | e6faa060e5a51ad0 | never | prod_C10_v2.py (DB2 for the JUDGE, board 4g, 5 Oct 2026). PAPER F258. C10 price_legs, EDITION 2: edition 1 (prod_C10_v1.py |
| prod_C10_v3.py | 80c3fba8cbb3ea7c | never | prod_C10_v3.py (LYD for the JUDGE, 6 Oct 2026, board gL, FOR LYD 21:42:06Z: IMPORT-ONLY EDITION 3 = prod_C10_v1.py f7b5e8edc14510ed with ONLY its producer import through code/edition_loader_v1.py, C13 = EL.load('C13'); no rule, line or name changed). Edition 1: prod_C10_v1.py (the JUDGE lane, 5 Oct  ... |
| prod_C10_v4.py | ace19a10e3946800 | 19 | prod_C10_v4.py (LYD for the JUDGE, 6 Oct 2026, board gL: IMPORT-ONLY EDITION 4 = prod_C10_v2.py e6faa060e5a51ad0 (in force) with ONLY its imports changed: prod_C10_v3 (= edition 1 with C13 through code/edition_loader_v1.py) for prod_C10_v1, prove_C10_v2 for prove_C10_v1; nothing else). Edition 2: pr ... |
| prod_C10_v5.py | fbf38a2bed1ee9c1 | 143 | prod_C10_v5.py EDITION 5 (CLK for the JUDGE, 7 Oct 2026 14:0xZ, PAPER F258; FOR CLK 13:48:05Z: C13 v3 installed, row 94, its parts refused by the |

A new edition of C10 adds its row to PRODUCER_EDITIONS (the installer) and a new edition of this document whose section 0 names its sha16 (arch_check) and whose section 11 adds the row.
