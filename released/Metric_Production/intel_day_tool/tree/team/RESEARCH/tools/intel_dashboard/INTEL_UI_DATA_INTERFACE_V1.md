# INTEL UI <-> DATA INTERFACE V1: where the page finds every number of the market and coin dashboards (QUANT, 2026-10-28)
Replaces INTEL_FOR_UI_V1.md and INTEL_FOR_UI_V2.md (kept in docs/ui_contracts_old/). Producer: intel_day_v3.py (this folder), settings/intel_day_v3.json.
Real example file: ${HOME_DIR}/volat_store/intel_days_v3/day=20261027/INTEL_20261027.json (sha16 2335799927322287).
Look and layout: team/RESEARCH/tools/intel_dashboard/docs/design/mockup_v5/INTEL_MOCKUP_V5.html (+ shot_*.png). NOT REVIEWED.
The UI side (which page part reads which key, as built): team/UI2/UI_DATA_INTERFACE_V1.md (UI, 28 Oct). This file is the data side.

## 0. The one rule
The page computes nothing. Every number, list, word and sentence is in the day file. The server passes the file UNCHANGED, plus a
history of the previous days (section 11). Formatting (percent, $, dates) and scaling a bar or a line to its own min/max are allowed.
Anything the page needs that is not in the file: ask QUANT on hb/QUANT.txt. Never derive it in JS or in the server.

## 1. Where the file is and which day to show
| Item | Value |
|---|---|
| Folder (setting) | ${HOME_DIR}/volat_store/intel_days_v3 (UI2 setting U2_INTEL_DAYS in team/UI2/settings/ui2_settings.json, today ${HOME_DIR}/volat_store/intel_days; DATA_MAP_V1.tsv row U2_INTEL_DAYS) |
| Day folder | name matches ^day=(\d{8})$ exactly. Folders like day=20261027.aside_<stamp> are old copies: IGNORE |
| Files in it | INTEL_<D>.json (the data), RECEIPT_INTEL_<D>.json (its proof) |
| Good day | RECEIPT.status in (COMPLETE, PARTIAL) AND RECEIPT.intel_sha16 == first 16 hex of sha256(INTEL file bytes) AND RECEIPT.version == "intel_day_v3" |
| Day shown | the newest good day. Newer folders that fail: list them as skipped with the reason (as today) |
| History | the 14 newest good days, oldest first, newest last (section 11) |
| Refresh | a new day appears once a day after the daily build (BUILT_<D>.ok, then intel_day_v3). Re-read on file mtime change |
Days today: 20261013 .. 20261027, all COMPLETE. News exists only from 20261023 (the news store starts that day).

## 2. Top level of INTEL_<D>.json
| Key | Type | Use |
|---|---|---|
| day | int YYYYMMDD | header date ("Tue 27 Oct 2026") |
| version | "intel_day_v3" | check only |
| status | COMPLETE / PARTIAL | header chip; PARTIAL = some part missing, cells say which |
| verdict | string | MARKET page headline (show as is) |
| sentence | string | old V1 line; do not show on V4 pages |
| market | object | section 4 |
| coins | object {COIN: object} | section 5; its keys are the coin list for the picker |
| not_tracked | [COIN] | coins with no data that day: do NOT show in picker or table; one small line at the bottom |
| news_market | {count, items} | crypto market news (section 6) |
| news_macro | {count, items} | macro and politics news (section 6) |
| calendar | [event] | what can hit next, 7 days after the day end (section 7) |
| limits | [string] | small print at the bottom of both pages, as is |
| reasons | {REASON: n} | footer health ("No data: 12 readings") |
| grades | "NOT_GRADED" | strategies chip: "Strategies: not graded yet" |
| activity_days_used | [YYYYMMDD] | footer: "activity vs the last N days" (N = length) |

## 3. Three value shapes (know which one you read)
A. READING CELL (in coins[C].<READING> and some market keys):
   {value, unit, minute, reason, (band, band_word, band_reason when banded)}
   value null -> print the reason word (section 9), never 0 or blank. minute = minute of the day the value is from (0..1440).
B. MARKET CELL: {value, how, (reason)}: value null -> reason word. how = small grey text if wanted ("median of coins").
C. PLAIN VALUE: a number, word, list or object directly (market lists and counts, coins[C].derived.*). null -> "No data".

