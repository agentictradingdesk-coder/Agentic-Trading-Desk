By the night lab owner (labowner), 9 Dec 2026 16:18Z UTC. Source: 
(): the lab owner defines, the abilities implement.
Newest ruling of this tool: ruling 20 (swings_order_fix_20.md).

Question: T2, round 8. The independent reviewer disagreed (state.json failures) and every test file is locked again, so the
tester cannot act, and k blocked is refused. The reviewer's points: (1) the four tests ruling 20 withdrew are still in
tests/test_extra_hole.py and tests/test_extra_ext_hole.py; (2) extreme_faults (tests/test_swings_order_fix.py) and
judge/recount_real.py skip any span not fully covered by stored bars; (3) tests/test_extra_unread.py calls a minute unread when
its day lies between read days, whether or not the guard allows that day; (4) the two ruling-12 tests in
tests/test_extra_lines.py do not check the out-of-order flag on the row, and their names still say "drops".

Decision: no new meaning is needed; rulings 12, 16, 18 and 20 already answer every point, and the tests must follow them.
1. Ruling 20 stands: the four tests are taken out of the two hole files; test_extra_ext_moves_without_a_hole stays.
2. Ruling 16 and ruling 18: a span reaching into a refused day is judged over its allowed bars only; its point is not known only
   when the span has no allowed bar at all (or, ruling 16, when its own minute lies on a refused day). A span is never skipped
   because it is not fully covered. extreme_faults and judge/recount_real.py judge such a span over its allowed bars, and count
   a point as not known only in those two cases.
3. Ruling 16: a day that is allowed but simply not in --days is never "not allowed". test_extra_unread.py calls a minute
   unread (not known) only when its day is refused by the guard (not in ALLOWED_CD); an allowed day between read days is not
   unread.
4. Ruling 12 point 2: the out-of-order pair keeps both points and is flagged on the row. Both ruling-12 tests also assert that
   flag (and the tool's out-of-order count). They are renamed to say "keeps" (for example
   test_extra_place_keeps_leg_without_bar_as_not_known, test_extra_repair_keeps_high_below_low_flagged).
Why not the other readings: skipping partly covered spans, or calling an allowed day unread, decides which points count
with no source and goes against rulings 16 and 18; keeping the withdrawn tests tests code ruling 18 removed.
The stale queue row 20 (draft swings_order_fix__NONE__20261209T142432Z, refused at 14:25Z; ruling 12 decided otherwise) is
not a reopen: the flow guard skips it (flow_guard.py l.401-403), but the keeper's k blocked still counts it
(keeper.py reopen_queued l.342-359). The lab owner marks that row superseded; the diagnosis goes to TESTLAB.

Source: rulings 12, 16, 18, 20 of this tool; the reviewer's text in .keeper/state.json failures.

What to do (tester, T2): the five files are reopened by the queued rows that follow this ruling (the flow guard runs them
while the tool is at T2, and the keeper wakes you). Then, in one pass and before K check:
a. tests/test_extra_hole.py and tests/test_extra_ext_hole.py: remove only the four tests ruling 20 names.
b. tests/test_swings_order_fix.py (extreme_faults) and judge/recount_real.py: judge a span over its allowed bars; no skip.
c. tests/test_extra_unread.py: unread only on a refused day (point 3).
d. tests/test_extra_lines.py: the two ruling-12 tests assert the out-of-order flag and count, and are renamed (point 4).
Nothing else in the tests changes. Run K check only after all four edits. If a test then fails on the code, that is the
builder's (k sendback naming the ruling point).
