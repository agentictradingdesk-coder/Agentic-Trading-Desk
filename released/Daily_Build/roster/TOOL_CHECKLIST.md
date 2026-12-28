# TOOL_CHECKLIST: roster (Daily_Build V1.0), research-tool-design V4.15

- [x] H1-H3 one home; copies from VENDOR_PLAN.tsv -> VENDOR.tsv; no patch (PATCHES_V1.json empty: every folder is an argument)
- [x] H4 one settings file per machine (settings/SETTINGS_MAC_MINI.env), every key in SETTINGS_EXAMPLE.env; unknown keys refused
- [x] H5 dependency map: the weekly job's four pinned files (INV_DAILY_BUILD_V1 rows 63-67); roster_rule_v3 loads v2 by its pin
- [x] H6 `roster.sh check`: VENDOR.tsv and RELEASE json fingerprints, the three folders, OUT
- [x] H7 isolation in every Python step; FORBID = the dev tree and the GitHub folder; LIVE4's live lists allowed by name (data)
- [x] H8 inputs checked first (a Monday, the three folders); data read in place
- [x] H9 path scan; the dev tool's three default folders (never read) are in PATH_ALLOW.tsv with the reason
- [x] H10 units from the home (the kit, roster_rule_v3 and roster_week_v3 selftests, the entry's T1-T12, 4 of 4 planted bugs caught)
- [x] H11 one command (check, units, run, same); outputs only in OUT and the two roster files; a run folder per run; a ledger line per run
- [x] H13 README, SCOPE, ARCHITECTURE, REQUIREMENTS, CHANGELOG, this checklist
- [ ] H10/H20/H21 the proof from the install, install, current, GitHub: RUN_PROOF.md and BASELINE.tsv (written by the release job)
- [ ] reviews: welcome, never waited for (the owner 30 Oct, TOOL_CHECKLIST rows)
