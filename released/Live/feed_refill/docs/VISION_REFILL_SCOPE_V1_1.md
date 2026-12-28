# SCOPE: vision_refill_v1 (LIVE4, 27 Oct 2026)
Question: which raw trades did the live recorder miss on day D, and what were they (from Binance's own daily trade file)?
In: one marks file (GAP rows of stream trade) and the Binance daily trade files of D (and D-1 for first-hour gaps).
Out: hour=<HH>.refill.parquet parts (sealed trade columns + feed_known_ns, src vision_refill) and REFILL_REPORT_<D>.json, staged on
WDBLACK research/current/feed_refill. Not in scope: moving parts into sealed/ (a separate reviewed step), aggTrade (needs its own
parser, next version), live refill. Rules: FEED_SCOPE_ARCH_V1_7 s6 raw trade row (vision_missing, vision_late).
