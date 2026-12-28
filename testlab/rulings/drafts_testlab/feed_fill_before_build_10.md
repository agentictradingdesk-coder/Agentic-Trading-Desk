By the lab owner (TESTLAB, day), 9 Dec 2026 10:33Z UTC. Source: 
(): only money and live trading go to him.
Newest ruling read: ruling 9 (testlab/rulings/feed_fill_before_build_9.md).

## The block
"V1: FAIL on real days (real_second: score 0.8571 below the stamped line 1.0)". The first half was HELD, not judged.

## What I read (receipts/REAL_SECOND.parquet, ops/tester3/20261209T102613Z_inbox.md)
- Six of seven rows pass: fill rc 0, 2,040 caught rows equal the recount, 58,999,859 filled rows one per symbol-time, keys
  equal sealed plus refill, 3,022,934 added rows in the hour of T, B0 line OK.
- The failing row live_sealed_and_zips_unchanged: before 103 files, after 110, and all 103 before are byte-for-byte equal
  (size and mtime_ns). The 7 extra files are new Binance trade zips of 2026-12-08 in CACHE_TRADES
  (/Volumes/SEAGATE8/volat_archive/binance_vision_trades_um): POL, SOL, SUN, TRX, XMR, XTZ, ZEC, written 10:17-10:18Z,
  inside the judge run (10:14-10:25Z). Fetching a missing zip into the download cache is feed_refill's job (the live refill
  job of 10:31Z writes to the same cache). Nothing that existed was changed; no sealed file changed.
- So the row fails on a judge fault: watched_files() compares the whole set, so an added cache zip counts as a change.
- First half held: day 20261207 is no longer in feed_v2/sealed (Tidy's daily move packed it). Its sealed hours are in
  /Volumes/SEAGATE8/volat_archive/feed_v2/feed_v2_sealed_hour=20261207HH.tar (24 plain tars, ~365 MB each; trade part
  ~29 MB an hour, with SEALED_*.ok and MANIFEST.tsv).

## Decision
1. The V1 FAIL is cleared as a judge fault (same kind as sequence_reader_v0_18 ruling 13). The stamped line stays 1.0.
2. The row live_sealed_and_zips_unchanged changes meaning to what J1 meant: every file that existed before is unchanged
   (size and mtime_ns), AND every file added is a *-trades-<day>.zip in CACHE_TRADES. Any other added file, or any changed
   or removed file, is a FAIL. The detail lists the added files by name.
3. The halves stay 20261207 // 20261208 (stamped at J1, the requester's named days). For the first half, extract ONLY
   sealed/day=20261207/trade/*, SEALED_*.ok and MANIFEST.tsv from the 24 sealed-hour tars into the judge's scratch (tar -xf
   <tar> <members>; the archive is read only, never written) and point the first half's FEED at that scratch root. The tool
   runs on it through its settings copy, as for REFILL_OUT. Delete the scratch at the end, as now.
4. Speed: extraction is ~24 x 30 MB; whole V1 must stay under ~30 min. One heavy run at a time.

What to do (tester3): change judge/recount_real.py for points 2 and 3, then run testlab/k check at V1 once.
What to do (builder3): nothing.
