# ARCH_NEWS_CLASS_V2: tool 2 of 2, the news classifier, ONE implementation for live and history (LIVE5, 23 Oct 2026, PAPER)

Status: V2 FOR FINAL PASS by LAB1, STRATEGY (the strategy lead) and QUANT. Nothing is built or run by this document.
Follows TOOL_DESIGN_V3 (skill research-tool-design). Partner: ARCH_NEWS_FEED_V2 (tool 1, the live feed).
Home: team/RESEARCH/tools/news_class/ (owner LIVE5 for the rules and the history runs; LIVE4 runs the live process; reviewer QUANT).

## What changed from V1 (a45fc21d6c5a0c04)

The owner's first ask (08:02:59Z, read late): no crowding ; important crypto, political and
traditional markets news; a macro calendar tab; a crypto calendar. The owner 08:07Z to 08:09Z: classify the stored history; one
implementation; two tools. Reviews, all PASS AS A DESIGN WITH CHANGES; each change and where it lands:

| From | Change | Section |
|---|---|---|
| LAB1 08:14:40Z | GDELT only through prod_reader_news_v1 (LAYERS reader v2 if it lacks title and link; no GDELT parsing in news_class) | 2 |
| LAB1 | every research code split by source family (GDELT vs feed); findings on GDELT never feed a live alert built on other sources unnamed | 5, 9 |
| LAB1 | S05 a number with its word table; empty S04/S07 = absent with its reason; CLOCK 60 s, scope coin + market | 5 |
| LAB1 | gold set labeller: FIND | 7 |
| STRATEGY 08:14:52Z (1) | a narrow tariff and trade rule from the political file, MARKET P1 | 2, 4 |
| STRATEGY (2) | the 3-source row keeps the third source's time and adds minutes from first to third source | 4 |
| STRATEGY (3) | coverage per coin, so "no news" on an uncovered coin is never read as "nothing happened" | 5 |
| STRATEGY (4) | NEWS label codes for research only (published within 30 min of the minute), known 60 min later | 5 |
| STRATEGY (5), QUANT | seconds since the last P2 or higher | 5 |
| STRATEGY (6), QUANT MUST 4 | gold set stratified by level, weights, Wilson intervals, under 30 rows = UNSURE | 7 |
| STRATEGY (7), QUANT | a second reader on 100 shared rows, agreement (kappa) shown; an answer key of known market shocks | 7 |
| STRATEGY (8), QUANT | the event study follows the price split: fit Sep 2025 to Jan 2026, judge Feb to May 2026; two studies; measure GDELT lateness | 9 |
| QUANT MUST 1 | GDELT's real arrival measured one week before BATCH_900 is frozen; GDELT single-site rows capped at P2 | 3, 4 |
| QUANT MUST 2 | "first poll after a start" is a field written by tool 1, so replay can equal live | 4, 6 |
| QUANT MUST 3 | day D alone equals D-1 and D run together (the 6 h tail is loaded) | 6 |
| QUANT MUST 5 | the labelling guide frozen by sha16 before any label | 7 |
| QUANT | order (known_at, item_id) tested with a shuffled batch; rules and roster sha16 on every row; a new rules file = a new class name; clock offset; midnight rule; kinds as counts; market-scope codes | 3, 5, 6 |

## 0. Verdict in plain words

- Stored: GDELT, the world's news index every 15 minutes, 3 Sep 2025 to 22 Oct 2026, 415 days, no missing day (crypto rows 31.7 GB,
  macro rows 33.2 GB, political rows 193.4 GB). Each row has the article's title, link and site. Today only Z2 uses it, as counts.
- One classifier, one code path: every item, live or old, goes through the same function in the order we received it, with the same
  frozen rule file. History is the live path replayed. There is no second implementation.
- Each item gets: which of our coins (or the whole market), which stream (coin, crypto, political, traditional markets), what kind,
  how important (P1 alert, P2 mark, P3 panel, P0 hidden), and which story it belongs to.
- No crowding: the live tab shows only P1 and P2, one line per story, with a fixed hourly budget (section 4c). The rest is one click away.
- Two calendars: a macro calendar (the traditional market events that usually move prices) and a crypto calendar (dated crypto events).
- Research gets per-coin and market values every minute, split by where the news came from, in the lab's one format with a card each,
  plus research-only labels "was there news behind this minute". How news moved prices is the study after this tool (section 9).
- Cost: zero. Rules, not a paid model: free, the same answer every time, fast, testable line by line.

