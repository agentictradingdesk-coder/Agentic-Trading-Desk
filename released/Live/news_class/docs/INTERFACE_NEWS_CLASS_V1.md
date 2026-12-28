# INTERFACE_NEWS_CLASS_V1: what the tests call (TEST1, 23 Oct 2026, PAPER)

The tests of news_class are written from ARCH_NEWS_CLASS_V2 d3be7588ce35fae3 (with ARCH_NEWS_FEED_V2 04636f0807a4b7f9, the
handover HANDOVER_NEWS_BUILD_V1 023971a8 and LAB1's NEWS_CODES_V1.tsv 9cfc52011fa58170) BEFORE any code exists. The design names
functions only loosely, so this sheet fixes the names and shapes the tests call. A builder who wants another name or shape asks TEST1
first (hb/TEST1); the sheet then gets a V2 and the tests follow. Where the design can be read two ways, the reading TEST1 took is
marked READING and is sent to LIVE5 to confirm.

## Files in the home (team/RESEARCH/tools/news_class/)

| File | What the tests need from it |
|---|---|
| news_class.py | everything below except the adapters and the live process |
| adapters_v1.py | gdelt_items, macro_items, feed_items |
| news_class_live.py | LiveProcess (imports classify and the driver from news_class; no rule code of its own) |
| RULES_NEWS_V2.tsv, COINS_NEWS_V1.tsv, CRYPTO_EVENTS_V1.tsv | the frozen inputs (owner LIVE5) |
| CATALOG_V1.tsv | the codes; equal to catalog_codes() and to LAB1's NEWS_CODES_V1.tsv |

Times are integer microseconds since 1970-01-01 UTC everywhere (fields ending _us, and the class.csv fields published_utc and
known_at_utc). Levels are the texts 'P0' to 'P3'; rules are 'R1' to 'R11' (with 'R5b', 'R6b').

## Items (NEWS_ITEM_V1 as a dict, made by the adapters)

item_id, source, source_kind (venue, list_diff, policy, desk, calendar), trust (A, B, C), published_us, published_conf, known_at_us,
first_poll_after_start (0 or 1), title, url, symbols (space separated), body_hint, family (FEED, GDELT, CALENDAR), time_rule, and
gdelt_file (crypto, macro or political for GDELT, else ''). READING: the design keeps the political-file guard (only shock words go
above P3) inside the classifier, so the classifier must know the file; gdelt_file is that one extra field. A row in two GDELT files is
one item; its gdelt_file is the first of crypto, macro, political that holds it.

Calendar items also carry: event_id, name, stream (TRADFI or CRYPTO), coin (or MARKET), impact (P1 or P2), status, known_since_us,
release_us, row_type ('alert' = 30 min before, 'release' = at the time).

## news_class.py

- `load_settings(rules_path=None, coins_path=None) -> Settings`; defaults are the files in the home. Settings has rules_sha and coins_sha
  (sha16 of the files), batch_delay_s (D of section 3, never under 900: a smaller value raises ValueError), publisher_lag_s (120),
  p2_per_hour (12), p2_per_coin_6h (2), and is read only from the rules file (no constant in code).
- `KINDS`: the kind words in number order; a row's kind is the index. `KIND_GROUP`: kind word -> NEWS_CODES kind_code (1 security,
  2 listing or delisting, 3 contract, 4 regulation or trade_policy, 5 macro, 6 the rest).
- `CLASS_COLUMNS`: exactly section 5's list, in order.
- `class_name(settings) -> str`: a new rules or coin file gives a new name.
- `Memory(settings)`: the last 6 h of earlier items; `.size()` = items held.
- `classify(item, memory, roster, roster_sha) -> [row]`. roster = the coins of the item's known_at day.
- `run(items, settings, roster_for_day, tail=()) -> [row]`, THE DRIVER: tail items only warm the memory (no rows); items are classified
  in (known_at_us, item_id) order. roster_for_day(yyyymmdd int) -> (coins, roster_sha).
- `history_day(D, items_for_day, settings, roster_for_day, out_root) -> path` of out_root/sealed/day=D/<class_name>/class.csv
  (+ MANIFEST.json). items_for_day(D) -> the items of D; the job loads D-1's last 6 h as the tail. A row's day is its known_at's UTC day.
