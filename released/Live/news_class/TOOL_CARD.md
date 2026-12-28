# TOOL_CARD: news_class (Live) V1.2

Edition: LIVE_NEWS_CLASS_V1_6. V1.6 (9 Dec 2026, Scribe, live layer owner): the crypto calendar also holds coin events dated by the exchange, read from the feed rows of the last 30 days (nc_l3_calendar.coin_events, called by calendar_items in news_class_run_v1.py at the start and each UTC day change): Binance [DELISTING], [new-listing] and [maintenance] announcements whose title carries a date and names coins or a network upgrade (stock and tokenized-share notices left out; "Postponed to" replaces the earlier day; the hour is not in the title, so "day only" at 00:00 UTC), and a Binance perpetual whose deliveryDate moves from the far future to a real time (its delisting, exact time). Also the public, keyless Bybit announcement lists of code/VENUE_EVENTS_V1.tsv, read by code/nc_l3_venues.py once a day: listings, delistings and network upgrades / hard forks / mainnets / token migrations with the time from the title, else the day, else (upgrades) the time written in the notice (at most 25 notices read a day); stock and TradFi notices left out; no guessed day. On 9 Dec: 47 Bybit events, mostly network upgrades with exact times (BSC v1.8.2 8 Dec 02:30 UTC, Celestia, Cosmos, Injective, Polygon...). OKX's public list was tried and left out (EEA list, months old, publish times only). Unlocks are still NOT covered: that needs an outside events source (CoinMarketCal, free key, the owner's account). Test: tests/test_coin_events_v1.py (5 cases from real titles). On the real feed of 10 Nov to 9 Dec: 6 events, 4 of them ahead (GLMR/PORTO margin delisting 14 Dec, HEI and MOVR perpetuals 14 Dec 09:00, GLMR/GNS/HEI/MOVR spot 22 Dec). Before: LIVE_NEWS_CLASS_V1_5.

V1.5 (8 Dec 2026, Scribe, live layer owner): the crypto calendar (expiry rules and the macro rows) is rebuilt at every UTC day change, not only at the start (calendar_items in news_class_run_v1.py). Before, a process up 15 days built its expiries for start-7 d to start+31 d once, so on 8 Dec the 25 Dec quarterly expiry fell outside and the crypto calendar was empty. Test: tests/test_calendar_refresh_v1.py (start-built 0 crypto events in the 8 Dec window, rebuilt 2: CME and Deribit quarterly 25 Dec).

Before: LIVE_NEWS_CLASS_V1_4 (6 Nov 2026, TEST, held until review: the service's rosters are the release table settings/data/roster, never the runner tree's knowledge/roster; code byte-identical to V1.3.1; ARCHITECTURE.md 5.5). Before: LIVE_NEWS_CLASS_V1_3_1 (pages only).

**Answers:** for each news item at the second we first knew it: which of our coins (or MARKET, or OTHER) it is about, its kind (KINDS:
listing, delisting, contract, security, regulation, trade_policy, macro, ...), its level P1 (alert) to P0 and the rule that gave it.
**Does not answer:** fetching news (news_feed); prices or how news moved them; what the UI shows (the UI reads the files below).
**Runs as:** the LaunchAgent com.volat.news_class (always on, every 2 s). History: `code/history_run_v1.py` in a runner job.
**Read its output:** CLASS_ROOT/state/now.json (the live tab: live, more), state/calendar.json (macro, crypto),
sealed/day=<D>/<class name>/class.csv (24 columns: code/nc_l0_base.CLASS_COLUMNS); in Python `news_class.read_class_csv(path)`.
NEWS.COIN values: `news_class.minute_values(rows, D, coins, settings, calendar_items, live)`; their codes in code/CATALOG_V1.tsv.
**Is it healthy:** now.json written every step; older than 3 minutes = news down (the UI says so). now.json carries the feed's health.
**Commands:** `bash news_class.sh check|units|equal|render|read|release|submit <settings> ...` (exit 0 done, 2 refused, 3 failed).
**Limits:** one core, nice 10, background I/O; the history job at most 4 workers, never 23:20-00:15Z; the rules only from the rule files.
**Add or change something:** `REGISTER.tsv` (one row per task: a rule word, a kind, a level rule, a coin, a source family, a value;
the files, the functions, the test, what never to do); every file and field it writes: `DATA_DICTIONARY.tsv`; every subcommand and
entry exact (the service, `code/history_run_v1.py`, `code/gold_draw_v1.py`): `TOOL.json`. The guard `tests/test_register_v1.py` fails
when any of them names a file, a function or a test that is not there (units runs it).
