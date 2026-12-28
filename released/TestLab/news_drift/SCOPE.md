# SCOPE: news_drift

Every line below comes from the tool's ASK.md (testlab/tools/news_drift/ASK.md), quoted or restated in its own words.

## Job
For every news story on our five coins or on the whole market, news_drift measures how far each coin kept moving over the next 1, 4 and 24 hours after the moment we could first have read it, by kind of story, by how widely it had spread and by whether the coin was already moving, and says whether that move beats 3 times the cost in both halves against two controls (ASK.md "## Job").

## Not its job
All from ASK.md "## Not its job":
- It does not label headlines again: coin, kind, level, stream and stories are news_class's, read as stored. A language-model label is a later version and needs the owner's yes (it costs money).
- It does not warn anyone live and does not touch news_watch or the live layer. Showing its answer live is a later step with its own request.
- It does not trade, choose entries or exits, or say what to buy.
- It never reads a day outside guard_v9g ALLOWED_CD or on or after 2026-06-01, and never fills a horizon it cannot measure.
- It does not judge the biggest falls; it lists what news was known before them and what its own table said (a description, not a test).

## Who calls it
From ASK.md "## Who uses it and for which decision":
1. STRATEGY (Sleuth), in the news step of every case: was the story known before the move of a kind that keeps moving prices, and for how long.
2. TESTLAB, which reports the table to the owner; he decides whether news earns a live warning, and whether a faster paid feed is worth its money.
