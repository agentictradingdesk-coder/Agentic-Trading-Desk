# REVIEW_PACKAGE_V1_4: Live/live_layer V1.4, the live layer independent of research and backtest (LIVE4_LL for LIVE4, 6 Nov 2026)

Status: DRAFT in the dev home (team/LIVE4/homes/live_layer), ready for review. Not released, not installed; the service runs V1_3_6.
A HELD release follows the two reviews (skill volat-release; never 23:50-00:40Z). Receipts of every step:
team/LIVE4/loop/LIVE_CHANGE/trials/T5_LIVE_LAYER_INDEPENDENT/ (STEPS_0_5.md, STEPS_6_11.md, J<job>/).
Reviewers asked (LIVE_CHANGE V2 step 12, behaviour edition: two): STRATEGY (rules and inputs), GPT (code).

## 1. What changed and why
Owner words (6 Nov): ; 14:11Z take what exists, copy once; 18:28Z history only to load
the state, then 24/7, rolling, no waiting; 18:30Z an older band table until the next, bands the only stale values, a few hours; 18:33Z reuse
and factor. Plan PLAN_LIVE_247_20261106 F1-F4, F8.
| # | change | why (finding) | where |
|---|---|---|---|
| 1 | every input has a kind (LIVE, RELEASE, OWN); an OUTSIDE one refuses the start (rc 2, before any read) and render | F1: three OUTSIDE reads | code/ll_l1_inputs.py; shadow copy; bin/render_v1.py |
| 2 | rosters are release tables, copied once: settings/data/coin_roster/ROSTER_20261019.csv, settings/data/a1_roster/ (64 weeks) | F1 (dev tree, WDBLACK work folder) | settings/data/DATA_MANIFEST.tsv |
| 3 | a week with no A1 file takes the newest earlier week, no limit | V1_3_6 had 4 weeks: with no new file A1 would stop on 7 Dec | a1_v3 copy row |
| 4 | after a WARM restore the settings' A1 roster folder wins over the slot's | every V1_3_6 slot carries the WDBLACK folder | shadow copy row |
| 5 | FLOW_LIVE (B1-B3 as used) and BAND_LIVE (bands and their table days) sealed, before PRICE and A1 | F3: not sealed ("NOT sealed yet") | code/ll_l4_seal_flow.py; engine copy rows |
| 6 | the band table is the live layer's own: a child (nice 10, taskpolicy -b, never waited on, retry once, FAILED named) builds the PCT24 rows of the band codes from the own days with the pct rule code copied exactly from the released pct tool (pinned) | F2: the research table, built about 11:30Z next day | code/ll_l4_bandtable.py, ll_l2_pins.load_pct_rule, 17 vendored files |
| 7 | per metric own rows when its 14-day window is filled from own days, else the seed's (the research rows of 5 Nov, copied once to history/) | history to load the state | history/HISTORY_MANIFEST.tsv |
| 8 | STATUS: 'BANDS table <T or seed> own ... seed ...', 'ALARM BANDS' after 03:00Z when older than yesterday; every STATUS line ends 'band_table_day=YYYYMMDD' (LIVE4 19:21Z, live_watch) | | shadow copy rows |
| 9 | the follower frees its w histograms and done parts of hours before the last whole one, once an hour | F8: 265 MB of histograms in a slot after 4 days | shadow copy row |
| 10 | settings keys: OUTSIDE_ROOTS new; ROSTER_CSV, A1_ROSTER_DIR, LAB_DAYS, PCT_ROOT, PCTX_ROOT, LAB3_ROOT gone; the plist exports no LIVELAYER_LAB_DAYS | 1, LIVE4 19:05Z | live_layer.sh, render, settings/*.env |
Unchanged: every value (PRICE, A1, C0, A01, A02, NAUTILUS, B1-B3), the export, VERSION strings and pickled class names (LL-R13).
Kit (lane KIT): no second copy of its mechanisms; ARCHITECTURE.md V1.4 6.9 names what the kit replaces in the adoption edition.

## 2. Inputs before and after (ARCHITECTURE.md V1.4 5.1)
OUTSIDE in V1_3_6: roster_csv (dev knowledge/roster), a1_roster_dir (WDBLACK root_year52r -> root_year52 knowledge/roster) and the same
folder inside every slot, the band table (env LIVELAYER_LAB_DAYS = volat_store/lab_days). V1.4: none. Proof: the smoke with every
OUTSIDE folder unreadable (J20270251: 0 PermissionError, 0 Traceback, 0 opens under OUTSIDE roots by the audit hook).

## 3. Own days and the window rule (facts, J20270243 debug_own.txt, J20270233)
- lab_days_live holds 15 own days (22 Oct to 5 Nov); A1 parts of 26 and 27 Oct hold ZERO rows (both codes, every coin).
- Window 14 (30-day fallback only when a metric has no 14-day rows): A1.S01 and A1.S02 become OWN at table day 11 Nov (bands of
  12 Nov); window 30 never filled before 21 Nov. B1-B3 (all 38 graded codes) are sealed from the first V1.4 day: OWN at table day
  T = first V1.4 day + 14 (21 Nov if the switch is 7 Nov). Until then: the seed's rows (research table of 5 Nov) and a band names day
  20261105 (BANDDAY). A real build on the 15 own days: 4.0 s, 823 MB peak, own [] (J20270233 own_real.txt).
- So the bands are stale beyond "a few hours" until those dates (the seed). Named open item 1 below.

## 4. Files (sha16; dev home)
| file | sha16 | kind |
|---|---|---|
| code/ll_l1_inputs.py | 35b6deb29f3c207f | new |
| code/ll_l4_bandtable.py | 811e23abfed1ae34 | new |
| code/ll_l4_seal_flow.py | a92fbb6673e6205f | new |
| tests/ll/test_v14_independent_v1.py | 01c06443efaf06f5 | new |
| settings/data/DATA_MANIFEST.tsv | 20459bb64536fdce | new |
| history/HISTORY_MANIFEST.tsv | a293b559dfb5064e | new |
| history/PCT24_SEED_20261105.arrow | d8aebf65d75fa70f | new |
| code/ll_l1_paths.py | 60432bfa5d0c9a47 | changed (ll_ module) |
| code/ll_l1_settings.py | 6b999ce2b678233b | changed (ll_ module) |
| code/ll_l2_pins.py | 5f54d3c151c90f8c | changed (ll_ module) |
| code/livelayer_v1_engine_v16.py | 2772928bc5be5672 | changed copy (tests/ll/copies_v1.py rows, V1.4) |
| code/livelayer_v1_shadow_v18.py | d339309f59a098c5 | changed copy (tests/ll/copies_v1.py rows, V1.4) |
| code/livelayer_v1_a1_v3.py | 7af5225cf5ef4f1f | changed copy (tests/ll/copies_v1.py rows, V1.4) |
| live_layer.sh | f1abfaa1ab4d3e3c | changed |
| bin/render_v1.py | 586bafa2e49bbdb5 | changed |
| settings/SETTINGS_EXAMPLE.env | 1430f7e09f0ad5e1 | changed |
| settings/SETTINGS_MAC_MINI.env | 33cf678f5854f815 | changed |
| tests/ll/copies_v1.py | c7551d0558e5554d | changed |
| tests/ll/kit_v1.py | 856eff09d642957b | changed |
| tests/ll/equality_scenario_v1.py | edfcae1f87a4b28c | changed |
| tests/ll/test_gaps_v1.py | d94a94411569f76a | changed |
| tests/ll/test_structure_v1.py | d7a2c1bc91618e68 | changed |
| tests/ll/test_ll_modules_v1.py | 0ff23dbb9d9a799e | changed |
| tests/ll/run_mutants_v1.py | 8b6652c3b4b36dc4 | changed |
| tests/ll/kit/loaded_hook/sitecustomize.py | 82fab4c28b6e54c6 | changed |
| tests/test_live_layer_home_v1.py | 5c8bc9b848c6dd34 | changed |
| docs/receipts/PYRIGHT_code.txt | 27571964dc86bf07 | changed |
| SCOPE.md | 3aec83e1ad07a1a6 | doc |
| ARCHITECTURE.md | 918123b314a9809a | doc |
| README.md | 4fecfdee4536e136 | doc |
| TOOL_CARD.md | 382af9e540fbbddb | doc |
| TOOL.json | 5162bcd8e3ae7b10 | doc |
| REGISTER.tsv | b7f1b3bbb6c75453 | doc |
| DATA_DICTIONARY.tsv | 745c80625a9b93c4 | doc |
| CHANGELOG.md | 705825e8cd33f997 | doc |
| REQUIREMENTS.md | 404313fe0279eda4 | doc |
| PATH_ALLOW.tsv | ef77f0aaf1cc64c4 | doc |
| VENDOR.tsv | fd846a4347c73d68 | doc |
| settings/data/coin_roster/ROSTER_20261019.csv, settings/data/a1_roster/ROSTER_*.csv (64) | DATA_MANIFEST.tsv | new (copied once) |
| tree/: pct_maker.py, pct_inputs.py, levels_bin_v1-v4.py, levels_x1_v1.py, prod_FIFTHS_v11.py, fifths_rule_v2.py, 7 value_audit registers, E1_MEASURES_V2.tsv (17) | VENDOR.tsv V1.4 rows; pins in ll_l2_pins.PCT_RULE_PINS | new (exact copies of the released pct tool) |
Twins of every edited file: <file>.pre_LIVE4LL_<UTC> beside it; moved aside (never deleted): _moved_aside_V1_4/ (RELEASE_LIVE_LIVE_LAYER_V1_3_6.json, byte code made by VM runs, the pyright staging archives).

## 5. Tests and job receipts (trial folder J<n>/; runner logs orch1_20260817/runner/Q_*/logs/<n>_*.log)
| job | what | result |
|---|---|---|
| J20270232 | facts, the seed copy, RAM | polars 2.0.0 on the service python; seed 8,766 rows, 40 metrics, d8aebf65d75fa70f; footprint 2,675 MB (peak 3,542) |
| J20270233 | first V1.4 tests, guards, real own table build, slot sizes | 16/17 (S1 reason text); follower.hist 265.5 MB |
| J20270243 | tests on the dev home and on a copy of V1_3_6 | 17/17 new, 0/17 old (TESTS FIRST); A1 26-27 Oct empty |
| J20270247 | units (mid-edit) | 4 named failures, each fixed |
| J20270248 | equal (mid-edit) | 391 differences, all named; teeth code needed the LOADED fix |
| J20270251 | real-feed smoke 10 min, sandbox, WARM from the service's V1_3_6 slot | clean; found the seed-key fault (fixed, B9) |
| J20270253 | units (final round 1, 733 s, peak RSS 9.5 GB) | every suite rc 0 (register, copies 35 listed changes, structure 10/10, modules 29/29, gaps 10/10, v14 20/20, twice-equal PASS, teeth 15, L-T suites, ISOLATION OK, two tree/ suites left out by name: they read the research lab_days) but run_mutants: 2 of 53 survived (v14_outside_roots_ignored, v14_built_store_taken: I2, I3 too loose): tests tightened |
| J20270254 | equal (final) | 390 differences, all named (5); cross install EQUAL PASS; way back 3 named; teeth code PASS; ISOLATION OK |
| J20270255 | tests first (final) | 20/20 on V1.4, 0/20 on V1_3_6 |
| J20270256 | slot differences of equal | named (5) |
| J20270259 | units (final round 2, 749 s, peak RSS 8.8 GB) | UNITS PASS, ISOLATION OK: every suite rc 0; v14 20/20; mutants 53 of 53 KILLED, control green (19 V1.4); twice-equal PASS; two tree/ suites left out by name (they read the research lab_days) |
| J20270260 | tests first (final round 2) | 20/20 on V1.4, 0/20 on V1_3_6 (t14_old.txt: 15 ERROR, 5 FAIL) |
| J20270257 | real-feed smoke across 23:30-00:35Z (WARM from the service slot, sandbox, TEST root; seal child with FLOW_LIVE, BAND_LIVE; the own table child of 20261106) | READY, not yet queued: it must start at or after 20:42Z to cover 00:35Z inside the runner's 4 h watchdog; queue it with: cp <trial>/scripts/job_20270257.sh <runner>/Q_V20/20270257.tmp && mv -n <runner>/Q_V20/20270257.tmp <runner>/Q_V20/IN/20270257_judge_LIVE4_ll14_smoke_midnight.job.sh (receipt <trial>/J20270257/JOB20270257.log after 00:35Z) |

