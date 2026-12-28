# CHANGELOG: price (Metric_Production)

- PRICE_V1_1_3 (2 Nov 2026, RELEASE): pages only, how to change this tool; code byte-identical to PRICE_V1_1_2.
- PRICE_V1_1_2 (2 Nov 2026, RELEASE): pages only after a fresh-agent test: edition names and paths; code byte-identical to PRICE_V1_1_1.
- PRICE_V1_1_1 (2 Nov 2026, RELEASE): pages only, code byte-identical to PRICE_V1_1.
## V1.1 (LAYERS, 30 Oct 2026 13:4xZ)
- compare_parts_v1 (vendored from team/LAYERS/tools/home_tools_v1) walks a part's subfolders too (the lab tool's LAB/WORDS/ showed the gap;
  V1.0 compared top-level files only). PRICE has no subfolder: its proof is unchanged. Nothing else changed.

## V1.0 (LAYERS, 30 Oct 2026)
- First release as one home (H1-H21): the nightly price step's maker (make_price_past_v1 7271bdff, its tests e860b8e4) and every file it
  imports or opens, copied under tree/; one command (check, units, run, same); one settings file; producer PRICE in a subfolder.
- The lab guard's reads book moves out of the dev tree (LAB_TEAM -> STATE or the run folder).
- Proof: PRICE of 20261027 rebuilt from the install, against lab_days (BASELINE.tsv, RUN_PROOF.md). 27 Oct, not 28: the trades of 28 Oct
  were filled on 30 Oct after its PRICE was built (all 87 files newer than that PRICE), so 28 Oct's PRICE no longer matches its inputs.
