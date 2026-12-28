# hl_live_day_tool V1.0: the Hyperliquid live edition, as a self-contained home (QUANT, 30 Oct 2026; TEST, NOT REVIEWED)

Edition: HL_LIVE_DAY_TOOL_V1_0_3 (pages only; code byte-identical to HL_LIVE_DAY_TOOL_V1_0).

What it answers: for one closed UTC day, the Hyperliquid parts X1.HLPX, HLLIQX, HLFLOWX, HLPOSM, HLPOSX (prices, liquidations, flows by
account size, positions) built from the node files into the live store, so the daily intel report has them the same night. The tool is
`hl_live_day_v1.py` (3179af93), copied exactly, with the team's reader (hl_node_read) and producers (V2), labcore and lab3 (exact copies).

Owner : every tool runs only from its home; cloned to another machine it runs with one settings file; release by the
seven steps (research-tool-design H1-H21). Nothing was moved: the dev folder `team/RESEARCH/tools/hl_live_day` stays the source.

## Commands
```
bash hl.sh check <settings>               fingerprints, machine-path scan, inputs and lz4 present
bash hl.sh units <settings>               home kit, this home's tests, the tool's tests (real modules too), planted bugs
bash hl.sh init  <settings>               a new live store (FORMAT.json from LAB_DAYS)
bash hl.sh run   <settings> <YYYYMMDD>    the day's parts into LIVE_HL; exit 4 = WAIT (raw hours missing; nothing written)
bash hl.sh read  <settings> <run folder>
```
Exit 0 done, 2 refused before any output, 3 failed, 4 wait. Every run: a new folder in OUT, one ledger line, ISOLATION OK/FAILED.

## Data (never copied; checked first)
HL_RAW (node files, LIVE4's sync), LAB_DAYS (coins, FORMAT), LIVE_HL (written), HL_COLS and HL_RUNS (written), GATE (RUN/PAUSE).
Settings: settings/SETTINGS_EXAMPLE.env, SETTINGS_MAC_MINI.env (live), SETTINGS_MAC_MINI_PROOF.env (store, columns, runs in the test root).

## Files
`hl.sh`, `bin/render_settings_v1.py` (run settings from the home settings' tokens), home kit copies (`bin/home_v1.py`, `bin/path_scan_v1.py`,
`bin/isolation/`, `tests/test_home_kit_v1.py`), `tests/test_hl_live_day_tool_v1.py`, `VENDOR_PLAN.tsv` -> `VENDOR.tsv`,
`PATCHES_V1.json` (machine paths -> tokens or settings), `PATH_ALLOW.tsv`, `tree/` (copies; tree/README.md).

## How to change this tool
1. Change only the dev home `team/RESEARCH/tools/hl_live_day_tool`, twin first. Never edit this install or the copies under `tree/`.
2. A copied script: `VENDOR_PLAN.tsv` names its source. Change the source with its owner, then re-copy with `bin/home_v1.py vendor`. A machine path or local patch: `PATCHES_V1.json`.
3. Write a test that fails before the change. Run `bash hl.sh check` and `bash hl.sh units` as runner jobs.
4. Update this page, the card and `CHANGELOG.md`, then follow skill volat-release.