## 4. market (path: market.<KEY>)
| Key | Shape | Unit / content | Example 27 Oct | Print |
|---|---|---|---|---|
| RET | B | ratio, median coin 24 h | 0.00652 | ▲ +0.7% |
| UP | B | share 0..1 of coins up | 0.654 | 65% of coins up |
| VOL | B | pct (already percent), median volatility 24 h | 3.267 | 3.3% |
| OI_CHG | B | ratio, median open interest change | 0.00282 | ▲ +0.3% |
| FUND_BN | B | ratio per hour, median | 7.9e-06 | do not print per hour; use FUND_STATE_COUNTS |
| FUND_Z | B | z, median | -0.03 | coin page only, not market |
| COST | B | bps, median | 2.0 | 2.0 bp (optional) |
| LIQ_LONG / LIQ_SHORT | B | usd, sum of coins | 9937579 / 33799291 | $9.9M longs / $33.8M shorts |
| LIQ_LONG_H / LIQ_SHORT_H | B, value = 24 numbers | usd per UTC hour 00..23, null hour = no data | | hourly bars (shorts up, longs down) |
| LIQ_TOP_H | C, 24 lists | per hour [{coin, usd}] top 3 | hour 0: ETH 279473 | hover text of each hourly bar |
| PATH_MEDIAN | C, 24 numbers | ratio vs the first hourly close, median coin | [0.0, -0.0034, ...] | the market day line (0 line dashed) |
| PRICE_BTC / PRICE_ETH | C | usd at day end | 80868.5 / 2349.49 | $80,869 / $2,349.49 |
| RET_BTC / RET_ETH | C | ratio 24 h | 0.0094 / 0.0112 | ▲ +0.9% / ▲ +1.1% |
| QUADRANT_COUNTS | C {WORD: n} | who drives the move, coins per word | NEW_LONGS 11, SHORT_COVERING 7, NEW_SHORTS 7, LONG_UNWIND 3, NO_CLEAR_DRIVER 24 | one stacked bar + legend |
| FUND_STATE_COUNTS | C {WORD: n} | funding state, coins per word | BASE 24, BELOW_BASE 28 | "24 at base, 28 below base" |
| VOL_HIGH_COINS / VOL_LOW_COINS | C int | coins with volatility in their own top / bottom 10% | 0 / 31 | "high on 0, low on 31" |
| TOP_UP / TOP_DOWN | C [COIN] 5 | best / worst 24 h | PEPE ZEC BCH FET NEAR | chips; value from coins[C].RET |
| VS_BTC_BEST / VS_BTC_WORST | C [COIN] 5 | best / worst move minus BTC's | | chips; value from coins[C].derived.VS_BTC |
| LEVERAGE_BUILDING | C [COIN] 5 | OI rose most with new longs or new shorts | PEPE ZEC AAVE VVV FET | chips; word coins[C].derived.QUADRANT + coins[C].OI_CHG |
| MOST_LIQUIDATED | C [COIN] 5 | most long + short liquidations | ETH BTC ZEC SOL NEAR | chips; coins[C].LIQ_LONG, LIQ_SHORT |
| MOST_NEWS | C [COIN] 5 | most news items | BTC XRP ETH SOL ZEC | chips; coins[C].news.count |
Every chip and table row opens that coin's page.

## 5. coins[C] (path: coins.<COIN>.<KEY>)
### 5a. Reading cells (shape A)
| Key | Unit | What | Print |
|---|---|---|---|
| PRICE | usd | price at day end | < $1: 5 significant digits ($0.0045848); $1 to $10k: cents ($1,309.68); above: whole ($80,869) |
| RET | ratio | 24 h change | ▲ +6.2% / ▼ -1.6% |
| PRICE_H | usd, value = 24 closes | close of each UTC hour (null = no data) | tooltip prices of the day line |
| VOL | pct | volatility 24 h + band | 4.8% + band word |
| FUND_BN | ratio per hour + band | Binance funding now | do not print per hour; print derived.FUND_ANN_BN; band word in "unusual" only via derived.UNUSUAL |
| FUND_HL | ratio per hour | Hyperliquid funding now | print derived.FUND_ANN_HL |
| FUND_Z | z | funding vs its own 30 days | -3.0 z (coin page, "Before I trade it") |
| OI_CHG | ratio | open interest change over the day | ▲ +7.5% |
| OI_LAST | coins | open interest in coins | do not print; use derived.OI_USD |
| COST | bps + band | cost to buy 10,000 USD at day end | 0.04 bp, with derived.COST_FLAG |
| LIQ_LONG / LIQ_SHORT | usd | liquidations over the day (Binance) | $220k longs / $3.1M shorts |
| LIQ_LONG_H / LIQ_SHORT_H | usd, value = 24 | per UTC hour | the coin's hourly bars |
| DIST_HIGH / DIST_LOW | pct | how far the close is under the day high / over the day low | range bar labels: "Day high 1.3% above close", "Day low 7.5% below close" |
| TRADES | trades summed | input of ACTIVITY | do not print |

