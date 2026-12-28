# TOOL_CHECKLIST: downloads (Daily_Build V1.0.2), research-tool-design V4.15

- [x] H1-H3 one home; copies from VENDOR_PLAN.tsv -> VENDOR.tsv; no patch (PATCHES_V1.json empty: every store is an argument or environment)
- [x] H4 one settings file per machine (settings/SETTINGS_MAC_MINI.env), every key in SETTINGS_EXAMPLE.env; unknown keys refused
- [x] H5 dependency map: the three jobs' pinned files (team/LAYERS/notes/build_day_v1/20261029/jobs; INV_DAILY_BUILD_V1 dlinv, pull_g_m, pull_f rows)
- [x] H6 `downloads.sh check`: VENDOR.tsv and RELEASE json fingerprints, the stores, the gate, curl, the curlrc, OUT, TMP
- [x] H7 isolation in every Python step; FORBID = the dev trees and the GitHub folder; LIVE4's live rosters and the feed gate allowed by name (data)
- [x] H8 inputs checked first (the day, the inventory's rc 0 line, the stores); data read in place, new files only on the drives
- [x] H9 path scan; JUDGE's default roots and the year roster's provenance header in PATH_ALLOW.tsv with the reason
- [x] H10 units from the home (the kit, inv_dl_v1 31, vision_fetch_v1, the entry's T1-T16 and T6b; T16 from a read-only copy of the home), no network
- [x] H11 one command (check, units, inventory, pull_gm, pull_f); a run folder per run; a ledger line per run
- [x] H13 README, SCOPE, ARCHITECTURE, REQUIREMENTS, CHANGELOG, this checklist
- [ ] H10/H20/H21 the proof from the install, install, current, GitHub: RUN_PROOF.md and BASELINE.tsv (written by the release job)
- [ ] reviews: welcome, never waited for (the owner 30 Oct)
