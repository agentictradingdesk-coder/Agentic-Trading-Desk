# CHANGELOG: Live/live_layer (newest first)

## V1.6.4 (4 Dec 2026, LIVE4: Memory Used closer to 30 GB, 14:26Z: until everything is fixed)
- Census J20276717: the engine kept every LATE row as a dict in a list (5,403,905 PRICE rows by 12:37Z, ~3.6 GB of the shadow, growing
  all day until D+1's seal; checkpoint slots ~620-760 MB). LateStore (code/livelayer_v1_engine_v17.py) keeps a PRICE row with exactly the
  keys code, coin, k, v=(int, float, int) or (None, None, 0), known_at_us in fixed-type columns (array: 45.5 bytes a row, a dict 384);
  every other row (A1, dropped, hole, any other key or type) is kept whole; reading gives equal dicts, same keys, same order, same types.
  release_sealed uses keep_from(d1), the same rule. The checkpoint holds it as builtin arrays (st['_late'] = the order column, so len()
  still counts rows for UI2's u2_livesnap; st['_late_cols'] the rest): no engine class to unpickle. restore() takes a V1.6.3 slot (a list
  of dicts) too. A V1.6.3 engine cannot read a V1.6.4 slot: the way back moves the slots aside (COLD start).
- medium_zone_off() also sets ARROW_DEFAULT_MEMORY_POOL=system before the re-exec (live_inputs V0_14_13: pyarrow's own pool held 654 MB).
- Tests: tests/ll/test_latestore_v164.py (fails on V1.6.3: no LateStore); test_mediumzone_v163.py Z1 asserts the arrow setting.

## V1.6.3 (4 Dec 2026, LIVE4)
- V1.6.2's malloc_zone_pressure_relief releases freed large blocks only; the freed memory sits in macOS's medium malloc zone (1.8 GB
  reclaimable in the live layer, 4 Dec 08:08Z). medium_zone_off(): when started without MallocMediumZone=0 (launchd), the shadow sets it and
  re-executes itself once (os.execv, same arguments). Test tests/ll/test_mediumzone_v163.py (fails on V1.6.2).

## V1.6.2 (4 Dec 2026, LIVE4; the owner: Memory Used must not sit at 50 GB)
- `sudo footprint -a` (07:10Z): 19 GB of the Mac's footprint was reclaimable (freed but still mapped by macOS's malloc until pressure,
  counted as used); the live layer held 1.7 GB of it. relieve() (malloc_zone_pressure_relief, the same as live_inputs V0_14_11) runs once
  a minute in the step. Test tests/ll/test_relief_v162.py (fails on V1.6.1).

## V1.6.1 (3 Dec 2026, LIVE4; found listing disk for DSK)
- The last hour of each day (export_23) was never sealed to parquet: the hour-23 writer of day D stayed open in ll_l4_store_v2._W (only parts of
  the SAME day folder were closed when a new hour opened) and no later write came to day D, so it stayed an Arrow part. append now closes this
  name's parts in other day folders too and seals those folders (the same fix as live_inputs V0_14_8). Test
  tests/ll/test_ll_l4_export.py test_day_before_hour23_sealed_at_midnight_v161 (fails on V1.6).

## V1.6 (27 Nov 2026, LIVE4: no text storage, parquet only)
- The export (EXPORT_DIR/day=<D>/export_<HH>.tsv) is also written as typed binary by code/ll_l4_store_v2.py (a byte copy, trimmed to what the
  export uses, of live_inputs V0_14_3's ll_store_v2): an Arrow IPC part per hour and run (export_<HH>.r<run>.arrow), sealed into export_<HH>.parquet
  when the hour has moved on, and a sidecar export_<HH>.r<run>.last.json (per code its newest minute) for the minute check. The text file stays
  while LL_TEXT is not 0 (the dual-write proof); LL_TEXT=0 in the service's environment then writes binary only. Readers ready: UI2 V2.50,
  live_watch V1.2.4, the model row.
- units: the real-day book test (book/test_live_book_v1.py) reads the newest sealed day that holds a depth snapshot, not always yesterday
  (26 Nov kept only hours 15-23Z on the SSD, without a snapshot: the test read None).


## V1.5.1 (26 Nov 2026, LIVE4; the owner via coordinator 15:46Z: everything the models read live, family by family, no wait between steps)
- Why: the research alarms P3, A02P and P6 read each 3 s bin's last trade time (tl); the export carried only the bin end. With the bin end,
  P6 matched research on 49 of 65 fires, with tl 56 of 65 (LAB_DATA/ONE_PLACE/checks/live4_p6_replay_v0_1); A02P lost 1 of 748.
- Code: code/ll_l4_export.py writes one more line per bin with trades: PRICE.tl (us, the sealed PRICE tl). Nothing else changes (engine,
  alarms, seals byte-equal to V1.5). Test: tests/ll/test_ll_l4_export.py test_price_tl_row_v151.
- Readers of the export that select codes see one more code; Nautilus paper node, paper_trading S1 and the UI Live tab select theirs.
## V1.5 (26 Nov 2026, LIVE4; a behaviour edition on the owner's word )
- Why: the offer models are scored on A02N (alarm 02 near-version: quiet after a published forced burst, NO growth rule; card A02N_CARD_V2,
  status BUILT). The live layer ran only A02 card_G3_Q15 and main_G2_Q30. Brief: ~/volat_lab/ONE_PLACE/plans/PLAN_LIVE_MODEL_INPUTS_20261126.md
  (row T3 of SEATS/LIVE4/plans/GAP_TABLE_LIVE_MODEL_INPUTS_V1.tsv).
- Code (built from LIVE_LIVE_LAYER_V1_4_2, the running edition; the old dev home team/LIVE4/homes/live_layer was behind V1.4.1-V1.4.2 and is
  not the base): code/livelayer_v1_alarms_v5.py = v4 + the setting a02n_G1_Q30 (G 1.0, D 0.10, Q 30 s) in A02_SETTINGS and LIVE_SET; a v1-v4
  state loads (an episode open at the load gets a02n marked fired, never watched from its onset). code/livelayer_v1_engine_v17.py = v16 with
  LIVE_ALARMS + a02n_G1_Q30 and alarms_v5 by default; v11-v16 checkpoints load. code/livelayer_v1_shadow_v21.py = v18 on engine v17; v18 slots
  load (WARM across the switch). The names shadow v19 and v20 are taken by the A/B split work in team/LIVELAYER/code (never installed).
- Seal: ALARM_LIVE gains FIRE.A02.a02n_G1_Q30.<field> (the catalog names codes from the module's settings; nothing else changes).
- Proof: tests/ll/test_a02n_v5.py on REAL live inputs (lab_days_live A1, 5 coins): N1 the old settings' fires = v4's, N2 the new
  setting's fires = the research N0 (a02_redesign_fires_v6.coin_fires) on the same arrays, N3 a v4 state loads into v5, N4 the live set.
  8, 15, 20, 24 Nov: N1 181 = 181, N2 133 of 133 equal, N3 and N4 pass. Live vs research on the stored days (main A02, clean days):
  176 of 180 equal (LAB_DATA/ONE_PLACE/checks/live4_a02_replay_v0_1/RESULT.md).
- Tests renamed to the running files: tests/ll/kit_v1.edition (shadow v21 first), equality_scenario_v1 (imports the entry by its name),
  bin/render_v1 (the plist runs shadow v21), test_gaps_v1, test_v14_independent_v1, test_ll_modules_v1, test_live_layer_home_v1,
  run_mutants_v1 and equality_gate_v1's code teeth (they patch the files the run imports). units adds tests/ll/test_a02n_v5 (one day).
- Way back: LIVE_LIVE_LAYER_V1_4_2 and its plist. Its shadow v18 does not take a v21 slot (SLOTS_OK) and engine v16 not a v17 checkpoint, so
  the way back is a COLD start (A01 needs 6 h of 60 s sums before it can fire again); nothing sealed changes.
- Units of this edition: UNITS PASS, ISOLATION OK (live_layer_units_20261126T110855Z under OUT): 77 mutants all killed; TEST2's L-T suites
  run on the V1.4.2 pair engine_v16 + alarms_v4 (they encode the two-setting live set; V1.5 adds tests/ll/test_v15_live_set.py for the
  three-setting set). The pyright receipt was made with pyright 1.1.403 (the local one; V1.4.2's was 1.1.414) and the 3.11 interpreter.
- Seen while testing: tests/ll/test_v141_r1_v1 W1 failed once on the V1_4_2 release copy itself (17 of 18) and passed 3 of 3 here: a
  timing-dependent test (the slot is written by a forked child), named, not changed.

## V1.4.2 (7 Nov 2026, LIVE4_LL for LIVE4; LIVE4 judge 03:55Z option A: a data-only edition, code bytes of V1.4.1)
- Why: V1.4.1 went live at 02:42Z, after midnight, so day 20261106 in lab_days_live was sealed by V1_3_6 and has no FLOW_LIVE part; the
  seed days ended at 20261105. The B1-B3 codes (26 of 28) could not fill day T=20261106 nor any 14-day window holding it, so they stayed
  on the release seed rows (day 20261105): band_table_day 20261105 and ALARM BANDS hourly after 03:00Z until the table of 20261121.
- Seed DAYS 20261006-20261106 (32 days; 20261106 built by research 00:35-00:38Z 7 Nov) copied once by bin/seed_days_v1.py into a NEW
  OWN store (settings SEED_DAYS=${HOME_DIR}/volat_store/livelayer_shadow/seed_days_v142); new history/SEED_DAYS_MANIFEST.tsv. The V1.4.1
  store livelayer_shadow/seed_days is never touched (the way back to V1.4.1 needs it).
- Its own band cache (settings BANDS_CACHE=${HOME_DIR}/volat_store/livelayer_shadow/pct_cache_v142): the cache file key does not hold
  the seed store path, so in the old cache the start would take V1.4.1's table of 20261106 (B1-B3 on the seed) and never make it again.
- Code, tests, rule and windows unchanged (every code/, bin/, tests/, tree/ file and live_layer.sh byte-equal to V1.4.1; live_layer.sh
  VERSION and TOOL.json version stay V1.4.1, the code's version). Proofs in the release job receipt: seed check EQUAL, units from the
  install, the table of 20261106 with B1-B3 on day 20261106 (band_table_day 20261106; 20261105 on the V1.4.1 store), equal vs V1.4.1.

## V1.4.1 (6 Nov 2026, LIVE4_LL for LIVE4; DRAFT on V1.4 in team/LIVE4/wip/LIVE_LAYER_V1_4_1; LIVE4 judge 20:0xZ on , 14:11Z copy once)
- Why: with V1.4 the bands used the fixed seed table until A1 had 14 own days (table day 11 Nov) and B1-B3 14 sealed FLOW_LIVE days
  (about 21 Nov): stale beyond (18:30Z).
- Seed DAYS (first built into history/days/, then moved to an OWN store, see the STORES line): the research built BASE.A1, BASE.B1, BASE.B2, BASE.B3 parts, only the 28 codes the live layer
  bands, block files byte for byte, index readings cut to them (SEED_DAYS_MANIFEST.tsv), copied ONCE by bin/seed_days_v1.py (308.5 MB,
  10.3 MB a day). The service never reads research; the seed days are never written into lab_days_live.
- The table child reads a code's day from the own store when an own part holds rows of that code, else from the seed days
  (ll_l4_bandtable.own_or_seed): the 14 and 30-day windows fill from the first night (lab_days_live A1 of 26 and 27 Oct is empty: the
  seed days stand in). Rule code, windows and the table seed fallback unchanged.
- Only the codes the live layer computes (ll_l4_bandtable.live_codes: A1.S01, A1.S02 and the flow producers' own SET settings) are in the
  table and its STATUS seed list (V1.4 named 14 research variants it never bands).
- Tests first: tests/ll/test_v14_independent_v1.py D1-D6 (D1-D5 fail on V1.4: J20270274 21 of 26 there, 26 of 26 here), 5 mutants (v141_*).
- V1.4.1 STORES (LIVE4 judge 23:4xZ, 7 Nov: release and GitHub stay small): the seed DAYS are NOT in the release: an OWN store (settings SEED_DAYS, ${HOME_DIR}/volat_store/livelayer_shadow/seed_days; 31 days 6 Oct-5 Nov, 3,845 files, 319.0 MB), copied ONCE by bin/seed_days_v1.py in the release job (deterministic: it must equal the release's history/SEED_DAYS_MANIFEST.tsv row for row); a strict start refuses NO_SEED_DAYS (bands on, no store named) or SEED_DAYS <store> does not match (MISSING/CHANGED/EXTRA, ll_l0_base.check_store, 0.3 s); the table child gets the store by argument (OwnBands seed_days, engine cfg bands_seed_days). The G1 fixture is a TEST store (settings TEST_FIXTURES/g1, 1,427 files, 41.7 MB; bin/g1_fixture_v1.py), its manifest tests/ll/G1_FIXTURE_MANIFEST.tsv in the release; units refuses before any suite when the store is missing or not its manifest. With 31 days the 30-day window of the first table is whole: B1-B3 own = research on 5 Nov for windows 14 and 30, 2,283 of 2,283 each (J20270405).
- Review: REVIEW_PACKAGE_V1_4_1.md (receipts J20270271, J20270274 and the units rerun).
- REVIEW_V1_4_R1 (HOLD) fixed, tests first (tests/ll/test_v141_r1_v1.py, 14, 0 of 14 on V1_4; 16 mutants v141r1_*): a hole carries the
  newest own rows with their day, never the 5 Nov seed table (M1, A2); STATUS 'band_newest_day=N; band_table_day=O' with O the oldest data
  day used, ALARM BANDS once an hour (M2); the guard on the live kit (strict default, LIVE_ROOTS/OWN_ROOTS allow lists, a1_roster_switch
  kind, RELATIVE_PATH; A1, A10); no outside code default (a1_v3 roster, band_v1 LIVELAYER_LAB_DAYS) and the dead band_v1 child removed;
  the seal and table children on the kit's SpawnTask (A10); pins for pct_rule_v2, lab3/days, 8 registers (A5); a failed flow seal never
  stops the value parts (A6); FLOW_LIVE exact_k from the research catalog and the B1 MARKET/coin proof (A3); SwitchRoster WARM fix (A8);
  follower cols freed (A11); G1 back in units on a fixture (A7); docstrings true (A9). The live kit V1.0.1 is vendored (LIVE4 22:00Z;
  RELEASE_LIVE_LIVE_KIT_V1_0_1.json 9172617d4da857be: lk_l0_proc 41b98da44035cfe9, lk_l1_settings 11552fe3155dfa3a, lk_l4_child
  a408fecfa849d706; first built against the V1.0 dev home, re-vendored at 22:4xZ).

## V1.4 (6 Nov 2026, LIVE4_LL for LIVE4; DRAFT, TEST, a behaviour edition on the owner's word: , 14:11Z, 18:28Z, 18:30Z, 18:33Z)
- Why: the V1_3_6 service read three OUTSIDE inputs: the coin roster in the dev tree, the A1 rosters in a WDBLACK work folder (and the
  same folder inside every checkpoint slot), and the research build's PCT24 table in lab_days (the bands; built about 11:30Z the next
  day). Plan: team/LIVE4/plans/PLAN_LIVE_247_20261106.md F1-F4, F8.
- Inputs: code/ll_l1_inputs.py (L1): every settings path has a kind (LIVE, RELEASE, OWN); an OUTSIDE one refuses the start (rc 2, before
  any read), and render refuses it too. Settings keys: OUTSIDE_ROOTS new; ROSTER_CSV, A1_ROSTER_DIR, LAB_DAYS, PCT_ROOT, PCTX_ROOT, LAB3_ROOT
  gone; the plist exports no LIVELAYER_LAB_DAYS.
- Rosters: release tables settings/data/coin_roster/ROSTER_20261019.csv and settings/data/a1_roster/ (64 weeks), copied once
  (DATA_MANIFEST.tsv); a week with no A1 file takes the newest earlier week (V1.3.6 had a 4-week limit: A1 would have stopped on 7 Dec);
  after a WARM restore the settings' roster folder wins over the slot's.
- Sealed: FLOW_LIVE (B1-B3 as used, CLOCK 60 s) and BAND_LIVE (BAND.<code> p, BANDDAY.<code> the table day), code/ll_l4_seal_flow.py,
  written before PRICE and A1.
- Bands: the live layer's own table (code/ll_l4_bandtable.py): after the own seal of day T a child (taskpolicy -b, nice 10, never waited
  on, retried once, then BANDS TABLE FAILED named) makes the PCT24 rows of the band codes from the own days T-1..T-30 with the pct rule
  code copied exactly from the released pct tool (pinned in ll_l2_pins); a metric is own when its 14-day window is filled, else the
  seed's rows (history/PCT24_SEED_20261105.arrow, the research rows copied once, J20270232); STATUS 'BANDS table ...', 'ALARM BANDS'
  after 03:00Z when the table is older than yesterday. Facts (J20270243): lab_days_live A1 of 26 and 27 Oct is empty, so A1 is own from
  table day 11 Nov; B1-B3 (sealed from the first V1.4 day) from table day 21 Nov; the seed until then.
- Memory (F8): the follower's w histograms and done parts of the hours before the last whole one are freed once an hour (V1_3_6 never
  called Follower.release_hours_before: 265 MB of histograms in a slot after 4 days, J20270233).
- The tests that failed first: tests/ll/test_v14_independent_v1.py, 20 tests: 0 of 20 pass on a copy of V1_3_6 (J20270255 t14_old.txt),
  20 of 20 on V1.4; 19 V1.4 mutants (run_mutants_v1.py v14_*). STATUS lines end 'band_table_day=YYYYMMDD' (LIVE4 19:21Z, live_watch). Changed copies (tests/ll/copies_v1.py rows marked V1.4): engine_v16 (5), shadow_v18 (6), a1_v3 (1). VERSION strings
  and every pickled class name unchanged (LL-R13).

## V1.3.6 (2 Nov 2026, RELEASE for LIVE4; V1.3.4 and V1.3.5 failed units and never went current)
The A1 roster keeps last week's coins when the list is missing (test tests/ll/test_a1_roster_late_v1.py). Details: the V1.3.6 section below, whose text LIVE4 extended.

## V1.3.4 (2 Nov 2026, LIVE4 V72; RELEASE named it: V1.3.2 and V1.3.3 are taken by page-only editions)
A1's roster: "no file yet" is no longer remembered. On 2 Nov the weekly file landed at 01:12Z, the cached none rode in the checkpoint, and A1, A01, A02 gave no rows from 00:00Z, a WARM restart included. tests/ll/test_a1_roster_late_v1.py fails before the change. ARCHITECTURE.md 3.5: the live rule, . A missing weekly file now means last week's coins until it lands, never zero coins. No other value changes.

## V1.3.1 (1 Nov 2026, LIVE4 V72; TEST)
- V1.3 (J20265702) stopped at units: test_S2 compared DEFAULTS with V1.1 (the new key export_dir named there now); the real-day book test read yesterday's sealed day, which had left the SSD (it now takes today's sealed hours then). LIVE_LIVE_LAYER_V1_3 stays HELD, never current. Code as V1.3.

## V1.3 (1 Nov 2026, LIVE4 V72; TEST; a behaviour edition on the owner's word, 10:56 Berlin)
- THE LIVE EXPORT: code/ll_l4_export.py, an append-only plain file of every reading with as_of and known_at, readable without this tool's classes, for Nautilus paper trading, the S1 twin and the UI Live tab. Off unless the settings name export_dir; all existing outputs EQUAL (equal gate with it off). 13 planted tests, 7 mutants. Why: team/RESEARCH/plans/PLAN_LIVE_TRADING_LAYER_20261101.md.
- Shadow: two listed changes (tests/ll/copies_v1.py); ll_l1_settings: the key export_dir. No line of the value path changed.
- Trial on replay, export on vs off (J20265699, J20265689): 1.36% vs 1.26% of a core, step p99 0.032 s vs 0.029 s; about 1.3 GB a day (before the side, setting and extra numbers were added).

## V1.2.3 (31 Oct 2026, LIVE4; TEST; docs, no code change)
- V1.2.2's release job (J20265366) stopped at units: home_own_tests M2 (no code, script or table of this home names the dev repo)
  failed on TOOL.json paths.dev, which held the dev home's full path. TOOL.json paths.dev now names the dev home only (its path is in
  the area AGENTS.md). live_layer.sh: VERSION V1.2.3. LIVE_LIVE_LAYER_V1_2_2 stays HELD, never current. code/ and tree/ unchanged.

## V1.2.2 (31 Oct 2026, LIVE4 helper for LIVE4; TEST; docs and a guard, no code change)
- Agents that add anything later must find out quickly how (the team's pattern: AGENTS.md + TSV registers + documents).
  The live layer had REGISTER.tsv and its guard only; it now has what the other Live tools have:
  TOOL.json (the 7 commands with their args and exit codes, the service com.volat.livelayer_shadow, 14 outputs each with the module that
  writes it and its dictionary rows, the paths by settings key, the limits), TOOL_CARD.md (one page) and DATA_DICTIONARY.tsv (74 rows:
  the lab day parts' fields, the checkpoint slot, the transport, the spill, the downtime records, the STATUS and SEAL lines).
- tests/test_register_v1.py: its R1-R4 checks and R2 teeth kept; adds feed's rules for the new files (R5 TOOL.json against
  live_layer.sh's subcommands, header usage, VERSION, Exit line, KEYS and Service line, and against bin/render_v1.py's plist; R6
  DATA_DICTIONARY.tsv sources and its tie to TOOL.json's fields_in; R7 the area pages with --area; R8 the card) and 15 planted faults
  (18 with --area), each caught. units runs it as before (no arguments: 4 unit tests).
- Found while writing the dictionary (kept, named, no code change): out_v3's docstring names the spill file METRICS_ALARMS_<YYYYmmddHH>.npz,
  the code writes the hour count since 1970 (as_of_us // 3,600,000,000); a spill file's code and coin columns are ids whose names live in
  the checkpoint, not in the file; submit's job header declares MEM_MB 4000 while units peaked 8,965 MB on the Mac on 31 Oct (LIVE4).
- live_layer.sh: VERSION V1.2.2 (no other line). code/ and tree/ unchanged.

## V1.2.1 (31 Oct 2026, LIVE4; TEST; a gate rule, no code change)
- V1.2's release job (J20265311) stopped at units: planted_run_twice_equal EQUAL FAIL, 2 differences, SHADOW_LOG.txt and
  SHADOW_LOG_WARM.txt, only the STATUS lines' process memory (RAM now / footprint, MB) differed between the two runs on the Mac (the VM's
  runs matched by chance). tests/ll/equality_gate_v1.py: a named rule reads 'RAM now <n> MB footprint <n> MB, peak <n> MB' as 'RAM <mb>' in the
  logs (as the seal child's pid); teeth 15 (ram_only EQUAL, status_rows_changed NOT EQUAL). LIVE_LIVE_LAYER_V1_2 stays HELD, never current.

## V1.2 (31 Oct 2026, LIVE4 helper for LIVE4; TEST, not merged, not released; DESIGN_live_layer_V1_2.md 2fcc5759, LIVE4 rulings 1-4)
- The FIRST
  of three refactor editions of the live layer's own code: base, settings and readers. Behaviour EQUAL to V1.1; no bug fixed (B1-B8 kept).
- code/ by layer (ARCHITECTURE.md 6.1): ll_l0_base, ll_l1_paths (every default folder of other teams' code: one place), ll_l1_settings
  (the shadow's DEFAULTS, ENV_*, load_settings, roster), ll_l2_pins (the PRICE rule by sha16), ll_l3_price, ll_l3_roster (the A1 roster
  switch), ll_l4_catalog (live_rows, seal_rows; the CLI stays in tree/, B2); every definition moved verbatim (verbatim_v1.py: 24 as they
  were, 24 listed: path defaults, a type annotation, a pyright comment, docstrings).
- The other 10 chain files copied into code/ with only path and import lines changed (tests/ll/copies_v1.py builds and checks them: 18
  texts, each with its reason): the entry (D1), a1_v3, out_v3, feed_v5 (names kept, D2), engine_v16 (D4: CODE_FILES names the V1.2 files),
  seal_v9 (REASONS from out_v3: one tuple), alarms_v4, ind_v2, flow_v1, band_v1. tree/team/LIVELAYER keeps every V1.1 file (the copies'
  sources, the older editions' tests and kits).
- render_v1.py: the plist's script and WorkingDirectory are code/ (test R4 updated). live_layer.sh: VERSION V1.2; units runs the V1.2 suites
  (register, copies, structure S01-S10, modules 29, gaps G1-G7, the moved feed test, 27 mutants, the gate's teeth, the scenario twice)
  and TEST2's L-T suites on code/'s engine and alarms; new `equal <settings> <old edition>` (the scenario on both, the gate, the
  cross-edition WARM both ways, the code teeth, verbatim).
- Proof (workspace, MERGE_NOTES_V1_2.md): V1.1 vs V1.2 EQUAL PASS 807 files (794 byte-identical, 13 by named rule); twice EQUAL; cross WARM
  EQUAL both ways; pyright 0 (gate; the copies' V1.1 text counted: 89); REGISTER.tsv (15 rows) and its guard.
- Found on the way (kept, named): B8 ind_v2's producer cache never hits with a '..' path; R9 a slot with an A1 roster switch is not
  readable across V1.1/V1.2; the design's ind/flow swap tooth is an equivalent fault.

## V1.1 (30-31 Oct 2026, LIVE4; TEST; plans team/LIVE4/wip/LIVE_V1_1_20261030/PLAN_V1_1.md, team/LIVE4/wip/RELEASE_ONLY_20261031/PLAN.md)
- The last dev-repo paths in the copies became
  paths inside this home (PATCHES_V1.json, applied by team/LIVE4/wip/RELEASE_ONLY_20261031/vendor_rows_v1.py to those rows only, so
  the home kit stays at its copied version): feed_v4 FEED_CODE_DEFAULT, band_v1 LAB3 default, LAB3 lab/paths.py MAC_FORENSICS,
  value_audit paths_v1.py REPO_FOR (both copies: its import looked at the dev repo when VOLAT_REPO_FOR was unset), and the six
  dev-repo values of the settings template (render writes this home's folders there). 10 PATH_ALLOW lines gone. Test M2: no code,
  script or table outside the tests names the dev repo (FAILS on the installed V1.0: 6 files).
- `submit units` wrote '# WRITES_300: 300 / # 4000_300: 4000' instead of '# WRITES_MB: 300 / # MEM_MB: 4000': the runner refuses a job without '# WRITES_MB: <integer>'. Fixed; test J1 in
  tests/test_live_layer_home_v1.py (FAILS on V1.0's live_layer.sh).
- render keeps every key of the plist as installed (installed_20261030/: ProcessType Interactive, RunAtLoad, ThrottleInterval 10 were
  dropped by V1.0's render), test R7; and writes into the new setting RENDER_DIR/<stamp>/ (V1.0 wrote the settings json the service
  reads into the OUT run folder, scratch; the 30 Oct switch copied it by hand to volat_release/Live/live_layer/launchd/), tests D1, D2.

## V1.0 (30 Oct 2026, LIVE4; TEST, not reviewed)
- 13:10 Berlin: the three home scripts now come from the home kit (team/RESEARCH/tools/home_kit, same bytes as before) and its tests
  (tests/test_home_kit_v1.py, 28 checks) run in units; `submit` takes the job's claim number and files <claim>_judge_LIVE4_live_layer_*.job.sh,
  checking live_layer.sh's sha16 at the job's start; PATH_ALLOW names the kit test's 5 planted texts.
- First home: copies (VENDOR.tsv, 203 rows) of the shadow as installed on 30 Oct (shadow v18, settings_shadow_v8.json; J20264055) and
  everything it and its suites load, found by import closures with the production python (jobs 20264056-58, 20264061), a static walk of
  the producers' imports, and by hand (c22: cusum package only).
- 14 patched copies (PATCHES_V1.json): alarms_v4 team root, feed_v5 feed code, price e_px2 and maker, seal v2/v4/v5/v8/v9 lab3, band_v1
  PCTMAKER and lab days, flow_v1 and ind v1/v2 producer folder, live book root (code and test).
- Own code: live_layer.sh, bin/render_v1.py, tests/test_live_layer_home_v1.py.
