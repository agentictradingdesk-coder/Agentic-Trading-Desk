# INTERFACE_NEWS_FEED_V1: what the tests of tool 1 call (TEST1, 23 Oct 2026, PAPER)

Tests written from ARCH_NEWS_FEED_V2 04636f0807a4b7f9 (sections 1 to 8) before any code. The design names the parts (collectors,
list diffs, segments, sealer, health, reader) but not their calls, so this sheet fixes the names the tests use. The builder (BUILD2)
asks TEST1 on hb/TEST1 for any other name or shape; the sheet then gets a V2. READING = a point the design leaves open; LIVE5 or LIVE4
to confirm.

## Files in the home (team/LIVE4/tools/news_feed/)

news_feed.py (the process core), collectors_v1.py (the new collectors), news_feed_read.py (the reader), SOURCES_NEWS_V1.tsv (the source
list), CATALOG_V1.tsv (file kinds and columns). The tests never touch the network: every collector is injected.

## news_feed.py

- `ITEM_COLUMNS`: the NEWS_ITEM_V1 columns in the design's order (section 5).
- `canonical_link(url) -> str`: host lower-cased, utm_*, ref and fbclid dropped, trailing slash dropped (section 4).
- `item_id(source, link, title, published_utc_text) -> sha16`: sha16(source + canonical link); with no link sha16(source + folded title +
  published) (section 4). sha16 = first 16 hex of sha256 of the utf-8 text.
- `load_sources(path=None) -> [dict]`: rows of SOURCES_NEWS_V1.tsv with at least name, kind (venue, list_diff, policy, desk), trust (A, B,
  C), poll_s, big (1 for S1, S2, S4: skipped while the gate reads PAUSE), silence_s.
- `Feed(root, sources, collectors, gate_path, clock)`: one process start. collectors = {name: callable(now_us) -> rows}; a collector
  raises to say the poll failed. clock() -> now in microseconds (the tests' fake clock; the process passes the real one).
  Row shapes a collector returns:
  - announcement and desk sources: a list of dicts {published (ISO text or ''), title, link, time_conf (PUBLISHER, DATE_ONLY, NONE),
    symbols ('' or space separated), summary ('' or text)};
  - list sources (kind list_diff): a dict {symbol: {field: value}} of the whole list.
  At construction the Feed reads back the ids of the last 14 days (sealed and live) under root.
- `Feed.tick() -> int`: polls every due source once (due = never polled in this process, or poll_s elapsed by clock()); returns the
  number of new rows written. known_at of a row = clock() read when the collector returned (never the published time).
- `Feed.stop()`.
- Files under root: live/day=<D>/seg_<HHMMSS>.jsonl (one JSON object a line, the ITEM_COLUMNS keys), written whole (tmp, fsync,
  os.replace), only when a pass found rows; state/lists/<source>.json (whole); health/now.json (whole, every tick);
  health/day=<D>/health_<HH>.json (whole). D is the UTC day of known_at.
- health/now.json: {"written_utc": us, "clock_offset_ms": number or null, "sources": {name: {"status": GREEN|AMBER|RED, "reasons": [...],
  "last_poll_utc", "last_new_utc", "errors", "polls_skipped_gate", "old"}}}.
- `seal(root, D, code_sha='') -> path` of root/sealed/day=D/items.csv (+ MANIFEST.json with rows and sha16 of items.csv): the day's
  segment rows in (known_at_utc, item_id) order; raises SealError, and writes nothing, when the rows read back differ from the segments.
- `catalog() -> [dict(file, column, unit, meaning)]`; CATALOG_V1.tsv in the home equals it.

## news_feed_read.py

- `day(root, D) -> [row]`: the sealed items.csv rows of D (text values as written).
- `follow(root, since_us=0) -> [row]`: the live segment rows with known_at_utc > since_us, in (known_at_utc, item_id) order. A segment
  that does not load whole (a cut line, a bad JSON) is never adopted: it is moved aside (mv, never rm) to root/aside/ and named.

## READINGS

1. Time fields in items.csv (published_utc, known_at_utc) are integer microseconds UTC as text; published_utc is '' when the source gives
   no time (published_conf NONE). Tool 2's INTERFACE uses the same.
2. A list row's title is "<source> <symbol> <field>: <old> -> <new>"; a new symbol gives one row with field 'listed' and old 'none'; a
   symbol gone gives one row with field 'listed' and new 'none'. trust A, source_kind list_diff, symbols = the symbol.
3. first_poll_after_start = 1 on every row of a source's first successful poll after the Feed was constructed, 0 after.
4. Health bars: AMBER after 1 failed poll; RED after 3 failed polls in a row or when silent past silence_s (no new row); a list source
   is RED after any failed poll; GREEN again after a good poll. A gate-skipped poll is counted, never a failure.
5. An OLD item (published more than 14 days before known_at) is counted in health ('old') and not written.
