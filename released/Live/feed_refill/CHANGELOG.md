# CHANGELOG: Live/feed_refill (newest first)

- LIVE_FEED_REFILL_V1_3_1 (2 Nov 2026, RELEASE): pages only, code byte-identical to LIVE_FEED_REFILL_V1_3.
## V1.3 (31 Oct 2026, LIVE4; TEST; docs and a guard, no code change)
- Make it easy for the agent that adds anything next (the team's pattern: AGENTS.md + TSV registers).
  New agent files: REGISTER.tsv (what to add, change or read, with the exact files, functions and tests),
  DATA_DICTIONARY.tsv (every output field, its meaning sourced to the module that writes it); TOOL.json and TOOL_CARD.md
  checked against the code (exit 2 on bad settings added; a dictionaries block; card corrections).
- tests/test_register_v1.py (the feed guard R1-R7, its own teeth; the same bytes in news_feed, news_class, feed_refill),
  run by units as agent_files_guard. Code unchanged (the ship job proves code/ and tree/ byte-equal to V1.2). Made by a LIVE4 helper.

## V1.2 (31 Oct 2026, LIVE4; TEST: refactor with Serena, every tool defined by the architecture template; plan team/LIVE4/wip/REFACTOR_20261031/PLAN.md)
- The same behaviour as V1.1, the code restructured by layer (ARCHITECTURE.md, from ARCHITECTURE_TEMPLATE_V1 87a291ab): the runners'
  own code moved from tree/team/FEED/vision_refill_v1 to code/ (D1): fr_l0_base (paths, pin, columns, sha16, code_sha16, day_start_ns),
  fr_l2_inputs (the library loader, the gated opener, the aggTrade holes, fetch and zip reader), fr_l3_rules (dec_plain, check_out,
  pick), fr_l4_store (one parquet writer for both streams, one report writer: D4), and the two runners (run, main). tests/verbatim_v1.py:
  13 definitions identical to V1.1's, 16 new or changed listed with their reasons. V1.1's unused RECORDER_GATE gone.
- The reports' `code` keeps V1.1's keys and adds code_sha16 (the whole code/: D2). pyright 4 errors (V1.1) -> 0 (a typed spec guard,
  setattr for the library's dec).
- The refill run's isolation allows the settings' data (FEED_ROOT, GATE_FILE: D6): V1.1's 30 Oct refill (J20264987) said ISOLATION
  FAILED for reading the marks and the gate it must read.
- Tests: the two test files moved to tests/ (their code path line); test_bad_day_refused also refuses a 7-digit day (the mutant
  day_check_dropped survived without it). New: test_structure_v1.py (S01-S06), run_mutants_real_v1.py (14 mutants, all killed), the change
  gate (equality_scenario_v1.py, equality_gate_v1.py: 38 files, 28 byte-identical, 10 reports equal but their code field) and `equal`;
  `units` runs the scenario twice (every byte equal).

## V1.1 (31 Oct 2026, LIVE4; TEST; plan team/LIVE4/wip/RELEASE_ONLY_20261031/PLAN.md)
- settings: GATE_FILE=.../_feed_ssd/feed_gate/
  BACKFILL_GATE.txt (the gate folder moved out of the dev repo's team/FEED/stops, which stays as a link to it; feed V1.2). Test M1:
  the Mac settings name no path in the dev repo (FAILS on V1.0). Code unchanged.

## V1.0 (30 Oct 2026, LIVE4; TEST, not reviewed)
- 13:10 Berlin: the three home scripts now come from the home kit (team/RESEARCH/tools/home_kit, same bytes as before) and its tests
  (tests/test_home_kit_v1.py, 28 checks) run in units; `submit` takes the job's claim number and files <claim>_judge_LIVE4_feed_refill_*.job.sh,
  checking feed_refill.sh's sha16 at the job's start; PATH_ALLOW names the kit test's 5 planted texts.
- First home: copies of the tool as it runs on 30 Oct (J20264055) found by import closures with the production python (jobs 20264056-58) and by hand.
- Machine paths: none (0 copies patched, no machine path in its code).
- Own code: feed_refill.sh, tests/test_feed_refill_home_v1.py.