- `write_class_csv(rows, path)` (whole: tmp, fsync, os.replace) and `read_class_csv(path) -> [row]` (types restored).
- `minute_values(rows, D, coins, settings, calendar_items=(), live=False) -> {code: {coin: [(value, reason)] * 1440}}`. Entry k is the
  value as known at D 00:00 + 60 k s; it counts rows with known_at_us at or before that time ("an item known at 12:00:30 is in the
  12:01 value"). value None = absent, reason a non-empty text. coins holds 'MARKET'. rows may hold earlier days (30 days for coverage).
  With live=True the label codes (NEWS.GL*, NEWS.FL*) are not in the result.
- `LABEL_KNOWN_AFTER_S` = 3600: a label of minute t is written with known_at t + 3600 s and uses only rows known by then.
- `budget(rows, now_us, settings) -> {'live': [line], 'more': [line]}`, a line = the now.json fields of section 5.
- `date_in_text(text) -> release_us or None` (the crypto calendar date rule); `expiry_events(first_day, last_day) -> [calendar item]`
  (CME monthly, Deribit monthly and quarterly); `calendar_json(rows, calendar_items, now_us) -> {'macro': [...], 'crypto': [...]}`.
- `catalog_codes() -> [dict]` with NEWS_CODES_V1's columns (code, unit, clock_s, scope, role, family).

## Rows (class.csv)

READING (story rows): the rules that need 3 sources (R4, R6b by 3 sites, R8's 3 sources in 6 h, R9's 3 sources in 60 min) are judged on
the STORY ROW: one extra row per story and coin, written at the third source's known_at, with spread_min set (on every other row
spread_min is ''). An item's own rows are judged on the item alone. So a story is never counted twice in NEWS.X01 to X03. cluster_id =
the first item's id; n_sources = different sources in the story so far, the item included.

match is 'symbol', 'phrase' or 'none'; quality is 'unique', 'phrase', 'generic' or ''. Coverage (NEWS.X13) counts rows whose match is
symbol, or phrase with quality unique.

READING (title overlap): "title word sets overlap 60 percent or more" is not yet defined as Jaccard or as share of the smaller set. The
tests plant only cases that both readings agree on (4 of 5 words shared joins, 2 of 5 does not). LIVE5 to write the formula into
RULES_NEWS_V2.tsv.

## adapters_v1.py

- `gdelt_items(reader, D, settings) -> [item]`. reader is prod_reader_news_v2 (LAYERS, 23 Oct 08:20:32Z: v1 + url, source, page_title,
  NO_TITLE when empty). The tests use a fake with the shape TEST1 expects: `reader.gdelt(D, stream)` for stream in crypto, macro,
  political, a dict of equal-length arrays t (batch us), id (GKGRECORDID), url, page_title, src (codes into meta['srcs']), bad, dup,
  with meta. When LAYERS lands reader v2 with its own interface sheet, the fake is aligned to it before any result is judged.
  A NO_TITLE row is kept and classified as if its title were empty (the word NO_TITLE never matches anything).
- `macro_items(cal_rows, settings) -> [item]`: cal_rows = dicts with utc_ts (s), event_type, event_name (the MACROCAL columns, as the
  reader's calendar() gives them). High impact (CPI, NFP, FOMC_STMT, FOMC_PRESS, core PCE) gives an alert item and a release item;
  medium (PPI, GDP advance, retail sales, FOMC_MINUTES, Fed chair testimony, ECB, BoJ) a release item only; the rest none.
- `feed_items(rows) -> [item]`: tool 1's items.csv rows (all text) to items, family FEED, time_rule FIRST_SEEN.

## news_class_live.py

`LiveProcess(root, settings, roster_for_day, mode='COLD' | 'WARM', seen_items=())`: `.step(new_items, now_us)` classifies and writes
root/live/day=<D>/seg_<HHMMSS>.jsonl (whole) and root/state/now.json and calendar.json; `.stop()` saves state for WARM; `.seal(D)`
writes root/sealed/day=D/<class_name>/class.csv + MANIFEST.json. COLD gets the feed items already seen (seen_items) and writes no row
twice.

## Additions (TEST1, same day, before any code)

- item_id of a GDELT item = sha256 of the GKGRECORDID text (utf-8), first 16 hex.
- `items_for_day(D)` = the items read from the source files of day D (file day). history_day(D) calls it for D-1 and D, uses the items
  known in [D 00:00 - 6 h, D 00:00) as the tail and writes only rows known in [D 00:00, D+1 00:00). So a 23:45 batch of the D-1 file
  (known 00:00 on D) is a row of D.
- READING (day seam, MUST 3): "D alone equals D-1 and D together" holds with a 6 h tail only if every row is a function of the items of
  the 6 h before it. So a story is the set of items of the last 6 h whose titles overlap the new item's; cluster_id = the earliest of
  them; n_sources = their different sources. A story state kept longer than 6 h breaks the seam; T38 plants that case.
- COINS_NEWS_V1.tsv columns the tests read: coin, phrase, quality (unique, phrase, generic). Every roster coin has at least one row.
- READING (old items): "older than 60 min at first sight" items are never P1 (tested); whether R11 makes them P0 before R7 to R10 is
  for LIVE5 to say (not tested either way).
- Source names the tests plant (tool 1's SOURCES_NEWS_V1 is not written yet; LIVE4 to confirm or rename): binance_cms (Binance
  announcements), binance_futures (S1 list), hyperliquid (S2 meta), coinbase_products (S4), upbit, bybit, okx, kucoin, and for policy
  sites their host names (sec.gov, whitehouse.gov, treasury.gov, ustr.gov, commerce.gov, cftc.gov, federalreserve.gov). List rows have
  the title "<venue> <symbol> <field>: <old> -> <new>" (FEED V2 section 3).
