# Ruling on openlog_pack, step T2 (lab owner)
Newest ruling of this tool: openlog_pack_8.md.

Question: the reopen check treats tests/test_real_ruling7.py as a new test file, which must fail on the old code; it cannot,
because rulings 7 and 8 change only how the real test reads, not the contract.

Decision: keep the change inside the reopened file. Tester:
1. Move test_real_ruling7_first_2000_files_of_20261209T02 into tests/test_openlog_pack.py, unchanged.
2. Delete tests/test_real_ruling7.py (the twin goes to the tool's scratch folder).
3. Keep every test name that was there at the reopen; test_real_example1_hour_20261209T02 now packs the 2,000-file slice as ruling 7
   point 2 says.
Then no file is added, no test is dropped, and the reopened file is locked again by K check. The whole-hour counts are checked at V1
(ruling 7 point 3).
