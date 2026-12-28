# Ruling on swings_order_fix, step B7 (lab owner)
Newest ruling of this tool: swings_order_fix_12.md.

Question: T3 coverage finds pair_ok (src/swings_order_fix.py lines 188-191) never called since ruling 12.

Decision: dead code goes. Builder: delete pair_ok and nothing else, then K check; no test changes.
