# REVIEW_PACKAGE_V1_4_1: Live/live_layer V1.4.1, the edition that ships (V1.4 + seed days + every REVIEW_V1_4_R1 fix) (LIVE4_LL for LIVE4, 6 Nov 2026)

Status: DRAFT in the work copy team/LIVE4/wip/LIVE_LAYER_V1_4_1 (cp -Rp of the V1_4 dev home). Not released, not installed; the service
runs V1_3_6; the V1_4 dev home was not changed. Review answered: REVIEW_V1_4_R1.md 808f9d6c52e3a925 (LIVE4_REVIEW, HOLD: M1-M3, A1-A11).
Receipts: team/LIVE4/loop/LIVE_CHANGE/trials/T5_LIVE_LAYER_INDEPENDENT/J<n>/ (scripts/ beside them); runner logs
orch1_20260817/runner/Q_*/logs/<n>_*.log.

## 1. Verdict of the builder
READY TO RELEASE (V1.4.1 = V1.4 + 31 seed days in an OWN store + every REVIEW_V1_4_R1 item; no new review round). Every R1 item has a fix, a test that fails on V1_4
a mutant that is KILLED (section 2); units PASS (J20270418, final, with the stores: 52 suites rc 0, mutants 77 of 77 KILLED with the control green, G1 3/3 on the TEST store, ISOLATION OK, 863 s, max RSS 7.9 GB); equal against V1_3_6 and V1_4: value parts byte-equal, every difference named,
cross install EQUAL PASS (section 5); the real table builds all 28 codes OWN from the first night (B1-B3 14-day rows = research, 2,283 of
2,283 for windows 14 and 30 with 31 seed days); the real-feed smoke CLEAN, final (J20270324, 22:42Z-00:20Z across midnight, real feed, sandbox-exec with every OUTSIDE folder unreadable, the open audit on every python process, children included): strict render accepted; WARM from the running service's V1_3_6 slot (53 s); the kit table child built 20261105 and, after midnight, 20261106, all 28 codes own; the kit seal child SEALED 20261106 with FLOW_LIVE and BAND_LIVE; STATUS band_newest_day/band_table_day 20261105, then 20261106; opens under OUTSIDE roots 0, PermissionError 0, Traceback 0, ALARM RAM 0; footprint max 1,203 MB, compute p99 max 0.31 s, steps over 1 s: 1 (the midnight minute); named: the SEALED line is printed twice (the kit's and the shadow's). Not released; LIVE4 releases after review, never 23:50-00:40Z.

