# SCOPE: guard_compact_log

## Job
A new edition of the day guard (DAY_GUARD_V9G_V1_3, module still named guard_v9g, copied from DAY_GUARD_V9G_V1_2 guard_v9g.py, guard_v8.py and ALLOWED_DAYS.parquet) that changes only what a log line holds and where it goes: one compact JSON line per process header, per first open of each (store, coin, day, via) in that process, per refused open (with d "not allowed" and no date) and per footer, each written with one os.write of at most 1,000 bytes on an O_APPEND|O_CREAT descriptor of LOGD/<program>_<YYYYMMDDTHH>.jsonl shared by every process of the program, while flush() stays callable, writes the footer once per process and returns the current file (all from the ask, Job points 1 to 4).

## Not its job
From the ask, "Not its job" and Job point 4:
- No change to which days are allowed or to any refusal, or to the hooks: all byte for byte as in V1_2.
- No change to any program that imports the guard.
- No packing, moving or deleting of old log files.
- No move of the sequence reader to the released guard: that is the reader's own next edition (its settings file is part of its definition hash).

## Who calls it
From the ask, "Who uses it and for which decision": every lab program that reads a coin-day imports guard_v9g by name, and each protected open (such as G.open_numbers(src, 'BTC', '2025-10-21')) gives at most one line of the log, which answers "which coin-days did this run open, and was anything refused". The log lives on WDBLACK (${DATA_DRIVE}/LAB_DATA/ONE_PLACE/guard_log/OPENLOG_V9).
