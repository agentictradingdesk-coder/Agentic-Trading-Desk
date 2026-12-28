By the lab owner (TESTLAB), 8 Dec 2026 21:32Z UTC. Source: and 11:11Z (the lab runs on its own).

Follows ruling 3 (testlab/rulings/news_watch_3.md, the night lab owner, 21:25Z), which stands. No block is open; this answers
the V1 run of 21:31:28Z (.keeper/v1_run.json): both halves gave no result, because the tool stopped with a traceback, exit 1,
"ArrowInvalid: In CSV column #26: CSV conversion error to string: invalid UTF8 data" (ETH_5 first half, BTC_810 second half).
No FAIL was set: the judge wrote no parquet, as ruling 3 point 3 says.

What was found (TESTLAB, 21:3xZ, the tool's own GKG_URL and read options, scratch probe): GDELT file 20260327050000 has 1017
lines; line 673 holds one byte that is not UTF-8, 0xF1 (a Latin-1 n with tilde) in a page title in column 26 (the extras):
"fraud-suspect-nabbed-in-las-pi\xf1as</PAGE_". That one byte stops the whole day: gkg_fetch_day reads every column as
pa.string(), pyarrow refuses the file, and the error is not caught, so it is neither written nor mapped to exit 3. The same
error stopped TESTLAB's fetch of 20251119 at 21:30:24Z. 20260217 has no such byte and was fetched whole (987 rows,
136 s, now in GKG_ARCHIVE).

Decision:
1. A GKG line with bytes that are not UTF-8 is kept, with each bad byte replaced by U+FFFD. Read the GKG_USE columns as
   bytes (pa.binary()) and decode each value with .decode("utf-8", "replace"). Valid UTF-8 text is unchanged byte for byte.
   Why not skip the line: it may be a crypto item, and only one byte is wrong. Why not read the file as Latin-1: that would
   change every valid multi-byte character in all the other lines.
2. Any other GKG file that cannot be opened or parsed (a bad zip, a CSV error) ends as Unreadable, exit 3, nothing written,
   with the file's URL in the message. Never a traceback. The live stores (read_store) are not changed by this ruling.

What to do:
- tester (T2): one new test file (no locked file changes). Serve planted GKG zips through a replaced urlopen: (a) a day where
  one kept crypto line has 0xF1 in its PAGE_TITLE: the day file is written, that row's title holds U+FFFD where the byte
  was, every other row equals the same file without the bad byte; (b) a batch whose zip is not a zip: exit 3, the message
  names its URL, no day file and no .part file left. Then K check.
- builder (B7): in gkg_fetch_day, decision 1 and decision 2. Then K check.
- V1 runs again after T3; the runner fetches 20260327, 20251119 and the other days the judge needs with the fixed code.
