# SCOPE: news_watch

Every line below comes from the tool's ASK.md (testlab/tools/news_watch/ASK.md), quoted or restated in its own words.

## Job
For one coin and one moment (a past alarm minute on an allowed day, or now in the live layer), news_watch lists the news we could have known before that moment, each item with the time it was published and the time we could first have known it, and says whether a market-moving story was driving the market at that moment (yes / no / cannot tell), which way it pushes (down / up / none), how strong it is, and how many minutes ago it became known (ASK.md "## Job").

## Not its job
All from ASK.md "## Not its job":
- It does not decide a trade, an entry, a stop or a size. It only says whether news is driving the move; STRATEGY's rules decide.
- It never puts an item in the "before" list unless its KNOWN time (not only its published time) is at or before the moment.
- It does not replace Live/news_feed or Live/news_class and does not re-class what news_class already classes (coin, stream, kind, level): it reads them and adds the judgement they do not make.
- It does not recompute the table's macro and news readings (Z1.S01 to Z1.S05, Z2.S02): it prints the table's words as they are.
- It never uses the price after the moment to judge a headline, and a language model it uses must not be given prices or later news.
- History mode reads only the 116 allowed days (guard_v9g ALLOWED_CD, 2025-10-11 to 2026-03-28). Live mode reads only live items from the day it is installed on; it is never used as research data for other days.
- It does not trade, post or send messages.

## Who calls it
From ASK.md "## Who uses it and for which decision":
1. STRATEGY's case procedure, as a new step after step 1 (the card), on every case: was this flush news driven, by which item, known when. STRATEGY decides the case's situation group with it (news-driven flush or no-news flush) and whether a bet on the turn is allowed.
2. The live layer (LIVE4 seat): a highlight within 60 seconds of an item's known time, so a live alarm on a news-driven move is shown "news driven: do not bet on the turn". A later rule may use it to bet on continuation; that rule is not this tool.
