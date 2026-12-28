# UI_DATA_INTERFACE_V1: what every UI2 page reads, key by key (UI seat, 28 Oct 2026; V6 rows: QUANT interface section 5f, ef0a2e6b1b371446)
The UI side of each data contract. The data side stays with its owner (named per tab); this file says which page part reads which
key, through which UI2 code, and what the page shows when the key is missing. Paths: settings/ui2_settings.json; places:
DATA_MAP_V1.tsv; rule for new data: DATA_LAYOUT_V1.md. The pages compute nothing: formatting and scaling marks for drawing only.

## 0. How a page gets its data
| Tab | Browser asks | Server code | Source (setting) | Owner contract |
|---|---|---|---|---|
| Dashboard, Market and coins (default) | static/intel_v9.html (V9; made from intel_v8.html), then GET /api/dashboard/ (the page itself) | code/u2_faces/dashboard.py intel() | U2_INTEL_DAYS = intel_days_v3 | QUANT: team/RESEARCH/tools/intel_dashboard/INTEL_UI_DATA_INTERFACE_V1.md |
| Dashboard, Run health (?view=health) | GET /api/dashboard/ | dashboard.py recorder(), live_layer(), day_builds(), machine(), intel() | U2_FEED_ROOT, U2_LIVE_CACHE, U2_LAB_DAYS, U2_LAB_DAYS_LIVE, U2_LIVE_STATE | LIVE4 (feed, live layer), LAYERS (days) |
| Dashboard, previous version (?v=3) | GET /api/dashboard/ | dashboard.py intel() | U2_INTEL_DAYS | QUANT (same file; V1 keys) |
| Day | GET /api/day/?day=&coin=&m= | code/u2_faces/dayone.py, code/u2_lab3day.py (lab3.days purpose check) | U2_LAB_DAYS, U2_LAB3_CODE | LAB1 / LAYERS: LAB3_ARCH_V1 section 14 |
| Live | GET /api/live/, /api/livelayer/ | code/u2_livechart.py, u2_faces/livelayer.py, u2_livesnap.py | U2_LIVE_CACHE (UI), U2_LIVE_STATE, U2_LIVE_CODE, U2_LIVE_DIR | LIVE4: team/LIVELAYER |
| News | GET /api/news/ | code/u2_faces/news.py | U2_NEWS_STATE, U2_NEWS_CLASS | LIVE5: ARCH_NEWS_CLASS_V2 section 5 |
| top bar of every page | every /api/ answer | code/u2_read.py chain_badge(), chain_mixture() | U2_FORENSICS_ROOT (legacy) | frozen legacy |

## 1. /api/dashboard/ answer (dashboard.py)
`intel`: {day, status, read_from, sha16, file_utc, receipt{status, intel_sha16, code_sha16s, settings_sha16, coins, reasons},
data = the INTEL_<D>.json content UNCHANGED, history = up to 14 good days oldest first, each {day, status, sha16, market{scalar
values}, coins{C: {reading values, derived{scalars}}}}, skipped = newer days passed over [{day, why}]}; or {word NO-FOLDER / NO-DAY,
why, read_from}. Good day: RECEIPT status COMPLETE or PARTIAL, intel_sha16 = sha16 of the file, version = intel_day_v3
(env U2_INTEL_VERSION), folder name exactly day=<YYYYMMDD>. Run-health keys beside it: recorder, live, days, machine, now_utc, read_ms.