## 2. Fixes table: every REVIEW_V1_4_R1 item
| R1 | what was wrong | fix (where) | test (fails on V1_4) | mutant (KILLED) |
|---|---|---|---|---|
| M1 | bands from the fixed 5 Nov seed for up to 16 days | seed DAYS: history/days/ = research BASE.A1/B1/B2/B3 of 7 Oct-5 Nov, the 28 live codes, copied ONCE (bin/seed_days_v1.py; 308.5 MB; SEED_DAYS_MANIFEST.tsv 6aee41cba36db185; 0 machine paths; 348 block files of 3 days byte-equal to research, 84 readings equal); the child reads own rows first, else the seed DAY of that day (ll_l4_bandtable.own_or_seed); after the seed days a hole carries the newest own rows (V41-R4) | D1-D3 (test_v14_independent_v1), C1 | v141_seed_first, v141_empty_own_taken, v141_seed_days_ignored, v141r1_no_carry |
| M2 | ALARM BANDS and band_table_day saw only the table key | every table names each metric's data day (info day_of, carried); STATUS ends 'band_newest_day=N; band_table_day=O' (O = oldest data day used); ALARM BANDS on O after 03:00Z, once an hour, naming the metrics of day O; band() names the metric's day (OwnBands.oldest_day/newest_day; shadow status copies rows) | C2 (the 8 Nov example), C1, B6 | v141r1_oldest_is_newest, v141r1_status_newest, v141r1_alarm_every_minute, v141r1_band_day_seed, v14_status_no_table_day |
| M3 | no real-feed midnight proof of the children | planted midnight test of the table child with seed days on the kit (C3); real-feed smoke of V1.4.1 across midnight (J20270324), sandbox with every OUTSIDE folder unreadable, open audit on every python process | C3 | v141r1_child_waited, v14_child_waited |
| A1a | a1_roster_switch.dir had no kind | KINDS 'a1_roster_switch.dir': RELEASE (ll_l1_inputs) | K1 | v141r1_switch_no_kind |
| A1b | LIVE/OWN only against a deny list | ALLOW lists: settings LIVE_ROOTS, OWN_ROOTS (render live_roots, own_roots); the kit's classify (longest root wins, this home RELEASE): a path in no allowed root is refused | K2 | v141r1_allow_off |
| A1c | empty OUTSIDE_ROOTS ran loose | strict by default (NO_OUTSIDE_ROOTS, NO_LIVE_ROOTS, NO_OWN_ROOTS); a test opts out only by name: Shadow(strict=False), the entry with LIVELAYER_TEST_WORLD=1 (render drops that name) | K3, I5, I6 | v141r1_not_strict, v14_start_unchecked |
| A1d | code defaults outside | a1_v3 ROSTER_DIR_DEFAULT None, a live Roster without a folder refused; band_v1 ROOT '' (no LIVELAYER_LAB_DAYS) | K5 | v141r1_roster_default |
| A2 | one missing own day = 14 days of the 5 Nov seed | carry the newest earlier table's rows of that metric with their day (merge, prev_tables, <file>.arrow day_of); the seed only when no table holds it; alarmed by M2 | C1 | v141r1_no_carry |
| A3 | B1-B3 own path not proven; exact_k False | planted B1 with a MARKET owner (scope market) and coin owners (scope coin) in one part = pct_maker.pct24_rows (C4); real: the real own table of 20261105 (lab_days_live + the seed days; 26 of 26 B codes OWN) against research's PCT24 of 20261105, both lean: window 14, 2,283 of 2,283 rows EQUAL; window 30, every row differs because T-30 = 6 Oct is not in the seed days (own 'NOT_FILLED', research 'CUTS'; J20270323, J20270335 b_equal.txt): the 30-day window is the fallback only, named in open item 2; FLOW_LIVE exact_k from the research catalog (lab3.write.load_catalog; B1.S01, S02, S10, S11 True) | C4, C5 | v141r1_exact_k_false |
| A4 | child cost not measured at full size | the real table child at full size (28 codes; 13 own and 30 seed days): 34.9 s, max RSS 1.77 GB, peak footprint 1.03 GB (J20270323; J20270271: 45.0 s, 2.2 GB, 1.1 GB); beside a service of 1.1-2.7 GB footprint it stays under the 4 GB the runner gives a job, once a day; nice 10 + taskpolicy -b, a fresh process (kit SpawnTask), never waited on: the step only calls check() | C3, B3 | v141r1_child_waited |
| A5 | rule files unpinned | PCT_RULE_PINS + pct_rule_v2.py 4991e0b5145a3b5c, lab3/days.py d394a80cc0c896db; PCT_DATA_PINS: the 8 registers Rules() opens (found by an audit hook; = PCT_V1_4 bytes); a changed file refuses the child by name | P1, B8 | v141r1_registers_unpinned |
| A6 | seal_flow outside any try | engine seal: try; FLOW_LIVE 'FAILED <type>: <text>' in the SEALED line, traceback in the child log; PRICE, A1, LATE, METRICS_LIVE, ALARM_LIVE, IND_LIVE still written | A6, S3 | v141r1_seal_unguarded, v14_flow_after_a1 |
| A7 | G1 left out | G1-G3 back in units on research day 20261104 copied once (tests/ll/fixtures/g1_lab_days: PCT, BASE.A1, BASE.B1, BAND.BASE.A1, BAND.BASE.B1 whole + the index.json of the 1,128 input parts the PCT names (lab3 tb._check_inputs); 45.6 MB; G1_FIXTURE_MANIFEST.tsv). Day 20261021 was refused: its PCT names 144 input parts the research store no longer holds | G1 3/3 | (the suite's own --mutant table_d_minus_1) |
| A8 | WARM from a SwitchRoster slot crashed | the settings' folder goes to the switch's old roster (getattr; shadow copies row) | W1 | v141r1_switch_warm |
| A9 | docs not true | engine_v16 docstring and _band, band_v1 module docstring, ll_l4_seal_flow example (B1.S03), ARCHITECTURE 2.4 (V1.4 true only from 22 Nov; V1.4.1 from the first night), REGISTER LL-R18 (LIVE4 makes the A1 roster edition from the layer 0 roster folder) | doc gate, register guard | - |
| A10 | a second guard and a third/fourth child pattern | the guard is ll_l1_inputs on the live kit's lk_l1_settings (classify, admit, under, norm); the seal child and the table child are lk_l4_child.SpawnTask; band_v1's dead table_day/load/prefetch/child entry removed; the kit V1.0.1 vendored (RELEASE_LIVE_LIVE_KIT_V1_0_1.json 9172617d4da857be; lk_l0_proc 41b98da44035cfe9, lk_l1_settings 11552fe3155dfa3a, lk_l4_child a408fecfa849d706) and pinned (ll_l1_paths.KIT_PINS, VENDOR.tsv) | K4, K5, G5, B3, B5 | v141r1_kit_unpinned, v14_child_retried_forever |
| A11 | Follower.cols grew | release_hours_before frees the cols of freed parts (feed_v5 copies row) | F2 | v141r1_cols_kept |
| NAUTILUS | stale-NaN rows not named | named: NAUTILUS.S01, S02 and S09 rows with stale=1 in the export of 20261106 are all empty (value NaN): hour 06 45, 12 63, 18 24, 20 135, 21 204 rows (of 15,120 a hour), coins KAS, BSV, PRL at 21Z; the producer's rule (prod_NAUTILUS_v4 M:r18 candle reason first, STALE_REASONS from C13: the 1-minute candle had no trades, a thin coin), as the B1-B3 stale rows (REVIEW_PACKAGE_V1_4.md 10): no value is ever marked stale | - | - |
Also found by the R1 tests: the test kit (kit_v1.load_kit) left tree/'s livelayer_v1_feed_v5 in sys.modules, so in-process shadow tests ran
the V1.1 tree feed, not code/'s copy; it now drops such a module (the service's code/ copy is under test, as in production).

