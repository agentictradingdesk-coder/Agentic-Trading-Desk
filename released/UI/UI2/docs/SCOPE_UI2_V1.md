# SCOPE_UI2_V1: what UI2 is and what it is not (UI seat, 28 Oct 2026; research-tool-design V4.11.0 "Scope")
Owner seat: UI. Reviewer: LAB1 (reviews paused: NOT REVIEWED until they return).

## Purpose and user
UI2 is the owner's window on the program, on the Mac mini at http://127.0.0.1:8762/. It answers, on one screen each:
- **Dashboard / Market and coins** (V9, 28 Oct: what changed since the day before and worth watching on top (QUANT brief PROMPT_UI_INTEL_V9_CHARTS.md, interface 5k); V8, a DAILY REPORT of the closed UTC day, not a live screen; 9 sections The day, Why, Who drove it, Forced out, When, Last 14 days, Unusual, Into the next day, Coins; QUANT brief 2b5a312f): what did the market and any chosen coin do in the last 24 h and the past 14 days:
  where in the day it happened (sessions), key levels (open/high/low, VWAP, yesterday's range), is the move big (7d, 30d, x usual),
  who paid funding, the worst minute, sectors, Binance whales vs retail, who drove it, who was aggressive, where forced orders sit, futures vs spot, funding, the book, Hyperliquid positioning, news,
  exchange notices and what is scheduled next (QUANT's intel day, intel_days_v3; previous page at ?v=3 until the owner retires it)?
- **Dashboard / Run health**: is everything running (recorder, live layer, day builds, the Mac, the intel file)?
- **Day**: what did any built day look like, every metric of every coin, from the lab's binary tables?
- **Live**: the same charts for the open day, as the live layer computes them.
- **News**: what is happening now (P1/P2 stories) and what is scheduled (macro and crypto calendar)?

## In scope
- Reading the stores listed in DATA_MAP_V1.tsv through their owners' readers or contract files, and printing them.
- Placing values on screen (scales, grids, ordering, filters, countdowns): drawing, never a new number.
- Two UI-owned runtime stores: the live snapshot (u2_livesnap) and the /api/ request log.
- Panels whose data is not built for a day say so (Hyperliquid: "Unavailable for this day"; any 5f value null: "No data").
- One settings file for every path; tests, smoke and the move proof; the restart and alive jobs.

## Out of scope
- Computing any market value, band, median, signal or strategy result (the producers, QUANT and the lab do; the page prints).
  Allowed in the page: formatting (%, $, dates, bp) and scaling a bar, line or heat cell to its own min/max for drawing.
- Writing any store another seat owns; running any producer.
- Research reads: no seat uses UI2 /api/ pages for research (LAB1 RULING 22 Oct 08:46:18Z).
- Trading or orders (PAPER F258). Sound alerts beyond the news P1 beep. Remote access (127.0.0.1 only).
- The retired tabs (Models, Cockpit, Gates and others): kept answering at their own address, frozen, not developed.

## Meaning of success
- Every menu tab answers on the real stores with no crash (smoke, bursts from threads).
- The page shows what the file says (QUANT's content check 27 Oct 12:14:00Z is the model): a source's owner can match screen to file.
- A missing or late input is said in words (Unavailable, NOT_RUNNING, DOWN, not built), never drawn as zero.
- Moving the home or a store changes one settings line, and the move proof (tools/compare_homes_v1.py) shows the same answers.
