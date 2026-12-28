# ARCHITECTURE: feed_day (Daily_Build V1.0)

```
feed_day.sh run <S> <D> [test|publish] [COINS]        settings -> PYTHON FEED FU TU WORK ROSTERS TMP OUT FORBID
   | root = FU (publish) or OUT/<run>/fu (test); work = WORK/feedday_<D>_... or OUT/<run>/work
   | receipt UNION_<D>_<D>.tsv there? -> DONE (0)            the week's roster, 24 sealed hours? else REFUSED (6)
   | units: feedunion_v2, feedpack_hl_v1, feedbook_v1 (red -> 4); feedagg_v2, feedmetrics_v1 selftests (red -> that part not made)
   | history: D-1..D-3 from TU (links), unless a feed day of theirs is in the root
   | coins_of(FEED, D) [ & COINS ] -> 4 groups  ->  feedbook_v1 x4 (&)  |  feedagg_v2 (&) -> root/aggtrades_um  |  feedpack_hl_v1 -> work/hl
   | wait; feedmetrics_v1 -> root/feed_metrics
   | feedunion_v2 --book <groups> --hl work/hl --derivative --home-code HC --roster <the week's> -> root/{binance-futures,hyperliquid}, receipt last
   v
RESULT.txt: the units, HISTORY, COINS, BOOKk rc, HL, AGG, METRICS, CHUNKS, FEEDUNION, DAY FILES, ISOLATION, RUN <D> DONE
```

- Code: `tree/team/LAYERS/tools/*` (the six tools and the converter) and the readers in `tree/testbed/value_audit/code/L0_y52f11/value_audit/code`
  (HC) and `tree/team/PRODUCERS/code/readers` (the agg reader, its selftest only), at their dev-tree places: the tools find their siblings by
  their own paths, so no copy is patched.
- The copies' defaults that name a dev tree are never reached: feed_day.sh sets L0_HOME_CODE (HC), CONV2_READER_DIR (a folder inside this
  home that does not exist: the converter's feed reader is never loaded), VOLAT_FOR and VOLAT_REPO_FOR (this home's tree), VOLAT_STORE and
  VOLAT_PACKS (two folders in the run folder that must never appear: the run fails with 3 if a reader made one).
- Isolation: `bin/isolation/sitecustomize.py` (the home kit) logs any file a Python step opens under FORBID outside this home and the named
  data (FEED, FU, TU, WORK, ROSTERS, TMP, OUT); a run ends ISOLATION OK or FAILED. The recorder's root sits under the dev tree: data, named.
- One question, one home (research-tool-design H16): the feed day only. The nightly's job text waits for the 24th sealed hour, calls this
  tool's `current` with `publish`, and writes the board line; layer 0 then reads FU.
