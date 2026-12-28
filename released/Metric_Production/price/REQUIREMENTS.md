# REQUIREMENTS: price (Metric_Production V1.1)

- python3 3.11 with numpy (on the Mac mini: /Library/Frameworks/Python.framework/Versions/3.11/bin/python3).
- macOS for the memory relief (EDGE2's relief_run_v1 calls libSystem's malloc_zone_pressure_relief; elsewhere it prints NO RELIEF and
  only the watchdog runs); bash, ps, shasum or sha256sum.
- About 2.5 GB of memory a day with the relief (BED's measure); about 60 MB written a day.