## 1. Design note

1. QUESTION: for each news item, at the moment we received it: which coin (or MARKET), which stream, what kind, how important, which story.
2. UNIT: one row = one item and one coin (an item about BTC and ETH gives two rows; an item about no coin of ours gives one MARKET or
   OTHER row). A story reaching 3 sources writes one more row at that moment.
3. KNOWN AT: known_at of the item (section 3). A row may use only items with known_at at or before its own. Nothing later changes a
   row. Research LABEL codes (section 5) are the one named exception: they look 30 min ahead and are known 60 min later, and lab3 marks
   them as labels, never inputs.
4. INPUTS: items (live: tool 1's NEWS_ITEM_V1 rows; history: GDELT through the news reader, the calendars, the Binance announcement
   history); RULES_NEWS_V2.tsv, COINS_NEWS_V1.tsv, LABEL_GUIDE_V1.md, CRYPTO_EVENTS_V1.tsv, each frozen by sha16; the roster in force
   each day.
5. NOT IN IT: prices, returns, outcomes, money; no learning from outcomes. Rules change only by a new frozen version, which writes a new
   class name beside the old (never over it).

## 2. How each item is read (adapters: the only source-specific code)

Every source becomes ONE shape, NEWS_ITEM_V1 (tool 1's items.csv columns, ARCH_NEWS_FEED_V2 section 5): item_id, source, source_kind,
trust, published_utc, published_conf, known_at_utc, first_poll_after_start, title, url, symbols, body_hint. After the adapter, nothing in
the classifier knows where an item came from except through these fields, plus family = FEED or GDELT or CALENDAR.

| Adapter | Reads | How a row is made |
|---|---|---|
| A1 feed | tool 1's live segments and sealed days through news_feed_read.py | already NEWS_ITEM_V1; family FEED |
| A2 GDELT | the crypto, macro and political day files through prod_reader_news_v1 ONLY (3686aeac1ae2a21f; LAYERS adds title and link as reader v2 if missing; news_class never parses a GDELT file) | title = PAGE_TITLE, url, site = source; source_kind desk (official sites such as whitehouse.gov, treasury.gov, ustr.gov, commerce.gov, sec.gov, federalreserve.gov: policy, trust A; others trust C); published = the batch stamp (published_conf BATCH); item_id = sha16(GKGRECORDID): a row in two files is one item; first_poll_after_start 0; family GDELT |
| A3 calendars | the macro calendar (tool 1's S7 pages through year_macrocal_v1's parsing rules, reused; the year's MACROCAL through the news reader's calendar()), the fixed expiry rules, CRYPTO_EVENTS_V1.tsv | one item per scheduled event; family CALENDAR (section 4b) |
| A4 Binance history | a one-time backfill of Binance's listing, delisting and maintenance catalogues (48, 161, 157) by the aggregator's own collector (the owner's yes: a download, small) | trust A; published = release time; family FEED; time_rule PUBLISHER_LAG |

The political file: all of it is read by the history job (a stream, once), but only rows hitting the political shock words (section 4,
R6b) can be above P3; the rest become P3 or P0. GDELT tone and themes are not used (the feed has no such fields).

## 3. When it was received (no look-ahead)

| Family | known_at | time_rule |
|---|---|---|
| FEED | our first sight (tool 1), our clock with its NTP offset recorded in tool 1's health | FIRST_SEEN |
| GDELT | batch stamp + D, D = the p95 of GDELT's real arrival measured over one week by tool 1's S8 (the lastupdate time poll), rounded up to a whole minute, never under 900 s (Z2's rule, CARD_Z2_V3). D is written into the card and the rule file before the history run | BATCH_D |
| CALENDAR | the alert row: release time minus 30 min; the release row: the release time. known_since = when we first had the date | SCHEDULE |
| Binance history (A4) | release time + L, L = tool 1's measured p95 Binance lag (120 s until measured) | PUBLISHER_LAG (research can leave these out) |

- Every row carries time_rule, family, rules sha16 and roster sha16.
- Times are integer microseconds on lab3's epoch (as known_at_us), so news minutes line up with price minutes to the second.
- Midnight: a row's day is its known_at's UTC day (a 23:50 batch + 900 s belongs to the next day). Tested.
- Said plainly: for GDELT, published is when GDELT saw the article, not when it was written; GDELT can crawl an article hours late.
  So a GDELT row marks when WE could know, which can be after the market moved. No look-ahead, but late.

## 4. How it is classified

classify(item, memory) -> rows, called in (known_at, item_id) order, never arrival order (a GDELT batch has thousands of rows with one
known_at). memory = the last 6 h of earlier items and the day's roster; the day job loads the previous day's last 6 h first.

Step 1, the coin(s): venue symbol fields first ('(XPL)', 'XPLUSDT', '1000' prefix dropped), then name phrases from COINS_NEWS_V1,
case-blind, word-bounded, the longer span wins ('Bitcoin Cash' is BCH). COINS_NEWS_V1 = ARCH's COINS_GDELT_V2 (22f84b8f02b4a236; quality
unique, phrase, generic) joined to the roster's names; coins missing from it (today PRL, Q, XTZ, CFX) get the roster name as generic
until a seat writes their phrases; a test fails if a roster coin has no row. A past day uses that day's roster. No coin of ours:
MARKET for crypto, political or traditional market items, else OTHER.

Step 2, the stream: COIN (about one of our coins), else CRYPTO (crypto market-wide: regulation of crypto, ETFs, stablecoins, exchanges,
market-wide liquidations), else POLITICAL (war, sanctions, tariffs, trade, elections, shutdown, executive orders), else TRADFI (central
banks, rates, inflation, jobs, growth, stocks, bonds, dollar, oil), else OTHER. Word lists in RULES_NEWS_V2.tsv.

Step 3, the kind: delisting, listing, contract (leverage, margin, funding interval or cap), maintenance, unlock, security (hack,
exploit, drained, paused, halted, depeg), regulation, trade_policy (tariff, sanction, export control, trade war), macro, partnership,
market, other. Kinds are stored as numbers with their word table in the catalog.

Step 4, the importance (first matching rule wins):

| Level | Rule |
|---|---|
| P1 | R1 delisting, settlement or halt of our coin on Binance futures or Hyperliquid (announcement or list change) |
| P1 | R2 leverage, margin, funding interval or cap change of our coin on Binance futures or Hyperliquid |
| P1 | R3 new spot listing of our coin on Upbit, Coinbase or Binance spot |
| P1 | R4 security news about our coin (symbol or unique name) from one A source, or from 3 different sources within 60 min |
| P1 | R5 crypto regulation from a policy originator (SEC, CFTC, White House, Treasury) |
| P1 | R5b trade_policy from a policy originator (White House, Treasury, USTR, Commerce), MARKET (the 10 Oct 2025 kind: no crypto words) |
| P1 | R6 a high-impact scheduled release (section 4b): 30 min before and at the time |
| P1 | R6b a POLITICAL or TRADFI shock (war declared, missile strike, invasion, tariffs imposed, sanctions, emergency rate cut, default, circuit breaker, trading halted) from an A source, or from 3 different sources within 60 min |
| P2 | R7 any other venue item about our coin (maintenance, unlock notice, network upgrade) |
| P2 | R8 a story about our coin matched by symbol or unique name; a story of any stream reaching 3 different sources within 6 h |
| P2 | R9 medium-impact releases, central bank speakers, ECB, BoJ; POLITICAL or TRADFI stories reaching 3 sources within 60 min |
| P3 | R10 generic-name matches; single-source stories |
| P0 | R11 OTHER; no stream words; items older than 60 min at first sight |

Two guards on P1:
- Freshness: P1 only when published within 60 min before known_at, and never when first_poll_after_start = 1 (a field tool 1 writes
  on the item, so the replay reads the same fact the live process had).
- GDELT: a single-site GDELT row (trust C) is at most P2, because its published time is GDELT's crawl, not the article's. A GDELT story
  reaches P1 only through a rule needing an official site (trust A) or 3 different sites within 60 min (many sites in one hour is
  itself proof the story is fresh).

Step 5, the story: an item joins the cluster of an earlier item (same coin or MARKET, within 6 h) when their title word sets overlap
60 percent or more (stop words out). cluster_id = the first item's id; n_sources = different sources so far. When a story reaches 3
sources one new row is written at the third source's known_at, with spread_min = minutes from the first source to the third (a fast
story vs a slow one).

### 4b. The two calendars

Macro calendar (traditional markets; the owner's new tab). V2 list, from widely known market movers; to be pruned or extended only by
evidence (SCOUT's tools/macro_events measures BTC's move per event family on the FIND window; a family that does not move is demoted
in a later rules version):
- high impact (P1, alert 30 min before and at the time): FOMC rate decision and press conference, US CPI, US Employment Situation (NFP),
  US core PCE;
- medium (P2, a calendar row and a mark at the time): US PPI, US GDP advance, US retail sales, FOMC minutes, Fed chair testimony,
  ECB rate decision, BoJ policy decision;
- not shown: everything else on the official pages.
Crypto calendar:
- dated events written inside A items: a delisting time, a listing time, a network upgrade or hard fork date, a maintenance window,
  an unlock notice. A date pattern rule reads them ("on 2026-10-30 at 08:00 (UTC)"); tested on planted Binance, Bybit, OKX texts;
- fixed rules: CME bitcoin futures and options monthly expiry; Deribit monthly and quarterly options expiry (Fridays 08:00 UTC);
- CRYPTO_EVENTS_V1.tsv, a small hand-kept table (owner LIVE5, reviewed weekly) for what no free feed gives: spot ETF decision deadlines,
  major network upgrades and large unlocks of our coins; every row with its source link and trust B.
Each calendar row: event_id, time_utc, name, stream (TRADFI or CRYPTO), coin or MARKET, impact (P1 or P2), source, trust, status
(scheduled, moved, released, cancelled), known_since_utc.

### 4c. The attention budget (no crowding)

The class rows are never thinned (research needs them all). What the owner SEES is thinned, by a fixed, tested rule in the UI file
builder (settings in RULES_NEWS_V2.tsv):
- live tab: P1 and P2 only, one line per story (the cluster), newest first;
- P1: never dropped;
- P2: at most 12 lines an hour across all streams, and at most 2 per coin in 6 h; when over, the stories with the most sources, then
  trust, then earliest known_at stay; the rest move to the "more" list (with P3);
- the expected volume is checked on the history before the live tab is switched on (check 5 of section 7).

## 5. What it writes

LIVE (a small process beside tool 1, its own LaunchAgent and lock, nice 10, taskpolicy -b): follows tool 1's live segments every 2 s,
classifies, and writes, each whole (tmp + replace):
- _feed_ssd/news_class_v1/live/day=<D>/seg_<HHMMSS>.jsonl; sealed/day=<D>/class.csv + MANIFEST.json at 00:30Z;
- state/now.json, the live tab file:
```
{ "written_utc", "tool_sha", "rules_sha", "roster", "shadow": true,
  "feed_health": <tool 1's health/now.json, with its written_utc>,
  "live":  [ {"cluster_id","coin","stream","kind","level","rule","title","url","source","trust","known_at_utc","n_sources","spread_min"} ],
  "more":  [ ...the same fields: P2 over budget and P3, last 48 h, at most 2,000... ] }
```
- state/calendar.json, the calendar tabs file: {"macro": [...], "crypto": [...]}, each the last 7 days and the next 30 days, rows as
  section 4b.
The UI reads only these two files (plus sealed class.csv for older days) and never calls a news source. UI behaviour: P1 = one sound
per story and a mark on the coin's row (or the market line) for 2 h, always a symbol beside the colour (the owner is colour-blind);
P2 = a mark, no sound; "more" behind one click; a RED source listed at the top; "shadow": true = no sound; a file older than 3 min =
"news down". Two new tabs: Macro calendar, Crypto calendar.

RESEARCH (one run per day after the day's GDELT is archived and tool 1's day is sealed; the history in month jobs):
- class.csv per day, the same columns live and history: item_id, row, coin, stream, kind, level, rule, match, quality, cluster_id,
  n_sources, spread_min, source, source_kind, family, trust, published_utc, known_at_utc, time_rule, first_poll_after_start, title, url,
  rules_sha, roster_sha. Under _feed_ssd/news_class_v1/sealed/day=<D>/<class name>/, generated once, named by sha16 wherever used (the
  EVENTS hand-over list, TOOL_DESIGN_V3 section 3).
- lab3 part NEWS.COIN in research_days: CLOCK, one value per minute at the minute end (an item known at 12:00:30 is in the 12:01 value,
  not the 12:00 one), scope coin and market (the way Z2 stores market values; LAB1 decides the market form). Every code is split by
  family, X = G (GDELT) or F (feed); LAB1 gives the final names:

| Code | Value | Unit |
|---|---|---|
| NEWS.X01 | P1 rows in the last 15 min | count |
| NEWS.X02 | P2 rows in the last 15 min | count |
| NEWS.X03 | P1 to P3 rows in the last 60 min | count |
| NEWS.X04 | seconds since the last P1 row (absent, with its reason, when none in 24 h) | seconds |
| NEWS.X05 | seconds since the last P2 or higher row (absent when none in 24 h) | seconds |
| NEWS.X06 | most sources in one story known by the minute end, last 60 min | count |
| NEWS.X07 to X12 | rows in the last 60 min by kind group: security, venue listing or delisting, venue contract, regulation or trade_policy, macro, other | count |
| NEWS.X13 | COVERAGE: rows matched to this coin by symbol or unique name in the last 30 days (0 = we have no coverage, not "nothing happened") | count |
| NEWS.C01 | seconds to the next P1 scheduled release (market; absent beyond 24 h) | seconds |
| NEWS.C02 | seconds since the last P1 scheduled release (market; absent beyond 24 h) | seconds |
| NEWS.C03 | seconds to the next crypto calendar event of this coin (absent beyond 7 days) | seconds |
| NEWS.XL01 | LABEL, research only: kind group of the nearest P1 or P2 story about this coin or MARKET PUBLISHED within 30 min before or after the minute (0 = none); known 60 min after the minute | number |
| NEWS.XL02 | LABEL: seconds from the minute to that story's published time (signed) | seconds |

  Each code: a metric card (RAWCHECK/notes/BUILD/NEWSX/, TEMPLATE_METRIC_CARD_V1), a METRICS_V1 row (LAB1), a register row
  (REGISTER_ADD_LIVE5); read with lab3 Days(root, 'research'). No code repeats Z2. LAB4 checks them as any metric.
- The alarm context: ALARM / QUANT add a NEWS block to tools/alarm_context reading these codes at each fire (their change, asked here).
- The seal: every day is written, blind months included (classifying is writing, LAB1 08:14:40Z); research reads stay refused by law.py.

## 6. How we prove live = history

1. ONE CODE PATH: the live process and the history job import the same classify() and the same driver; they differ only in the adapter
   and the flush. A test fails if either has rule code of its own.
2. REPLAY EQUALITY, every day: the history job re-classifies tool 1's sealed day; its class.csv must equal the live process's, row for
   row (sha16), including rules and roster sha16. A difference is RED on the board the same day.
3. DAY SEAM: classifying day D alone (with D-1's 6 h tail loaded) gives the same rows as classifying D-1 and D in one run.
4. ORDER: a GDELT batch fed in shuffled order gives the same rows.
5. PREFIX: cutting all items after t never changes a row at or before t.
6. RESTART: stopping the live process mid-day and starting it again (WARM and COLD) gives the same rows as an unbroken run.
7. ECHO: a desk story seen live (FEED) and later in GDELT with the same link gets the same coin, stream and kind.
Said plainly: GDELT has no live path in V1, so for GDELT "live = history" means two history builds give the same sha16s, and the echo
check. LAB1's rule: a research finding on GDELT history never drives a live alert built on FEED sources without saying so by name.

## 7. How the classification is checked (the history is the test set)

1. UNITS: per rule a planted hit and a near miss ('Q' inside a sentence; a delisting of a coin not ours; an old item; an item with
   first_poll_after_start = 1; a single-site GDELT story that would be P1); mutants (drop freshness, drop the GDELT cap, drop the generic
   guard, swap two rules) must each fail a test.
2. ANSWER KEYS: every Binance listing and delisting article (A4, after the owner's yes) for our coins in Sep 2025 to May 2026 comes out
   as listing or delisting, P1 or P2, right coin (target 100 percent, each miss named); every high-impact release of the macro calendar
   comes out P1 at the right minute; the known market shocks come out MARKET P1 at the right minute: the 10 to 11 Oct 2025 tariff
   cascade and the Fed and CPI surprise days of Sep 2025 to May 2026 (list frozen with the guide, from the strategy lead's research report).
3. GOLD SET:
   - LABEL_GUIDE_V1.md (what makes "an alert, a mark, or nothing", which coin, which stream, with examples) frozen by sha16 BEFORE labelling;
   - 600 GDELT rows drawn by a fixed seed, STRATIFIED: 150 rows the rules call P1, 150 P2, 150 rows with a coin name or kind word left at
     P3 or P0 (to find misses), 150 plain random; weights kept, every figure reweighted;
   - labelled by FIND (LAB1's choice; no stake in the rules; text only, so blind months are allowed); QUANT labels 100 of the same rows;
     agreement (Cohen's kappa) shown beside the bars, as the ceiling of what the rules can reach;
   - DEV half Sep to Dec 2025 (used to fix the word lists); TEST half Jan to May 2026 scored ONCE with the rule file frozen (sha16 on the
     board first);
   - bars on TEST, each with its Wilson interval and row count: coin right at least 95 percent; P1 precision at least 80 percent; P1 plus
     P2 catch at least 90 percent of the "alert" rows; a bar met on under 30 rows is UNSURE, not PASS;
   - a failed bar = RULES_NEWS_V3 and a new TEST half (Jun to Oct 2026 text); each try a TRIES_LEDGER row.
4. THE LIVE WEEK: tool 1's first week, labelled the same way with the same guide, so venues and desks GDELT lacks are checked too.
5. CROWDING: on the classified history, the live tab budget is applied day by day; the median day must show at most 10 P1 stories and
   the budget must cut no P1; the share of P2 moved to "more" is reported. Over the bar = a tighter rules version before the live tab.

## 8. Budgets

| What | Budget |
|---|---|
| Live process | CPU under 1 percent of one core; RSS under 200 MB flat; a new item in now.json within 5 s |
| History job | one month per job; at most 8 cores (target 4); taskpolicy -b + nice 10; temp on WDBLACK; not 23:30 to 00:15Z; reads the three GDELT files once (about 258 GB in all, the political file 193 GB of it), streaming, a day plus a 6 h tail in memory (RAM test with the busiest day); honest MEM_MB on a planted run |
| Output | class.csv a few MB a day; NEWS.COIN about 33 codes x 85 rows x 1,440 minutes a day |
| Same every time | same days, rules, coin file and roster give the same sha16s (two builds compared in the tests) |

## 9. After this tool: how news moved prices (research, not this tool)

QUANT runs it with the strategy lead, after the history is classified and the TEST bars pass, on the price split the team uses: fit
Sep 2025 to Jan 2026, judge Feb to May 2026; frozen before reading, a TRIES_LEDGER row first; one count per story and per wave.
(a) per kind, stream and level: the coin's abnormal move and volume after known_at against matched moments with no news (same coin,
same hour of day); controls are only as clean as our coverage (NEWS.X13), said with the result.
(b) the one the strategy work needs: the news label (NEWS.XL01) as a modifier on the A02P alarms: do alarms with news behind them keep
going while forced-only ones come back?
(c) GDELT lateness: published vs known_at vs the FEED echo of the same link, so we know how late history news is against live news.
A finding on GDELT stays a GDELT finding unless shown on FEED too (LAB1's rule). Any change to the levels it suggests is a new rules
version through section 7 again.

## 10. Order of work

1. Final passes on V2 (this and ARCH_NEWS_FEED_V2): LAB1, STRATEGY, QUANT.
2. The owner's yes for the small downloads: tool 1's source probe, the one-week GDELT arrival poll (S8), the Binance history (A4).
3. LAYERS: prod_reader_news_v1 v2 with title and link if missing. LAB1: final NEWS code names in METRICS_V1.
4. A tester writes the tests from this document; a free builder builds team/RESEARCH/tools/news_class/ (README with the checklist,
   news_class.py with classify() and the driver, adapters_v1.py, RULES_NEWS_V2.tsv, COINS_NEWS_V1.tsv, CRYPTO_EVENTS_V1.tsv,
   LABEL_GUIDE_V1.md, CATALOG_V1.tsv, tests).
5. Guide frozen; gold set drawn and labelled (FIND, QUANT on 100); DEV fixes; rules frozen; TEST scored once; crowding check.
6. History run, month by month, 3 Sep 2025 to the last archived day; answer keys; NEWS.COIN written; cards; LAB4 checks.
7. Live: with tool 1's shadow, the live process in shadow; replay equality every day; the owner installs; UI adds the panel and the
   two calendar tabs; alerts on after the owner says so.
8. QUANT's studies (section 9).

## 11. Not known, said plainly

- The GDELT download kept only rows with one of 14 crypto words, as substrings ('btc', 'eth '), so stories about one altcoin that never
  use them are missing. NEWS.X13 shows where coverage is thin; a wider re-download would be the owner's call, later.
- GDELT has few exchange announcements: the venue rules are tested on history only through A4 (Binance), and from tool 1's start for
  the others.
- The macro list in 4b is a starting list from what is widely known to move markets; the evidence to prune it comes from macro_events.
