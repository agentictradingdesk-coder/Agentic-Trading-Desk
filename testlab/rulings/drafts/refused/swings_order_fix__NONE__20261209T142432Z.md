By the night lab owner (labowner), 2026-12-09 14:24Z UTC. Source: 
().
Newest ruling of this tool: ruling 11 (swings_order_fix_11.md).

Question (keeper block T2, 14:24:06Z): the reviewer disagrees on two locked tests of tests/test_extra_lines.py:
test_extra_place_drops_leg_without_bar (a leg whose span has no bar drops itself and the point before) and
test_extra_repair_drops_high_below_low (a high not above the low after it: both points dropped). Drop, keep as NaN t -1, or
withdraw them by name?

Decision: both tests are withdrawn by name. The keeper reads the line below.
tests withdrawn: test_extra_place_drops_leg_without_bar, test_extra_repair_drops_high_below_low

Source: the requester's own words in ASK.md. Output says "times strictly falling, kinds alternating, each a real extreme of
its span". Meanings decided says a point whose minute is not on a bar is "not known (NaN, t -1), never a guessed minute". Ruling 4
says the same. Nobody wrote "drop". Both tests check the builder's inner helpers (place, repair) for a step the request never
asks for, and the first one even drops a known point. Ruling 9 withdrew the opposite pair (test_ruling4_legs_kept.py) for the same
reason: the tester's own reading, not the request. So this ruling treats both readings alike: neither one is locked, and the
output contract decides. Other readings are worse. "Drop" would lock in a step the requester never named and loses a known point.
Rewriting the tests to expect NaN would be one more tester reading of inner helpers. The output tests already check
NaN t -1 (test_extra_points_row_without_leg) and 0 lists out of order (example 2).

What to do:
- Tester3: take out only these two test functions from tests/test_extra_lines.py. Leave every other test in that file and in
  the other files unchanged. Then k check. The flow guard reopens the file from the queue (reopen_pending.tsv).
- Builder3, at B7: the output must meet the request. Times strictly falling, kinds alternating, each known point the extreme
  bar of its span, and a point not found on a bar written as NaN, t -1. Inside those rules, how place/repair handle such a
  case is the builder's choice.