### 5b. coins[C].derived (shape C, plain values)
| Key | Content | Example ZEC 27 Oct | Print |
|---|---|---|---|
| VS_BTC | ratio, RET minus BTC's RET (null for BTC) | 0.053 | ▲ +5.3% vs BTC |
| OI_USD | usd, open interest at day end | 617224814 | $617.2M ($7.67B above 1e9) |
| QUADRANT | NEW_LONGS / SHORT_COVERING / NEW_SHORTS / LONG_UNWIND / NO_CLEAR_DRIVER | NEW_LONGS | section 8 words + glyph |
| FUND_ANN_BN / FUND_ANN_HL | ratio a year at today's rate | -0.0022 / 0.1095 | -0.2% a year / 11% a year |
| FUND_STATE | BASE / LONGS_PAY_MORE / BELOW_BASE (vs Binance base 11% a year) | BELOW_BASE | words section 8, amber ◆ when not BASE |
| ACTIVITY | trades today / median of the last 14 days | 0.89 | 0.9x usual |
| COST_FLAG | OK / HIGH (above 5 bp) | OK | "Cost level: OK", amber ◆ when HIGH |
| RANGE_POS | 0 = closed at the day low, 1 = at the high | 0.853 | marker on the range bar |
| PATH | 24 ratios vs the first hourly close | [0.0, -0.0016, ...] | the coin's day line |
| UNUSUAL | [{reading, band_word, tail high/low}] | [{FUND_BN, "5 to 10%, minus", low}, {VOL, "5 to 10%", low}] | "What is unusual for it?": reading name (section 8) + "High/Low for it" + band word |

### 5c. coins[C].news and coins[C].verdict
news = {count, items} (section 6), P1 to P3, top 6, count = all of the day; exchange notices are NOT in it.
notices = {count, items}, same shape: the coin's exchange notices (maintenance, deposit or withdrawal pauses, listings; Kraken,
Upbit, Bybit, Binance, OKX, KuCoin, Coinbase). verdict = coin headline (show as is).

## 5d. Hyperliquid (HL), per coin (HL in the daily intel; cards not reviewed: label "Hyperliquid, not reviewed")
Cells (shape A, usd unless said): HL_LIQ_LONG / HL_LIQ_SHORT (HL liquidations over the day), HL_BUY / HL_SELL (taker $),
HL_RETAIL_NET (net taker $ of accounts holding under 10k), HL_SMALL_NET (10k-100k), HL_LARGE_NET (100k-1M), HL_WHALE_NET (over 1M;
+ = net buying), HL_OPEN_LONG / HL_OPEN_SHORT / HL_CLOSE_LONG / HL_CLOSE_SHORT ($ of positions opened / closed), HL_OI_USD (HL open
interest $), HL_LONG_ACCTS / HL_SHORT_ACCTS (accounts holding a long / a short, unit accounts), HL_TOP100_LONG (long share by size of
the 100 largest positions, 0..1).
derived: HL_ACCTS_LONG_SHARE (0..1, "72% of accounts long"), HL_NET_OPENED ($ long opened minus short opened), HL_WHALES_VS_CROWD
(HL_TOP100_LONG minus HL_ACCTS_LONG_SHARE; negative = the crowd is longer than the whales).
Example BTC 23 Oct: 31,414 long vs 12,100 short accounts (72% long), the 100 largest 44% long, whales net +$41M, HL long liquidations $16.5M.
Panel (coin page) "Hyperliquid: who is positioned how?": crowd bar (accounts long %) next to whales bar (top 100 long %), net flow by
size group (retail, small, large, whale) as 4 signed bars, opened vs closed $, HL liquidations long vs short.
Market keys (B cells): HL_LIQ_LONG, HL_LIQ_SHORT, HL_BUY, HL_SELL, HL_RETAIL_NET, HL_SMALL_NET, HL_LARGE_NET, HL_WHALE_NET, HL_OPEN_*,
HL_CLOSE_*, HL_OI_USD (sums); HL_ACCTS_LONG_SHARE, HL_WHALES_VS_CROWD (medians). Lists (C): HL_CROWD_LONG, HL_CROWD_SHORT,
HL_WHALES_LONG, HL_WHALES_SHORT, HL_WHALES_BUYING, HL_WHALES_SELLING. Market panel "Hyperliquid": crowd vs whales + the 6 lists as chips.
Missing HL part: cells UNAVAILABLE_PART_MISSING ("Unavailable"); HL is OPTIONAL, the day stays COMPLETE and names it in
optional_missing. From 24 Oct on HL comes from the HL LIVE edition (tools/hl_live_day, section 5h).

