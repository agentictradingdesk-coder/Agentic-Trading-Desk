"""fa_l1_settings.py (Live/feed V1.7, LIVE4 helper 31 Oct 2026; layer L1, FEED-A): the twin's own options. The recorder's settings file
is the signed one, unchanged (the signed loader refuses an unknown key), so the twin's options are arguments of the entry, read by
fa_l5_recorder.twin_main exactly as V1.6's feed_v17_2_main.main read them: --fill-ceil N (N in FILL_CEIL_LO..FILL_CEIL_HI, 75 % of
Binance's 2,400 a minute at most; absent = the signed ceiling, weight_ceil) and --no-kline-fill. The bounds were the literals 1300 and
1800 of that main (named once here; the same values, tests/fa/verbatim_v1.py)."""

FILL_CEIL_LO, FILL_CEIL_HI = 1300, 1800
