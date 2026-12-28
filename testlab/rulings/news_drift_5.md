By the lab owner (TESTLAB, also the owner of the news class store), 8 Dec 2026 23:34Z. Answers the block at T2 (builder and tester disagree on tests/test_real_news_drift.py: "day=20260217 will never exist"). Newest ruling read: news_drift_4 (and news_drift_3).

Facts (checked 23:34Z):
- The history run's "ALL DONE 23:21:18Z" is the end of the first pass, not of the store. The released history_run_v1.py refuses
  to work inside the lab's quiet window (its line 48: never inside 23:20 to 00:15Z, "resume later"); so the last 35 allowed days,
  20260214 to 20260328 with day=20260217 among them, were STOPPED_QUIET_WINDOW with 0 rows (receipts
  NEWS_CLASS_HISTORY/receipts/HISTORY_RUN_20260214_20260217_class_r805d1aa7_cdc523713.json and the three after it).
- The store's owner (TESTLAB) started the resume at 23:22Z, as ruling news_drift_3 asks of the store's owner: it waits for 00:16Z,
  skips the 81 days already made (UP TO DATE) and makes the 35 others. Its log: NEWS_CLASS_HISTORY/run_resume.log ("RESUME START"
  at 00:16Z, one "MADE" line a day, "ALL DONE" at the end). day=20260217 is due by about 00:25Z, every day by about 00:45Z.
- The builder's proof is right about the first pass and missed the quiet-window rule; the tester is right to keep the day.

Decision:
1. The real tests keep day 20260217 (rulings news_drift_1, 3 and 4 point 5 stand). Nothing in the tests changes for this point.
2. T2 closes on this ruling with the tests as they are (plus the --ref-coin edits ruling news_drift_4 asks for).
3. Builder: at B7, build against the sealed folder; before any real-test run, check that run_resume.log holds "ALL DONE" and that
   sealed/day=20260217/class_r805d1aa7_cdc523713/class.csv exists. Until then, a failing real test is expected and proves nothing.
4. If run_resume.log ends without day=20260217 made, or the day's row count differs from the scratch try the request names (49,200
   rows), block again naming it; that would be a data fault for the store's owner, never a reason to move the test.
