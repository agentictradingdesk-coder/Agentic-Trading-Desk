# hl_live_day: the Hyperliquid LIVE edition (X1.HL* parts of each day for the intel dashboard). Owner QUANT. NOT REVIEWED.
Home: F/team/RESEARCH/tools/hl_live_day (F = ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics).
Scope: SCOPE_HL_LIVE_DAY_V1.md. Design: ARCHITECTURE_HL_LIVE_DAY_V1.md.

## What
Builds the five Hyperliquid parts (X1.HLPX, X1.HLLIQX, X1.HLFLOWX, X1.HLPOSM, X1.HLPOSX) of one UTC day from the node files, with the
team's reader (tools/hl_node_read) and producers (hl_node_read/producers) UNCHANGED, into a LIVE store that only the dashboard reads.
Research stays blind: the research gates are swapped for live ones inside this process only; research stores are refused as outputs.

## Run (runner jobs only)
  cd F/team/RESEARCH/tools/hl_live_day
  python3 -B tests/test_hl_live_day_v1.py && python3 -B tests/mutants_hl_live_day_v1.py     # tests first
  python3 -B hl_live_day_v1.py init                     # once: live roots, FORMAT.json from lab_days
  python3 -B hl_live_day_v1.py run --day D              # daily, after the HL sync of D and of D+1 (hour 0)
  python3 -B hl_live_day_v1.py run --day D --rebuild    # parts moved aside to live_hl/days_aside, never deleted
  python3 -B hl_live_day_v1.py gate --day D --test-root T --compare-root ${HOME_DIR}/volat_store/lab_days [--cols-root C]
Python: ${HOME_DIR}/dev/venvs/analyst/bin/python3; lz4 /opt/homebrew/bin/lz4. One day: two conversions (about 0.85 GB of columns each)
and one build; timing in receipts (see BASELINE.tsv).
Exit: 0 BUILT or EXISTS (gate: EQUAL), 1 FAILED, 3 REFUSED (bad or LOCKED day, research store), 4 WAIT (raw of D or D+1 hour 0
missing: retry next tick), 5 PARTIAL (some parts already there: --rebuild), 6 gate DIFFERS.

## Daily (LAYERS' hourly tick, before intel_day_v3)
1. LIVE4's hl_node_sync_v1 --day D (yesterday) and --day D+1 (today: gets hour 0; rc 1 = hours still to come, fine).
2. hl_live_day_v1.py run --day D (one job a day; exit 4 = try the next tick; never twice: exit 0 EXISTS when done).
3. intel_day_v3 run --day D (reads X1.HL* from the live store first).

## Inputs and outputs
| What | Where |
|---|---|
| raw node files (LIVE4's sync) | /Volumes/SEAGATE8/volat_archive/hl_node_data/{node_fills_by_block,misc_events_by_block}/<D>/<H>.lz4 |
| live columns (scratch, converted) | /Volumes/SEAGATE8/volat_archive/hl_live_cols/{fills,positions}/day=<D>/ |
| LIVE store (lab_days format) | ${HOME_DIR}/volat_store/live_hl/days/day=<D>/X1.HL*, receipts/RECEIPT_HL_LIVE_<D>.json |
| run folders | /Volumes/SEAGATE8/volat_archive/hl_live_runs/run_<D>_<stamp>/ (period receipts, LIVE_RECEIPT.json) |
| reader | intel_day_v3 settings v3.live_overlay (root + prefix X1.HL); its receipt names live:<part> with the index sha16 |

## Folder map
| Path | What |
|---|---|
| hl_live_day_v1.py | the tool (live rules, the swap, run, gate, compare) |
| settings/hl_live_day_v1.json | every root, the blocked research stores, locked ranges, producers, budget |
| tests/test_hl_live_day_v1.py, tests/mutants_hl_live_day_v1.py | tests (fakes + the real HL modules on the Mac) and planted bugs |
| SCOPE_HL_LIVE_DAY_V1.md, ARCHITECTURE_HL_LIVE_DAY_V1.md, TOOL_CHECKLIST.md, BASELINE.tsv, RELEASE_HL_LIVE_DAY_V1.json | tool documents |
| receipts/q_<job>/ | copies of the job logs (originals team/RESEARCH/QUANT/receipts) |

## Owner, review
Owner QUANT; daily run LAYERS; raw sync LIVE4; HL reader and producers: their owners (unchanged here). Reviewers: named by COORD.
