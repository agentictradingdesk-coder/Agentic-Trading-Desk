# TOOL_CHECKLIST: layer0 (Metric_Production V1.1), research-tool-design V4.15

- [x] H1-H5 one home; the dependency map from a traced run of layer 0 (DEV_OPENS.tsv), the inventory and layer0.sh's own list; VENDOR_PLAN -> VENDOR.tsv
- [x] H3/H4 only machine paths patched, only in the files PATCH_FILES.txt names (run_day_v48, day_build_v58: the code root, the old root, the boards, the scratch root); copies pinned by sha16 stay exact
- [x] H6 `layer0.sh check` and every run start: VENDOR.tsv and RELEASE json fingerprints
- [x] H9 path scan: PATH_ALLOW.tsv written from the scan by bin/make_layer0_allow_v1.py, each row with its reason (RECORD, DATA, MAPPING, PLANTED, BUILD, UNUSED with its proof run)
- [x] H7 isolation: the home kit's hook on every step, run_day's trace on every member
- [x] H10 exact rebuild: a remake test (test-noaside), all 39 producers, every member EQUAL to the version in force (proof: RUN_PROOF.md, BASELINE.tsv)
- [x] H11 one command; outputs only in RUNS, LAB_DAYS (publish), L0_STAGE, YEAR_ROOT
- [x] H13 README, SCOPE, ARCHITECTURE, REQUIREMENTS, CHANGELOG, this checklist; producers/<G>/ for each producer
- [x] H20-H21 install, test from the install, current, GitHub (proof: RUN_PROOF.md)
- [ ] reviews: none
