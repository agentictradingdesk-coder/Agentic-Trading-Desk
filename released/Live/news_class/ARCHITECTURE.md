# ARCHITECTURE: news_class V1.6 (Scribe 9 Dec 2026: coin events dated by the exchange in the crypto calendar; LIVE4, 31 Oct 2026; V1.5 Scribe 8 Dec 2026: calendar rebuilt each UTC day; V1.4 LIVE4_FEEDNEWS 6 Nov 2026; status: DRAFT)

Made from `~/volat_release/Templates/ARCHITECTURE_TEMPLATE_V1.md` (87a291abad6aca53), with LIVE4's readings of its review
(team/LIVE4/notes/REVIEW_ARCH_TEMPLATE_V1_LIVE4.md, afd79acf945a429b). The design of record stays ARCH_NEWS_CLASS_V2 (LIVE5,
d3be7588ce35fae3, in docs/): V1.2 changes the code's structure only, not what the classifier does. Second tool made by the template
(the first: news_feed V1.2).
V1.6 (9 Dec 2026, Scribe, live layer owner): the crypto calendar also holds coin events dated by the exchange, read from the feed rows of the last 30 days (nc_l3_calendar.coin_events, called by calendar_items in news_class_run_v1.py at the start and each UTC day change): Binance [DELISTING], [new-listing] and [maintenance] announcements whose title carries a date and names coins or a network upgrade (stock and tokenized-share notices left out; "Postponed to" replaces the earlier day; the hour is not in the title, so "day only" at 00:00 UTC), and a Binance perpetual whose deliveryDate moves from the far future to a real time (its delisting, exact time). Also the public, keyless Bybit announcement lists of code/VENUE_EVENTS_V1.tsv, read by code/nc_l3_venues.py once a day: listings, delistings and network upgrades / hard forks / mainnets / token migrations with the time from the title, else the day, else (upgrades) the time written in the notice (at most 25 notices read a day); stock and TradFi notices left out; no guessed day. On 9 Dec: 47 Bybit events, mostly network upgrades with exact times (BSC v1.8.2 8 Dec 02:30 UTC, Celestia, Cosmos, Injective, Polygon...). OKX's public list was tried and left out (EEA list, months old, publish times only). Unlocks are still NOT covered: that needs an outside events source (CoinMarketCal, free key, the owner's account). Test: tests/test_coin_events_v1.py (5 cases from real titles). On the real feed of 10 Nov to 9 Dec: 6 events, 4 of them ahead (GLMR/PORTO margin delisting 14 Dec, HEI and MOVR perpetuals 14 Dec 09:00, GLMR/GNS/HEI/MOVR spot 22 Dec). Before: LIVE_NEWS_CLASS_V1_5.

V1.5 (8 Dec 2026, Scribe, live layer owner): the crypto calendar (expiry rules and the macro rows) is rebuilt at every UTC day change, not only at the start (calendar_items in news_class_run_v1.py). Before, a process up 15 days built its expiries for start-7 d to start+31 d once, so on 8 Dec the 25 Dec quarterly expiry fell outside and the crypto calendar was empty. Test: tests/test_calendar_refresh_v1.py (start-built 0 crypto events in the 8 Dec window, rebuilt 2: CME and Deribit quarterly 25 Dec).

V1.4 (6 Nov 2026; 14:11Z copy once): the
service's rosters are a release table (settings/data/roster), not the runner tree's knowledge/roster (live_watch J20270238, J20270258:
the one OUTSIDE read of the service). Code unchanged. Every input by kind: 5.5.

