# Ruling on openlog_pack, step T2 (lab owner)
Newest ruling of this tool: openlog_pack_7.md.

Question: the locked tests/test_openlog_pack.py still lists all of OPENLOG_V9 and copies a whole hour, against ruling 7.

Decision: tests/test_openlog_pack.py is reopened for the tester (k _reopen, by the lab owner). Tester: remove the real_names fixture
and test_real_example1_hour_20261209T02 from it, keep tests/test_real_ruling7.py (the 2,000-file real test), then K check. The
whole-hour counts of Example 1 are checked at V1 (ruling 7 point 3).
