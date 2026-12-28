# tree/: other tools' exact copies in Live/news_class (the dev tree's layout; listed in ../VENDOR.tsv, patches in ../PATCHES_V1.json)

| folder | owner | use here |
|---|---|---|
| team/LIVE4/homes/news_feed/code | LIVE4 (news_feed V1.2) | news_feed_read.py (the feed's one reader) and l0_base.py (what it imports) |
| team/LAYERS/tools/news_reader_v3 | LAYERS | prod_reader_news_v3 (the macro calendar and GDELT days) and its test |
| team/LAYERS/tools/news_reader_v2 | LAYERS | the older reader the v3 test compares against |
| testbed/value_audit/code/L0_y52f11/value_audit/code | DB2 (the producers' frozen home) | paths_v1 (the reader imports it; patched), reader v1 (the v3 test) |
| team/LAB3/LAB1 | LAB1 | NEWS_CODES_V1.tsv (TEST1's kit compares the catalog to it) |
| team/RESEARCH/tools/news_class/launchd | LIVE4 | the plist as installed 30 Oct (render keeps every key) and the dev tree's plist |
V1.2: the classifier's own code, tables and tests left this folder for code/ and tests/ (ARCHITECTURE.md D1).
