# ARCHITECTURE: Live/live_layer V1.4 (LIVE4_LL for LIVE4, 6 Nov 2026; status: DRAFT, built in the dev home, not reviewed, not released)

Made from Templates/ARCHITECTURE_TEMPLATE_V1.md. V1.4 is a BEHAVIOUR edition on the owner's word (SCOPE.md: 6 Nov 14:10Z, 14:11Z, 18:28Z,
18:30Z, 18:33Z): the live layer reads nothing but LIVE, RELEASE and OWN inputs, seals its flow rows and bands, and makes its own band
table every day from its own sealed days. Every section this text does not name is as the V1.2 and V1.3 text below says (it follows,
unchanged). Plan: team/LIVE4/plans/PLAN_LIVE_247_20261106.md (F1-F4, F8; 5 row 2). Receipts of the LIVE_CHANGE V2 steps:
team/LIVE4/loop/LIVE_CHANGE/trials/T5_LIVE_LAYER_INDEPENDENT/. (The V1.2 text named "V1.4" as a planned refactor of engine, seal and shadow;
that refactor is NOT this edition: it waits for the shared live kit adoption, 6.9.)

## V1.4.1 (LIVE4_LL 6 Nov 2026, on V1.4; LIVE4 judge on )
| id | rule | test |
|---|---|---|
| V41-R1 | the seed DAYS (research BASE.A1/B1/B2/B3 of the 31 days before the install, only live_codes) are an OWN store copied once by bin/seed_days_v1.py; the release holds only history/SEED_DAYS_MANIFEST.tsv (every file, sha16, bytes); a strict start checks the store against it; never written into lab_days_live | D4, D6, S1-S3 |
| V41-R2 | the table child reads a code's day from the own store when an own part holds rows of that code, else from the seed days, else it is absent (ll_l4_bandtable.own_or_seed); the first night's table = pct_maker.pct24_rows on the same days | D1, D2, D3 |
| V41-R3 | the table and its seed rows hold only the codes the live layer bands (live_codes: A1.S01, A1.S02 and the flow producers' SET settings) | D5 |
Inputs added: SEED_DAYS (OWN store, the seed DAYS; manifest in history/), TEST_FIXTURES (units only). V1.4.1 STORES (LIVE4 judge 23:4xZ, 7 Nov: release and GitHub stay small): the seed DAYS are NOT in the release: an OWN store (settings SEED_DAYS, ${HOME_DIR}/volat_store/livelayer_shadow/seed_days; 31 days 6 Oct-5 Nov, 3,845 files, 319.0 MB), copied ONCE by bin/seed_days_v1.py in the release job (deterministic: it must equal the release's history/SEED_DAYS_MANIFEST.tsv row for row); a strict start refuses NO_SEED_DAYS (bands on, no store named) or SEED_DAYS <store> does not match (MISSING/CHANGED/EXTRA, ll_l0_base.check_store, 0.3 s); the table child gets the store by argument (OwnBands seed_days, engine cfg bands_seed_days). The G1 fixture is a TEST store (settings TEST_FIXTURES/g1, 1,427 files, 41.7 MB; bin/g1_fixture_v1.py), its manifest tests/ll/G1_FIXTURE_MANIFEST.tsv in the release; units refuses before any suite when the store is missing or not its manifest. With 31 days the 30-day window of the first table is whole: B1-B3 own = research on 5 Nov for windows 14 and 30, 2,283 of 2,283 each (J20270405).
Install note: the copy is made once, at the install, after research has built the day before the install (a missing B day in the window
holds the B tables on the table seed until it leaves the 14-day window: rows_for needs every day).

### V1.4.1 after REVIEW_V1_4_R1 (HOLD, 808f9d6c52e3a925): the fixes (tests/ll/test_v141_r1_v1.py, written first: 0 of 14 on V1_4)
| id | rule | R1 item | test |
|---|---|---|---|
| V41-R4 | a metric whose 14-day window is not filled at T takes the rows of the NEWEST EARLIER TABLE of this cache that holds it (each table keeps its merged rows beside it, <file>.arrow, with every metric's data day in the metadata 'day_of'), carried with that day; only a metric no earlier table holds takes the release seed's rows (the seed's day); within the seed days a missing own day is the seed DAY of that day (V41-R2) | M1, A2 | C1 |
| V41-R5 | every table names each metric's data day (info day_of, carried); STATUS ends 'band_newest_day=N; band_table_day=O' with O the OLDEST data day any banded metric uses; ALARM BANDS when O is older than yesterday after 03:00Z, once an hour, naming the metrics of day O; band() names the metric's own, carried or seed day | M2 | C2, C1 |
| V41-R6 | the start guard is the live kit's rule (lk_l1_settings classify and admit, vendored in tree/team/LIVE4/homes/live_kit/code/, pinned in ll_l1_paths.KIT_PINS): strict by default; outside_roots, live_roots and own_roots must be given (NO_*_ROOTS); every path must classify as its own kind (longest root wins; this home is RELEASE): an OWN or LIVE path in no allowed root is refused (the ALLOW list); a relative path is refused (RELATIVE_PATH); a1_roster_switch.dir is RELEASE; a planted test world opts out only by name (Shadow(strict=False); the entry with LIVELAYER_TEST_WORLD=1, which render drops) | A1, A10 | K1-K4 |
| V41-R7 | no code default points outside: livelayer_v1_a1_v3.ROSTER_DIR_DEFAULT is None (a live Roster without a folder is refused by name); band_v1 has no LIVELAYER_LAB_DAYS root and no research table_day, load, prefetch or child entry (dead code removed) | A1d, A10 | K5 |
| V41-R8 | the table child and the seal child are the live kit's SpawnTask (lk_l4_child: a fresh process, background + nice 10 for the table child, rc file, adoption of a running child, hung kill after max_s, one retry, then FAILED named); the table child prints 'BUILT <key>' | A10, M3 | C3, B3, B5, G5 |
| V41-R9 | the rule pins also hold pct_rule_v2.py, lab3/days.py and the 8 registers prod_FIFTHS_v11.Rules opens (PCT_DATA_PINS, the released PCT_V1_4's bytes); a changed one refuses the table child by name | A5 | P1 |
| V41-R10 | a failed FLOW_LIVE/BAND_LIVE seal never stops PRICE, A1, LATE, METRICS_LIVE, ALARM_LIVE, IND_LIVE of the day (engine seal: try; the failure named in the SEALED line as FLOW_LIVE FAILED and its traceback in the child log) | A6 | A6 |
| V41-R11 | FLOW_LIVE stores exact_k as the research catalog has it (lab3.write.load_catalog, METRICS_V1: B1.S01, S02, S10, S11 True) | A3 | C5 |
| V41-R12 | B1 own rows = pct_maker.pct24_rows on the same days with a MARKET owner (scope market) and coin owners (scope coin) in one part | A3 | C4 |
| V41-R13 | a WARM start from a slot holding a SwitchRoster sets the settings' folder on its old roster (no AttributeError) | A8 | W1 |
| V41-R14 | Follower.release_hours_before frees the column flag (cols) of every part it frees | A11 | F2 |
| V41-R15 | the band lookup suite G1-G3 (tree/team/LIVELAYER/flow/test_livelayer_v1_band_v1.py) runs in units on research day 20261104 copied once into tests/ll/fixtures/g1_lab_days (the 5 parts it reads and the index.json of every input the PCT names; G1_FIXTURE_MANIFEST.tsv; 45.6 MB; a test fixture, never a live input) | A7 | G1-G3 |
The table child's cost at full size (J20270271, 28 codes, 13 own and 30 seed days): 45 s, peak footprint 1.1 GB (max RSS 2.2 GB), at
nice 10 + taskpolicy -b, never waited on; it runs once a day after the seal (the step only polls the kit's check()). Settings keys added:
LIVE_ROOTS, OWN_ROOTS (render: live_roots, own_roots).

## 1. Identity (V1.4)
| field | value |
|---|---|
| tool | live_layer (`volat_release/Live/live_layer`), edition LIVE_LIVE_LAYER_V1_4; parent LIVE_LIVE_LAYER_V1_3_6 (installed, current) |
| owner seat | LIVE4 (built by lane LIVE4_LL) |
| reviewers | two for a behaviour edition (STRATEGY for rules and inputs, GPT for code: LIVE_CHANGE V2 step 12) |
| status | DRAFT |

## 2.4 Done means (V1.4)
The service opens no OUTSIDE path at a start, at a step, at the day change or in any child (smoke with OUTSIDE unreadable); the day's
flow rows and bands are in lab_days_live; the band table in use is the live layer's own (or the release seed for codes without enough own
days), at most one day old after 03:00Z; a start with an OUTSIDE settings path is refused; every value but the bands is fresh every step.
(V1.4 did not meet 'one day old' until table day 21 Nov (B1-B3, bands of 22 Nov); V1.4.1 meets it from the first night with the seed days, and
band_table_day is the OLDEST data day used, so a carried or seed metric is seen and alarmed: V41-R4, R5.)

## 3.1 Functional rules of V1.4 (each tested, 12.V4)
| id | rule | test |
|---|---|---|
| V4-R1 | every settings path has a kind (ll_l1_inputs.KINDS): LIVE, RELEASE, OWN; RELEASE paths resolve inside this release home; LIVE and OWN paths are outside it; a path equal to or under an `outside_roots` folder, or named `lab_days` (the BUILT store), is OUTSIDE; any OUTSIDE path refuses the start (rc 2, 'SETTINGS ERROR OUTSIDE ...'); so does an OUTSIDE value in the env names the copies read (LIVELAYER_LAB_DAYS, LIVELAYER_A1_ROSTER_DIR, LAB3_PCT_ROOT, LAB3_PCTX_ROOT, LAB3_ROOT) | tests/ll/test_v14_independent_v1.py I1-I6 |
| V4-R2 | the coin roster and the A1 weekly rosters are release tables (settings/data/coin_roster/, settings/data/a1_roster/, copied once 6 Nov, sha16 in DATA_MANIFEST.tsv) | I1, I7 |
| V4-R3 | A1's roster of a week with no file = the newest earlier week's file (no 4-week limit: the release never receives a file by itself); none at all = no A1 coins, named | R1, R2 |
| V4-R4 | after a WARM restore the settings' A1 roster folder wins over the one inside the slot (a V1_3_6 slot carries the WDBLACK folder) | R3 |
| V4-R5 | the seal writes FLOW_LIVE (B1-B3 rows as used, CLOCK 60 s) and BAND_LIVE (the band p of A1.S01, A1.S02 (5 s) and of each flow row (60 s), and the table day each used) for day D, before PRICE and A1 (so a day with A1 has its flow and bands whole) | S1-S3 |
| V4-R6 | the band table of day T (bands of day T+1) is built by a CHILD (nice 10, taskpolicy -b, never on the step, never waited on) from the live layer's own sealed days T-1..T-30 (+ T for the keys) with the vendored rule code (PCTMAKER pct_maker/pct_inputs, EDGE1 levels_bin_v1-v4 and levels_x1_v1, prod_FIFTHS_v11 rules); written whole (tmp + os.replace) to bands_cache | B1-B3 |
| V4-R7 | per band metric: its own rows when its 14-day window is filled from own days, else the seed's rows (history/PCT24_SEED_20261105.arrow: the research PCT24 rows of the band codes, day 20261105, copied ONCE); a band from seed rows carries the seed's day as its table day | B2, B4 |
| V4-R8 | the step never waits: until the new table is whole the loaded one is used; a child that fails is retried once, then 'BANDS TABLE FAILED <T>' is named and the old table stays | B5 |
| V4-R9 | each status adds 'BANDS table <T or seed> own <metrics> seed <groups> (seed day <S>)'; after 03:00Z a table older than yesterday (or the seed alone) adds 'ALARM BANDS table <T or seed S> older than <D-1> after 03:00Z' | B6 |
| V4-R10 | a start loads the newest whole own table in bands_cache, else the seed (table key 0: the seed alone, so the own table of the seed's own day is still made) | B7, B9, smoke |
| F8 | once an hour the follower frees its w histograms and done parts of the hours before the last whole one, never an hour it may still read (min of every stream's current hour) | F1 |
| V4-R11 | the band table rule code is loaded only from files whose sha16 is pinned (ll_l2_pins.PCT_RULE_PINS) | B8 |

## 3.2 Non-functional (V1.4)
| id | need | target | measured by |
|---|---|---|---|
| N2 | step time | unchanged (no line of the value path changed); the minute look for a newer table = one listdir of lab_days_live (as V1_3_6's of lab_days) | smoke: compute p99, over 1 s = 0 |
| N7 | band table child | under 10 min at nice 10 for 30 own days; never holds the loop | B3 timing, smoke |
| N8 | RAM | footprint measured and named (14.V4) | job J20270232, J20270233 |

## 5.1 Inputs, every path the service reads (V1_3_6 -> V1.4)
| input | read by | V1_3_6 path | kind | V1.4 path | kind |
|---|---|---|---|---|---|
| the recorder's live and sealed files | livelayer_v1_feed_v5.Follower | _feed_ssd/feed_v2 (FEED_ROOT) | LIVE | the same | LIVE |
| coin roster (PRICE, C0, follower coins) | ll_l1_settings.roster | dev tree knowledge/roster/ROSTER_20261019.csv | OUTSIDE | <release>/settings/data/coin_roster/ROSTER_20261019.csv | RELEASE |
| A1 weekly rosters (A1, A01, A02 coins) | livelayer_v1_a1_v3.Roster.coins | WDBLACK judge_scratch/work_ARCH/roots/root_year52r/.../knowledge/roster | OUTSIDE | <release>/settings/data/a1_roster/ROSTER_<monday>.csv | RELEASE |
| the A1 roster folder inside a WARM slot | A1Live.roster.folder | the WDBLACK folder (restored) | OUTSIDE | the settings' folder, set after the restore (V4-R4) | RELEASE |
| band table | livelayer_v1_band_v1.LiveBands (env LIVELAYER_LAB_DAYS, plist) | volat_store/lab_days PCT parts (research build) | OUTSIDE | bands_cache/PCT_OWN_<key>_<T>.pkl made by the table child | OWN |
| band table child's inputs | ll_l4_bandtable.build | - | - | lab_days_live parts A1, FLOW_LIVE (own days) + the seed | OWN + RELEASE |
| band seed (history to load state) | ll_l4_bandtable | - | - | <release>/history/PCT24_SEED_20261105.arrow (sha16 d8aebf65d75fa70f, HISTORY_MANIFEST.tsv) | RELEASE |
| none values, reason grades, rule tables | lab3 bands, prod_FIFTHS_v11 | release tree/ | RELEASE | release tree/ (+ the vendored pct chain) | RELEASE |
| own day store | seal_v9 (write), ll_l4_bandtable (read) | volat_store/lab_days_live | OWN | the same | OWN |
| state, spill, export, bands cache, logs | the shadow | volat_store/livelayer_shadow/* | OWN | the same | OWN |
| code | python | release code/, tree/ | RELEASE | the same | RELEASE |
| LIVELAYER_REAL_ROOT (plist env) | seal_v9 (a name compare, no read) | = OUT_ROOT | OWN | the same | OWN |
| LIVELAYER_LAB_DAYS (plist env) | band_v1.ROOT | volat_store/lab_days | OUTSIDE | not rendered; if set: the start is refused | - |
| the interpreter and its packages (numpy, pyarrow, polars for the table child) | python | /Library/Frameworks/.../3.11 | runtime | the same | runtime |
Receipt of the reads: STEP3_INPUTS.md in the trial folder; proof: the smoke with every OUTSIDE folder unreadable (12.V4).

## 5.2 Outputs added (V1.4)
| output | what | dictionary |
|---|---|---|
| lab_days_live/day=<D>/FLOW_LIVE | CLOCK 60 s: every B1-B3 code the flow block computed for D (value as used, reason, stale, known_at); coins + MARKET | DATA_DICTIONARY.tsv FLOW_LIVE rows |
| lab_days_live/day=<D>/BAND_LIVE | CLOCK: BAND.A1.S01, BAND.A1.S02 (5 s), BAND.<flow code> (60 s): the band p (-128 = NO_BAND, an empty with reason NO_BAND) as used; BANDDAY.A1 (5 s), BANDDAY.<flow code> (60 s): the table day used | BAND_LIVE rows |
| bands_cache/PCT_OWN_<key>_<T>.pkl | the table child's TableRows (own + seed rows), whole | BANDS_TABLE row |
| shadow.out.log | 'BANDS TABLE <T> ...', 'BANDS TABLE FAILED ...', 'ALARM BANDS ...' and the STATUS part 'bands table <T>' | STATUS rows |

## 6.1 Layers: modules added or changed (V1.4)
| layer | module | holds | change |
|---|---|---|---|
| L1 | ll_l1_inputs.py (new) | KINDS (settings key -> kind), ENV_CHECKED, classify, check (V4-R1) | new |
| L1 | ll_l1_settings.py | DEFAULTS + bands_seed, outside_roots | two keys |
| L3 | livelayer_v1_a1_v3.py (copy) | Roster.coins: the newest earlier week (V4-R3) | copies_v1 row |
| L4 | ll_l4_bandtable.py (new) | OwnBands (LiveBands with the own table: table_day, load, prefetch child, band's table day), own_rows (the vendored rule on own days), merge with the seed, build (the child's work), the CLI `build` | new |
| L4 | ll_l4_seal_flow.py (new) | seal_flow (FLOW_LIVE, BAND_LIVE), flow_catalog, band_catalog | new |
| L4 | livelayer_v1_engine_v16.py (copy) | _bands_start: OwnBands from bands_root (= out_root), bands_cache, bands_seed; seal(): seal_flow first; CODE_FILES | copies_v1 rows |
| L5 | livelayer_v1_shadow_v18.py (copy) | the start: ll_l1_inputs.check; bands cfg from the settings; after a WARM restore the A1 roster folder; status: bands line, ALARM BANDS | copies_v1 rows |
VERSION strings and every pickled class name unchanged (LL-R13, D2, D3): a V1_3_6 slot starts V1.4 WARM and the reverse.

## 6.4 Processes (V1.4): the day change and the restart
DAY CHANGE (unchanged but the two parts and the table): the day lives in RAM through 00:00Z; at 00:00 + seal_at_s (300 s) the loop writes a
checkpoint and the seal snapshot and starts the seal child (nice 10); the child writes FLOW_LIVE and BAND_LIVE, then PRICE, A1, LATE,
METRICS_LIVE, ALARM_LIVE, IND_LIVE. Once a minute the engine looks for the newest own day T < today with part A1 (the look the V1_3_6
engine made in lab_days): when T is newer than the loaded table and no whole file exists, it starts the table child (nice 10,
taskpolicy -b); a later minute's look takes the whole file (pickle load, about 0.15 s). So on day D the bands use table D-1 from about
00:10Z; before that, table D-2 (stale only minutes, V4-R8). No process restarts, nothing waits.
RESTART: WARM from the newer slot as before (max_gap_s 120 s, planned 7200 s); then the settings' A1 roster folder is set (V4-R4) and the
bands load the newest whole own table in bands_cache (else the seed); a missing newer table is made by the child at the first minute.
COLD: as before (named); the bands the same way.

## 6.9 The shared live kit (lane KIT, Live/live_kit): where it replaces this edition's mechanisms
V1.4.1 (R1 A10): the input guard (ll_l1_inputs on lk_l1_settings classify/admit) and both children (seal and table: lk_l4_child.SpawnTask)
are the kit's now, vendored and pinned (VENDOR.tsv, ll_l1_paths.KIT_PINS); the rest waits for the adoption edition. V1.4 text: This edition writes no second copy of the kit's mechanisms; it keeps the live layer's own, which the kit adopts. In the kit adoption
edition: the day roll and seal time (shadow _step's day-end block) -> lk_l4_dayclock; the slots A/B (shadow _checkpoint, _write_slot,
_newest_slot) -> lk_l4_slots; the seal child (shadow _start_child, _check_child) and the table child (band_v1.LiveBands.prefetch,
ll_l4_bandtable.OwnBands.prefetch) -> lk_l4_child; the own day store writes (seal_v9 through lab3.write, ll_l4_seal_flow) ->
lk_l4_ownday; the input guard (ll_l1_inputs) and the smoke's sandbox profile -> lk_l1_settings / lk_l5_guard. Each is proven EQUAL there.

## 12.V4 Tests of V1.4 (written first; each fails on V1_3_6)
tests/ll/test_v14_independent_v1.py (20 tests): I1-I7 (inputs, kinds, refusals, env, the entry's rc 2 before any read, the manifests),
R1-R3 (roster rule, the slot's roster folder), S1-S3 (the new parts, as used, written before A1), F1 (the follower's old hours), B1-B9 (the
own table: own rows = pct_maker.pct24_rows on the same values laid out as BASE; own vs seed per metric; the child under nice, never waited
on; retried once then FAILED; the seed's day; the status and alarm lines; the start load; the pins; the seed day equal to an own day).
The planted midnight (COLD 23:50, kill 23:58:10, WARM, seal 00:05 with FLOW_LIVE and BAND_LIVE, the own table child, end 00:20) is the
scenario of `units` (twice, byte-equal) and `equal`; WARM from a V1_3_6 slot and the way back: `equal` cross both ways, and the real-feed
smoke WARM from the running service's slot. 19 V1.4 mutants in tests/ll/run_mutants_v1.py (v14_*). Receipts: the trial folder.

## 14.V4 Memory (F8)
Measured J20270232 (18:49Z 6 Nov, pid 27417, 4 days up): footprint 2,675 MB (peak 3,542 MB), RSS 1,488 MB; vmmap: Untagged 1,266 MB dirty
(numpy and array buffers), Malloc Medium 764 MB, Malloc Small 383 MB; 1.4 GB of the writable regions swapped out. A slot is 515 MB:
engine 234 MB, follower 266 MB pickled (J20270233): follower.hist 265.5 MB (a 1 ms w histogram of 120,001 int64 per stream and record
hour, 0.96 MB each, never freed: Follower.release_hours_before existed and was never called), engine.flow_store 102 MB, engine.flow 62 MB,
alarms 22 MB, bins 11 MB, a1_band 9 MB. FIX (small, V1.4): once an hour the shadow frees the follower's hours before the last whole one
(never one it may still read). Measured (smoke J20270251, a fresh V1.4 process WARM from the running service's slot): footprint 1,155 to
1,201 MB over 10 min (peak 1,915 MB at the restore) against the running V1_3_6's 2,675 MB after 4 days. NOT fixed (named): the day's
flow_store (about 100 MB pickled at day end) and the fork of a 500 MB checkpoint every minute; ram_alarm_mb stays 2048.

---- V1.2 and V1.3 text follows (true where V1.4 does not say otherwise) ----

# ARCHITECTURE: Live/live_layer V1.2 (LIVE4 helper for LIVE4, 31 Oct 2026; status: DRAFT)

Made from ARCHITECTURE_TEMPLATE_V1.md (87a291abad6aca53). The design of record: DESIGN_live_layer_V1_2.md (2fcc5759515badae, accepted by
LIVE4 with its rulings 1-4) and MAP_live_layer.md (63a78bd55f077482). V1.2 is the FIRST of three refactor editions of the live layer's own
code (V1.2 base, settings and readers; V1.3 the blocks; V1.4 engine, seal and shadow): it changes where the code sits and how it is
proven, NOT what the live layer computes. V1.1 (ARCHITECTURE.md.pre_HELPER_20261031T134500Z) described the home only; its text holds for
everything this edition does not touch (tree/, the home kit, settings, render, check, release, submit).

## 1. Identity
| field | value |
|---|---|
| tool | live_layer (`volat_release/Live/live_layer`) |
| version | V1.2 (CHANGELOG.md); parent V1.1 = RELEASE_LIVE_LIVE_LAYER_V1_1.json 4a84eca98e0dc02f |
| area | Live |
| owner seat | LIVE4 (code BUILD1/BUILD2 for LIVE4; tests TEST2, BUILD1; V1.2 built by a LIVE4 helper, merged and released by LIVE4) |
| reviewers | 1 for a same-output refactor, after the ship (SKILL s4); LIVE4 names them |
| status | DRAFT: built and proven in the workspace; not merged, not released, not installed |
| asked by | (as for news_class) |
| related | the recorder (Live/feed: FEED_ROOT), LAB1's lab days (bands), the UI's Live tab and LAB4's ties read lab_days_live |

V1.3 note (LIVE4 V72, 1 Nov 2026): adds the live export (ll_l4_export, layer L4; 5.2, 6.1, 7.2 below: the section 'V1.3 live export'). Everything else in this document stays as V1.2 describes it. Why: team/RESEARCH/plans/PLAN_LIVE_TRADING_LAYER_20261101.md.

## 2. Purpose and scope
### 2.1 The question it answers
The live values (PRICE, C0, A1, A01, A02, NAUTILUS, B1-B3 and their bands) on every 250 ms step, from the recorder's live files, sealed
each day into live lab days that LAB4 ties against LAB1's build (MAP s2, README.md).
### 2.2 What it does NOT do
| a reader might expect | done by |
|---|---|
| recording the exchange | Live/feed (the recorder) |
| building the lab days, the PCT tables | LAB1 (lab3), PCTMAKER |
| the tie live vs built | LAB4 |
| showing values | the UI seat |
### 2.3 Users
Unchanged since V1.1: LIVE4 (the service, `units`, `equal`), LAB4 and the UI (lab_days_live), the owner (installs).
### 2.4 Done means (this edition)
V1.2 does exactly what V1.1 does: `equal` EQUAL old vs new over the planted scenario (12.4), new twice EQUAL, cross-edition WARM EQUAL
both ways, verbatim 0 unexplained, the copies' check OK, units PASS on Python 3.11 and 3.13, mutants all killed, pyright 0 on the gate.

## 3. Requirements
### 3.1 Functional: unchanged (V1.1's behaviour); V1.2 adds no rule. The rules each V1.2 module holds and their tests: 12.1.
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | same values as V1.1 | every output byte-equal but the named fields (12.4) | `live_layer.sh equal`, `units` planted_run_twice_equal |
| N2 | step time, RAM | unchanged (no line of the step path changed but imports) | not re-measured here: the Mac job (13) |
| N5 | same output every time | byte-identical re-run | planted_run_twice_equal |
| N6 | a WARM install and the way back | a V1.1 slot starts V1.2 WARM and the reverse | cross-edition WARM (12.4), G2 |
### 3.3 Constraints: Python 3.11 on the Mac (every V1.2 test also run on 3.11 here); the recorder and the live layer come first.
### 3.4 Owner laws that apply
Never delete (twins, _moved_aside_V1_2); a behaviour change is its own edition (SKILL s1; D6); small fast tests; one definition per
quantity; nothing run from the dev tree.

### 3.5 The live rule (binding on every metric this layer produces)
"if a metric has a 5second cadence then every 5 seconds will have to be produced, same for 30 seconds, 1 minute"; "ideally all metrics should be computed under 100ms al together"; the hard ceiling, "in less than 1 second all of them".
| rule | what it requires | how it is tested |
|---|---|---|
| cadence | every metric at its research cadence in METRICS_V1 (5 s, 30 s, 60 s), never a slower batch | one row per tick per coin in the export; a missed tick is counted and named |
| on the tick | a value is published at its tick, known_at the real publish moment | known_at minus tick, per metric, p50, p99, max |
| speed | ALL metrics combined per tick under 100 ms, not 100 ms each; hard ceiling 1 s | total time per tick on the real load, with each producer's share of the 100 ms |
| equal to research | the producers' own value code, unchanged; each value equal to the sealed table on the same data, a difference named with its reason | replay of a sealed day; 24 h live against the next day's table |
Status at this writing: the rule is declared; the classification inputs do not meet it yet because they are not live; measurements in team/RESEARCH/plans/PLAN_LIVE_CLASSIFICATION_METRICS_20261102.md. Existing blocks (PRICE 3 s, A1 5 s, minutes) are to be measured against it too.

## 4. Context: unchanged since V1.1 (README.md 'What it holds').

## 5. Data: unchanged since V1.1 (README.md 'Data and settings'). No input, output, format or field changes; the one by-design change in an
output is the sealed parts' index.json `sources` text (D4).

## 6. Design
### 6.1 Layers (code/; calls go down only, guard S01; the layer table of DESIGN 3 as it stands after V1.2)
| layer | module (code/) | holds | from V1.1 |
|---|---|---|---|
| L0 base | ll_l0_base.py | US, BIN_US, sha16_file, day_start_us | price (US, BIN_US, sha16_file), roster_switch_v1 (day_start_us) |
| L1 settings | ll_l1_paths.py | every default folder of other teams' code (8), relative to code/ in V1.1's form | the 8 path lines of price, feed_v5, seal_v9, band_v1, alarms_v4, flow_v1, ind_v2 |
| L1 settings | ll_l1_settings.py | DEFAULTS, ENV_REQUIRED, ENV_ALLOWED, load_settings, roster | shadow_v18:126-130, 183-211 |
| L2 readers, pins | livelayer_v1_feed_v5.py (name kept, D2) | Follower, Part, feed_modules | feed_v5 (one path line) |
| L2 readers, pins | ll_l2_pins.py | PX3S_V2_SHA16, MAKE_PRICE_PAST_SHA16, load_rule, pins | price |
| L3 blocks | ll_l3_price.py | bin_of, bin_row, iface_value (+ the PRC.<name> the copies read, imported) | price |
| L3 blocks | ll_l3_roster.py | SwitchRoster, apply | roster_switch_v1 (the design's ll_l2_roster: L3, as it imports a1_v3) |
| L3 blocks | livelayer_v1_a1_v3 (D2), _alarms_v4, _ind_v2, _flow_v1, _band_v1 | V1.2 copies (V1.3 refactors them) | byte-equal but path lines |
| L4 stores, seal | ll_l4_catalog.py | SEAL_CODES, live_rows, seal_rows | catalog_v3 (its CLI stays in tree/, B2) |
| L4 stores, seal, engine | livelayer_v1_out_v3 (D2), _seal_v9, _engine_v16 | V1.2 copies (V1.4 refactors them) | byte-equal but path and import lines |
| L5 entry | livelayer_v1_shadow_v18.py (D1) | the service, the seal child, --downtime | V1.1's entry less the settings (ll_l1_settings) |
17 modules, 4,378 lines: 7 ll_ modules (278 lines) and 10 copies (tests/ll/copies_v1.py: 18 listed text changes in code/, 2 in the moved test).
### 6.2 Components
```
launchd com.volat.livelayer_shadow --> code/livelayer_v1_shadow_v18.py (sys.path[0] = code/) --> ll_l1_settings.load_settings, roster
   Shadow.step every 250 ms --> livelayer_v1_feed_v5.Follower.poll (FEED's reader, tree/) --> livelayer_v1_engine_v16.Engine.feed/advance
      Engine --> ll_l3_price (PRC) --> ll_l2_pins.load_rule (px3s_v2 by sha16, tree/) ; livelayer_v1_a1_v3 ; livelayer_v1_out_v3
             --> livelayer_alarms = code/livelayer_v1_alarms_v4.py (by path) --> SCOUT, c22 (tree/, pinned)
             --> livelayer_v1_ind_v2, _flow_v1 (producers by path, pinned) ; livelayer_v1_band_v1 --> lab3, PCTMAKER (tree/)
   every minute: fork --> slot A/B ; after 00:05: `python -B code/livelayer_v1_shadow_v18.py --seal ...` (cwd code/) --> seal_v9
   --> ll_l4_catalog, lab3.write (tree/) ; a newer PCT table: `python -B code/livelayer_v1_band_v1.py build ...` (the table child)
every default folder of other teams' code: code/ll_l1_paths.py (env first, unchanged)
```
### 6.3 The quantity register: unchanged (the quantities are V1.1's; their code moved): PRICE = ll_l3_price.bin_of + engine bin_row_t on
the rule px3s_v2 (ll_l2_pins); the rest in the copies (MAP s8, REGISTER.tsv).
### 6.4 Processes: unchanged (MAP s5); the seal child and the table child now start from code/ (G5, the scenario's LOADED).
### 6.5 Errors and refusals: unchanged (load_settings' refusals with V1.1's texts: S1; the pins: K2).
### 6.6 Speed and memory: no line of the step path changed (only module boundaries and imports): N2 is checked by the Mac job only.
### 6.7 Same output every time: unchanged; proven by planted_run_twice_equal.
### 6.8 Extension: REGISTER.tsv (15 rows, guard tests/test_register_v1.py); a new module: LL-R15.

### V1.3 live export
Module code/ll_l4_export.py (L4): Exporter (one writer, called once per step by the entry; never waits for a reader; a failed write is counted and its rows kept), read_rows (the reader's rule). Off unless the settings name export_dir. Finding rows: cursors over the stores (the Transport.delta pattern), walked only when a store's clock moved; metric rows and fires come by a tee on the alarms' drain (a closed hour is spilled in the same advance). File: <export_dir>/day=<D>/export_<HH>.tsv by write time; columns code, coin, as_of_us, known_at_us, value, stale, side, setting; key (code, coin, as_of_us, side, setting), first wins (a WARM start recomputes rows after its checkpoint, so a key may repeat). Extra numbers of a metric row are code.<key>; a fire is FIRE.<alarm> with value = side, known at compute_us, and FIRE.<alarm>.<number>. Not exported yet: bands (open, waits the UI contract).

## 7. Interfaces
### 7.1 The one command: V1.1's, plus `equal <settings> <old edition folder>` (12.4); `units` adds the V1.2 suites (12.1-12.3) and runs
TEST2's L-T suites on code/'s engine and alarms (LIVELAYER_ENGINE, LIVELAYER_ALARMS = code/). The service: `code/livelayer_v1_shadow_v18.py
--settings <json>`, WorkingDirectory code/ (render_v1.py); argv unchanged (D1).
### 7.2 Files other tools read: unchanged; index.json `sources` names the V1.2 files (D4).

## 8. Implementation
### 8.1 Runtime: Python 3.11 (Mac), numpy, pyarrow (and pandas, scipy for the producers); pyright 1.1.414, Python 3.11: run 1 (the gate:
the ll_ modules; the copies' own diagnostics in pyrightconfig.json "ignore") 0 errors; run 2 (counted, nothing ignored) 89 errors, all
in the copies' V1.1 text (docs/receipts/PYRIGHT_code.txt; their editions type them).
### 8.2 Code rules: no machine path in code but PATH_ALLOW's (4 rows added for code/ and tests/ll/); -B always; ll_ modules: one import
style (S04: no sys.path, no load by path but ll_l2_pins); the copies keep V1.1's (each inserts its folder: code/; the engine loads the
alarms by path) until their editions.
### 8.3 Copies: tree/ unchanged (VENDOR.tsv 240 rows, PATCHES_V1.json). tree/team/LIVELAYER keeps every V1.1 file: each is the source a
code/ copy is checked against (S08), or read by a V1.1 suite, or by the catalog CLI (B2).

## 9. Where everything is placed
```
live_layer/
  live_layer.sh  README.md SCOPE.md ARCHITECTURE.md REQUIREMENTS.md CHANGELOG.md TOOL_CHECKLIST.md REGISTER.tsv MERGE_NOTES_V1_2.md
  VENDOR_PLAN.tsv VENDOR.tsv PATCHES_V1.json PATH_ALLOW.tsv pyrightconfig.json pytest.ini RELEASE_LIVE_LIVE_LAYER_V1_1.json
  code/          the live layer's own code by layer (6.1): 7 ll_ modules, 3 kept names (D2), the entry (D1), 6 V1.2 copies
  tests/         test_live_layer_home_v1.py, test_home_kit_v1.py, test_register_v1.py
  tests/ll/      copies_v1.py (the copies' one table), kit_v1.py + kit/loaded_hook/ (the planted world, the children's module guard),
                 equality_scenario_v1.py, equality_gate_v1.py, verbatim_v1.py, run_mutants_v1.py, pyright_receipt_v1.py,
                 test_structure_v1.py, test_ll_modules_v1.py, test_gaps_v1.py, test_livelayer_v1_feed_v5.py (moved)
  docs/receipts/ PYRIGHT_code.txt
  bin/  settings/  tree/  .twins/  _moved_aside_V1_2/   (as V1.1; the twins of this edition's edits sit beside each file: *.pre_HELPER_*)
```

## 10. Settings: unchanged (SETTINGS_EXAMPLE.env). `units` and `equal` put the scenario's fixed folder in the run folder (LL_EQ_BASE).

## 11. Running it on the Mac: unchanged; `submit units` declares 30 minutes: units now adds about 3 minutes (the workspace measure, 12).

## 12. Tests (small, planted, seconds; run by `units`; every V1.2 suite also passes on Python 3.11)
### 12.1 Unit tests per layer (tests/ll/test_ll_modules_v1.py, 29; each rule, and V1.1's own code beside it where V1.1 had it)
| layer | tests | planted data |
|---|---|---|
| L0 | B1-B2 | a 3 MB file across the 1 MB chunk, an empty one; days |
| L1 | P1-P10 (each path default = V1.1's line evaluated at V1.1's place, exists; the env still first), S1-S4 (every refusal = V1.1's text) | env folders, a roster csv |
| L2 | K1-K3, moved feed test (11, on code/) | a changed rule file; the recorder's planted files |
| L3 | R1-R4 (= V1.1 price.bin_row = engine.bin_row_t), W1-W2 (= V1.1) | trades with twins and amount 0; two roster folders |
| L4 | C1-C2 (= V1.1 catalog_v3), O1 (REASONS: one tuple) | planted blocks |
| L5 | tests/ll/test_gaps_v1.py G1 (the installed entry as a process: COLD, forked checkpoints, status, stop; WARM; planned downtime; refusals), G2/G2b, G4, G5, G6, G7 (10) | a planted world and the recorder's files of the last seconds |
### 12.2 Proof of meaning: every moved function is run against V1.1's own text on the same planted inputs (test_ll_modules_v1); the
scenario's outputs equal V1.1's (12.4); a real day re-sealed by both editions is the Mac's job (DESIGN 5.5).
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| S01-S06, S09 | layers down only, one definition (ll_), nothing unused, one import style, names (ll_, D1, D2, named copies), every module placed, the checkpoint names and VERSION strings (D2, D3) | tests/ll/test_structure_v1.py (10, S10: no byte code in the home) |
| S07 | pyright 0 on the gate, receipt of this code/ | docs/receipts/PYRIGHT_code.txt (sha16 per module) |
| S08 | each copy = its V1.1 file (release sha16) with exactly the listed texts changed | tests/ll/copies_v1.py --check |
| register | every file and file:name REGISTER.tsv names exists | tests/test_register_v1.py (fails on a planted wrong name) |
| mutants | 27 planted faults on code/, each killed by a behaviour suite (never by S07/S08), control green | tests/ll/run_mutants_v1.py |
| paths, isolation, home | as V1.1 | path_scan (74 allowed lines), units ISOLATION, home_v1 check |
### 12.4 Change and refactor gate (`live_layer.sh equal <settings> <old edition>`)
The scenario (tests/ll/equality_scenario_v1.py, about 30 s): one process, no network; the home copied to one fixed folder; planted feed X,
Y, Z (a GAP mark, 3 NA rows, late rows across the keep's edge and beyond it, a twin, a 30 s stall, a 16 min liquidation silence, bursts),
Z in the A1 roster from the planted Monday, a BUILT lab-day root with a PCT24 table and a newer one at 00:02; fixed clocks and
PYTHONHASHSEED=0; COLD 23:50, the kill and WARM 23:58:10, the seal child after 00:05, the table child, the end 00:20; every child waited for
and every slot's file time set to its step instant. The gate (tests/ll/equality_gate_v1.py): byte-equal but index.json built_utc (a UTC
time) and sources (each side's own code files, D4; the pins and rosters equal), the seal child's pid in the logs, RUN.json's edition, and
LOADED (each LIVELAYER module from its edition's folder, R2; other teams' modules equal). Results in the workspace (MERGE_NOTES_V1_2.md):
| run | result |
|---|---|
| V1.1 vs V1.2 | EQUAL PASS: 807 files, 794 byte-identical, 13 by a named rule, 0 differences |
| V1.2 twice | EQUAL PASS: 807 files, 0 differences |
| V1.2 WARM from V1.1's 23:58:10 slot vs V1.2 | EQUAL PASS (cross): 801 files, 0 differences |
| V1.1 WARM from V1.2's slot vs V1.1 | EQUAL PASS (cross): 801 files, 0 differences |
| gate --teeth | 13 planted cases judged right |
| gate --teeth-code | KEEP_BINS 199, TSIL_US 959 s, ind+flow after the dedupe: NOT EQUAL; the design's ind/flow swap: EQUAL, named EQUIVALENT (the blocks share no state and neither writes the row) |
| verbatim | 24 moved as they were, 24 new or changed listed, 0 unexplained; copies 11, 20 listed changes |
### 12.5 Performance: not measured here (N2): the release job on the Mac.

## 13. Release and install: V1.1's steps (README.md, PROTOCOL_LIVE_V1). This edition: LIVE4 merges (MERGE_NOTES_V1_2.md), `release
LIVE_LIVE_LAYER_V1_2`, one Mac job from the held install (units, equal vs the V1.1 install, a real day re-sealed by both into test roots:
cmp_parts_v2 EQUAL, DESIGN 5.5), then the switch outside 00:00-00:30 UTC (R3), INSTALL and WAY-BACK lines in separate files.

## 14. Operations: unchanged.
## 15. Safety: unchanged; nothing was deleted (twins beside every edited file; the scenario moves an old fixed folder aside).
## 16. Documents: README.md, SCOPE.md (unchanged but the home's files), this file, CHANGELOG.md, REGISTER.tsv, MERGE_NOTES_V1_2.md.

## 17. Decisions
| id | decision | why | ruling |
|---|---|---|---|
| D1 | the entry keeps its name, argv and folder role (code/) | the plist, the seal child (`-B <entry> --seal`, cwd = its folder), the runbook | DESIGN D1 |
| D2 | livelayer_v1_a1_v3, _out_v3, _feed_v5 keep their names (no ll_ module for feed: LIVE4 ruling 2 over the design's ll_l2_feed) | pickles store module.class | LIVE4 ruling 2 |
| D3 | VERSION strings unchanged | SLOTS_OK, restore, seal_child, STATE_OK compare them | LIVE4 ruling 2 |
| D4 | the seal's sources name the V1.2 files (engine CODE_FILES: ll_l0_base, ll_l1_paths, ll_l2_pins, ll_l3_price, ll_l4_catalog in place of price, catalog_v3) | it must say what ran; parts' sha16 leave index.json out | DESIGN D4 |
| D5 | the order of calls kept | values depend on it (the gate's tooth fanout_after_dedupe) | DESIGN D5 |
| D6 | no bug fixes (B1-B8 stay) | a behaviour change is its own edition | DESIGN D6 |
| D7 | the other 10 chain files copied into code/ with only path and import lines changed, from one table (tests/ll/copies_v1.py) that builds them and checks them (S08) | a module left in tree/ would import its tree/ neighbours (DESIGN 2) | LIVE4 ruling 1 |
| D8 | the roster switch is ll_l3_roster (design: ll_l2_roster) | it imports livelayer_v1_a1_v3 (L3): L2 would import upward (S01) | helper; for LIVE4 |
| D9 | ll_l1_paths writes each default in V1.1's form (this file's folder and '..' parts) | the NAUTILUS cache check compares a non-normalised path (B8): the same form keeps V1.1's behaviour | helper |
| D10 | the copies' pyright diagnostics are in the config's "ignore" (counted in the receipt, 89) | typing them changes their text: V1.3, V1.4 | helper; for LIVE4 |
| D11 | the catalog CLI (COLS, text, texts, main) stays in tree/'s catalog_v3 | it builds from engine_v7 + seal_v2 (B2): moving it to code/ would need tree/ on its path (R2) | helper |

## 18. Words used
| word | means |
|---|---|
| copy (V1.2) | a chain file in code/ that is V1.1's file with only the texts listed in tests/ll/copies_v1.py changed |
| edition | V1.1 (tree/team/LIVELAYER/) or V1.2 (code/): the code the service runs |
| slot | shadow_ckpt_A.pkl / _B.pkl: the minute checkpoint (engine, follower, transport list) |
| cross-edition WARM | a shadow of one edition started from the other edition's slot (the install, the way back) |

## 19. Risks, open questions, what to revisit
| item | kind | guard / next |
|---|---|---|
| R1 a class name inside the checkpoints changes: COLD install or an unreadable way back | risk | D2, G2 (names = V1.1's), cross-edition WARM EQUAL both ways |
| R2 old same-named copies in tree/ imported (each module puts its folder first) | risk | LOADED per side in the gate (+ tooth new_loads_a_tree_copy); every test asserts its subject's file; the scenario restores sys.path after the kit |
| R3 an install near 00:00-00:30 UTC: a day sealed by V1.1 and again by V1.2 differs in sources, lab3 moves the part aside and writes it again | risk | install outside that window (LIVE4 ruling 3: in the install lines) |
| R4 the path defaults the service still uses (cards, B1-B3, NAUTILUS, price maker, PCTMAKER) come from code/'s place | risk | ll_l1_paths, P1-P9, G7, the scenario (the service's env only) |
| R5 the table child runs band_v1 by its path | risk | G5, the scenario's children/LOADED_band_child.tsv |
| R6 units are slow (engine_v16_flow minutes) | revisit | a small fast replacement, later |
| R7 macOS-only checks (shadow_v17 S8) fail in the VM | risk | units on the Mac in the release job |
| R8 a WARM install restores the checkpoint's coin list, not the new roster | risk | named in the runbook; B1 blocks add_coin |
| R9 (new) with a1_roster_switch set, the slot holds ll_l3_roster.SwitchRoster (V1.1: livelayer_v1_roster_switch_v1): such a slot is not readable across V1.1/V1.2 (COLD) | risk | G2b: the live settings set no switch; install with no switch set, or keep the old name (LIVE4) |
| R10 (new) the tree/ suites still test V1.1's files there, not code/ | revisit | they are the older editions' tests; V1.3/V1.4 move each block's tests to tests/ll as they refactor it |
| install timing (ruling 4) | question | LIVE4's |
| B1 Engine.add_coin with ind on: KeyError at the next minute end | bug, kept (D6) | G4 names it |
| B2 catalog_v3's CLI builds from engine_v7 + seal_v2 | bug, kept | D11 |
| B3 shadow_v18's docstring says NOT INSTALLED, its USE line shadow_v17 | docs, kept | G1d reads the USE line as it is |
| B4 seal_v9's default CODE_FILES names absent v2 files | dead default, kept | the engine always sets code_files |
| B5 REASONS twice, sha16 four times | merged for V1.2's scope: REASONS one (out_v3), sha16_file one in ll_; alarms/flow/ind keep sha16 until V1.3 | S02 NAMED_TWICE |
| B6 shadow_v17 S8 needs macOS | platform | R7 |
| B7 a stale .pyc in the home was read by -B | found by MAP, moved aside | guard idea kept: home_v1 check to refuse __pycache__ |
| B8 (new) ind_v2.load_producer's cache check compares __file__ (as given) with abspath(path): with V1.1's '..' default it never hits, the producer module is loaded again at each block start | finding, kept (D9 keeps the same form) | a later edition (normalise both) |

## 20. Release checklist (ticked in TOOL_CHECKLIST.md by LIVE4 at the release)
- [x] sections filled or 'unchanged' with where; facts sourced (MERGE_NOTES_V1_2.md)
- [x] units suites of V1.2 pass on 3.11 and 3.13 (workspace); guards, mutants all killed
- [x] EQUAL old vs new, twice, cross both ways (workspace)
- [ ] the Mac job (units from the held install, equal vs V1.1's install, a real day re-sealed by both: DESIGN 5.5)
- [ ] 1 review after the ship; release json; GitHub; the owner commits
