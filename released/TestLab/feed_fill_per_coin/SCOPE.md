# Scope: feed_fill_per_coin

## Job
A next edition of feed_fill_before_build that fills day D one coin at a time and writes the same outputs (feed/ trade hours, CAUGHT_<D>.tsv, FILLED_<D>.ok, WAIT_<D>.txt, B0 line, exit codes) with a peak RSS of at most 4 GB.

## Not its job
- It does not change what is filled, the B0 line, the exit codes or the WAIT / LATE rule: only how much is held at once (ASK "Not its job").
- It does not change the fill gate (fill_gate_v1.sh) or the tick: lowering the gate's 50 % test after release is a separate change by testlab (ASK "Not its job", DESIGN meaning 10).
- It does not download: cache_every_coin_zip and feed_refill fetch, as today.
- It never writes into FEED/sealed, lab days or recorder files: it writes only <out-root>/fill_<D>/ (its .work/ included) (DESIGN R12).
- It has no BUILT check: the gate and the tick decide which day it runs on (DESIGN meaning 8).
- It takes no new argument, no coin list and no coin argument: the command line is the parent's (DESIGN step 1, meaning 3).
- It does not recompute what the parent decides (refill rows, sealed rows, the hour of a row, edge rows, pct_after_fill) and never rewrites the 9 Dec reference folder (DESIGN "Never recompute").
- A WAIT is not a case (L-028).

## Who calls it
build_fill_step (build_day_v1, through fill_gate_v1.sh) calls `fill <D> --out-root --feed --refill-tool --settings [--now]` and `check <D> --out-root [--now]` each night, fill and check of the same edition together; Baker reads its LOG and B0 lines in P2 and decides build now / wait / case as in ops/baker/requests/build_fill_step/REQUEST.md.
