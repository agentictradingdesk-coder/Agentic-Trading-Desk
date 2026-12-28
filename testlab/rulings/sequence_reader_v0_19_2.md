By the lab owner (TESTLAB), 9 Dec 2026 04:23Z. Answers the block at R0 (the tester's question: the worked LEGS3 values follow the request and ruling 1, yet 4 of 17 facts of example 1 and 2 of 23 of example 2 are missing; which ones). Newest ruling read: sequence_reader_v0_19_1 (ruling 1).

Your LEGS3 values are not wrong. The missing facts are numbers of the requester's WORKING, which the request writes in its Expected
lines next to the results. Write them in your Expected lines too, worked from ruling 1's rows; the values are not given here.
1. Example 1: the exact own push on the leg's side (own_side = net_mean x dside), to 3 decimals, and that value rounded to 1 decimal
   (the request shows why the line prints 1.0 - 0.4 instead of it). Also the lead rule's two thresholds as you check them: the
   larger side against its minimum size, and against the times-the-smaller factor (write the check out with both numbers, as
   "x >= <minimum> and >= <factor> x y").
2. Example 2: leg 0's price move in costs to 2 decimals (the reason it is flat: under 0.5 costs), and leg 3's exact together
   (own_side + mkt_side) to 3 decimals, before printing (the reason the request calls it the edge case).
3. Nothing else is missing. Change no value you already have.
