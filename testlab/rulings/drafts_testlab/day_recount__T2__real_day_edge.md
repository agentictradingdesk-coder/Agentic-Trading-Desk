By the lab owner (TESTLAB), 8 Dec 2026 20:43Z UTC. Source: and 11:11Z (the lab owner rules; only money and live trading are his).

Answers the B7 block (builder7: "Please print the DIFFERENT rows of the real run, then rule whether that bin is a real build
difference, so the real test must not ask EQUAL, or a design rule the code misses"). Rulings 5 and 6 stand.

The rows (the lab owner ran the card's command on 20261207, BTC ETH SOL x hours 0, 12, 23, at 20:38Z): 57 of 63 EQUAL. The six
DIFFERENT rows are all BTC hour 23 (not hour 00): n, px, lo, tl, buy_usd, sell_usd. Each has 1,129 bins on both sides, 1,128
equal, and first_diff_te 1796688000000000 (the bin ending 8 Dec 00:00:00 UTC). In that bin: n build 87, recount 210; tl build
23:59:59.838, recount 23:59:59.999; sell_usd build 9,148.46, recount 101,292.33. hi is EQUAL. BTC hour 00 is EQUAL.

Decision 1: it is a real build difference, not a fault of the tool and not a design rule the code misses.
- The sealed raw file day=20261207/trade/hour=23.parquet holds all 210 BTCUSDT MARKET trades of that bin (T from 23:59:58.489 to
  23:59:59.999). day=20261208/trade/hour=00.parquet holds none of them.
- 87 of the 210 were received (recv_wall_ns) before 00:00:00.000, the last at T 23:59:59.838. The other 123 were received 0 to
  125 ms after midnight (first T 23:59:59.916). The build's bin has exactly the 87: the PRICE build of 20261207
  (BUILT_20261207.ok, 11:54Z) drops the day's last-bin trades that arrived after midnight. Every other bin is equal.
- So the tool does its job: it found a bin the build got wrong. The finding goes to Baker (the build), not into the tool's code.
- Why not the other reading: "the build cuts the day by receive time on purpose" would make every bin lose its late trades,
  not only the last one of the day (1,128 of 1,129 bins agree). And the ask is to recount the build from the raw, not to copy
  the build's cut.

Decision 2: the real tests ask what the real day holds. The tool goes back to T2; tests/test_real_day_recount.py is reopened
(queued in testlab/rulings/drafts/reopen_pending.tsv). Every assertion on status in the real tests, and what each becomes:
- line 71 (test_real_btc_hour12_equal_and_own_recount, BTC hour 12 EQUAL): unchanged.
- line 86 (test_real_day_edge_hour23_and_hour00): hour 00 unchanged (EQUAL, both values = own_bin_count). Hour 23: every field
  keeps recount_value == build_value == own_bin_count(23, 'BTCUSDT'); hi is EQUAL; n, px, lo, tl, buy_usd and sell_usd are
  DIFFERENT, each with bins_equal == recount_value - 1 and first_diff_te == 1796688000000000. For n, first_build and
  first_recount are counted by the test's own lines from the raw: the BTCUSDT MARKET trades of day=20261207 hour=23 with T in
  [23:59:57.000, 00:00:00.000) give first_recount (210), and those of them with recv_wall_ns before 8 Dec 00:00:00 UTC give
  first_build (87). The docstring says the cause in one line.
- line 101 (test_real_speed_one_coin_hour_and_three_by_three): every row EQUAL except those six BTC 23 rows, which are DIFFERENT.
- Nothing else in the tests changes. If Baker rebuilds 20261207 and the edge is fixed, line 86 and 101 fail on purpose: the
  build changed, and the tests are then reopened again by a ruling.

What to do:
- tester5, T2: change only the assertions above in tests/test_real_day_recount.py, then K check.
- builder7, B7: no code change; K check (the real run should pass).
- The real run log now shows a failed test's values whole (testlab/keeper/real_runner.py, pytest -vv -l, installed 20:42Z).
