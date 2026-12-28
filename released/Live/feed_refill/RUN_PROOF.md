# RUN_PROOF: Live/feed_refill LIVE_FEED_REFILL_V1_3

Verdict: PASS: tested once on the Mac from the HELD install (the dev tree and GitHub forbidden), its code byte-identical to the old edition (a docs edition); this GitHub copy holds the same bytes (check)

Release: RELEASE_LIVE_FEED_REFILL_V1_3.json (sha16 b8a2b8acfac576e1). Runner job 20265316, receipts team/LIVE4/notes/receipts/q_20265316/ in the dev tree. Process: rule book V20 0.20.

## Checks
- [x] units from the install: UNITS PASS
- [x] units from the install: ISOLATION OK
- [x] equal vs the old edition: EQUAL PASS, or NO CODE CHANGE (the code byte-identical: a docs edition)
- [x] real run: SAME (when the job has one)
- [x] GitHub copy check: CHECK OK (its files are the release, by sha16)

## Job log lines
```
[2026-10-31T15:08:33Z] feed_refill feed_refill.sh 56180acd1426d651 REGISTER.tsv f24bc89752c7ee2f DATA_DICTIONARY.tsv e1fe4d44f4303b23 TOOL.json a40e84d9314c7714 guard ebf3e8468406f62f
[2026-10-31T15:08:33Z] feed_refill DEV check rc 0 | CHECK OK
[2026-10-31T15:08:33Z] feed_refill release LIVE_FEED_REFILL_V1_3 rc 0 | RELEASE written: RELEASE_LIVE_FEED_REFILL_V1_3.json, 50 files, sha16 b8a2b8acfac576e1
[2026-10-31T15:08:33Z] feed_refill HELD install LIVE_FEED_REFILL_V1_3 rc 0 | PUBLISHED: RELEASE_LIVE_FEED_REFILL_V1_3.json, 51 files, 51 copied now, 0 already there -> ${HOME_DIR}/volat_release/Live/feed_refill/LIVE_FEED_REFILL_V1_3
[2026-10-31T15:08:34Z] feed_refill INSTALL check rc 0 | CHECK OK
[2026-10-31T15:08:47Z] feed_refill INSTALL units rc 0 | agent_files_guard                      rc 0 | AGENT FILES OK (feed_refill): 0 problems; teeth 12 of 12; area pages not checked (give --area) ISOLATION OK: no Python process opened a file under ${HOME_DIR}/dev outside this home UNITS PASS | ${DATA_DRIVE}/ju | peak 121 MB
[2026-10-31T15:08:47Z] feed_refill INSTALL files written into the copy by the runs: 0
[2026-10-31T15:08:47Z] feed_refill vs LIVE_FEED_REFILL_V1_2: NO CODE CHANGE: 11 files differ, all agent files
[2026-10-31T15:08:47Z] feed_refill GitHub old folder moved whole to ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LIVE4/homes/_twins/github/feed_refill_before_LIVE_FEED_REFILL_V1_3_20261031T150847Z
[2026-10-31T15:08:48Z] feed_refill GitHub publish rc 0 | PUBLISHED: RELEASE_LIVE_FEED_REFILL_V1_3.json, 51 files, 51 copied now, 0 already there -> ${HOME_DIR}/Documents/GitHub/Trading/Live/feed_refill
[2026-10-31T15:08:48Z] feed_refill GITHUB check rc 0 | CHECK OK
[2026-10-31T15:08:48Z] feed_refill RUN_PROOF rc 1 | NOT PROVEN feed_refill ${HOME_DIR}/Documents/GitHub/Trading/Live/feed_refill/RUN_PROOF.md
[2026-10-31T15:08:48Z] feed_refill RUN_PROOF.md into LIVE_FEED_REFILL_V1_3 rc 0: GitHub c02904b37f15aa10 release c02904b37f15aa10
[2026-10-31T15:08:48Z] feed_refill commit list rc 0 | FILES 10 under Live/ | by kind A=4 M=5 R=1
[2026-10-31T15:08:50Z] feed_refill commit and push rc 0 | [main b1e4df8] Live/feed_refill LIVE_FEED_REFILL_V1_3: the agent files (REGISTER, DATA_DICTIONARY, TOOL.json, TOOL_CARD, the guard), no code change vs LIVE_FEED_REFILL_V1_2 (job 20265316) $ git push   | DONE
[2026-10-31T15:08:50Z] feed_refill current -> LIVE_FEED_REFILL_V1_3 (previous kept: current.prev_20261031T150850Z -> LIVE_FEED_REFILL_V1_2); the service keeps running LIVE_FEED_REFILL_V1_2's identical code
```

