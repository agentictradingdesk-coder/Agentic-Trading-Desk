# RUN_PROOF: Live/news_feed LIVE_NEWS_FEED_V1_3

Verdict: PASS: tested once on the Mac from the HELD install (the dev tree and GitHub forbidden), its code byte-identical to the old edition (a docs edition); this GitHub copy holds the same bytes (check)

Release: RELEASE_LIVE_NEWS_FEED_V1_3.json (sha16 61c9af30357425b7). Runner job 20265314, receipts team/LIVE4/notes/receipts/q_20265314/ in the dev tree. Process: rule book V20 0.20.

## Checks
- [x] units from the install: UNITS PASS
- [x] units from the install: ISOLATION OK
- [x] equal vs the old edition: EQUAL PASS, or NO CODE CHANGE (the code byte-identical: a docs edition)
- [x] real run: SAME (when the job has one)
- [x] GitHub copy check: CHECK OK (its files are the release, by sha16)

## Job log lines
```
[2026-10-31T15:03:36Z] news_feed news_feed.sh 20ae54bcf06f6102 REGISTER.tsv 13e49ac5a94fdfd1 DATA_DICTIONARY.tsv 3ccb86b030a495a0 TOOL.json 54e2bb942100b86c guard ebf3e8468406f62f
[2026-10-31T15:03:36Z] news_feed DEV check rc 0 | CHECK OK
[2026-10-31T15:03:36Z] news_feed REUSE the HELD install LIVE_NEWS_FEED_V1_3 made by an earlier job of this edition (RELEASE_LIVE_NEWS_FEED_V1_3.json 61c9af30357425b7, the same bytes in the install; its tests run again below)
[2026-10-31T15:03:36Z] news_feed INSTALL check rc 0 | CHECK OK
[2026-10-31T15:04:28Z] news_feed INSTALL units rc 0 | agent_files_guard                      rc 0 | AGENT FILES OK (news_feed): 0 problems; teeth 13 of 13; area pages not checked (give --area) ISOLATION OK: no Python process opened a file under ${HOME_DIR}/dev outside this home UNITS PASS | ${DATA_DRIVE}/judg | peak 102 MB
[2026-10-31T15:04:28Z] news_feed INSTALL files written into the copy by the runs: 0
[2026-10-31T15:04:28Z] news_feed vs LIVE_NEWS_FEED_V1_2: NO CODE CHANGE: 11 files differ, all agent files
[2026-10-31T15:04:28Z] news_feed GitHub old folder moved whole to ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LIVE4/homes/_twins/github/news_feed_before_LIVE_NEWS_FEED_V1_3_20261031T150428Z
[2026-10-31T15:04:28Z] news_feed GitHub publish rc 0 | PUBLISHED: RELEASE_LIVE_NEWS_FEED_V1_3.json, 63 files, 63 copied now, 0 already there -> ${HOME_DIR}/Documents/GitHub/Trading/Live/news_feed
[2026-10-31T15:04:28Z] news_feed GITHUB check rc 0 | CHECK OK
[2026-10-31T15:04:28Z] news_feed RUN_PROOF rc 1 | NOT PROVEN news_feed ${HOME_DIR}/Documents/GitHub/Trading/Live/news_feed/RUN_PROOF.md
[2026-10-31T15:04:29Z] news_feed RUN_PROOF.md into LIVE_NEWS_FEED_V1_3 rc 0: GitHub 51c034e060a671c9 release 51c034e060a671c9
[2026-10-31T15:04:29Z] news_feed commit list rc 0 | FILES 10 under Live/ | by kind A=4 M=5 R=1
[2026-10-31T15:04:31Z] news_feed commit and push rc 0 | [main 38851d2] Live/news_feed LIVE_NEWS_FEED_V1_3: the agent files (REGISTER, DATA_DICTIONARY, TOOL.json, TOOL_CARD, the guard), no code change vs LIVE_NEWS_FEED_V1_2 (job 20265314) $ git push  (rc 0) | DONE
[2026-10-31T15:04:31Z] news_feed current -> LIVE_NEWS_FEED_V1_3 (previous kept: current.prev_20261031T150431Z -> LIVE_NEWS_FEED_V1_2); the service keeps running LIVE_NEWS_FEED_V1_2's identical code
```

## From the install: units
```
UNITS news_feed V1.3 from ${HOME_DIR}/volat_release/Live/news_feed/LIVE_NEWS_FEED_V1_3
home_fingerprints                      rc 0 | CHECK OK: 8 copies checked, release RELEASE_LIVE_NEWS_FEED_V1_3.json (no dev tree here: drift not checked); 0 home changes, 0 dev drifts
machine_path_scan                      rc 0 | PATH SCAN OK: 37 files scanned, 0 machine paths outside PATH_ALLOW.tsv, 10 allowed lines
home_own_tests                         rc 0 | TESTS PASS (0 failing)
home_kit                               rc 0 | PASS: 28 checks passed, 0 failed
tests/test_news_feed_v1+structure      rc 0 | 32 passed in 0.71s
agent_files_guard                      rc 0 | AGENT FILES OK (news_feed): 0 problems; teeth 13 of 13; area pages not checked (give --area)
tests/run_teeth_v1                     rc 0 | END teeth: 14 mutants, ALL KILLED, control green
tests/run_mutants_real_v1              rc 0 | END mutants on the real code: 14, ALL KILLED, control green
planted_run_twice_equal                rc 0 | EQUAL: 5107 files byte-identical (all files sha16 bc6dd977e9740f96)
ISOLATION OK: no Python process opened a file under ${HOME_DIR}/dev outside this home
UNITS PASS | ${DATA_DRIVE}/judge_scratch/work_LIVE4/news_feed_home/news_feed_units_20261031T150336Z
```

## From the install: equal
```
```

## No code change (the new install against the old one)
```
differing: .twins/RELEASE_LIVE_NEWS_FEED_V1_2.json, CHANGELOG.md, DATA_DICTIONARY.tsv, REGISTER.tsv, RELEASE_LIVE_NEWS_FEED_V1_2.json, RELEASE_LIVE_NEWS_FEED_V1_3.json, RUN_PROOF.md, TOOL.json, TOOL_CARD.md, news_feed.sh, tests/test_register_v1.py
NO CODE CHANGE: 11 files differ, all agent files
```

## Real run
```
```

## This GitHub copy: check
```
PYTHON 3.11.3 pytest 7.3.1
NEWS_ROOT ok ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/news_v1
LOGS ok ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/news_v1/logs
GATE RUN (${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_gate/BACKFILL_GATE.txt)
AGGREGATOR ok 41bc350b2e766a8e (the pin news_feed.py checks)
OUT ok ${DATA_DRIVE}/judge_scratch/work_LIVE4/news_feed_home
FORBID ${HOME_DIR}/dev
CHECK OK: 8 copies checked, release RELEASE_LIVE_NEWS_FEED_V1_3.json (no dev tree here: drift not checked); 0 home changes, 0 dev drifts
PATH SCAN OK: 37 files scanned, 0 machine paths outside PATH_ALLOW.tsv, 10 allowed lines
CHECK OK
```
