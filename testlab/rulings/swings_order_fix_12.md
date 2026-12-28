# Ruling on swings_order_fix, step T2 (lab owner)
Newest ruling of this tool: swings_order_fix_11.md.

Question: drop, keep as not known, or withdraw: test_extra_place_drops_leg_without_bar and test_extra_repair_drops_high_below_low.

Decision: keep, never drop. A dropped point is a silent cut.
1. A leg whose span has no bar: only that leg's own point is not known (price NaN, time -1). The leg stays in the list, and the
   point before it, whose minute is on a bar, keeps its price and time.
2. A high not above the low after it, with both minutes on bars: both points stay with their prices and times; the pair is counted
   as out of order (the tool's out-of-order count and a flag on the row), never removed.
tests/test_extra_lines.py is reopened: the tester rewrites these two tests to the rule above (same small inputs; names may stay).
The builder then changes place() and repair() at B7.
