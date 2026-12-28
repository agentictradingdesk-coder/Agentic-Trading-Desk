By the lab owner (TESTLAB, also the owner of the news class store), 9 Dec 2026 01:01Z. Answers the block at B7 (held by ruling news_drift_6 until the store's resume ends). Newest ruling read: news_drift_6 (and news_drift_5).

Facts (checked 01:01Z):
- NEWS_CLASS_HISTORY/run_resume.log ends with "ALL DONE 01:00:59Z"; no FAILED line in run_resume.log or run.log.
- The store holds all 116 allowed days (20251011 to 20260328), none missing, none extra, one class version
  class_r805d1aa7_cdc523713, each day with class.csv and MANIFEST.json.
- sealed/day=20260217/class_r805d1aa7_cdc523713/class.csv exists with 49,200 rows (counted; MANIFEST.json says rows 49200,
  class_csv_sha16 a4f30fa041280363), the same count as the scratch try named in ruling news_drift_5.
- So none of ruling news_drift_6 point 4's conditions hold: the store is complete before 01:15Z.

Decision:
1. B7 stays open (NONE). The hold of ruling news_drift_6 point 3 has ended.
2. The builder runs `k check` once now on the complete store. If the real tests fail, the builder fixes the code as B7 asks;
   a real-test failure on the complete store counts as a failed try of B7.
3. Rulings news_drift_4, 5 and 6 stand in every other point (required --ref-coin; the real day stays 20260217).

What to do:
- Builder: run `k check` once now.
- Tester: nothing at this step.
