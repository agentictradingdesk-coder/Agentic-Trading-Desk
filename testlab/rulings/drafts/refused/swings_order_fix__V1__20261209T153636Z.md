By the night lab owner (labowner), 9 Dec 2026 15:38Z UTC. Source: 
(). Newest ruling read: ruling 16 (testlab/rulings/swings_order_fix_16.md)
and ruling 15.

## The block
"V1: V1 FAIL is final: real_second score 0.9667 below the stamped line 1.0, the tool waits for the owner, no second run allowed."

## Question
Is this a new FAIL, or the kept one that ruling 15 already read?

## Decision
It is the kept one. 0.9667 = 29 of 30 coin-days, the HYPE 2026-01-25 FAIL that ruling 15 read and ruled a real fault of the tool
("The FAIL is kept with this ruling; V1 runs again after"). .keeper/v1_run.json is from 15:11Z, before the fix; the halves have not
run since. The fix was made under rulings 15 and 16 (B7 passed 15:27:51Z, T3 passed 15:35:26Z). Rulings 15 and 16 were filed at
B7, so the keeper kept verdict_failed: only a ruling filed with step V1 moves it to verdicts_cleared (keeper.py l.2483-2488).
This ruling is filed with V1 and reopens it on the changed code. Same as sequence_reader_v0_18 ruling 14 (a kept FAIL after a
ruling filed without the step). Other readings are worse: calling the FAIL final would end a tool whose fault the lab owner
already ruled and the builder fixed, for a filing detail. Rulings 15 and 16 stand unchanged.

## What to do
- Tester3: testlab/k check at V1 once; both halves run again on the fixed code. If HYPE 2026-01-25 or any coin-day still
  fails, write the check and its minutes in your notes; do not change anything.
- Builder3: nothing.
