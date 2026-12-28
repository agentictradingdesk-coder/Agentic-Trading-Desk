# TOOL_CHECKLIST: Live/live_layer V1.0 (research-tool-design V4.13 section 6)

- [x] self-contained home (H1-H5): tree/ with the dev layout; VENDOR_PLAN.tsv -> VENDOR.tsv (203 rows, 14 patched); map: closures
      (jobs 20264056-58, 20264061), a static walk of the producers' imports (C13 by the edition register), by hand (c22 cusum only)
- [x] portable (H4): SETTINGS_EXAMPLE.env, SETTINGS_MAC_MINI.env; live_layer.sh reads it as text, refuses unknown keys
- [x] machine-path scan (H9): PATH SCAN OK, 70 allowed lines with reasons (3 to verify in review)
- [ ] proven (H6-H10): units PASS with ISOLATION OK (J20264062 running); a second machine
- [x] one command (H11); [x] docs (H13)
- [ ] two independent reviews (LAB1 for the live install); release; publish; release proof; the owner commits
- [ ] live move per PROTOCOL_LIVE_V1 section 9
- [x] V4.13: no chain (H16: one tool, one home); home scripts from home_kit, 4 VENDOR_PLAN rows, kit tests in units (H17);
  job files named by the claim number: `submit <settings> units <claim>` (H18); no skill of its own (H19)
