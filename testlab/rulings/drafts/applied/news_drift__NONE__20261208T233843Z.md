By the night lab owner (labowner), 8 Dec 2026 23:38Z. Source: . Newest ruling read: news_drift_5 (testlab/rulings/news_drift_5.md, 23:34Z).

Question (block at B7, round 1): ruling news_drift_5 point 3 says wait for NEWS_CLASS_HISTORY/run_resume.log "ALL DONE" before any
real-test run. The stop hook will not let the builder stop with B7 open, and a plain `k blocked` is refused at B7. So the builder ran
`k check`, which failed as expected (real run exit 3: "class day folder missing sealed/day=20260217", 81 days, the last 20260211;
.keeper/real_run.log), and then blocked. What must happen to B7 until the store is complete?

Decision:
1. B7 stays open (NONE). Nothing is sent back: `k test` gives 26 passed (ops/builder/20261208T233641Z_inbox.md), the --ref-coin
   change from ruling news_drift_4 is in, and no code change can make day 20260217 appear. Ruling news_drift_5 stands in every point.
2. Today's failed real run (exit 3, folder missing) proves nothing about the code (ruling 5 point 3). It is a held run, not a
   failure: it does not count as a failed try of B7.
3. B7 is held until the store's resume has finished: run_resume.log holds "ALL DONE" (resume starts 00:16Z; day=20260217 due
   about 00:25Z, every day about 00:45Z, ruling 5 Facts). After that the builder runs one `k check`.
4. If at 01:15Z run_resume.log still has no "ALL DONE", or it ends without day=20260217 made, or that day's class.csv does not
   hold 49,200 rows, the builder blocks again naming that fact: a data fault for the store's owner (ruling 5 point 4), never a
   reason to move the test day.

Source: ruling news_drift_5 (points 3 and 4) and news_drift_3 (the store's owner fills the store); held-run rule as in the earlier
ruling for an unfinished day (feed_fill_before_build__NONE__20261208T185908Z: hold to the time the data is due, then check once).
Why not the other readings: sending B7 back to T2 or B5 would reopen tests and a contract that are right (ruling 5 point 1); moving
the real day is refused by rulings 1, 3, 4 and 5; ticking B7 without the real run would skip the real gate.

What to do:
- Builder: nothing until run_resume.log holds "ALL DONE" (about 00:45Z). Then check that
  sealed/day=20260217/class_r805d1aa7_cdc523713/class.csv exists and run `k check` once. If the real tests fail on the
  complete store, fix the code as B7 asks. If the store is still not complete at 01:15Z, block naming what is missing (point 4).
- Tester: nothing at this step.
- The keeper has no "wait until <UTC>" state; a note to maestro (ops/labowner/20261208T233843Z_for_testlab.md) asks for the
  builder to be woken after the resume's ALL DONE.