## 5e. More of what we store (QUANT 28 Oct)
Per coin, cells (shape A): BUY_USD, SELL_USD (Binance taker $ of the day), BUY_H, SELL_H (24 hourly sums), PREMIUM (bps, perp mark
over spot index, banded: band_word), FUND_RANK (0..1, the coin's Binance funding rank among coins, 1 = highest), FUND_GAP (Binance
minus Hyperliquid funding per hour), DEPTH_TOP ($ at the best bid + best ask, banded), BOOK_IMB5, BOOK_IMB30 ((bid - ask) / (bid + ask)
$ of the 5 best levels / within 30 bp; + = more bids), LAD_L1..LAD_L5, LAD_U1..LAD_U5 (inputs of LADDER, do not print), LAD_PLACED,
hourly lists PREMIUM_H, BOOK_IMB30_H, DEPTH_TOP_H, LAD_*_H (24 hourly closes).
derived: NET_TAKER ($, bought - sold; + = buyers), NET_TAKER_SHARE (-1..1), NET_TAKER_H (24 hourly $), CVD_H (24, running total of
NET_TAKER_H), LADDER {pct [1,2,3,5], down_usd, up_usd, down_share_oi, up_share_oi} (estimated long $ forced out if price falls 1/2/3/5%,
short $ if it rises; cumulative), LADDER_H {pct, down: 4 x 24, up: 4 x 24} (the same at each hour's close), FUND_GAP_ANN (a year).
Market (B cells): NET_TAKER, PREMIUM (median bp). Plain (C): NET_TAKER_H, CVD_H (24), LADDER {pct, down_usd, up_usd} (sum of coins),
lists TAKERS_BUYING, TAKERS_SELLING (by NET_TAKER_SHARE), MOST_AT_RISK_DOWN, MOST_AT_RISK_UP (by the 5% share of OI), PREMIUM_HIGH,
PREMIUM_LOW. Top level: optional_missing (HL readings not built that day: show the HL panel as "Unavailable for this day").

## 10b. New panels (titles = the trader question)
| Panel | Page | Fields | Format |
|---|---|---|---|
| Who was aggressive? | both | NET_TAKER (+ buyers / - sellers), CVD_H line on the same 24 h axis as the price path, NET_TAKER_H bars | line + bars, blue buyers, orange sellers |
| Where are the forced orders? | coin | derived.LADDER: mirrored horizontal bars, longs at risk below (-1,-2,-3,-5 %), shorts above (+1..+5 %), $ and % of OI | level profile; label "estimated, not reviewed" |
| Forced orders through the day | coin | derived.LADDER_H: heatmap 24 hours x 8 rows (-5..+5 %), colour = $ | heatmap (sequential, one hue per side) |
| Forced orders, market | market | market.LADDER bars + MOST_AT_RISK_DOWN / MOST_AT_RISK_UP chips | profile + chips |
| Futures vs spot | both | PREMIUM bp + band_word, PREMIUM_H line; market PREMIUM + PREMIUM_HIGH / PREMIUM_LOW chips | number + small line |
| Is funding stretched? | coin | FUND_RANK printed as a percent ("funding higher than 49% of coins"), FUND_GAP_ANN ("Binance pays 4.8% a year less than Hyperliquid") | words |
| Is the book thin? | coin | DEPTH_TOP $ + band_word, BOOK_IMB5 / BOOK_IMB30 as a -1..+1 gauge ("more bids" / "more asks"), BOOK_IMB30_H line | gauge + line |
| Market heatmap | market | rows = coins (sort by RET), 24 hourly cells: derived.PATH (move), LIQ_LONG_H + LIQ_SHORT_H (forced), derived.NET_TAKER_H (aggressive), PREMIUM_H; a tab switches the metric | coins x hours heatmap, diverging blue/orange around 0 |
| Hyperliquid: who is positioned how? | both | section 5d | bars + chips |
| Whale vs retail (Binance) | both | not in the file yet (aggTrades back in the daily feed tonight, LAYERS 08:46Z): show "Coming" | - |

## 12b. Acceptance for the new panels (27 Oct file 2486ade3ad393bfc)
Market: "takers sold $85.5M more than they bought"; LADDER down 5% = $5.11B, up 5% = $4.72B; MOST_AT_RISK_DOWN first HBAR,
MOST_AT_RISK_UP first BCH; PREMIUM median -5.8 bp. BTC: takers net sellers $146.0M; ladder -1/-2/-3/-5% = $15.2M / $151.0M / $1.38B /
$2.68B (35% of OI at -5%); premium -7.0 bp "99 to 99.9%, minus" -> "99 to 99.9% of its negative values"; book within 30 bp -0.71 = more
asks. ZEC: takers net buyers $57.3M; shorts at risk +5% = $260.7M (42% of OI). Hyperliquid on 27 Oct: "Unavailable for this day"
(optional_missing 16); 23 Oct BTC: 72% of accounts long.

## 5f. Context of the day (QUANT 28 Oct ~10:50Z; job 20263178, 27 Oct f848507d)
Per coin, derived (plain values; null -> "No data"):
| Key | What | Print (27 Oct BTC) |
|---|---|---|
| DAY_OPEN, DAY_HIGH, DAY_LOW | first price, highest and lowest trade of the day | $80,116 / $81,271 / $79,468 |
| DAY_HIGH_MIN, DAY_LOW_MIN | minute of the day (0..1439) of the high / low | "high at 21:34 UTC" (minute 1294) |
| VWAP, VS_VWAP | dollar-weighted average of the minute prices; close vs it | $80,313; closed +0.7% above VWAP |
| PRIOR_DAY | ABOVE_YESTERDAYS_HIGH / BELOW_YESTERDAYS_LOW / INSIDE_YESTERDAYS_RANGE | "Broke above yesterday's high" |
| SESSIONS | {Asia 00-08, Europe 08-14, US 14-21, Late US 21-24 UTC: return} | 4 small bars: -0.4% / +0.3% / +0.9% / +0.1% |
| RET_7D, RET_30D | change over 7 and 30 days | -2.6% / -4.2% |
| USUAL_MOVE, MOVE_VS_USUAL | median absolute daily change of the last 30 days; today's move over it | usual 0.8%; today 1.1x usual |
| DAY_RANGE, RANGE_VS_USUAL | high/low - 1; over the usual range | 0.9x usual |
| FUNDING_PAID | $ longs paid shorts over the day (estimate; minus = shorts paid) | "Longs paid about $2.1M in funding" |
| WORST_LIQ_MINUTE | {usd, minute, long, short} the worst liquidation minute | "$2.7M of shorts in one minute at 21:32 UTC" |
| SECTOR | the coin's group (QUANT's list, not reviewed) | Majors |
| BN_WHALE_NET, BN_RETAIL_NET | Binance net taker $ in fills of 25k USD or more / under 25k | whales -$30.3M, retail -$112.9M |
Market: SESSIONS (median coin per session), WORST_LIQ_MINUTE {usd, minute, top: 3 coins}, FUNDING_PAID (B cell, sum), BN_WHALE_NET,
BN_RETAIL_NET (B cells), RET_7D, RET_30D, MOVE_VS_USUAL (B cells, medians), BIGGEST_FOR_THEM (5 coins moving most vs their own usual),
SECTORS [{sector, coins, n, ret_median, best, worst, up_share}] best first, DAYS_BACK_USED.
Panels: "Where did it happen?" (sessions bars, market + coin), "Key levels" (coin: open/high/low with times, VWAP, yesterday's range
word), "Is this move big?" (7d, 30d, x usual move and range; market chips BIGGEST_FOR_THEM), "Who paid funding?" (FUNDING_PAID),
"Worst minute" (WORST_LIQ_MINUTE), "Sectors" (market table/bars, click a sector -> its coins), "Whales or retail on Binance?" now
FILLED (replace the Coming chip). 27 Oct market: Privacy best +2.8%, DeFi worst -0.8%; sessions Asia -0.9%, Europe -0.3%, US +1.3%,
Late US +0.7%; worst minute 15:22 UTC $11.4M (ETH, BTC, ZEC); funding paid $4.2M; Binance whales +$44.4M, retail -$123.9M.