## 2. Dashboard, Market page (intel_v6.html market() + v6Market() + v5Market()) -> keys of data
| Panel | Keys read | Drawn by | Missing shows |
|---|---|---|---|
| Header, headline | day, status, keys of coins, verdict | top bar, market() | "No data" |
| Where are the majors? / How broad? / Who is driving? | market.PRICE_BTC, RET_BTC, PRICE_ETH, RET_ETH, UP, RET, QUADRANT_COUNTS | market() | reason word |
| 4 tiles + 14-day lines | market.RET, UP, RET_BTC, RET_ETH, OI_CHG, FUND_STATE_COUNTS, LIQ_LONG, LIQ_SHORT, VOL, VOL_HIGH_COINS, VOL_LOW_COINS; history market RET, OI_CHG, LIQ_LONG, LIQ_SHORT, VOL | market(), sparkHTML() | reason word; "No history" |
| When did it move? | market.PATH_MEDIAN, LIQ_LONG_H, LIQ_SHORT_H, LIQ_TOP_H | dayChart() | reason word in the chart |
| Who was aggressive? | market.NET_TAKER, CVD_H, NET_TAKER_H | aggressivePanel() | "No data" |
| Where are the forced orders? / Most at risk | market.LADDER {pct, down_usd, up_usd}; MOST_AT_RISK_DOWN / _UP with coins[C].derived.LADDER shares | ladderProfile(), chipsOf() | "No data" |
| Futures vs spot; takers buying / selling | market.PREMIUM, PREMIUM_HIGH, PREMIUM_LOW (coins[C].PREMIUM); TAKERS_BUYING, TAKERS_SELLING (coins[C].derived.NET_TAKER_SHARE) | v5Market() | reason word |
| Which coins moved when? (heatmap) | per coin derived.PATH / LIQ_LONG_H + LIQ_SHORT_H / derived.NET_TAKER_H / PREMIUM_H; rows by RET | marketHeat() | empty cell "No data" on hover |
| Hyperliquid (filled from 24 Oct, 5h) | market.HL_ACCTS_LONG_SHARE, HL_WHALES_VS_CROWD, HL_OI_USD, HL_WHALE_NET, HL_LIQ_LONG/SHORT; lists HL_CROWD_LONG/SHORT (chip: coin derived.HL_ACCTS_LONG_SHARE), HL_WHALES_LONG/SHORT (chip: coin HL_TOP100_LONG, their ranking key, + crowd share), HL_WHALES_BUYING/SELLING (chip: coin HL_WHALE_NET); optional_missing | hlPanelMarket() | "Unavailable for this day" |
| Where did it happen? (5f) | market.SESSIONS {Asia, Europe, US, Late US} | v6Market() sessBars() | "No data" |
| Is this move big? (5f) | market.RET_7D, RET_30D, MOVE_VS_USUAL (B cells); BIGGEST_FOR_THEM with coins[C].derived.MOVE_VS_USUAL; DAYS_BACK_USED | v6Market(), chipsOf() | reason word |
| Who paid funding? (5f) | market.FUNDING_PAID (B cell) | whoPaid() | reason word |
| Worst minute (5f) | market.WORST_LIQ_MINUTE {usd, minute, top} | worstMin() | "No data" |
| Sectors (5f) | market.SECTORS [{sector, coins, n, ret_median, best, worst, up_share}] in file order; coins[C].RET in the opened sector | sectorsPanel() | "No data" |
| Large or small trades on Binance? (5f; 5j V8.2) | market.BN_WHALE_NET (large fills), BN_RETAIL_NET (small fills), BN_FLOW_EDGE ('Last minutes, not split'; the three add up to NET_TAKER) (B cells) | whaleMarket() | reason word |
| Why did it move? / What can hit me next? / Which coins stand out? / All coins / footer | news_market, coins.BTC.news, news_macro, calendar, TOP_UP ... MOST_NEWS, per coin table keys, limits, reasons, not_tracked | market(), newsList(), calList(), renderTable() | "No news stored for this day", "Nothing scheduled" |

