# UI2: the owner's UI (http://127.0.0.1:8762/), as a tool
Home: ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/UI2 (since 28 Oct 2026; before: TradingPlatform/volat-agent/
forensics/ui2_20260817, kept, see MOVED note there). Owner seat: UI. Reviewer: LAB1 (NOT REVIEWED while the owner's pause of 27 Oct 08:20Z
holds). Skills followed: research-tool-design V4.11.0, research-tool-testing V1.12 (copies: team/UI/receipts/q_20263159/). PAPER F258.

## 1. Purpose and limits
UI2 prints what the program's stores hold: Dashboard (Market: QUANT's intel day; Run health), Day (any built lab day), Live (the open
day from the live layer), News (live stories and the macro + crypto calendar). It computes no value (SCOPE_UI2_V1.md). Proven: every
menu tab answers on the real stores (smoke), the printing rules (unit tests and mutants in verify/), the move to this home (move proof:
same answers as the old home). Not proven by UI2: that a source's numbers are right; that is the source owner's proof.

## 1b. The Dashboard tab (28 Oct 2026, V9: the daily report + what changed + worth watching)
V9.0 (QUANT brief docs/design/PROMPT_UI_INTEL_V9_CHARTS.md, interface 5k 213cda69; 'more emphasis on what changed in the
last 24 hours and what is worth watching and why'): static/intel_v9.html = intel_v8.html + tools/intel_v9_charts_v1.js (tools/make_intel_v9_v1.py).
The day opens with 'What changed since the day before' (market.CHANGES / derived.CHANGES: the file's text, the before -> after pair in the row's
units, click = its section) and, on the market, 'Worth watching' (market.WATCH: coin, day move, the why sentence, signal chips that open the coin
page at their section; 'Facts of the day that line up. Not advice.'); the worst minute shows $ per coin (top_usd). Check:
`node verify/intel_v9/check_intel_v9_v1.js <base url> <INTEL_20261027.json> [shots dir] [HL base url]` (306 checks = the V8.3 checks + V9.0 + V9.1 + V9.2 + V9.3 + V9.4),
verify/intel_v9/mutants_intel_v9_v1.py (99/99). V9.1 (brief 2.1): a coin's 'When did it move' is one chart of hourly candles
(derived.CANDLES_H, green up / red down) with 4 panes under it on the same hours: forced orders (LIQ_SHORT_H up blue, LIQ_LONG_H down orange),
open interest (OI_H, coins), funding (FUND_H in bp per hour) and Binance takers (derived.NET_TAKER_H bars + CVD_H line); one crosshair, one read-out
of that hour. Library: TradingView Lightweight Charts 5.2.1 (Apache-2.0), vendored flat at static/lightweight-charts-5.2.1.standalone.production.js (u2_server serves static/<basename> only)
(sha16 e21cc5caa0226ef3, npm lightweight-charts@5.2.1), no CDN; attribution in the About fold and the chart logo. V9.2 (brief 2.2): forced orders by price
at the close drawn ON the candle chart's price axis, right of the last candle (derived.LADDER: +1..+5% shorts blue above, -1..-5% longs orange
below, the file's $, bar length vs the largest level, 'estimated'; the price scale widens to +/-5% so every level shows); the hour-by-level heatmap
(derived.LADDER_H) gets a legend with its $ scale (0 to the grid max, square-root shade). Blind test V3 (QUANT 18:41Z) in the same landing:
pane names placed from each pane's element, never from a replaced chart; an hour label for every hour (00..23) under the chart; funding axis in
bp; overlays redrawn when a hidden page gets its size; each WATCH chip shows its own why (R20 signals[].why); treemap colour stronger near 0
(square root), 7 legend steps, % on mid tiles. V9.3 (brief 2.3): the market's 'When did it move' is one chart:
every coin's derived.PATH (thin grey) behind market.PATH_MEDIAN (bold), the file's TOP_UP / TOP_DOWN first 3 coloured (green / red) and named
at the right edge with their last value; panes: forced orders (LIQ_SHORT_H up, LIQ_LONG_H down) and Binance takers (NET_TAKER_H + CVD_H); one
read-out per hour (median, top 3, bottom 3, forced, takers, most forced out = LIQ_TOP_H). V9.4 (brief 3, 2.7, 2.8): colours page-wide:
price and flow green up / red down (--up #26a69a, --down #ef5350; light #089981 / #f23645), longs orange / shorts blue in their own variables
(--long, --short) for every forced-order and long/short mark; Binance by fill size adds a waterfall bar (large, small, last minutes) that ends
at the takers' net (NET_TAKER); a coin's sessions show the median coin as an outlined bar behind each session (market.SESSIONS).
R21 (QUANT 20:17:37Z, interface 5l): the market chart's lines are derived.PATH_OPEN / market.PATH_OPEN_MEDIAN, 25 points 00:00..24:00 from the day
open, so each line ends at the day move printed beside it; the read-out shows the lines at the hovered time (the close by default) and the bars
of the hour that starts there; read-outs sit under the charts so the chart never moves while the pointer is on it.
V9.5 (QUANT 20:57:12Z): no internal wording on the page ('Hyperliquid (all accounts).', 'Estimated:', sectors without the list maker);
the page-vs-file check fails on 'not reviewed' or "QUANT's" text. The V8 page below stays as the base the V9 page is made from.
V8: static/intel_v8.html, made by tools/make_intel_v8_v1.py from intel_v6.html + the V7 helpers
(tools/intel_v7_layout_v1.js) + the V8 report of tools/intel_v8_report_v1.js (QUANT brief docs/design/PROMPT_UI_INTEL_V8_REPORT.md 2b5a312f,
interface 5i; 'a daily report', ~12:20Z 'copy the best of our competitors'). 9 sections in the brief's order, the same on
market and coin pages: 1 The day (the day in 5 lines = market.HEADLINES, totals strip, the 4 tiles, treemap 'Where did the money go?' sized by
open interest and coloured by the move, return buckets, was the move big), 2 Why, 3 Who drove it (Binance whales vs retail, Hyperliquid by
account size, positions, takers, futures vs spot, funding), 4 Forced out, 5 When (path, sessions, sectors, coins x hours), 6 Last 14 days
(coins x days: funding a year, OI change, day move; the report day outlined), 7 Unusual on <D>, 8 Into the next day (as of <D> close),
9 Coins (Peers on a coin). Blind-test fixes (QUANT 12:55:33Z): one whale word (top 100 positions vs whales = accounts over $1M), the file
path and sha16 in a closed 'About this report' fold, no trust/proxy/QUANT's-list/alarms text, a 'Words used on this page' glossary fold.
V7 (static/intel_v7.html, kept, no longer framed) = intel_v6.html + the V7 layout of tools/intel_v7_layout_v1.js, made by
tools/make_intel_v7_v1.py): V7.2 a DAILY REPORT of the closed UTC day: header
past tense, values at the close labelled "at <D> 24:00 UTC" (make_intel_v7_v1.py REPORT_WORDS); 7 named sections in a fixed order, the same on
market and coin pages (1 Brief, 2 Move, 3 Positioning, 4 Flows, 5 Why, 6 Into the next day (as of <D> close: key levels, forced orders, what was
scheduled), 7 Coins / Peers on a coin), a sticky section bar, an "Unusual on <D>" strip in the Brief (the file's own flags,
interface 5g: market.UNUSUAL_TODAY, coins[C].derived.UNUSUAL_TODAY, max 5, text as written, chip scrolls to its section), "est." on the forced-order estimates, the heatmap and all-coins table collapsed.
intel_v6.html = (intel_v5.html + the V6 panels of tools/intel_v6_panels_v1.js, made by
tools/make_intel_v6_v1.py, interface section 5f: where did it happen (sessions), key levels (open/high/low + times, VWAP, yesterday's
range), is this move big (7d, 30d, x usual), who paid funding, worst minute, sectors, Binance whales vs retail FILLED;
intel_v5.html = intel_v4.html + the V5 panels of tools/intel_v5_panels_v1.js, made by tools/make_intel_v5_v1.py: who was aggressive (CVD), forced orders (ladder + 24 h heat), futures vs spot, funding stretched, book
thin, market heatmap coins x 24 h, Hyperliquid (Unavailable for a day without it), exchange notices;
intel_v4.html = QUANT's reviewed template team/RESEARCH/tools/intel_dashboard/docs/design/mockup_v5/template.html + UI's loader and
14-day lines; tools/make_intel_v4_v1.py rebuilds it from the template). Remake order: v4 -> v5 -> v6 -> v7; never edit the html by hand, reading /api/dashboard/ (the newest good
intel_days_v3 day, contract team/RESEARCH/tools/intel_dashboard/INTEL_UI_DATA_INTERFACE_V1.md). Routes: /dashboard/ (market),
/dashboard/#coin=ZEC (a coin), ?view=health (run health), ?v=3 (the 27 Oct page, until the owner retires it). Page vs file check:
`node verify/intel_v8/check_intel_v8_v1.js <base url> <INTEL_20261027.json> [shots dir] [HL base url]` (206 checks = the V7.3 checks + the V8
brief's acceptance: 5 lines as written, 8 buckets adding up, 52 treemap tiles with BTC largest and colours by sign, totals, cohort bars, forced,
14-day grid and tabs, no internal text, glossary) and verify/intel_v8/mutants_intel_v8_v1.py (29/29). V8.3 (QUANT blind test V2 14:55:12Z): the last 14 days in words
(3 highest and 3 lowest on the report day, '+N more at' when tied; a coin's highest and lowest days); plain words where a term stands
(dotted underline with the meaning: bp, CVD, base, sampled, P1-P3, z, top 100 minus crowd) and more glossary lines; Hyperliquid sizes all on
one side say the other side was resting orders. V8.2 (QUANT 14:30:57Z, interface 5j): Binance by fill size reads 'Large or small
trades on Binance?' with a third line 'Last minutes, not split' (BN_FLOW_EDGE) so the three add up to the takers' net; funding paid says 'over the day'. V8.1 ('some names are not visible'): mid-size
tiles show the coin name; tiles too small for a name are listed under the map, largest first, so every coin is named. `node verify/intel_v7/check_intel_v7_v1.js <base url> <INTEL_20261027.json> [shots dir] [HL base url]` (168 checks = the V6 checks +
the layout and interface 5g on 27 Oct efc6ccf0: sections, order, placement, strip, est., collapse, sticky bar; Playwright) and its mutants
verify/intel_v7/mutants_intel_v7_v1.py (30/30). V7.3: Hyperliquid filled (QUANT 5h): market lists show the value they are ranked by,
HL totals and the coin's account counts and OI; the coin grid 'Futures vs spot, funding and the book' sits in Positioning. V7.1: the header's coin list opens above the
sticky section bar (.top z-index 30 over the bar's 20); checked by the point under the list. Older pages keep their checks: V6 verify/intel_v6/ (109, 15/15), V5 (74, 13/13), V4 (46, 6/6);
their frame checks expect their own file and are retired once a newer page is served.

## 2. Quick start
- Open http://127.0.0.1:8762/ on the Mac mini (127.0.0.1 only: not from another computer or a phone).
- Is it up? `jobs/TEMPLATE_ui2_alive_v2.sh` as a runner job (read only: listener, interpreter, crash grep, on-disk sha16s).
- Run it on a spare port for a test (never touches 8762), from the Mac:
  `cd team/UI2/code && U2_API_LOG_DIR=/tmp/u2test /Library/Frameworks/Python.framework/Versions/3.11/bin/python3 -B u2_server.py 8785`
  then open http://127.0.0.1:8785/dashboard/ . Expected: the same pages as 8762.
- Restart 8762 (only after a smoke; one restart per landing): `jobs/TEMPLATE_restart_ui2_v2.sh` as a Q_UI runner job.

## 3. Inputs
Which page part reads which key: UI_DATA_INTERFACE_V1.md. Every place UI2 reads: DATA_MAP_V1.tsv (path pattern, format, writer seat, cadence, contract, what the page shows when missing).
The dashboard's contract: team/RESEARCH/tools/intel_dashboard/INTEL_UI_DATA_INTERFACE_V1.md (QUANT). The news contract:
team/LIVE5/ARCH_NEWS_CLASS_V2.md section 5. The lab's: team/LAB3/LAB3_ARCH_V1.md section 14. A new source follows DATA_LAYOUT_V1.md.

## 4. Settings
settings/ui2_settings.json: `paths` holds the 17 U2_* keys (every key is a DATA_MAP row), `python`, `port`. Loaded by
code/u2_settings.py before any face: unknown key -> SETTINGS_UNKNOWN_KEY, missing -> SETTINGS_MISSING_KEY, relative ->
SETTINGS_NOT_ABSOLUTE, unreadable -> SETTINGS_UNREADABLE; the server does not start. A U2_* already in the environment wins (tests).
Moving a store = one line here + a restart. Tables: settings/DAYTAB_OPENING_PICKS_V1.tsv (Day opening picks),
settings/PRODUCER_WORDS_V1.tsv (plain names of producer groups).

## 5. Execution
`code/u2_server.py <port>` (framework python 3.11 by full path). Routes: /<tab>/ serves the shell, /api/<tab>/?... answers JSON,
/static/... files (no-store). Writes: the /api/ log (U2_API_LOG_DIR/API_LOG_<D>.tsv) and, while a Live page is open, the live
snapshot (U2_LIVE_CACHE, by code/u2_livesnap.py). Restarts and smokes only as runner jobs (Q_UI), never by hand; a restart reuses the
listener's interpreter (tools/restart_ui2_v2.py --code <home>/code; v1 kept, it refuses a server started in another home).

## 6. Outputs and verification
- Pages: JSON per tab; every payload carries read_from paths, `_build` (stale-server guard) and the chain badge.
- Words a page may show instead of a number: Unavailable, No data, Not updated, Not listed, No comparison, Not graded yet (dashboard);
  NOT_RUNNING, NEWS DOWN (news); not built (day); NO-SNAPSHOT, NOT YET (live). Never a blank or a zero for a missing value.
- Tests (run from this folder, framework python; node for .js):
  `python3 -B verify/settings_v1/test_u2_settings_v1.py code/u2_settings.py` (11) and `mutants_u2_settings_v1.py` (6/6),
  `python3 -B verify/intel_dash_v1/test_intel_reader_v1.py code/u2_faces/dashboard.py` (16),
  `node verify/intel_dash_v1/test_intel_fmt_v1.js static/dashboard.js` (97), `node verify/news_cal_v1/test_news_cal_v1.js static/news.js` (41).
- Smoke: `tools/server_smoke_v1.py --home <this> --work <new dir beside it> --out <dir> --port 8785 [--put ...] [--url ...]`.
- Move proof: `tools/compare_homes_v1.py --home <this> --port 8785 --ref 8762 --out <dir> [--moved OLD=NEW]` -> COMPARE PASS.

## 7. Troubleshooting
- A page says BREAK with a traceback: the face raised; the server stayed up. Read the named file and line.
- Day tab slow on the first page after a start (30 to 50 s on a loaded Mac): cold lab3 read; the next pages answer in about 0.1 s.
- Dashboard shows an older day: the newest intel day has no COMPLETE/PARTIAL receipt or its sha16 differs; Run health names why.
- NEWS DOWN: the news process stopped writing (LIVE5). Live DOWN banner: the live layer stopped saving (LIVE4).
- A crash on the Mac shows a dialog on the owner's screen: never run crash experiments on the Mac; reproduce on a spare port in a job.

## 8. Release and evidence
Live files and sha16s: BASELINE.tsv; release pins: RELEASE_UI2_V1.json (generated by tools/release_ui2_v1.py, never typed).
Docs: SCOPE_UI2_V1.md, ARCHITECTURE_UI2_V1.md, RESEARCH_UI2_V1.md, DATA_MAP_V1.tsv, DATA_LAYOUT_V1.md,
UI_DATA_INTERFACE_V1.md (which page part reads which key), TOOL_CHECKLIST.md.
Receipts: team/UI/receipts/q_<job>/ (move proof J20263161). Known limits: legacy tabs read the frozen legacy root; the shell keeps a
198 px menu at phone width.
