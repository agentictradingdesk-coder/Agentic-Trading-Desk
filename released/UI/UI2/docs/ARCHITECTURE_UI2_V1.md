# ARCHITECTURE_UI2_V1 (UI seat, 28 Oct 2026; research-tool-design V4.11.0 sections 1, 2, 0c; scope: SCOPE_UI2_V1.md)

## 1. Design note
1. QUESTION: what does the program show the owner right now (market, days, live, news, health), read from the stores that hold it?
2. UNIT: one page answer (JSON from /api/<tab>/) drawn by one static/<tab>.js.
3. KNOWN AT: each page shows the as-of of its source (intel day, lab day, live checkpoint, news file time) and its age; the UI adds no
   later information to any value. It holds no decision clock: it computes nothing.
4. INPUTS: the stores in DATA_MAP_V1.tsv, each through its owner's reader or contract file; SETTINGS: settings/ui2_settings.json.
5. NOT IN IT: any computed market value, any write to another seat's store, research reads, trading (SCOPE_UI2_V1.md).
6. DELIVERABLES (done when): the home holds every live file (BASELINE = RELEASE pins); every menu tab passes the smoke on the real
   stores; the move proof says SAME; the README example runs as written.

## 2. The parts
```
browser  --GET /dashboard/ ...-->  code/u2_server.py  (ThreadingHTTPServer 127.0.0.1:8762, one face per route, /api/ log)
                                      |  imports first: code/u2_settings.py  <- settings/ui2_settings.json (every path)
                                      |  then faces:    code/u2_faces/<tab>.py   (ROUTES; read, never compute)
                                      |  readers:       code/u2_lab3day.py (lab3.days), code/u2_livechart.py + u2_livesnap.py (live),
                                      |                 code/u2_livefast.py (feed reader), code/u2_read.py (legacy root, top bar)
                                      v
static/u2.html + u2.js (the shell, menu, badge)  +  static/<tab>.js (draws the payload; printing rules tested in verify/)
```
- Menu tabs (static/u2.js FACES): Dashboard (/dashboard/, dashboard.py + dashboard.js; since 28 Oct the default view is
  static/intel_v9.html in a frame (V9 = intel_v8.html + tools/intel_v9_charts_v1.js by tools/make_intel_v9_v1.py: what changed, worth watching, the coin candle chart (V9.1, static/lightweight-charts-5.2.1.standalone.production.js loaded by a script tag, no CDN; static is flat: u2_server serves static/<basename>); V8 daily report: tools/make_intel_v8_v1.py = intel_v6.html + REPORT_WORDS + V8_WORDS + the V7
  helpers + tools/intel_v8_report_v1.js, whose arrange8() places the panels into the brief's 9 sections and adds the report panels), which asks /api/dashboard/ itself; ?view=health = run health, ?v=3 = the 27 Oct page), Day (/day/, dayone.py + u2_lab3day.py +
  dayone.js), Live (/live/ -> u2_livechart.py; /livelayer/ tables), News (/news/, news.py + news.js).
- Retired tabs keep answering at their addresses (u2_read.py + their faces), frozen; DISABLED_FACES in u2_server.py.
- THE DASHBOARD PAGES (28 Oct 2026): static/intel_v4.html = QUANT's reviewed template (team/RESEARCH/tools/intel_dashboard/docs/
  design/mockup_v5/template.html; moved there by QUANT 28 Oct 10:50Z) + UI's loader, 14-day lines and footer, made by tools/make_intel_v4_v1.py; static/intel_v5.html =
  intel_v4.html + the panels in tools/intel_v5_panels_v1.js, made by tools/make_intel_v5_v1.py; static/intel_v6.html (served, 28 Oct) =
  intel_v5.html + the section 5f panels in tools/intel_v6_panels_v1.js (v6Market/v6Coin before the V5 panels; whaleMarket/whaleCoin
  replace the Coming chip), made by tools/make_intel_v6_v1.py; static/intel_v7.html (served, 28 Oct) = intel_v6.html + tools/intel_v7_layout_v1.js:
  after route() draws a page, arrange(c) MOVES the drawn panels (no number made) into 7 sections by their h3 title (V7.2 order Brief, Move, Positioning, Flows, Why, Into the next day, Coins; table PLACE;
  a panel no row matches is marked data-unplaced and fails the checks), splits a two-panel row whose halves belong to different
  sections, adds the sticky bar (scrolls by script: the address stays the route), the Unusual-today strip (prints the file's UNUSUAL_TODAY flags, interface 5g), est. badges and the
  collapsed details; made by tools/make_intel_v7_v1.py, which first words the V6 page as a daily report (V7.2: table REPORT_WORDS, each
  phrase matched an exact number of times; 'at <D> 24:00 UTC' through closeAt(); the header gets the file's write time). Never edit the html by hand: change
  the template, the panels file or the make tools and remake (the make tools refuse when an anchor is not found exactly once).
  Routes inside the page: #market, #coin=<COIN>. Server side: code/u2_faces/dashboard.py intel() picks the day (newest
  COMPLETE/PARTIAL, sha16 = receipt, version intel_day_v3, day=<D>.aside_* ignored) and _history_row() copies each of the 14 newest
  good days' scalar values (cells, plain market scalars, coins[C].derived scalars) unchanged; lists stay out.
- u2_livesnap.py is the only UI writer of data: started by livelayer.py as its own process (nice 10) once per live checkpoint; it
  writes <U2_LIVE_CACHE> whole (tmp + replace). u2_server.py appends the /api/ log.

## 3. DATA (section 0c)
Every store read or written: DATA_MAP_V1.tsv (17 rows; which panel reads which key: UI_DATA_INTERFACE_V1.md; path pattern, format, writer seat and tool, cadence, contract, UI reader,
what the page shows when it is missing). Where new data goes: DATA_LAYOUT_V1.md. The ONE place a path is written:
settings/ui2_settings.json, loaded by code/u2_settings.py before any face (an unknown, missing or relative key refuses by name; an
environment value wins, so tests and the move proof point a copy at planted or spare folders). No second reader: lab_days only through
lab3.days, the feed only through team/FEED's reader, the live state only through the live layer's own code.

## 4. Same answer every time
A page is a pure read of files at their as-of: two asks with no file change answer the same JSON but for timing fields (the move proof
compares exactly that). Caches are keyed by path, mtime, size (and inode where used): a rewritten file is read again. Static files are
served no-store; the stale-server guard (u2_server _build_stamp) names any loaded file that differs from disk.

## 5. Running it
One process, framework python 3.11 by full path (Homebrew 3.15 has no numpy: 21 Oct learning), started only by the restart job
(jobs/TEMPLATE_restart_ui2_v2.sh, tools/restart_ui2_v2.py) after a smoke on a spare port (tools/server_smoke_v1.py) and, for a move, tools/compare_homes_v1.py.
PRIORITY (29 Oct 2026): the restart job does NOT renice itself, so the server starts at the runner's nice (15), not 20. At nice 20 macOS
os.nice raises EPERM and the Live tab's children (u2_livesnap, u2_livefast) never started (27 Oct 07:16Z to 29 Oct; LIVE4 kept it alive by a
keeper job). livelayer.py starts them with preexec_fn=_nicer, which lowers the child by 10 and never fails on EPERM.