## 5g. Unusual today (QUANT 28 Oct ~11:30Z; the owner yes to the 8 sections, main reader = short-term trader)
market.UNUSUAL_TODAY and coins[C].derived.UNUSUAL_TODAY: lists of at most 5 flags {key, section, text, score}, highest score first.
section = the anchor of the 8-section layout (move, positioning, flows, risk, why, next, coins) to link the chip to. Print text as is;
an empty list -> "Nothing unusual vs its usual days". Rules (settings v3.unusual, QUANT's first set, NOT REVIEWED): move or range 2x
usual, liquidations 2x usual (LIQ_VS_USUAL), activity 2x or 0.5x, funding 30% a year or more, volatility / premium / depth / cost in the
outer bands, forced orders above 30% of OI within 5% (est.), broke yesterday's range, P1 news; market: breadth 80%, liquidations 2x,
5+ coins 2x usual, sector split 5 pts, a P1 event within 24 h. New plain values: derived.LIQ_VS_USUAL, market.LIQ_VS_USUAL (B cell).
27 Oct (efc6ccf0): market [FOMC statement 28 Oct 18:00 UTC]; BTC [futures vs spot outer band, 35% of OI within 5% below (est.),
above yesterday's high]; HYPE [45% of OI within 5% above (est.), moved 2.5x usual, above yesterday's high].

## 5h. Hyperliquid live edition + daily-report framing (QUANT 28 Oct ~12:15Z)
HL (5d) from 24 Oct on is built by tools/hl_live_day into ${HOME_DIR}/volat_store/live_hl/days (the team's HL reader + producers
unchanged; equal to lab_days on every array in two gates, 10 Feb and 22 Oct). intel_day_v3 reads X1.HL* there first, lab_days else
(settings v3.live_overlay); RECEIPT_INTEL_<D>.json names each such part as input_index_sha16s["live:X1.HL..."]. Same keys, shapes,
units: nothing changes on the page except that the cards fill. Label stays "Hyperliquid, not reviewed".
Unusual text: a ', minus' band now reads "<name> 99 to 99.9% of its negative values (14 days)" (was "..., minus of its 14 days").
header "Daily report: <D>
00:00-24:00 UTC, built <time>"; past tense; no live prices; at-close values dated "at <D> 24:00 UTC"; order: Why before the next-day
section, renamed "Into the next day (as of <D> close)"; strip "Unusual on <D>".

## 5i. The report additions (QUANT 28 Oct ~12:40Z; + "Copy the best of our competitors")
market.HEADLINES: list of up to 5 strings, the closed day in findings (past tense, numbers inside): move (median coin, share up, BTC),
leverage (OI change, most common driver), forced (total, long share, x usual, worst minute), flows (Binance takers, large vs small fills,
Hyperliquid whales), when and where (best/worst session and sector). Print as is, in order; a line with missing numbers is simply absent.
market.RETURN_BUCKETS: list of 8 {label, lo, hi, n, coins}, lowest first (edges -5, -2, -1, 0, +1, +2, +5 %; lo <= RET < hi; coins best
first). Bars: n; red when hi <= 0, green from 0; coins on hover. Treemap and 14-day heatmaps need no new key (OI_USD, RET, SECTOR; history
rows FUND_ANN_BN, OI_CHG, RET). Brief: docs/design/PROMPT_UI_INTEL_V8_REPORT.md; study: docs/design/COMPETITOR_UI_STUDY_V1.md.
Flag texts now say "on the day" (never "today").

## 5j. Blind-test fixes (QUANT 28 Oct ~14:30Z, J20263279 + J20263283; BLIND_TEST_V1.md)
New: market.BN_FLOW_EDGE {value, how} and coins[C].derived.BN_FLOW_EDGE (plain $): takers net minus (Binance whales + retail). The size split
uses 5-minute windows ending 00:05..23:55 UTC, so the edge minutes are not split. Print it as a third line under whales / retail: "Last
minutes, not split  -$6.0M" so whales + retail + edge = takers net (27 Oct: +44.4 - 123.9 - 6.0 = -85.5). Verdict now says "most common
driver: ... (24 of 52 coins)" and "forced out most on Binance, sampled"; coin verdict "funding at the close ..."; FUNDING_PAID how says
"over the day; + = longs paid shorts": label the coin/market funding-paid line "over the day" (funding at the close can have the other sign).
HEADLINES line 3 adds "Hyperliquid (all) $X, N% longs"; line 4 adds the unsplit minutes when 0.5M or more.

## 5k. What changed, worth watching, candles (QUANT 28 Oct ~17:00Z, J20263349; + "better charts ... closer to our competitors"; brief docs/design/PROMPT_UI_INTEL_V9_CHARTS.md)
market.CHANGES: list (max 5) of {key, section, score, text, today, yesterday}, against the previous INTEL file; null + market.CHANGES_REASON
'NO_PREVIOUS_DAY' when there is none. coins[C].derived.CHANGES: the same per coin (null when the coin was not in the day before).
27 Oct: "Hyperliquid whales turned net buyers: +$134.7M (the day before -$56.4M)", "Binance takers turned net sellers: -$85.5M (the day
before +$260.0M)", "coins with funding below base 28, up from 18".
market.WATCH: list (max 5) of {coin, score, ret, signals: [{key, section, text}], why}: coins where 2 or more facts of the day line up;
why = plain reasons of the two strongest. 27 Oct: ZEC, HYPE, PEPE, TRX, BTC. Label "Facts of the day that line up. Not advice."
coins[C].derived.CANDLES_H: 24 x [open, high, low, close] or null (hourly, from minute prices). BTC 27 Oct hour 0: [80115.9, 80350.3,
80115.9, 80194.5].
market.WORST_LIQ_MINUTE.top_usd: [{coin, usd, long, short}] (27 Oct 15:22: ETH $10.6M shorts, BTC $368k, ZEC $233k).
Market UNUSUAL_TODAY = what happened only (quiet liquidations, broad low volatility, broad funding below base, Hyperliquid whale flow,
breadth, big movers, sector split); no scheduled event. Verdict driver = the 5 lines' driver; BTC price rounds half up ($80,869).

