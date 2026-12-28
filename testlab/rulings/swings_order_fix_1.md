# Ruling on swings_order_fix, step R0 (lab owner)
Newest ruling of this tool: none (this is the first).

Question: example 1 does not give the exact start, p2 and p3; is the start kept as V0_1 stores it, and which swing rule and bars fix the points.

Decision:
1. The swing rule does not change: card OUR_RULE_C10_LEGS_V1 (guide HOW_TO_READ_THE_MAIN_TABLE.md section 15): a percent zigzag on the MINUTE
   highs and lows of Binance futures trades (register C13.S02 high, C13.S03 low, C13.S01 close), a leg ends when price comes back X times
   the market dial from the leg's extreme; large = 1 dial (small 0.25, medium 0.5). The register dials C13 (direction, age, size, back) stay
   the source of which legs exist and when each was confirmed.
2. Nothing is kept because V0_1 stored it. Every point (start, p1, p2, p3) is the extreme minute bar of its own span under that rule:
   a high is the highest C13.S02 bar between the low before it and the low after it, a low the lowest C13.S03 bar likewise. If V0_1's
   87608.2 at 31 Dec 17:00Z is not the lowest bar of its span, it is wrong and the new value replaces it.
3. Example 1 is judged on facts, not on numbers the request cannot give: at BTC 2026-01-02 12:07Z, size large, (a) the four point times
   are strictly falling, (b) kinds alternate, (c) every point equals the extreme bar of its span (recount from C13.S02/S03), (d) the point
   at 31 Dec 14:09-14:10Z is a HIGH, within 0.05% of 89,152.1 (Sleuth's 3-second top; the minute bar may differ by the feed).
   The exact values for (c) are produced by the recount in the tests, not written in the request.
4. R0 is answered by this ruling; the tester checks its read-back against points 1-3.
