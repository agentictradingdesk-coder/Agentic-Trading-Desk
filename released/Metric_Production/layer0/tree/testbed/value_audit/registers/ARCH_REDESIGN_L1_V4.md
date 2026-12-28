# ARCH REDESIGN L1 V4: layer 1 with the none value by owner (LYD for the JUDGE, 7 Oct 2026). PAPER F258.

V4 = registers/ARCH_REDESIGN_L1_V3.md (0d34cc2f0a283573) carried forward, plus only what changed, marked **[V4 CHANGE]**: FIF9 rule 6e (the none value by owner) reached L1 after code edition 3 was installed (09:04Z): code edition 4 reads each reading's owner's none value (sections 0c and 2c). Code: code/prod_L1_v4.py, prod_L1_pool_v9.py, oracle_L1_v4.py, prove_L1_v4.py; registers/CARD_L1_V5.md, SETTINGS_L1_V4.tsv, EDGES_L1_V4.tsv, SETTINGS_PLAN_L1_V5.tsv. Edition 3 is never used for a real day.

## 0c. **[V4 CHANGE]** In short
- The fifths now give some names a none value per coin (E1 S09: 0.0001, but 0.00005 for the 9 coins on 4 h funding). L1 grades each reading against its own coin's none value, read from the FIFTHS edition in force; a new coin row is FIFTHS's, no L1 change. Proven (OWNER_NONE) with the same code sha16.

