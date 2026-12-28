# team/LIVELAYER/tests (TEST2): the live layer's tests, written from ARCH_LIVE_LAYER_V3 716edd7f before any engine code

V2 (22 Oct 12:50Z, LAB1 rulings 12:25:02Z Q1, 12:27:37Z, 12:29:40Z): the planted EXPECTATIONS come from the producers' own code
(expect_v1.py: PRICE = bins_3s_v2 c835e40a, A1 = prod_A1_v3 98349a4f day() on the rows written as Tardis files, A01/A02 = SCOUT's
sums60/find/find_episode on those arrays); numbers compared at lab_days' types, never by repr. Run: `python3 run_all_v2.py`, env
LIVELAYER_A1PROD (default testbed/value_audit/code) and LIVELAYER_PX3S (default team/PRICES/code/e_px2) beside the two below.
The engine interface is livelayer_iface_v2.py (v1 + reason/vstale on value rows, exchange strings on rows). The v1 files are kept.

- Plan: team/BUILDTEST/TEST2/TEST_PLAN_LIVE_V1.md (each test, what it proves, the V3 section, the planted case, the pass line).
- Run all: `python3 run_all_v1.py <team/RESEARCH/tools/alarms>` with env LIVELAYER_C22=<c22 import root> (default: BED's frozen c22).
- On LIVE4's engine: env LIVELAYER_ENGINE=<path to a .py with make_engine(cfg)>; the interface is livelayer_iface_v1.py.
- Without it the CONTROL runs on oracle_v1.py (TEST2's reading of V3 and the cards; never a source of values) and each MUTANT is the
  oracle with one planted fault: every mutant must make its test FAIL.
- test_oracle_v1.py proves the oracle equals the cards' landed code (SCOUT a01_onset_v2 ffe90db2, a02_climax_v3 ded5b361; c22 driver).
- ref/: the L-T1 reference fires (engineering only: purpose check, fires only; research never reads them).
- Files: livelayer_iface_v1.py (the interface), oracle_v1.py, planted_v1.py (planted cases), lt_common_v1.py (the one report line),
  test_LT<n>_<name>.py (17 tests), run_all_v1.py.
