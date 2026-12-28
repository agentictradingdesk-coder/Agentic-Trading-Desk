# Scope: btc_catch_rate

## Job
For one sealed UTC day and hour, print one line that says how many trades of the asked symbol Binance made (aggTrade: sum of l - f + 1 over each aggregate id `a` counted once) and how many the recorder caught in the single-trade stream (unique trade ids `t` inside a kept aggregate's [f, l]), with missed, the percent to one decimal, and whether late files were included (ASK.md "Job", "Output", Design "Steps inside the tool" 6 and "Meanings decided" 1, 2, 4).

## Not its job
- It does not rebuild PRICE or any lab day; that is Baker's price_from_aggtrade (ASK.md "Not its job").
- It does not read bookTicker, depth or any stream other than aggTrade and trade, and says nothing about book gaps (ASK.md "Not its job").
- It writes no file in the recorder's or the lab's folders, nor anywhere: it prints one line (ASK.md "Not its job"; Design "Never recompute").
- It does not judge whether the number is a fault; Scribe does (ASK.md "Not its job").
- It never rebuilds an aggregate or a trade; it counts the ids as the recorder stored them (Design "Never recompute").
- It reads no hour without its SEALED_<day><HH>.ok mark and gives no number for it: it prints "unknown: hour not sealed" and exits non-zero (ASK.md Example 3; Design step 2).
- It does not read the late files (hour=<HH>.late_by_<stamp>.parquet) unless asked with --late; it only counts them in late_files (Design "Meanings decided" 1).
- No symbol, day, hour or path is written in the code; they come as arguments (Design "Steps inside the tool" 1, "Generic").

## Who calls it
Scribe, in the hourly check line "BTC trades caught, last sealed hour", to decide whether to write an incident (an hour below 100% is reported, never called fine) and what to tell the owner (ASK.md "Who uses it and for which decision"). The call is `testlab/.venv_analysis/bin/python -B testlab/tools/btc_catch_rate/src/btc_catch_rate.py --root ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed --symbol BTCUSDT <day> <hour>` (Design "Steps inside the tool" 1).
