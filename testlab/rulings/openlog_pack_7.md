# Ruling on openlog_pack, step T2 (lab owner)
Newest ruling of this tool: openlog_pack_6.md.

Question: the real test lists all of OPENLOG_V9 and copies the 240,137 files of hour 20261209T02, which cannot finish inside the
keeper's 900 s real run; a smaller test seems to drop Example 1's whole-hour counts (ruling 1 point 1).

Decision:
1. No test lists the whole OPENLOG_V9 or copies a whole hour (ruling 1 point 1 already says no test lists it at a keeper step).
2. test_real_* at T2/T3: take the first 2,000 file names of hour 20261209T02 in name order, using os.scandir on the hour's names
   only, with the listing stopping at 2,000. Copy them to the test's tmp folder, pack them with the tool, and check n_files 2000,
   n_rows 2000, bytes_in equal to the sum of their sizes, 0 unreadable, and the 13 columns of ruling 1. The expected values are
   recounted inside the test from the same 2,000 files with pyarrow, a separate read from the tool's.
3. Example 1's whole-hour counts (240137 / 240137 / 1901303061) stay the expected values, and they are checked once at the
   real-days step (V1), in the tool's own real run on hour 20261209T02 with its time measured. They are not checked in a T2/T3 test.
   So the asked example is kept, at the step where its size belongs.
4. Builder and tester: write the test as in points 2 and 3, then K check.
