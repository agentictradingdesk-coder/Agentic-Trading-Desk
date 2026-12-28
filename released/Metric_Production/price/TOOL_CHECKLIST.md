# TOOL_CHECKLIST: price (Metric_Production V1.1), research-tool-design V4.15

- [x] H1-H3 one home; copies from VENDOR_PLAN.tsv -> VENDOR.tsv; no patch (PATCHES_V1.json empty: the maker's paths are arguments,
      lab/paths.py's are environment overrides set by price.sh)
- [x] H4 one settings file per machine (settings/SETTINGS_MAC_MINI.env), every key in SETTINGS_EXAMPLE.env
- [x] H5 dependency map: INV_DAILY_BUILD_V1 rows of the steps 'price' and 'price (copied)', the AST import closure (depmap_v1), the tables opened
- [x] H6 `price.sh check`: VENDOR.tsv and RELEASE json fingerprints
- [x] H7 isolation in every Python step; FORBID = the dev tree and the GitHub folder
- [x] H8 inputs checked first (trades of D, the week's roster); data read in place, never copied
- [x] H9 path scan; the copied names never opened are in PATH_ALLOW.tsv with their reasons
- [x] H10 units from the home (the kit, compare_parts, the maker's own T1-T11)
- [x] H11 one command (check, units, run, same); outputs only in OUT and STATE; a run folder per run; a ledger line per run. No `submit`:
      a run is one day (the daily build's chain files the job)
- [x] H13 README, SCOPE, ARCHITECTURE, REQUIREMENTS, CHANGELOG, this checklist; producers/PRICE/ docs; tree/README.md and the copied folders' READMEs
- [ ] H10/H20/H21 exact rebuild from the install, install, current, GitHub: proof in RUN_PROOF.md and BASELINE.tsv (written by the release job)
- [ ] reviews: none
