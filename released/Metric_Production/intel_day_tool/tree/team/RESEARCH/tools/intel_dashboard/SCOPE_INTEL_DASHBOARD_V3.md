# SCOPE intel_dashboard V3 (QUANT, 2026-10-28). Supersedes SCOPE_INTEL_DASHBOARD_V2.md (kept). NOT REVIEWED.

## Why (the owner, verbatim)
- 27 Oct: "the intelligence board should be updated to today ... This is for traders and investors to be up to date".
- 28 Oct ~.
- 28 Oct: "Let's build everything we have and present it properly on the UI"; "build everything that doesn't need a new feed and we can
  build right now. And include it after the daily build in LAYERS as the intel dashboard part"; "The dashboard should never be blind
  to anything"; "everything related to what the dashboard builds ... needs to be treated as a tool ... The interface with the UI as well".

- 28 Oct ~.

## What it is
A DAILY REPORT on the closed UTC day D, read the next morning. It is not a live screen and gives no instruction on what to do now: past
tense, every value dated (D, or "at D 24:00 UTC"), no live prices mixed in. "Into the next day" holds only what was known at D's close
(levels, forced-order ladder, calendar).

## The question it answers
For the last complete UTC day: what did the market and each coin do, who drove it, why, how unusual was it, and what can hit next.

## In scope (V3)
| Area | What |
|---|---|
| Market page | verdict line; majors; breadth; who drives the move (OI/price); move, leverage, forced, volatility tiles with 14-day lines; the day path with hourly liquidations; who was aggressive (CVD); forced orders ahead (estimated ladder); futures vs spot; sessions; sectors; coins x 24 h heatmap; Binance whales vs retail; Hyperliquid positioning; news (crypto market, Bitcoin, macro); calendar 7 days; short lists; all-coins table |
| Coin page (every tracked coin) | the same skeleton for one coin + range, key levels (open/high/low, VWAP, yesterday's range), is this move big (7 d, 30 d, x usual), funding (Binance vs Hyperliquid, rank, paid), book depth and imbalance, worst liquidation minute, unusual readings, its news and exchange notices |
| Data | read only: lab_days (ONE FORMAT, purpose live), news_class live store, calendar state; nothing recomputed that exists; only the named arithmetic of ARCHITECTURE_INTEL_DAY_V4 |
| Daily | one INTEL file per day on the Mac mini, made by LAYERS' daily chain after BUILT_<D>.ok (from 28 Oct 10:12Z) |
| Interface | INTEL_UI_DATA_INTERFACE_V1.md (data side, this home) + team/UI2/UI_DATA_INTERFACE_V1.md (UI side) |

## Out of scope (now)
New feeds: options, ETF and stablecoin flows, other exchanges, spot buying. Strategy grades
(group_and_grade only, NOT_GRADED). Our alarms per coin (no live fire reader yet). Today so far (intraday). Mar to May 2026 (LOCKED).

## Open
Hyperliquid parts after 24 Oct (LAYERS, per the owner's never-blind ruling), Binance top-trader long/short into the daily parts (LAYERS),
A6 ladder checked against real liquidations, sector list review, external review (reviews paused).