## 2c. **[V4 CHANGE]** The none value by owner
- Input row I02 names the FIFTHS functions classify_for(P, name, owner) and by_owner(P, name) beside classify; an edition of FIFTHS without them gives one none value per name (edition 3's behaviour).
- The owner of a reading: scope C the fire's coin; M MARKET; B BTC (the scope rows I29 to I31).
- The cut (rule 11b) sets apart the readings equal to their own owner's none value; the word (rule 14) gives 0 to a reading equal to its owner's; the none row S20 the value of owner '*' with the flag BY_OWNER; H04 and H12 of code/prod_L1_pool_v9.py take each reading's owner; H13 counts the axes by owner.
- Tests: T2, T1 95 cases PASS; 47 breaks (job 8803); the input proof with OWNER_NONE PASS.

V3 as written follows; its first line was: ARCH REDESIGN L1 V3: layer 1, the vocabulary, finished (LYD for the JUDGE, boards l1v3 and l1x, 7 Oct 2026). PAPER F258.


V3 = registers/ARCH_REDESIGN_L1_V2.md (eb142bc14142c9ba) carried forward, never rewritten (FOR LYD 08:38:44Z (1)), plus only what changed, each change marked **[V3 CHANGE]**: the input contract (section 2b), the fifths through the loader (FIF9, section 7b), the side (section 2), the register row (section 7), the scheduler edition (section 9), the tests (section 10) and the gaps and files (sections 12, 13). Code: code/prod_L1_v3.py (producer edition 3, input-proof), code/prod_L1_pool_v8.py (the scheduler), code/oracle_L1_v3.py, code/prove_L1_v3.py; registers/CARD_L1_V4.md, SETTINGS_L1_V3.tsv, EDGES_L1_V3.tsv, SETTINGS_PLAN_L1_V4.tsv.

V2 as written follows; its first line was: ARCH REDESIGN L1 V2: layer 1, the vocabulary, built start to finish (LYD for the JUDGE, board 6d, 6 Oct 2026). PAPER F258.


Edition 2 = edition 1 (registers/ARCH_REDESIGN_L1_V1.md 17c80fb8686455bd, the design the owner read at 10:40Z) made real: the producer passed its 3 steps, its own scheduler builds days in parallel, and the 16 built days 6 to 21 Jul are built and sealed. The owner (14:2xZ): "Layer 1 has to be finished start to finish and it needs to be fast and it needs to have its own scheduling like layer 0 so we can run days in parallel. It also needs the architecture, the settings for the test bed to be able to change anything and test things as well if necessary." One fact per line, its source in square brackets; "LYD's recommendation" or "estimate" is not a ruling. The rules are in the card (registers/CARD_L1_V2.md 1fa5e751ca34017a); the settings as data: registers/SETTINGS_PLAN_L1_V2.tsv.

## 0b. In short, what V3 changes (for the owner)
- **[V3 CHANGE]** No input is written in the code any more. Which fifths rule, which names have no none value, which names are never graded, which names are not axes, where the fires and the side come from: all are rows of the settings file or of the register of record (FIFTHS's own). A changed input is a new row or a new file, never new code. Proven: six planted input changes pass with the same code sha16 (section 2b).
- **[V3 CHANGE]** Layer 1 grades on the fifths you adopted today (FIF9): each sign its own fifths with the pooled fallback (side floor 100), the none list (0 is a size), the no list (read only). The minute clock, SLOW and the C5 check do not apply to fires (CARD_L1_V4 part H).
- **[V3 CHANGE]** The day-to-day check H08 now runs in its own phase: the race that skipped it on 8 and 16 Jul is gone.
- **[V3 CHANGE]** Tests: T1 93 cases PASS; 42 planted breaks all caught; the input proof PASS. The real days (20 and 21 Jul, window 6 to 19 Jul) are built in a test home after the r7 install, for the review with layer 2; the record home after the review.

## 0. In short, for the owner
- Layer 1 is built and tested, start to finish. [jobs 8401, 8392, 8393; section 10]
- Each day it gives, for every fire: every reading at the fire (READ); each reading's cut from the 10 days before (EDGE); the fire's fifth 1 to 5, or its word (WORD).
- Fast: 15.6 s a day on one core (12 to 23 s); the 16 days in 126 s on 2 workers. [work_LYD/l1build_8401.log]
- Its own scheduler, days in parallel, like layer 0: code/prod_L1_pool_v5.py. The days are independent, so more workers cut the wall in proportion (measured on 2 workers; more is an estimate).
- Every setting ready for the bed: the default and 10 one-setting changes stored each day; any mix of settings computed on demand (section 5, timings of job 8405).
- Checked: 11 health checks a day; a FAIL stops the day's seal. They stopped days in 3 runs, on faults of the checks and the driver, never of the producer. [section 6]
- Tests: T1 54 cases PASS; T2 PASS; 14 planted breaks all caught; T3 on the 16 real days: 0 differences in 49.5 million word cells; T5 the same bytes in 3 to 5 runs. [section 10]
- Your choices O1 to O7: applied as A, for your final ruling (section 11).
- Fifths: L1 reads LEVELS's grades by name, so FIF's new edition is a rebuild, not a redesign. Beside each cut, NZ5 = FIF's rule (0 apart, true fifths of the rest, the minus kept). Your call O8: should NZ5 be L1's default?
- Still open: the trade side. Until a layer 0 SIDE part is sealed, the side settings read empty, NO_SOURCE.

## 1. What L1 gives each day
- The question stays: for every fire of day D and every reading, which fifth (1 to 5) or which word, judged only by the days before D. [L1 ARCHITECTURE eaa0931c40ba720f s1 (2) to (4); the owner's ruling 1 A, 08:3xZ]
- A fire is every trigger the engine recorded (CUSUM, CUSUM_W30, CUSUM_W40), one fid each. [the owner's ruling 3 A; R8]

| part | one row per | name | as_of_us | rows 12 Jul | rows 20 Jul |
|---|---|---|---|---|---|
| L1_READ | fire x axis x moment | `<axis>`; beside `<axis>`\|MINUTE_off | the fire's t | 1,581,096 | 649,750 |
| L1_EDGE | axis x field x cut | `<axis>`\|`<field>`; beside `<axis>`\|`<field>`\|`<cut>`_off | D 00:00 | 152,472 | 317,387 |
| L1_WORD | fire x axis (the default) | `<axis>`; beside, in the twin, `<axis>`\|`<ws>`_off | the fire's t | 790,548 | 324,875 |
[work_LYD/l1build_8401.log, phase A and B rows]
- axis = `<scope>.<P>.<name>`: C the fire's own coin, M MARKET, B BTC. Fields: n, n_value, n_distinct, served, c20, c40, c60, c80, w1 to w8. [CARD_L1_V1 part 2]
- The day folder (the home of O1 A): ${DATA_DRIVE}/volat_lyr/L1/<D>, a pointer to the sealed version <D>_r<n>, exactly as volat_l0b/<D>. Inside: the record (L1_READ.tsv.gz, L1_EDGE.tsv.gz, L1_WORD.tsv.gz, the l0b row form), the twin (twin/READ, twin/EDGE, twin/WORD: numpy columns the bed reads), parts/<part>.manifest.tsv and .inputs.tsv, MANIFEST_<D>.tsv, HEALTH_<D>.tsv, SEAL_<D>.tsv. [code/prod_L1_pool_v5.py d0db70e2578345c4, phase C]
- The record holds READ, EDGE and the default WORD; the twin holds all of it and the 10 other word settings. [O3 A]

## 2. The inputs: the built days only
- The fires: Y3.tsv.gz of volat_l0b/<D> (the final folder), its rows with fid=; one fire per fid, the earliest as_of. [CARD_L1_V1 rule 2; T3 checks the fire list against Y3 on every day]
- The readings: by_coin/<COIN>.tsv.gz of each fired coin (scope C), by_coin/MARKET.tsv.gz (M), by_coin/BTC.tsv.gz (B): every producer's rows of that coin. [rule 3]
- Each file read is hashed while read and checked against layer 0B's SEAL_<D>.tsv (H06): L1 reads only sealed bytes. [code/prod_L1_v1.py gz_lines]
- Never an axis: FIFTHS, HEALTH, STREAM_HEALTH, SIDE, Y1, every TRUTH_ producer, every .positions_off name, LEVELS's scale names (q1, q2, q3, n, n_zero, n_empty). [rule 3; cases E34 to E39]
- So 6 to 19 Jul have 1,356 axes a day; 20 and 21 Jul (59 producers) 2,825. Edition 1's bench counted 4,128 on 20 Jul (the final of 10:25Z): LEVELS 1,826 there against 320 here (its scale names left out: 1,506), NAUTILUS 0 against 168 (new in 20260720_r4), WORDS 314 against 350 (edition 7), STREAM_HEALTH 1 against 0. [work_LYD/bench_8291/AXES.tsv; volat_lyr/L1/20260720_r4/twin/READ/READ.json]
- The side: SIDE S01 at the fire, by fid, from the day's SIDE part. No built day has one yet: the side settings read NO_SOURCE. When a SIDE part is sealed into the days, L1 reads it by name: a rebuild, no code change. [FOR LYD 14:05:13Z; registers/CARD_SIDE_V4.md S01]
- **[V3 CHANGE]** The side is input row I28 (SIDE S01 today, words LONG and SHORT); 20 Jul on, where a SIDE part is sealed in the day, the side settings fill; NO_SOURCE only where no SIDE part exists (LANE_PROMPT_LAY1 goal 3). A moved side name is a settings row (the proof).
- The window: the READ twins of the K built days before D, from the same run or from the home's finals. [rule 8; code/prod_L1_pool_v5.py read_src]
- Nothing else: no old record, no store key, no fire list reader.

## 2b. **[V3 CHANGE]** The input contract (the owner 08:34Z; FOR LYD 08:35:09Z)
- The code finds its settings file by --settings, else L1_SETTINGS, else the newest L1 row of registers/LAYER_EDITIONS_V1.tsv (sha16 checked). Its input rows I01 to I32 (columns input, producer, match, key, arg) hold every input specific; the code holds the rules (how a reading, a cut, a word is made), never which file, producer or name.
- The fifths rule (I01): the module the FIFTHS edition in force imports (handle FR), found by code/edition_loader_v1.py from FIFTHS's newest PRODUCER_EDITIONS row; the rule file's sha16 is checked against the row's sha16_checks when listed and stamped in every part. A new rule edition is a new FIFTHS row. [the JUDGE 08:55:07Z (2)]
- The none list, the no list and every none value (I02 to I05): the FIFTHS edition in force's (its Rules: the files it reads and its classification). One definition of the none value for FIFTHS and L1; a list grows by FIFTHS's file, and L1 follows with no change.
- The names that are not axes (I06 to I22): rows by match kind (PRODUCER, PRODUCER_PREFIX, NAME, NAME_PART, NAME_LAST_PART) and key: the left-out producers, the truth producers, the positions view, the LEVELS cut and scale rows. A new producer or a new name is an axis with no row; when the 10 definition changes land (FOR ALL 07:49Z), names vanish or become views and L1 follows them by name.
- The fire file and the kinds (I23 to I26), the side source and its words (I28), the side floor (I27), the scope files (I29 to I31).
- What still needs code (a totally different type of input): a new row form (the 8 columns of the l0b row), a new scope kind, a new kind of fire list (not a day file with fid= flags), a new grading rule.
- THE PROOF (board l1x): work_LYD/l1v3/l1x_inputs_v1.py, one planted day set built under six planted changes, each in a fresh process with only its inputs changed: a new rule edition through the loader (prod_FIFTHS_v99 and fifths_rule_v99 by a new FIFTHS row: stamped, the rows identical), a renamed LEVELS cut row (one NOT_AXIS row), a new none name, a new no name, a new producer with new names (no row), the side moved to SIDE2 S07 (the SIDE row). The sha16 of prod_L1_v3.py fcf62d144a2a42b0, prod_L1_pool_v8.py 5afc4eb29ec07f27 and edition_loader_v1.py 175ef84d1e97c41a are the same before and after: L1 INPUT PROOF PASS (log work_LYD/l1v3/l1x_proof_x2.log).

## 3. The time rule
- A reading of fire f at t: the rows with as_of_us and known_at_us both at or before t, plain or carrying f's own fid=; the latest as_of; on a tie the fire's own row. A row of another fire is never read. [rule 4; LAH's rule]
- The minute-end reading (beside): as_of at or before the last minute end m, known_at at or before t, fire rows left aside. [rule 5]
- No row qualifies: LATE when the fire's own row comes after t, else NO_ROW; no file: NO_FILE; the coin has no row of the producer: OFF_ROSTER. [rule 6]
- The cut serving D: only the K built days before D; D's own fires never in it; as_of and known_at D 00:00. [rule 8]
- The word: known at the later of its reading and D 00:00. [part 2]
- Correction to edition 1 section 8 (the JUDGE noted it, FOR LYD 12:08:28Z item 32): the WORDS fire rows known after their fire (4,140 on 20 Jul, 3,600 on 21 Jul) are not look-ahead: they are 36 hindsight names (the families BESTPLAN, EXIT, PATH-BTC, SEQUENCE, SHAPE, with their .nums, rule rows and variants) x every fire, known at the fire plus 240 minutes. L1 reads them as LATE, never as values. [hb/LYD.txt 11:31:46Z; job 8319]

## 4. The stamps: every value traces back to the built day and the raw data
| level | READ | EDGE | WORD |
|---|---|---|---|
| row as_of_us | the fire's t | D 00:00 | the fire's t |
| row known_at_us | the source row's; t when L1 names the reason | D 00:00 | the later of the reading's and D 00:00 |
| row stale | the source row's | 0 | the reading's |
| row empty_reason | the source row's, or NO_FILE, OFF_ROSTER, NO_ROW, LATE | EDITION_ABSENT, FEW_FIRES, NO_VALUE, WORD_AXIS, MIXED, NO_SOURCE | EDITION_ABSENT, NO_SOURCE, the reading's, FEW_FIRES, NOT_SERVED, NOT_IN_WINDOW |
| row flags | src=`<P>`:`<name>`:`<file>`:`<as_of_us>`, the source row's flags, fid= last | win=`<first>`:`<last>`:`<days>`, THIN | fid= |
| part | parts/<part>.manifest.tsv: edition and sha16, settings and sha16, rows, fires, axes, file and text sha16, seconds, t5 hash, verdict, UTC | same | same |
| part | parts/<part>.inputs.tsv: layer 0B final and its SEAL sha16; every by_coin file and Y3 with sha16 (READ); every window day's L1 version and its READ.json sha16 (EDGE, WORD); the driver and sha16 | same | same |
| day | MANIFEST_<D>.tsv, HEALTH_<D>.tsv, SEAL_<D>.tsv (every file, size, sha16; the producer and driver sha16; sealed UTC; read-only) | | |
- A number's trail: WORD row (axis, fid) -> EDGE rows of the axis (win= names the days; inputs.tsv their versions) and the READ row (src= names the layer 0B row) -> volat_l0b/<D>/by_coin/<file> (its sha16 in inputs.tsv and in layer 0B's SEAL) -> the raw recording through layer 0B's own stamps. [registers/UI_DATA_INTERFACE_V2.md sections 2 and 4]
- The twin carries the same stamps as columns (as_of, known_at, stale, reason, source as_of); H10 proves the twin equals the record, row by row, every day.

## 5. The settings for the test bed: change anything, read in milliseconds
The data file: registers/SETTINGS_PLAN_L1_V2.tsv. Default first; every one-setting change is computed and stored each day; any mix of two or more is computed on demand by the producer's own functions (word_any, cut_any), never stored.

| id | setting | values (default first) | stored each day | what it answers |
|---|---|---|---|---|
| L1.S01 | K, built days in the cut | 10; 7, 14, 30, 60, 90, 200 | all 7 | how much memory makes a fifth |
| L1.S02 | POP, fires the cut is made from | ALL; CUSUM, CUSUM_W30, CUSUM_W40 apart; KIND (each fire against its own kind) | all | do base and window fires read alike |
| L1.S03 | SIDE, fires by trade side | BOTH; LONG, SHORT apart; OWN (each fire against its own side) | all, NO_SOURCE until SIDE is sealed | do longs and shorts have one shape |
| L1.S04 | AT, the reading moment | FIRE (its microsecond); MINUTE (the last minute end, fire rows aside) | both | does the fire-second fill move the fifth |
| L1.S05 | AXES | MAIN (no _off); VARIANTS (_off names) | every axis | the readings the owner may switch on |
| L1.S06 | SCOPE | C (own coin), M (market); B (BTC's own rows) | every axis | the coin, the market, BTC |
| L1.S07 | SERVE_SHARE | 0.6 | n and n_value stored: any floor read without a rebuild | is an axis served |
| L1.S08 | SERVE_DISTINCT | 3 | n_distinct stored | is an axis served |
| L1.S09 | WORDS_MAX | 8 | the words stored | is a word axis served |
| L1.S10 | BUCKETS | Q5 (the law: fifths of every value); NZ5 (FIF's rule: 0 apart, fifths of the non-zero magnitudes, the minus kept) | both | which fifth; does 0 apart change it |

- Stored each day: 14 cuts an axis (the default, 6 more windows, 3 kinds, 2 sides, the minute end, NZ5) and 11 word settings (the default, 6 windows, KIND, OWN, MINUTE, NZ5). [code/prod_L1_v1.py CUTS, WORDSETS]
- Measured on the built days (job 8405, work_LYD/bedbench_8405.tsv):

| the bed asks | 12 Jul (583 fires, 1,356 axes) | 20 Jul (115 fires, 2,825 axes) |
|---|---|---|
| day D, a stored setting S, one axis, every fire (the twin) | 1 to 2 ms | 1 to 2 ms |
| one fire, every axis | 1.3 ms | 1.3 ms |
| the same axis from the record (gunzip and scan) | 52 ms | 21 ms |
| a mix never stored, every fire x axis: K30 + KIND + MINUTE + NZ5 | 0.06 s | 0.27 s |
| K14 + OWN; K60 + CUSUM_W30 | 0.02 s; 0.03 s | 0.11 s; 0.11 s |
- So the bed goes to any day, changes any setting and reads the answer in milliseconds; a mix of settings costs a fraction of a second, all from the stored readings (no layer 0 read). word_any gives the same codes as every stored setting it can replace (checked on 6 planted cases, exact). [hb/LYD.txt 15:0xZ]
- The asymmetries are L4's settings; L1 gives their raw material: LONG and SHORT cuts, each kind apart, at the fire and at the minute end.

## 6. The health checks, every day, before the seal (code/prod_L1_pool_v5.py)
| id | check | PASS when | 16 days |
|---|---|---|---|
| L1.H01 | COMPLETE | no cell unset; value and reason never both or neither; every word setting filled; EDGE and WORD row counts exact | PASS |
| L1.H02 | NO LOOK-AHEAD | no reading known after its fire; no source row after the fire (after the minute end for MINUTE); every window day before D | PASS |
| L1.H03 | STAMPS | each record row: 8 fields, whole numbers, stale 0 or 1, value empty if and only if a reason, known_at at or before as_of, sorted with no key twice, fid of D's fires | PASS |
| L1.H04 | THE LAW RE-CUT | the default cut recomputed apart (numpy, the card's formula in doubles): equal at every axis; np.percentile and an exact rational index counted beside | PASS |
| L1.H05 | IDENTITIES | n grows with K and the windows nest; CUSUM + W30 + W40 = ALL; LONG + SHORT at most ALL; n_value at most n; n_distinct at most n_value | PASS |
| L1.H06 | COPIES | every by_coin file read has the sha16 of layer 0B's SEAL | PASS |
| L1.H07 | STREAMS | NOTE: the stale readings copied from layer 0B (its day check E2 holds the stream rule) | NOTE |
| L1.H08 | DAY TO DAY | NOTE until you rule a norm (O5 A): served flips and cuts moved over 10 times against the day before | NOTE |
| L1.H09 | INPUT SEALS | layer 0B day final and sealed; every window day found, its version and sha16 recorded | PASS |
| L1.H10 | TWIN EQUALS RECORD | every record row equals its twin cell | PASS |
| L1.H11 | SEAL | SEAL lists every file with size and sha16, each re-hashed equal; read-only; only then the version gets its name and the pointer moves | PASS |
- They stopped days three times, each time on a fault of a check, never of the producer: H04 compared with np.percentile, whose float index (0.2 x 2,205 = 441.00000000000006) moved two cuts by 3e-6; then with an exact rational index, which a double cannot match at cuts near 1e9 (1673954981.8 against 1673954981.799999); and 21 Jul ran out of open files. Each fix is a new driver edition (v2 to v5); the producer never changed. [jobs 8381, 8391, 8399; hb/LYD.txt]
- H08 on the 16 days: 0 to 94 served flips a day on 7 to 20 Jul, 277 on 21 Jul (the 20 producers new on 20 Jul), and 6 to 79 axes with a cut moved over 10 times. A NOTE, for your norm. Not computed on 8 and 16 Jul: a race in phase C (the day before had just taken its sealed name); the next driver edition looks under both names. [HEALTH_<D>.tsv of the r4 days]
- H04 beside counts: np.percentile differs from the card's formula on 0 to 7 cuts a day, an exact rational index on 0 to 6 (cuts near 1e9, where a double holds about 16 digits); the producer equals the card on every cut of every day (T3).

## 7. How a new edition lands, and what the fifths change does
- A change of the rules: new files only: code/prod_L1_v<n+1>.py, registers/CARD_L1_V<n+1>.md, SETTINGS_L1_V<n+1>.tsv, EDGES_L1_V<n+1>.tsv, oracle and prover editions; then steps 1 to 3 (T1, T2, breaks, T3 on the days, T5). Never written over. [registers/STEP1_LEAN_SKILL_V3.md, STEP2_BUILD_SKILL_V3.md, STEP3_TEST_SKILL_V4.md]
- A change of the scheduler or its checks: a new driver edition (code/prod_L1_pool_v<n+1>.py); the producer and its days stay as they are (v2 to v5 today changed only checks and file handling).
- The days: built again as new versions <D>_r<n+1>; the pointer volat_lyr/L1/<D> moves only after the seal; old versions stay (16 unsealed .tmp folders of today's stopped runs are in volat_lyr/L1/_quarantine). [code/prod_L1_pool_v5.py phase C]
- A layer 0B day rebuilt (a new final of D): L1 of D and of the up to 200 later days whose window holds D are rebuilt; each L1 day records the layer 0B final and SEAL sha16 it read (parts/L1_READ.inputs.tsv), so a stale L1 day is found by comparing them (H09). [section 4]
- The register row: one row per part in a layers' editions register in the form of registers/L0B_EDITIONS_V22.tsv (edition, sha16, settings, driver, MEM_MB, status, t5): proposed, not written (no file of mine may name it yet; for the JUDGE). [DAY_BUILD_HOWTO_V4 section 1]
- THE FIFTHS CHANGE (lane FIF, one combined FIFTHS edition: true fifths, 20 percent each, 0 as 'none' apart, a rule per type; LEVELS shares the rule): L1 reads LEVELS's grades by name from the day files (the axes C.LEVELS.<P>.<S> and their variants; today -4 to 4), never FIFTHS itself. When the new edition lands in the days, L1 rebuilds those days: a rebuild, not a redesign. [FOR FIF 13:07:39Z; rule 3; case E38]
- The L1 settings that depend on fifths: (1) every LEVELS grade axis (its values change, so its cuts and words change); (2) L1.S10 BUCKETS: Q5 is L1's own law (the owner's ruling 1 A: fifths of every value, 0 included); NZ5 beside is FIF's core rule (0 apart, fifths of the non-zero magnitudes, the minus kept). If you rule FIF's rule for L1 too, NZ5 becomes the default: a settings change, no code change (O8). FIF's 'rule per type' is not in L1: one rule for every axis. Nothing else in L1 depends on fifths (K, POP, SIDE, AT do not).
- THE SIDE: when a layer 0 per-fire SIDE part (kind, trigger dir, our side) is sealed into the days, L1 reads SIDE S01 by fid; the side settings fill on the rebuild. Never the fire list reader. [FOR LYD 14:05:13Z]

## 8. Size and time per day (measured, job 8401, 2 workers, code/prod_L1_pool_v5.py d0db70e2578345c4)
| day | layer 0B final | fires | axes | READ rows | A read s | B cut, word, checks s | C seal s | a day s | folder MB | worker peak MB |
|---|---|---|---|---|---|---|---|---|---|---|
| 06 Jul | 20260706_r3 | 104 | 1,356 | 282,048 | 12.8 | 1.0 | 0.04 | 13.9 | 23 | 1061 |
| 07 Jul | 20260707_r3 | 89 | 1,356 | 241,368 | 12.4 | 1.1 | 0.05 | 13.6 | 20 | 936 |
| 08 Jul | 20260708_r3 | 98 | 1,356 | 265,776 | 13.1 | 1.3 | 0.04 | 14.4 | 22 | 1071 |
| 09 Jul | 20260709_r3 | 95 | 1,356 | 257,640 | 11.9 | 1.3 | 0.06 | 13.3 | 21 | 936 |
| 10 Jul | 20260710_r3 | 102 | 1,356 | 276,624 | 10.2 | 1.4 | 0.06 | 11.6 | 23 | 1086 |
| 11 Jul | 20260711_r3 | 195 | 1,356 | 528,840 | 11.3 | 2.2 | 0.08 | 13.6 | 42 | 999 |
| 12 Jul | 20260712_r4 | 583 | 1,356 | 1,581,096 | 14.6 | 5.5 | 0.16 | 20.2 | 128 | 1372 |
| 13 Jul | 20260713_r4 | 466 | 1,356 | 1,263,792 | 14.4 | 4.7 | 0.14 | 19.2 | 101 | 1251 |
| 14 Jul | 20260714_r4 | 306 | 1,356 | 829,872 | 12.2 | 3.7 | 0.10 | 16.0 | 72 | 1375 |
| 15 Jul | 20260715_r4 | 168 | 1,356 | 455,616 | 11.4 | 2.7 | 0.06 | 14.2 | 37 | 1251 |
| 16 Jul | 20260716_r4 | 178 | 1,356 | 482,736 | 10.2 | 3.0 | 0.06 | 13.2 | 39 | 1251 |
| 17 Jul | 20260717_r4 | 190 | 1,356 | 515,280 | 11.4 | 3.1 | 0.06 | 14.6 | 41 | 1447 |
| 18 Jul | 20260718_r4 | 141 | 1,356 | 382,392 | 10.6 | 2.8 | 0.06 | 13.4 | 31 | 1286 |
| 19 Jul | 20260719_r4 | 158 | 1,356 | 428,496 | 9.6 | 2.9 | 0.06 | 12.6 | 34 | 1509 |
| 20 Jul | 20260720_r4 | 115 | 2,825 | 649,750 | 18.2 | 4.4 | 0.08 | 22.7 | 53 | 1411 |
| 21 Jul | 20260721_r6 | 100 | 2,825 | 565,000 | 18.5 | 4.7 | 0.08 | 23.3 | 47 | 1614 |
- The 16 days: 249.7 s of day work, mean 15.6 s a day (11.6 to 23.3), in 126.4 s wall on 2 workers (1.93 cores), main process 38 MB; 734 MB of day folders in all (sealed bytes, phase C). [work_LYD/l1build_8401.log; JOB8401.log]
- Where the time goes: reading the layer 0B by_coin files (A, 9 to 18 s: 15.0 to 26.4 million rows a day, gzip text [work_LYD/bench_8291/RESULTS.tsv M4]); the cut and the words (B, 1 to 5.5 s, of which the health checks are about half); the seal (C, under 0.2 s).
- Memory: a worker peaks at 0.9 to 1.6 GB (the day's readings, its window, the record checks). [l1build_8401.log peak_mb]
- Estimates, said so: the history 6 Jul to 19 Sep (76 days) about 76 x 16 s = 20 minutes of day work: 10 minutes on 2 workers, under 4 minutes on 6; the cut grows with the window (K 200: up to 75 days before D), about 1.5 s a day at 14 days now; a day of the live edge about 20 s on one worker.

## 7b. **[V3 CHANGE]** The fifths in force (FIF9), through the loader
- Applied (CARD_L1_V4 part H and rules 11a, 11d, 19): each sign its own fifths on every FR cut (side rows c1- to c4+, POOLED_FALLBACK under the side floor 100 or with one size); the none list (no none value, 0 a size) and the none row <axis>|none; the no list (READ only, FIFTHS_NO).
- Not applied, with the reason: the own clock (L1's base is the readings at fires, not a time grid), lag1 and SLOW (no consecutive minutes), FIFTHS's floors (L1 counts fires: rule 10), C5 (FIFTHS's daily check).
- Until the r7 install adds FIFTHS edition 9's row to PRODUCER_EDITIONS, edition 3 stops on the real register (the row in force names fifths_rule_v1, without cuts_signed): its tests run on a test PRODUCER_EDITIONS with the edition 9 row (the JUDGE 08:55:07Z (3)).
- **[V3 CHANGE]** The register row (section 7): registers/LAYER_EDITIONS_V1.tsv, L1's row naming prod_L1_v3.py, prod_L1_pool_v8.py, SETTINGS_L1_V3.tsv and their sha16: written with the daily job, after the review (FOR LYD ).

## 9. Its own scheduling, like layer 0 (code/prod_L1_pool_v5.py d0db70e2578345c4)
- One command builds any list of days, days in parallel on N workers (a pool, the __main__ guard, spawn-safe):
  python3 code/prod_L1_pool_v5.py --days 20260706-20260721 --home ${DATA_DRIVE}/volat_lyr/L1 --workers 2 --final 20260706-20260719 --log <new file>
- Phase A, days independent: each worker reads one day (its READ twin and record). Phase B: each day's cut and words from its window's READ (this run's or the home's finals), the records, the health checks. Phase C: H08, the manifests, the seal, read-only, the version name, the pointer. A day that fails a check is never sealed; the other days go on. [code/prod_L1_pool_v5.py docstring]
- The job form: one runner job for many days ('# CORES <workers>', '# MEM_MB' = the measured worker peak x workers plus 10 percent: 3,600 for 2 workers); it reads layer 0B finals only, never the Expansion. [WAY_OF_WORKING_V1.md 0c36bbedb7a5b679 rules 1 and 2; job 8401]
- Scaling: the days are independent in phase A and B, so the wall falls with the workers until the drive or the cores run out: 2 workers 126 s for 16 days (measured); 6 workers about 45 s (estimate). FOR JUDGE: may L1's history runs use 6 workers (CORES 6, MEM_MB about 10,500, under the 4,096 MB heavy-slot line per worker but over it in all)?
- Beside layer 0B's pools: a layer 0B pool of 14 days took 6.1 cores and up to 35,969 MB (job 7022); L1 on 2 workers takes 2 cores and 3.6 GB, so both fit the Mac's 15 cores and 64 GB together. [DAY_BUILD_HOWTO_V4 section 6]
- Daily, at the live edge: one job after layer 0B seals day D ('FINAL <D> OK' in its log): --days D --final D; the window comes from the home's finals; about 20 s. The order: layer 0B final of D, then L1 of D, then layer 2.
- The bed and any reader of a long window open 4 columns a day (load_window) and raise the open-files limit: the producer's load_read opens 16 files a day, and 15 window days ran past the Mac's default of 256 (jobs 8381, 8393, 8405). [code/prod_L1_pool_v5.py load_window, more_files]

- **[V3 CHANGE]** code/prod_L1_pool_v8.py: the settings in force passed to every worker and each part's inputs stamped; phases A, B, H (H08, read-only, after every phase B and before any rename) and C. H01 counts the side and none rows, H04 recuts the side cuts apart and checks FIFTHS_NO, H12 grades by grade_signed on a signed axis, H13 (a NOTE) states the inputs.

## 10. The tests (steps 1 to 3 of the workflow)
| test | what | result | source |
|---|---|---|---|
| T2 | the independent reading (oracle_L1_v1.py from the card only) against the 54 hand answers; the checker's self-test | SELFTEST: ALL EXPECTATIONS HOLD; EDGES L1: 54 cases, 11 settings: PASS | code/edges_check_v14.py --card registers/CARD_L1_V1.md, 15:0xZ |
| T1 | every case planted as built-day folders and run through day() | T1 L1: 54 cases, 116 targets: PASS (1.6 s) | code/prove_L1_v1.py, root plants_L1_r1 |
| breaks | 14 rules broken one at a time (both places where a rule lives in two) | 14 of 14 caught (1 to 19 cases fail each) | prove_L1_v1.py --breaks |
| T3 | the 16 real days: every reading, cut and word recomputed apart (dense rule, numpy, sets, searchsorted; never the producer) | 0 differences on the 16 days: 3,088 fires, 9,006,326 readings, 279,336 cut fields, 49,534,793 word cells (jobs 8392 and 8409) | work_LYD/t3_L1_v2.py e286b89da40aa516, t3_L1_v3.py b71801a95afa198e |
| T4 | every row stamped: H01, H02, H03, H10 on every built day | PASS on the 16 days | HEALTH_<D>.tsv |
| T5 | the same days twice give the same bytes | the 48 parts (16 days x 3) built in 3 to 5 separate runs have one text sha16 each | jobs 8380, 8381, 8391, 8399, 8401 logs |
| T6 | the scale and the limits | section 8 | job 8401 |

- **[V3 CHANGE]** Edition 3: T2 (oracle_L1_v3, 93 cases), T1 93 cases 259 targets PASS (job 8789, 1.4 s), 42 breaks ALL CAUGHT (job 8789: 23 of edition 2, 5 on the input rows, 6 on rule 11d, 3 on rule 11a, 5 on rule 19; 68 s, peak 677 MB), the input proof PASS, the pool smoke on 11 planted days PASS. T3, T5 and T6 on 20 and 21 Jul (window 6 to 19 Jul) in a test home: after the r7 install, measured there and written into the review page.

## 11. Your choices (applied as A, the working design, FOR LYD 14:05:13Z; each one easy to change)
- O1 Home: A applied: ${DATA_DRIVE}/volat_lyr/<UNIT>/<D>, one final per day like volat_l0b. B: inside volat_l0b/<D> (every layer change would make a new layer 0B version).
- O2 Scheduler: A applied as L1's own pool driver in the day builder's form (same seal and final rule), code/prod_L1_pool_v5.py; the day builder can take the layers later (its edition is BLD's). B: the one command tools/day.py.
- O3 What is stored: A applied: the default and every one-setting change; any mix on demand (0.02 to 0.27 s measured). B: every mix stored (7 windows x 5 populations x 4 sides x 2 moments x 2 buckets = 560 word settings, 51 times the word columns).
- O4 Axes on by default: A applied: MAIN names, scopes C and M; variants and B beside (all computed, the bed filters). B: everything on.
- O5 Day-to-day norms: A applied: H08 is a NOTE until you rule a norm. B: layer 0B's 10 times rule as a FAULT now.
- O6 Twin form: A applied: numpy .npy columns (no new library; 1 to 2 ms a read). B: Parquet.
- O7 The word law's floor: A applied: the law as written (1 to 8 words, no share floor), the share shown (n_value beside n). B: the 60 percent floor for word axes too.
- O8 (new) Default buckets: A (LYD): keep Q5, your ruling 1 A, with NZ5 (FIF's rule) beside until you rule FIF's card; then make NZ5 the default if you want one fifths rule everywhere. B: NZ5 the default now.
- O9 (new) The 6th decimal of large cuts: a double holds about 16 digits, so a cut near 1e9 (counts of dollars, volumes) carries a noisy 6th decimal (1673954981.799999). A (LYD): keep the law (doubles, 6 decimals): the fifths never change by it. B: exact decimal arithmetic (slower, more code).
- O10 (new) Workers for history runs: A (LYD): 6 workers (about 3 times faster) when no layer 0B pool runs; 2 beside one. B: 2 always.

## 12. Gaps
- 20 and 21 Jul are built as versions r4 only, with no final pointer: their layer 0B clean rebuild comes first (the JUDGE files it), then L1 of those days and of the days after them.
- The side settings read NO_SOURCE on every day: no built day has a SIDE part yet.
- The 20 producers that start on 20 Jul are not yet built on 6 to 19 Jul (ruling 4 B): their axes are refused (under 60 percent of the window) until then; L1 rebuilds those days after.
- H08 was not computed on 8 and 16 Jul (a race in phase C); the next driver edition fixes it. A NOTE only.
- Job 8405 measured the bed on 12 and 20 Jul fully and 21 Jul partly (its mixes stopped on the open-files limit, the bench's own loader).
- No layers' editions register row is written (no file of mine may be one); proposed in section 7.
- By my mistake one 'rm -rf' was typed in the workspace on my own dev plant folder: the mount refused it (no delete permission), the folder was then moved to work_LYD/_q_plants_dev1 (mv -n). Nothing was deleted.
- Days after 21 Jul: not built (their layer 0B days are being built, board 2e).

- **[V3 CHANGE]** Open: the r7 install (FIFTHS edition 9 into PRODUCER_EDITIONS) before any real day of edition 3; the 20 and 21 Jul test days and their T3; LAYER_EDITIONS_V1 and the daily job after the review; the choices page L1_CHOICES_V1 (O1 to O10).
- **[V3 CHANGE]** H08 race: fixed in prod_L1_pool_v8.py (phase H).

## 13. Files (new; sha16)
- registers/CARD_L1_V1.md bb220a9e8c1b44d9 and CARD_L1_V2.md 1fa5e751ca34017a (the results, rule 11 in doubles), SETTINGS_L1_V1.tsv 9f86a6f05a4c51b9, EDGES_L1_V1.tsv 8d0807f2965e4838.
- code/prod_L1_v1.py 756dce782a315f6b (the producer), oracle_L1_v1.py b7a1d06cde0101ee, prove_L1_v1.py a4a731df38920b96.
- code/prod_L1_pool_v1.py 07ce1ce3cbec9867, v2 d8dbf748a99af779, v3 bb429090e1fcbbf5, v4 46ebbd010639643b, v5 d0db70e2578345c4 (the scheduler; v5 in force).
- registers/ARCH_REDESIGN_L1_V2.md (this file), registers/SETTINGS_PLAN_L1_V2.tsv.
- work_LYD: t3_L1_v1.py 74cea0aa7f4d89b4 (never run on a real day), t3_L1_v2.py e286b89da40aa516, t3_L1_v3.py b71801a95afa198e, bed_bench_v1.py 8d45387093528a48; logs l1build_8381, 8391, 8399, 8401, l1smoke_8380, t3_8392, t3_8393, t3_8409, bedbench_8405.
- The days: ${DATA_DRIVE}/volat_lyr/L1/<D> for 6 to 19 Jul (pointers to r4), 20260720_r4, 20260721_r4; each SEAL_<D>.tsv sha16 in work_LYD/l1build_8401.log (phase C rows).
- **[V3 CHANGE]** Edition 3 (new, nothing written over): code/prod_L1_v3.py fcf62d144a2a42b0, code/prod_L1_pool_v8.py 5afc4eb29ec07f27, code/oracle_L1_v3.py 6dda6f728e3312f3, code/prove_L1_v3.py 2e16a460d9405e86; registers/CARD_L1_V4.md, SETTINGS_L1_V3.tsv f0029423e478c935, EDGES_L1_V3.tsv f2a786ad90b9fe04, SETTINGS_PLAN_L1_V4.tsv, ARCH_REDESIGN_L1_V3.md (this file); work_LYD/l1v3: l1x_inputs_v1.py (the input proof), the test bed tb/ (the FIF9 FIFTHS row PRODUCER_EDITIONS_TEST_V1.tsv), mk/ (the builders of these files from edition 2).
