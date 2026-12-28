# TOOL_CHECKLIST: Live/feed V1.5 (research-tool-design V4.13 section 6; ticked with path and evidence; changes: CHANGELOG.md)

V1.5 (the availability lane by ARCHITECTURE_TEMPLATE_V1):
- [x] ARCHITECTURE.md: the lane in 1, 2.4, 6.1, 6.2, 6.3, 8.3, 9.1, 11.2, 12; R9-R11; README, SCOPE, CHANGELOG
- [x] code/ by layer (av_*, entry feed_v17_3_avail.py), guards S01-S08, pyright 0 receipt of the whole code/ (LIVE4 V71 workspace)
- [x] 21 mutants on the lane's code/ killed (tests/avail/run_mutants_avail_v1.py); the planted scenario twice byte-identical
- [x] change gate EQUAL in the workspace: the planted scenario, 23 files byte-identical vs V1.4's release_v17_3_2; gate teeth 9/9;
      verbatim 12/13/0
- [ ] change gate EQUAL from the install vs LIVE_FEED_V1_4: the planted scenario and one real hour (3 streams), the new side files EXACT
- [ ] the lane switched by a job (--periodic check), its way back automatic; review after the ship

V1.4 (the health by ARCHITECTURE_TEMPLATE_V1; section 20 of ARCHITECTURE.md is the edition's checklist):
- [x] ARCHITECTURE.md: the health in every section (H1-H11, D-HC1..6); README, SCOPE, CHANGELOG
- [x] code/ by layer (hc_*, fd_*), guards S01-S08, pyright 0 receipt of the whole code/ (LIVE4 V71 workspace 10:18:03Z)
- [x] 31 mutants on the health's code/ killed (tests/health/run_mutants_health_v1.py); the planted scenario twice byte-identical
- [x] change gate EQUAL in the workspace: planted + 30 Oct real day + its RECV parts, 103 files (98 byte-identical, 5 equal but the code
      identity); verbatim 32/23/0; 3 planted faults: NOT EQUAL
- [ ] change gate EQUAL from the install vs LIVE_FEED_V1_3, the 4 real days (feed.sh equal; the release job)
- [ ] a real cycle from the install; the health switched by the release job, its way back automatic; review after the ship

V1.3 (the gatekeeper by ARCHITECTURE_TEMPLATE_V1; section 20 of ARCHITECTURE.md is the edition's checklist):
- [x] ARCHITECTURE.md from the template, 20 sections (DRAFT until the reviews)
- [x] code/ by layer, guards S01-S07 (tests/test_structure_v1.py), pyright 0 receipt (docs/receipts/PYRIGHT_code.txt)
- [x] 17 mutants on code/ killed (tests/gatekeeper/run_mutants_gate_v1.py); the planted scenario twice byte-identical
- [x] change gate EQUAL from the install vs LIVE_FEED_V1_2, planted + 27-30 Oct health (J20265020: 45 files byte-identical)
- [x] a real tick from the install = the live gatekeeper's state (J20265020); the owner installed 31 Oct 10:18Z; UI PASS 10:27:10Z

V1.0-V1.2:

- [x] self-contained home (H1-H5): copies under tree/ with the dev layout; VENDOR_PLAN.tsv -> VENDOR.tsv (158 rows, 5 patched); map =
      import closures with the production python (jobs 20264056-58) + hand-found files (feed_v16_durability, build_feed_adapter)
- [x] portable (H4): settings/SETTINGS_EXAMPLE.env documents every key; SETTINGS_MAC_MINI.env; feed.sh reads it as text, refuses unknown keys
- [x] machine-path scan (H9): PATH SCAN OK, 9 allowed lines with reasons (PATH_ALLOW.tsv)
- [ ] proven (H6-H10): check OK and units from the home with ISOLATION OK (J20264060: see RUN_PROOF.md once written); a second machine
- [x] one command (H11): feed.sh check/units/render/read/submit; outputs only in OUT; ledger
- [x] docs (H13): README, SCOPE, ARCHITECTURE, REQUIREMENTS, CHANGELOG, this file, tree/README.md
- [ ] two independent reviews: QUANT PASS as TEST (3 items done); agent review FAIL (5 blockers addressed), re-review asked
- [ ] release LIVE_FEED_V1_0; publish to GitHub/Trading/Live/feed; release proof from there (RUN_PROOF.md); the owner commits
- [ ] live install per PROTOCOL_LIVE_V1 (section 9: the move from the dev tree, one service at a time, the owner installs)
- [x] V4.13: no chain (H16: one tool, one home); home scripts from home_kit, 4 VENDOR_PLAN rows, kit tests in units (H17);
  job files named by the claim number: `submit <settings> units <claim>` (H18); no skill of its own (H19)
