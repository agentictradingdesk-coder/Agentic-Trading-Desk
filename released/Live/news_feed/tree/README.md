# tree/: exact copies of OTHER tools' files used by Live/news_feed (dev tree layout; listed in ../VENDOR.tsv; never edited, H3)

| folder | owner | use here |
|---|---|---|
| _runtime/tools/news_pull | the old news pull (runtime tree) | aggregator.py 41bc350b2e766a8e, loaded as a module by code/l2_collectors.load_agg (sha16 checked); README_PULL.md, its document |
| team/LIVE4/tools/news_feed/launchd | LIVE4 (receipt q_20264055) | the plist as installed on 30 Oct (installed_20261030/), the template render keeps every key of; the plist of V1.0 |

V1.2 (31 Oct 2026): the feed's OWN code is no longer copied here: it lives in ../code/ by layer (ARCHITECTURE.md section 6.1, 9.1), and
this home is its only source. The dev tree's team/LIVE4/tools/news_feed and team/LIVE4/scripts/news are frozen history (V1.1 sources).
