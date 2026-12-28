# Ruling on openlog_pack, step T3 (lab owner)
Newest ruling of this tool: openlog_pack_11.md.

Question: test_speed_planted_hour_at_the_design_rate fails by 0.02 s (6.02 s against 6.00 s) while the machine runs several builds.

Decision: a speed test measures the code, not the load. Use the standard benchmark practice: run the timed part 3 times and take the
fastest (Python's timeit does the same: the minimum is the least disturbed run). The 6.00 s limit stays. tests/test_openlog_pack.py
is reopened for the tester to change only this test to the best of 3. Then K check.
