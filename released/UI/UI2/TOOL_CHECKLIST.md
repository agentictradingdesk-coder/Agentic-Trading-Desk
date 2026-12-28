# TOOL_CHECKLIST: UI2 V2.0 (UI seat; template team/TOOL_CHECKLIST_TEMPLATE_V1.md; V1 list: .twins/TOOL_CHECKLIST.md.pre_UI_*)

## Identity
| Field | Value |
|---|---|
| Tool | UI2, the owner's UI: Dashboard, Day, Live, News (4 menu tabs only in the release) |
| Question it answers | what does the program's data say, right now and on any built day |
| Owner seat / reviewers | UI / reviews paused by the owner (27 Oct 08:20Z; 30 Oct 13:06 Berlin): NOT REVIEWED |
| Version | V2.0 (30 Oct 2026): the self-contained, portable, released tool |
| Status | TEST (NOT REVIEWED) |
| Every file's sha16 | RELEASE_UI2_V2_0.json (the release record at the top) and BASELINE.tsv |

## Required (research-tool-design V4.15, H1-H21; TOOL HOME READY GATE)
| # | Item | YES/NO | Where | Note |
|---|---|---|---|---|
| 1 | One home, everything it runs inside (H1, H2) | YES | code/, static/, tree/, tree_old/, bin/ | map job J20264367 (TRACE_20264367.tsv) + AST closure; ISOLATION OK is the proof |
| 2 | Copies exact, recorded (H3) | YES | VENDOR_PLAN.tsv, VENDOR.tsv (57), PATCHES_V1.json (3) | vendored by J20264385 |
| 3 | No machine path in code, one settings file per machine (H4) | YES | settings/ui2_settings.json, settings/ui2_settings_EXAMPLE.json | ; CODE keys relative = inside the home |
| 4 | Fingerprints (H6) | YES | bin/home_v1.py check | in check and units |
| 5 | Isolation in every process (H7) | YES | bin/isolation/sitecustomize.py | units and smoke: ISOLATION OK (RUN_PROOF.md) |
| 6 | Inputs checked first, data never copied (H8) | YES | README.md Inputs, LEGACY_DATA_V1.tsv | ui2.sh check names a missing one |
| 7 | Path scan (H9) | YES | bin/path_scan_v1.py, PATH_ALLOW.tsv (59 reasons) | PATH SCAN OK |
| 8 | Tests from the home (H10) | YES | ui2.sh units | home kit 38, settings 19, intel reader 19, Day 20, Day stale 8, Live nice 7, Live keeper 13, Live slow 9; node 97 + 41 and the browser page checks in the cloud |
| 9 | One command (H11) | YES | ui2.sh check, units, run, smoke, submit | exit 0, 2, 3; ledger UI2_LEDGER_V1.tsv in out |
| 10 | Runner jobs (H12, H18) | YES | team/UI/jobs/<claim>_*.job.sh | claims by tools/job_alloc.py claim UI |
| 11 | Docs (H13) | YES | README, SCOPE, ARCHITECTURE, REQUIREMENTS, CHANGELOG, TOOL_CHECKLIST, tree/README.md | older documents in docs/ |
| 12 | Release, install, current, GitHub (H14, H20, H21) | YES | RELEASE_UI2_V2_5.json; ~/volat_release/UI/UI2/UI2_V2_5; Trading/UI/UI2 | RUN_PROOF.md |
| 13 | BASELINE.tsv, RUN_PROOF.md at the top | YES | BASELINE.tsv, RUN_PROOF.md | records, never inside the release |
| 14 | Reviews and SIGNOFF | NO | - | paused by the owner |

## Open items
| # | What | Who | Note |
|---|---|---|---|
| 1 | the live UI on 8762 runs from ~/volat_release/UI/UI2/current since 2026-10-30T14:00:42Z (J20264411, go); a new edition reaches 8762 only after a restart from the new current (the owner's go, way back written first) | UI | done for V2.0 |
| 2 | the Mac has no node: the 2 printing tests and the browser page checks run in the cloud harness | UI | RUN_PROOF.md |
| 3 | the live layer's checkpoint classes are copied (feed_v5, a1_v3, out_v3, cusum c22): when LIVE4 moves the engine to other modules, vendor them and make a new edition | UI with LIVE4 | check says DEV_DRIFT for changed files, not for new modules |
| 4 | the 26 retired faces stay in code/ but are not served (U2_FACES); their old-tree reads are not proven | UI | SCOPE.md |
| 5 | V2.4: no code or table is read from the dev folder; data still there and owned by other seats: the live feed (LIVE4), the news state (LIVE5), the runner queue | UI with LIVE4, LIVE5 | trace jobs 20264685 and the V2.4 release job |