## 6. `equal` against V1_3_6: every difference named (J20270254 DIFFS_main.txt, DIFFS_cross_*.txt; J20270256 slot_diff.txt)
Every value part (PRICE, A1, LATE, METRICS_LIVE, ALARM_LIVE, IND_LIVE) of the planted day is byte-equal (index.json built_utc and sources
by the D4 rule).
| difference | count | reason |
|---|---|---|
| world/out/day=20261025/FLOW_LIVE, BAND_LIVE (folders, files, .lock_*) | 376 | new parts (change 5) |
| children/LOADED_band_child.tsv (old) vs LOADED_own_table_child.tsv (new) | 2 | the table child is ll_l4_bandtable (change 6) |
| world/pct_cache: PCT_ROWS_* (research table, old) vs PCT_OWN_* .pkl/.json/.log (new) | 4 | own table (change 6) |
| SHADOW_LOG.txt, SHADOW_LOG_WARM.txt | 2 | BANDS lines, band_table_day on STATUS (change 8) |
| state slots (world, at_kill), seal snapshot | 5 | engine cfg gains bands_root, bands_seed; flow_store and a1_band hold the bands against the seed (V1_3_6: the planted research table of 20261025 after 00:02) |
| seal_20261025.try1.log | 1 | the SEALED line lists FLOW_LIVE and BAND_LIVE |
| cross install (V1.4 WARM from a V1_3_6 slot vs V1.4) | 0 | EQUAL PASS |
| cross way back (V1_3_6 WARM from a V1.4 slot vs V1_3_6) | 3 | slots and snapshot: only engine cfg.bands_seed (carried in the V1.4 slot; V1_3_6 never reads it) |

