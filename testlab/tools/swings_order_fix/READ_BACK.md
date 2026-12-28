# READ_BACK: swings_order_fix (tester3, R0, 2026-12-09; third answer, after lab owner ruling 2 of 13:08:38Z)

Read: ASK.md (REQUEST, DESIGN, and Lab owner ruling 1 at its end) and the source of the examples,
${DATA_DRIVE}/LAB_DATA/SEATS/STRATEGY/READER_ISSUES_20261209.md issue 2. At R0 the keeper's hook lets me run only
testlab/k, and Read cannot open parquet, so no swing point was recomputed here; ruling 1 point 3 says example 1 is judged
on facts, and the exact values of (c) come from the recount in the tests.

### Example 1: normal
- Expected: BTC 2026-01-02 12:07Z, size large (1 market dial, percent zigzag on the MINUTE C13.S02 highs and C13.S03 lows, legs and confirmation from the C13 dials): (a) the four point times are strictly falling, start_t_l > p1_t_l > p2_t_l > p3_t_l, all before 2026-01-02 12:07Z; (b) kinds alternate (start LOW, p1 HIGH, p2 LOW, p3 HIGH for the running up leg); (c) every point equals the extreme minute bar of its own span: a HIGH is the highest C13.S02 bar between the low before it and the low after it, a LOW the lowest C13.S03 bar likewise (values by the recount, not from V0_1); (d) the point at 31 Dec 2025 14:09-14:10Z is a HIGH, price within 0.05% of 89152.1, i.e. in [89107.5, 89196.7]; the start is the lowest C13.S03 bar after that high, so not V0_1's 87608.2 at 31 Dec 17:00Z when a lower bar exists (issue 2: 87378 by 16:43Z); never the V0_1 list (start 87608.2 at 17:00Z, p1 87189.2 at 20:41Z, p2 89192.8 at 14:10Z, p3 87833.2 at 30 Dec 20:56Z), which is out of order. In short: SWINGS_V0_2 BTC 2026-01-02 12:07Z large: list_ok True (in order, alternating, each the extreme of its span), the 31 Dec 14:09Z/14:10Z point a HIGH near 89,152.1 (within 0.05%), the start a LOW below 87608.2; the 14:09-14:10Z high is the top of 31 Dec 12:00Z to 17:30Z (the highest price of 31 Dec 12:00-17:30Z).
- Worked by: lab owner ruling 2 (the 14:09-14:10Z high is the top of 31 Dec 12:00Z to 17:30Z); lab owner ruling 1 points 1-3 (swing rule OUR_RULE_C10_LEGS_V1, nothing kept from V0_1, judged on facts a-d); REQUEST.md output definition (times strictly falling, kinds alternating, each a real extreme of its span); issue 2 "What is true" (3-second top 89152.1 at 14:09:09Z, 88240 by 15:05Z, 87378 by 16:43Z). 0.05% of 89152.1 = 44.6 USD.

### Example 2: edge
- Expected: 0 of the minute-sizes of the 10 flush cases and 100 random windows have a point list out of order (V0_1 had 282); for every minute and size s, m, l: start_t > p1_t > p2_t > p3_t where known, kinds alternate, no high below a neighbouring low, each point the extreme C13.S02/S03 minute bar of its span; a point whose minute cannot be found on a bar is NaN with t -1, never a guessed minute; minute_states list_ok True on all of them.
- Worked by: REQUEST.md output definition, the DESIGN's "Meanings decided" (out of order = a time not strictly before the one after it, or a high below a neighbouring low; unknown point = NaN, t -1), ruling 1 point 2 (each point the extreme bar of its span); the count 282 is from issue 2 "Size".

### Example 3: must refuse
- Expected: REFUSED, the day is not in guard_v9g ALLOWED_CD, so SWINGS_V0_2 BTC writes no numbers and no table line for that day and reads nothing for it (the guard refuses the read); no guessed values.
- Worked by: REQUEST.md "days allowed: guard_v9g ALLOWED_CD" for every source, and the DESIGN's reuse of guard_v9g for every read of allowed days.
