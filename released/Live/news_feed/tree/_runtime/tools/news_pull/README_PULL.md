# THE PULL KIT — everything the tree lacks, four scripts · F2065 · 20260807
RUN THESE ON THE OWNER'S MACHINE (they need network; the judge's device shell has none).
All output is RAW + MANIFEST.sha256 — provenance law: raw is never edited; NEWS2/joins re-parse from raw.
Suggested output root: `volat-agent/volat_archive/pulled_20260807/`.

## RUN ORDER (news first, then market data)
```sh
cd volat-agent/forensics/tools/news_pull
R=../../../volat_archive/pulled_20260807

# 1 · Binance venue notices (the proven persist class)
python3 bn_announcements.py --since 20250601 --out $R/binance_ann

# 2 · GDELT world log — study weeks hourly, live era daily
python3 gdelt_doc.py --ranges 20250808-20250814,20251208-20251214 --hourly --out $R/gdelt
python3 gdelt_doc.py --ranges 20260727-20260806 --out $R/gdelt

# 3 · Macro official schedules (exact scheduled instants)
python3 macro_calendar.py --out $R/macro

# 4 · Market-data gaps (roster.txt = one symbol per line, e.g. BTCUSDT)
python3 bn_datavision.py --cls liquidationSnapshot --symbols-file roster.txt --dates 20250808-20250814,20251208-20251214,20260727-20260806 --out $R/mkt
python3 bn_datavision.py --cls fundingRate --monthly --symbols-file roster.txt --dates 202508,202512,202607,202608 --out $R/mkt
python3 bn_datavision.py --cls aggTrades --symbols-file roster.txt --dates 20250808-20250814,20251208-20251214 --out $R/mkt
python3 bn_datavision.py --cls bookDepth --symbols-file roster.txt --dates 20251208-20251214,20260727-20260806 --out $R/mkt   # wk1 404s are NAMED absence (data starts 2025-09-09)
python3 bn_datavision.py --cls klines --interval 1m --symbols-file roster.txt --dates 20251208-20251214 --out $R/mkt          # the F1719 December bridge input
```

## WHY EACH (the layer it completes)
- liquidationSnapshot → A2/A6/FLOW: the FORCED classification's load-bearing input (F2056).
- fundingRate → A7: the EMPTY store (F871) filled at last.
- aggTrades → FLOW tick grain (true taker flow/VPIN; ~0.2GB per study week).
- bookDepth → A9 capacity + FOOTPRINT cost side (Dec + live only; wk1 absence is named).
- klines Dec → the week-2 gate (F1719).
- announcements/GDELT/macro → A18 WORLD LOG (per-minute joins; PREVENTED-IF / EXPLOITED-IF gradings).
GDELT politeness: ONE instance at a time, never two in parallel (429s otherwise); default sleep is now 5s — the hourly study-week pull is ~5-6h wall-clock (run overnight); the live-era daily pull ~15 min. Re-runs are RESUMABLE (existing files skipped; FAILs retry on rerun). 429s now back off 30s→10min automatically.