## 3. Dashboard, Coin page (#coin=C: coin() + v6Coin() + v5Coin()) -> keys of data.coins[C]
| Panel | Keys | Drawn by | Missing shows |
|---|---|---|---|
| Headline, range | PRICE, RET, verdict, derived.RANGE_POS, DIST_HIGH, DIST_LOW | coin() | reason word |
| 4 tiles + 14-day lines | RET, derived.VS_BTC, market.RET; derived.QUADRANT, OI_CHG, derived.OI_USD, FUND_ANN_BN, FUND_ANN_HL, FUND_STATE; LIQ_LONG, LIQ_SHORT; VOL band, derived.ACTIVITY; history RET, derived.OI_USD, LIQ_LONG, LIQ_SHORT, VOL | coin(), sparkHTML() | reason word; BTC: "BTC is the benchmark" |
| When did it move? | derived.PATH, PRICE_H, LIQ_LONG_H, LIQ_SHORT_H | dayChart() | reason word |
| Who was aggressive? | derived.NET_TAKER, NET_TAKER_SHARE, CVD_H, NET_TAKER_H | aggressivePanel() | "No data" |
| Forced orders + through the day | derived.LADDER {pct, down_usd, up_usd, down_share_oi, up_share_oi}, derived.LADDER_H {pct, down, up} | ladderProfile(), ladderHeat() | "No data" |
| Futures vs spot / funding / book | PREMIUM (+band_word, ", minus" -> "of its negative values"), PREMIUM_H; FUND_RANK, derived.FUND_GAP_ANN; DEPTH_TOP (+band), BOOK_IMB5, BOOK_IMB30, BOOK_IMB30_H | v5Coin() | reason word |
| Key levels (5f) | derived.DAY_OPEN, DAY_HIGH, DAY_LOW, DAY_HIGH_MIN, DAY_LOW_MIN, VWAP, VS_VWAP, PRIOR_DAY (word), SECTOR | v6Coin() | "No data" |
| Is this move big? (5f) | derived.RET_7D, RET_30D, MOVE_VS_USUAL, USUAL_MOVE, RANGE_VS_USUAL, DAY_RANGE; market.DAYS_BACK_USED | v6Coin() | "No data" |
| Where did it happen? (5f) | derived.SESSIONS | sessBars() | "No data" |
| Who paid funding? / Worst minute (5f) | derived.FUNDING_PAID; derived.WORST_LIQ_MINUTE {usd, minute, long, short} | whoPaid(), worstMin() | "No data" |
| Hyperliquid (filled from 24 Oct, 5h) | HL_* cells (HL_LONG_ACCTS / HL_SHORT_ACCTS, HL_OI_USD, net by size, opened/closed, liquidated), derived.HL_ACCTS_LONG_SHARE, HL_TOP100_LONG; optional_missing | hlPanelCoin() | "Unavailable for this day" |
| Large or small trades on Binance? (5f; 5j V8.2) | derived.BN_WHALE_NET, BN_RETAIL_NET, BN_FLOW_EDGE | whaleCoin() | "No data" |
| Why did it move? + Exchange notices | news, notices (hidden when count 0) | newsList(), noticesList() | "No news for C in the file" |
| What can hit me next? / Before I trade it | calendar; COST, derived.COST_FLAG, FUND_Z, derived.UNUSUAL | coin() | reason word; "Our alarms: Unavailable" |

