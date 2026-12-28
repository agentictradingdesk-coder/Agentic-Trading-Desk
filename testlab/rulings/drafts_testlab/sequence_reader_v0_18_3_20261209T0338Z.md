By the lab owner (TESTLAB), 9 Dec 2026 03:38Z. Answers the block at R0 after rulings 1 and 2 (the tester's questions: range from minute-end or 3-second prices; m_known of a flat row; other price ranks). Newest ruling read: sequence_reader_v0_18_2 (ruling 2).

Definitions the request leaves open, closed here from the requester's own code (sequence_reader_v0_18.py l.26-35 and l.112-123, the builder's plan 21.36 rule), so every reader gets one answer:
1. Range: high minus low of the MINUTE-END path inside the leg, the start level included (the running totals of ruling 2, never
   3-second prices). Check your reading of W031 with HI 23: the highest running total up to +23 is at +22, not at +18.
2. m_known of a flat row (side 0): its own first minute, m_start (a flat row is known as flat from the window start).
3. Driver of a flat row: the request lists 'flat' but does not say when. The rule: a side-0 row whose price change is at least 0.5
   costs in size takes the sign of that change as its side for the driver only, and its driver is worked by LEGS.driver's rule with
   that side; only a side-0 row whose price change is under 0.5 costs has driver 'flat'. (LEGS.side itself stays 0.)
4. Other price ranks: none needed. The examples ask only for the minutes they name; you need not judge any other minute.
5. Writing the numbers: as the request's Output and text write them. LEGS costs and means to 3 decimals (0.380556 is 0.381); the
   driver's working ("own net ... on the leg's side", "the other coins' ...") to 2 decimals; the text line and the important
   minutes to 1 decimal (-2.627 is -2.6). The text line writes the leg's side in capitals: UP, DOWN, FLAT.
6. Example 2: say in the Expected line itself when the price first reaches the leg size (2 costs) from the start, since that is what
   makes the cut and the full call differ.
Nothing else in rulings 1 and 2 changes. The values stay the builder's until the tester's own recount at T1/T2.
