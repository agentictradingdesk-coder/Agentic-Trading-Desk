# TOOL_CHECKLIST: pct (Metric_Production V1.1), research-tool-design V4.15

- [x] H1-H5 one home; copies from VENDOR_PLAN.tsv (the AST closure of the PCT step, its tables, the tests) -> VENDOR.tsv; 4 machine-path patches
- [x] H4 one settings file per machine (settings/SETTINGS_MAC_MINI.env = the nightly's values), every key in SETTINGS_EXAMPLE.env
- [x] H6-H7 `check` (fingerprints) and isolation in every Python step
- [x] H9 path scan; PATH_ALLOW.tsv names each store the copied code keeps as text
- [x] H10 units from the home (the home kit, the PCT split-day tests, same_parts selftest)
- [x] H11 one command: check, units, run, same, submit; outputs only in OUT; a ledger line per run
- [x] H13 README, SCOPE, ARCHITECTURE, REQUIREMENTS, CHANGELOG, this checklist; producers/PCT and producers/BAND
- [x] H10/H20 exact rebuild of 28 Oct from the install, H21 release PCT_V1_0, install, test from the install, current, GitHub: done by
  the release job (20264409) after this file was released; its record is RUN_PROOF.md and BASELINE.tsv beside the release (never
  inside it); `current` points to PCT_V1_0 only when every install test passed. The owner commits.
- [x] H10 the dev home first: 28 Oct rebuilt from the dev home into a test root (job 20264375, FORBID=/Users:/Volumes): ISOLATION OK,
  every data file byte-equal
- [ ] reviews: none (the owner, 30 Oct: no reviews)
- [x] V1.1 (31 Oct; the drop of the engine's fires and Y3): BGROUPS 32 (Y3 out), the step pct_day_v3 (--prods) vendored; release, install and
  the shadow of 29 Oct without Y3's parts from the install (PCT, every BAND, then LAB V1.0 on it) by the release job (20264644);
  its record is RUN_PROOF.md and BASELINE.tsv beside the release; `current` moves at the drop's switch (with layer0 V1.2 and the chain).
