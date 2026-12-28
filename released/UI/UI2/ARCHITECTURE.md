# ARCHITECTURE: UI2 V2.116 (Scribe, 9 Dec 2026; V2.116 (9 Dec 2026, Scribe): tables and charts on a phone, after the common mobile patterns: a wide table slides inside its own box with its first column held and its right edge faded while columns are hidden (u2.css, u2.js more-r), one line per row, tighter boxes; the Live and Day chart is drawn at the phone's own width instead of a 560 px drawing shrunk to fit (dayone.js), and under 480 px the kit chart keeps at most 4 time labels, drops pin labels, puts each chart's value on its own line and leaves out gap labels that would overlap (u2chart.js); nothing changes above 760 px)
Earlier detail (modules, intel make chain, every route): docs/ARCHITECTURE_UI2_V1.md. This file: how the portable home is built and runs.

## 1. The home (one folder, everything it runs)
| path | what |
|---|---|
| ui2.sh | THE ONE ENTRY: check, units, run, smoke, submit (reads settings/ui2_settings.json) |
| code/ | the server (u2_server.py); the readers in code/u2_readers/, one per data store (common, legacy, venue, news; V2.11, prefixed V2.12) and u2_lab3day.py (lab days), u2_livechart.py, u2_livesnap.py, u2_livefast.py (the live layer); faces in code/u2_faces/: the 6 the release serves (U2_FACES) and nothing else (V2.6) |
| static/ | the page: u2.html shell, u2.js, u2chart.js, dayone.js (Day and Live), dashboard.js + intel_v9.html, news.js, calendar.js |
| settings/ | ui2_settings.json (THE settings file of this machine: data paths, python, port, test_port, node, out, forbid, queue), ui2_settings_EXAMPLE.json (every field with placeholders), the 2 home tables (DAYTAB_OPENING_PICKS_V1.tsv, PRODUCER_WORDS_V1.tsv) |
| tree/ | exact copies of other seats' code and tables, in the dev tree's layout (VENDOR_PLAN.tsv -> VENDOR.tsv) |
| tree_old/ | exact copies of the old tree's code (tools/*.py) in its layout; 3 patched to read the old tree's DATA root from the settings (PATCHES_V1.json) |
| bin/ | home kit (home_v1.py, path_scan_v1.py, isolation/sitecustomize.py) and smoke_ui2_v1.py |
| tests/, verify/ | the home kit's tests; UI2's unit tests, page checks and mutants |
| tools/, jobs/ | the intel page make chain and older dev tools; jobs/README.md only (V2.4: the old dev-folder job templates moved to team/UI/retired/ui2_home_v24/) |
| docs/ | CHART_CANON_V1.md (the manual of the kit U2C, static/u2chart.js: one entry per export, guard G13) KIT_CENSUS_V3.tsv (guard G14's baseline; V2.31: a word's colour too), DATA_MAP_V2.tsv and UI_DATA_INTERFACE_V2.md (every place and key the UI reads, each with its machine contract in contracts/); older documents (V1 manual, scope, architecture, data map, data layout, interface, research) |
| contracts/ | V2.31: one machine contract per data store the UI reads (README.md lists them with their owners' rulings); tools/check_data_contracts_v3.py checks them, `bash ui2.sh contracts <settings>`; PAGE_TOKENS_NOT_DATA_V1.tsv names the page's words that are not keys |
| .twins/ | every .pre_UI_ twin, out of sight (nothing deleted) |

## 2. How it runs
`ui2.sh` reads ui2_settings.json (unknown fields refused), unsets every U2_* and Python path variable, then names the file (U2_SETTINGS)
and the 6 faces of the 4 tabs (U2_FACES). u2_settings.py loads it: DATA paths absolute on this machine; CODE paths relative = inside the
home (tree/, tree_old/, settings/), so the same file works wherever the home is installed. smoke and units point the Live cache and
the ask log at their run folder (the environment wins). The server runs `python -B code/u2_server.py <port>`; it starts
two kinds of children (the Live snapshot u2_livesnap.py through taskpolicy, the fast lane u2_livefast.py), which inherit the same
environment, so the isolation hook (bin/isolation/sitecustomize.py, first on PYTHONPATH) runs in every Python process.
ONE SAVE, ONE VIEW (V2.16): the Live snapshot appends its record files (px, a1, ind, flow, ml) and writes the open hours BEFORE
latest.json. So the open hours go to the slot latest.json does not name (alarms_open_a.npz / _b.npz), and latest.json carries
`files` = {open_days, bytes: {path in the cache: size}} measured after every append; every Live reader goes through
u2_faces/livelayer.save_rows (only the bytes the save names on an open day; a file it does not name holds no row yet; a closed day or
a pre-V2.16 snapshot whole) and open_hours_file. A page therefore never mixes two saves (verify/live_tear_v1).

## 3. DATA (read only, never copied; the settings name each)
| setting | store | read by |
|---|---|---|
| U2_LAB_DAYS | lab days (lab3 format) | Day tab, through tree/team/LAB3/code/lab3 |
| U2_LAB_DAYS_LIVE | live layer day files | Dashboard health, Live tab |
| U2_INTEL_DAYS | QUANT's daily intel files | Dashboard |
| U2_FEED_ROOT | the live feed (feed_v2) | Live fast lane (tree/team/FEED/code), Dashboard health |
| U2_NEWS_STATE | the news classifier's state | News tab |
| U2_LIVE_SETTINGS, U2_LIVE_STATE | the live layer's settings file and state (checkpoints, tx) | Live snapshot |
| U2_FORENSICS_ROOT | the old tree: only the rows of LEGACY_DATA_V1.tsv (prewalk chain badge, newsfeed calendar, registers, FLAGS.md) | u2_read |
Written (outside the home): U2_LIVE_CACHE (Live snapshots), U2_API_LOG_DIR (one TSV a day), out (run folders, UI2_LEDGER_V1.tsv).

## 4. Proof
- `check`: settings, data folders, every copy's sha16 (home_v1 check), no machine path in code or tables (path scan, PATH_ALLOW.tsv).
- `units`: the home kit's tests, the kit guards G13 (tests/test_canon_v2.py: every U2C export has a manual entry and back, each entry once) and G14 (tests/test_kit_census_v3.py, V2.31: a word's colour from a value too; per served page, in the whole file, own SVG, direct Lightweight Charts, hand-built table, a size set from a value and a colour made from a value never above docs/KIT_CENSUS_V3.tsv), G15 (tests/test_register_v1.py: REGISTER.tsv and TOOL.json are true), G16 (tests/test_version_v1.py, V2.31: one edition name), the data contract checker's tests (verify/data_contracts_v3) and the market page's keys against its contract (test_page_keys_v1), the prefix guard G12 (tests/test_prefix_v1.py: u2_ prefix, one name one file across the server's import folders, no stdlib shadow; planted teeth), settings (18), intel reader, Day tab (20 planted), Day stale (9), Live nice (7), Live keeper (13), Live slow (9); node printing tests
  where node is.
- `smoke`: a second server on test_port: every page, static file and API of the 4 tabs, the Live snapshot, an old face refused, no crash.
- Every units and smoke run: ISOLATION OK and HOME UNCHANGED. RUN_PROOF.md holds the commands and results.

## 5. Release (research-tool-design H20-H21)
edition -> `bin/home_v1.py release UI2_V<x>_<y>` -> `install ~/volat_release/UI` (read-only folder) -> `ui2.sh check/units/smoke` from the
install with forbid ${HOME_DIR}/dev:${HOME_DIR}/Documents/GitHub -> `current` -> RUN_PROOF.md, BASELINE.tsv -> `github
~/Documents/GitHub/Trading/UI <archive>` -> the owner commits. The live UI on 8762 moves to the install only with the owner's go.

## 6. Adding things
Start at `../AGENTS.md` (which file answers what) and `../PLAYBOOK.md` (the steps). Every kind of change has one row in `REGISTER.tsv`:
the files to touch, the functions to use, the test to add, what never to do; guard G15 (`tests/test_register_v1.py`, in units) fails a
release when a row names a file, a function or a test that does not exist, so the register cannot go stale.
| to add | read | usually |
|---|---|---|
| a metric of a built day | R01 | no UI change: one METRICS_V1 row, the Day tab shows it by name |
| a metric of the live layer | R02, R03 | ask LIVE4 first (a live-layer edition); then at most a GROUPS entry |
| a new kind of live record file | R07 | `save_rows`, never `np.fromfile` (one save, one view) |
| a tab | R05 | a face `u2_faces/<tab>.py` with ROUTES, its page drawn only with the kit, a golden list and a smoke check |
| a data store reader | R06 | one reader, every value with its read_from, every empty value a word |
| a table or a chart | R08, R09 | `U2C.table` (node, cell_class, head_title, on_row, groups, cell_ref when needed), `U2C.timeChart`; never a hand-built table (G14 counts) |
| an empty value, its source, a colour, a control | R10, R11, R12, R13 | a named word, the read_from on the hover, the shell's colours by role, the kit's pickers |
| a kit function | R14 | `static/u2chart.js` + its manual entry (G13) + a node test and mutants |
| a release | R15 | the release job: held install, tests from the install, gate against the live edition, then GitHub, then current |


## The chat pass-through (V2.46)
code/u2_chatrun.py serves /chatrun/* on THIS server's port (the built-in browser reaches no other port). route() is pure: it checks the doors (header X-UC-Token = the runner's token, Host = own port, Sec-Fetch-Site same-origin or none, no foreign Origin, text at most 8000 characters, chat ids only in their own shape) and maps the call; handle() calls the runner on 127.0.0.1:<its port> and copies the answer back as it comes (the live stream). A send arrives as a GET (this server is GET-only) and goes on as the runner's POST. /chatrun/ is not in the API log (no question, no token is written). The page (static/chat.js) uses only these routes and says in the thread when one fails. Test: verify/chat_proxy_v1 (17 checks).

## The Chat tab (V2.45)
Face code/u2_faces/chat.py answers /api/chat/ from the one reader code/u2_readers/chat_state.py, which says whether the chat runner (tool UI_CHAT, released under UI/UI_CHAT, its own process) is up and its port and token, and starts it when it is not (touch of <U2_CHAT_STATE>/chat.asked; the runner ends by itself after its idle time). This server stays GET-only and computes nothing for the chat: static/chat.js talks to the runner at 127.0.0.1:<port> (stream, send, stop), and draws only through the kit (U2C.chatThread, U2C.chatComposer). The side bar is the shell's, with the recent chats added under the pages on this tab. Settings: U2_CHAT_STATE, U2_CHAT_RUNNER, U2_CHAT_SETTINGS. What the chat may read or run is UI_CHAT's (code/uc_hook.py), not UI2's.

## The nightly trim (V2.47)
`code/u2_livehist.py` (the history keeper, started by the Live chart, ends 30 min after the last ask) runs once a day: `H.move_old` (days older than yesterday to `_old/`), then `trim_once`:
- `u2_readers/live_trim.live_keeper_only`: trims only when `U2_TRIM_KEEP_DAYS` is a whole number and `U2_LIVE_CACHE` is the settings file's own Live cache (the live 8762); a smoke server (own cache) or a gate server (a clone) logs `trim off`.
- `trim_hist_old`: `<U2_LIVE_HIST>/_old/day=<D>`, D at least keep days before today, deleted; anything but store folders of `.bin`, `codes.tsv`, `words.tsv`, `state.json` inside: SKIP_UNKNOWN, left whole.
- `trim_cache`: `<U2_LIVE_CACHE>/<D>`, D at least keep days before today, only when `<U2_LAB_DAYS_LIVE>/day=<D>` exists. Kind by kind: px→PRICE (with index.json), a1→A1, a1band→BAND_LIVE, flow→FLOW_LIVE, ind→IND_LIVE: deleted only when the sealed store holds files; everything else (ml.bin, a kind with no sealed store, unknown files) is renamed into `<U2_LIVE_CACHE>/_kept/<D>/`, never over a file; the empty day folder is removed, so `u2_livechart.days_held` no longer lists it. NO_SEALED and KEPT_CLASH days stay whole.
- Keep days below 2 are raised to 2: today and yesterday are never touched. Links are never followed. Each result is one line in `<cache>/hist/hist_moves.log`; a failure is logged and the keeper goes on.

## The lighter Live tab (V2.48)
- `/api/live/?part=series&m=...&since=<us>`: `u2_livechart.tail_rows` cuts every list as long as `as_of_us` to the rows at or after `since`, for every pinned series and the three price roles; `tail_since` marks a cut series; the whole-day counts (`rows`, `n_*`) stay. Without `since` the answer is as before (the gate's routes).
- `static/dayone.js`: `d0bSince` asks from the live layer's newest minute (`live.T_us`) less 10 min, and asks the whole day after a new page, every 30 min, or when a pinned series is not kept yet; `d0bMergeTail` keeps the page's rows before `since` and appends the answer's; `d0bMergePrice` does it per price role. No ask while `document.hidden`. A new UTC day reloads the page.
- The 3 s price tick moves the open minute's point as before and draws the chart again only on a new minute, or at most every 15 s when the price moved.
- `/api/livenow/?coin=&open=1&cg=<group>&mg=<group>` (`u2_faces/livemetrics.livenow`): the rows of the open groups only, the counts as `coin_n`, `market_n`; `static/livenow.js` asks every 30 s and when a group opens.
- `static/u2.js`: a page open more than a day reloads once while hidden (or at 26 h).

## The binary hour files (V2.50)
`u2_readers/live_rows.py`: `stems(day, name)` lists the hours of `<name>_HH` in any form; `form()` picks `<stem>.parquet`, else the `<stem>.r<pid>.arrow` parts (name order), else `<stem>.tsv`; `lines_of(table)` gives the tsv's own lines (export schema: value_text, else repr(value); stale 1/0; other names: the string columns joined); `tail()` takes about n bytes as n/90 rows from the end; `counts()` reads row counts cheaply (parquet footer). `live_export.newest_files` returns a .tsv path or an hour key `<day>/<stem>`; `hour_size`, `tail_lines`, `contract_of` take both. The history keeper (`live_hist.keep_once`) reads a binary hour by rows with state `bin:<stem>`, never its tsv.
