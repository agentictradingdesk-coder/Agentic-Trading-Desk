# intel_dashboard: the daily intelligence data behind the UI2 Dashboard (market page + a page per coin). Owner QUANT. NOT REVIEWED.
Home: F/team/RESEARCH/tools/intel_dashboard (F = ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics). Everything the
dashboard's data side builds lives here. The face is the UI seat's tool (team/UI2).

## What and the question
For the last complete UTC day: what the market and every tracked coin did, who drove it, why, how unusual it was, and what can hit
next. Scope: SCOPE_INTEL_DASHBOARD_V3.md. Design: ARCHITECTURE_INTEL_DAY_V4.md. Read only; nothing that exists is recomputed.

## Run (runner jobs only; never a foreground command)
Daily, by LAYERS' chain after BUILT_<D>.ok (from 28 Oct 10:12Z; tools/daily_chain_v1/file_intel_v1.py, job INTEL_DAY_V1):
  cd F/team/RESEARCH/tools/intel_dashboard && python3 -B intel_day_v3.py run --day D --settings settings/intel_day_v3.json
Rebuild a day that exists (old folder moved aside): add --rebuild. Test first:
  python3 -B tests/test_intel_day_v3.py && python3 -B tests/mutants_intel_day_v3.py
Exit: 0 COMPLETE, 2 PARTIAL (a required part missing), 3 REFUSED (Mar to May 2026 locked). Live queues:
${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/orch1_20260817/runner (ids from tools/job_alloc.py).

## Inputs
lab_days (${HOME_DIR}/volat_store/lab_days, lab3 Days purpose live), the HL live store ${HOME_DIR}/volat_store/live_hl/days (X1.HL* first), news_class live store and calendar state
(${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/news_class_v1). Every code and rule: settings/intel_day_v3.json.

## Outputs
${HOME_DIR}/volat_store/intel_days_v3/day=<D>/INTEL_<D>.json (about 1 MB) + RECEIPT_INTEL_<D>.json (status, intel_sha16, code,
settings and input index sha16s). The UI reads the newest good day and the 13 before it. Old V2 folder ${HOME_DIR}/volat_store/intel_days
kept (retired once V4 pages landed).

## Interface with the UI
Data side: INTEL_UI_DATA_INTERFACE_V1.md (every key, shape, unit, print rule, panel, acceptance numbers). UI side: team/UI2/UI_DATA_INTERFACE_V1.md.
Old contracts: docs/ui_contracts_old/. Briefs given to UI: docs/design/PROMPT_UI_INTEL_V4_PAGES.md, PROMPT_UI_INTEL_V5_PANELS.md.

## Folder map
| Path | What |
|---|---|
| intel_day_v3.py, intel_day_v2.py (imported), intel_day_v1.py (retired) | code |
| settings/ | intel_day_v3.json (live), v2, v1 |
| tests/ | test_ and mutants_ for v3 (live), v2, v1 |
| SCOPE_*, ARCHITECTURE_*, TOOL_CHECKLIST.md, BASELINE.tsv, RELEASE_INTEL_DAY_V3.json | tool documents |
| INTEL_UI_DATA_INTERFACE_V1.md | the UI contract (data side) |
| CATALOG_V1.tsv, REVIEW_PROMPT_INTEL_DASHBOARD_V1.md | V1 catalogue, review prompt |
| docs/design/ | questions maps, panels, mockups V1 to V5 (mockup_v5 with build_mockup.py), style ruling, reviews, V4 design, competitor study, UI briefs |
| docs/ui_contracts_old/ | INTEL_FOR_UI_V1.md, V2 |
| receipts/q_<job>/ | copies of every job's run log, tests and mutants (originals in team/RESEARCH/QUANT/receipts) |

## Tests and last receipts
Latest: tests 159/159, mutants 69/69 (job 20263255, 28 Oct 12:38Z); 13..27 Oct rebuilt; 27 Oct c9a46d74; HL from tools/hl_live_day for 24 Oct on
(settings v3.live_overlay); market.HEADLINES + RETURN_BUCKETS (daily-report framing; COMPETITOR_UI_STUDY_V1). Earlier:
tests/test_intel_day_v3.py 121/121, tests/mutants_intel_day_v3.py 49/49 (job 20263178, 28 Oct 10:45Z); real days 13..27 Oct all
COMPLETE, 2 to 15 s a day; 27 Oct INTEL f848507d9ccb176f; the live page checked against the file in the browser (V4 07:58Z, V5 09:09Z).

## Owner, review, history
Owner QUANT; face UI; daily run LAYERS. Reviewers: named by COORD when reviews return. History: V1 (27 Oct, recompute, retired),
V2 (27 Oct, 24 h + bands), V3 code with designs V3 and V4 (28 Oct: market + coin pages, flows, ladder, premium, book, Hyperliquid,
context). Every file and sha16: BASELINE.tsv; the live set: RELEASE_INTEL_DAY_V3.json.
