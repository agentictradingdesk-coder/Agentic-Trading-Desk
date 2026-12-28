# CHANGELOG: Live/news_class (newest first)

## V1.6 (9 Dec 2026, Scribe, live layer owner): the crypto calendar also holds coin events dated by the exchange, read from the feed rows of the last 30 days (nc_l3_calendar.coin_events, called by calendar_items in news_class_run_v1.py at the start and each UTC day change): Binance [DELISTING], [new-listing] and [maintenance] announcements whose title carries a date and names coins or a network upgrade (stock and tokenized-share notices left out; "Postponed to" replaces the earlier day; the hour is not in the title, so "day only" at 00:00 UTC), and a Binance perpetual whose deliveryDate moves from the far future to a real time (its delisting, exact time). Also the public, keyless Bybit announcement lists of code/VENUE_EVENTS_V1.tsv, read by code/nc_l3_venues.py once a day: listings, delistings and network upgrades / hard forks / mainnets / token migrations with the time from the title, else the day, else (upgrades) the time written in the notice (at most 25 notices read a day); stock and TradFi notices left out; no guessed day. On 9 Dec: 47 Bybit events, mostly network upgrades with exact times (BSC v1.8.2 8 Dec 02:30 UTC, Celestia, Cosmos, Injective, Polygon...). OKX's public list was tried and left out (EEA list, months old, publish times only). Unlocks are still NOT covered: that needs an outside events source (CoinMarketCal, free key, the owner's account). Test: tests/test_coin_events_v1.py (5 cases from real titles). On the real feed of 10 Nov to 9 Dec: 6 events, 4 of them ahead (GLMR/PORTO margin delisting 14 Dec, HEI and MOVR perpetuals 14 Dec 09:00, GLMR/GNS/HEI/MOVR spot 22 Dec). Before: LIVE_NEWS_CLASS_V1_5.

## V1.5 (8 Dec 2026, Scribe, live layer owner): the crypto calendar (expiry rules and the macro rows) is rebuilt at every UTC day change, not only at the start (calendar_items in news_class_run_v1.py). Before, a process up 15 days built its expiries for start-7 d to start+31 d once, so on 8 Dec the 25 Dec quarterly expiry fell outside and the crypto calendar was empty. Test: tests/test_calendar_refresh_v1.py (start-built 0 crypto events in the 8 Dec window, rebuilt 2: CME and Deribit quarterly 25 Dec).

## V1.4 (6 Nov 2026, LIVE4 lane FEEDNEWS; TEST, HELD until review; 14:11Z copy once)
- The service's rosters are a release table: settings/data/roster/ROSTER_20261102.csv, copied once from the runner tree's
  knowledge/roster (sha16 61a18d1c8d12bd1e, 85 coins: the list in force today), listed in settings/data/DATA_MANIFEST.tsv. ROSTER_DIR is
  home-relative; news_class.sh makes it absolute (HOME_REL_KEYS), so the plist's --rosters names the installed release's own folder.
  live_watch J20270238 and J20270258 named the old folder as the service's one OUTSIDE read (ARCHITECTURE.md 5.5).
- New settings key TEST_ROSTER_DIR: the history rosters (every week since 2025) the copied tests and the change gate's scenario read;
  never the service. Code unchanged (code/ and tree/ byte-identical to V1.3.1); the change gate's scenario unchanged.
- A missing week keeps last week's list (the run script's roster_for_day: the newest dated on or before the day); a new week's list is a
  new release (REGISTER NC21).