## 7. RAM (F8)
Running V1_3_6 (J20270232, 4 days up): footprint 2,675 MB, peak 3,542; vmmap Untagged 1,266 MB dirty, Malloc Medium 764, Small 383; 1.4 GB
swapped. Slot 499-515 MB: follower 266 MB (hist 265.5), engine 234 (flow_store 102, flow 62, alarms 22, bins 11, a1_band 9). Fixed (small):
the follower's old hours. Smoke (fresh V1.4, WARM from the service's slot): footprint 1,155-1,201 MB. Not fixed, named: the day's
flow_store and flow state (about 160 MB pickled at day end), the minute fork of a 500 MB slot; ram_alarm_mb stays 2048.

## 8. Open items
1. The seed is a fixed table (5 Nov) for A1 until 11 Nov and B1-B3 until about 21 Nov: those bands are stale beyond 
   in that window. Option for the owner: copy ONCE the research BASE values of B1-B3 and A1 for the 30 days before the switch into the
   release history/ as own-day parts (history to load the state); the own table then rolls from the first night. Size to measure.
2. A1 of 26 and 27 Oct is empty in lab_days_live: why is not studied here (A1 weekly roster week of 26 Oct?).
3. Area pages (Live/AGENTS.md, README.md, PROTOCOL_LIVE_V1.md, INDEX) are the AREADOCS lane's (asked on the board).
4. Release: `release LIVE_LIVE_LAYER_V1_4` from the dev home after the reviews; RELEASE_LIVE_LIVE_LAYER_V1_3_6.json moved to
   _moved_aside_V1_4/ (home_v1 check reads the newest release json). The install job must render with OUTSIDE_ROOTS (render refuses
   without it) and the switch WARMs from the V1_3_6 slot (cross install EQUAL PASS).
