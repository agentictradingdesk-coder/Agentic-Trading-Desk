# ARCH_NEWS_FEED_V2: tool 1 of 2, the live news feed (LIVE5, 23 Oct 2026, PAPER)

V2 = V1 95cac21ab2b657eb plus the owner's first ask (08:02:59Z, read late): three news streams (crypto, political, traditional
markets), and two calendars (a macro calendar of market-moving traditional events; a crypto calendar of important dated events).
Changes: source S7 (the official calendar pages), source S8 (GDELT arrival times), the political sources named in section 2.
Reviews of V1, all PASS AS A DESIGN, folded in: LAB1 08:14:40Z (big list polls pause while BACKFILL_GATE reads PAUSE; the probe is a
download: the owner's yes first; DSK copies news_v1 sealed days) and QUANT 08:15:26Z (the item field first_poll_after_start, so the
classifier's replay can equal live; the clock offset in health; S8 to measure GDELT's real arrival for one week).
Status: V2 FOR FINAL PASS.

Reviewers: LAB1, STRATEGY (the strategy lead), QUANT. Nothing is built, run or installed by this document.
Follows TOOL_DESIGN_V3 (skill research-tool-design), sections 3b (raw record), 5a, 7, 11 and 12.
Its partner: ARCH_NEWS_CLASS_V2 (tool 2, the classifier). This tool GETS news in and stamps when we received it. It does not judge what an item means or how important it
is: that is tool 2, so live and history are judged by one and the same code.
Home: team/LIVE4/tools/news_feed/ (owner LIVE4, who runs it; design LIVE5). Replaces sections 3 and 4 of ARCH_NEWS_V1 (d802a610ab111315).

## 0. Verdict in plain words

- We already own most of the parts: a 35-source collector (tools/news_pull/aggregator.py 41bc350b2e766a8e; ran every 2 to 3 min until
  27 Aug, 32 of 35 sources answering) and LIVE4's watcher core and loop (news_core_v2 6f01a6ebfaf0328d, 32/32 units; news_watch_v1
  402fd8b8c8d93c90, 10/10 units; never run live). This tool reuses them; it does not rewrite them.
- It adds: the exchanges' own instrument lists (Binance futures, Hyperliquid, Coinbase) watched for changes; three more exchange
  announcement feeds (Bybit, OKX, Upbit); files written whole (news_core_v2 appends to an open file: TOOL_DESIGN_V3 5a forbids it).
- It moves OUT of the watcher: coin matching, kinds, alerts. Those are tool 2's.
- Cost: zero. Every source is free and public, no key, no sign-up. Nothing paid, nothing installed without the owner.

## 1. Design note

1. QUESTION: what did each trusted free source publish, and at what second did we first see it.
2. UNIT: one row = one item as the source gave it (an announcement, a headline, an instrument change), written once, at first sight.
3. KNOWN AT: known_at = the moment the source's answer came back to us (our clock; never backdated, never moved). published = the
   source's own time, kept beside it with its confidence (PUBLISHER, DATE_ONLY, NONE).
4. INPUTS: SOURCES_NEWS_V1.tsv (the source list, below); settings: poll seconds, timeouts, silence bars; all pinned by sha16 in each
   sealed day's MANIFEST.json.
5. NOT IN IT: coin, kind, importance, alerts, clusters (tool 2); prices; any judgement of the text.

## 2. Sources (free only), and why each

Trust: A = the source IS the event (an exchange, a government, a machine list). B = a reputable desk reporting it.