## 5l. The day line from the open (QUANT 28 Oct ~20:10Z, R21, J20263443; LIVE 20:13Z, 13..27 Oct rebuilt)
Why: in V9.3 the market line started at the first hourly close, so its end (median +0.5%, ZEC +6.06%) did not equal the day move printed
beside it (+0.7%, ZEC +6.2%). coins[C].derived.PATH_OPEN: 25 ratios, point 0 = 0.0 at 00:00 UTC, point h+1 = close of hour h / day open - 1;
the last point = the day move (RET). market.PATH_OPEN_MEDIAN: 25 medians of the coins. Use these two for every day line and the
spaghetti chart (x = 00:00 .. 24:00, 25 ticks); PATH / PATH_MEDIAN (24, vs the first close) stay for the coins x hours heatmap.
Acceptance 27 Oct: ZEC PATH_OPEN last = RET 0.06247 (to 1e-9); PATH_OPEN_MEDIAN has 25 points, first 0.0.

## 6. News item (news_market.items, news_macro.items, coins[C].news.items)
{coin, level P1/P2/P3, title (clean text), source, trust A/B, url, known_at_utc (µs UTC), n_sources, stream}
Print: level chip (P1 amber ◆, P2 neutral, P3 muted), title as a link (new tab, rel=noopener), "source · trust B · 21:03 UTC ·
2 sources" (n_sources only when > 1). count -> "Top 6 of 55". count 0 -> "No news stored for this day" (before 23 Oct: the store
did not exist). Market page "Why did it move?": three columns, Crypto market = news_market, Bitcoin = coins.BTC.news, Macro = news_macro
(tabs on phones). Coin page: coins[C].news only.

