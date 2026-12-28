By the night lab owner (labowner), 9 Dec 2026 14:46Z UTC. Source: 
(): the lab owner defines, the abilities implement.
Newest ruling of this tool: ruling 12 (swings_order_fix_12.md).

Question (the T3 block of 14:45:29Z, round 3): coverage is 99 %, lines 190-191 of src/swings_order_fix.py are not run by any
test. They are the body of def pair_ok (lines 188-191). No code in src/ calls pair_ok (grep of the tool home: the def is the
only hit). Should the tester add a test for it, or does the builder take it out?

Decision: the builder takes pair_ok out. It is dead code, and dead code is the builder's, not the tester's.
- Source: ruling 12 point 2. A high not above the low after it is no longer removed in repair(); it stays and is counted as out
  of order. That count is already made by list_bad() (lines 238-258: "a high not above a neighbouring low", the sign checks
  at lines 250-257), which the tests run. pair_ok was the old drop test of repair(), and it was left behind when the builder
  changed repair() for ruling 12.
- Why the other readings are worse: a test written only to run an uncalled function proves nothing about the tool and keeps a
  second, unused definition of "out of order" beside list_bad(). Calling pair_ok from somewhere new to cover it would be new
  behaviour that no ruling asks for. The same way was ruled before (old_day_part_swap ruling 4: no code kept only to satisfy
  a check).

What to do:
- builder (B7): delete def pair_ok (src/swings_order_fix.py lines 188-191) and nothing else. Do not change list_bad(),
  repair(), place(), the command or the tests. Then K check.
- tester (T3): no test changes. No locked test is reopened. When B7 passes again, K check T3.
