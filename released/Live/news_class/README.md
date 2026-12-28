# Live/news_class: the news classifier's home (news tool 2) (V1.2, TEST)

Edition: LIVE_NEWS_CLASS_V1_6. V1.6 (9 Dec 2026, Scribe, live layer owner): the crypto calendar also holds coin events dated by the exchange, read from the feed rows of the last 30 days (nc_l3_calendar.coin_events, called by calendar_items in news_class_run_v1.py at the start and each UTC day change): Binance [DELISTING], [new-listing] and [maintenance] announcements whose title carries a date and names coins or a network upgrade (stock and tokenized-share notices left out; "Postponed to" replaces the earlier day; the hour is not in the title, so "day only" at 00:00 UTC), and a Binance perpetual whose deliveryDate moves from the far future to a real time (its delisting, exact time). Also the public, keyless Bybit announcement lists of code/VENUE_EVENTS_V1.tsv, read by code/nc_l3_venues.py once a day: listings, delistings and network upgrades / hard forks / mainnets / token migrations with the time from the title, else the day, else (upgrades) the time written in the notice (at most 25 notices read a day); stock and TradFi notices left out; no guessed day. On 9 Dec: 47 Bybit events, mostly network upgrades with exact times (BSC v1.8.2 8 Dec 02:30 UTC, Celestia, Cosmos, Injective, Polygon...). OKX's public list was tried and left out (EEA list, months old, publish times only). Unlocks are still NOT covered: that needs an outside events source (CoinMarketCal, free key, the owner's account). Test: tests/test_coin_events_v1.py (8 cases from real titles, no network). On the real feed of 10 Nov to 9 Dec: 6 events, 4 of them ahead (GLMR/PORTO margin delisting 14 Dec, HEI and MOVR perpetuals 14 Dec 09:00, GLMR/GNS/HEI/MOVR spot 22 Dec). Before: LIVE_NEWS_CLASS_V1_5.

V1.5 (8 Dec 2026, Scribe, live layer owner): the crypto calendar (expiry rules and the macro rows) is rebuilt at every UTC day change, not only at the start (calendar_items in news_class_run_v1.py). Before, a process up 15 days built its expiries for start-7 d to start+31 d once, so on 8 Dec the 25 Dec quarterly expiry fell outside and the crypto calendar was empty. Test: tests/test_calendar_refresh_v1.py (start-built 0 crypto events in the 8 Dec window, rebuilt 2: CME and Deribit quarterly 25 Dec). Before: LIVE_NEWS_CLASS_V1_4 (the rosters a release table).

LIVE4, 31 Oct 2026 (V1.0 30 Oct). The architecture is ARCHITECTURE.md (made from the team template ARCHITECTURE_TEMPLATE_V1); the
design of record is docs/ARCH_NEWS_CLASS_V2.md (LIVE5). Run and update rules: PROTOCOL_LIVE_V1.md (Live/ in GitHub and volat_release).

## What it does
Follows the news feed's items (news_feed V1.2's reader), turns rows into items (code/adapters_v1.py), classes each by
code/RULES_NEWS_V2.tsv and code/COINS_NEWS_V1.tsv (which coin, which kind, P1 to P0), keeps the macro calendar (MACROCAL V4 through
LAYERS' news reader v3) and the fixed expiry rules, and writes state/now.json (the live tab) and state/calendar.json for the UI, live
rows and one sealed class.csv a day. The same code builds the history (code/history_run_v1.py) and the research values NEWS.COIN.

## How it runs
com.volat.news_class (LaunchAgent, KeepAlive, nice 10, background I/O):
`code/news_class_run_v1.py --feed-root NEWS_ROOT --root CLASS_ROOT --rosters ROSTER_DIR --for-root FOR_ROOT --stop-file CLASS_ROOT/STOP --mode COLD --calendar V4`
from the installed edition (`~/volat_release/Live/news_class/LIVE_NEWS_CLASS_V<x>_<y>/`), never from the dev tree.

## The one command
```
bash news_class.sh check   settings/SETTINGS_<machine>.env
bash news_class.sh units   settings/SETTINGS_<machine>.env                       # tests, guards, mutants, the planted run twice EQUAL
bash news_class.sh equal   settings/SETTINGS_<machine>.env <old edition folder>  # the change gate: old vs this home, every file EQUAL
bash news_class.sh render  settings/SETTINGS_<machine>.env                       # the plist -> OUT (nothing installed)
bash news_class.sh read    settings/SETTINGS_<machine>.env <run folder>
bash news_class.sh release settings/SETTINGS_<machine>.env <NAME>
bash news_class.sh submit  settings/SETTINGS_<machine>.env units <claim>
```
Exit 0 done, 2 refused, 3 a check or suite failed. Outputs only in OUT; one ledger line per run.

## Data and settings (inputs checked first; data never copied)
| key | what | read/write |
|---|---|---|
| NEWS_ROOT | the news feed's root (live rows followed; sealed days 27-30 Oct feed the change gate's scenario) | read |
| CLASS_ROOT | the classifier's root: live/, sealed/, state/, logs/, STOP; inputs/BINANCE_CMS_HISTORY_V1.tsv (tests) | write |
| ROSTER_DIR | the service's weekly coin rosters; V1.4: the release table settings/data/roster (home-relative; DATA_MANIFEST.tsv; a new week is a new release, REGISTER NC21) | read |
| TEST_ROSTER_DIR | V1.4: the history rosters the copied tests and the change gate read (never the service); tests/fixtures/roster, copied once | read by tests |
| FOR_ROOT | the news reader's root (knowledge/MACROCAL_V3, V4) | read |
| PYTHON, OUT, FORBID, QUEUE, MAX_JOB_MIN | the interpreter, this command's outputs, the isolation proof's forbidden roots, the runner queue | - |

## Where things are
- `code/`: the classifier's own code by layer (nc_l0_base, nc_l1_settings, adapters_v1, nc_l2_inputs, nc_l3_classify, nc_l3_values,
  nc_l3_budget, nc_l3_calendar, nc_l3_gold, nc_l4_store, news_class, news_class_live, news_class_run_v1, history_run_v1, gold_draw_v1)
  and its tables (the rules, the coins, the crypto events, the catalog). This home is the code's only source (V1.2).
- `tests/`: TEST1's tests, kit, fixtures, mutants and toy; BUILD1's four script tests; the structure guards; the change gate
  (equality_scenario_v1.py, equality_gate_v1.py, verbatim_v1.py); this home's own tests and the kit's.
- `tree/`: other tools' exact copies (news_feed V1.2's reader, LAYERS' news readers, paths_v1, LAB1's codes, the plists as installed).
  `bin/`: the home kit, render. `docs/`: the design, TEST1's interface, the label guide, the V1.1 READMEs, receipts.
