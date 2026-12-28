Ruling on trade_sim, by TESTLAB, 8 Dec 2026. It answers the T3 block: "keeper: T3 mutmut planted no
fault twice in a row with an empty reason at 12:20Z and 12:35Z".

Cause, the keeper's own: both checks waited 25 minutes (1,587 s and 1,548 s) for the lab's one planted-fault slot, which
explain_model's run held (lsof on testlab/keeper/.mutation_slot_1: its keeper check, pid 22362, 57 minutes). The wait ended
with "slot stayed busy", and the check printed only mutmut's empty output, so it read as "planted no fault". Nothing is
wrong with trade_sim's tests or code (all levels passed, 345 of 345 lines run).

Fixed 13:13Z in testlab/keeper/keeper.py and t3_runner.py (twins .pre_TESTLAB_20261208T131314Z_slot): a check never waits
for the slot. When it is busy the check is a WAIT ("a wait, not a failed round") and the keeper's runner makes the run in
turn, outside the tester's session; the next check reads that run on the same code. A run with no planted fault now names
its reason. Test: 14 of 14 on the new code, 2 of 14 on the old (scratchpad t3q/t_slot.py); flow drill
testlab/proofs/FLOW_DRILL_20261208T131317Z.txt.

To the tester: k check again. Expect a WAIT while another tool's run holds the slot; check again later.
