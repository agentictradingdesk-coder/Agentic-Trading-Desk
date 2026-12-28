# intel_day_tool V1.0: the daily intelligence report, as a self-contained home (QUANT, 30 Oct 2026; TEST, NOT REVIEWED)

Edition: INTEL_DAY_TOOL_V1_0_3 (pages only; code byte-identical to INTEL_DAY_TOOL_V1_0).

What it answers: for one closed UTC day, what happened in the crypto perpetuals market and in each of ~50 coins (moves, who drove them,
forced liquidations, flows, funding, Hyperliquid positions, news, what changed since the day before, what is worth watching), as one
JSON file the UI2 "Market Intelligence" page reads. The tool itself is `intel_day_v3.py` (R24), copied exactly from the dev tree.

Owner : every tool runs only from its home, cloned to another machine it runs with one settings file; releases by the
seven steps (research-tool-design H1-H21). Nothing was moved: the dev folder `team/RESEARCH/tools/intel_dashboard` stays the source.

## Commands
```
bash intel.sh check <settings>                      fingerprints (VENDOR.tsv, RELEASE json), machine-path scan, inputs present
bash intel.sh units <settings>                      home kit tests, this home's tests, the tool's 237 tests and 116 planted bugs
bash intel.sh run   <settings> <YYYYMMDD> [rebuild] [<out dir>]   one day's report into INTEL_OUT (or a new <out dir>)
bash intel.sh read  <settings> <run folder>
```
Exit 0 done, 2 refused before any output, 3 a step or check failed. Every run: a new folder in OUT, one ledger line, ISOLATION OK/FAILED.

## Data (read only; never copied; checked before a run)
| key | what | rebuild |
|---|---|---|
| LAB_DAYS | lab days (lab3), the day's parts and 14 days of bands | LAYERS' nightly build |
| LIVE_HL | Hyperliquid live days (hl_live_day_v1) | hl_live_day_tool |
| NEWS_ROOT | classified news rows and the calendar | the news service |
| INTEL_OUT | the reports (written) | this tool, day by day |

## Files
`intel.sh`, `bin/render_settings_v1.py` (the run settings from the home settings' @KEY@ tokens), `bin/home_v1.py`, `bin/path_scan_v1.py`,
`bin/isolation/` (home kit copies), `tests/test_intel_day_tool_v1.py`, `tests/test_home_kit_v1.py`, `settings/SETTINGS_EXAMPLE.env`,
`settings/SETTINGS_MAC_MINI.env`, `VENDOR_PLAN.tsv` -> `VENDOR.tsv`, `PATCHES_V1.json` (5 machine paths -> tokens), `PATH_ALLOW.tsv`,
`tree/` (the copies, dev layout; index tree/README.md). Docs: SCOPE.md, ARCHITECTURE.md, REQUIREMENTS.md, CHANGELOG.md, TOOL_CHECKLIST.md.

## How to change this tool
1. Change only the dev home `team/RESEARCH/tools/intel_day_tool`, twin first. Never edit this install or the copies under `tree/`.
2. A copied script: `VENDOR_PLAN.tsv` names its source. Change the source with its owner, then re-copy with `bin/home_v1.py vendor`. A machine path or local patch: `PATCHES_V1.json`.
3. Write a test that fails before the change. Run `bash intel.sh check` and `bash intel.sh units` as runner jobs.
4. Update this page, the card and `CHANGELOG.md`, then follow skill volat-release.
