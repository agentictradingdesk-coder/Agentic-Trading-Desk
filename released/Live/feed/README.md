# Live/feed: the market-data feed's home (V1.5.2, TEST)
V1.10.6 (4 Dec 2026): the availability lane reads live parts one batch at a time and runs on the system memory pool (a bookTicker hour peaked at 8-11 GB on V1.10.5).
V1.10.5 (4 Dec 2026; V1.10.4 held): the V1.10.4 code; the equal gate runs the old lane unbounded too (V1.10.3 has the budget).
V1.10.4 (4 Dec 2026): the availability lane counts the keys of a signed file and its twin on arrow columns instead of two Python sets (a bookTicker hour: 2.1 GB at peak instead of 12-16 GB, 4 s), the same numbers.
V1.10.3 (3 Dec 2026; V1.10.2 held): the availability lane is bounded per run (1 hour, 780 s, load pause included); the old lane agent removed.

V1.10 (LIVE4, 26 Nov 2026): FEED-HL also polls the info l2Book of BTC ETH SOL HYPE ZEC just before each minute end (hl_book rows, src rest); see CHANGELOG.md V1.10.

Edition: LIVE_FEED_V1_10 (FEED-HL code changed; FEED-A, health, gate, lane byte-equal to V1_9).

Agents adding a stream, an exchange, a rule or a field: start at `../AGENTS.md` and `../PLAYBOOK.md`, then `TOOL_CARD.md`, `REGISTER.tsv`,
`DATA_DICTIONARY.tsv` (V1.5.2; tests/test_register_v1.py proves every name in them exists).

LIVE4, 30 Oct 2026. Built to the team's tool protocol V4.13 (self-contained
homes); run and update rules: `../PROTOCOL_LIVE_V1.md` (in the GitHub copy) / `team/LIVE4/homes/PROTOCOL_LIVE_V1.md` (dev tree).

## What it holds
V1.3 (31 Oct): the gatekeeper's code is this home's own: `code/`, by layer, defined by ARCHITECTURE.md (made from the team's
ARCHITECTURE_TEMPLATE_V1); its tests are `tests/gatekeeper/`. V1.4 (31 Oct): the health's code too (`code/hc_*`, the format libraries
`code/fd_pulse.py` and `code/fd_recvp99.py`); its tests are `tests/health/`. V1.5 (31 Oct): the availability lane's code too
(`code/av_*`, the entry `code/feed_v17_3_avail.py`; its seal twin stays an exact copy in tree/); its tests are `tests/avail/`. V1.6
(31 Oct): FEED-HL's code too (`code/hl_*`, the entry `code/feed_v17_hl_main.py`; the signed recorder library it shares with FEED-A stays
an exact copy in tree/team/FEED/code); its tests are `tests/hl/`. V1.7 (31 Oct): FEED-A's code too (`code/fa_*`, the entry
`code/feed_v17_2_main.py`; the signed recorder library and the hourly seal child stay exact in tree/team/FEED/code) and THE STREAM
REGISTRY `code/fa_l0_streams.py`: one row per stream and per service, read by health, the gate and render; the signed library's copies
of its tables are proven equal to it (tests/fa/test_registry_v1.py, guard S10); its tests are `tests/fa/`. Every service runs from code/.
Every other file the feed services and their tests load is copied byte for byte from the dev tree (4 copies patched: a machine path
made a setting, `PATCHES_V1.json`; V1.4: 3 left; V1.5: 2), under `tree/` with the dev tree's layout, plus this home's own command, tests, settings and docs.
The patched copies no longer have the sha16s their release indexes pin: VENDOR.tsv records both sha16s of every patched copy.

