# Scope: build_fill_step

## Job
One step in the day's build between the downloads and the feed day that, for a UTC day D, runs cache_every_coin_zip check, then feed_fill_before_build fill and check, and prints one word OK / SHORT / WAIT / LATE / MISSING / FAILED with the children's lines word for word (exit 0 / 0 / 3 / 4 / 1 / 1), and answers `covers D` (COVERED only when U/UNION_D_D.from.txt names R/fill_D/feed), so no day is built from the recorder alone.

## Not its job
- It does not fill: feed_fill_before_build (as registered) fills; this step only calls it, in order, and reads its answer (ASK.md "Not its job").
- It does not download outside the released tools: cache_every_coin_zip and feed_refill (inside the fill) fetch (ASK.md "Not its job").
- It does not repair a day already built (8, 9 Dec and every day from 29 Nov): that is old_day_part_swap and the repair list (ASK.md "Not its job").
- It does not touch the book, HL, aggTrades or topLongShort parts of the feed day: they keep the live feed (ASK.md "Not its job").
- It never writes into FEED/sealed, the marks, lab days or recorder files, and never deletes a union or a state folder (ASK.md "Not its job").
- It does not set a day aside, restart it or decide a case: those are the keeper's fixes and Baker's P5 (ASK.md "Not its job").
- It makes no union, files no feed day job and writes no from.txt: the feed day job and the lab owner's build change do that (DESIGN "Meanings decided", ruling 1).
- It does not wait or loop: each call looks once and returns; the hourly tick calls it again (DESIGN "Meanings decided").
- It never re-reads CAUGHT_<D>.tsv or recomputes the B0 line, the cache answer or the coin set (DESIGN "Never recompute").
- It writes no files of its own: stdout only; the caller appends its lines to the day's LOG.txt (DESIGN "Speed budget").

## Who calls it
The day's build (build_day_v1, filed by daily_day_v10.py, through the hourly tick daily_chain_tick_v2.sh) runs `run D` before the feed day and `covers D` before skipping a feed day; Baker reads its LOG lines and the B0 line (proc_keeper.py check baker P2) to decide build now (OK, SHORT), wait (WAIT), or open a case (LATE, SHORT coin-hours, MISSING, FAILED).
