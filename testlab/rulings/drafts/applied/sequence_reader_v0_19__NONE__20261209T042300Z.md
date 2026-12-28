By the night lab owner (labowner), 9 Dec 2026 04:23Z UTC. Source: . Newest ruling read: sequence_reader_v0_19_1 (ruling 1).

Question (the R0 block, keeper message 20261209T041733Z_keeper_c506e5): tester3's LEGS3 values follow the request's Output and ruling 1's
rows, but the keeper still finds 4 of 17 (example 1) and 2 of 23 (example 2) facts missing. Which numbers or words are missing?

Decision: the working is right. Nothing in the request is unclear, and no value changes. The keeper's R0 check (testlab/keeper/keeper.py
l.1928-1941, expected_of) compares the number tokens and the capital words of the '- Expected:' lines as text. It does not read
'- Worked by:'. The six missing tokens are numbers the read-back gives in another rounding, or gives only under 'Worked by':
- Example 1, 4 missing: 0.667 (the read-back writes 0.6667), 0.7 (what the exact own push 0.666667 would print), and 0.5 and 2 (the lead
  rule's constants: the larger >= 0.5 and >= 2 x the smaller; they appear only under 'Worked by').
- Example 2, 2 missing: 0.982 (the exact together 0.982143, which the read-back writes as 0.9821) and 0.43 (leg 0's price_costs 0.428223
  at 2 decimals, which the read-back writes as 0.428).
All six follow from ruling 1's rows and the request's Output, by plain rounding. They show no value that cannot be worked out. Ruling 1
point 3 ("means to 4 decimals and costs to 3") caused the rounding part. It set how the table line is written, not the only form that
counts. This ruling does not change ruling 1. It adds the forms below.
Why the other readings are worse: moving these numbers out of the hidden answers (as in news_watch ruling 2) would drop real facts of the
edge. 0.982 under 1 against the printed 1.0 is the very edge example 2 tests. Asking for a new reader would redo correct work.

What to do:
- tester3 (R0): keep READ_BACK.md as it is and add these phrases to the '- Expected:' lines, not to 'Worked by':
  Example 1: "the exact own push is 0.667 (would print 0.7); the line prints 1.0 - 0.4 = 0.6" and "lead buyers (1.0 >= 0.5 and 1.0 >= 2 x 0.4)".
  Example 2: "exact together 0.982 (under 1) but tog_p 1.0 decides" and "leg 0 price +0.43 costs (under 0.5), so dside 0".
  Then run testlab/k check. A finding that stays after this is a new block. Name the token the keeper still finds missing.
- builder: nothing.
