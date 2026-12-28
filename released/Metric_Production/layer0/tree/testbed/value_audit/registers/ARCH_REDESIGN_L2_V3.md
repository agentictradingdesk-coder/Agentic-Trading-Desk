# ARCH REDESIGN L2 V3 (LAYERS, 8 Oct 2026) = ARCH_REDESIGN_L2_V2.md 5d4cf29e55672d34 + edition 3

Edition 3 (8 Oct 2026, LAYERS; CHOICE L2-1 A, the JUDGE 08:28:57Z under the owner's standing rule "each layer should give to the test bed everything available with all settings, all dials"): = edition 2 (code/prod_L2_v2.py b4fb2e344e8603ab, prod_L2_pool_v2.py 6d7a5f4f4dacb658) + THE EPISODE LIVES BESIDE: every LIFE input row of the settings (SETTINGS_L2_V3.tsv J18 L60 = 60 min, J19 L240 = 240 min) is a setting key beside the default, with the default word setting and every fire, its episodes chained with that life (rule 8 with that life); its n_day, e_day, pool and NA per cell x side in the twin (DAY.npz, TOT.npz) like the 14 beside; DAY.json keeps each life's episodes of the day (n_ep_life), TOT.json their era sums (E_life) and floors (epf_life), so the bed applies any life's episode floor as a filter. The record (the default, life 120) is unchanged, byte for byte below the banner.
Tests (job 9798, 6 to 21 Jul built from LRUN's layer 1 home): (a) the default records of 20 and 21 Jul equal LRUN's edition 2 days row for row (5 parts, 1,497,565 cell rows); (b) the identities over 16 days, 0 faults: n of a life = n of the default, e under 60 >= e under 120 >= e under 240 on every cell; (c) e_day of every cell of side ALL recomputed apart (test_L2_lives_v1.py, its own chaining and sets), 0 of 53,400 and 61,175 differ; (d) +5 to 6 MB a day on DAY.npz, +9 MB on TOT.npz; 2.5 to 6 s a day.
Not in edition 3 (CHOICE L2-1 B, measured on 21 Jul, measure_pairs_v1.py): the pairs under every setting key: about 15.5 million pairs a setting, 4,738 MB and 53 s a day: the owner's.

Edition 2, carried forward:

# ARCH REDESIGN L2 V2: layer 2, the universe of cells, finished: input-proof, on L1 edition 3 (LYD for the JUDGE, board l2v, 7 Oct 2026). PAPER F258.

V2 = registers/ARCH_REDESIGN_L2_V1.md carried forward, never rewritten (FOR LYD 08:38:44Z (2)), plus only what changed, each change marked **[V2 CHANGE]**: the producer was written and tested (edition 1 on 6 Oct, in the test home; edition 2 today), the input contract (section 2b), L1 edition 3 (section 2), the scheduler edition (section 9), the tests (section 10), the gaps and files (sections 12, 13). Code: code/prod_L2_v2.py, prod_L2_pool_v2.py, oracle_L2_v2.py, prove_L2_v2.py; registers/CARD_L2_V2.md, SETTINGS_L2_V2.tsv, EDGES_L2_V2.tsv, SETTINGS_PLAN_L2_V3.tsv.

V1 as written follows; its first line was: ARCH REDESIGN L2 V1: layer 2, the universe of cells, on the built L1 days (LYD for the JUDGE, board 6d, 6 Oct 2026). PAPER F258.


The L2 draft in the form of layer 1 (registers/ARCH_REDESIGN_L1_V2.md eb142bc14142c9ba): the architecture, the settings for the test bed, the card draft and its test plan, its own scheduling with days in parallel, and what it needs from L1 and layer 0. The owner (14:2xZ): "so here we need to finish layer 1 and draft layer 2". The JUDGE's work order (16:07Z): no L2 build into a final root before the JUDGE's go. One fact per line, its source in square brackets; "LYD's recommendation" or "estimate" is not a ruling. The rules: the card draft work_LYD/draft/CARD_L2_V1.md.draft4 0a0d9f049f76f367 (installed as registers/CARD_L2_V1.md only at the go); the settings as data: registers/SETTINGS_PLAN_L2_V1.tsv. Measured, never estimated where an input exists: the read-only bench work_LYD/bench_v2.py 278d0c8767858b5c (= bench_v1.py f4174d6278e95614 + M6, the JUDGE's YES at 12:08:28Z), job 8434, on the 16 built L1 days (work_LYD/l2bench_8434/M6.tsv, M6_STATUS.tsv). Nothing was changed in any unit, producer, card or day.

## 0b. In short, what V2 changes (for the owner)
- **[V2 CHANGE]** Layer 2 is written and tested: edition 1 passed T1 to T5 on 16 days in a test home on 6 Oct (job 8582: 0 differences against a recompute apart); edition 2 today.
- **[V2 CHANGE]** No input is written in the code: which L1 word settings, which default, which kinds and sides by L1's codes, which L1 reasons leave the pool, which names L1 never grades, which axes are main for the pairs (by the register of the names): all are settings rows or the register. A changed input is a new row or file, never new code. Proven with the same code sha16 (section 2b).
- **[V2 CHANGE]** On L1 edition 3: a name on the fifths no list is read by L1 but never graded, so L2 never counts it.
- **[V2 CHANGE]** One definition changes with the register: a name the register marks a variant (for example A1 S12.coverage, a variant of S12) is no longer a main axis of the pairs; edition 1 looked only for _off in the name.
- **[V2 CHANGE]** The real days (20 and 21 Jul) are built in a test home with L1 edition 3, for the review with layer 1; the record home after the review.

## 0. In short, for the owner
- L2 answers: for every fire, which cells it is in (a reading's fifth x a side); for every cell, how many fires, days and episodes it holds up to day D, and may it be searched (the law: 12 fires, 3 days, the episode floor, the 0.85 contrast cap). [daybuilds/l2_universe/ARCHITECTURE.md 18748af6d5bf3829 s1]
- Fast: the counting of a day takes 0.2 to 2.4 s on one core (L1 takes 15.6 s); the 16 days in 10 s on 2 workers. The record and the health checks come on top: about 5 s a day (estimate, from L1's). [job 8434]
- Its own scheduling, like L1's: a pool of days in parallel. Each day's counts are independent; the totals of day D add the counts of the days before it, read from their folders.
- Every setting ready for the bed: the 11 L1 word settings x 4 populations (all fires, CUSUM, W30, W40) counted every day; any window of days, floor, life or mix is a read: one cell over 16 days in 5 ms, one pair in 0.1 ms. [job 8434, M6r]
- Found 1: the law's pair floors pass 98 percent of all pairs (8,691,113 of 8,869,211 on 21 Jul). Writing them is 8.7 million rows a day. So: the pairs counted each day, any pair read on demand (your call O2). [M6.tsv, 21 Jul]
- Found 2: the law's 120-minute episode makes nearly one episode a day: 36 in the 16 days (1 to 4 a day; the 583 fires of 12 Jul are one). So the episode floor stays at its minimum 6. At 60 minutes: 98; at 30: 233 (your call O7). [read-only check of READ.json t, 16:58Z]
- The fifths you ruled (0 none, true fifths of the sizes, the minus kept) need no redesign: L2 reads L1's words by setting; when L1's default switches (FIF's edition 8), L2 is rebuilt. How to cut the minus side into cells is your call O6.
- Needs from L1: the finals of 20 and 21 Jul (after their clean rebuild), the history days, the rebuild on the ruled fifths. From layer 0: only the SIDE part (through L1), for the LONG and SHORT cells. Nothing else.
- Not built: no L2 producer is written and no L2 day is built before the JUDGE's go.

## 1. What L2 gives each day
- The question stays the law's: for every fire of record, which cells; for every cell, how many fires, days, episodes as of D, and may it be searched. L2 counts; it finds no edge. [L2 ARCHITECTURE s1]
- A fire is every trigger the engine recorded (CUSUM, CUSUM_W30, CUSUM_W40), exactly L1's fires. [the owner's ruling 3 A]

| part | one row per | name | as_of_us | rows a day (layout x the measured axes) |
|---|---|---|---|---|
| L2_FIRE | fire x name | ep, kind, side | the fire's t | 3 x 89 to 583 fires: 267 to 1,749 |
| L2_CELL | cell x side x field; axis x side x field | `<axis>`\|`<set>`\|`<side>`\|`<field>`; `<axis>`\|`<side>`\|`<field>` | D+1 00:00 | 1,335 numeric axes x (11 x 3 x 8 + 3 x 4) = 368,460 (7 to 19 Jul); 2,804 axes: 773,904 (20 Jul) |
| L2_STATUS | status change | `<axis>`\|`<set>`\|`<side>` | D+1 00:00 | 36 to 10,402 a day (default, every axis, side ALL) |
| L2_PAIR | side x field | `<side>`\|`<field>` | D+1 00:00 | 15 |
| L2_ERA | field | days, fires, episodes, episode_floor | D+1 00:00 | 4 |
- Fields of a cell: n_day, e_day, n, n_days, n_episodes, share_of_pool, status, clears_day8; of an axis: pool_day, na_day, pool_served, n_na. [CARD draft part 2]
- Sets: under the law's words Q1 to Q5 and the six one-sided sets (11); under the ruled fifths words 17 (the signed words and the six sets on the size, O6 A applied). [CARD draft rule 6]
- The day folder (the home of O1 A): ${DATA_DRIVE}/volat_lyr/L2/<D>, a pointer to the sealed version <D>_r<n>, as L1 and volat_l0b. Inside: the record (L2_FIRE, L2_CELL, L2_STATUS, L2_PAIR, L2_ERA .tsv.gz), the twin (twin/FIRE: ep, kind, side in L1's fire order; twin/DAY/<ws>|<pop>|<side>: n_day, e_day, pool_day, na_day; twin/TOT/<ws>|<pop>|<side>: n, n_days, n_episodes, pool_served, n_na, status; CELL.json: the axes, the sets, the era's days and holes, the episodes and the floor), parts/<part>.manifest.tsv and .inputs.tsv, MANIFEST_<D>.tsv, HEALTH_<D>.tsv, SEAL_<D>.tsv.
- The record holds the default (K10, every fire); the twin holds the 13 variants beside (10 word settings, 3 populations). [O3 of L1, applied the same way]
- L3 (the unit: each cell's siblings and the NA remainder) is the next unit; its partition (a cell's base cells plus NA = the pool) is an identity L2 checks every day (H05).

## 2. The inputs: L1's built days only; what L2 needs from L1 and from layer 0
- From each L1 day's final folder (volat_lyr/L1/<d>, the realpath of the pointer): twin/READ/READ.json (fids in time order, t, coin, kind, side, has_side, axes), twin/WORD/<ws>.npy for the 11 word settings (one int32 code per fire x axis), twin/EDGE/K10_kind.npy and K10_why.npy (numeric or word; EDITION_ABSENT), SEAL_<d>.tsv (the sha16 of every file read). Job 8434 read all of them on the 16 days. [ARCH_REDESIGN_L1_V2 section 1; work_LYD/l2bench_8434/M6.tsv]
- The fires are in time order on every built day (checked by the bench before each day: it refuses a day out of order). The episodes need that order.
- Never: layer 0B directly, a grading, the fire list reader, an old record.
- What L2 needs from L1:
  - the final pointers of 20 and 21 Jul: today they are versions r4 only, waiting for their layer 0B clean rebuild (the JUDGE files it); the bench read 20260720_r4 and 20260721_r4 as a test;
  - the history days 22 Jul to 19 Sep, as layer 0B builds them (board 2e), each sealed with its pointer;
  - the rebuild on FIFTHS edition 8: the owner ruled the fifths (about 16:41Z, FOR LYD 16:44:10Z); L1's default word becomes the ruled rule (0 none, true fifths of the sizes, the minus kept) and L1 rebuilds those days; L2 then rebuilds from the first changed day, no L2 code change;
  - nothing new in L1's code or files: every field L2 reads is in L1's twin today.
- What L2 needs from layer 0: only the per-fire SIDE part (kind, trigger dir, our side), sealed into the days, read through L1 (READ.json side, L1.S03). Until it is sealed, L2's LONG and SHORT cells read NO_SOURCE. [FOR LYD 14:05:13Z]
- L1's word axes (21 a day on 7 to 19 Jul) are named, never counted: the law's categorical axes (F9116). [L2 ARCHITECTURE s1 (2)]

## 2b. **[V2 CHANGE]** The input contract
- The settings file: --settings, else L2_SETTINGS, else the newest L2 row of registers/LAYER_EDITIONS_V1.tsv (J16, sha16 checked); cfg(settings) sets the module's names from its input rows J01 to J17 in every process before a phase.
- From L1, by rows: the word settings (J02, checked against each L1 day's WORD.json), the default (J01), the cut that says numeric (J17), the kind codes (J03 to J08), the side codes (J09, J10), the reasons out of the pool (J11), the no-list mask (J12).
- The pairs' main axes: the scopes (J13); a switched-off variant by the register of the names, L0B_METRIC_CATALOGUE_V3.tsv column variant_of (J14, sha16 checked; when the 10 definition changes land, a new edition of the register is a new row here), and for the producers outside it a dot part ending _off (J15).
- Needs code only for a totally different type of input: a new L1 twin form, a new cell grid, a new law.
- THE PROOF: work_LYD/l2v2/l2x_inputs_v1.py: planted L1 days read under seven planted changes, each in a fresh process: a new L1 word setting K21 (one row), the default moved to K7 (one row), L1's kind codes swapped (two rows), L1's side codes swapped (two rows), a new edition of the names register marking C.A1.S12.newview a variant (one row naming it), an L1 no-list name (the L1 day only), a new producer (nothing): every one PASS with prod_L2_v2.py and prod_L2_pool_v2.py the same sha16 before and after (log l2x_proof_x3.log).

- **[V2 CHANGE]** From L1 edition 3 (CARD_L1_V4): its twin adds EDGE.json's window days and EDGE/nol.npy (the no list); L2 reads both; the grades it counts are L1's, now each sign graded among its own sign (L1 rule 11d), in the same code space -5 to 5.

## 3. The time rule
- L2_FIRE: a fire's episode number depends only on the fires at or before it, so it is known at the fire's t (as_of = known_at = t). [CARD draft rule 8]
- L2_CELL, L2_STATUS, L2_PAIR, L2_ERA count D's fires, so they are known at the end of D: as_of = known_at = D+1 00:00. A reader inside D sees L2 of D-1. [LAH's rule; LAYERS_DESIGN_V1 section 2.5]
- A window D1 to D2: the sum of the day counts of D1 to D2, known at the end of D2.
- L2 of D reads only L1 days up to D (H02); an L1 day built after D never changes L2 of D (case N8).

## 4. The stamps: every number traces back to L1 and from there to layer 0B and the raw data
| level | L2_FIRE | L2_CELL, L2_STATUS, L2_PAIR, L2_ERA |
|---|---|---|
| row as_of_us | the fire's t | D+1 00:00 |
| row known_at_us | the fire's t | D+1 00:00 |
| row stale | 0 | 0 |
| row empty_reason | NO_SOURCE (side unknown) | NO_SOURCE (LONG, SHORT with no side), NO_POOL (no share without a pool) |
| row flags | fid=`<fid>` | win=`<first day>`:`<D>`:`<days>` (L2_CELL, L2_ERA); FROM_`<old status>` (L2_STATUS) |
| part | parts/<part>.manifest.tsv: edition and sha16, settings and sha16, rows, fires, axes counted and named, file and text sha16, seconds, t5 hash, verdict, UTC | same |
| part | parts/<part>.inputs.tsv: every L1 day read (its version and SEAL sha16), the era's holes, L2's D-1 version and SEAL sha16, the driver and sha16 | same |
| day | MANIFEST_<D>.tsv, HEALTH_<D>.tsv, SEAL_<D>.tsv (every file, size, sha16; producer and driver sha16; sealed UTC; read-only) | |
- A number's trail: an L2_CELL row (axis, set, side) -> the fires of every era day with that word (the twin; win= names the days; inputs.tsv their L1 versions) -> L1's WORD row of each fire (its EDGE cut and its READ row, src= the layer 0B row) -> volat_l0b/<d> -> the raw recording. [ARCH_REDESIGN_L1_V2 section 4]
- The twin carries the same stamps as columns; H10 proves the twin equals the record every day.

## 5. The settings for the test bed: change anything, read in milliseconds
The data file: registers/SETTINGS_PLAN_L2_V1.tsv. The default first; every one-setting change is counted and stored each day; any mix, window, floor or life is computed on demand by the producer's own functions (cells_any, pairs_any), never stored.

| id | setting | values (default first) | stored each day | what it answers |
|---|---|---|---|---|
| L2.S01 | the L1 word setting | K10; K7, K14, K30, K60, K90, K200, KIND, OWN, MINUTE, NZ5 (L1's 11 stored) | all 11: day counts and totals | do the cells hold under another way of cutting |
| L2.S02 | POP, the fires counted | ALL; CUSUM, W30, W40 apart | all 4 | do base and window fires fill the same cells |
| L2.S03 | SIDE | ALL; LONG, SHORT | all 3, LONG and SHORT NO_SOURCE until SIDE is sealed | do longs and shorts sit in the same cells |
| L2.S04 | SETS | the law's 11 under the law's words; 17 under the ruled fifths words (O6 A) | every set | one fifth, or one side of a cut |
| L2.S05 | N_FLOOR | 12 | n stored: any floor read | enough fires |
| L2.S06 | DAY_FLOOR | 3; beside 8 (clears_day8, never a gate) | n_days stored | enough days |
| L2.S07 | EPISODE_FLOOR | max(6, round(0.15 x the era's episodes)) | n_episodes and the era's episodes stored | enough separate moments |
| L2.S08 | CONTRAST_MAX | 0.85 | n and pool_served stored | a cell holding nearly every fire is no contrast |
| L2.S09 | EPISODE_LIFE | 120 min (the law) | the episode of each fire at 120; any life on demand from the fires' t | which fires are one moment |
| L2.S10 | DAYS | the era's first day to D; any window D1 to D2 | the day counts: a window is a sum | the counts over the days the analyst names |
| L2.S11 | PAIRS | the law's (SEARCHABLE singles, one side, different axes, the same floors), counted by reason each day | the counts; any pair on demand | two readings together |
| L2.S12 | AXES | every numeric axis counted; the pairs on the MAIN axes of scopes C and M | every numeric axis | the readings the owner may switch on |

- Stored each day: 11 word settings x 4 populations x 3 sides = 132 day-count sets and their totals and statuses (44 while the side reads NO_SOURCE).
- Measured on the built days (job 8434, the bench's own arrays, the same numpy form as the twin):

| the bed asks | measured |
|---|---|
| day D, one cell's totals, a stored setting (one twin slice) | 1 to 2 ms (the same read as L1's twin, job 8405) |
| one cell over a 16-day window, another setting (K30, CUSUM), from the day counts | 5 ms (21 Jul, M6r) |
| one pair over 16 days, on demand from the fires' words | 0.1 ms (21 Jul, M6r) |
| every cell's totals and statuses of all 44 settings x populations at D | 0.23 s (21 Jul, M6b) |
| every pair of the default as of D (4,217 singles, 3,088 fires) | 1.66 s (21 Jul, M6p) |
- So the bed goes to any day, changes any setting, window or floor and reads the cells in milliseconds; all pairs of a setting in under 2 s on the 16 days.
- The asymmetries read from L2: LONG against SHORT cells (once SIDE is sealed); a kind against the others (CUSUM, W30, W40); under the ruled fifths, a plus word against its minus (S+4 against S-4). The gradings' asymmetries are L4's.

## 6. The health checks, every day, before the seal
| id | check | PASS when |
|---|---|---|
| L2.H01 | COMPLETE | every fire of D in L2_FIRE (3 names); every counted axis x set x side x field in L2_CELL, value or reason, never both or neither; every variant in the twin |
| L2.H02 | NO LOOK-AHEAD | L2_FIRE rows known at their fire; every other row at D+1 00:00; only L1 days up to D read |
| L2.H03 | STAMPS | each record row: 8 fields, whole numbers, stale 0, value empty if and only if a reason, known_at at or before as_of, sorted, no key twice |
| L2.H04 | THE LAW RECOMPUTED | the default's counts and statuses recomputed apart (pure Python sets and dicts from L1's codes): equal at every cell. Done once already as a dev check: 10 Jul, 3,881 SEARCHABLE of 6,380 MAIN cells, equal |
| L2.H05 | IDENTITIES | totals of D = totals of D-1 + D's counts; per axis and side the base words plus NA = the pool (L3's partition); each one-sided set's n = the sum of its base words; ALL = LONG + SHORT + the fires with no side; n at most pool_served; n_days at most the era's days |
| L2.H06 | COPIES | every L1 file read has the sha16 of its SEAL |
| L2.H07 | STATUS HISTORY | every status change of D has one L2_STATUS row; replaying from the era's first day gives D's statuses |
| L2.H08 | DAY TO DAY | NOTE until you rule a norm (O5 A): status flips (36 to 10,402 a day on the 16 days, every axis, default) and pools jumping |
| L2.H09 | INPUT SEALS | every era L1 day final and sealed, the holes named; L2's D-1 sealed; a changed L1 day makes the later L2 days STALE |
| L2.H10 | TWIN EQUALS RECORD | every record row equals its twin cell |
| L2.H11 | SEAL | as L1 and layer 0B: every file listed with size and sha16, re-hashed equal, read-only; only then the version name and the pointer |

## 7. How a new edition lands; what the fifths change and the side do
- A change of the rules: new files only: code/prod_L2_v<n+1>.py, registers/CARD_L2_V<n+1>.md, SETTINGS_L2_V<n+1>.tsv, EDGES_L2_V<n+1>.tsv, oracle and prover editions; then steps 1 to 3 (T1, T2, breaks, T3 on the days, T5). Never written over. [registers/STEP1_LEAN_SKILL_V3.md, STEP2_BUILD_SKILL_V3.md, STEP3_TEST_SKILL_V4.md]
- A change of the scheduler or its checks: a new driver edition (code/prod_L2_pool_v<n+1>.py); the producer and its days stay.
- The days: built again as new versions <D>_r<n+1>; the pointer volat_lyr/L2/<D> moves only after the seal; old versions stay.
- An L1 day rebuilt (a new final of d): L2 of d and of every later day is STALE (their totals hold d): phase A again for d only, phase B for every day from d on (each L2 day records the L1 versions and SEAL sha16 it read: H09 finds them).
- The register row: one row per part in a layers' editions register in the form of registers/L0B_EDITIONS_V22.tsv: proposed, not written (for the JUDGE, as for L1).
- THE FIFTHS (the owner ruled about 16:41Z; FOR LYD 16:44:10Z): L1's default word becomes the ruled rule when FIF's edition 8 lands in the clean rebuild (grade 0 none, true fifths of the sizes, the minus kept). L2 reads L1's words by setting, so this is a rebuild of L2 from the first rebuilt day, no L2 code change. The L2 settings that depend on the fifths: (1) the default's cells (the sets switch from the law's 11 to the 17 of O6 A); (2) everything counted from them (statuses, pairs, status changes); (3) the NZ5 variant becomes the default and the law's Q5 words move beside (L1's call O8). Nothing else in L2 depends on the fifths (episodes, kinds, sides, floors do not).
- THE SIDE: when a layer 0 SIDE part is sealed into the days, L1 reads it, and L2's LONG and SHORT cells fill on the rebuild; no code change. [FOR LYD 14:05:13Z]

## 8. Size and time per day (MEASURED by job 8434: bench_v2.py M6, 2 workers, one BLAS thread a worker; L2's record and checks not yet: no producer)
| day | fires | era fires | numeric axes | MAIN axes | A counts s | day counts MB | B totals and statuses s | B pairs s | SEARCHABLE singles | pairs tested | pairs written | state update s | B day s | worker peak MB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 06 Jul | 104 | 104 | 1,356 | 580 | 0.06 | 3.1 | 0.03 | 0.00 | 0 | 0 | 0 | 0.21 | 0.25 | 878 |
| 07 Jul | 89 | 193 | 1,335 | 571 | 0.05 | 3.0 | 0.04 | 0.00 | 0 | 0 | 0 | 0.13 | 0.19 | 878 |
| 08 Jul | 98 | 291 | 1,335 | 571 | 0.05 | 3.0 | 0.06 | 0.00 | 0 | 0 | 0 | 0.17 | 0.24 | 878 |
| 09 Jul | 95 | 386 | 1,335 | 571 | 0.05 | 3.0 | 0.08 | 0.27 | 3,488 | 6,066,315 | 3,785,612 | 0.14 | 0.51 | 1,033 |
| 10 Jul | 102 | 488 | 1,335 | 571 | 0.05 | 3.0 | 0.10 | 0.39 | 3,881 | 7,511,278 | 5,746,085 | 0.14 | 0.64 | 1,033 |
| 11 Jul | 195 | 683 | 1,335 | 571 | 0.08 | 3.0 | 0.10 | 0.50 | 4,018 | 8,051,370 | 6,984,879 | 0.14 | 0.76 | 878 |
| 12 Jul | 583 | 1,266 | 1,335 | 571 | 0.21 | 3.0 | 0.13 | 0.64 | 3,974 | 7,875,978 | 7,141,982 | 0.29 | 1.08 | 1,006 |
| 13 Jul | 466 | 1,732 | 1,335 | 571 | 0.18 | 3.0 | 0.13 | 0.72 | 4,057 | 8,208,577 | 7,763,349 | 0.22 | 1.09 | 878 |
| 14 Jul | 306 | 2,038 | 1,335 | 571 | 0.13 | 3.0 | 0.14 | 0.77 | 4,079 | 8,297,864 | 7,954,476 | 0.14 | 1.07 | 850 |
| 15 Jul | 168 | 2,206 | 1,335 | 571 | 0.07 | 3.0 | 0.17 | 0.86 | 4,125 | 8,486,224 | 8,171,116 | 0.15 | 1.20 | 921 |
| 16 Jul | 178 | 2,384 | 1,335 | 571 | 0.09 | 3.0 | 0.18 | 1.18 | 4,189 | 8,751,776 | 8,473,886 | 0.19 | 1.58 | 802 |
| 17 Jul | 190 | 2,574 | 1,335 | 571 | 0.09 | 3.0 | 0.19 | 1.20 | 4,220 | 8,881,896 | 8,627,828 | 0.15 | 1.55 | 900 |
| 18 Jul | 141 | 2,715 | 1,335 | 571 | 0.07 | 3.0 | 0.18 | 1.31 | 4,221 | 8,886,105 | 8,663,921 | 0.17 | 1.68 | 764 |
| 19 Jul | 158 | 2,873 | 1,335 | 571 | 0.08 | 3.0 | 0.22 | 1.32 | 4,211 | 8,844,000 | 8,644,372 | 0.22 | 1.79 | 618 |
| 20 Jul | 115 | 2,988 | 2,804 | 1,277 | 0.11 | 6.3 | 0.21 | 1.28 | 4,211 | 8,843,990 | 8,657,323 | 0.73 | 2.25 | 492 |
| 21 Jul | 100 | 3,088 | 2,493 | 1,030 | 0.09 | 5.6 | 0.23 | 1.66 | 4,217 | 8,869,211 | 8,691,113 | 0.48 | 2.39 | 475 |

- Sums: phase A 1.47 s, phase B 18.25 s of day work for the 16 days; 10.1 s wall on 2 workers (M6_DONE.txt); main process 35.2 MB.
- Phase A = the episodes and the day counts of every cell for the 11 word settings x 4 populations (side ALL). Phase B = the totals from the era's first day to D and the law's statuses of all 44 (sets of 11; 17 under NZ5), the law's pairs of the default recomputed from every fire up to D, the running pair state's day update (option O2 B, measured beside), the bed's reads. The worker peak is the process's peak so far (the largest: 1,033 MB). [work_LYD/l2bench_8434/M6.tsv, M6_DONE.txt]
- The bench counted the 21 word axes of 6 Jul as numeric (L1's cut does not exist on the era's first day); the card's rule 4 leaves every axis of that day out. Its times are not changed by it (their words are EDITION_ABSENT, out of every pool).
- So an L2 day's counting is 0.2 to 2.4 s on one core; the 16 days in 10.1 s wall on 2 workers. The pairs are the largest part (up to 1.66 s on 21 Jul) and grow with the era's fires: 0.27 s at 386 fires, 1.66 s at 3,088 (measured); about 8 s at 76 days and about 15,000 fires (estimate, linear in the fires).
- The record and the checks are not measured (no producer): about 5 s a day (estimate: L1 writes and checks 0.3 to 2.5 million rows a day in 1 to 5.5 s; L2's default record is 0.37 to 0.77 million rows under the law's words, 0.56 to 1.18 million under the ruled ones).
- Size of a day folder (estimate: the layout x the measured axes): the day counts 3.0 to 6.3 MB (measured, 44 sets of arrays, side ALL); the totals and statuses about 9 bytes a cell: 44 x 1,335 x 11 cells = 5.8 MB to 44 x 2,804 x 17 = 18.9 MB; the record about 4 to 12 MB gzip; so about 15 to 40 MB a day, three times the arrays once the side is known. 76 days: about 1 to 3 GB. [DISK_PLAN_V2.md 4151449674b57863 budgets: the index's section 5]
- The pairs if stored (O2 B, C): the running dense state 162,792,080 bytes a day at 6,380 MAIN cells, 800,380,680 from 20 Jul (14,146 cells) (exact for the layout: 8 bytes a pair); the law's written pairs 8.7 million rows a day.
- The episodes: 36 in the 16 days at 120 minutes (1 to 4 a day), so the floor is 6 on every day (0.15 x 36 = 5.4). [M6_STATUS.tsv episode_floor column]
- The law's cells on the default (every axis, side ALL): 14,916 cells on 6 to 19 Jul, 31,075 on 20 and 21 Jul; SEARCHABLE 0 on 6 to 8 Jul (fewer than 3 days), 8,319 on 9 Jul, 10,952 on 21 Jul; status changes 36 to 10,402 a day. [M6_STATUS.tsv, K10|ALL|ALL ALLAXES]

## 9. Its own scheduling, like layer 0 and L1 (the driver code/prod_L2_pool_v1.py, written at step 2 after the JUDGE's go)
- One command builds any list of days, days in parallel on N workers (a pool under the __main__ guard, spawn-safe), in the form of L1's driver (code/prod_L1_pool_v5.py d0db70e2578345c4):
  python3 code/prod_L2_pool_v1.py --days 20260706-20260719 --home ${DATA_DRIVE}/volat_lyr/L2 --l1 ${DATA_DRIVE}/volat_lyr/L1 --workers 2 --final 20260706-20260719 --log <new file>
- Phase A, days independent: each worker reads one L1 day (READ.json, the 11 WORD twins, the EDGE kinds, the SEAL) and writes its episodes and day counts (twin/FIRE, twin/DAY). Measured: 0.05 to 0.21 s a day.
- Phase B, days independent again: day D reads the day counts of every era day up to D (this run's or the home's finals), adds them (totals), gives the statuses, the status changes against D-1 (D's totals minus D's own counts), the pair counts from the fires' words; then writes the record and runs H01 to H10. Measured (counting only): 0.19 to 2.39 s a day.
- Phase C: the manifests, the seal, read-only, the version name, the pointer, in date order. A day that fails a check is never sealed; the other days go on.
- So the days run in parallel in both phases (the totals of D need only the day counts of the days before, which phase A gives for all days at once): the 16 days in 10.1 s wall on 2 workers (measured, counting only).
- The job form: one runner job for many days ('# CORES <workers>', '# MEM_MB' = the measured worker peak x workers plus 10 percent: 2 x 1,033 + 35 = 2,101, so 2,400 for 2 workers); it reads L1's finals only, never layer 0B, never the Expansion. [WAY_OF_WORKING_V1.md 0c36bbedb7a5b679 rules 1 and 2; job 8434]
- Workers: 2 by default; 6 for a history run when no layer 0B pool runs (L1's O10, applied provisionally); the days are independent, so the wall falls with the workers until the drive or the cores run out.
- Beside the other pools: L2 on 2 workers takes 2 cores and about 2.4 GB; a layer 0B pool of 14 days took 6.1 cores and up to 35,969 MB (job 7022) and L1 2 cores and 3.6 GB: all fit the Mac's 15 cores and 64 GB together. [DAY_BUILD_HOWTO_V4 section 6; ARCH_REDESIGN_L1_V2 section 9]
- Daily, at the live edge: the chain of a day is layer 0B final of D, then L1 of D ('L1 FINAL <D>'), then L2 of D: one job '--days D --final D', about 3 s of counting plus the record and the checks (estimate about 8 s in all).
- A rebuild from day d (an L1 day changed): phase A for the changed days, phase B for every day from d on: for the 16 days, under 10 s of counting (measured on the full 16).
- The history 6 Jul to 19 Sep (76 days): phase A about 76 x 0.1 s; phase B grows with the era's fires (the pairs): about 76 x 5 s = 6 minutes of day work, 3 minutes on 2 workers (estimate, from the measured growth of the pairs).

- **[V2 CHANGE]** code/prod_L2_pool_v2.py: = prod_L2_pool_v1 with the settings in force set in every worker and stamped in every part's inputs.tsv, the default word setting read from them. Smoke: 11 planted L1 edition 3 days, every check PASS or NOTE.

## 10. The tests (steps 1 to 3 of the workflow; the plan, nothing run but the bench)
| test | what | pass | status |
|---|---|---|---|
| T2 | the independent reading oracle_L2_v1.py, from the card only, against the 61 hand answers; the checker's self-test (edges_check_v14.py --producer L2 --card) | SELFTEST: ALL EXPECTATIONS HOLD; EDGES L2: 61 cases PASS | after the go |
| T1 | every case planted as L1 day folders (the plant grammar of the card's part 4) and run through day() and at() | T1 L2: 61 cases PASS | after the go |
| breaks | 11 rules broken one at a time in every worker: the life's end (t < end), the floor's rounding (half up), contrast before the floors, share >= 0.85, NOT_IN_WINDOW out of the pool, FEW_FIRES as NA, n_days from the pool, episodes not reset at midnight, LONG with an unknown side, pairs on one axis, D-1's totals from a later day; a rule in two places broken in both | every break caught | after the go |
| T3 | the 16 built L1 days: every count, status and pair count recomputed apart (pure Python sets and dicts, never the producer, never numpy's reductions) | 0 differences, each difference explained | the dev check passed on 10 Jul (the bench's statuses = a pure-Python recount: 3,881 SEARCHABLE, 2,104 below n, 91 below days, 159 below episodes, 145 NO_CONTRAST of 6,380 MAIN cells) |
| T4 | every row stamped (H01, H02, H03, H10 on every built day) | PASS | after the go |
| T5 | the same days twice give the same bytes | one text sha16 a part | after the go |
| T6 | the scale and the limits | section 8, then the producer's own | the counting measured |

- **[V2 CHANGE]** Done (edition 1, 6 Oct, job 8582 in the test home work_LYD/l2_home): T1 76 cases PASS, 20 of 20 breaks, 16 days built, T3 0 differences, T4, T5 PASS. Edition 2 (today): T2 and T1 81 cases 183 targets PASS, 25 breaks (job 8798: 24, E46 added; job 8801), the input proof PASS, the pool smoke PASS. T3, T5, T6 on 20 and 21 Jul in the test home after the r7 install, for the review.

## 11. Your choices (LYD's recommendation first; each easy to change: a settings change and a rebuild of seconds a day)
- O1 Home: A (LYD): ${DATA_DRIVE}/volat_lyr/L2/<D>, one final per day, as L1 (L1's O1 A stands provisionally, FOR LYD 16:07:33Z). B: inside volat_l0b/<D>.
- O2 Pairs: A (LYD): each day the law's pairs counted by reason (L2_PAIR: tested, below_n, below_days, below_episodes, written), and any pair read on demand from the fires' words: one pair 0.1 ms, every pair of a setting 1.66 s on the 16 days (measured), about 8 s at 76 days (estimate). B: the running dense pair state kept every day: 0.13 to 0.73 s a day, 163 to 800 MB a day (12 to 60 GB for 76 days, over the disk plan). C: the law's written pairs as rows: 8.7 million a day.
- O3 Axes counted: A (LYD): every numeric axis, every scope and variant (all 44 settings x populations cost 0.05 to 0.21 s a day, measured); the pairs on the MAIN axes of scopes C and M. B: the MAIN axes only.
- O4 Word axes: A (LYD): named, not counted, as the law (F9116). B: one cell per word (21 word axes, up to 8 words each).
- O5 Day-to-day norm (H08): A (LYD): a NOTE until you rule a norm (status changes 36 to 10,402 a day on the 16 days, every axis). B: layer 0B's 10 times rule as a FAULT now.
- O6 Cells under the ruled fifths words (applied as A, FOR LYD 16:07:33Z). A (applied): 17 an axis: the 11 signed words (0 its own cell) and the 6 one-sided sets on the size, both signs together ("big either way"). A2 (LYD's revision now that you ruled the minus kept and asked for asymmetries): one grid of 25 for every setting: the law's 11 for the plus side, Z for 0, the same 11 for the minus side (M1 to M5, M_LE_Q2 to M_GE_Q4), POS and NEG: then +k against -k is a cell against a cell, and the grid never changes with the setting; cost: up to 25 cells an axis (more record rows; the pairs grow with the square of the SEARCHABLE singles: estimate up to about 2 times the pair time). C: the size only (Z and 5 size fifths, 6 one-sided sets: 12), the sign dropped. LYD recommends A2.
- O7 (new) The episode life: A (LYD): keep the law's 120 minutes (an open trade's life: two fires inside one life are one moment), knowing it makes nearly one episode a day (36 in 16 days, floor 6); 30 and 60 minutes as settings on demand (the fires' t are stored). B: a shorter default life: 60 minutes (98 episodes, floor 15) or 30 (233, floor 35): a change of the law that makes the episode floor bite. Measure B's effect on the SEARCHABLE cells in the bed before ruling it.

## 12. Gaps
- No L2 producer is written and no L2 day is built: the JUDGE's go first. The card is a draft in work_LYD/draft (not installed); its 61 cases wait for the oracle (T2) and the prover (T1); the EDGES_L2 data file (part 4 as data) is written at step 1 after the go.
- The record and the health checks are not measured (estimate about 5 s a day); only the counting is (job 8434).
- The side: no SIDE part is sealed; LONG and SHORT read NO_SOURCE.
- 20 and 21 Jul: the bench read L1's versions r4 (no final pointer before their layer 0B clean rebuild).
- The bench measured O6 A's 17 sets under NZ5 for the counts and statuses, and the pairs only on the default's 11; O6 A2's 25 are not measured (estimate).
- The pairs at 76 days: an estimate (linear in the fires, from 386 to 3,088 fires measured).
- The bench counted the 21 word axes of 6 Jul as numeric; the card's rule 4 leaves them out; the times do not change.
- No layers' editions register row is written (no file of mine may be one): proposed in section 7.

- **[V2 CHANGE]** Open: the r7 install and L1 edition 3's test days before L2's; the review page; LAYER_EDITIONS_V1 and the daily job after the review; the owner's choices O1 to O7 (the JUDGE's provisional rulings applied).

## 13. Files (new; sha16)
- registers/ARCH_REDESIGN_L2_V1.md (this file), registers/SETTINGS_PLAN_L2_V1.tsv.
- work_LYD/draft/CARD_L2_V1.md.draft4 0a0d9f049f76f367 (the card draft, applied O6 A); drafts 1 to 3 kept beside (draft2 abe327d97e80d39d is the O6 A2 grid of 25, for the owner's choice).
- work_LYD/bench_v2.py 278d0c8767858b5c; its dev copy bench2_parts/bench_v2_dev2.py (the same bytes); job 8434: work_LYD/8434_judge_LYD_l2bench.job.sh.tmp, JOB8434.log; outputs work_LYD/l2bench_8434/: M6.tsv f69158e44f60cf55, M6_STATUS.tsv b5c874ff181c30cf, M6_DONE.txt f522e090fdea9612, a6/ (the day counts); the job file 8434_judge_LYD_l2bench.job.sh.tmp ffc906bdb5c3ba9c, JOB8434.log fe528adb3238d895.
- Earlier drafts: work_LYD/draft/ARCH_REDESIGN_L2_V1.md.draft, .draft2, .draft3 (this file replaces them).
- **[V2 CHANGE]** Edition 2 (new files only): code/prod_L2_v2.py, prod_L2_pool_v2.py, oracle_L2_v2.py, prove_L2_v2.py; registers/CARD_L2_V2.md, SETTINGS_L2_V2.tsv, EDGES_L2_V2.tsv, SETTINGS_PLAN_L2_V3.tsv, ARCH_REDESIGN_L2_V2.md (this file); work_LYD/l2v2: l2x_inputs_v1.py (the proof), tb/ (the test bed), mk/ (the builders from edition 1). Edition 1 (never installed): work_LYD/l2/sb/value_audit.
