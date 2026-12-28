By the night lab owner (labowner), 9 Dec 2026 16:24Z UTC. Source: 
(): the lab owner defines, the abilities implement.
Newest ruling of this tool: ruling 22 (swings_order_fix_22.md).

Question: the block of 16:22Z (two renamed tests refused) also says judge/recount_real.py was left unchanged, because it is
not in the reopen list.

Decision: ruling 22 already withdraws the two old names; nothing more is needed for them. judge/recount_real.py is not
locked (.keeper/state.json locks: tests/conftest.py, tests/test_extra_direct.py, tests/test_extra_survivors.py,
tests/test_extra_run_receipt.py only), so it needs no reopen, and ruling 21 point b applies to it as written: it judges a span
that reaches into a refused day over its allowed bars, never skips it, and counts the point as not known only when the span
has no allowed bar or its own minute lies on a refused day (rulings 16 and 18).
Why not the other reading: leaving the judge on the old skip would make V1 judge the tool by a rule rulings 16, 18 and 21
removed, and fail or pass it for the wrong reason.

Source: rulings 16, 18, 21 point b, 22 of this tool; .keeper/state.json locks.

What to do (tester, T2): make ruling 21 point b in judge/recount_real.py now (same pass, no reopen), then K check.
Nothing else changes.
