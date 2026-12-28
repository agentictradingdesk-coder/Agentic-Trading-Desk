# TOOL_CHECKLIST: feed_day (Daily_Build V1.0), research-tool-design V4.15

- [x] H1-H3 one home; copies from VENDOR_PLAN.tsv -> VENDOR.tsv; no patch (PATCHES_V1.json empty: every root is an argument or set by the entry)
- [x] H4 one settings file per machine (settings/SETTINGS_MAC_MINI.env), every key in SETTINGS_EXAMPLE.env; unknown keys refused
- [x] H5 dependency map: the feed day job's tools (FEEDDAY_V3 e52baf4f; INV_DAILY_BUILD_V1 feedday rows) and only the modules they load
- [x] H6 `feed_day.sh check`: VENDOR.tsv and RELEASE json fingerprints, the python and its packages, the folders
- [x] H7 isolation in every Python step; FORBID = the dev trees and the GitHub folder; the recorder's root allowed by name (data)
- [x] H8 inputs checked first (the day, the roster, the 24 sealed hours); data read in place
- [x] H9 path scan; the copies' default roots (never reached: set by the entry) in PATH_ALLOW.tsv with the reason
- [x] H10 units from the home (the kit, the tools' tests and selftests, the entry's T1-T11)
- [x] H11 one command (check, units, run); outputs only in the union root, the work folder and OUT; a run folder per run; a ledger line per run
- [x] H13 README, SCOPE, ARCHITECTURE, REQUIREMENTS, CHANGELOG, this checklist
- [ ] H10/H20/H21 the proof from the install (an A/B with the dev tools), install, current, GitHub: RUN_PROOF.md and BASELINE.tsv (the release job)
- [ ] reviews: welcome, never waited for (the owner 30 Oct)
