# TOOL_CARD: news_feed (Live) V1.2

Edition: LIVE_NEWS_FEED_V1_3_1 (pages only; code byte-identical to LIVE_NEWS_FEED_V1_3).

**Answers:** what each of 48 free public news sources published, and the second we first saw it (known_at), one row per item, once.
**Does not answer:** what an item means (coin, kind, importance, alerts: news_class); prices; GDELT's content.
**Runs as:** the LaunchAgent com.volat.news_feed (always on). Nobody runs it by hand except `news_feed.sh` for checks and tests.
**Read its output with:** `code/news_feed_read.py`: `follow(NEWS_ROOT, since_us)` for live rows, `day(NEWS_ROOT, YYYYMMDD)` for a
sealed day. Columns: code/CATALOG_V1.tsv (item_id, source, source_kind, trust, published_utc, published_conf, known_at_utc,
first_poll_after_start, title, url, symbols, body_hint).
**Is it healthy:** NEWS_ROOT/health/now.json, written every pass (every --tick 5 s plus the polls' time; a poll waits at most its timeout_s + 5 s): each source GREEN, AMBER (1-2 failed polls) or RED
(3 failed, silent past its bar, a failed list poll) with reasons. Older than 3 minutes = the feed is down.
**Commands:** `bash news_feed.sh check|units|equal|render|read|release|submit <settings> ...` (exit 0 done, 2 refused, 3 failed).
**Limits:** standard library only; at most 100 KB/s; nice 10; the recorder and the live layer come first.
**Add or change something:** `REGISTER.tsv` (one row per task: the files, the functions, the test, what never to do); every file and
field it writes: `DATA_DICTIONARY.tsv`; every subcommand exact: `TOOL.json`. The guard `tests/test_register_v1.py` fails when any of
them names a file, a function or a test that is not there (units runs it).
