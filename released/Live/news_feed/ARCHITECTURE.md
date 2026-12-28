# ARCHITECTURE: news_feed V1.2 (LIVE4, 31 Oct 2026; status: DRAFT)

Made from `~/volat_release/Templates/ARCHITECTURE_TEMPLATE_V1.md` (87a291abad6aca53), with LIVE4's readings of its review
(team/LIVE4/notes/REVIEW_ARCH_TEMPLATE_V1_LIVE4.md, afd79acf945a429b) as decisions D1-D5. The design of record stays
ARCH_NEWS_FEED_V2 (LIVE5, 04636f0807a4b7f9, in docs/): V1.2 changes the code's structure only, not what the feed does.

## 1. Identity
| field | value |
|---|---|
| tool | news_feed (`volat_release/Live/news_feed`) |
| version | V1.2 (CHANGELOG.md); parent V1.1 = RELEASE_LIVE_NEWS_FEED_V1_1.json 08356a556b85ff69 (J20264739) |
| area | Live |
| owner seat | LIVE4 (built by BUILD2, tests TEST1, design LIVE5; LIVE4 runs it since 23 Oct) |
| reviewers | 2 seats, asked by a REVIEW ASK board line before `current` moves (section 13) |
| status | DRAFT (this edition's release json is written by `release`; section 20 ticked with evidence before `current`) |
| asked by | |
| related | news_class (tool 2) reads this feed through `code/news_feed_read.py`; the recorder's gatekeeper writes the gate file it reads; LIVE4's 5-min check reads `health/now.json` |

## 2. Purpose and scope
### 2.1 The question it answers
What did each trusted free source publish, and at what second did we first see it (ARCH_NEWS_FEED_V2 section 1).
### 2.2 What it does NOT do
| a reader might expect | done by |
|---|---|
| which coin an item is about, its kind, importance, alerts, clusters | news_class (tool 2), so live and history are judged by one code |
| prices, the recorder's data | the feed home (FEED-A, FEED-HL) |
| GDELT's content | the daily build (year archive); only GDELT's batch time is polled here (S8) |
| a meaning filter (the aggregator's classify/DROP) | nobody: every row is kept so tool 2 sees live what it sees in replay |
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| news_class (LIVE4 runs it) | live service, follows the feed | `news_feed_read.follow()` live rows, `day()` sealed days |
| LIVE4 | 5-min check (check5_v1.py) | `NEWS_ROOT/health/now.json` (age, started_utc, sources not GREEN) |
| the owner | through news_class and the UI | the classified items |
### 2.4 Done means
V1.2 does exactly what V1.1 does: the change gate (12.4) EQUAL on the planted engine run (5,107 files) and on the collectors' 192
planted network answers; units PASS from the install with the dev tree and GitHub forbidden (ISOLATION OK); the service runs from the
V1.2 install with every source GREEN except the source-side ones of section 19.

## 3. Requirements
### 3.1 Functional (each a test of tests/test_news_feed_v1.py, written by TEST1 from the design before the code)
| id | the tool must | test |
|---|---|---|
| F1 | keep the item columns NEWS_ITEM_V1 in the design's order; CATALOG_V1.tsv names every file and column | F01, S05 |
| F2 | canonical links: host lower case, utm_*/ref/fbclid dropped, trailing slash dropped | F02 |
| F3 | item_id = sha16(source + canonical link); no link: sha16(source + folded title + published) | F03 |
| F4 | write an item once at first sight, across passes | F04 |
| F5 | read back 14 days of ids at start: no row twice across a restart | F05 |
| F6 | the midnight seam: a row's day is its known_at's UTC day | F06 |
| F7 | a torn page (no title and no link) and a failed poll never stop the pass | F07 |
| F8 | health AMBER after 1 failed poll, RED after 3 in a row, GREEN again on recovery | F08 |
| F9 | a source silent past its bar is RED | F09 |
| F10 | health written every pass (now.json and the hour file) | F10 |
| F11 | a list source: the first answer is a baseline (no rows); then one row per changed field | F11 |
| F12 | a list source is RED after any failed poll | F12 |
| F13 | while the gate reads PAUSE, the big list polls are skipped and counted; nothing else | F13 |
| F14 | first_poll_after_start = 1 exactly on each source's first good poll after a start | F14 |
| F15 | known_at = our sight, never the publisher's time | F15 |
| F16 | the fields tool 2 needs (source_kind, trust, published_conf, symbols, body_hint) | F16 |
| F17 | an item older than 14 days at first sight is counted (old), not written | F17 |
| F18 | files written whole (tmp, fsync, replace): no half file at a final name | F18, F18b |
| F19 | a cut segment is never adopted by the reader: moved aside, kept | F19 |
| F20 | the sealer writes items.csv equal to the segments, or refuses (SealError) | F20 |
| F21 | the engine opens no socket of its own (collectors injected) | F21 |
| F22 | 50,000 ids in memory within budget | F22 |
| F23 | the same input gives the same files | F23 |
| F24 | desk and policy rows kept unfiltered | F24 |
| F25 | the source list holds the design's sources | F25 |
### 3.2 Non-functional (budgets of ARCH_NEWS_FEED_V2 section 7)
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | a pass under 1 s CPU; under 1 percent of one core on average | V1.2 proof job (pending; V1.1 smoke 30 Oct J20264746: 20 passes, 746 new rows in 2 min) |
| N2 | memory peak | RSS under 150 MB, flat over 24 h | F22 (50,000 ids); the 24 h shadow after install (pending) |
| N3 | disk written | under 10 MB a day | NEWS_ROOT size per day after install (pending) |
| N4 | cores | 1; nice 10, LowPriorityIO, ProcessType Background (the plist as installed) | plist keys (R6 test) |
| N5 | same output every time | byte-identical on a re-run | F23; `units` planted_run_twice_equal (5,107 files) |
| N6 | availability | launchd KeepAlive + RunAtLoad, ThrottleInterval; one lock; health at least every 60 s | plist (R6); check5 reads now.json age every 5 min |
| N7 | network | under 120 MB a day; never over 100 KB/s for the process | `l2_net.Net` pacing (MAX_BYTES_S); proof job (pending) |
### 3.3 Constraints
Mac mini (the recorder and the live layer come first: nice 10, background I/O). Python 3.11 (`/Library/Frameworks/Python.framework/
Versions/3.11`), standard library only for the service; pytest for `units`. Runner jobs under 60 declared minutes (units declares 15).
The seal runs at 00:20Z for the day before (after the 23:30-00:15Z quiet window).
### 3.4 Owner laws that apply
- "make all the tools run 100% from the release folder except for the python packages": code from the install.
- "an architecture template that can be used for any new tool" (31 Oct 07:50 Berlin) and the refactor ask (08:10 Berlin, section 1).
- One definition and one computation per quantity (20260922): section 6.3, guard S02.
- Test every change with small planted tests, never a whole-day replay per hypothesis (20260922): section 12.
- Never delete; twins before edits; only the owner installs, INSTALL and WAY-BACK in separate messages (PROTOCOL_LIVE_V1).

## 4. Context
```
 48 free public sources (SOURCES_NEWS_V1.tsv) --HTTP--> [ news_feed ] --> NEWS_ROOT/live, sealed, state, health, raw --> news_class, LIVE4 check
 recorder gatekeeper --> GATE_FILE (BACKFILL_GATE.txt: RUN/PAUSE) ------------^
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| the sources | in | announcements, RSS items, instrument lists, calendar pages, GDELT batch time | code/SOURCES_NEWS_V1.tsv (0389aaabf369947d) | the publishers |
| the gatekeeper | in | RUN or PAUSE (first word) | `_feed_ssd/feed_gate/BACKFILL_GATE.txt` (feed V1.2) | LIVE4 (feed) |
| the aggregator | in (code) | its 7 collectors (rss, binance, kucoin, treasury_json, treasury, fedreg, nyfed) | tree/_runtime/tools/news_pull/aggregator.py 41bc350b2e766a8e, sha16 checked at start | old news pull (frozen) |
| news_class | out | live rows and sealed days | NEWS_ITEM_V1 columns, CATALOG_V1.tsv; read through news_feed_read only | LIVE4 |
| LIVE4 check | out | health/now.json | CATALOG_V1.tsv (health rows) | LIVE4 |

## 5. Data
### 5.1 Inputs (no data is copied into the home)
| input | setting / argument | path | format | checked before start |
|---|---|---|---|---|
| the source list | `--sources` (default code/SOURCES_NEWS_V1.tsv) | code/ | tsv: name, group, kind, trust, how, method, url, body, poll_s, timeout_s, silence_s, big, proven, note | kinds, trusts, poll_s > 0, names unique (load_sources refuses) |
| the sources' answers | the URLs of the list | network | JSON, RSS/Atom, HTML, text | a collector raises on an error, a non-JSON or an empty answer: a failed poll |
| the gate | `--gate` (settings GATE_FILE) | `_feed_ssd/feed_gate/BACKFILL_GATE.txt` | first word RUN or PAUSE | a missing file = RUN |
| its own past outputs | `--root` (settings NEWS_ROOT) | NEWS_ROOT/live, sealed, state/lists | its own formats | read back at start (ids of 15 days, the last lists) |
| the aggregator | `--agg`, `--agg-sha` | tree/_runtime/tools/news_pull/aggregator.py | Python | sha16 = 41bc350b2e766a8e, else refused (rc 3) |
### 5.2 Outputs (all under NEWS_ROOT, never inside the home or volat_release)
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| live segments | live/day=D/seg_HHMMSS[_k].jsonl | one JSON object a line (NEWS_ITEM_V1), written whole | CATALOG_V1.tsv | news_class (follow) |
| sealed day | sealed/day=D/items.csv + MANIFEST.json | tsv (NEWS_ITEM_V1), json | CATALOG_V1.tsv | news_class (day) |
| instrument lists | state/lists/<source>.json | json | source, known_at_utc, list | the feed at its next start |
| health | health/now.json, health/day=D/health_HH.json | json | CATALOG_V1.tsv | LIVE4 check, news_class |
| raw calendar pages | raw/calendars/<name>/<D>_<sha16>.html | the page's bytes | | news_class (calendars) |
| lock, logs | news_feed.lock, logs/ (launchd) | | | LIVE4 |
### 5.3 Time
known_at_utc = the moment the source's answer came back (our clock, integer us UTC; never backdated: F15). published_utc = the
source's own time with its confidence (PUBLISHER, DATE_ONLY, NONE). A row's day = its known_at's UTC day (F06). first_poll_after_start
marks the rows of each source's first good poll after a start, so the classifier's replay reads the same fact as live (F14). No value
looks ahead: every row is written at the second it was seen.
### 5.4 Empty values and refusals
| case | written | never |
|---|---|---|
| a source gives no time | published_utc '' and published_conf NONE | a guessed time |
| a failed poll | no row; health fails_in_row, err_last, AMBER/RED | a blank row |
| a big list poll during PAUSE | no poll; health polls_skipped_gate | a failure |
| a segment that does not load whole | moved aside to NEWS_ROOT/aside (kept) | adopted |
| a day that does not seal | SEAL REFUSED (RED) line; no items.csv | a partial items.csv |

## 6. Design
### 6.1 Layers (calls go down only: a module imports only modules of its own layer or below, never above; no cycle: guard S01)
| layer | modules (code/) | holds | input | output |
|---|---|---|---|---|
| L0 base | l0_base.py | the item schema, the design constants, the layout of NEWS_ROOT, sha16 and whole-file writes | none | constants, paths, writes |
| L1 settings | news_feed.py `parse_args` | the command line the plist passes: the only place a machine path enters | argv | the run's paths and limits |
| L2 readers | l2_readback.py, l2_net.py, l2_collectors.py, news_feed_read.py | the source list, the gate, the feed's own past files; the network (THE only network code); the public reader | files, URLs | rows, lists, ids |
| L3 rules | l3_rules.py | every rule as a pure function: fold/clean, item identity, time parsing, list diff, interval and backoff, source health; the per-source counters (SourceState) | values | values |
| L4 writers | l4_store.py | every file the feed writes (segments, lists, health, the seal) and the catalog | rows, records | files |
| L5 engine, entry | l5_feed.py (Feed: one pass), news_feed.py (`main`: lock, thread pool, loop, nightly seal) | the process | collectors, clock | passes |
### 6.2 Components
```
launchd com.volat.news_feed --> code/news_feed.py main --+--> l2_collectors.make_collectors --> l2_net (Net, list/venue/calendar/GDELT collectors)
                                                         |                                 --> aggregator.py (tree/, pinned)
                                                         +--> l5_feed.Feed.tick (every 5 s) --> l2_readback (gate, ids, lists)
                                                         |                                  --> l3_rules (identity, diff, health)
                                                         |                                  --> l4_store (segments, lists, health)
                                                         +--> l4_store.seal (00:20Z, the day before)
news_class --> code/news_feed_read.py (follow, day) --> NEWS_ROOT
```
### 6.3 The quantity register (one definition each; guard S02)
| quantity | defined in | unit |
|---|---|---|
| item_id | l3_rules.item_id (with canonical_link, fold) | sha16 |
| known_at_utc | l5_feed.Feed.tick (t_back: the collector's return, the injected clock) | us UTC |
| published_utc, published_conf | l3_rules.parse_published, normal_conf | us UTC, enum |
| first_poll_after_start | l5_feed.Feed.tick (`first = st.good == 0`) | 0/1 |
| a list change row | l3_rules.list_rows | text |
| a source's status | l3_rules.source_status | GREEN/AMBER/RED + reasons |
| the next poll | l3_rules.interval_us, backoff_after_failure | us |
| a row's day, a segment's name, the hour file | l3_rules.day_of, hms_of, hour_of; l0_base layout | YYYYMMDD, HHMMSS, HH |
| the sealed order | l4_store.seal: (known_at, item_id) | |
### 6.4 Processes, threads and limits
One process (LaunchAgent, KeepAlive, nice 10, LowPriorityIO, ProcessType Background), one lock (NEWS_ROOT/news_feed.lock, flock;
a second start refuses, rc 3). A thread pool of 4 (`--workers`) polls due sources; each call waits at most its timeout_s (or
`--source-timeout`) + 5 s; a call that has not returned makes that source's next poll a failure ("the last call has not returned") until
it returns. Stopped by NEWS_ROOT/STOP (`--stop-file`), `--minutes`, or launchd.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit / word | logged where |
|---|---|---|---|
| --root, --agg or --agg-sha missing | refuses before any output | rc 3, STOP | stdout (launchd log) |
| the lock held, the aggregator's sha16 not the pin, a source without a collector | refuses before any poll | rc 3, STOP | stdout |
| a failed poll | the pass goes on; counters, backoff on 429/5xx | AMBER/RED in health | health/now.json |
| a day that does not seal | nothing sealed; retried next pass | SEAL REFUSED (RED) | stdout |
| clean stop | | rc 0, STOPPED | stdout |
### 6.6 Speed and memory design
The seen ids of SEEN_DAYS + 1 days are kept in RAM (sets by day, pruned each pass; F22: 50,000 ids); the instrument lists in RAM
(4 sources); nothing else is held. Each pass writes health twice and a segment only when rows are new.
### 6.7 Same output every time
JSON with sorted keys and no spaces (l0_base.json_line); jitter from sha16(name:polls), never random(); segments named by the first row's
second; the sealed rows sorted by (known_at, item_id). Test F23 and `units` planted_run_twice_equal.
### 6.8 Extension
A new source = a row in SOURCES_NEWS_V1.tsv with a known `how`; a new kind of answer = one collector function in l2_net.py and its name in
LIST_COLLECTORS / VENUE_COLLECTORS (or a `how` branch of make_collectors). Nothing else changes.

## 7. Interfaces
### 7.1 The one command (`news_feed.sh <cmd> <settings> ...`)
| subcommand | does | writes | exit codes |
|---|---|---|---|
| check | settings, python, NEWS_ROOT, gate, the aggregator's pin, copies (sha16), path scan | nothing | 0 / 3 |
| units | the home's own tests, the kit's tests, the 26 feature tests and the 6 structure guards, the toy teeth (14), the mutants on the real code (14), the planted run twice EQUAL; isolation | OUT/news_feed_units_<stamp>/ | 0 / 3 |
| equal <old edition> | the change gate (12.4): engine and collectors, old vs this home | OUT/news_feed_equal_<stamp>/ | 0 / 3 |
| render | this machine's plist pointing at this home | OUT/news_feed_render_<stamp>/ | 0 / 3 |
| read <run folder> | the RESULT.txt of a run | nothing | 0 |
| release <NAME> | units, then RELEASE_<NAME>.json on UNITS PASS + ISOLATION OK | the release json | 0 / 3 |
| submit units <claim> | the units as a runner job | a job file in QUEUE/IN | 0 / 2 |
The service: `code/news_feed.py --root R --agg A --agg-sha 41bc350b2e766a8e --stop-file R/STOP --gate G` (section 11.2).
### 7.2 Files and APIs other tools read
NEWS_ITEM_V1 (items.csv, segments: the 12 columns of l0_base.ITEM_COLUMNS), health JSON, state lists: each column in CATALOG_V1.tsv.
The API: news_feed_read.day(root, D), follow(root, since_us). A breaking change is a new edition with a board line to news_class's owner.
### 7.3 TOOL.json
TOOL.json lists the commands, arguments, outputs and exit codes of 7.1 (H23).

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where |
|---|---|---|
| Python | 3.11 (the service: /Library/Frameworks/Python.framework/Versions/3.11) | settings PYTHON; the plist |
| packages | standard library only (service); pytest (units) | |
| type check | pyright 1.1.414, Python 3.11, code/ only: 0 errors (pyrightconfig.json) | V1.1's files: 16 errors |
### 8.2 Code rules
No machine path in code (path scan); every Python run with -B; one import style: the entry's folder is on the path, modules import each
other by name; the only load by path is the pinned aggregator (guard S04); functions small, docstrings say inputs, outputs and refusals.
### 8.3 Shared code and copies (exact, never edited: H3)
| copy in the home | source | role | sha16 |
|---|---|---|---|
| tree/_runtime/tools/news_pull/aggregator.py | tools/news_pull/aggregator.py (runtime tree) | 7 collectors, loaded by path, pinned | 41bc350b2e766a8e |
| tree/_runtime/tools/news_pull/README_PULL.md | the same folder | its document | ba3f93a1be25828b |
| tree/team/LIVE4/tools/news_feed/launchd/installed_20261030/com.volat.news_feed.plist | receipt q_20264055 | the plist as installed (render keeps every key) | 8db3007667cd78ff |
| tree/team/LIVE4/tools/news_feed/launchd/com.volat.news_feed.plist | team/LIVE4/tools/news_feed/launchd | the V1.0 plist (document) | 8db3007667cd78ff |
| bin/home_v1.py, bin/path_scan_v1.py, bin/isolation/sitecustomize.py, tests/test_home_kit_v1.py | team/RESEARCH/tools/home_kit | the home kit V1.0 | VENDOR.tsv |

## 9. Where everything is placed
### 9.1 The home (dev tree: team/LIVE4/homes/news_feed)
```
news_feed/
  news_feed.sh                         the one command
  README.md SCOPE.md ARCHITECTURE.md REQUIREMENTS.md CHANGELOG.md TOOL_CHECKLIST.md TOOL_CARD.md TOOL.json
  RELEASE_LIVE_NEWS_FEED_V1_2.json     (written by release; older ones in .twins/)
  VENDOR_PLAN.tsv VENDOR.tsv PATCHES_V1.json PATH_ALLOW.tsv pyrightconfig.json pytest.ini
  settings/  SETTINGS_EXAMPLE.env, SETTINGS_MAC_MINI.env
  code/      l0_base l2_readback l2_net l2_collectors news_feed_read l3_rules l4_store l5_feed news_feed (.py),
             SOURCES_NEWS_V1.tsv, CATALOG_V1.tsv (= the data dictionary, generated by news_feed.py --catalog, kept equal by S05)
  bin/       the home kit, render_v1.py
  tests/     test_news_feed_v1.py (TEST1's 25 + F18b), test_structure_v1.py, run_teeth_v1.py + toy/, run_mutants_real_v1.py,
             equality_scenario_v1.py, collectors_scenario_v1.py, equality_gate_v1.py, test_news_feed_home_v1.py, test_home_kit_v1.py
  tree/      other tools' exact copies (8.3)
  docs/      ARCH_NEWS_FEED_V2.md (the design), INTERFACE_NEWS_FEED_V1.md, the V1.1 tool and tests READMEs, receipts/
  .twins/    the older release jsons
```
### 9.2 Outside the home
| what | where |
|---|---|
| the feed's files | NEWS_ROOT = ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/news_v1 (settings) |
| run folders, ledger | OUT (settings), one folder per run named to the second |
| runner jobs | team/LIVE4/jobs/<claim>_judge_LIVE4_<name>.job.sh, filed to Q_V10 |
| installs | ~/volat_release/Live/news_feed/LIVE_NEWS_FEED_V<x>_<y>/ (read only by use), `current` |

## 10. Settings (settings/SETTINGS_<machine>.env, read as text; unknown keys refused)
| key | meaning | required |
|---|---|---|
| PYTHON | the interpreter (3.11) | yes |
| NEWS_ROOT | the feed's root (live, sealed, state, health, raw, logs, lock, STOP) | yes (check, render) |
| GATE_FILE | the recorder's gate; empty = no gate | no |
| OUT | run folders and the ledger, outside the home | yes |
| FORBID | roots no test may read (the dev tree); empty = isolation not proven | yes for release |
| QUEUE, MAX_JOB_MIN | the runner queue for submit, its minute cap | for submit |

## 11. Running it on the Mac
### 11.1 Runner job (submit units)
`# QUEUE Q_V10 (declared minutes: 15)`, `# WRITES_MB: 100`, `# MEM_MB: 2000`; the job checks news_feed.sh's sha16 first; no git,
sudo, rm, sleep, dd, timeout or alarm in its text.
### 11.2 Live services (review R2: one row per service)
| label | domain | plist in the release | keep alive | stop | way back | switch window |
|---|---|---|---|---|---|---|
| com.volat.news_feed | gui/501 (LaunchAgent) | volat_release/Live/news_feed/launchd/LIVE_NEWS_FEED_V1_2.plist (rendered; every key of the installed plist kept) | KeepAlive, RunAtLoad, ThrottleInterval | NEWS_ROOT/STOP or bootout | installed_before_<stamp>.plist (the plist installed now) | none needed (PROTOCOL_LIVE_V1 section 6 binds the recorder and the live layer) |
Started only by the owner's INSTALL lines; the WAY-BACK lines in a separate message.

## 12. Tests (small, planted, seconds; run by `units`)
### 12.1 Unit tests per layer
| layer | tests | planted data |
|---|---|---|
| L0 | F01, F18, F18b, S05 | columns, a power cut before the replace |
| L2 | F13, F19, F21, F25; collectors_scenario (192 answers on a planted network) | gate files, a cut segment, refused sockets |
| L3 | F02, F03, F08, F09, F11, F12, F15, F17 | links, ids, failures, silence, lists |
| L4 | F10, F20, F23 | health, a torn day, a re-run |
| L5 | F04-F07, F14, F16, F22, F24; equality_scenario (5,352 passes over 2.3 days) | pages, a restart, midnights |
### 12.2 Proof of meaning
TEST1's tests were written from the design before any code (docs/TESTS_README_V1_1.md) with hand-made expected answers; the old
edition V1.1 (installed, running since 30 Oct) is the independent reference of the change gate.
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| paths | no machine path outside settings | bin/path_scan_v1.py (33 files) + isolation at run time |
| direction | calls go down the layers only, no cycle | S01 (AST imports vs the layer table); Serena references (MAP, receipt) |
| nothing unused | every function, class and method is referenced | S03 (AST names in code/ and tests/) + Serena references; dead V1.1 code listed in CHANGELOG |
| one definition | each name defined once | S02 |
| one import style | no sys.path change or load by path but the pinned aggregator | S04 |
| type check | zero errors | pyright 1.1.414, Python 3.11, code/ (pyrightconfig.json) |
| same output | a re-run is byte-identical | F23; planted_run_twice_equal |
| isolation | nothing read from the dev tree or GitHub | ISOLATION OK in every run |
| home unchanged | the release is what runs | bin/home_v1.py check |
| mutants | the tests catch planted faults | 14 on the toy (run_teeth_v1) and the same 14 on the real code (run_mutants_real_v1): all killed |
### 12.4 Change and refactor gate
`news_feed.sh equal <settings> <old edition>`: the planted engine run (equality_scenario_v1.py: the real 48-source list, jitter 0.2,
2.3 days in 37 s steps, failures with 429/500/404/none, gate flips, list changes, a restart, NTP answers and failures, two seals, the
reader, the catalog) and the collectors on a planted network (collectors_scenario_v1.py: 48 sources x 4 rounds: plain, gzip with ETag,
304, failures), each run with the old edition's code and this home's, then every file compared byte by byte (equality_gate_v1.py).
The gate has teeth: body_hint at 299 instead of 300 makes 3,409 files differ; one field less in a list collector makes the answers differ.
### 12.5 Performance
Measured on the real network by the proof job from the install (pending): passes, CPU, RSS, bytes.

## 13. Release and install
| step | command | where | proof |
|---|---|---|---|
| 1 change | edit the dev home (twin first), quick tests | team/LIVE4/homes/news_feed | units in the workspace |
| 2 edition | VERSION in news_feed.sh, CHANGELOG line, `news_feed.sh release <settings> LIVE_NEWS_FEED_V1_2` (units first) | home top | RELEASE json sha16 |
| 3 install | LIVE4's ship job: copy the release files into the edition's folder | ~/volat_release/Live/news_feed/LIVE_NEWS_FEED_V1_2/ | sha16 of every file |
| 4 test from the install | check, units, equal vs LIVE_NEWS_FEED_V1_1, a 10-minute real run into a test root; dev tree and GitHub forbidden | runner job | ISOLATION OK, EQUAL PASS |
| 4b live service (review R5) | render the plist from the installed one; INSTALL and WAY-BACK lines to the owner in separate messages; after the switch: pid, the code path, health, 24 h shadow through one midnight | gui/501 | svc_look receipts |
| 5 current | `current` -> LIVE_NEWS_FEED_V1_2 (current.prev_<stamp> kept) after the install is confirmed | volat_release/Live/news_feed | |
| 6 records, GitHub | RUN_PROOF.md; the release copied to Trading/Live/news_feed (the older folder archived) | GitHub | same RELEASE sha16 in home, install, GitHub |
| 7 commit | the owner commits | GitHub | commit id |
Reviews: 2, asked by a REVIEW ASK board line, answered before step 5. Rollback: the WAY-BACK lines (V1.1 stays installed).

## 14. Operations
### 14.1 Watching it
LIVE4's 5-min check: health/now.json age (RED over 10 min), started_utc (a restart is named), sources not GREEN (known source-side ones
shown apart); svc_look: pid, runs, the code path.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| a source answers errors | AMBER/RED with reasons | the others go on; backoff on 429/5xx | source side: watch; our side: fix the collector (a new edition) |
| the process stops | now.json older than 3 min; svc_look runs > 1 | launchd restarts it (KeepAlive) | read logs/news_feed.err.log |
| a seal refused | SEAL REFUSED (RED) in the log | nothing sealed; retried every pass | read which segment; move it aside by hand only with a reason |
| the disk full | write errors in the log | passes fail | DSK frees space |
### 14.3 Runbook
- stop: `touch NEWS_ROOT/STOP` (remove the file before a start); restart: the INSTALL lines' bootout/bootstrap.
- read the logs: `NEWS_ROOT/logs/news_feed.out.log` (START, PASS, SEALED, STOPPED), `.err.log`.
- units from an install: `bash news_feed.sh units <settings>` in a runner job (`submit units <claim>`).

## 15. Safety
Never delete (twins, aside/, closed downtime notes); the release and GitHub folders are written only by the release steps; no key or
secret in the home (every source is free and public); the recorder and the live layer come first (nice 10, background I/O, 100 KB/s).

## 16. Documents of the tool
| file | holds |
|---|---|
| README.md | what it is, how to run it, inputs, outputs |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| REQUIREMENTS.md | section 3, each requirement with its test |
| CHANGELOG.md | one entry per edition |
| TOOL_CHECKLIST.md | section 20 ticked with evidence |
| TOOL_CARD.md, TOOL.json | the agent card set (H23); the data dictionary is code/CATALOG_V1.tsv |
| docs/ | the design of record (ARCH_NEWS_FEED_V2), the interface, the V1.1 READMEs and receipts |

## 17. Decisions
| id | decision | options | why | consequence | ruling |
|---|---|---|---|---|---|
| D1 | the feed's own code moves from tree/ to code/; the home is its only source; the dev tree's team/LIVE4/tools/news_feed and scripts/news freeze | keep copying from the dev tree | template 9.1; review R1: never two sources | news_class keeps its exact V1.1 copies until its own edition re-copies the reader from this home | LIVE4, template |
| D2 | layers L0-L5 as 6.1; a module may import its own layer or below, never above | strict "only the layer just below" | the engine must call readers, rules and writers; the template allows layers to fit | S01 checks it | LIVE4 |
| D3 | the aggregator stays an exact pinned copy in tree/ | adopt its 7 collectors into code/ | another tool's file; same bytes as V1.1 (41bc350b) keeps the change gate exact | its unused functions stay in the copy | H3 |
| D4 | news_core_v2 and news_watch_v1 leave the runtime: fold, SEEN_DAYS, FAILS_RED, load_agg and the collector map move into code/ with the same bodies | keep loading 390 lines for 5 names | one source, a smaller closure | the change gate proves the same behaviour | LIVE4 |
| D5 | the per-source counters become a typed record (SourceState) | keep the dict | pyright: 16 errors in V1.1, 0 now | none outside the engine | LIVE4 |
| D6 | the entry re-exports V1.1's public names (Feed, seal, item_id, ...) | rename | TEST1's tests run unchanged (only their location line), news_class's import works | S02 allows the entry's re-exports only | LIVE4 |
| D7 | `--catalog` prints the catalog to stdout instead of writing into the code folder | write into code/ | nothing is written inside a release | regenerate with `news_feed.py --catalog > code/CATALOG_V1.tsv` in the dev home | LIVE4 |
| D8 | MANIFEST code_sha16 keeps its V1.1 meaning (the sha16 of news_feed.py, now the entry only) | the sha16 of all code/ | no change of an interface field | the release json names all files (section 19) | LIVE4 |

## 18. Words used
| word | means |
|---|---|
| source | one row of SOURCES_NEWS_V1.tsv: one URL polled on its own interval |
| pass | one tick: every due source polled once |
| segment | one whole file of the rows new in one pass, live/day=D/seg_HHMMSS.jsonl |
| seal | the day's segments read back into sealed/day=D/items.csv with its MANIFEST |
| big | a list poll skipped while the gate reads PAUSE (S1 exchangeInfo, S2 HL meta, S4 Coinbase) |
| known_at | the second our poll's answer came back |
| edition | one released version of the home (V1.1, V1.2) |

## 19. Risks, open questions, what to revisit
| item | kind | when decided | who |
|---|---|---|---|
| fedreg: the aggregator's fedreg collector asks for "today's" documents; a day with none (weekends; weekdays before publication) returns [] and the feed counts it a failed poll (EmptyAnswer): RED from 00:00Z to the day's first document (52 polls in a row on 31 Oct). A fix (an empty answer from fedreg is "no new item", its 72 h silence bar applies) changes behaviour: its own edition V1.3 | defect, source logic | the owner's word | LIVE4 |
| F26 owed since V1.1: each collector on saved REAL pages (only planted pages are tested) | test gap | V1.3 | LIVE4 |
| code_sha16 names the entry only (D8) | provenance | with news_class's next edition | LIVE4 |
| the desks' 6 h silence bar reads RED at night (quiet publishers) | health rule | the owner's word | LIVE4 |
| news_class still holds V1.1 copies of the reader (D1) | two sources until its edition | news_class V1.2 | LIVE4 |

## 20. Release checklist (ticked with evidence in TOOL_CHECKLIST.md before step 5)
- [ ] Every section filled or N/A with its reason; every fact with its source
- [ ] Every requirement has a test that passed (units from the install: job number)
- [ ] Guards of 12.3 all pass; mutants all caught (toy 14/14, real code 14/14)
- [ ] The change gate EQUAL from the install against LIVE_NEWS_FEED_V1_1 (job number)
- [ ] Performance measured on the real network (job number)
- [ ] Tests from the install with the dev tree and GitHub forbidden: check, units, one real run, ISOLATION OK
- [ ] Docs of section 16 up to date in this edition; the agent card set passed a blind agent
- [ ] 2 reviews answered point by point
- [ ] RUN_PROOF.md written; the same RELEASE sha16 in home, install and GitHub
