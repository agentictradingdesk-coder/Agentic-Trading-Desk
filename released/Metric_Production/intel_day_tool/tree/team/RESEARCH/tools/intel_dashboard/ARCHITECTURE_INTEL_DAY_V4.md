# ARCHITECTURE intel_day V4 (QUANT, 2026-10-28): the daily data behind the intelligence dashboard. Supersedes ARCHITECTURE_INTEL_DAY_V3.md
(kept; V3 described only the first V4 pages). Code: intel_day_v3.py (the code name stays v3; this document is the 4th design). NOT REVIEWED.

## 1. Shape
intel_day_v2.py (24 h readings + 14-day bands, unchanged) <- imported by intel_day_v3.py, which adds every later reading. One run makes
one day: ${HOME_DIR}/volat_store/intel_days_v3/day=<D>/INTEL_<D>.json + RECEIPT_INTEL_<D>.json. Every code, window, threshold, word and
list is in settings/intel_day_v3.json. A committed day is never rewritten without --rebuild (the old folder is moved aside, never deleted).
Mar to May 2026 is refused whole. JSON without NaN; a missing value is null with a reason word, never 0.

## 2. Inputs (all read; nothing that exists is recomputed)
| Source | Read as | Used for |
|---|---|---|
| lab_days (lab3 Days, purpose live), day D | V2 readings (last, change, sum, hour sums, bands) | price, 24 h change, volatility, funding, OI, cost, liquidations, taker buy/sell, premium, book, key-level distances, A6 ladder |
| lab_days, day D | hourly closes (hour_readings) | path, premium, book imbalance, depth, A6 ladder per hour, funding and OI per hour |
| lab_days, day D | window sums (5 s / 60 s / 5 min windows, no second counted twice) | Hyperliquid flows and liquidations, Binance whale vs retail |
| lab_days, day D | optional last values | Hyperliquid accounts, top 100, OI (optional: a missing part leaves the day COMPLETE) |
| lab_days, day D | context reads | open, high and low with their minutes, minute VWAP, worst liquidation minute (coin and market) |
| lab_days, D-1 .. D-14 | B3.S01 day sums | activity vs usual |
| lab_days, D-1 .. D-30 | C13 close, change, high, low | 7 d and 30 d change, usual move and range |
| news_class live/day=<D> | rows | news per coin, crypto market, macro; exchange notices apart |
| news_class state/calendar.json | events | the next 7 days after the day's end |

## 3. The named arithmetic (each one unit tested and mutant guarded)
change first -> last; day sum; hour sums; hour closes; market median and sums; window sums at w = window / step (k = w, 2w, ...);
VS_BTC = RET - RET(BTC); OI_USD = OI x price; quadrant from the signs of RET and OI change outside dead bands; funding a year = per hour
x 8760; funding state vs Binance's base; activity = trades / median of 14 days; range position; path = close / first close - 1; net
taker = bought - sold, its hourly running total; ladder shares of OI; Hyperliquid shares (accounts long, whales vs crowd); VWAP =
sum(minute price x $) / sum($); sessions from hourly closes; 7 d / 30 d change; move and range vs their 30-day medians; funding paid
= sum over hours of rate x OI x price; sectors = medians by a settings list; short lists = sorts, top 5; verdicts = sentences from these
values with settings words.

## 4. Output contract
INTEL_UI_DATA_INTERFACE_V1.md (this home): every key, its shape, unit, print rule, panel and acceptance numbers. The UI side (which page
part reads which key): team/UI2/UI_DATA_INTERFACE_V1.md. Superseded contracts kept: INTEL_FOR_UI_V1.md, INTEL_FOR_UI_V2.md.

## 5. Run
Daily (LAYERS, from 28 Oct 10:12Z): daily_chain_tick -> tools/daily_chain_v1/file_intel_v1.py files one job after BUILT_<D>.ok:
cd team/RESEARCH/tools/intel_dashboard && python3 -B intel_day_v3.py run --day D --settings settings/intel_day_v3.json
By hand: only as a runner job (live queues ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/orch1_20260817/runner), tests first.
About 2 to 15 s a day (15 s when 30 days back are read cold).

## 6. Gates
tests/test_intel_day_v3.py (fake day-aware source with the frozen reader interface; expected answers worked by hand), then
tests/mutants_intel_day_v3.py (every planted bug must turn a test red), then real days, then the live page vs the file (browser check).

## 7. Known limits
Liquidations Binance sampled; funding is the live estimate; the quadrant reads only signs; the A6 ladder is a model (not reviewed);
25 book levels only; news coin tags are machine made; the calendar is a snapshot; Hyperliquid needs its daily parts (LAYERS);
the sector list is QUANT's; VWAP from minute prices.

## 8. Changes since this document was written (each in RELEASE_INTEL_DAY_V3.json note_rNN, receipts in team/RESEARCH/QUANT/receipts)
- R21 (J20263443): PATH_OPEN, each coin's day line from the 00:00 open; its end equals the day move (RET); market PATH_OPEN_MEDIAN.
- R22 (J20263474): limits written in plain words (no internal names).
- R23 (J20263626): a coin with an open but no day move gets no day line (None), not a 2-point stub; it stays out of the market median.
- R24 (J20264317, 30 Oct): the A6 ladder and COIN_C1/COIN_C1B are DROPPED (the owner:).
  Rows 14 and 27 above (A6 ladder per hour, ladder shares of OI) and the A6 words in section 7 no longer apply: the settings hold no A6
  reading, no ladder block and no forced-orders limit; v3.dropped_families + dropped_codes(): main refuses (exit 2) settings that read
  a dropped family. The ladder code stays dormant and tested on a test-only copy (tests/ladder_r23_settings.json).
- Known open (30 Oct): the 24 h volatility (C4.S03) is blank on all coins on our own feed days with a recorder gap (28, 29 Oct); the
  verdict then says "volatility normal on every coin" (a defect, fix waits on the owner's go); LAYERS' gap fill + late-row fix remake 28, 29.