## 6. Tests (verify/)
settings_v1 (loader: 11 tests, 6 mutants), intel_dash_v1 (dashboard reader 19 + printing 97 checks, 23 mutants), intel_v4 (page vs
file 46 checks, 6 mutants), intel_v5 (page vs file 74 checks incl. interface 12b, 13 mutants; Playwright), intel_v6 (page vs file 109 checks = V5 +
interface 5f, 15 mutants; Playwright), intel_v9 (306 checks = V8.3 + V9.4 colours, Binance waterfall, sessions vs market + V9.3 market chart + + V9.0 what changed, worth watching, worst minute $ per coin + V9.1 coin chart series = the file + V9.2 price-axis forced-order map, heat scale and blind test V3 fixes, 99/99 mutants; Playwright), intel_v8 (206 checks = V7.3 + the V8 brief acceptance + every treemap coin named + 5j flows adding up + blind test V2, 29 mutants; Playwright), intel_v7 (168 checks = V6 + the 7-section daily-report layout + 5g + 5h Hyperliquid + the coin list above the bar, 30 mutants; Playwright), news_cal_v1 (calendar
41 checks, 9 mutants), daytab_lab3 (Day tab, 20 tests, 24 mutants), api_log_6_2d, xt_read_6_2c, live_names_6_2b, livelayer_nice_v1 (the Live tab's children start at nice 20: 7 checks incl. a real child at the highest nice); smoke and move proof
as jobs. Not applicable to a viewer (reason: it writes no lab value and makes no decision): lookahead plants, research seal, money,
proof-of-meaning rows; the meaning check is the source owner's screen-to-file match.
