# tree/: the copied folders of Live/feed (dev tree layout; exact copies listed in ../VENDOR.tsv)

| folder | owner | use here |
|---|---|---|
| team/FEED/code | FEED (LIVE4) | the signed recorder (feed_v2_*), gatekeeper V3 and V4, the release suites' code |
| team/FEED/release_v17_1 | FEED (LIVE4) | FEED-HL recorder (feed_v17_hl_main) and the V1_7 twin feed_v17_main |
| team/FEED/release_v17_1_1 | FEED (LIVE4) | health service (feed_v17_1_health_main; DISKS patched to a setting) |
| team/FEED/release_v17_2 | FEED (LIVE4) | FEED-A recorder as installed (feed_v17_2_main with the live gap fill and the 29 Oct re-anchor) |
| team/FEED/release_v17_3_2 | FEED (LIVE4) | availability lane (feed_v17_3_avail) and its exact check (sys.path patched to this home) |
| team/FEED/code_v17_test, code_v17_1_test, code_v17_2_test, code_v17_3_test | FEED (LIVE4) | the TEST builds the release suite imports (same code as the releases at their release time; RELEASE_*.tsv pin both) |
| team/FEED/tests, tests/gate_v4_test2, tests_v17 | FEED (LIVE4) | the suites feed.sh units runs; the T1-T27 harness is NOT copied (feedkit_harness_v1 and feedkit_fakex_v1 are, as imports of the unit tests) |
| team/FEED/launchd | FEED (LIVE4) | settings_prod.json (render's template) and installed_20261030/ (the plists as installed on 30 Oct: documents) |
| team/LIVE4/wip/ANCHOR_FIX_20261029 | LIVE4 | the re-anchor fix's unit and wiring tests and mutants (landed 29 Oct 19:21Z, J20263933) |
| team/BUILD/build_v1 | BUILD | build_feed_adapter.py, read as text by test_v16_contract_adapter |
| team/RESEARCH/tools/labcore | LEAD (labcore) | the package marker and jobgate (gate_wait) the gate V4 test interface imports; jobgate's GATE patched to LABCORE_GATE |
