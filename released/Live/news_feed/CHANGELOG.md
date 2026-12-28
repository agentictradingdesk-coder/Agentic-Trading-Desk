# CHANGELOG: Live/news_feed (newest first)

- LIVE_NEWS_FEED_V1_3_1 (2 Nov 2026, RELEASE): pages only, code byte-identical to LIVE_NEWS_FEED_V1_3.
## V1.3 (31 Oct 2026, LIVE4; TEST; docs and a guard, no code change)
- Make it easy for the agent that adds anything next (the team's pattern: AGENTS.md + TSV registers).
  New agent files: REGISTER.tsv (what to add, change or read, with the exact files, functions and tests),
  DATA_DICTIONARY.tsv (every output field, its meaning sourced to the module that writes it); TOOL.json and TOOL_CARD.md
  checked against the code (exit 2 on bad settings added; a dictionaries block; card corrections).
- tests/test_register_v1.py (the feed guard R1-R7, its own teeth; the same bytes in news_feed, news_class, feed_refill),
  run by units as agent_files_guard. Code unchanged (the ship job proves code/ and tree/ byte-equal to V1.2). Made by a LIVE4 helper.

## V1.2 (31 Oct 2026, LIVE4; TEST; plan team/LIVE4/wip/REFACTOR_20261031/PLAN.md)
- Behaviour unchanged (the change gate EQUAL).
- The feed's own code moved from tree/ (copies of team/LIVE4/tools/news_feed and team/LIVE4/scripts/news) to code/, by layer:
  l0_base, l2_readback, l2_net, l2_collectors, news_feed_read, l3_rules, l4_store, l5_feed, news_feed (ARCHITECTURE.md 6.1). This home
  is the code's only source; the dev tree's folders stay as V1.1 history.
- Left the runtime (unused by the feed): news_core_v2 (all but fold, SEEN_DAYS, FAILS_RED: the coin matcher, the watcher, day files),
  news_watch_v1 (all but load_agg and the collector map), news_feed.day_start_us (never called), PULL_CLASS_HOMES_V1.json (never opened).
  The five names used moved into code/ with the same bodies.
- The per-source counters are a typed record (l3_rules.SourceState): pyright errors 16 (V1.1) -> 0 (code/, Python 3.11).
- `--catalog` prints the catalog to stdout (V1.1 wrote into the code folder: nothing is written inside a release now).
- Tests: TEST1's 25 run unchanged against code/ (only their location line); F18b added (the mutants on the real code showed F18's first
  failing write is a list file, so F18 never reached a segment: write_in_place survived on the real code); test_structure_v1.py (S01-S06:
  layers, one definition, nothing unused, one import style, catalog bytes, a layer for every module); run_mutants_real_v1.py (the 14
  guards planted in the real code, all killed); the change gate: equality_scenario_v1.py, collectors_scenario_v1.py, equality_gate_v1.py
  and `news_feed.sh equal <settings> <old edition>`; units runs the planted engine run twice (EQUAL).
- In the workspace (31 Oct 07:3xZ, Python 3.13): units PASS (32 pytest, teeth 14/14, real mutants 14/14, twice EQUAL 5,107 files,
  ISOLATION OK); equal vs V1.1: engine 5,107 files EQUAL (sha16 bc6dd977e9740f96), collectors 192 answers EQUAL (3355a0e5d0999348).
- Found, not changed (behaviour, each its own edition on the owner's word; ARCHITECTURE.md 19): fedreg counts a day without documents as a
  failed poll (EmptyAnswer, RED from 00:00Z until the day's first document); F26 (collectors on saved real pages) still owed.

## V1.1 (30-31 Oct 2026, LIVE4; TEST; plans team/LIVE4/wip/LIVE_V1_1_20261030/PLAN_V1_1.md, team/LIVE4/wip/RELEASE_ONLY_20261031/PLAN.md)
- settings: GATE_FILE=.../_feed_ssd/feed_gate/
  BACKFILL_GATE.txt (the gate folder moved out of the dev repo's team/FEED/stops, which stays as a link to it; feed V1.2). Test M1:
  the Mac settings name no path in the dev repo (FAILS on V1.0).
- `submit units` wrote '# WRITES_100: 100 / # 2000_100: 2000' instead of '# WRITES_MB: 100 / # MEM_MB: 2000': the runner refuses a job without '# WRITES_MB: <integer>'. Fixed; test J1 in
  tests/test_news_feed_home_v1.py (FAILS on V1.0's news_feed.sh).
- render keeps every key of the plist as installed (installed_20261030/: ProcessType, LowPriorityIO, RunAtLoad, ThrottleInterval were
  dropped by V1.0's render; the 30 Oct switch plist was built by hand from the installed one instead). Test R6.

## V1.0 (30 Oct 2026, LIVE4; TEST, not reviewed)
- 13:10 Berlin: the three home scripts now come from the home kit (team/RESEARCH/tools/home_kit, same bytes as before) and its tests
  (tests/test_home_kit_v1.py, 28 checks) run in units; `submit` takes the job's claim number and files <claim>_judge_LIVE4_news_feed_*.job.sh,
  checking news_feed.sh's sha16 at the job's start; PATH_ALLOW names the kit test's 5 planted texts.
- First home: copies of the tool as it runs on 30 Oct (J20264055) found by import closures with the production python (jobs 20264056-58) and by hand.
- Machine paths: none (0 copies patched); 7 allowed path lines (docstrings, the aggregator's own main default, the pull homes record).
- Own code: news_feed.sh, tests/test_news_feed_home_v1.py, bin/render_v1.py.