## 3b. V7.2 layout (28 Oct): a DAILY REPORT of the closed UTC day D; where each panel sits (placement only)
Header: "Daily report: <D>, 00:00-24:00 UTC, built <time>" (time = the file's write time, payload intel.file_utc). Past tense everywhere; every
value at the close says "at <D> 24:00 UTC" (ladder middle line, premium, the coin's book grid, cost). No live prices or tickers in the page.
| Section | Market page panels | Coin page panels |
|---|---|---|
| 1 Brief | headline, majors, breadth, who drove, 4 tiles, Unusual on <D> (market.UNUSUAL_TODAY, 5g), Was the move big? | headline, range, Unusual on <D> (derived.UNUSUAL_TODAY, 5g), 4 tiles, Was the move big? |
| 2 Move | When did it move?, Where did it happen?, Worst minute, Sectors | When did C move?, Where did it happen?, Worst minute |
| 3 Positioning | Who paid funding?, Futures vs spot (+ takers buying/selling), Hyperliquid, Whales or retail | Who paid funding?, Hyperliquid, Whales or retail, Futures vs spot, funding and the book (at <D> 24:00 UTC; moved here V7.3, QUANT 12:30:13Z) |
| 4 Flows | Who was aggressive? | Who was aggressive? |
| 5 Why | Why did it move? | Why did C move? (+ exchange notices) |
| 6 Into the next day (as of <D> 24:00 UTC) | Where were the forced orders? (est.) + Most at risk at the close, What was scheduled after the day? | Key levels, Where were the forced orders? (est.), Forced orders through the day (est.), Cost and crowding at the close, What was scheduled after the day? |
| 7 Coins / Peers | Which coins moved when? (collapsed), Which coins stood out?, All coins (collapsed) | Peers: market.SECTORS entry holding C, its coins with RET |
Unusual on <D> (interface 5g, 218f2873): {key, section, text, score}, max 5, highest score first (QUANT's order); the page prints text as is and links the chip
to `section` (ids: brief, move, positioning, flows, why, risk, coins; 'next' -> risk since V7.2 merged Next into Into the next day; an unknown id -> brief);
empty list -> "Nothing unusual vs its usual days"; key missing (older days) -> "No data". Section ids of the page = these names (#g-<id>, scrolled by
script; the address stays the route). Footer lines are the file's own limits (QUANT's words, printed as written).

## 3d. V9 (28 Oct; QUANT brief PROMPT_UI_INTEL_V9_CHARTS.md, interface 5k 213cda69): new panels -> keys
| Section | Panel | Keys | Missing shows |
|---|---|---|---|
| 1 The day | What changed since the day before (market: after the 5 lines; coin: after Totals) | market.CHANGES / coins[C].derived.CHANGES {key, section, score, text, today, yesterday}: max 5, text as is, before -> after = yesterday, today formatted by key (RET, OI_CHG signed %; UP, HL_ACCTS_LONG_SHARE %; LIQ_TOTAL $; NET_TAKER, HL_WHALE_NET signed $; *_COUNTS.* number; FUND_STATE, QUADRANT words); click -> its section | market null + CHANGES_REASON NO_PREVIOUS_DAY: "No previous report to compare."; coin null: "No previous report for this coin."; [] "Nothing changed much since the day before." |
| 1 The day | Worth watching (market) | market.WATCH {coin, score, ret, signals [{key, section, text}], why}: max 5 cards in file order; label "Facts of the day that line up. Not advice."; a signal chip opens #coin=C at its section | "No data"; [] "No coin had two facts lining up on the day." |
| 5 When | When did C move, and when did it break? (coin; V9.1 chart) | derived.CANDLES_H (24 x [o,h,l,c] or null: candles), LIQ_SHORT_H / LIQ_LONG_H (cells: forced orders, shorts up, longs down), OI_H (cell, coins), FUND_H (cell, ratio per hour, shown x 10,000 = bp per hour), derived.NET_TAKER_H (bars), derived.CVD_H (line); hours = D 00:00..23:00 UTC; read-out of the hovered hour, the last hour by default | candles missing: reason word in an empty box; a missing hour: a gap |
| 5 When | the same chart, right of the last candle (V9.2) | derived.LADDER {pct, up_usd, down_usd}: one bar per level at close x (1 +/- pct%), shorts above (blue), longs below (orange), $ as written, length vs the largest level; header 'Forced orders if price moves (estimated)' | no LADDER: no bars |
| 1 The day | Worth watching chips (V9.2) | market.WATCH[].signals[].why (R20): shown under the chip text and as its title | missing: the chip text only |
| 8 Into the next day | Forced orders through the day: heatmap scale (V9.2) | derived.LADDER_H (coin) / market LADDER_H: legend $0 .. grid max per side | as before |
| 5 When | When did it move, and when did it break? (market; V9.3 chart) | coins[C].derived.PATH_OPEN (25, 00:00..24:00 from the day open, every coin, thin grey; R21, interface 5l), market.PATH_OPEN_MEDIAN (bold), market.TOP_UP / TOP_DOWN first 3 (green / red, named at the right with their last point = RET), market LIQ_SHORT_H / LIQ_LONG_H (cells), NET_TAKER_H, CVD_H, LIQ_TOP_H (read-out); values x 100 = % | a coin without PATH: no line |
| 4 Forced out | Worst minute (market) | market.WORST_LIQ_MINUTE.top_usd [{coin, usd, long, short}]: $ and side per coin (falls back to .top names) | reason word |

## 3c. V8 daily report (28 Oct; QUANT brief PROMPT_UI_INTEL_V8_REPORT.md 2b5a312f, interface 5i): new panels -> keys (placement and drawing only)
| Section | Panel | Keys | Missing shows |
|---|---|---|---|
| 1 The day | The day in 5 lines (market) | market.HEADLINES, printed as written, in order | "No data" |
| 1 The day | Totals (market / coin) | LIQ_LONG, LIQ_SHORT, LIQ_VS_USUAL, OI_CHG, NET_TAKER, FUNDING_PAID, HL_WHALE_NET (market B cells / coin cells and derived) | reason word |
| 1 The day | Where did the money go? (market treemap) | coins[C].derived.OI_USD (tile size), coins[C].RET (colour, strongest at +/-5%, grey within +/-0.25%), market.SECTORS (groups; coins in none -> Other); name on the tile when it fits, else in the list under the map (V8.1) | "No data" |
| 1 The day | How broad was the move, coin by coin? (market) | market.RETURN_BUCKETS {label, lo, hi, n, coins}; bar height n, orange when hi <= 0, blue from 0; click -> its coins | "No data" |
| 3 Who drove it | Hyperliquid by account size | HL_RETAIL_NET, HL_SMALL_NET, HL_LARGE_NET, HL_WHALE_NET (market / coin); signed bars + net buyers/sellers | hidden when Hyperliquid is missing for the day |
| 4 Forced out | Who was forced out? | LIQ_LONG, LIQ_SHORT, LIQ_VS_USUAL; market.MOST_LIQUIDATED (chips) | reason word |
| 6 Last 14 days | coins x 14 days, 3 tabs; under it in words: the 3 highest and 3 lowest coins on the report day (+N more when tied), a coin's 3 highest and lowest days (V8.3) | history rows (payload intel.history): derived.FUND_ANN_BN, OI_CHG, RET; colour strongest at the grid's own 95th percentile of size (printed) | grey cell "No data" |
| 7 Unusual | Unusual on <D> | market.UNUSUAL_TODAY / derived.UNUSUAL_TODAY (5g) | "No data" |
Section ids: day, why, drove, forced, when, days14, unusual, risk, coins; a 5g chip's section maps move->when, positioning/flows->drove, next->risk, brief->day.
Colours (V9.4, QUANT V9 brief section 3): price and flow up green / down red; longs orange, shorts blue (forced orders, ladder, crowd bars, sparks); Binance and Hyperliquid are named in titles.
V9.4 panels: Large or small trades on Binance? + waterfall: BN_WHALE_NET, BN_RETAIL_NET, BN_FLOW_EDGE in that order, each step from where the one before ended, mark at NET_TAKER (market cell / coin derived); Where did it happen? (coin) + market.SESSIONS as the outlined bar behind each session.
Not yet: numbered news markers on the path (brief #5) and 'news tied to the move first' (blind test 5) wait for a key that ties a story to a move.

## 4. Words (the page never prints a raw code)
Reason words, quadrant and funding-state words, glyphs and colours: QUANT's interface sections 8 and 9, in intel_v4.html's tables
(REASON, QUAD, FSTATE). Day tab, Live and News words: their own sections of README.md.

## 5. Changing a contract
A new key the page should show: the owner adds it to its file and contract; UI adds the panel in the newest tools/intel_v<N>_panels_v1.js and remakes with its make tool (or the
tab's face), a row here and a check in verify/, then lands through a manifest and one restart. A key the page needs but the file lacks:
ask the owner on the board; the page never derives it.