## 7. Calendar event (calendar[])
{name, time_utc (µs UTC), impact P1/P2, coin (MARKET or a coin), source, trust, status}. Sorted soonest first, max 6.
Print "Wed 28 Oct · 18:00" + name + impact chip (P1 amber ◆) + "source · whole market" (coin MARKET) or the coin.
Coin page: show the same list (events of that coin or MARKET; today all are MARKET). Empty -> "Nothing scheduled in the next 7 days".

## 8. Words and glyphs (never print a raw code)
| Code | Print | Glyph |
|---|---|---|
| NEW_LONGS | New longs (price up, open interest up) | ▲ blue |
| SHORT_COVERING | Short covering (price up, open interest down) | △ blue |
| NEW_SHORTS | New shorts (price down, open interest up) | ▼ orange |
| LONG_UNWIND | Long unwind (price down, open interest down) | ▽ orange |
| NO_CLEAR_DRIVER | No clear driver (price or open interest barely moved) | ○ grey |
| BASE / LONGS_PAY_MORE / BELOW_BASE | At base / Longs pay more / Below base | ◆ amber when not BASE |
| reading names in UNUSUAL | VOL Volatility, FUND_BN Funding (Binance), COST Cost to trade (the only banded readings) | |
Band words: show as is ("95 to 99%", "top 0.1%"). A band word ending ", minus" means the value is negative and is ranked among the
coin's own negative values by size: print "5 to 10% of its negative values". Colours: blue ▲ up, orange ▼ down, amber ◆ unusual,
always with the glyph (colour-blind safe).

## 9. Reason words (value null)
UNAVAILABLE_PART_MISSING "Unavailable" · NO_VALUE "No data" · STALE "Not updated" · NOT_LISTED "Not listed" · NO_BAND / NO_SIZE
"No comparison" · NOT_GRADED "Not graded yet" · a null in derived / plain values "No data".

