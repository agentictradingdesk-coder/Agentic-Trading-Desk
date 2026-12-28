# feed_day_move: scope

## Job
For each finished sealed recorder day in the src set in team.toml [feed_day_move] (a folder day=YYYYMMDD before today UTC whose manifest hours all have their SEALED_*.ok file), copy it to the dest set there, prove the copy is byte-for-byte the same file by file (same file list, same sizes, every manifest sha16 recomputed on the copy, the .ok and MANIFEST.tsv bytes equal), and only then free the Mac copy, leaving a link at the old path so every reader still finds the day, writing one receipt row per day (MOVED, WAIT, REFUSED, SKIPPED or RESTORED) in ops/tidy/receipts/FEEDMOVE_<UTC stamp>.parquet ("move every finished sealed recorder day from the Mac to WDBLACK: copy it, prove the copy is byte-for-byte the same file by file, and only then free the Mac copy, leaving a link at the old path so every reader still finds the day", the ask; parquet receipt, the ask's "Meanings decided").

## Not its job
- Touching feed_v2/live, feed_v2/spill, feed_v2/health, feed_v2/state, feed_v2/marks, feed_v2/logs or any lock file: "the live raw window and the recorder's working files stay where they are" (the ask).
- Moving today's day (UTC) or any day whose hours are not all sealed: such a day is WAIT (the ask, "Not its job" and rule 1).
- Deleting a day anywhere without a verified copy on WDBLACK: "this is raw market data" (the ask).
- Converting, compressing, re-packing or renaming files inside a day: "The copy is the same tree, same names, same bytes" (the ask).
- Starting or stopping the recorder, the sealer or any reader (the ask).
- Cleaning any other folder: "Not a general disk cleaner: one source folder, one destination, set in settings" (the ask).
- Writing a new manifest: "the tool recomputes them only to compare, never writes a new manifest" (the ask, "Never recompute").
- Writing a text document as output: the receipt is parquet, "same columns and types; plus the printed last line for people" (the ask, "Meanings decided").
- Finding where the days of 27 Nov - 5 Dec went: "Not this tool's question; Tidy asks LIVE4" (the ask, "Meanings decided").

## Who calls it
- Tidy, "once a day on its schedule (a new [[inbox.duty]], after the sealer has finished the day before, for example 03:30Z) and by hand for the first run (6 Dec, then 7 Dec)", for the decision "may this day leave the Mac now (yes: move it; no: wait and say why)" (the ask).
- Only Tidy runs it on the real feed; "every other run (tests, the tester) uses a settings file in tmp_path" (the ask, "Meanings decided").
- Readers that keep working through the link, not callers: the Layer 0 daily job (run_day_v48.py), the live watch's recorder_sealed freshness check and feed_avail (the ask).