## 1. Identity
| field | value |
|---|---|
| tool | news_class (`volat_release/Live/news_class`) |
| version | V1.2 (CHANGELOG.md); parent V1.1 = RELEASE_LIVE_NEWS_CLASS_V1_1.json d3a99a5c100b6373, installed and running since 31 Oct 06:55Z |
| area | Live |
| owner seat | LIVE4 (design LIVE5, code BUILD1, tests TEST1; LIVE4 runs it since 23 Oct and owns the home since 30 Oct) |
| reviewers | 2 seats, asked by a REVIEW ASK board line before `current` moves (section 13) |
| status | DRAFT (this edition's release json is written by `release`; section 20 ticked with evidence before `current`) |
| asked by | |
| related | news_feed (tool 1) is followed through its reader (a copy in tree/); LAYERS' news reader v3 gives the macro calendar; the UI reads state/now.json and calendar.json; LAB1's research reads the NEWS.COIN values |

## 2. Purpose and scope
### 2.1 The question it answers
For each news item, at the second we first knew it: which of our coins (or the market) is it about, what kind of event is it, and how
loud should it be (P1 alert, P2 mark, P3 or P0 quiet)? One code for live and history (ARCH_NEWS_CLASS_V2 sections 0 and 6).
### 2.2 What it does NOT do
| a reader might expect | done by |
|---|---|
| fetching news | news_feed (tool 1); GDELT comes from the year archive through LAYERS' reader |
| prices, how news moved prices | research after this tool (ARCH_NEWS_CLASS_V2 section 9) |
| sounds, colours, the tabs | the UI (it reads state/now.json and calendar.json) |
| deciding what the rules are | LIVE5 (RULES_NEWS_V2.tsv); the gold set and its labels (FIND, QUANT) |
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| the UI (UI seat) | every few seconds | CLASS_ROOT/state/now.json (the live tab), state/calendar.json |
| LIVE4 | 5-min check (check5_v1.py) | state/now.json age |
| LAB1, LIVE5 (research) | history_run_v1.py, the NEWS.COIN codes | sealed/day=D/<class name>/class.csv, minute_values |
| the owner | through the UI | the alerts and marks |
### 2.4 Done means
V1.2 does exactly what V1.1 does: the change gate (12.4) EQUAL over the same scenario (1,799 files: 1,261 byte-identical, 538 equal but
the code's identity, D2); units PASS from the install with the dev tree and GitHub forbidden (ISOLATION OK); the service runs from the
V1.2 install and its now.json stays under 3 min old.

## 3. Requirements
### 3.1 Functional (each a test of tests/test_news_class_v1.py, written by TEST1 from the design before the code)
| id | the tool must | tests |
|---|---|---|
| F1 | write class.csv with exactly the design's 24 columns; the catalog equals LAB1's NEWS_CODES_V1 (33 codes) | T01, T02 |
| F2 | carry on every row time_rule, family, the rules sha16 and the roster sha16 | T03 |
| F3 | find the coins: symbol fields first, the longer span wins, word-bounded and case-blind names, one row per coin, MARKET or OTHER when none, the day's own roster | T04-T10 |
| F4 | store kinds as numbers with their word table | T11 |
| F5 | level by the rules R1-R11, first matching rule wins | T12-T22 |
| F6 | P1 guards: fresh (60 min), never on a first poll, single-site GDELT at most P2, the political file above P3 only on shock words | T23-T25, T68 |
| F7 | stories: join by title words within 6 h; one more row at the third source with its spread | T26, T27 |
| F8 | time: GDELT known_at = batch + D (D >= 900 s), FEED known_at = first sight, calendar availability = max(schedule, known_since), A4 = publisher + 120 s | T28-T32, T69, T70 |
| F9 | a row in two GDELT files is one item; an empty title is kept as NO_TITLE | T33, T34 |
| F10 | the same rows whatever the order, a prefix cut, a late plant, the day seam, live = history, a restart, the echo | T35-T42 |
| F11 | the same sha16s from two builds | T43 |
| F12 | the NEWS.COIN values: the minute end, families never pooled, windows, market values, schedule codes, labels (30 min, known 60 min later, never live), coverage | T44-T51 |
| F13 | the live tab budget: P2 at most 12 an hour and 2 per coin in 6 h, P1 never dropped | T52 |
| F14 | the calendars: dates in venue texts, the expiry rules, calendar.json, the macro answer key at the right minute | T53-T56 |
| F15 | the answer keys: the 10 Oct 2025 tariff shock MARKET P1 at the right minute; TEST1's Binance titles | T57, T58 |
| F16 | files written whole; memory of 6 h only; a new rules file is a new class name; no seal date in the code; the budget numbers from the rules file | T60-T64 |
| F17 | Binance CMS history items (A4): fields, the lag, the label, one item per url; the fast path of coins_of equals the slow path; the gold draw (D1-D8); the rules review C1-C5 | test_adapter_a4_v1, test_fast_path_v1, test_gold_draw_v1, test_rules_review_c_v1 |
Left out of `units` by TEST1's own marker `stored` (data checks on stored data, not code checks): T56b, T59, T65, T66, T67.
### 3.2 Non-functional (budgets of ARCH_NEWS_CLASS_V2 section 8)
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | live CPU under 1 percent of one core; a new item in now.json within 5 s (follow every 2 s) | the proof job's real run (5 min from the install) |
| N2 | memory | RSS under 200 MB, flat (items and rows older than 48 h pruned at each day change) | the proof job; T61 (memory 6 h) |
| N3 | same output every time | same days, rules, coins and roster give the same sha16s | T43; `units` planted_run_twice_equal |
| N4 | cores | 1 live; the history job at most 4 workers, taskpolicy -b, nice 10, never 23:20-00:15Z | plist keys (R6); history_run_v1 |
| N5 | availability | launchd KeepAlive; now.json age under 3 min for the UI | check5 every 5 min |
### 3.3 Constraints
Mac mini (the recorder and the live layer come first: nice 10, background I/O). Python 3.11 (`/Library/Frameworks/Python.framework/
Versions/3.11`) with numpy (LAYERS' reader); pytest for `units`. Runner jobs under 60 declared minutes (units declares 15).
### 3.4 Owner laws that apply
- "make all the tools run 100% from the release folder except for the python packages": code from the install.
- The template and the refactor ask (31 Oct 07:50 and 08:10 Berlin, section 1).
- One definition and one computation per quantity (20260922): section 6.3, guard S02.
- Test every change with small planted tests (20260922): section 12.
- Never delete; twins before edits; only the owner installs, INSTALL and WAY-BACK in separate messages (PROTOCOL_LIVE_V1).

## 4. Context
```
 news_feed (NEWS_ROOT/live) --follow--> [ news_class ] --> CLASS_ROOT/live, sealed, state/now.json, calendar.json --> UI, LIVE4 check
 LAYERS reader v3 (FOR_ROOT: MACROCAL V4) --^      ^-- rosters (ROSTER_DIR), RULES_NEWS_V2.tsv, COINS_NEWS_V1.tsv (code/)
 year GDELT packs (history only) --> history_run_v1.py --> CLASS_ROOT/sealed/day=D/<class name>/class.csv --> LAB1 (NEWS.COIN), gold draw
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| news_feed | in | live rows (NEWS_ITEM_V1, 12 columns) | news_feed_read.follow (news_feed V1.2, copy in tree/) | LIVE4 |
| LAYERS' news reader v3 | in (code) | the macro calendar (MACROCAL V3, V4); GDELT days for history | prod_reader_news_v3.py (copy in tree/) | LAYERS |
| the rosters | in | the weekly coin lists | knowledge/roster/ROSTER_<monday>.csv | the roster build |
| the rules and coins | in | every rule word, number, site list; the coin phrases | code/RULES_NEWS_V2.tsv (805d1aa7), code/COINS_NEWS_V1.tsv (cdc52371) | LIVE5 |
| the UI | out | the live tab and the calendars | state/now.json, state/calendar.json (ARCH_NEWS_CLASS_V2 section 5) | UI |
| research | out | class.csv per day; NEWS.COIN | the 24 columns; code/CATALOG_V1.tsv = NEWS_CODES_V1 | LAB1, LIVE5 |

## 5. Data
### 5.1 Inputs (no data is copied into the home)
| input | setting / argument | path | format | checked before start |
|---|---|---|---|---|
| the feed's live rows | `--feed-root` (settings NEWS_ROOT) | NEWS_ROOT/live/day=D/seg_*.jsonl | NEWS_ITEM_V1 json lines | the reader adopts a segment only when it loads whole (else moved aside) |
| the feed's health | the same root | NEWS_ROOT/health/now.json | json | missing = {'status': 'MISSING'} in now.json |
| the macro calendar | `--for-root`, `--calendar V4` | FOR_ROOT/knowledge/MACROCAL_V4.csv (through reader v3) | csv | the reader's own checks (bad, dup rows left out) |
| the rosters | `--rosters` (settings ROSTER_DIR; V1.4: the release table settings/data/roster) | ROSTER_<YYYYMMDD>.csv, read once at start (nc_l2_inputs.rosters); the roster in force on a day is nc_l2_inputs.roster_in_force: the newest dated on or before it, a day before the first takes the first | csv | at least one roster |
| the rules and the coins | code/ (load_settings) | RULES_NEWS_V2.tsv, COINS_NEWS_V1.tsv | tsv | batch_delay_s >= 900, else refused |
| its own state (WARM) | `--root` (settings CLASS_ROOT) | state/live_state.json | json | COLD (the service's mode) rebuilds from the feed's last 48 h instead |
### 5.2 Outputs (all under CLASS_ROOT, never inside the home or volat_release)
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| live rows | live/day=D/seg_HHMMSS[_n].jsonl | one JSON object a line, written whole | the 24 class columns | replay checks |
| sealed day | sealed/day=D/<class name>/class.csv + MANIFEST.json | csv, json | 24 columns; day, class_name, rules_sha, coins_sha, rows, class_csv_sha16, code_sha16 | research, the UI for older days |
| the live tab | state/now.json | json | written_utc, rules_sha, shadow, live, more, feed_health, tool_sha, roster_day | the UI, LIVE4 check |
| the calendars | state/calendar.json | json | macro, crypto (last 7 days, next 30) | the UI |
| the restart state | state/live_state.json | json | items | a WARM start |
| logs, STOP | logs/news_class.{out,err}.log, STOP | text | | LIVE4 |
### 5.3 Time
Times are integer microseconds UTC. known_at: GDELT = batch + batch_delay_s (900 s), FEED = the feed's first sight, calendar =
max(scheduled time, known_since) (an alert row 30 min before a P1 release only when the schedule's vintage is known), Binance history =
published + 120 s. Items are classified in (known_at, item_id) order with the last 6 h as memory; a row's day is its known_at's day; a
minute value at t counts rows known by t (T44). No value looks ahead (T36, T37).
### 5.4 Empty values and refusals
| case | written | never |
|---|---|---|
| no coin of ours | one MARKET row (crypto, political, tradfi words) or one OTHER row | a guessed coin |
| an empty GDELT title | NO_TITLE, classified as empty | a dropped item |
| a minute value with nothing to count | (None, reason): NONE_IN_24H, NONE_IN_7D, MARKET_SCOPE, NO_STORY | 0 for "unknown" |
| a rules file with batch_delay_s under 900 | refused at load (ValueError) | a classification |
| no new rows in a step | no segment; now.json and calendar.json still written | an empty segment |

### 5.5 Every input of the service, by kind (V1.4; Live/AGENTS.md section Independence: LIVE, RELEASE, OWN, OUTSIDE)
| input | kind | V1.2 (running) | V1.4 |
|---|---|---|---|
| NEWS_ROOT (the news feed's rows and health; _feed_ssd/news_v1) | LIVE | the same | the same |
| the rosters (--rosters) | RELEASE | OUTSIDE: the runner tree's knowledge/roster (research's ROSTER_RULE_V1 folder) | settings/data/roster/ROSTER_20261102.csv, copied once (DATA_MANIFEST.tsv, sha16 61a18d1c8d12bd1e, 85 coins: the list the service uses today); a missing week keeps last week's list; a new week's list is a new release (REGISTER NC21) |
| the rules and the coin table (code/RULES_NEWS_V2.tsv, COINS_NEWS_V1.tsv), the reader copies in tree/ | RELEASE | the same | the same |
| FOR_ROOT (the macro calendar MACROCAL_V4.csv, read once at start; ${HOME_DIR}/volat_store/news_class_v1/for_root, a plain copy, no links) | OWN (the classifier's store, written once 23 Oct) | the same | the same (a release table is the cleaner home for it: revisit with the calendar's next edition) |
| CLASS_ROOT (state, live, sealed; _feed_ssd/news_class_v1) | OWN | the same | the same |
The tests and the change gate read the history rosters from TEST_ROSTER_DIR = tests/fixtures/roster (the 57 weekly lists since 2025, copied
once, MANIFEST_ROSTER.tsv; R1 ask 2): never the service. The roster in force on a day is ONE function, nc_l2_inputs.roster_in_force (the
service, the history run and now.json's roster_day; V1.1 wrote it three times): the newest dated on or before the day, else the first.
A home-relative settings value with '..' is refused (news_class.sh load_settings).

## 6. Design
### 6.1 Layers (calls go down only: a module imports only modules of its own layer or below, never above; no cycle: guard S01)
| layer | modules (code/) | holds | input | output |
|---|---|---|---|---|
| L0 base | nc_l0_base.py | the design's names (KINDS, CLASS_COLUMNS, ...), times, paths, sha16, the code identity, whole-file writes | none | constants, writes |
| L1 settings | nc_l1_settings.py | the rules and coin files as typed Settings (every rule word, number, site list), the class name | the two tables | Settings |
| L2 readers | adapters_v1.py (GDELT through the reader, the macro calendar, the feed, the Binance history), nc_l2_inputs.py (rosters, calendar rows, class.csv) | every source as NEWS_ITEM_V1 items; the classifier's own files | files, reader arrays | items, rows |
| L3 rules | nc_l3_classify.py (coins, stream, kind, memory, level, classify, run), nc_l3_values.py (NEWS.COIN), nc_l3_budget.py (the live tab), nc_l3_calendar.py (dates, expiry, calendar.json), nc_l3_gold.py (the gold draw) | every rule as a pure function: items in, rows out; no file, no clock | items, rows | rows, values |
| L4 writers | nc_l4_store.py | class.csv, MANIFEST.json, a history day, the gold tables | rows | files |
| L5 process, entries | news_class.py (the public names), news_class_live.py (LiveProcess), news_class_run_v1.py (the service), history_run_v1.py (the history job), gold_draw_v1.py (the draw) | the processes and the command lines | argv, clock | runs |
### 6.2 Components
```
launchd com.volat.news_class --> code/news_class_run_v1.py main (every 2 s)
     +--> news_feed_read.follow (tree/, news_feed V1.2) --> adapters_v1.feed_items
     +--> prod_reader_news_v3 (tree/) --> nc_l2_inputs.calendar_rows --> adapters_v1.macro_items; nc_l3_calendar.expiry_events
     +--> news_class_live.LiveProcess.step --> news_class.classify (= nc_l3_classify) --> nc_l3_budget.budget, nc_l3_calendar.calendar_json
     |                                     --> nc_l0_base.write_whole (segments, now.json, calendar.json)
     +--> at the day change: LiveProcess.seal --> nc_l4_store.write_class_csv, write_manifest; prune(48 h)
history_run_v1.py (workers) --> adapters_v1.gdelt_items (reader v3 packs) --> nc_l4_store.history_day --> nc_l3_classify.run
gold_draw_v1.py --> nc_l2_inputs (class.csv of the days) --> nc_l3_gold.draw_rows --> nc_l4_store.write_table
```
### 6.3 The quantity register (one definition each; guard S02)
| quantity | defined in | unit |
|---|---|---|
| the coins of an item | nc_l3_classify.coins_of (fast path: _fast_rx) | (coin, match, quality) |
| stream, kind | nc_l3_classify.stream_of, kind_of, kind_of_item | enum, KINDS index |
| level and rule | nc_l3_classify._level (items), _story_level (story rows) | P1-P0, R1-R11 |
| a story, n_sources, spread_min | nc_l3_classify.Memory.story, classify | items, count, minutes |
| a row's day; the day's start | nc_l0_base.utc_day, day_start | YYYYMMDD, us |
| known_at of each family | adapters_v1 (gdelt_items, macro_items, feed_items, binance_items) | us UTC |
| the class name | nc_l1_settings.class_name | class_r<rules8>_c<coins8> |
| the code identity | nc_l0_base.code_sha16 (D2) | sha16 |
| NEWS.COIN values, labels | nc_l3_values.minute_values, _labels | per code |
| the live tab | nc_l3_budget.budget | lines |
| expiry events, dates in texts | nc_l3_calendar.expiry_events, date_in_text | us UTC |
### 6.4 Processes, threads and limits
The service: one process (LaunchAgent, KeepAlive, nice 10, LowPriorityIO, ProcessType Background), no threads; every `--interval` (2 s)
it follows the feed, classifies the new items and the calendar items now due, writes now.json and calendar.json; at the UTC day change
it seals the day before and prunes items and rows older than 48 h. Stops on CLASS_ROOT/STOP or `--minutes` (saving live_state.json).
The history job: up to 4 worker processes (spawn), contiguous day chunks, a reader each keeping only the packs of D-1 and D.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit / word | logged where |
|---|---|---|---|
| a rules file with batch_delay_s under 900 | refuses at load | ValueError (launchd restarts it) | logs/news_class.err.log |
| the feed's health missing or unreadable | now.json carries {'status': 'MISSING'} | goes on | now.json |
| a feed segment that does not load whole | the reader moves it aside, never adopts it | goes on | stdout (ASIDE) |
| clean stop | live_state.json saved | rc 0, STOP rows .. items .. | stdout |
| the history job inside 23:20-00:15Z | the day is not made | STOPPED_QUIET_WINDOW in the receipt | receipt |
### 6.6 Speed and memory design
The live process keeps the items and rows of the last 48 h (pruned daily), the 6 h memory deque, and one compiled pattern per roster
(the fast path: a title that no coin rule could match gives no coins at once, the same answer as the full path, test_fast_path_v1).
### 6.7 Same output every time
Items in (known_at, item_id) order; JSON with sorted keys; rows sorted by (known_at, item_id, row); no clock in the rules, no randomness
(the gold draw uses sha256 of a fixed seed). T43 and `units` planted_run_twice_equal (the change gate's scenario twice: every byte equal).
### 6.8 Extension
A new rule word, site or number = a new RULES_NEWS_V3.tsv (a new class name, written beside the old: T62); a new source family = one
adapter function in adapters_v1.py; a new research value = nc_l3_values and a row in LAB1's NEWS_CODES and CATALOG_V1.tsv.

## 7. Interfaces
### 7.1 The one command (`news_class.sh <cmd> <settings> ...`)
| subcommand | does | writes | exit codes |
|---|---|---|---|
| check | settings, python (numpy, pytest), data folders, copies (sha16), path scan | nothing | 0 / 3 |
| units | the home's tests, the kit's, TEST1's 67, the 7 structure guards, the 37 mutants on the real code, the 4 script tests, the reader's test, the planted run twice EQUAL; isolation | OUT/news_class_units_<stamp>/ | 0 / 3 |
| equal <old edition> | the change gate (12.4): the scenario through the old edition's code and this home's; the verbatim proof against V1.0-V1.1 | OUT/news_class_equal_<stamp>/ | 0 / 3 |
| render | this machine's plist pointing at this home | OUT/news_class_render_<stamp>/ | 0 / 3 |
| read <run folder> | the RESULT.txt of a run | nothing | 0 |
| release <NAME> | units, then RELEASE_<NAME>.json on UNITS PASS + ISOLATION OK | the release json | 0 / 3 |
| submit units <claim> | the units as a runner job | a job file in QUEUE/IN | 0 / 2 |
The service: `code/news_class_run_v1.py --feed-root N --root C --rosters R --for-root F --stop-file C/STOP --mode COLD --calendar V4`.
### 7.2 Files and APIs other tools read
state/now.json and state/calendar.json (ARCH_NEWS_CLASS_V2 section 5), class.csv (24 columns, CLASS_COLUMNS), NEWS.COIN (CATALOG_V1.tsv
= NEWS_CODES_V1). The Python API is news_class.py's public names (TEST1's INTERFACE_NEWS_CLASS_V1, docs/). A breaking change is a new
edition with a board line to the UI and LAB1.
### 7.3 TOOL.json
TOOL.json lists the commands, arguments, outputs and exit codes of 7.1 (H23).

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where |
|---|---|---|
| Python | 3.11 (the service: /Library/Frameworks/Python.framework/Versions/3.11) | settings PYTHON; the plist |
| packages | numpy (LAYERS' reader), standard library otherwise; pytest (units) | |
| type check | pyright 1.1.414, Python 3.11, code/ only: 0 errors (pyrightconfig.json) | V1.1's six files: 51 errors (32 of them the untyped Settings) |
### 8.2 Code rules
No machine path in code (path scan); every Python run with -B; one import style: the entry's folder is on the path, modules import each
other by name; sys.path is changed only by the two entries that load other tools' readers from tree/ (guard S04); module names carry
the tool's prefix nc_ (D5); functions small, docstrings say inputs, outputs and refusals.
### 8.3 Shared code and copies (exact, never edited, except the listed patches: H3)
| copy in the home | source | role | sha16 |
|---|---|---|---|
| tree/team/LIVE4/homes/news_feed/code/news_feed_read.py, l0_base.py | news_feed V1.2's home (team/LIVE4/homes/news_feed/code) | the feed's one reader | VENDOR.tsv |
| tree/team/LAYERS/tools/news_reader_v3/ (reader, README, test) | team/LAYERS/tools/news_reader_v3 | the macro calendar and GDELT days (1 path patch: PATCHES_V1.json) | VENDOR.tsv |
| tree/team/LAYERS/tools/news_reader_v2/prod_reader_news_v2.py, tree/testbed/.../prod_reader_news_v1.py, paths_v1.py | LAYERS, DB2 | the reader v3's test compares against them; paths_v1 the reader imports (patched) | VENDOR.tsv |
| tree/team/LAB3/LAB1/NEWS_CODES_V1.tsv | team/LAB3/LAB1 | LAB1's codes, read by TEST1's kit (T01) | VENDOR.tsv |
| tree/team/RESEARCH/tools/news_class/launchd/ (2 plists) | the dev tree; receipt q_20264055 | the plist as installed (render keeps every key) | VENDOR.tsv |
| bin/home_v1.py, bin/path_scan_v1.py, bin/isolation/sitecustomize.py, tests/test_home_kit_v1.py | team/RESEARCH/tools/home_kit | the home kit V1.0 | VENDOR.tsv |

## 9. Where everything is placed
### 9.1 The home (dev tree: team/LIVE4/homes/news_class)
```
news_class/
  news_class.sh                        the one command
  README.md SCOPE.md ARCHITECTURE.md REQUIREMENTS.md CHANGELOG.md TOOL_CHECKLIST.md TOOL_CARD.md TOOL.json
  RELEASE_LIVE_NEWS_CLASS_V1_2.json    (written by release; older ones in .twins/)
  VENDOR_PLAN.tsv VENDOR.tsv PATCHES_V1.json PATH_ALLOW.tsv pyrightconfig.json pytest.ini
  settings/  SETTINGS_EXAMPLE.env, SETTINGS_MAC_MINI.env
  code/      nc_l0_base nc_l1_settings adapters_v1 nc_l2_inputs nc_l3_classify nc_l3_values nc_l3_budget nc_l3_calendar nc_l3_gold
             nc_l4_store news_class news_class_live news_class_run_v1 history_run_v1 gold_draw_v1 (.py); RULES_NEWS_V2.tsv,
             COINS_NEWS_V1.tsv, CRYPTO_EVENTS_V1.tsv, CATALOG_V1.tsv (the data dictionary of NEWS.COIN)
  bin/       the home kit, render_v1.py
  tests/     test_news_class_v1.py + kit_news_v1.py + fixtures/ (TEST1), run_teeth_real_v1.py (TEST1's 37 mutants), run_teeth_v1.py + toy/
             (TEST1's toy, left out: 23 Oct), the 4 script tests (BUILD1), test_structure_v1.py, equality_scenario_v1.py,
             equality_gate_v1.py, verbatim_v1.py, test_news_class_home_v1.py, test_home_kit_v1.py
  tree/      other tools' exact copies (8.3)
  docs/      ARCH_NEWS_CLASS_V2.md (the design), INTERFACE_NEWS_CLASS_V1.md, LABEL_GUIDE_V1.md, the V1.1 tool and tests READMEs, receipts/
  .twins/    the older release jsons
```
### 9.2 Outside the home
| what | where |
|---|---|
| the classifier's files | CLASS_ROOT = ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/news_class_v1 (settings) |
| run folders, ledger | OUT (settings), one folder per run named to the second |
| runner jobs | team/LIVE4/jobs/<claim>_judge_LIVE4_<name>.job.sh, filed to Q_V10 or Q_V11 |
| installs | ~/volat_release/Live/news_class/LIVE_NEWS_CLASS_V<x>_<y>/ (read only by use), `current` |

## 10. Settings (settings/SETTINGS_<machine>.env, read as text; unknown keys refused)
| key | meaning | required |
|---|---|---|
| PYTHON | the interpreter (3.11, numpy) | yes |
| NEWS_ROOT | the news feed's root (followed; its sealed days 27-30 Oct feed the change gate's scenario) | yes (check, units, equal, render) |
| CLASS_ROOT | the classifier's root (live, sealed, state, logs, STOP; inputs/BINANCE_CMS_HISTORY_V1.tsv for A6 and the scenario) | yes |
| ROSTER_DIR | the service's weekly rosters; V1.4: the release table settings/data/roster, home-relative (news_class.sh HOME_REL_KEYS makes it <release>/settings/data/roster) | yes |
| TEST_ROSTER_DIR | V1.4: the history rosters the copied tests and the change gate read (never the service); home-relative, tests/fixtures/roster | yes (units, equal) |
| FOR_ROOT | the news reader's root (knowledge/MACROCAL_V3, V4) | yes |
| OUT | run folders and the ledger, outside the home | yes |
| FORBID | roots no test may read (the dev tree); empty = isolation not proven | yes for release |
| QUEUE, MAX_JOB_MIN | the runner queue for submit, its minute cap | for submit |

## 11. Running it on the Mac
### 11.1 Runner job (submit units)
`# QUEUE Q_V10 (declared minutes: 15)`, `# WRITES_MB: 300`, `# MEM_MB: 2000`; the job checks news_class.sh's sha16 first; no git,
sudo, rm, sleep, dd, timeout or alarm in its text.
### 11.2 Live services (review R2: one row per service)
| label | domain | plist in the release | keep alive | stop | way back | switch window |
|---|---|---|---|---|---|---|
| com.volat.news_class | gui/501 (LaunchAgent) | volat_release/Live/news_class/launchd/LIVE_NEWS_CLASS_V1_2.plist (rendered; every key of the installed plist kept) | KeepAlive, RunAtLoad, ThrottleInterval | CLASS_ROOT/STOP or bootout | installed_before_<stamp>.plist (the plist installed now) | none needed (PROTOCOL_LIVE_V1 section 6 binds the recorder and the live layer); a COLD start rebuilds from the feed's last 48 h |
Started only by the owner's INSTALL lines; the WAY-BACK lines in a separate message.

## 12. Tests (small, planted, seconds; run by `units`)
### 12.1 Unit tests per layer
| layer | tests | planted data |
|---|---|---|
| L0, L1 | T02, T03, T11, T62, T64, test_rules_review_c_v1 | the columns, the rules file, a D of 600 s |
| L2 | T28-T34, T69, T70, test_adapter_a4_v1 | GDELT rows (a fake reader), calendar rows, a CMS history |
| L3 | T04-T27, T35-T38, T42, T44-T59, T61, T68, test_fast_path_v1, test_gold_draw_v1 | titles, rosters, stories, calendars |
| L4 | T40, T43, T60 | a failed write, two builds |
| L5 | T39, T41 (a restart WARM and COLD), equality_scenario's service loop | the live process |
### 12.2 Proof of meaning
TEST1's tests were written from the design before any code (docs/TESTS_README_V1_1.md) with hand-made expected answers and stored
real rows (the 10 Oct 2025 tariff day, TEST1's Binance key, the macro key); V1.1, installed and running, is the change gate's reference.
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| paths | no machine path outside settings | bin/path_scan_v1.py (62 files) + isolation at run time |
| direction | imports go down the layers only, no cycle | S01 (AST imports vs the layer table); Serena references (MAP, receipt) |
| nothing unused | every function, class and method is referenced | S03 + Serena references; V1.1's unused `_CODES` gone |
| one definition | each name defined once (each entry's main and each module's MUTANT switches named) | S02 |
| one import style | sys.path changed only by the entries loading other tools' readers | S04 |
| no rule in the code | no rule word of RULES_NEWS_V2 in any module; no seal date | S07 (T39 over all of code/), S05 (T63 over all of code/) |
| type check | zero errors | pyright 1.1.414, Python 3.11, code/ |
| same output | a re-run is byte-identical | T43; planted_run_twice_equal |
| isolation | nothing read from the dev tree or GitHub | ISOLATION OK in every run |
| home unchanged | the release is what runs | bin/home_v1.py check |
| mutants | the tests catch planted faults | TEST1's 37 on the real code: 36 KILLED, 1 named EQUIVALENT, each killed by the same tests as on V1.1 |
| verbatim | the code moved, it was not rewritten | verbatim_v1.py: 81 definitions identical to V1.1's, 22 new or changed listed with their reasons |
### 12.4 Change and refactor gate
`news_class.sh equal <settings> <old edition>` runs equality_scenario_v1.py once with the old edition's code and once with this home's,
then equality_gate_v1.py compares every file. The scenario: the feed's real sealed days 27-30 Oct (FEED items), the Binance CMS history
(1,281 items), TEST1's stored GDELT rows (1,259 of 10 Oct 2025 and 57 Binance titles) through the adapter, MACROCAL V3 and V4 through
the reader, the expiry rules over 16 months; 531 history days; the live process over 2.3 days in 10 min steps (COLD, 3 seals, a stop and
a WARM restart); minute values, the budget and the calendar at 8 instants, 7,000 texts through date_in_text, the catalog, the read-back,
the gold draw; the service loop (`main`) on a planted clock against a planted feed writing a segment every 10 min across a midnight.
Workspace result (31 Oct): 1,799 files, 1,261 byte-identical, 538 equal but the code identity (D2), 0 different.
### 12.5 Performance
Measured by the proof job's real run from the install (5 min, the real feed, a test root): CPU, RSS (pending, job number).

## 13. Release and install
| step | command | where | proof |
|---|---|---|---|
| 1 change | edit the dev home (twin first), quick tests | team/LIVE4/homes/news_class | units in the workspace |
| 2 edition | VERSION in news_class.sh, CHANGELOG entry, `news_class.sh release <settings> LIVE_NEWS_CLASS_V1_2` (units first) | home top | RELEASE json sha16 |
| 3 install | LIVE4's ship job: copy the release files into the edition's folder | ~/volat_release/Live/news_class/LIVE_NEWS_CLASS_V1_2/ | sha16 of every file |
| 4 test from the install | check, units, equal vs LIVE_NEWS_CLASS_V1_1, a 5-minute real run into a test root; dev tree and GitHub forbidden | runner job | ISOLATION OK, EQUAL PASS |
| 4b live service (review R5) | render the plist from the installed one; INSTALL and WAY-BACK lines to the owner in separate messages; after the switch: pid, the code path, now.json age | gui/501 | svc_look receipts |
| 5 current | `current` -> LIVE_NEWS_CLASS_V1_2 (current.prev_<stamp> kept) after the install is confirmed | volat_release/Live/news_class | |
| 6 records, GitHub | RUN_PROOF.md; the release copied to Trading/Live/news_class (the older folder archived) | GitHub | same RELEASE sha16 in home, install, GitHub |
| 7 commit | the owner commits | GitHub | commit id |
Reviews: 2, asked by a REVIEW ASK board line, answered before step 5. Rollback: the WAY-BACK lines (V1.1 stays installed).

## 14. Operations
### 14.1 Watching it
LIVE4's 5-min check: state/now.json age (RED over 3 min: the UI shows "news down"); svc_look: pid, runs, the code path.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| the process stops | now.json older than 3 min | launchd restarts it (KeepAlive); COLD rebuilds from the feed's last 48 h | read logs/news_class.err.log |
| the feed stops | feed_health in now.json; the feed's own check | no new items; calendar items still due | see news_feed |
| a new rules file | a new class name | written beside the old | a new edition |
| the disk full | write errors in the log | steps fail | DSK frees space |
### 14.3 Runbook
- stop: `touch CLASS_ROOT/STOP` (remove it before a start); restart: the INSTALL lines' bootout/bootstrap.
- logs: `CLASS_ROOT/logs/news_class.out.log`, `.err.log`.
- units from an install: `bash news_class.sh units <settings>` in a runner job (`submit units <claim>`).

## 15. Safety
Never delete (twins, aside/); the release and GitHub folders are written only by the release steps; no key or secret in the home; the
recorder and the live layer come first (nice 10, background I/O); the UI marks a file older than 3 min "news down", never a stale alert.

## 16. Documents of the tool
| file | holds |
|---|---|
| README.md | what it is, how to run it, inputs, outputs |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| REQUIREMENTS.md | section 3, each requirement with its tests |
| CHANGELOG.md | one entry per edition |
| TOOL_CHECKLIST.md | section 20 ticked with evidence |
| TOOL_CARD.md, TOOL.json | the agent card set (H23); the data dictionary of NEWS.COIN is code/CATALOG_V1.tsv |
| docs/ | the design of record (ARCH_NEWS_CLASS_V2), TEST1's interface, the label guide, the V1.1 READMEs, TEST1's receipts |

## 17. Decisions
| id | decision | options | why | consequence | ruling |
|---|---|---|---|---|---|
| D1 | the classifier's own code, tables and tests move from tree/team/RESEARCH/tools/news_class to code/ and tests/; the home is their only source; the dev tree's folder freezes | keep copying from the dev tree | template 9.1; review R1: never two sources | a rules change (LIVE5) comes as a new edition of this home | LIVE4, template |
| D2 | one code identity: MANIFEST.json code_sha16, now.json tool_sha and the history and gold receipts all carry nc_l0_base.code_sha16 (sha256 over code/*.py) | keep each file's own sha16 (V1.1: news_class.py, news_class_run_v1.py, history_run_v1.py, gold_draw_v1.py) | after the move news_class.py holds names only: its sha16 would not change with a rule; one definition | the change gate compares these fields by identity (each side names its own code); news_feed V1.2 kept its entry's sha16 (its D8): to align in its next edition | LIVE4 |
| D3 | Settings names its fields with types (a plain class with annotations: the same object at run time) | a dataclass | pyright: 51 errors in V1.1, 0 now; a dataclass would change __init__, __eq__ and __repr__ | none outside the code | LIVE4 |
| D4 | the gold draw's roster reader is nc_l2_inputs.rosters (V1.1 had a second reader of the same files, rosters_by_date) | keep two readers | one definition | the same coins (the change gate's gold files equal) | LIVE4 |
| D5 | module names carry the prefix nc_ | l0_base, l4_store as news_feed | news_feed's reader copy imports its own l0_base: one process cannot hold two modules of one name | the template should say: a tool's module names are unique across the tools one process loads (review ask R6) | LIVE4 |
| D6 | news_class.py keeps only the public names (TEST1's interface, FAST and MUTANT as the same objects); news_class_live.py imports classify and Memory from it (T39) | the tests import the layer modules | TEST1's tests run unchanged (2 path lines of the kit); the one-code-path test stays | S02 checks the file holds imports only | LIVE4 |
| D8 | V1.4: the service's roster is a release table; the tests' history rosters a second key TEST_ROSTER_DIR | one key for both (the tests need every week since 2025; the service needs this week's) | ; the same rule as live_inputs V0.13, live_layer V1.4 and feed V1.9 | a new week's list is a new release; the change gate's scenario is unchanged (EQUAL) | LIVE4_FEEDNEWS |
| D7 | the tests' switches stay where V1.1 had them (FAST and MUTANT in nc_l3_classify, MUTANT in adapters_v1 and nc_l3_gold) | remove test hooks from the code | TEST1's and BUILD1's tests use them; removing them changes the tests | named in S02 | LIVE4 |
| D8 | TEST1's 37 mutants re-anchored to the files their lines now live in (the same old and new texts; no_tail and pool_families name sort_rows and FAMILY_CODE) | write new mutants | TEST1's runner says "the patch is redone" when the code moves | the same results, killed by the same tests as on V1.1 | LIVE4 |

## 18. Words used
| word | means |
|---|---|
| item | one news item (NEWS_ITEM_V1) from one source, known at one second |
| row | one line of class.csv: an item about one coin (or MARKET/OTHER), or a story row at its third source |
| story | the items of the last 6 h about one coin key whose titles share enough words (Jaccard >= story_overlap) |
| class name | class_r<rules sha8>_c<coins sha8>: a new rules or coin file is a new class, written beside the old |
| live tab | state/now.json: P1 always, P2 within the budget, the rest in "more" |
| NEWS.COIN | the 33 per-minute research values of LAB1's NEWS_CODES_V1 |
| COLD, WARM | a start that rebuilds from the feed's last 48 h; a start from live_state.json |
| edition | one released version of the home (V1.1, V1.2) |

## 19. Risks, open questions, what to revisit
| item | kind | when decided | who |
|---|---|---|---|
| minute_values crashes (TypeError) when two calendar releases share their time and known_since: sorting falls back to comparing dicts. MACROCAL V4 has 14 such pairs (GDP with PCE, 25 Nov 2026 on), V3 none. The live service never calls minute_values; a NEWS.COIN run with V4 would stop. A fix (a sort key) changes behaviour only where V1.1 crashes: its own edition | defect, found by the change gate's scenario | the owner's word | LIVE4, LIVE5 |
| test_fast_path_v1 reads LIVE5's packs and a year roster by Mac path (WDBLACK): it runs on the Mac only | test portability | with LIVE5 | LIVE4 |
| news_feed V1.2's MANIFEST code_sha16 still names its entry file (its D8) while this tool names its whole code (D2) | provenance | news_feed V1.3 | LIVE4 |
| TEST1's toy reference (run_teeth_v1) predates T68-T70 and stays out of units (since V1.0) | test gap | TEST1 | TEST1 |

## 20. Release checklist (ticked with evidence in TOOL_CHECKLIST.md before step 5)
- [ ] Every section filled or N/A with its reason; every fact with its source
- [ ] Every requirement has a test that passed (units from the install: job number)
- [ ] Guards of 12.3 all pass; mutants all caught (37: 36 KILLED, 1 EQUIVALENT)
- [ ] The change gate EQUAL from the install against LIVE_NEWS_CLASS_V1_1 (job number)
- [ ] Performance measured from the install on the real feed (job number)
- [ ] Tests from the install with the dev tree and GitHub forbidden: check, units, one real run, ISOLATION OK
- [ ] Docs of section 16 up to date in this edition; the agent card set passed a blind agent
- [ ] 2 reviews answered point by point
- [ ] RUN_PROOF.md written; the same RELEASE sha16 in home, install and GitHub
