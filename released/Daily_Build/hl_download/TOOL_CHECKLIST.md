# TOOL_CHECKLIST: hl_download (Daily_Build V1.0), research-tool-design V4.15

- [x] H1-H3 one home; copies from VENDOR_PLAN.tsv -> VENDOR.tsv; one patched copy (hl_download_v5.sh: its three machine paths, PATCHES_V1.json)
- [x] H4 one settings file per machine (settings/SETTINGS_MAC_MINI.env), every key in SETTINGS_EXAMPLE.env; unknown keys refused
- [x] H5 dependency map: the HL step's sync files (team/LAYERS/jobs/daily_go_v6/HL_LIVE_DAY_V4.job.sh 56e9fd31; INV_DAILY_BUILD_V1 HL rows)
- [x] H6 `hl_download.sh check`: VENDOR.tsv and RELEASE json fingerprints, the python, zsh, aws, the drive, the gate, OUT
- [x] H7 isolation in every Python step; FORBID = the dev trees and the GitHub folder; the owner's gate folder allowed by name (data)
- [x] H8 inputs checked first (the day, the gate); data read and written in place (the archive)
- [x] H9 path scan; LIVE4's default archive and planted test paths in PATH_ALLOW.tsv with the reason
- [x] H10 units from the home (the kit, LIVE4's 6 sync tests, the entry's T1-T11), no network
- [x] H11 one command (check, units, run); outputs only in DEST (the downloads) and OUT; a run folder per run; a ledger line per run
- [x] H13 README, SCOPE, ARCHITECTURE, REQUIREMENTS, CHANGELOG, this checklist
- [ ] H10/H20/H21 the proof from the install, install, current, GitHub: RUN_PROOF.md and BASELINE.tsv (written by the release job)
- [ ] reviews: welcome, never waited for (the owner 30 Oct)
