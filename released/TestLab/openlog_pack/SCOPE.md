# Scope: openlog_pack

## Job
For each finished UTC hour of the day guard's open log OPENLOG_V9 whose end is at least MIN_AGE_H (2) hours old, it packs every row of the hour's small parquet files into one parquet per hour with src_file, src_bytes and src_sha256 added, writes the same files byte for byte into one zstd tar per hour, verifies from disk that rows, names, sizes and sha256 all match, and only then moves the originals aside and writes one ledger row per hour (PACKED, WAIT, REFUSED or FAIL).

## Not its job
- It never changes guard_v9g.py (stamped) and never changes what the guard logs.
- It never deletes anything: originals leave OPENLOG_V9 only after the verified tar holds them byte for byte (sha256 per member); the tar goes to TAR_DIR, which Tidy's settings set.
- It never touches the current hour or any hour whose end is less than 2 hours ago (ruling 1: age counted from the hour's end); such hours are WAIT, nothing written, nothing moved.
- It never packs any folder other than OPENLOG_V9: any other LOG_DIR is REFUSED.
- It never re-judges or re-masks the guard's rows: all 13 columns are copied as stored.
- It never moves anything for an hour whose verification fails (an unreadable file, a count, name, size or sha256 that differs): that hour is FAIL.
- It does not read the packs back for audits; readers (gate_v3f, keeper, Archie) read the hour pack themselves.

## Who calls it
Tidy (disk), hourly for the newest finished hour and once for the backlog of 7-9 Dec, to keep WDBLACK above its free-space target. Any audit that needs an old run's rows (gate_v3f read-back, the keeper, Archie) reads the hour pack it writes, by run_id or program, instead of the small files.
