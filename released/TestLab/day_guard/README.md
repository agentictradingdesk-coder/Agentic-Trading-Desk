# day_guard, edition DAY_GUARD_V9G_V1_1

The lab's day guard: every read of the big table (ONE_PLACE/TABLE), the numbers store and the 3-second prices goes through it, so a
study can only read the allowed days (116 days, 580 coin-days, ALLOWED_DAYS.parquet sha16 8e1dfb3b42cdd117) and every open is
logged with its run id. Import it from here, never from a work folder.

    import sys; sys.path.insert(0, '${HOME_DIR}/volat_release/TestLab/day_guard/current/src')
    import guard_v9g as G

What is in src: guard_v9g.py and guard_v8.py (byte for byte the stamped programs of MODEL1/tool_v4, 7 Dec), ALLOWED_DAYS.parquet,
and OPENLOG_V9, a link to the open log ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/guard_log/OPENLOG_V9 (moved out of MODEL1 9 Dec 11:49Z).
Main calls: ALLOWED_CD, COINS, open_table(coin, day, layer, columns), open_numbers(path, coin, day, columns), open_numbers_meta,
prices(coin, t_from, t_to), meta_files(); a refused read raises NotAllowedDay, RawAllDays, Superseded or NotMetadata.
absent-feature: metadata_cache and open_cache of the old MODEL1 cache stores (EV9, EV9P17, NONUM_*) are not included (those stores
stay in MODEL1); the gate programs (gate_v3*) are not included.

## How to change
Never edit this folder. A change is a new edition: copy the edition, change it, run tests/test_same_as_model1.py (or a new test that
says what changed), install it read-only beside this one, move `current`, add a CHANGELOG line and the AGENTS.md row, and run
release_index_v1.py check --tool TestLab/day_guard. The guard programs are stamped: a new guard is a new file name (guard_v9h).