- Tests first (fail on V1.3.1): tests/test_news_class_home_v1.py H1, D1, M3. ARCHITECTURE 5.5 and D8; TOOL.json V1.4.
- R1 review asks (REVIEW_V1_4_R1.md, LIVE4_REVIEW, PASS WITH ASKS): the 57 history rosters copied once into tests/fixtures/roster
  (MANIFEST_ROSTER.tsv) and TEST_ROSTER_DIR home-relative, so the release's own tests read nothing outside it; the roster in force on a day
  is ONE function, nc_l2_inputs.roster_in_force (it was written three times: news_class_run_v1 twice, history_run_v1 once; same answers),
  with its test W1 (a missing week keeps last week's list); '..' in a home-relative value refused (H2); M3 prints the right values; the
  release carries no .twins/ and no review file (moved to homes/_twins/news_class_V1_4 and team/LIVE4/notes before the release json).

- LIVE_NEWS_CLASS_V1_3_1 (2 Nov 2026, RELEASE): pages only, code byte-identical to LIVE_NEWS_CLASS_V1_3.
## V1.3 (31 Oct 2026, LIVE4; TEST; docs and a guard, no code change)
- Make it easy for the agent that adds anything next (the team's pattern: AGENTS.md + TSV registers).
  New agent files: REGISTER.tsv (what to add, change or read, with the exact files, functions and tests),
  DATA_DICTIONARY.tsv (every output field, its meaning sourced to the module that writes it); TOOL.json and TOOL_CARD.md
  checked against the code (exit 2 on bad settings added; a dictionaries block; card corrections).
- tests/test_register_v1.py (the feed guard R1-R7, its own teeth; the same bytes in news_feed, news_class, feed_refill),
  run by units as agent_files_guard. Code unchanged (the ship job proves code/ and tree/ byte-equal to V1.2). Made by a LIVE4 helper.

## V1.2 (31 Oct 2026, LIVE4; TEST; plan team/LIVE4/wip/REFACTOR_20261031/PLAN.md)
- The same behaviour as V1.1, the code restructured by layer (ARCHITECTURE.md, made from ARCHITECTURE_TEMPLATE_V1 87a291ab): the
  classifier's own code, tables and tests moved from tree/team/RESEARCH/tools/news_class to code/ and tests/ (D1). news_class.py's 684
  lines became nc_l0_base, nc_l1_settings, nc_l3_classify, nc_l3_values, nc_l3_budget, nc_l3_calendar and nc_l4_store; history_run_v1's
  readers and gold_draw_v1's reading, drawing and writing halves went to nc_l2_inputs, nc_l3_gold and nc_l4_store. Every body was moved,
  not rewritten: tests/verbatim_v1.py finds 81 definitions identical to V1.1's and lists the 22 new or changed ones with their reasons.
- news_class.py keeps only the public names (TEST1's interface; FAST and MUTANT the same objects) (D6). Settings is typed (D3): pyright
  51 errors (V1.1) -> 0. One code identity (D2): MANIFEST.json code_sha16, now.json tool_sha and the history and gold receipts carry
  nc_l0_base.code_sha16 (sha256 over code/*.py); V1.1 wrote each writing file's own sha16. The gold draw reads the rosters with the one
  roster reader (D4). Module names carry the prefix nc_ (D5: news_feed's reader copy brings its own l0_base). V1.1's unused `_CODES` gone.
- The feed's reader: news_feed V1.2's (tree/team/LIVE4/homes/news_feed/code: news_feed_read.py, l0_base.py), not V1.1's four files.
- Tests: TEST1's tests unchanged but two path lines of its kit (the code in code/, the copies in tree/); BUILD1's four script tests moved
  to tests/ (their code path line; test_fast_path's mutant names nc_l3_classify); TEST1's 37 mutants re-anchored to the files their lines
  now live in (D8): the same results, each killed by the same tests as on V1.1. New: test_structure_v1.py (S01-S07: layers, one
  definition, nothing unused, one import style, no seal date and no rule word in any module), the change gate (equality_scenario_v1.py,
  equality_gate_v1.py: 1,799 files, 1,261 byte-identical, 538 equal but the code identity, 0 different) and `news_class.sh equal`;
  `units` runs the scenario twice (every byte equal).
- Found, not changed (ARCHITECTURE.md section 19): minute_values raises TypeError when two calendar releases share their time and
  known_since (MACROCAL V4: 14 GDP/PCE pairs); the live service never calls it.

## V1.1 (30-31 Oct 2026, LIVE4; TEST; plans team/LIVE4/wip/LIVE_V1_1_20261030/PLAN_V1_1.md, team/LIVE4/wip/RELEASE_ONLY_20261031/PLAN.md)
- value_audit L0 paths_v1.py REPO_FOR: this
  home's tree, not the dev repo (the news reader imports it; with VOLAT_REPO_FOR unset its import looked at the dev repo).
  PATCHES_V1.json, applied by team/LIVE4/wip/RELEASE_ONLY_20261031/vendor_rows_v1.py to that row only (the home kit stays at its
  copied version). 2 PATH_ALLOW lines gone. Test M2: no code, script or table outside the tests names the dev repo (FAILS on V1.0).
- tests/run_teeth_real_v1.py copied again from the dev tree (4fff0b9c: the drop_no_title mutant on adapters_v1.py's line as it is
  since 23 Oct, LIVE4 30 Oct 18:3xZ; the home still held c0298b7c), by vendor_rows_v1.py (that row only).
- `submit units` wrote '# WRITES_100: 100 / # 2000_100: 2000' instead of '# WRITES_MB: 100 / # MEM_MB: 2000': the runner refuses a job without '# WRITES_MB: <integer>'. Fixed; test J1 in
  tests/test_news_class_home_v1.py (FAILS on V1.0's news_class.sh).
- render keeps every key of the plist as installed (installed_20261030/: ProcessType, LowPriorityIO, RunAtLoad, ThrottleInterval were
  dropped by V1.0's render; the 30 Oct switch plist was built by hand from the installed one instead). Test R6.
- tests/run_teeth_real_v1.py (TEST1's, dev tree; LIVE4 CLAIM 30 Oct 18:34:16Z, TEST1 silent since 24 Oct): the mutant drop_no_title names
  adapters_v1.py's line as it is since 23 Oct 15:04Z (html.unescape); it was PATCH_MISSED, now KILLED by T34 (J20264541: control 67
  passed, 37 mutants all KILLED or named EQUIVALENT). units: the exception is gone (36 KILLED needed).

## V1.0 (30 Oct 2026, LIVE4; TEST, not reviewed)
- 13:35 Berlin, after J20264072 (release refused: run_teeth_real_v1 rc 1): 35 mutants KILLED, drop_gdelt_cap EQUIVALENT (TEST1's own
  verdict), drop_no_title PATCH_MISSED (adapters_v1.py changed 23 Oct 17:11, after the patch text; the same in the dev tree). `units` now
  requires control green and every mutant KILLED or EQUIVALENT except that one named mutant (at least 35 KILLED); TEST1 to redo its patch.
- 13:10 Berlin: the three home scripts now come from the home kit (team/RESEARCH/tools/home_kit, same bytes as before) and its tests
  (tests/test_home_kit_v1.py, 28 checks) run in units; `submit` takes the job's claim number and files <claim>_judge_LIVE4_news_class_*.job.sh,
  checking news_class.sh's sha16 at the job's start; PATH_ALLOW names the kit test's 5 planted texts.
- 13:05 Berlin, after J20264069 (UNITS FAIL): (1) ISOLATION FAILED on 36 data files under the runtime tree (35 weekly rosters read by
  T09, the Binance CMS history read by test_adapter_a4 A6), named in the copied tests by Mac path: 3 new patches make them the settings'
  ROSTER_DIR and CLASS_ROOT/inputs (exported as NEWS_ROSTER_DIR, NEWS_A4); the isolation allow list now holds the settings' data folders
  (NEWS_ROOT, CLASS_ROOT, ROSTER_DIR, FOR_ROOT) besides the home and the run folder: data, never code. (2) run_teeth_v1 (the toy
  reference) fails its control on T68-T70 (D08, added after the toy): replaced by TEST1's run_teeth_real_v1 (receipt TEETH_REAL_V1_run3:
  control 67 passed); the toy run is left out with that reason. `units` now needs NEWS_ROOT CLASS_ROOT ROSTER_DIR FOR_ROOT.
- First home: copies of the tool as it runs on 30 Oct (J20264055) found by import closures with the production python (jobs 20264056-58) and by hand.
- Machine paths: 4 patches in 3 copies: the run script's FEED_HOME and READER_HOME, history_run's READER_HOME, the news reader's sys.path line: each now a path inside this home; 28 allowed path lines (docstrings, real-data test inputs, provenance; several marked to verify in review).
- Own code: news_class.sh, tests/test_news_class_home_v1.py, bin/render_v1.py.