| # | Source | Trust | Format | Poll | Why |
|---|---|---|---|---|---|
| S1 | Binance futures instrument list (fapi exchangeInfo; fundingInfo), compared with the last copy | A | JSON | 60 min; fundingInfo 15 min | the truth of a delist date, a status change, a funding interval or cap change for our perps |
| S2 | Hyperliquid meta (POST info {"type":"meta"}), compared | A | JSON | 5 min | the venue we would trade on: isDelisted, maxLeverage, onlyIsolated, new coins; HL has no announcement feed we can poll |
| S3 | Exchange announcements: Binance CMS and KuCoin (aggregator's collectors), Bybit v5, OKX v5, Upbit notices (new collectors) | A | JSON | 60 s (KuCoin 120 s) | listings, delistings, maintenance, contract changes, unlock notices, seconds after release; Upbit and Coinbase listings are classic big movers |
| S4 | Coinbase Exchange products list, compared | A | JSON | 15 min | a new product = a Coinbase listing, from the machine list |
| S5 | Policy originators, the aggregator's 12 (White House x2, Fed, SEC, CFTC, ECB, Federal Register, NY Fed x2, Treasury JSON, Kraken status, the Reuters proxy) | A | RSS/JSON | 5 min | the event itself; the judge measured 26 min to 7 h ahead of the press (aggregator header) |
| S6 | Desks: the aggregator's 13 crypto and 6 financial RSS | B | RSS | 3 min | coin stories with no official source: hacks, ETF filings, partnerships |
| S7 | Official calendar pages: BLS release schedule, BEA release schedule, Census economic indicators calendar, the Fed's FOMC calendar, the ECB's monetary policy meeting calendar, the Bank of Japan's policy meeting schedule; the CME and Deribit expiry rules need no page (fixed rules) | A | HTML/ICS, kept raw | once a day (07:00Z) | the dates of the events that move markets, published months ahead; tool 2 turns them into the macro calendar with year_macrocal_v1's parsing rules (9965ce48a24308ac), reused, not copied |
| S8 | GDELT lastupdate.txt (a few hundred bytes: the name and time of the newest 15-minute batch), its time only | C | text | 60 s | records when each GDELT batch really appears, so the classifier's GDELT clock is measured, not assumed (QUANT MUST 1); nothing of GDELT's content is fetched live |

The three streams the owner asked for come from these sources: CRYPTO (S1 to S4, S6 crypto desks), POLITICAL (S5's White House,
Federal Register, SEC, CFTC, Treasury, plus the financial desks and the Reuters proxy, which carry wars, tariffs, sanctions and
elections first), TRADITIONAL MARKETS (S5's Fed, ECB, NY Fed, Treasury, S6's financial desks, S7). The feed does not sort them: tool 2 does.
The crypto calendar has no single free source: tool 2 builds it from dates written inside the A items (a delisting "on 30 Oct at 08:00
UTC", a network upgrade, an unlock notice), the fixed expiry rules, and a small hand-kept table (see ARCH_NEWS_CLASS_V2 section 4b).
GDELT is not polled live in V1: it is already downloaded once a day into the year archive by the daily build, and tool 2 classifies it
from there. Fetching its 15-minute files live (8 to 15 MB each, about 1 GB a day) beside the recorder is a risk we only take after a
measured test and LAB1's word (a GDELT pull ran during a feed stall on 21 Oct; not proven the cause). Phase 2 at most.
Left out: X/Twitter, Telegram, Discord (paid or forbidden to poll); paid news and unlock APIs; any per-coin GDELT DOC queries (rate
limits: a 429 is on file in team/SRC/samples/run_V2).

While team/FEED/stops/BACKFILL_GATE.txt reads PAUSE, the big list polls (S1 exchangeInfo, S2 HL meta, S4 Coinbase) are skipped
until it reads RUN (LAB1); the small polls go on. A skipped poll is counted in health, never hidden.

Network manners: timeouts 10 s, gzip, conditional GET (ETag / If-Modified-Since) where offered, a random jitter of up to 20 percent on
each interval, backoff on 429 or 5xx (doubling up to 30 min). Through the download interface (bound_run) with its bandwidth cap.

## 3. How it runs

- One Python process with its own LaunchAgent, lock and health file; nice 10 and /usr/sbin/taskpolicy -b, so the recorder and the live
  layer always win the CPU and the disk. Never inside the recorder.
- news_watch_v1's loop: a 5 s tick; each due source polled by its collector in a pool of 4 threads; a poll over its timeout is an ERROR
  and that source waits until its call returns.
- Collectors: the aggregator's own, imported and pinned by sha16 (never copied). New collectors (S1, S2, S3 Bybit, OKX, Upbit, S4) live in
  the tool's collectors_v1.py and return the same row shape: (published, title, link, time confidence, venue symbols if any).
- List sources (S1, S2, S4): the last list is kept in state/lists/<venue>.json (written whole); each poll compares field by field and
  writes one row per change, "<venue> <symbol> <field>: <old> -> <new>", for EVERY symbol (tool 2 decides which are ours). The first
  run writes a baseline and no rows.
- The aggregator's meaning filter (classify, DROP) is NOT applied here: the feed keeps every row so tool 2 sees the same raw input
  live and in replay. (Desk feeds are small: about 1,500 rows a pass on 27 Aug, nearly all repeats.)

## 4. De-duplication (exact copies only)

- item_id = sha16(source + canonical link): host lower-cased, tracking parameters (utm_*, ref, fbclid) dropped, trailing slash dropped.
  No link: sha16(source + folded title + published).
- Written once. The ids of the last 14 days are read back at start (news_core_v2's SEEN_DAYS rule), so no row twice across a restart or
  a midnight. An item published before that window is OLD at first sight: counted in health, not written.
- The same story from two sources = two rows (both are information). Grouping them is tool 2's job.

## 5. Storage (RAW RECORD, TOOL_DESIGN_V3 3b)

Root on the Mac SSD beside the recorder: ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/news_v1/
- live/day=<D>/seg_<HHMMSS>.jsonl: one file per pass that found new rows, written whole (tmp, fsync, os.replace). Most passes write nothing.
- sealed/day=<D>/items.csv, MANIFEST.json (rows, sha16 per file, sha16 of code, sources list, settings): the tool's sealer at 00:20Z for
  the day before (after the 23:30 to 00:15Z quiet window). The sealed rows must equal the day's segments read back, else no seal and RED.
- state/lists/<venue>.json and health/now.json (each source: status GREEN, AMBER or RED, last poll, last new item, errors, bytes, seconds, polls skipped by the gate;
  the process: the clock offset to NTP in ms, read once an hour),
  both written whole every pass. health/day=<D>/health_<HH>.json, one whole file per hour.
- About 2 MB a day. DSK copies sealed days to SEAGATE8 with the feed's archive.
- items.csv columns (THE INTERFACE to tool 2, NEWS_ITEM_V1): item_id, source, source_kind (venue, list_diff, policy, desk), trust,
  published_utc, published_conf, known_at_utc, first_poll_after_start (1 when the row came from a source's first poll after this
  process started, else 0: written here so the classifier's replay reads the same fact as live), title, url, symbols (the venue's own symbol fields, space separated), body_hint (the
  first 300 characters of the summary when the source gives one).
- CATALOG_V1.tsv: every file kind and column with unit and meaning; a test keeps it equal to the code.
- A reader in the folder (news_feed_read.py): follow(live) and day(sealed); tool 2 and the UI read through it only.

## 6. Health (never hidden)

- A source is RED after 3 failed polls in a row, or when silent longer than its bar (venues 24 h, desks 6 h, policy 72 h, lists: a failed
  poll); AMBER after 1 failure. RED reasons are written in health/now.json and shown in the UI's news panel.
- The process writes health/now.json at least every 60 s; older than 3 min means the feed is down (the UI says so).

## 7. Budgets (measured at the smoke run, not hoped)

| What | Budget |
|---|---|
| CPU | under 1 percent of one core on average; any pass under 1 s CPU |
| RAM | RSS under 150 MB, flat over 24 h (RAM test with 50,000 planted ids) |
| Network | under 120 MB a day down; never over 100 KB/s. The big lists (Binance exchangeInfo, HL meta) are polled rarely for that reason |
| Disk | under 10 MB a day |
| The recorder and live layer | recorder write lag p99 under 0.5 s and live step under 1 s, the same with and without this tool (1 h each side) |
| Speed | venue announcements known within 120 s of publication (p95); list changes within 2 polls |

Byte numbers are estimates until the probe (section 9 step 0) measures each source once.

## 8. Tests (written by a tester from this document, before reading the code)

Units on planted pages, no network: first sight once across passes; a restart reading 14 days of ids writes no duplicate; midnight seam;
a torn page; a source erroring then recovering (AMBER, RED, GREEN); a list diff on a planted change and no rows on the first run; a
segment file cut half-way is never adopted (5a); the sealer refuses when segments and items differ; canonical link rules; health bars.
A planted BACKFILL_GATE PAUSE skips S1, S2, S4 and nothing else; first_poll_after_start is 1 exactly on each source's first poll
after a start.
Mutants: drop the 14-day read-back; ignore the gate; write in place instead of tmp + replace; backdate known_at to published: each must fail a test.
Live checks: a 1 h smoke on the real network into a test root (budgets posted); after install a 24 h shadow through a midnight;
EXTERNAL check each day of the first week: every Binance listing and delisting catalogue article and every HL meta change of the day is
in items.csv (target 100 percent), with known_at minus published p95 under 120 s.

## 9. Order of work

0. The owner's yes (asked through the lead, LAB1) for the small downloads: S8's one-week GDELT arrival poll, and ONE probe: one GET of each source (about 45 small requests, a few MB in total) to see which still answer, how big
   each answer is, and whether Upbit's notice endpoint is open without a key. Nothing else touches the network before it.
1. Reviews of this document and of ARCH_NEWS_CLASS_V2 together: LAB1, STRATEGY, QUANT. V2 after their notes.
2. A tester writes the tests; a free builder builds team/LIVE4/tools/news_feed/ from news_core_v2 and news_watch_v1, aggregator.py pinned.
3. Smoke 1 h, budgets posted; LAB1 START PASS by sha16.
4. The owner installs (LIVE4 posts the install lines, and the way-back lines in a separate message). LIVE4 owns it from here. LIVE4
   starts only after its current recorder and live layer work.
5. 24 h shadow, then the external check week. Tool 2 reads it from day one of the shadow.

## 10. Not known, said plainly

- Which aggregator sources still answer (32 of 35 did on 27 Aug); Upbit without a key; exact bytes of Binance exchangeInfo and HL meta.
  The probe answers all three.
- Whether the bound_run download interface caps a long-running poller well (it was made for jobs): LIVE4 to confirm at build.
