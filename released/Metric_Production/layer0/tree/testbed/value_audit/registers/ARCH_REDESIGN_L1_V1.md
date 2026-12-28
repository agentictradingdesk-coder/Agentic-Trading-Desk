# ARCH REDESIGN L1 V1: layer 1, the vocabulary, on the built days (LYD for the JUDGE, board PLAN_v54 f32b2e5a05e2a60d item 6d, 6 Oct 2026). PAPER F258.

Design only: no unit, producer, card or day was changed. One fact per line, its source in square brackets; "LYD's recommendation" or "estimate" is not a ruling. The settings as data: registers/SETTINGS_PLAN_L1_V1.tsv. The common store and the bed's reader: registers/LAYERS_DESIGN_V1.md.

## 0. In short, for the owner
- L1 answers: for each fire and each reading, which fifth (Q1 to Q5) or word, cut only from the days before. Same rule as today (your ruling 1 A).
- New: it reads the built days only; at the fire's own second; every value stamped back to its built-day row.
- Every setting ready each day: window 10 days (7, 14, 30, 60, 90, 200 beside); all fires or by trigger kind; both sides or each side; at the fire or at the minute end.
- Measured on the 16 built days: 3,088 fires; 1,356 readings a fire (6 to 19 Jul), 4,128 (20, 21 Jul); reading a day takes 10 to 18 s on one core.
- The bed reads one setting of one day in about 4 ms (the record file: about 130 ms).
- A day of L1: about 35 to 50 s on 2 cores; 6 Jul to 19 Sep in about 30 minutes as one pool job on 2 cores (estimate).
- Size: about 77 MB a day (estimate); 6 GB to 19 Sep.
- 11 health checks a day; a FAIL stops the seal.
- Found: 52 fires on coins off the roster (no coin readings); WORDS rows known after their fire (never used); the word law has no share floor.
- Your choices: O1 to O7 (section 11), each with LYD's recommendation.

