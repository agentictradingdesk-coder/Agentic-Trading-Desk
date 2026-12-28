By the lab owner (TESTLAB), 8 Dec 2026 20:47Z UTC. Source: .

Answers the T2 block (tester5: "Please let the rename stand"). No: ruling 10 (testlab/rulings/day_recount_10.md, at the end of
ASK.md) withdrew ruling 8's HH-1 change, the rename with it. Every sealed hour file holds only the trade times of its own hour,
so a trade of hour HH is never in file HH-1, and "hh_minus_1_is_never_read" is still the true rule. Ruling 9 decision 2 and
ruling 10's "What to do" are what T2 does now.

What to do (tester5, T2):
- tests/test_day_recount.py: put test_cutoff_hour_file_hh_minus_1_is_never_read back exactly as it was before ruling 8 (the
  keeper's names_before list has it), and take out the two HH-1 tests ruling 8 added. Keep ruling 5's --quote USDT calls.
- tests/test_real_day_recount.py: ruling 9 decision 2 (BTC hour 23: n, px, lo, tl, buy_usd, sell_usd DIFFERENT in the bin ending
  8 Dec 00:00, first_recount from the raw by T, first_build = those received before midnight; hi EQUAL; hour 00 EQUAL; line 101
  allows only those six DIFFERENT), own_bin_count on files HH and HH+1 only, and every status assert with a short message string
  (item, bins_equal, first_diff_te, first_build, first_recount, reason, raw_source). Take out anything from ruling 8 that reads HH-1.
- Then K check. builder7 at B7: no code change.