## 3. Files (sha16, work copy; V1_4 dev home sha16 beside)
| file | sha16 (V1.4.1) | V1_4 dev home |
|---|---|---|
| code/ll_l0_base.py | 7b89d5642effc66c | e1a8bfd4c48c0e41 |
| code/ll_l1_inputs.py | 2803d7a02cfb718e | 35b6deb29f3c207f |
| code/ll_l1_paths.py | 60430cd7f41c6e9b | 60432bfa5d0c9a47 |
| code/ll_l1_settings.py | f76fe83bd586c4df | 6b999ce2b678233b |
| code/ll_l2_pins.py | 51bbc8350b4d400a | 5f54d3c151c90f8c |
| code/ll_l4_bandtable.py | db5886cf6b285d18 | 811e23abfed1ae34 |
| code/ll_l4_seal_flow.py | 34c6ddb5352c7a4d | a92fbb6673e6205f |
| code/livelayer_v1_shadow_v18.py | 05af3c1d697180c4 | d339309f59a098c5 |
| code/livelayer_v1_engine_v16.py | 0978af12ad1d8f81 | 2772928bc5be5672 |
| code/livelayer_v1_band_v1.py | f77dd60eb8a3a391 | 3d867645cc52829b |
| code/livelayer_v1_a1_v3.py | 69e27c5b86c4b254 | 7af5225cf5ef4f1f |
| code/livelayer_v1_feed_v5.py | e469e0c8bc9ed144 | f7cfae0ec5595e83 |
| bin/seed_days_v1.py | 707324b39b7a785b | new |
| bin/g1_fixture_v1.py | 559b0d3f6850901a | new |
| bin/render_v1.py | 488499a5268813b5 | 586bafa2e49bbdb5 |
| live_layer.sh | c89bc620655c53e6 | f1abfaa1ab4d3e3c |
| tree/team/LIVE4/homes/live_kit/code/lk_l0_proc.py | 41b98da44035cfe9 | new |
| tree/team/LIVE4/homes/live_kit/code/lk_l1_settings.py | 11552fe3155dfa3a | new |
| tree/team/LIVE4/homes/live_kit/code/lk_l4_child.py | a408fecfa849d706 | new |
| tests/ll/test_v141_r1_v1.py | ccb22c60c3dd4252 | new |
| tests/ll/test_v14_independent_v1.py | dd5a6ba338247501 | 01c06443efaf06f5 |
| tests/ll/run_mutants_v1.py | 49039c1a5f6ac645 | 8b6652c3b4b36dc4 |
| tests/ll/copies_v1.py | 97b04866fbf0e6c8 | c7551d0558e5554d |
| tests/ll/kit_v1.py | 6c83494b9d38714a | 856eff09d642957b |
| tests/ll/equality_scenario_v1.py | 21839864eaa4eba6 | edfcae1f87a4b28c |
| tests/ll/equality_gate_v1.py | 2a44f636e4a32ac9 | a73850a9d36cb27a |
| tests/ll/test_gaps_v1.py | f0a1cd83177ff61a | d94a94411569f76a |
| tests/ll/test_structure_v1.py | b81a6f2b37d2e5c4 | d7a2c1bc91618e68 |
| tests/ll/test_ll_modules_v1.py | 8b278fa2dba64621 | 0ff23dbb9d9a799e |
| tests/test_live_layer_home_v1.py | d59c49cee95453a0 | 5c8bc9b848c6dd34 |
| tests/ll/G1_FIXTURE_MANIFEST.tsv | a6d7de960c10a6b9 | new |
| history/SEED_DAYS_MANIFEST.tsv | 59382061449efcde | new |
| history/HISTORY_MANIFEST.tsv | 7821d1e4be86fa4a | a293b559dfb5064e |
| settings/SETTINGS_MAC_MINI.env | b0fdb7244cb1cbca | 33cf678f5854f815 |
| settings/SETTINGS_EXAMPLE.env | 9927d3f847a788a1 | 1430f7e09f0ad5e1 |
| VENDOR.tsv | a76bf95264fc2508 | fd846a4347c73d68 |
| VENDOR_PLAN.tsv | 59f5acdffeda59fe | e5e8565e3c2201b3 |
| PATH_ALLOW.tsv | f106f50a98bd1513 | ef77f0aaf1cc64c4 |
| docs/receipts/PYRIGHT_code.txt | 9ea337c17e626f57 | 27571964dc86bf07 |
| ARCHITECTURE.md | 1491b53949a97254 | 918123b314a9809a |
| CHANGELOG.md | 1e0a852568dec4e9 | 705825e8cd33f997 |
| README.md | 394d293bff316f95 | 4fecfdee4536e136 |
| REGISTER.tsv | d0efa446ea06089c | b7f1b3bbb6c75453 |
| DATA_DICTIONARY.tsv | 1d0cee9406d8da66 | 745c80625a9b93c4 |
| TOOL.json | 337a0b767c276c46 | 5162bcd8e3ae7b10 |
| TOOL_CARD.md | 3e25550ded34954c | 382af9e540fbbddb |
| SCOPE.md | 50f43f7c3eb7bd74 | 3aec83e1ad07a1a6 |
Not in the release (LIVE4 judge 23:4xZ): the seed DAYS (OWN store SEED_DAYS, 3,845 files, manifest history/SEED_DAYS_MANIFEST.tsv) and the G1 fixture (TEST store TEST_FIXTURES/g1, 1,427 files, manifest tests/ll/G1_FIXTURE_MANIFEST.tsv); the copies in code/ are their V1.1 sources with the listed changes (tests/ll/copies_v1.py: 59; COPIES OK).

