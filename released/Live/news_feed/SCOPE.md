# SCOPE: Live/news_feed V1.2

## Purpose and user
What did each trusted free source publish, and at what second did we first see it (ARCH_NEWS_FEED_V2 section 1). Users: news_class
(reads the feed through code/news_feed_read.py), LIVE4 (runs and watches it), the owner (installs).

## In scope
- The live feed process, its collectors, its sealer, its reader; one command: check, units, equal, render, read, release, submit.
- V1.2: the same behaviour as V1.1, the code restructured by layer and defined by ARCHITECTURE_TEMPLATE_V1.

## Out of scope
- Judging items (coin, kind, importance, alerts: news_class); prices; GDELT content; any change of behaviour (each is its own edition,
  on the owner's word: ARCHITECTURE.md section 19); installing services (the owner).

## Success means
units PASS and equal PASS (vs LIVE_NEWS_FEED_V1_1) from the install with ISOLATION OK; the service runs from the V1.2 install.
