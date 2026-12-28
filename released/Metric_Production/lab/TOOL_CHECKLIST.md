# TOOL_CHECKLIST: lab (Metric_Production V1.0), research-tool-design V4.15

- [x] H1-H3 one home; copies from VENDOR_PLAN.tsv -> VENDOR.tsv; no patch (PATCHES_V1.json empty: every path comes from lab.sh's arguments)
- [x] H4 one settings file per machine (settings/SETTINGS_MAC_MINI.env), every key in SETTINGS_EXAMPLE.env
- [x] H5 dependency map: INV_DAILY_BUILD_V1 rows of the step 'LAB', the AST import closure (depmap_v1), the tables opened
- [x] H6 `lab.sh check`: VENDOR.tsv and RELEASE json fingerprints
- [x] H7 isolation in every Python step; FORBID = the dev tree and the GitHub folder
- [x] H8 inputs checked first (BASE of D-1 and D, PCT of D); data read in place, never copied
- [x] H9 path scan; the copied names never opened are in PATH_ALLOW.tsv with their reasons
- [x] H10 units from the home (the kit, compare_parts, LAB3's suite: inputs_v6, pct_v2, read_v1, write_v2, cmp_lab_parts); LAB3's tests of
      older drivers (labmaker_day_v1, day_unit_v3, day_unit_v4) left out: they test files this home does not run
- [x] H11 one command (check, units, run, same); outputs only in OUT; a run folder per run; a ledger line per run. No `submit`: a run is
      one day, light (the daily build's chain files the job)
- [x] H13 README, SCOPE, ARCHITECTURE, REQUIREMENTS, CHANGELOG, this checklist; producers/<P>/ docs; tree/README.md and the copied folders' READMEs
- [ ] H10/H20/H21 exact rebuild from the install, install, current, GitHub: proof in RUN_PROOF.md and BASELINE.tsv (written by the release job)
- [ ] reviews: none
