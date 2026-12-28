# Ruling on swings_order_fix, step T2 (lab owner)
Newest ruling of this tool: swings_order_fix_24.md.

Question: the T2 reviewer asks for a named out-of-order flag column on the row (rulings 12 point 2, 21 point 4), tests of it, and a stale header line in tests/test_extra_ext_hole.py.

Decision:
1. The receipt count lists_out_of_order_v0_2 is enough for this edition. The words "and a flag on the row" in ruling 12 point 2 (and its echo in ruling 21 point 4) are withdrawn: no new column, the card output_row stays as it is. Never removing a point is the rule that matters, and it is tested.
2. So no reopen of tests/test_extra_lines.py is needed.
3. A stale comment line is not a test: leave tests/test_extra_ext_hole.py as it is.
Tester: K check (round 8 needs no new tests, ruling 24).
