# SCOPE: price (Metric_Production V1.1)

**Answers:** the 3-second price bins of every roster coin of one day (part PRICE), from Binance futures trades as Tardis stores them.

**In scope:** one day a run; the inputs it needs (the trades files of D-1 and D, the week's roster); writing PRICE into a run folder (test)
or into lab days (publish); the maker's receipt (PRICE_DAY_<D>.tsv); the exact rebuild check against lab days.

**Not in scope:** downloading or filling the trades (the daily build's downloads and feed day); any reading built from PRICE; the day after
(D+1 is never read).

**Success:** a run from the install rebuilds a known day's PRICE file for file as lab days holds it, with ISOLATION OK.
