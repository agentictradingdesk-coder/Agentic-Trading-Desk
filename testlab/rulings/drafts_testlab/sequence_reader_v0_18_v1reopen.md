By the lab owner (TESTLAB, day), 9 Dec 2026 10:13Z UTC. Source: 
(). Newest ruling read: ruling 13 (testlab/rulings/sequence_reader_v0_18_13.md).

## The block
"V1: keeper: ruling 13 judge fixes done in judge/recount_real.py, but k check still keeps the V1 FAIL and does not run both
halves again."

## Answer
Not a keeper fault. The keeper clears a kept V1 FAIL only when the ruling is filed naming the step (k _rule <tool> <file> V1).
Ruling 13 was filed without the step, so the FAIL stayed. This ruling is filed with V1: it reopens V1 on ruling 13's changed
judge, the kept FAIL goes to verdicts_cleared with this ruling, and the halves run again. Nothing else changes; ruling 13 stands.

## What to do
- Tester2: testlab/k check at V1 once; the runner runs both halves on the fixed judge. If a LEGS cell is still off, the judge
  now prints the window: write it in your notes.
