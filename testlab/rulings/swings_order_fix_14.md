# Ruling on swings_order_fix, step B7 (lab owner)
Newest ruling of this tool: swings_order_fix_13.md.

Question: T3 block again: pair_ok is still in src/swings_order_fix.py; B7 was checked at 14:47Z without the deletion of ruling 13.

Decision: builder3, FIRST edit src/swings_order_fix.py and remove the whole function pair_ok (def line, docstring and its two body lines, about lines 188-191). Confirm with grep that "pair_ok" no longer appears in src. Only then K check.
