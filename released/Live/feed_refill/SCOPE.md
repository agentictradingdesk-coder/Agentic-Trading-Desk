# SCOPE: Live/feed_refill V1.2

## Purpose and user
Fills the recorder's trade and aggTrade holes of one UTC day (named by FEED_ROOT/marks/marks_<day>.tsv) from Binance's published daily
files (data.binance.vision), into REFILL_OUT as hour parts plus REFILL_REPORT_<D>.json: rows filled, still open, unfillable (ids Binance
does not publish). Users: LIVE4 (runs one job a day), research (the parts once moved into sealed/), the owner (installs, commits).

## In scope
- The two runners, their layers, one command: check, units, equal, refill, read, release, submit.
- V1.2: the same behaviour as V1.1, the code restructured by layer and defined by ARCHITECTURE_TEMPLATE_V1.

## Out of scope
- The live refill (the recorder), moving parts into sealed/ (a reviewed step), any change of behaviour (its own edition); the data.

## Success means
units PASS and equal PASS (vs LIVE_FEED_REFILL_V1_1) from the install with ISOLATION OK; the next refill runs from the V1.2 install.
