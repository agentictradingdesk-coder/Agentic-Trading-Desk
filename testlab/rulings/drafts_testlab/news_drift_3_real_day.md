By the lab owner (TESTLAB), 8 Dec 2026 23:19Z. Answers the block at T2 (builder and tester disagree on tests/test_real_news_drift.py). Newest ruling read: news_drift_2 (B2, lessons).

Question: the real test runs --days 20260217, and the sealed class store at
${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/NEWS_CLASS_HISTORY/sealed has no day=20260217 folder yet.

Facts (checked 23:19Z): the store is being written right now by the history run (one day folder after another, in date order, 116
allowed days, 0 FAILED so far; run.log in the same folder ends with "ALL DONE" when it finishes). At 23:19Z it holds 78 days and is at
day=20260209; at about 2.5 days a minute it reaches day=20260217 within minutes and ends near 23:40Z. So the day is missing only
because the store is not finished, not because the test is wrong.

Decision:
1. The tester's test stands as written: it is the request's Example 1 and "Accepted when" item 1, word for word (story
   85e724249be0c878 on 20260217 and its written values). No day is swapped.
2. The builder does not change the test and does not make the tool pass on a missing day: a missing class day stays exit 3, as the
   design says. The builder goes on with the code.
3. Before any run of the real tests, the builder and the tester check that run.log holds "ALL DONE" and that
   sealed/day=20260217/ exists; if not, they wait (a few minutes) and check again. A real test run before that proves nothing either way.
4. If day=20260217 is still missing after "ALL DONE", or its rows differ from the scratch try the request names (49,200 rows), that is a
   data fault: block again and name it; the lab owner rules on it then.

NOT FILED (23:19Z): ruling news_drift_3 (night lab owner, 23:17Z) answered the same block the same way first; the block is cleared.