| service | script in this home | launchd label it replaces |
|---|---|---|
| FEED-A recorder, Binance USD-M futures (trade, aggTrade, bookTicker, depth, markPrice, kline1m, forceOrder, OI, ...) | `code/feed_v17_2_main.py record` (V1.7: its code by layer in code/, fa_; its streams are code/fa_l0_streams.py rows) | com.volat.feed_v2_v17_2d18 (LaunchDaemon) |
| FEED-HL recorder, Hyperliquid twin | `code/feed_v17_hl_main.py` (V1.6: its code by layer in code/, hl_) | com.volat.feed_hl_v17 |
| health (minute health of both recorders) | `code/feed_v17_1_health_main.py` (V1.4: this home's code/) | com.volat.feed_health_v17_1 |
| gatekeeper (RUN/PAUSE: RECORDER_STATE.txt always RUN for jobs since V1.10.1; the real reading OK/WARN: RECORDER_HEALTH.txt; BACKFILL_GATE.txt) | `code/feed_gatekeeper_v4.py --once` (V1.3: this home's code/) | com.volat.feed_gatekeeper |
| availability lane (side files for research) | `code/feed_v17_3_avail.py --auto` (V1.5: this home's code/) | com.volat.feed_avail_v17_3_5 |

Since 31 Oct the services run from ~/volat_release/Live/feed/<RELEASE>/ (PROTOCOL_LIVE_V1 section 9): FEED-A, FEED-HL and the
availability lane from LIVE_FEED_V1_0, the health from LIVE_FEED_V1_2, the gatekeeper from LIVE_FEED_V1_3/code (the owner installed it
31 Oct 10:18Z; svc_look J20265033). ERRATUM: V1.3's README said all five ran from LIVE_FEED_V1_2 (same bytes; only the folder differs).
V1.4 switches the health alone to LIVE_FEED_V1_4/code: its plist is the installed one with the script and WorkingDirectory moved; the
release job switches it and puts the old plist back by itself if the check fails (rule book V19 0.20 (5)). Done 31 Oct 11:50:23Z
(J20265132). V1.5 switches the availability lane alone to LIVE_FEED_V1_5/code the same way (it runs every 15 min and exits: the switch
checks its first run from the new script exits 0).

## The one command
```
bash feed.sh check  settings/SETTINGS_<machine>.env        # python, data folders, fingerprints (VENDOR.tsv), machine-path scan
bash feed.sh units  settings/SETTINGS_<machine>.env        # every suite from this home, ISOLATION OK/FAILED at the end
bash feed.sh equal  settings/SETTINGS_<machine>.env <old edition folder>   # the gatekeeper's and the health's change gates (planted + 4 real days), EQUAL
bash feed.sh render settings/SETTINGS_<machine>.env        # this machine's settings_prod.json + 5 plists (every key as installed) -> RENDER_DIR/<stamp>
bash feed.sh release settings/SETTINGS_<machine>.env <NAME> # units with FORBID set; only on UNITS PASS + ISOLATION OK: RELEASE_<NAME>.json
bash feed.sh read   settings/SETTINGS_<machine>.env <run folder>
bash feed.sh submit settings/SETTINGS_<machine>.env units  # the units as a runner job (QUEUE)
```
Exit 0 done, 2 refused before any output, 3 a check or suite failed. Outputs only in OUT (outside the home), one folder per run,
one ledger line per run in OUT/FEED_HOME_LEDGER_V1.tsv.

## A new machine
1. Copy `settings/SETTINGS_EXAMPLE.env` to `settings/SETTINGS_<machine>.env` and set every path (KEY=VALUE, no quotes, no ~).
2. Python 3.11 with numpy and pyarrow (REQUIREMENTS.md). `bash feed.sh check ...` until CHECK OK; `bash feed.sh units ...` until PASS.
3. `bash feed.sh render ...`, read START.txt, install the plists by hand (the recorder plist is a LaunchDaemon: root). RENDER_DIR must be
   on the machine's own disk and never cleaned: the installed recorder reads its settings json from there.

## Data and settings (H8: inputs are checked first; data is never copied)
| key | what | read/write | can it be rebuilt? |
|---|---|---|---|
| FEED_ROOT | the recorder's root: live/, spill/, sealed/day=<D>/ (hour parts + SEALED_<H>.ok), marks/, health/, logs/, state/ | written by FEED-A and FEED-HL | no: it IS the recording. Holes are refilled from Binance's daily files (feed_refill home) or Tardis |
| ROSTER_DIR | coin rosters ROSTER_<YYYYMMDD>.csv; the newest dated on or before today (a missing week keeps last week's list). V1.9: the release table settings/data/roster (home-relative: the installed release's own copy; DATA_MANIFEST.tsv) | read | copied once from research's weekly list; a new week is a new release (REGISTER F27) |
| HEALTH_OUT | health minute files and logs | written by health | yes (it describes the live run only) |
| GATE_DIR | RECORDER_STATE.txt (always RUN for jobs, V1.10.1), RECORDER_HEALTH.txt (OK/WARN: the recorder's real reading, V1.10.1), BACKFILL_GATE.txt, flags RESEARCH_ALWAYS_RUN and IGNORE_RECV_LAG, gatekeeper logs (V1.2: a data folder beside FEED_ROOT, never inside a code tree; on the Mac _feed_ssd/feed_gate, the dev repo's team/FEED/stops being a link to it) | written by the gatekeeper; read by every seat | yes (next tick) |
| AVAIL_OUT / AVAIL_TMP / AVAIL_LOGS | availability side files (the lane's OWN store, ARCHITECTURE.md 5.5) / its TMPDIR (V1.9: AVAIL_LOGS/tmp) / logs | written by the lane | yes, from FEED_ROOT's sealed hours |
| DISKS | disks health watches (name=path,... or NONE); required: health refuses to start without it | read | - |
| LZ4_BIN | the lz4 program of the node lane (empty = /opt/homebrew/bin/lz4) | - | - |
| RENDER_DIR | where render writes the settings json and plists the installed services read | write (render) | yes: render again |
| OUT, FORBID, QUEUE, MAX_JOB_MIN | this command's outputs, the isolation proof's forbidden roots, the runner queue | - | - |

## Files
- `feed.sh` the command; `bin/render_v1.py` (render), `bin/home_v1.py` (vendor, check, release, publish), `bin/path_scan_v1.py`,
  `bin/isolation/sitecustomize.py` (the last three: the home kit team/RESEARCH/tools/home_kit, exact copies; its tests run in units as tests/test_home_kit_v1.py).
- `VENDOR_PLAN.tsv` (what is copied, by hand), `VENDOR.tsv` (what was copied, dev and home sha16s), `PATCHES_V1.json` (5 patched copies),
  `PATH_ALLOW.tsv` (9 lines, each with its reason). `home_v1.py release` writes RELEASE_<NAME>.json (every file with its sha16); `publish` is `python3 -B bin/home_v1.py publish <GitHub/Trading/Live/feed>`.
- `code/` the gatekeeper by layer (gk_l0_base .. gk_l5_tick; entries feed_gatekeeper.py and feed_gatekeeper_v4.py); `tests/gatekeeper/`
  its tests, mutants, change gate and verbatim proof; `tests/health/` the same for the health (V1.4); `tests/avail/` for the lane (V1.5); `tests/test_structure_v1.py` the guards S01-S08 on code/; `docs/receipts/PYRIGHT_code.txt`.
- `tests/test_feed_home_v1.py` this home's own tests; the copied suites run from `tree/` (feed.sh units lists them and what is left out).
- `SCOPE.md`, `ARCHITECTURE.md`, `REQUIREMENTS.md`, `CHANGELOG.md`, `TOOL_CHECKLIST.md`, `tree/README.md` (index of the copied folders).

## Status (31 Oct 2026)
V1.5 TEST: the availability lane refactored by the template, behaviour EQUAL to V1.4 (ARCHITECTURE.md 12.4); review after the ship (rule book V20 0.19).
V1.4 (live 31 Oct 11:50:23Z, switched by J20265132): the health.
V1.4 TEST: the health refactored by the template, behaviour EQUAL to V1.3 (ARCHITECTURE.md 12.4); review after the ship (rule book V19 0.19).
V1.3 (installed 31 Oct 10:18Z): the gatekeeper refactored by the template, behaviour EQUAL to V1.2; UI PASS 10:27:10Z (REVIEW_LIVE4_FEED_V1_3.md 3ab1c361).
Before (30 Oct): TEST build. Reviews: QUANT PASS as TEST with 3 items (11:24:07Z, all done); an independent agent review (in place of LAB1
Berlin) FAILED it with 5 blockers, all addressed in this version (gate V4 tests now run under pytest and a suite with no test fails; S4
fixed; render keeps every key of the installed plists and writes to RENDER_DIR; evidence: the next units run). Next: units PASS with
ISOLATION OK on these files, the agent's re-review, `release LIVE_FEED_V1_0`, publish to GitHub/Trading/Live/feed, the proof from there.
