# REQUIREMENTS: Live/feed V1.5 (V1.0 30 Oct)

- macOS (launchd plists; the recorder is a LaunchDaemon). The code and tests also run on Linux; render's plists are macOS only.
- Python 3.11 (the Mac's /Library/Frameworks/Python.framework/Versions/3.11: 3.11.3 on 30 Oct) with:
  - numpy (2.4.6 on the Mac, J20264059) and pyarrow (25.0.0) for the recorder, HL, the lane and the read tests;
  - pytest for the gate V4 tests and the structure guards (tests/test_structure_v1.py); certifi if the system's CA bundle is not found (HTTPS to Binance);
  - nothing else outside the standard library (the recorder's websocket client is its own code: feed_v2_wsreader.py).
- lz4 (the node lane: /opt/homebrew/bin/lz4 or LZ4_BIN), iostat (the gatekeeper's CPU idle sample), sntp (clock checks).
- bash, shasum or sha256sum.
- Network to Binance USD-M futures (fstream / fapi) and Hyperliquid for the recorders; none for check, units or render.
- Disk: FEED_ROOT on a fast internal drive (the recorder writes ~1-3 GB an hour); AVAIL_TMP on the scratch disk.
