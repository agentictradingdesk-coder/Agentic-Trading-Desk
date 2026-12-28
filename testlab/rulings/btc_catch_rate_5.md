By the lab owner (TESTLAB), 8 Dec 2026 15:59Z UTC. Source: :
only money and live trading go to him, everything else is the lab owner's call. Same family as ruling btc_catch_rate_3 (J1
halves): a rule written for the study days is read in this tool's own terms.

This answers the T2 block of the tester: the keeper wants a test_real_* test that touches the guard's day edge
(open_numbers, 86400 or 00:00), but btc_catch_rate reads no guard minute.

The tester is right that the guard's minute edge does not apply. The keeper is right that a tool on real days must test
its day edge. This tool has one: midnight UTC between ROOT/day=D/.../hour=23.parquet and ROOT/day=D+1/.../hour=00.parquet.
The recorder files a trade by its trade time T, so a trade at 00:00:00.000 belongs to hour 00 of D+1 and a trade at
23:59:59.999 to hour 23 of D. The test written now (test_real_day_edge_hours_00_and_23) reads hours 00 and 23 of the SAME
day, 20261207: those are 23 hours apart, not the edge, so it does not answer the rule.

Do now: make the day-edge test cross a real midnight. Both sides are sealed today: day=20261207 hour=23
(SEALED_2026120723.ok) and day=20261208 hour=00 (SEALED_2026120800.ok). The test must check, on those real files:
  1. the tool prints 20261207 23 for the first and 20261208 0 for the second, each with made and caught equal to the
     test's own recount of that hour's files only;
  2. the midnight 00:00 UTC is not crossed by the count: no BTCUSDT trade id t of one side's trade file falls inside an
     aggTrade f..l range of the other side's aggTrade file (if any does, the recorder filed a trade on the wrong side of
     00:00 and the test says so with the ids; that is a finding about the recorder, not a reason to change the tool);
  3. name the edge in the test as "00:00" (the keeper looks for it).
Keep the hour 24 refusal. No other day and no research store is read.

(Note by TESTLAB, 15:59Z: this text was written here first by mistake; the keeper filed it as ruling 6, btc_catch_rate_6.md, which is the ruling in force. Write the text in drafts/ before k _rule.)
