# UI2: the owner's UI (V2.116, Scribe, 9 Dec 2026; V2.116 (9 Dec 2026, Scribe): tables and charts on a phone, after the common mobile patterns: a wide table slides inside its own box with its first column held and its right edge faded while columns are hidden (u2.css, u2.js more-r), one line per row, tighter boxes; the Live and Day chart is drawn at the phone's own width instead of a 560 px drawing shrunk to fit (dayone.js), and under 480 px the kit chart keeps at most 4 time labels, drops pin labels, puts each chart's value on its own line and leaves out gap labels that would overlap (u2chart.js); nothing changes above 760 px)
Agents: read TOOL_CARD.md first, then REGISTER.tsv (how to add a metric, a tab, a reader or a kit function) and ../AGENTS.md, ../PLAYBOOK.md.
A local web page with the tabs (and V2.45's **Chat**: ask about the data in Claude's style, read-only; the chat runs in its own process, UI_CHAT, which this home only shows): **Dashboard** (the closed day's market report and run health), **Day** (every metric of every coin on a
built day), **Live** (the same for the open day), **News** (stories and the calendar). It prints stored values; it computes none.
Owner seat: UI. Question it answers: "what does the program's data say, right now and on any built day?" PAPER F258.

## Quick start (from this folder, on any machine)
1. On a new machine: `cp settings/ui2_settings_EXAMPLE.json settings/ui2_settings.json` and put its values in (data paths, python,
   port, test_port, node, out, forbid, queue). On the Mac mini the file is ready.
2. `bash ui2.sh check settings/ui2_settings.json`  -> CHECK OK
3. `bash ui2.sh units settings/ui2_settings.json`  -> UNITS PASS, ISOLATION OK, HOME UNCHANGED
4. `bash ui2.sh smoke settings/ui2_settings.json`  -> SMOKE PASS (a second server on test_port, every tab asked, then stopped)
5. `bash ui2.sh run settings/ui2_settings.json`    -> the UI on http://127.0.0.1:<port>/ (foreground)
On the Mac mini every run is a runner job: `bash ui2.sh submit settings/ui2_settings.json <claim> smoke` (claim the number first with
tools/job_alloc.py claim UI). Exit codes: 0 done, 2 refused before any output, 3 a check failed.

## Inputs (read only; never copied; the settings name each; ARCHITECTURE.md section 3)
| setting | what | if it is missing |
|---|---|---|
| U2_LAB_DAYS | the lab days, lab3 format (LAYERS builds them daily) | the Day tab says NOT-YET; rebuilt by LAYERS' daily build |
| U2_LAB_DAYS_LIVE, U2_LIVE_SETTINGS, U2_LIVE_STATE | the live layer's day files, settings and state (LIVE4's service) | the Live tab says NO-CHECKPOINT; the live layer service writes them |
| U2_INTEL_DAYS | QUANT's INTEL_<D>.json + RECEIPT per day | the Dashboard shows the newest good day or says why; QUANT's intel job makes them |
| U2_FEED_ROOT | the live feed (feed_v2) | Live fast lane and run health say DOWN; the recorder writes it |
| U2_NEWS_STATE | the news classifier's state | the News tab says not running; LIVE5's news service writes it |
| U2_FORENSICS_ROOT | the old tree, only the rows of LEGACY_DATA_V1.tsv | the top badge and old words say ABSENT; old pipelines (not rebuilt) |
`ui2.sh check` tests every one before anything starts and names a missing one.

## Outputs (outside the home, never inside it)
U2_LIVE_CACHE (the Live tab's snapshots), U2_API_LOG_DIR (one TSV a day of every /api/ ask), out (one folder a run: RESULT.txt, ISOLATION.log,
INPUTS.txt, server.log, pages/; the ledger UI2_LEDGER_V1.tsv).

## Tests
`ui2.sh units`: home kit (copies, release, install), settings 18, intel reader, Day tab 20 (planted lab days), Day stale 9, Live nice 7, Live keeper 13 (V2.2: the server refreshes the Live snapshot every 60 s itself), Live slow 9 (V2.3: a stuck snapshot is killed after 120 s, its errors kept in livesnap.err.log),
path scan, home check, Live tear 7 (V2.16: a page never mixes two Live saves); the node tests (intel 97, news calendar 41, day drop 5, kit time chart 15, kit table 13) run in units on the Mac since V2.16 (settings node). `ui2.sh smoke`: the real server, real stores.
Page-vs-file checks with a browser (verify/intel_v9, verify/daytab_stale_v1/check_daystale_v2.js) run in the cloud harness
(team/UI/work_cloud_harness_v1). Results: RUN_PROOF.md.

## Self-contained and portable (research-tool-design V4.15, H1-H21)
Everything it runs is in this folder: code/, static/, tree/ and tree_old/ (exact copies listed in VENDOR.tsv; 3 patched: PATCHES_V1.json),
bin/ (home kit). `bin/home_v1.py check` proves every copy; `bin/path_scan_v1.py` proves no machine path in code (PATH_ALLOW.tsv lists the
few named with a reason); every units and smoke run proves ISOLATION OK. Release: ARCHITECTURE.md section 5. Docs: SCOPE.md,
ARCHITECTURE.md, REQUIREMENTS.md, CHANGELOG.md, TOOL_CHECKLIST.md; older documents in docs/.

## Last receipts
See RUN_PROOF.md (commands and output lines) and BASELINE.tsv.
