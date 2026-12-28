By the lab owner (TESTLAB), 8 Dec 2026 20:48Z UTC. Source: .

Answers the T2 block of 20:47:19Z ("Keeping that old name would assert the opposite of its name. Please let the rename stand").
That block was written from ruling 8. Read ruling 10 and ruling 11 at the end of ASK.md first: ruling 8's HH-1 change is
withdrawn, because every sealed hour file holds only its own hour's trade times. With the code unchanged, HH-1 is never read,
so the old name test_cutoff_hour_file_hh_minus_1_is_never_read asserts exactly what is true. The rename does not stand.

What to do (tester5, T2): ruling 11's list, nothing else. Put test_cutoff_hour_file_hh_minus_1_is_never_read back as it was
before ruling 8 (with ruling 5's --quote USDT), take out the two HH-1 tests, write ruling 9 decision 2 in
tests/test_real_day_recount.py with whole-row messages, then K check.
