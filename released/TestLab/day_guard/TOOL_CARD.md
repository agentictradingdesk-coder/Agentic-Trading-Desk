# Tool card: day_guard DAY_GUARD_V9G_V1_1
- What: the allowed-days guard for the big table, the numbers store and prices; logs every open (run id) to OPENLOG_V9.
- Command: import guard_v9g from ${HOME_DIR}/volat_release/TestLab/day_guard/current/src (one guard per process).
- Inputs: ALLOWED_DAYS.parquet (in src, sha16 8e1dfb3b42cdd117); TABLE, numbers, PX_ files as stored.
- Outputs: the rows asked for, or a refusal; one open-log parquet per process in guard_log/OPENLOG_V9.
- Refusals: a day or coin-day not allowed (NotAllowedDay), a raw read of the numbers store or PX_ (RawAllDays), a withdrawn store
  (Superseded), a numbers metadata file that is not metadata (NotMetadata).
- Tests: tests/test_same_as_model1.py: the same answers as the MODEL1 copy on real data, PASS (proof/). The full stamped suite
  (guard_v9g_tests.py) needs the MODEL1 gate set and stays there.
- Owner: the lab (TESTLAB). Edition DAY_GUARD_V9G_V1_1.
