# Scope: approval_checks

## Job
Run four hard checks on a rule before it is approved (later: nothing from later; clocks: the same at other seconds; late: bought late; cliff: no cliff at a cut) and print PASS, FAIL (the lines) or CANNOT TELL (why), where one FAIL or one CANNOT TELL means not approved.

## Not its job
- It chooses no rule and no number: every limit comes from its settings table, which the lab owner writes.
- It finds no moments, makes no reading and recomputes no result: r, the result of a trade in costs after the fee, is read as stored in the run's table.
- It writes no result page: only its receipt, in its output folder.
- It reads no day from 1 June 2026 on and opens no sealed key folder.
- It never passes what it cannot tell: a reading too old, a clock, a half or a delay that is missing, or a step of a cut with the wrong number of moments is CANNOT TELL; a cut on later data that did not really hold is a fault, never a PASS.

## Who calls it
- The keeper: may a concept (steps 5 and 9) or a strategy (steps 6 and 14) be approved.
- Scout and Nitpick by hand, before they hand in.
