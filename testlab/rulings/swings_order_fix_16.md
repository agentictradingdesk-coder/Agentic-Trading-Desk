# Ruling on swings_order_fix, step B7 (lab owner)
Newest ruling of this tool: swings_order_fix_15.md.

Question: since the ruling 15 change, the locked test_known_example1_btc_20260102_1207_large fails: a run on BTC 31 Dec, 1 Jan and
2 Jan (all allowed) gives no point at 31 Dec 14:09-14:10Z for the large size.

Decision: the locked test is right (ruling 2: the top of 31 Dec 12:00-17:30Z) and stays. Ruling 15 was applied too broadly.
Exactly this: a point is not known ONLY when its OWN minute lies on a day that is not allowed (BTC 30 Dec is not allowed, 31 Dec
is). A point whose minute is on an allowed day keeps its bar price and time, even when its leg's span starts on a refused day; in
that case the extreme is judged over the allowed part of the span. A day that is allowed but simply not in --days is read for the
bars it needs as before (or the point keeps the register's minute and gets its bar from that day): it is never "not allowed".
Builder: fix that, keep HYPE 25 Jan from ruling 15, run both the locked example and HYPE 2026-01-25 before K check.
