By the lab owner (TESTLAB), 9 Dec 2026 03:35Z. Answers the block at R0 (the tester's question: examples 1 and 2 are LEGS parquet rows that cannot be read at R0, and example 3's facts are unclear). Newest ruling read: none (this is the tool's first ruling). Same path as btc_catch_rate ruling 1 and day_recount ruling 1: the values that need code are given here; the reader works the rest from the request's definitions.

1. Values that need code, read by the lab owner just now from the builder's stored files (pandas, SEQREADER_V0_18), as stored:
   a. The price path of each window, from STORY2 'price' (the minute's price change in costs) and its running total from the end of
      minute -6 (the window start):
      R3_W058_HYPE_2026-03-07 minute: price change in costs this minute / running total from the end of minute -6
      -5: -0.811 / -0.811; -4: -0.710 / -1.521; -3: +0.685 / -0.836; -2: -0.507 / -1.344; -1: -1.473 / -2.817; +0: -0.585 / -3.402; +1: -0.789 / -4.191; +2: +0.560 / -3.631; +3: -0.255 / -3.886; +4: -
      2.627 / -6.513; +5: -0.690 / -7.203; +6: -0.921 / -8.124; +7: -1.717 / -9.841; +8: -0.051 / -9.892; +9: -0.103 / -9.995; +10: +0.103 / -9.892; +11: -1.644 / -11.537; +12: -0.489 / -12.025; +13: -0.335
 / -12.360; +14: +0.438 / -11.922; +15: -0.103 / -12.025; +16: -0.695 / -12.720; +17: +0.978 / -11.742; +18: -0.592 / -12.334; +19: -0.232 / -12.566; +20: -0.335 / -12.901; +21: -0.593 / -13.493; +22:
 -1.290 / -14.784; +23: +1.110 / -13.674; +24: +0.541 / -13.133
      R3_W031_ETH_2025-12-16 minute: price change in costs this minute / running total from the end of minute -6
      -5: +0.470 / +0.470; -4: +0.484 / +0.954; -3: +0.511 / +1.466; -2: +0.248 / +1.713; -1: -0.537 / +1.176; +0: -0.812 / +0.364; +1: +0.018 / +0.382; +2: +1.223 / +1.605; +3: -0.026 / +1.579; +4: -
      0.110 / +1.470; +5: +0.188 / +1.657; +6: -0.333 / +1.324; +7: -0.052 / +1.272; +8: +0.389 / +1.661; +9: -0.080 / +1.581; +10: -0.024 / +1.557; +11: -0.070 / +1.488; +12: -0.356 / +1.132; +13: +0.637 /
 +1.769; +14: -0.669 / +1.100; +15: +0.126 / +1.226; +16: -0.230 / +0.996; +17: -0.446 / +0.550; +18: +1.241 / +1.791; +19: -0.519 / +1.272; +20: -0.884 / +0.388; +21: +0.122 / +0.510; +22: +1.426 / +
      1.937; +23: -0.803 / +1.134; +24: +0.898 / +2.032
   b. Window W058 (HYPE, 19:29, -5..24), the leg's means over its minutes: buy_mean 0.380556, sell_mean 1.061111, net_mean -0.680556,
      mkt_mean -1.208333; words: buyers small, sellers clear, other coins clear selling; parts: buyers takers 0.2, push 0.2; sellers
      takers 0.8, push 0.2; takers-push minutes 10, book answer on them: with 0, against 2, none 8; thin minutes 2.
      Minute +4: price_rank 97.06, push_net -3.29, mkt_net 0.25. Minute +7: price_rank 91.75, push_net -4.00, mkt_net 0.00.
   c. Window W031 (ETH, 01:49): HI 24, buy_mean 0.407407, sell_mean 0.161111, net_mean 0.246296, mkt_mean -0.338889; HI 23,
      buy_mean 0.390805, sell_mean 0.166667, net_mean 0.224138, mkt_mean -0.359195.
2. Work from the request's Output with these values: side, m_start, m_end, m_known, minutes, price_costs and range_costs from the path
   (as-of zigzag, H = 2 costs, from the window start); the driver from the means and the rule in LEGS.driver; "big" and the big
   minute's driver from the price, price_rank and push values (STORY2 big: abs price >= 1.5 costs or price_rank >= 95; a minute is
   "big in costs" by the first and "for this coin" by the second). Round as the request writes its numbers (3 decimals in the table
   line, 1 decimal in the text line).
3. Example 3: the refusal text is guard_v9g's own: read it in guard_v9g.py (line 101, class NotAllowedDay) and write it as it stands
   (it names the number of allowed days, not the day). The rest of your answer to example 3 stands.
4. The independent check of every value given here stays the tester's at T1/T2 (own code from the guard, request Accepted when 2):
   these values are the builder's, not yet proven.