## 4. Tests and job receipts
| job | what | result |
|---|---|---|
| J20270271 | the first seed copy; V1.4.1 seed tests; the real table of 20261105 | 308.5 MB copied (that copy wrote machine paths: moved out of the home); D1-D3 failed on a test planting error (reference planted as BASE.A1, pct_maker reads BASE), fixed; V1_4 copy 21/26; real table: 28 of 28 codes OWN, seed [], 45.0 s, peak footprint 1.1 GB, max RSS 2.2 GB |
| J20270274 | the seed copy again (fixed tool); tests; units; equal vs the V1_4 dev home | 3,721 files, 0 naming a machine path, SEED_DAYS_MANIFEST 6aee41cba36db185; V1.4.1 tests 26/26, V1_4 copy 21/26; units: every suite rc 0 but the path scan (the first copy, moved out), mutants 57/57 KILLED; equal: ISOLATION FAILED only because the old home is under ${HOME_DIR}/dev (see J20270326) |
| J20270293 | R1 tests first | W 12/14 (K5 test text, F2: the test kit left tree/'s feed in sys.modules: both fixed), V1_4 copy 0/14; structure S01 (an L1 to L2 import: load_kit moved to ll_l1_paths) |
| J20270313 | R1 tests, mutants | R1 14/14, v14 26/26, modules 29/29; 16 R1 mutants KILLED; 10 V1.4 mutants PATCH_MISSED (code moved), re-pointed; gaps G1a/G1c/G2/G5 (entry strict, old child) fixed; G1 fixture of 20261021 refused (its PCT names 144 input parts the research store lacks): re-copied from 20261104 |
| J20270316 | R1 tests, gaps, G1, mutants | R1 14/14, v14 26/26, modules 29/29, gaps 10/10, G1-G3 3/3 on the fixture, mutants 74/74 KILLED, control green; structure 9/10 (S07 receipt: remade, 0 errors) |
| J20270323 | final: tests on W and on a V1_4 copy, units, equal vs V1_3_6 and V1_4, the real table, B vs research | R1 tests 14/14 on W, 0/14 on a V1_4 copy; v14 26/26 on W, 12/26 on V1_4; units: mutants 74/74 KILLED, control green, ISOLATION OK, every suite rc 0 but 4 (path scan, home render test, register R6, twice-equal on the kit pid/lock: fixed, J20270325); equal vs V1_3_6: 5.2; equal vs the dev home: ISOLATION FAILED by design of the check (that home is under ${HOME_DIR}/dev), J20270329 is the clean run; real table: 34.9 s, 1.77 GB max RSS, 28/28 own; B1-B3: window 14 2,283/2,283 equal |
| J20270324 | real-feed smoke across midnight to 00:20Z (sandbox, OUTSIDE unreadable, audit on every python process incl. children) | CLEAN, final (J20270324, 22:42Z-00:20Z across midnight, real feed, sandbox-exec with every OUTSIDE folder unreadable, the open audit on every python process, children included): strict render accepted; WARM from the running service's V1_3_6 slot (53 s); the kit table child built 20261105 and, after midnight, 20261106, all 28 codes own; the kit seal child SEALED 20261106 with FLOW_LIVE and BAND_LIVE; STATUS band_newest_day/band_table_day 20261105, then 20261106; opens under OUTSIDE roots 0, PermissionError 0, Traceback 0, ALARM RAM 0; footprint max 1,203 MB, compute p99 max 0.31 s, steps over 1 s: 1 (the midnight minute); named: the SEALED line is printed twice (the kit's and the shadow's) |
| J20270325 | units again (path scan, register R6, home render test, the gate rule for kit pid/lock) | every suite rc 0 (path scan OK, home tests PASS, register 4/4, structure 10/10, twice-equal PASS, G1 3/3, ISOLATION OK) but mutants 73/74: v141r1_child_waited survived once (the planted child ended inside C3's 2 s bound); C3 now asserts the child is still running when prefetch returns |
| J20270342 | R1 tests and mutants after the C3 change | R1 14/14; mutants 74/74 KILLED, control green |
| J20270344 | units, clean (before the stores change) | UNITS PASS: 52 suites rc 0, mutants 74/74 KILLED, control green, ISOLATION OK, 828 s, max RSS 7.5 GB (run folder live_layer_units_20261106T231620Z) |
| J20270335 | the B window-30 sample | own NOT_FILLED, research CUTS (T-30 = 6 Oct not in the seed days) |
| J20270405 | 31-day seed copy and G1 into TEST stores, tests, real table + B 14/30-day vs research, start store check, units, equal vs V1_3_6 and a V1_4 copy | stores and A3 in section 7; units FAIL only on test I1 (the kind set lacked seed_days: fixed) and 2 R1 mutants whose text moved (re-pointed); equal: as 5.1/5.2 plus the slots' bands_seed_days |
| J20270418 | units, final (the receipt of this package; TEST_FIXTURES = the J20270405 test store) | UNITS PASS: 52 suites rc 0, mutants 77/77 KILLED, control green, G1 3/3 on the TEST store, ISOLATION OK, 863 s, max RSS 7.9 GB (run folder live_layer_units_20261107T004905Z) |
| J20270326, J20270329 | equal vs a copy of V1_4 in the OUT scratch (isolation holds) | J20270326 (old gate): cross install failed only on the kit pid/lock; J20270329 (gate rule added): ISOLATION OK, teeth PASS, cross install EQUAL PASS, way back EQUAL PASS, main: 23 named differences (5.1), value parts byte-equal |

## 5. equal: every difference named
### 5.1 against V1_4 (a copy of the dev home in the OUT scratch: J20270329; run folder live_layer_equal_20261106T225240Z)
Every value part of the planted day (PRICE, A1, LATE, METRICS_LIVE, ALARM_LIVE, IND_LIVE, BAND_LIVE) is byte-equal (index.json built_utc
and sources by the D4 rule). Cross install (V1.4.1 WARM from a V1_4 slot) EQUAL PASS; way back (V1_4 WARM from a V1.4.1 slot) EQUAL PASS.
| difference | count | reason (R1 item) |
|---|---|---|
| world/out/day=20261025/FLOW_LIVE/B1.S01, B1.S02, B1.S10, B1.S11 .k.lz4 (new) and FLOW_LIVE/index.json | 5 | exact_k as the research catalog: known_at stored for those 4 codes (A3) |
| world/pct_cache: PCT_OWN_<old key> .pkl/.json/.log (old) vs PCT_OWN_<new key> .pkl/.pkl.arrow/.pkl.json (new) | 6 | the table key gains 'v141'; the merged rows with day_of kept for the carry (M1, A2); the child's log is the kit's try log |
| world/pct_cache/bands_<key>.pid, .try1.log, .try1.log.rc, .try1.log.rc.lock; world/state/seal/seal_<D>.pid, .try1.log.rc, .try1.log.rc.lock (new) | 7 | the live kit's SpawnTask records (rc file, pid file, lock) for both children (A10) |
| children/LOADED_other.tsv, LOADED_seal_child_2.tsv (new) | 2 | the kit's rc wrapper (lk_l0_proc) is a python process of its own beside each child (A10) |
| SHADOW_LOG.txt, SHADOW_LOG_WARM.txt | 2 | STATUS ends 'band_newest_day=N; band_table_day=O'; BANDS lines name carried and the oldest/newest day; V1_4 wrote ALARM BANDS every minute (8 lines in 8 minutes), V1.4.1 once an hour (M2); the kit's child lines (A10) |
| world/state/seal/seal_20261025.try1.log | 1 | the SEALED line names FLOW_LIVE's new sha (the k blocks, A3) |
| (J20270405, after the stores change) state slots (world, at_kill) and the seal snapshot | 5 | the engine cfg gains bands_seed_days (empty in the planted world): the same class as V1_3_6's slots |
| (J20270405) cross way back (V1_4 WARM from a V1.4.1 slot) | 3 | the two slots and the snapshot: cfg.bands_seed_days (V1_4 never reads it); the main differences otherwise as J20270329; ISOLATION OK, teeth PASS, cross install EQUAL PASS |
### 5.2 against V1_3_6 (installed; J20270323, run folder live_layer_equal_20261106T225751Z; again in J20270405 after the stores change: the same, ISOLATION OK, cross install EQUAL PASS, way back 3 named)
Every value part (PRICE, A1, LATE, METRICS_LIVE, ALARM_LIVE, IND_LIVE) of the planted day is byte-equal (index.json built_utc and sources by
the D4 rule; CODE_SHA, LOADED by their rules). Cross install (V1.4.1 WARM from a V1_3_6 slot) EQUAL PASS. 410 file differences, all named:
| difference | count | reason |
|---|---|---|
| world/out/day=20261025/FLOW_LIVE, BAND_LIVE (folders, blocks incl. the 4 exact_k .k blocks, index, .lock_*) | 378 | new parts (V1.4 change 5; A3) |
| world/pct_cache: PCT_ROWS_<key>.pkl (research table, old) vs PCT_OWN_<key>.pkl, .pkl.json, .pkl.arrow and the kit's bands_<key>.pid, .try1.log, .rc, .rc.lock (new) | 8 | the own table (V1.4 change 6), the carry rows (M1), the kit child (A10) |
| children/LOADED_band_child.tsv (old) vs LOADED_own_table_child.tsv, LOADED_other.tsv, LOADED_seal_child_2.tsv (new); LOADED_seal_child.tsv | 5 | the table child is ll_l4_bandtable; the kit's rc wrapper is its own python process (A10) |
| world/state/seal/seal_20261025.pid, .try1.log.rc, .try1.log.rc.lock (new) | 3 | the kit's seal child records (A10) |
| state slots (world, at_kill) and the seal snapshot | 5 | engine cfg gains bands_root, bands_seed and (V1.4.1) bands_seed_days; flow_store and a1_band hold the own bands (V1.4) |
| SHADOW_LOG.txt, SHADOW_LOG_WARM.txt | 2 | BANDS lines, 'band_newest_day=N; band_table_day=O' on STATUS, ALARM BANDS once an hour (M2), kit child lines |
| seal_20261025.try1.log | 1 | the SEALED line lists FLOW_LIVE and BAND_LIVE |
| 6 index.json, CODE_SHA.tsv, LOADED.tsv | 8 | equal by the gate's named rules (D4, R2) |
| cross way back (V1_3_6 WARM from a V1.4.1 slot) | 3 | the two slots and the snapshot: the engine cfg carries bands_seed (V1_3_6 never reads it), as V1.4's way back |

## 7. LIVE4 judge 23:4xZ (7 Nov): 31 seed days, stores outside the release, the release job and job B
| decision | done | receipt |
|---|---|---|
| 31 seed days (6 Oct-5 Nov) | copied once into a TEST store: 3,596 block files, 3,845 files, 319.0 MB, 0 machine paths; history/SEED_DAYS_MANIFEST.tsv 59382061449efcde | J20270405 seed_copy.txt |
| A3 again with 31 days | the real table of 20261105 from the store (45.9 s, max RSS 1.84 GB, peak footprint 1.44 GB): B1-B3 own = research PCT24, window 14 2,283/2,283 and window 30 2,283/2,283 EQUAL (sample CUTS = CUTS) | J20270405 b_equal.txt |
| seed DAYS not in the release: OWN store SEED_DAYS (livelayer_shadow/seed_days), manifest in the release, start refuses named | ll_l0_base.check_store (MISSING, CHANGED, EXTRA); ll_l1_inputs: seed_days kind OWN, NO_SEED_DAYS and 'SEED_DAYS <store> does not match history/SEED_DAYS_MANIFEST.tsv' (strict start; render names the kind only); OwnBands and the child take the store by argument; engine cfg bands_seed_days kept over a slot; the copy tool is deterministic and refuses a copy that is not the release manifest (rc 3); start check 0.29 s | tests S1-S3, D1, D4, D6, C1, C3; mutants v141s_store_unchecked, v141s_start_no_store_check, v141s_child_no_seed_days |
| G1 fixture not in the release: TEST store TEST_FIXTURES/g1, manifest tests/ll/G1_FIXTURE_MANIFEST.tsv a6d7de960c10a6b9 | bin/g1_fixture_v1.py copy/check; live_layer.sh units refuses before any suite when the store is missing or changed | test S4; J20270405 g1_copy.txt (1,427 files, 41.7 MB) |
| settings keys, kinds OWN, inside the allow list | SEED_DAYS, TEST_FIXTURES in live_layer.sh KEYS, SETTINGS_MAC_MINI.env (under OWN_ROOTS livelayer_shadow), render (seed_days) | units, home tests |
| kit by pinned path | as built (ll_l1_paths.load_kit) | LIVE4 notes it for LK-R0 |
| release job (NOT FILED) | team/LIVE4/loop/LIVE_CHANGE/trials/T5_LIVE_LAYER_INDEPENDENT/jobs/release_live_layer_v1_4_1.job.sh.tmpl (sha16 5c9ca61a7ec8d3b7): guards, moved-aside into .twins/, the two stores copied once and checked against the release manifests, live_layer.sh release LIVE_LIVE_LAYER_V1_4_1 (units, RELEASE json), HELD install, check, units and equal (vs V1_3_6) from a writable copy of the install, the start store check from the install, current forward from V1_3_6 (the kit's loop gate: needs the loop row for LIVE_LIVE_LAYER_V1_4_1), RUN_PROOF, GitHub, INDEX | - |
| job B (NOT FILED) | team/LIVE4/loop/LIVE_CHANGE/trials/T5_LIVE_LAYER_INDEPENDENT/jobs/switch_live_layer_v1_4_1_jobB.job.sh.tmpl (sha16 95773f0de17206a6): current is V1_4_1, switch tool sha16 and its tests, window minute 20-44 after 01:20Z and never 23:50-00:40Z (a timed python wait, no sleep), render from the install, the strict start guard with the seed store on the rendered settings, plists check, newest checkpoint under 60 s, way back written first, switch_service_v1.py V1.3, WARM start line required, Live cache under 180 s within 4 min, a COLD start or a stale cache runs the way back by itself | - |

## 6. Open items
0. (7 Nov) Items 1-3 below are settled by LIVE4's decisions (section 7): 31 days, the days and the fixture in stores outside the release,
   the copy made by the release job. They stay here as the record.
1. Seed-days copy at the install: copy once after research has built the day before the install (D-1), then the first own table
   (T = D-1) has its 14-day window whole. Command: move history/days aside (a new copy is a new edition), then
   `python3 -B bin/seed_days_v1.py <research lab_days root> <release home> <D-31> <D-1>`. This copy (J20270274) holds 7 Oct-5 Nov.
2. 30 or 31 days: a table T needs T-1..T-30 for its 30-day (fallback) window. With 30 seed days ending at T-1 the window is whole only for
   T = last seed day + 1; the real build of T = 5 Nov (the last seed day itself) lacks 6 Oct for window 30 (named in section 5 / B check).
   Decision for LIVE4: copy 31 days (D-31..D-1, +10.3 MB) so the install-night table's 30-day window is whole too.
3. Size in the release and its GitHub copy: history/days 308.5 MB, tests/ll/fixtures/g1_lab_days 45.6 MB (V1.4: 1.1 MB seed).
4. Rule choices a reviewer may want written into the PCT24 card: an own part with no rows of a code counts as no own part (the seed day
   is used; lab_days_live A1 of 26-27 Oct is empty); after the seed days a hole carries the newest own rows of that metric, with their day,
   for as long as its 14-day window is not filled (up to 14 days), alarmed once an hour (research would give NOT_FILLED).
5. The live kit V1.0.1 is in its R3 review: if it changes, it is re-vendored (VENDOR rows, ll_l1_paths.KIT_PINS) and units rerun.
6. Only the guard and the two children are on the kit now; the day clock, slots, own day store and the sandbox profile wait for the
   adoption edition (ARCHITECTURE 6.9).
7. equal against the V1_4 DEV HOME cannot pass the run's isolation check (that home is under ${HOME_DIR}/dev); it is run against a copy in
   the OUT scratch (J20270326).
8. The kit REGISTER says the tool's L1 paths module puts the kit folder on sys.path; the live layer's structure guard S04 allows no
   sys.path change in ll_ modules, so ll_l1_paths.load_kit loads each kit module BY PATH under its own name after its sha16 check (the
   same bytes; the kit's own imports resolve through sys.modules). The KIT lane may want this way named in LK-R0.
9. The smoke's midnight leg is in (J20270324 final, section 1). The release job and job B are written, not filed (section 7); the release
   job's current step needs the learning loop row for LIVE_LIVE_LAYER_V1_4_1.
11. Next edition (LIVE4 judge 00:56Z, not a HOLD): the day-roll checkpoint off the loop (smoke J20270324: one 2.34 s step at the roll,
    the checkpoint 1.005 s of it).
10. Review: , one review per package; V1_4 had its review (R1, HOLD); V1.4.1 releases on its tests and smoke, no new review round.
