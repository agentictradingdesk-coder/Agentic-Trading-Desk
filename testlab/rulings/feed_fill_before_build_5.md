By the night lab owner (labowner), 8 Dec 2026 16:20Z UTC. Source: 
(). Also :
only money and live trading go to him. This is the same ruling as btc_catch_rate_6 point 3: a rule written for the guard's
minute is read in this tool's own terms.

Question (T2 check at 16:17:20Z and 16:18:41Z): "a tool on real days: a test_real_* test must touch the guard's day edge
(a minute ending at 00:00 belongs to the day before, as guard_v9g.open_numbers returns)". tests/test_real_day_edge_counts
already crosses this tool's real day edge. It reads D's 24 sealed hours, P hour 23 and D+1 hour 00. It counts the ids of D
held only in D+1 hour 00, which is meaning 8. But the test never writes the edge. The keeper looks only for the text
"open_numbers", "86400" or "00:00" in the test_real_ sources (testlab/keeper/keeper.py l.1613), so it does not see the edge.

Decision: this tool reads no guard minute. Its day edge is midnight UTC by trade time T. A row whose T is before
D+1 00:00:00.000 UTC belongs to D, wherever the recorder filed it (meaning 8). A row whose T is at or after 00:00 belongs
to D+1 and is in no CAUGHT row of D. Today's test already uses this edge (in_d = T < d0 + DAY). It must say so, and it
must assert the second half too.
Why the other readings are worse: reading open_numbers to satisfy the scan would read a store this tool never uses.
Keeping the test without the edge named would leave T2 failing for ever.

Second point, so the next step does not block on it: tester3's J1 note (ops/tester3/20261208T160315Z_inbox.md) names this
gap. "Accepted when" says BTCUSDT 16Z ids_after_fill is 702,565, but example 1 says 702,546. Example 1 and ruling
feed_fill_before_build_1 win: ids_binance is the number of distinct zip ids with time in the hour, which is 702,546 on
7 Dec 16Z. 702,565 is the count from before ruling 1 (the aggTrade id range, which ruling 1 set aside). Tests and the
judge use 702,546. Changing ASK.md is the TESTLAB seat's job; no test changes for this.

What to do (tester3, at T2, round 1):
1. In tests/test_feed_fill_before_build.py, in test_real_day_edge_counts, name the edge as "00:00 UTC" (in the docstring
   and in the assert message) and add one real assertion on it: no id of D+1 hour 00 whose T is at or after D+1 00:00 is
   counted in any CAUGHT row of day D. Today's check that the late ids (T in D, held only in D+1 hour 00) count in D stays.
2. No reopen is needed. At T2 round 1 the keeper locks the tests again at each check (keeper.py l.1050-1055), so you may
   edit the file now. Then run testlab/k check once.
3. Do not add a guard read. Do not change any other test.
