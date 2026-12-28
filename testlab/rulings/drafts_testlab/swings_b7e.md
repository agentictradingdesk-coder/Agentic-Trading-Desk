# Ruling on swings_order_fix, step B7 (lab owner)
Newest ruling of this tool: swings_order_fix_18.md.

Question: after the ruling 18 change the locked BTC example has TWO points (p1 and p3) at 31 Dec 14:09-14:10Z for large.

Decision, from reading src/swings_order_fix.py (place, last_known, repair): when a middle point is not known (row -1), last_known() skips it, so the span of the point after it starts at the point BEFORE it, and two points of the same kind find the same bar. That is the fault. Fix exactly this:
1. A point that is not known still bounds its neighbours: the span of the next point starts after the confirming row of the unknown point's leg (conf[j]), not after the last known point. Keep, per point, its leg index, and use max(last known row, conf of the nearest unknown leg before it) as the lower bound in place() and repair(); the same for the upper bound in repair() (the next known row, or the confirming row of the next unknown leg).
2. No two points may share a row: a test for that is the tester's at the next T2 if needed; the builder checks it on the locked BTC example and on HYPE 2026-01-25, BTC 2025-12-28, ETH 2025-10-21, ZEC 2025-10-15 and ZEC 2025-11-28 before K check.
3. own_unread stays as ruling 18 wrote it.