5. The seal child and the table child run under the same python; polars is needed by the child only (REQUIREMENTS.md).
6. LIVE_CHANGE V2 tools (gate_v1, loop close) were not run for this trial (time); receipts are the files above.
7. The first V1.4 day (the switch day, WARM from the V1_3_6 slot) seals BAND_LIVE with the bands as used: before the switch those came
   from the research table (BANDDAY = its day), after it from the seed or the own table. FLOW_LIVE of that day is whole from 00:00
   (the flow store rides in the slot). Not a fault: named so the first day is read with it.
9. The research table holds 14 variant B metrics the live flow block does not compute (B1.S03-S08.seen_at_e_off, B2.S01-S02.mean_off
   and .seen_at_e_off, B3.S03.order_off, B3.S04.seen_at_e_off; the planted FLOW_LIVE holds 26 banded codes + 11 coverage codes). Their
   seed rows are never read by a live band, but the STATUS seed list will keep naming B1, B2, B3 for them after the own B tables fill
   (about 21 Nov). A later edition lists only the metrics the live layer bands.
8. The midnight real-feed smoke (J20270257) is ready but not queued (it must start at or after 20:42Z: 4 h watchdog); LIVE4 queues it.

## 9. Close proposals (LIVE_CHANGE V2 s5; candidates, not rules; for LIVE4 to file in LESSONS_LIVE4_V1.md)
- lesson: a checkpoint carries paths: a WARM start re-reads the folder inside the slot, not the settings' (V1_3_6 slot A1Live.roster.folder
  = the WDBLACK work folder). Receipt: tests R3, J20270256. Rule: after a restore the settings' folders win for every path a slot holds.