## 1. What L1 answers, and what it writes each day
- The question stays: for every fire of day D and every reading, which fifth (Q1 to Q5) or which word, judged only by what was known before D. [daybuilds/l1_vocabulary/ARCHITECTURE.md eaa0931c40ba720f s1; the owner's ruling 1 A, 08:3xZ: L1 keeps its own bucket rule, fed from the built days]
- What changes: the readings come from the built days (volat_l0b/<D>), at the fire's own microsecond, every value stamped; every setting the bed may vary is computed each day. [board PLAN_v54 f32b2e5a05e2a60d item 6d]
- A fire is every trigger the engine recorded: base CUSUM and the CUSUM_W30 and CUSUM_W40 windows, one fid each. [the owner's ruling 3 A; OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100 ruling 1; UI_DATA_INTERFACE_V2.md d11555ed2dc665d1 section 7.2]

### 1.1 Three parts a day (each one producer, built like a layer 0B producer)
| part | one row per | as_of_us | what it holds |
|---|---|---|---|
| L1_READ | fire x axis x reading moment | the fire's t | the reading: the value in force at t, with the l0b row it came from |
| L1_EDGE | axis x setting x field | D 00:00 | the cut serving D: counts, served or not, the 4 law cuts, the 19 cuts at 5 to 95 percent, the words of a word axis |
| L1_WORD | fire x axis x setting | the fire's t | the word: Q1 to Q5, or the word itself, or empty with its reason |
- An axis = (scope, producer, name): scope C the fire's own coin, M the market, B BTC. [by_coin files: UI_DATA_INTERFACE_V2 section 2]
- L1_WORD is a pure function of L1_READ and L1_EDGE (the law's step 3); it is stored so the bed only reads. [L1 ARCHITECTURE s1 (3): the old VOCAB_BUCKETS.csv was the same cache]

### 1.2 The files of a day (the one store form, LAYERS_DESIGN_V1.md section 2)
Home (proposed, open choice O1): ${DATA_DRIVE}/volat_lyr/L1/<D>, the final version of the day, like volat_l0b/<D>. [CARD_DAY_BUILD_V32.md 8244d9662df8ecd9 rules 1 to 3]
| file | what |
|---|---|
| L1_READ.tsv.gz, L1_EDGE.tsv.gz, L1_WORD.tsv.gz | THE RECORD: the l0b row form (banner; name coin as_of_us value known_at_us stale empty_reason flags; sorted by name, coin, as_of_us) [UI_DATA_INTERFACE_V2 section 2] |
| twin/<part>/*.npy and index.json | THE TWIN, the bed's read path: the same rows as numpy columns, memory mapped; one column per setting |
| parts/<part>.manifest.tsv, parts/<part>.inputs.tsv | the part's stamps (section 4) [l0b_write_v2.py 42623d6e674bd988 docstring] |
| MANIFEST_<D>.tsv | one line per part |
| HEALTH_<D>.tsv | one row per health check (section 6), PASS or FAIL with its counts |
| SEAL_<D>.tsv | written last: every file, size, sha16 [l0b_seal_v1.py form, UI_DATA_INTERFACE_V2 section 2] |

### 1.3 Names (the FIFTHS grammar, '|' between keys) [UI_DATA_INTERFACE_V2 section 5]
- L1_READ: `<scope>.<P>.<name>`, e.g. `C.A1.S08`, `M.C5.S01`, `B.C1.S03`; the minute-end reading beside: `C.A1.S08|at_minute_off`.
- L1_EDGE: `<axis>|K<k>|<pop>|<side>|<field>`; default `|K10|ALL|BOTH|`; a setting beside ends in `_off` (`|K14_off|`), as every l0b variant. [UI_DATA_INTERFACE_V2 section 2: a suffix ending in _off is switched off, hidden until asked]
- L1_WORD: `<axis>|K<k>|<pop>|<side>|<at>`, default `C.A1.S08|K10|ALL|BOTH|FIRE`.
- Fields of L1_EDGE: n (fires in the window), n_value, n_distinct, served (1 or 0), c20, c40, c60, c80 (the law's cuts), p05 to p95 (19 cuts), words (a word axis: its words joined by ',').

## 2. The inputs, from the built days only (volat_l0b/<D>, the final folder)
- The fire list: Y3's rows with fid= (one per recorded trigger: fid, coin, t). All 16 days. [CARD_Y3_V9.md 5db54644b448e8f1 rule 1; bench job 8291, measure M1]
- The readings: the by_coin files of each fired coin, MARKET and BTC (every producer's rows of that coin). [UI_DATA_INTERFACE_V2 section 2, by_coin]
- Names counted from MANIFEST_20260720.tsv 5f3af5ef2e5b84ec name_list (main = no '_off'; variants = '_off'):

| group | producers | main names | variants | rows at | days built |
|---|---|---|---|---|---|
| the 33 basic | A1 to Z3 | 512 | 235 | every minute end | 6 to 21 Jul |
| coin producers | COIN_C1, COIN_C1B, COIN_C2, COIN_C3 | 61 | 62 | every minute end | 6 to 21 Jul |
| fire readers | Y3 | 26 | 5 | each fire (and 10 minute names) | 6 to 21 Jul |
| fire readers | Y2, BOOKLEAN, COIN_C5, COIN_C10 | 47 | 26 | each fire | 20, 21 Jul (4 B: 6 to 19 Jul to build) |
| shapes | SHAPE_SLOPE, _TURN, _BURST, _TENURE, _PCTL24H | 208 | 80 | every minute end and each fire | 20, 21 Jul (4 B) |
| words | WORDS | 268 | 82 | each minute (market), each fire (fire families) | 20, 21 Jul (4 B); edition 7 coming (board 1a) |
| fifths | LEVELS | 329 | 1,358 | every minute end, each fire | 20, 21 Jul (4 B) |

- The axes in force at the fires, per producer and scope, are counted on every built day by the bench: work_LYD/bench_8291/AXES.tsv (section 8).
- LEFT OUT, never an axis:
  - Y1, TRUTH_PATH, TRUTH_GRADE, TRUTH_NET, TRUTH_MINUTE: outcomes, known after the fire; L4's inputs. [L1 ARCHITECTURE s1 (1): the labels are never read by the dial]
  - TRUTH_COPIES: copies of the COIN producers (kind copy). [UI_DATA_INTERFACE_V2 section 3]
  - FIFTHS (cuts, a scale), HEALTH (one row a day at 23:59), STREAM_HEALTH (stream states: read by health check H07, not an axis).
  - every '.positions_off' name: booked positions, not fires. [UI_DATA_INTERFACE_V2 section 7.2]
  - LEVELS's once-a-day scale names (.q1, .q2, .q3, .n, .n_zero, .n_empty and their windows): a scale, not a reading. [UI_DATA_INTERFACE_V2 section 7.6]
- L1's own earlier days: L1_READ of the K built days before D, from volat_lyr/L1/<d> (the final folder), for the cut.
- Nothing else: no old record, no store key, no PERIOD_REGISTER. The era = the days with a sealed final in volat_l0b. [LAYERS_REVIEW_V1.md aa664788a3ccdc9a section 2.1]

## 3. The time rule
- A reading of fire f at t, on a series (producer, name, scope): keep the rows with known_at_us <= t and as_of_us <= t; take the latest as_of_us. A row carrying fid= is used only for its own fire. [UI_DATA_INTERFACE_V2 section 4, "what was known at a moment t"; the JUDGE's laws: LAH's rule]
- The fire's own row known after t: empty, reason LATE (counted per producer: bench LOOKAHEAD.tsv).
- No row at or before t: empty, reason NO_ROW. The producer has no part that day: NO_PART. The fired coin has no by_coin file: NO_FILE. The fired coin has no row of a producer that day (off the roster): OFF_ROSTER.
- A fire at 00:00:xx reads D's 00:00 row (the first minute end of D); no D-1 file is needed. [UI_DATA_INTERFACE_V2 section 4: minute rows k = 0 to 1,439]
- The cut serving D: from L1_READ of the K built days strictly before D; as_of_us = known_at_us = D 00:00. D's own fires are never in D's cut. [L1 ARCHITECTURE s1 (2), (4)]
- The word: known_at_us = the later of the reading's and the cut's. A reader at T sees it only when T >= t. [same]
- A day of layer 0B rebuilt (a new final, its SEAL sha16 changes): every L1 day that read it is stale; H09 names them; they are rebuilt as new versions. [CARD_DAY_BUILD_V32 rule 1]

## 4. The stamps: every value traces back to the built days and the raw data
The owner (08:5xZ, FOR LYD 08:51:53Z):

| level | stamp | L1_READ | L1_EDGE | L1_WORD |
|---|---|---|---|---|
| row | as_of_us | the fire's t | D 00:00 | the fire's t |
| row | known_at_us | the l0b row's known_at | D 00:00 | the later of its reading's and its cut's |
| row | stale | the l0b row's | 0 | its reading's |
| row | empty_reason | the l0b row's, or NO_ROW, LATE, NO_PART, NO_FILE, OFF_ROSTER | FEW_FIRES (n = 0), EDITION_ABSENT (no day before D) | its reading's, or NOT_SERVED, EDITION_ABSENT, NOT_IN_WINDOW (a word the window never showed) |
| row | flags | src=<P>:<name>:<coin>:<as_of_us> (the l0b row key), the l0b row's own flags, fid=<fid> last | win=<first day>:<last day>:<days>, THIN when fewer days than K | fid=<fid> last |
| row | name | the axis (section 1.3) | the axis, the setting, the field | the axis and the setting |
| part | parts/<part>.manifest.tsv | edition file and sha16, settings register and sha16, rows, names, coins, file and text sha16, seconds, t5 hash, verdict, written UTC [l0b_write_v2 form] | same | same |
| part | parts/<part>.inputs.tsv | every l0b file read: day, final folder, SEAL_<D> sha16, file, sha16 | every L1 day read: its final folder and SEAL sha16 | its L1_READ and L1_EDGE of D (file sha16) |
| day | MANIFEST_<D>.tsv | every part, its rows and sha16 | | |
| day | HEALTH_<D>.tsv | every check of section 6 with its verdict and counts | | |
| day | SEAL_<D>.tsv | every file with size and sha16; the builder, register and plan sha16; sealed UTC; read-only after [l0b_seal_v1 form] | | |

- A number's trail (example): the word Q4 of fid AAVE_1784506231 on C.A1.S08 under K10 -> its L1_WORD row (setting in the name, fid in the flags) -> L1_EDGE row C.A1.S08|K10|ALL|BOTH|c60 and c80 (win= names the 10 days; inputs.tsv names their L1 seals) and L1_READ row C.A1.S08 (src=A1:S08:AAVE:<as_of_us>) -> the row of volat_l0b/<D>/A1.tsv.gz (its manifest: prod_A1_v2.py c9f813ba60f4ac20; its inputs.tsv: the packs) -> the raw recording. [UI_DATA_INTERFACE_V2 sections 2 and 4]
- The bed's twin carries the same stamps as columns (as_of_us, known_at_us, stale, reason code, fid index); index.json names the record file and its sha16, so a twin value points to its record row.
- No stamp is new to the project: every one is layer 0B's, plus src= (the input row key) and win= (the window). [UI_DATA_INTERFACE_V2 section 4]

## 5. The settings the bed gets (the data file: registers/SETTINGS_PLAN_L1_V1.tsv)
Default first (the ruled value); "beside" = computed every day, switched off until asked.

| id | setting | values | what it answers | source |
|---|---|---|---|---|
| L1.S01 | K, the days in the cut | 10; beside 7, 14, 30, 60, 90, 200 | how much memory makes a fifth | dial_edges_day.py d5bd952d780b7b19 line 67 (K_DEFAULT = 10); the window dial of FIFTHS (UI_DATA_INTERFACE_V2 section 5, R9) |
| L1.S02 | POP, the fires the cut is made from | ALL; beside KIND (CUSUM, CUSUM_W30, CUSUM_W40 apart) | do base and window fires read alike | the owner's ruling 3 A; fid forms R8 (UI_DATA_INTERFACE_V2 section 7.2) |
| L1.S03 | SIDE, the fires by trade side | BOTH; beside OWN (LONG and SHORT cut apart) | do longs and shorts have the same shape | FACTORY_THOUGHT_PROCESS_V1.md 19e5682784e11e1d line 1 (the owner, 2 Oct 23:46) |
| L1.S04 | AT, the reading moment | FIRE (in force at the fire's microsecond); beside MINUTE (the last full minute end, the fire's own fire-second row left aside) | does the fire-second fill move the fifth | STEP2_BUILD_SKILL_V3 output item 4; CARD_LEVELS_V10.md 9adb657db322a2a8 rule 18 (the fire-second fill) |
| L1.S05 | AXES, which names | MAIN (no '_off'); beside VARIANTS ('_off' names) | the readings the owner may switch on | UI_DATA_INTERFACE_V2 section 2 (a '_off' name is hidden until asked) |
| L1.S06 | SCOPE, whose reading | C (the fire's coin) and M (MARKET); beside B (BTC's own rows) | the coin, the market, BTC | by_coin files (UI_DATA_INTERFACE_V2 section 2) |
| L1.S07 | SERVE_SHARE | 0.6 (the law); the counts n and n_value stored, so any floor is read without a rebuild | is an axis served | dial_edges_day.py line 72 |
| L1.S08 | SERVE_DISTINCT | 3 (the law); n_distinct stored | same | dial_edges_day.py line 73 |
| L1.S09 | WORDS_MAX | 8 (the law): a word axis is served with 1 to 8 words | same | L1 ARCHITECTURE s1 (2) |
| L1.S10 | BUCKETS | Q5: cuts at 20, 40, 60, 80 percent, linear interpolation, 6 decimals; a value at a cut is in the lower fifth; the 19 cuts at 5 to 95 percent stored beside | which fifth | L1 ARCHITECTURE s1 (2), (3); LAYER2_SPEC_V1 s10 (the quintile ruling 20260904) |

- S01 x S02 x S03 x S04 = 7 x 2 x 2 x 2 = 56 combinations, on every axis of S05 and S06. Precomputed every day (open choice O3 A): the default and every one-setting change, 10 word settings (13 cuts an axis: the default, K 6 beside, KIND 3 kinds, OWN 2 sides, MINUTE); the other 46 combinations are read through the part's own function from the stored readings, in about a second (section 8). S07 to S10 are the law: fixed numbers, their counts stored. No number above is new: each is a law, a ruling or the owner's own dial.
- The record holds L1_READ for both moments, L1_EDGE for the 13 cuts, and L1_WORD for the default on the default axes; the twin holds all of it and L1_WORD for the 10 settings on every axis. (Open choice O3.)
- The asymmetries are L4's settings; L1 gives their raw material: SIDE OWN shows whether a reading's fifths differ between longs and shorts.

## 6. The health checks, on every built day, before the seal
The owner (08:5xZ): "We also need health checks for each layer." Form: layer 0B's day checks (registers/CARD_DAY_COMPLETE_V4.md 532d2f9ef27d0f8c, code/day_complete_v17.py a3477c2b73d96237) and the stream pass (registers/STREAM_HEALTH_PASS_20260720_21_V3.md 4fbe9978b8f604b0). A FAIL stops the day's seal; a NOTE is printed, never hidden. Each check writes one row of HEALTH_<D>.tsv: check, verdict, counts, the first 20 faults.

| id | check | PASS when |
|---|---|---|
| L1.H01 | COMPLETE | every fire of D's list has an L1_READ row for every axis of the register (a value, or empty with its reason); every axis x setting has an L1_EDGE row; every fire x axis has an L1_WORD cell for each of the 10 precomputed settings (twin) and a record row for the default on the default axes |
| L1.H02 | NO LOOK-AHEAD | 0 rows with known_at_us after as_of_us; 0 readings with known_at after the fire's t; every window day before D; the twin's known_at equal |
| L1.H03 | STAMPS | layer 0B's B1 to B6: whole numbers; stale 0 or 1; value empty if and only if a reason; sorted, no key twice (name, coin, as_of_us, fid); the banner equals the manifest; fid= on every fire row and the fid in D's fire list [CARD_DAY_COMPLETE_V4 (b)] |
| L1.H04 | THE LAW RE-CUT | the 4 cuts, served flags and counts of every axis under the default setting recomputed apart from the window's L1_READ rows: equal at every axis (6 decimals) |
| L1.H05 | IDENTITIES | the windows nest: the days of K7 inside K10 inside K14, and n never falls as K grows; the kinds sum: n(CUSUM) + n(W30) + n(W40) = n(ALL); the sides sum: n(LONG) + n(SHORT) = n(BOTH); a word axis's words are the window's words |
| L1.H06 | COPIES | every L1_READ value, stamp and reason equals the l0b row its src= names (all rows) |
| L1.H07 | STREAMS | a reading at a minute where its stream is DOWN (STREAM_HEALTH S01) is stale or empty; else listed [CARD_DAY_COMPLETE_V4 (e) E2] |
| L1.H08 | DAY TO DAY | per axis against D-1: served to refused or back, a cut moved more than 10 times (layer 0B's D3 rule), the share of fires with a value halved; each a NOTE with its reason, a FAULT only past a norm the owner rules (open choice O5) |
| L1.H09 | INPUT SEALS | l0b day D: SEAL check OK and its folder the final of D; each window day of L1: sealed and final; every one recorded in parts/<part>.inputs.tsv; an L1 day whose input seal changed since is named STALE |
| L1.H10 | TWIN EQUALS RECORD | every record row equals its twin cell (value, stamps, reason); the twin's words recomputed from the twin's readings and cuts by the one function: equal |
| L1.H11 | SEAL | SEAL_<D>.tsv lists every file with its size and sha16; the folder read-only; l0b_seal_v1.py check: SEAL OK [UI_DATA_INTERFACE_V2 section 2] |

## 7. How a new edition lands (the 3 steps, then the days)
- An L1 part is a producer like layer 0B's: card, code, tests (step 1 the card, step 2 the producer, step 3 the tests), the checker code/edges_check_v14.py. [registers/STEP1_LEAN_SKILL_V3.md, STEP2_BUILD_SKILL_V3.md, STEP3_TEST_SKILL_V4.md]
- New files only: code/prod_L1_<PART>_v<n>.py; registers/CARD_L1_<PART>_V<n>.md, SETTINGS_L1_<PART>_V<n>.tsv, EDGES_L1_<PART>_V<n>.tsv; oracle and prover editions. Never written over. [the JUDGE's laws]
- The register row: one row per part in a layers' editions register, registers/LYR_EDITIONS_V<n>.tsv, in the form of registers/L0B_EDITIONS_V22.tsv 64e055187eb7e100 (edition, sha16, settings, driver, inputs, argv, MEM_MB, needs, status, t5_by_day); a change is a new V. [DAY_BUILD_HOWTO_V4.md 7548cdd613ea1a71 section 1]
- The baseline row: one row per piece in daybuilds/l1_vocabulary/ARCHITECTURE.md s2 (path, sha16, sealed UTC, the test that proves it, the receipt); ops/baseline_check.py then counts it; the old rows stay as history. [PROJECT_STRUCTURE_V1.md 40361eb2c5d83fe1 sections 2 and 5]
- The days: built again as new versions <D>_r<n>; the old final leaves for volat_lyr_old; nothing deleted but by the owner. [CARD_DAY_BUILD_V32 rules 1 to 3]
- What a change touches: L1_READ of day X feeds the cuts of the up to 200 later days whose window holds X (K 200). A new L1_READ of X rebuilds L1_EDGE and L1_WORD of those days (cheap: section 8); H09 names each stale day.
- First build: the era from 6 Jul. The 20 producers built later on 6 to 19 Jul (ruling 4 B) give new layer 0B finals of those days; L1 then rebuilds from 6 Jul.


## 8. Size and time per day (measured on the 16 built days where an input exists; else an estimate, said so)
Measured by job 8291 (work_LYD/bench_v1.py f4174d6278e95614; results work_LYD/bench_8291/RESULTS.tsv 0c8e260d6052f225, AXES.tsv f43d25e2b1a1168e, LOOKAHEAD.tsv dd5c2467ea53d6db, EDITIONS.tsv ff685ef173208ae5; log JOB8291.log 3e4b14f8861eb379): 16 days in 188 s wall, 361 s cpu (1.9 cores), largest process 763 MB; every day read from its final folder, its SEAL sha16 in the M1 rows.

| day | fires | fired coins | fires off the roster | axes in force | L1_READ seconds (1 core) | rows read | readings twin MB |
|---|---|---|---|---|---|---|---|
| 6 Jul | 104 | 35 | 7 | 1,356 | 14.7 | 22,235,784 | 3.1 |
| 7 Jul | 89 | 34 | 14 | 1,356 | 14.3 | 21,580,269 | 2.7 |
| 8 Jul | 98 | 35 | 11 | 1,356 | 15.6 | 22,235,658 | 3.0 |
| 9 Jul | 95 | 30 | 1 | 1,356 | 14.0 | 20,269,995 | 2.9 |
| 10 Jul | 102 | 25 | 2 | 1,356 | 11.8 | 16,994,142 | 3.1 |
| 11 Jul | 195 | 26 | 6 | 1,356 | 12.6 | 17,651,295 | 5.8 |
| 12 Jul | 583 | 25 | 0 | 1,356 | 13.7 | 17,659,443 | 17.4 |
| 13 Jul | 466 | 27 | 0 | 1,356 | 14.5 | 18,967,386 | 13.9 |
| 14 Jul | 306 | 24 | 5 | 1,356 | 11.6 | 16,343,226 | 9.2 |
| 15 Jul | 168 | 25 | 2 | 1,356 | 11.6 | 16,995,528 | 5.0 |
| 16 Jul | 178 | 22 | 0 | 1,356 | 11.0 | 15,685,338 | 5.3 |
| 17 Jul | 190 | 25 | 0 | 1,356 | 12.3 | 17,651,190 | 5.7 |
| 18 Jul | 141 | 24 | 0 | 1,356 | 11.5 | 16,994,961 | 4.2 |
| 19 Jul | 158 | 21 | 0 | 1,356 | 10.3 | 15,029,718 | 4.7 |
| 20 Jul | 115 | 21 | 0 | 4,128 | 17.4 | 25,364,434 | 10.7 |
| 21 Jul | 100 | 23 | 4 | 4,128 | 18.0 | 26,375,346 | 9.4 |
- 3,088 fires in all, equal to L15's count of Y3 fids per day. [LAYERS_REVIEW_V1.md section 1]
- 52 fires (1.7 percent) are on coins with no basic-producer row that day, only Y3's (off the roster, as OP is): BEAT, DEXE, GRAM on 6 to 8 Jul; OP on 9 to 11 and 21 Jul; CRV on 14 and 15 Jul. L1 marks their coin readings OFF_ROSTER (a word layer 0B already uses). [bench twins, read 10:4xZ; OWNER_RULINGS_20261006_MORNING_V1.md eba975b8541b1a16 item 2; UI_DATA_INTERFACE_V2 section 7.2]
- Axes by scope (main + variants): 12 Jul C 304 + 172, M 276 + 103, B 307 + 194 (1,356); 20 Jul C 833 + 750, M 628 + 823, B 540 + 554 (4,128). Default set (O4 A, MAIN, C and M): 580 axes on 6 to 19 Jul, 1,461 on 20 and 21 Jul.
- LATE: WORDS fire rows known after their fire: 4,140 on 20 Jul, 3,600 on 21 Jul (truth labels at e + 240 min, and the look-ahead WORDS edition 7 removes, board 1a); never used. No other producer had one. [LOOKAHEAD.tsv]
- The cut (the law, one K): 0.03 to 0.29 s a day (M5, K 7, 10, 14). Served on 20 Jul at K10: 1,163 numeric axes and 20 of 21 word axes; on 21 Jul (window holding one 58-producer day): 1,166 numeric and 296 of 332 word axes. The 20 producers' numbers are refused until they hold 60 percent of the window's fires (ruling 4 B builds them on 6 to 19 Jul). [EDITIONS.tsv]
- Found: the word law has no share floor (1 to 8 words in the window is enough), so 296 word axes are served on 21 Jul from one day in ten. A fact for the owner (open choice O7).

Per day, with every producer on every day (after 4 B), 193 fires (the 16 days' mean), 4,128 axes:
| step | seconds | source |
|---|---|---|
| L1_READ | 18 (one core); about 9 with 2 workers by coin | measured: 17.4 and 18.0 on 20 and 21 Jul |
| L1_EDGE, 13 cuts a setting each (default and every one-setting change) | 4 to 20 (grows with K: up to 76 days in the window by 19 Sep) | measured 0.29 s per cut at 2,884 window fires; the rest an estimate |
| L1_WORD, 10 settings | under 1 | estimate (a sorted search over fires x axes) |
| record write, checks H01 to H10, seal | about 10 | estimate (layer 0B's close: 96 s for 55.9 million rows, OPT_MEASURE_V3.tsv 72411c2fde4dc6b3) |
| one day in all | about 35 to 50 on 2 cores | estimate built on the measured parts |

| size per day (193 fires, 4,128 axes) | MB | source |
|---|---|---|
| twin L1_READ (2 moments, 23 bytes a cell) | 37 (111 on a 583-fire day) | measured form: 17.4 MB for 583 x 1,356 one moment |
| twin L1_EDGE (13 cuts x 19 percentiles, counts) | 9 | estimate |
| twin L1_WORD (10 settings, 1 byte) | 8 | estimate |
| record (gz): READ 1.6 million rows, EDGE 0.48 million, WORD default 0.28 million | about 23 | estimate at layer 0B's 9.4 bytes a row (20 Jul: 55,941,566 rows in 528 MB) |
| in all | about 77 a day; 6 Jul to 19 Sep (76 days) about 6 GB; a year about 28 GB | estimate |

## 9. The runner plan (the form of layer 0B's pool: DAY_BUILD_HOWTO_V4 sections 2 and 6; WAY_OF_WORKING_V1.md 0c36bbedb7a5b679)
- History (6 Jul to the last built day): ONE pool job. Phase A: L1_READ of every day (days independent; inside a day, one worker per fired coin, MARKET and BTC). Phase B: L1_EDGE and L1_WORD of every day (each needs phase A of its window days only). Then per day the health checks and the close (assemble, twin, seal, read-only, seal check, final pointer).
- Daily (the live edge): one job after layer 0B seals day D ('FINAL <D> OK' in its log); needs the L1 finals of the window days; then D's close.
- Cores and memory: 2 workers unless the JUDGE says more; '# CORES 2' and '# MEM_MB' = the measured peak plus 10 percent (section 8). Under 4,096 MB: no heavy slot (HEAVY_SLOTS=6 stay for layer 0B and the packs). [WAY_OF_WORKING_V1 rules 1 and 3; the JUDGE 5 Oct 09:21Z: HEAVY_SLOTS=6]
- Beside layer 0B's pools: a 14-day layer 0B pool took 6.1 cores and at most 35,969 MB (job 7022); L1's pool takes 2 cores and the memory of section 8, so both fit the Mac's 15 cores and 64 GB at once. [DAY_BUILD_HOWTO_V4 section 6; WAY_OF_WORKING_V1 section 1]
- Memory measured: the bench's main process 763 MB, each worker 268 to 460 MB while reading a whole day (RESULTS.tsv DAY rows; JOB8291.log). A 2-worker L1 pool declares MEM_MB 2,000 (estimate until a built L1 is measured); the K 200 cut is made in chunks of axes, so a worker stays under 1 GB.
- Time: the history (76 days to 19 Sep) about 30 minutes on 2 cores (76 x about 45 s / 2: estimate); a new day about 45 s.
- Order on the board: L1 runs after the layer 0B finals it reads, before L2 (L2 reads L1_WORD). A layer 0B rebuild of day X queues L1 of X and the later days H09 names.

## 10. The tests the build lane will run (step 3; the boundary cases to plant)
- T1 every case through the producer, T2 the independent reading (an oracle from the card only), T3 the real days against a recompute written apart (this file's bench readings, work_LYD/bench_v1.py, are one such recompute of L1_READ), T4 stamps, T5 day() twice the same hash. [STEP3_TEST_SKILL_V4.md]
- The boundary cases, each with an exact answer in the card:

| case | the edge | expected |
|---|---|---|
| E1 | a fire exactly at a minute end | that minute's row is in force (as_of <= t) |
| E2 | a reading known exactly at t; one known 1 microsecond after | used; the row before it, or LATE for the fire's own row |
| E3 | two fires of one coin at one microsecond (CUSUM_W30 and CUSUM_W40) | two rows, equal but the fid [ruling 17] |
| E4 | a shape with a minute row and the fire's own fire-second row | AT FIRE: the fire row; AT MINUTE: the minute row |
| E5 | an axis with a value on exactly 60 percent of the window's fires; one fire fewer | served; refused |
| E6 | exactly 3 distinct values; 2 | served; refused |
| E7 | a value exactly at a cut | the lower fifth |
| E8 | a word axis with 8 words; 9; a word the window never showed | served; refused; NOT_IN_WINDOW |
| E9 | the era's first day; its second day | EDITION_ABSENT; THIN (1 day) |
| E10 | K above the days built | THIN, the days counted in win= |
| E11 | a fired coin with no by_coin file | NO_FILE |
| E12 | a producer with no part that day (the 20 on 6 to 19 Jul) | NO_PART; the axis refused under 60 percent |
| E13 | a window day rebuilt after D was built | H09 names D STALE |
| E14 | a fire at 00:00:00.5 | D's 00:00 row |
| E15 | KIND for a W30 fire before 13 Jul (no W30 fire in the window) | FEW_FIRES (n = 0) |
| E16 | a '.positions_off' name, a label producer, FIFTHS, HEALTH | never an axis |

## 11. Open choices for the owner (LYD's recommendation first)
- O1 Where the layer stores live. A (recommended): ${DATA_DRIVE}/volat_lyr/<UNIT>/<D>, one final per day like volat_l0b, its budget a DISK_PLAN row (DSK). B: inside volat_l0b/<D> as more producers (every layer change would make a new layer 0B version).
- O2 The builder. A (recommended): the day builder's pool runs the layers too (a new edition: a unit root, needs over a window of days; the same admission, seal and final rule as layer 0B). B: the one command tools/day.py v2 per unit (LAYERS_REVIEW_V1 section 4).
- O3 What is precomputed. A (recommended): the default and every one-setting change (10 word settings, 13 cuts an axis: about 77 MB a day); the other 46 combinations on demand by the part's own function (about a second); the record holds READ, EDGE and the default WORD, the twin all of it. B: all 56 precomputed (168 cuts an axis, about 195 MB a day, about 15 GB to 19 Sep: estimate).
- O4 The axes on by default. A (recommended): MAIN names, scopes C and M, plus the catalogue's BTC names; variants and BTC's own coin rows beside, switched off. B: everything on.
- O5 Day-to-day norms (H08). A (recommended): NOTE only, until the owner rules a norm per axis kind. B: layer 0B's 10 times rule as a FAULT now.
- O6 The twin's file form. A (recommended): numpy .npy columns, memory mapped (no new library; measured in section 8). B: Parquet (needs pyarrow on the Mac; the bench records whether it is there).
- O7 The word law's floor. A (recommended): keep the law as written (1 to 8 words, no share floor) and show the share beside every word axis, so the bed sees a word axis served from one day in ten; B: give word axes the 60 percent floor of the numeric law (a change of the law: the owner's).

## 12. Gaps
- Measured on the 16 built days only (6 to 21 Jul); 22 Jul to 19 Sep are being built (board 2e). The 20 producers are on 20 and 21 Jul only until ruling 4 B builds them on 6 to 19 Jul.
- 20 and 21 Jul get new finals now (jobs 8292 and 8293 filed by others, 10:2xZ); the bench read the finals of 10:25Z (20260720_r2, 20260721_r4: their SEAL sha16 in RESULTS.tsv M1 rows).
- The cut was measured for K 7, 10 and 14 on the default population; K 30 to 200, KIND, OWN and MINUTE are estimates until a built L1 measures them.
- WORDS edition 7 (board 1a) changes WORDS's fire rows; L1's WORDS axes follow its finals.
- The axis register V2 (which names are axes, their kind and scope) is written by the build lane from MANIFEST name lists and the catalogue; this file counts them, it does not fix them.
- No L1 code exists for the built days yet: every time and size not marked measured is an estimate.

## 13. Files
- registers/ARCH_REDESIGN_L1_V1.md (this file), registers/SETTINGS_PLAN_L1_V1.tsv, registers/LAYERS_DESIGN_V1.md.
- ${DATA_DRIVE}/judge_scratch/work_LYD/bench_v1.py f4174d6278e95614 (the benchmark), its job 8291_judge_LYD_bench.job.sh.tmp 65588ac89a73d858, its log JOB8291.log 3e4b14f8861eb379, its results bench_8291/ (RESULTS.tsv 0c8e260d6052f225, AXES.tsv f43d25e2b1a1168e, LOOKAHEAD.tsv dd5c2467ea53d6db, EDITIONS.tsv ff685ef173208ae5, DONE.txt 9a40cffd86e3b9c4; twin samples, 0.59 GB).
