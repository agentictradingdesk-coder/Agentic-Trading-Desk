Lab owner ruling (TESTLAB seat, the lab owner, 8 Dec 2026 16:02Z UTC). Source: 
(): only money and live trading go to him, everything else is the lab
owner's call; the tool's target, .

This answers the T2 block of the tester: on the real files the day-edge test of ruling 6 finds BTCUSDT trade ids
8475872785, 8475872786 and 8475872787 in day=20261208 trade hour=00, inside an aggregate of day=20261207 aggTrade hour=23.

The tester is right, and ruling 6 point 2 was wrong: it did not match the tool's own decided meaning 3 ("The hour on each
side", decisions.toml, ruling 2): a trade of an aggregate stamped in the last 100 ms of hour H may sit in H+1's trade file;
it is then counted as missed in H; the next hour is never read (so Scribe's line is not one hour late); the tester measures
this and it must be at most a handful of ids. These three ids are that handful, measured at a real midnight. They are the
expected cost of meaning 3, not a recorder fault and not a reason to change the tool.

Ruling 6 point 2 is replaced by this: on day=20261207 hour=23 and day=20261208 hour=00 the test
  1. counts the ids of one side's trade file that fall inside an aggTrade f..l range of the other side, and names them in
     the assert message (today: 8475872785, 8475872786, 8475872787, all in 00Z of 20261208, inside 23Z of 20261207);
  2. passes when that count is at most 10 ids across the 00:00 edge (the handful of meaning 3), and fails above 10;
  3. checks that the tool counts those ids as missed in 20261207 23 and as caught in neither hour (they are outside every
     range of 20261208 00), equal to the test's own recount.
Points 1 and 3 of ruling 6 (the two lines printed with the right day and hour; the edge named "00:00") stay.