## From the install: units
```
UNITS feed_refill V1.3 from ${HOME_DIR}/volat_release/Live/feed_refill/LIVE_FEED_REFILL_V1_3
home_fingerprints                      rc 0 | CHECK OK: 6 copies checked, release RELEASE_LIVE_FEED_REFILL_V1_3.json (no dev tree here: drift not checked); 0 home changes, 0 dev drifts
machine_path_scan                      rc 0 | PATH SCAN OK: 29 files scanned, 0 machine paths outside PATH_ALLOW.tsv, 5 allowed lines
home_own_tests                         rc 0 | TESTS PASS (0 failing)
home_kit                               rc 0 | PASS: 28 checks passed, 0 failed
tests/test_run_vision_refill_v1        rc 0 | OK
tests/test_run_vision_aggrefill_v1     rc 0 | OK
tests/test_structure_v1                rc 0 | 6 passed in 0.05s
agent_files_guard                      rc 0 | AGENT FILES OK (feed_refill): 0 problems; teeth 12 of 12; area pages not checked (give --area)
tests/run_mutants_real_v1              rc 0 | END mutants on the real code: 14, ALL KILLED, control green
planted_run_1                          rc 0 | SCENARIO ${HOME_DIR}/volat_release/Live/feed_refill/LIVE_FEED_REFILL_V1_3/code reports 6 errors 11 real marks 4 calls 31 gates 31
planted_run_2                          rc 0 | SCENARIO ${HOME_DIR}/volat_release/Live/feed_refill/LIVE_FEED_REFILL_V1_3/code reports 6 errors 11 real marks 4 calls 31 gates 31
planted_run_twice_equal                rc 0 | EQUAL: 38 files, 38 byte-identical, 0 equal but the code that wrote them (each side names its own), 0 different
ISOLATION OK: no Python process opened a file under ${HOME_DIR}/dev outside this home
UNITS PASS | ${DATA_DRIVE}/judge_scratch/work_LIVE4/feed_refill_home/feed_refill_units_20261031T150834Z
```

## From the install: equal
```
```

## No code change (the new install against the old one)
```
differing: .twins/RELEASE_LIVE_FEED_REFILL_V1_2.json, CHANGELOG.md, DATA_DICTIONARY.tsv, REGISTER.tsv, RELEASE_LIVE_FEED_REFILL_V1_2.json, RELEASE_LIVE_FEED_REFILL_V1_3.json, RUN_PROOF.md, TOOL.json, TOOL_CARD.md, feed_refill.sh, tests/test_register_v1.py
NO CODE CHANGE: 11 files differ, all agent files
```

## Real run
```
```

## This GitHub copy: check
```
GATE RUN (${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_gate/BACKFILL_GATE.txt: the refill waits while it reads PAUSE)
PYTHON 3.11.3 pyarrow 25.0.0
FEED_ROOT ok ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2
CACHE_TRADES ok /Volumes/SEAGATE8/volat_archive/binance_vision_trades_um
CACHE_AGG ok /Volumes/SEAGATE8/volat_archive/binance_vision_aggtrades_um
REFILL_OUT ok ${DATA_DRIVE}/research/current/feed_refill
MARKS newest marks_2026-10-30.tsv
OUT ok ${DATA_DRIVE}/judge_scratch/work_LIVE4/feed_refill_home
FORBID ${HOME_DIR}/dev
CHECK OK: 6 copies checked, release RELEASE_LIVE_FEED_REFILL_V1_3.json (no dev tree here: drift not checked); 0 home changes, 0 dev drifts
PATH SCAN OK: 29 files scanned, 0 machine paths outside PATH_ALLOW.tsv, 5 allowed lines
CHECK OK
```
