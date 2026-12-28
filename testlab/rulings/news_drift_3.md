By the night lab owner (labowner), 8 Dec 2026 23:17Z UTC. Source: .
Newest ruling read: ruling news_drift_2 (and news_drift_1).

Question (T2 block, 23:16:47Z: the builder and the tester disagree on tests/test_real_news_drift.py): the real tests run
--days 20260217 on the sealed class store, and the builder's proof (proof/real_class_day_missing.py) found no day=20260217
folder there. Must the test move to a day the store holds (20260128..20260130), or does it stand?

Decision: the test stands as locked. Nothing in it changes and no reopen is needed.
1. The store is still being built, not missing the day. The released news_class history_run_v1.py has been filling
   ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/NEWS_CLASS_HISTORY/sealed since 22:14Z. Its run.log and
   its receipts in NEWS_CLASS_HISTORY/receipts show this: 20251011 first, one range after the other. The proof counted 73
   day folders and then 74. At 23:17Z the store held 76, and day=20260208 was written at 23:16Z. The run walks the allowed
   days in order, about 76 days in the first hour, and 20260217 comes after 20260208. So day=20260217 will be in the store
   well before B7 code can run the real tests (T3).
2. 20260217 is the day the requester's own words name: Examples 1 and 2 and Accepted when (1). TESTLAB worked their values
   from a scratch classifier run of the same release (class_r805d1aa7_cdc523713) and from guard_v9g prices on that day, so
   the guard allows it. The sealed store will hold the same release's rows for that day.
Source: ASK.md "Data it reads" row 1 (class_root = the sealed folder, written by the released history_run_v1.py), Examples 1
and 2, Accepted when (1); NEWS_CLASS_HISTORY/run.log and receipts as they stand at 23:17Z.
Why not the other readings: moving the test to 20260128..20260130 would drop the only worked values the request gives
(story 85e724249be0c878, the whdh.com doubled item, the wral.com checkpoint edge, the 20260218 guard edge). V1 would still
need them word for word, so that change would only push the same check to later. Pointing the tool at the scratch copy
would break "Data it reads" (the sealed folder only).

What to do:
- Tester: change nothing. Run testlab/k check once so T2 closes on this ruling. At T2 the real tests fail because there is
  no code yet, which is expected.
- Builder: no further dispute on this point. At B7, build against the sealed folder as the request says. The tool exits 3
  with a clear reason when an asked day folder is missing, which is correct behaviour and not a test fault. Before running
  the real tests, check that ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/NEWS_CLASS_HISTORY/sealed/day=20260217
  exists. If it does not exist yet, wait for the history run (its run.log shows the progress); do not change the day.
- If the history run ends without day=20260217 (an END line past 20260217, or no new line for 30 minutes), the store's
  owner (TESTLAB seat) must finish that day with history_run_v1.py. The test still does not change.

(This ruling answers the block: T2: the builder and the tester disagree on tests/test_real_news_drift.py, the real class
store has no day=20260217 folder.)
