# TOOL_CARD: feed_refill (Live) V1.2

Edition: LIVE_FEED_REFILL_V1_3_1 (pages only; code byte-identical to LIVE_FEED_REFILL_V1_3).

**Answers:** which of the recorder's missing trade and aggTrade ids of one UTC day Binance's daily files hold, and those rows, written as
hour parts with the sealed columns + feed_known_ns.
**Does not answer:** the live refill (the recorder); moving parts into sealed/ (a reviewed step).
**Runs as:** a runner job a day after Binance publishes (from about 08:00Z): `bash feed_refill.sh refill <settings> <YYYYMMDD>` from
`~/volat_release/Live/feed_refill/current`.
**Read its output:** REFILL_OUT/REFILL_REPORT_<D>.json and REFILL_REPORT_AGG_<D>.json (rows, open, unfillable, parts with sha16), the
parts REFILL_OUT/day=<D>/{trade,aggTrade}/hour=<HH>.refill.parquet (columns: code/fr_l0_base.py TRADE_COLS, AGG_COLS).
**Is it done:** rc 0 = every hole read; rc 3 = a daily file not published yet: run the day again later.
**Commands:** `bash feed_refill.sh check|units|equal|refill|read|release|submit <settings> ...` (exit 0 done, 2 refused, 3 failed).
**Limits:** waits on the recorder's gate before every file; never writes inside _feed_ssd or sealed/; checksums before use.
**Add or change something:** `REGISTER.tsv` (one row per task: another stream, the holes rule, a number form, the gate, the pins;
the files, the functions, the test, what never to do); every file and field it writes: `DATA_DICTIONARY.tsv`; every subcommand and
runner exact: `TOOL.json`. The guard `tests/test_register_v1.py` fails when any of them names a file, a function or a test that is
not there (units runs it).
