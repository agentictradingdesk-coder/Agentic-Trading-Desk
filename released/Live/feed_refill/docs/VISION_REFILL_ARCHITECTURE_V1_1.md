# ARCHITECTURE: vision_refill_v1
One file, run_vision_refill_v1.py, around the signed library release_v17_2/feed_v16_refill.py (pin 15699ac599a971e2, loaded by path,
refused if its sha moves). Steps: trade_holes(marks) -> optional seen-time window -> refill_day(holes, D, cache, write_part, opener).
The opener is wrapped: before each daily file's CHECKSUM it waits on team/FEED/stops/RECORDER_STATE.txt (gate_wait_v1), so downloads
never load the live Mac. The library's dec() is wrapped: E-notation numbers (Binance writes 1.174164E7) become plain decimal text by
Decimal (exact), then the signed dec. write_part writes pyarrow zstd to .part then renames (rerun replaces, never doubles).
Refuses any out path inside _feed_ssd or sealed/. rc 0 all read, 3 a file not published yet (rerun), 2 refused, 1 error.
Disk: zips cached on SEAGATE8 volat_archive/binance_vision_trades_um (raw data), parts on WDBLACK research/current/feed_refill.
