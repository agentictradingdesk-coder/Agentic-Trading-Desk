# RESEARCH_UI2_V1 (short form allowed for a viewer, research-tool-design 0b: "small helpers may keep it to five lines")
1. How professionals do it: a market terminal shows a one-line market read, a few headline readings with their own history, a ranked
   coin table and a drill-down per instrument; an economic calendar shows the week grid, the next high-impact release counted down
   and the local time beside UTC (Bloomberg ECO / TradingEconomics / ForexFactory calendar layout). The owner chose QUANT's V2/V4 look.
2. What we already have (where_v2, 28 Oct): the lab reader lab3.days, QUANT's intel_day files, LIVE5's news state, LIVE4's feed and
   live layer; UI2 itself (ui2_20260817, 23 Oct cleanup). Nothing new is computed: every value has a producer.
3. Reused: lab3.days (Day), the live layer engine's own reader (Live snapshot), the feed reader (fast rows), news_class KINDS.
4. New work: one settings file and loader (paths), the data map and layout rule, the home in the repo, the move proof.
5. Finding -> design: values exist upstream -> the UI is a printer with tests on its printing rules and a smoke on the real stores.