## 10. Panel -> field map
MARKET page (route #market or no hash)
| Panel (title = the trader question) | Fields |
|---|---|
| Header | day, status, len(coins) as "52 coins" (count of keys, not a computation of data) |
| Headline | verdict |
| Where are the majors? | market.PRICE_BTC, RET_BTC, PRICE_ETH, RET_ETH |
| How broad is the move? | market.UP (bar), market.RET |
| Who is driving the move? | market.QUADRANT_COUNTS (stacked bar, section 8 words) |
| Tiles | Move: market.RET, UP, RET_BTC, RET_ETH · Leverage: market.OI_CHG + FUND_STATE_COUNTS · Forced: market.LIQ_LONG, LIQ_SHORT (same size, no winner) · Calm or stressed: market.VOL + VOL_HIGH_COINS, VOL_LOW_COINS |
| When did it move, when did it break? | market.PATH_MEDIAN line; LIQ_SHORT_H bars up, LIQ_LONG_H bars down; hover LIQ_TOP_H[h] |
| Why did it move? | news_market, coins.BTC.news, news_macro |
| What can hit me next? | calendar |
| Which coins stand out? | TOP_UP, TOP_DOWN, VS_BTC_BEST, VS_BTC_WORST, LEVERAGE_BUILDING, MOST_LIQUIDATED, MOST_NEWS |
| All coins (sortable, filter) | per coin: RET, derived.VS_BTC, derived.QUADRANT, derived.FUND_ANN_BN + FUND_STATE, derived.ACTIVITY, VOL + band_word |
| Footer | limits, reasons, not_tracked, activity_days_used, file name + sha16 |
COIN page (route #coin=<COIN>; picker with search over coins keys; unknown coin -> "Not tracked this day" + back to market)
| Panel | Fields (coins.<C>.) |
|---|---|
| Headline | name, PRICE, RET, verdict |
| Did it close strong or weak? | derived.RANGE_POS marker, DIST_LOW / DIST_HIGH labels |
| Is it the coin or the market? | RET, derived.VS_BTC, market.RET |
| Who is driving it? | derived.QUADRANT, OI_CHG, derived.OI_USD, derived.FUND_ANN_BN, derived.FUND_ANN_HL, derived.FUND_STATE |
| Who was forced out? | LIQ_LONG, LIQ_SHORT |
| Calm or stressed? Anyone trading? | VOL + band_word, derived.ACTIVITY |
| When did it move, when did it break? | derived.PATH line (PRICE_H for tooltips), LIQ_SHORT_H up, LIQ_LONG_H down |
| Why did it move? | news; under it a small "Exchange notices" list from notices (hidden when count 0) |
| What can hit me next? | calendar (top level) |
| Before I trade it | COST + derived.COST_FLAG, FUND_Z, derived.UNUSUAL, chips "Our alarms: Unavailable", "Strategies: not graded yet" |

## 11. History (the 14-day lines) - server side, copy only
UI2's _history_row (team/UI2/code/u2_faces/dashboard.py) keeps only cells with a scalar value. For V4 it must ALSO copy, unchanged:
market plain scalars (PRICE_BTC, RET_BTC, PRICE_ETH, RET_ETH, VOL_HIGH_COINS, VOL_LOW_COINS) and every scalar of coins[C].derived
(VS_BTC, OI_USD, FUND_ANN_BN, FUND_ANN_HL, ACTIVITY, RANGE_POS, QUADRANT, FUND_STATE). Lists (PATH, *_H, news) stay out of history.
Tile lines: market RET, UP, VOL, OI_CHG, LIQ_LONG, LIQ_SHORT; coin RET, VS_BTC, OI_USD, FUND_ANN_BN, ACTIVITY, VOL, LIQ_LONG, LIQ_SHORT.
A day missing from history = a gap in the line, never 0.

## 11b. Changes after V4 landed (QUANT 2026-10-28 08:10Z)
coins[C].notices added (exchange notices moved out of coins[C].news). The market verdict no longer says "high on 0 coins".

## 12. Acceptance: the page vs the file (27 Oct, check by eye or by script)
| Where | Must show |
|---|---|
| Market headline | "Up day, mixed: median coin +0.7%, 65% of coins up; ... next: FOMC statement, October 27-28 2026 meeting, 28 Oct 18:00 UTC." |
| Majors | BTC $80,869 ▲ +0.9%; ETH $2,349.49 ▲ +1.1% |
| Forced out | $9.9M longs, $33.8M shorts |
| Who drives | 11 new longs, 7 short covering, 7 new shorts, 3 long unwind, 24 no clear driver |
| Top up | PEPE first (+6.3%) |
| Calendar first | Wed 28 Oct · 18:00 FOMC statement, P1 |
| Crypto market news | "Top 6 of 55" |
| ZEC page | $1,309.68 ▲ +6.2%, +5.3% vs BTC, New longs, OI +7.5%, $617.2M, funding -0.2% a year (Binance) / 11% (Hyperliquid), Below base ◆, 0.9x usual, range marker near the high (0.85), first news "Zcash co-founder proposes ending grants subsidy..." |
| BTC page | VS_BTC "No data" is NOT shown as a number (BTC has no vs BTC); price $80,869 |
| Nothing | prints NaN, undefined, null, 0 for a missing value, or a raw code (NEW_LONGS, P3 is fine as a chip) |
