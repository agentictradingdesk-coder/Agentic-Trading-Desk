# TOOL CHECKLIST: vision_refill_v1 (from TOOL_CHECKLIST_TEMPLATE_V1)
| Field | Value |
|---|---|
| Tool name | vision_refill_v1 |
| What it does | fills missed raw trade ids from Binance daily trade files into staged .refill parts |
| Question it answers | what were the raw trades the live recorder missed on day D |
| Owner seat | LIVE4 |
| Reviewer seat(s) | OX-DATA (asked 08:17Z) |
| Current version | v1 |
| Status | TEST |
| Last updated UTC | 2026-10-27T08:17:58Z |

| # | Item | YES/NO | Path | sha16 | Note |
|---|---|---|---|---|---|
| 1 | Home folder | YES | F/team/FEED/vision_refill_v1 | - | |
| 2 | SCOPE | YES | F/team/FEED/vision_refill_v1/SCOPE.md | cc5b50ad9fc9c61f | |
| 3 | ARCHITECTURE | YES | F/team/FEED/vision_refill_v1/ARCHITECTURE.md | 3aa0d587f157efd9 | |
| 4 | README.md | YES | F/team/FEED/vision_refill_v1/README.md | 1e3788ebeb799a60 | |
| 5 | BASELINE.tsv | YES | F/team/FEED/vision_refill_v1/BASELINE.tsv | 12f080dca2da502c | |
| 6 | Code | YES | F/team/FEED/vision_refill_v1/run_vision_refill_v1.py | c71456c8fda4ea8b | wraps signed feed_v16_refill 15699ac5 |
| 7 | Settings files | NO | - | - | paths are job arguments; no settings file yet |
| 8 | Tests + receipt | YES | F/team/FEED/vision_refill_v1/tests/test_run_vision_refill_v1.py, TESTS_RESULT_V1.txt | f4c3722848e2495f, d5a3098aa0d39082 | 13 pass |
| 9 | Mutants | YES | F/team/FEED/vision_refill_v1/TESTS_RESULT_V1.txt | d5a3098aa0d39082 | 7/7 killed |
| 10 | Timing on real workload | NO | J20262744 receipt | - | running |
| 11 | Release record | NO | - | - | after review |
| 12 | Review verdict | NO | - | - | OX-DATA asked |
| 13 | SIGNOFF lines | NO | - | - | after review |
| 14 | MAP_ADD / REGISTER_ADD rows | YES | F/team/LIVE4/MAP_ADD_LIVE4.tsv | - | 27 Oct |
| 15 | HOMES_V1 row | NO | - | - | LAB1 keeps the index; asked |
| 16 | Disk rule | YES | WDBLACK research/current/feed_refill, SEAGATE8 cache | - | nothing on the Mac disk |
