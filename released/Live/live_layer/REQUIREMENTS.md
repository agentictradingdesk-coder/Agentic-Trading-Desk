# REQUIREMENTS: Live/live_layer V1.0

- macOS for the service plist (LaunchAgent); the code and tests also run on Linux.
- Python 3.11 (the Mac's /Library/Frameworks/Python.framework/Versions/3.11) with numpy and pyarrow; pandas (with dateutil, pytz, six)
  only for code/test_livelayer_v1_a1_v3_vs_producer.py (the A1 producer it compares against imports pandas). OMP_NUM_THREADS=1.
- bash, shasum or sha256sum.
- RAM: the shadow runs at about 2 GB RSS on 30 Oct (ps, J20264055); ram_alarm_mb 2048 in its settings. 6 Nov (J20270232): footprint
  2,675 MB after 4 days (V1.4 frees the follower's old hours: ARCHITECTURE.md V1.4 14.V4).
- V1.4: polars (the band table child: EDGE1's levels_bin_v2.summarize_fast); the Mac's 3.11 has polars 2.0.0, pyarrow 25.0.0 (J20270232).
- The recorder (Live/feed) running on the same machine, writing FEED_ROOT.
