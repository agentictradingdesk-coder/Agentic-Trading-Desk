# SCOPE: Live/news_class V1.2

## Purpose and user
For each news item, at the second we first knew it: which of our coins (or the market) is it about, what kind of event, how loud (P1
alert, P2 mark, P3/P0 quiet); one code for live and history (ARCH_NEWS_CLASS_V2). Users: the UI (now.json, calendar.json), LIVE4 (runs
and watches it), LAB1 and LIVE5 (class.csv, NEWS.COIN), the owner (installs, reads the alerts in the UI).

## In scope
- The live process, the history job, the research values, the gold draw; one command: check, units, equal, render, read, release, submit.
- V1.2: the same behaviour as V1.1, the code restructured by layer and defined by ARCHITECTURE_TEMPLATE_V1.

## Out of scope
- Fetching news (news_feed), prices, the UI's sounds and tabs, the rules' content (LIVE5's rule files); any change of behaviour (each is
  its own edition, on the owner's word: ARCHITECTURE.md section 19); installing services (the owner).

## Success means
units PASS and equal PASS (vs LIVE_NEWS_CLASS_V1_1) from the install with ISOLATION OK; the service runs from the V1.2 install.