- lesson: an unbounded fallback ("last week's coins") with a bound (4 weeks) is a dated cliff when the source stops (A1 would have
  stopped on 7 Dec). Receipt: test R1.
- lesson: a 'release' function that exists is not a release that runs: Follower.release_hours_before was never called (265 MB). Receipt:
  J20270233 slot_sizes.txt, test F1.
- process_change: step 10 (SMOKE_LIVE) should start WARM from a copy of the running service's newest slot (the install path) under the
  sandbox; it found the seed-key fault the planted tests missed (J20270251).
- better_questions: (step 3) "which paths ride inside the state (pickles, snapshots) and are read after a restore?"; (step 6) "does a
  key used for 'which table is loaded' collide with a real day?" (the seed day equal to the newest own day).
- think_better: next time, before counting own days for a window, read each day's rows, not the folder list (26 and 27 Oct exist but are
  empty).

## 10. LIVE4 19:46:22Z: B1-B3 export rows marked stale (live_watch J20270258)
Not a stale value. Every B1-B3 row of the live export with stale=1 has no value (NaN): export_18 1,291 of 1,291, export_19 1,631 of 1,631
(day 20261106); no export row of any code that holds a number is stale (export_19). The flag is the B producers' own rule M:r22: an EMPTY row
whose reason is THIN_FEED or TRADES_HOLE is stale=True (prod_B1_v3.py lines 41, 231; prod_B2_v1.py 29, 141; prod_B3_v2.py 28, 165), the same
in research. The export carries no reason column, so the row reads like a stale value. V1.4 does not change the export (out of scope).
Proposal: live_watch counts stale only where the value is a number; a later export edition may add the empty reason.
