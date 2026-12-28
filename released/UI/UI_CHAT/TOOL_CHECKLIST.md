# TOOL_CHECKLIST: UI_CHAT V1.3 (UI seat, 4 Nov 2026; template team/TOOL_CHECKLIST_TEMPLATE_V1.md)

## Identity
| Field | Value |
|---|---|
| Tool | UI_CHAT, the runner behind UI2's Chat tab |
| Question it answers | what does the program's data say, asked in words, answered by Claude Code on the owner's own login, read-only |
| Owner seat / reviewers | UI / LIVE4 and STRATEGY proposed, not yet confirmed by the conductor: NOT REVIEWED |
| Version | V1.3 (4 Nov 2026; V1.2 asked for by the owner, look approved 08:29Z) |
| Status | TEST (NOT REVIEWED) |
| Every file's sha16 | RELEASE_UI_CHAT_V1_3.json |

## Required
| # | Item | YES/NO | Where | Note |
|---|---|---|---|---|
| 1 | One home, everything it runs inside | YES | code/, settings/, tests/, bin/ | stdlib only, no vendored file |
| 2 | Copies exact, recorded | YES | VENDOR_PLAN.tsv (0 rows), VENDOR.tsv, PATCHES_V1.json | nothing copied from the dev tree |
| 3 | No machine path in code, one settings file | YES | settings/uc_settings.json | uc_settings.load refuses unknown or relative keys |
| 4 | Fingerprints | YES | bin/home_v1.py check | |
| 5 | Inputs checked first, data never copied | YES | README.md; the hook refuses dates outside the window | read-only data view, 20250901 to 20260930 |
| 6 | Tests from the home | YES | uc.sh units | 43 tests: hook table with planted cases (desk folder included), settings, policy, events, store, guard, runner end to end with a fake claude |
| 7 | One command | YES | bash uc.sh units; python3 -B code/uc_runner.py --serve <settings> | exit 0, 2, 3 |
| 8 | Docs | YES | README, SCOPE, ARCHITECTURE, CHANGELOG, DATA_DICTIONARY.tsv, TOOL_CARD, TOOL.json | |
| 9 | Release, install, current, GitHub | PENDING | RELEASE_UI_CHAT_V1_3.json; ~/volat_release/UI/UI_CHAT | job after the owner's go for 8762 |
| 10 | Reviews and SIGNOFF | NO | - | reviewers not yet confirmed |

## Open items
| # | What | Who | Note |
|---|---|---|---|
| 1 | real answers need Claude Code logged in for background processes (loggedIn false from runner jobs 20268605, 20268644) | the owner, UI | one-time /login in Terminal; Keychain access from a background process may be a second cause |
| 2 | a released tool run with python3 -B writes where its own settings say | UI | work_root only; UI2 starts it with the released settings |
| 3 | the hook is the guard: reviewers should read code/uc_hook.py and tests/test_uc_hook.py first | conductor | |
