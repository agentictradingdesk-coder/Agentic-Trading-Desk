# How existing code is reviewed (V1, 9 Dec 2026)

Why: a tool a seat built is reviewed once it is finished; the seat asks for the review with its code, the way it asks for a build.

A review is the same as building a tool (testlab/PROCEDURE_TOOL_V1.md), with the code brought in. The same people, the same one
step list (keeper/flow_two.toml): one step list for every tool, because the approach is always the same.

## The steps
1. **The requester** (the seat that wrote the code) writes REQUEST.md from `testlab/templates/REVIEW_REQUEST_TEMPLATE.md`: the
   request of a new tool (job, data, input, output, three worked examples on real files, accepted when) plus **The code**: the
   folder or file as it is now, what each file does, and its own checks so far.
2. **The lab owner** writes DESIGN.md (`testlab/templates/DESIGN_TEMPLATE.md`), as for a new tool.
3. **The keeper checks the pack**: `testlab/k review <tool> <folder>`. Refused like a new tool's pack, and also when The code names
   no existing path or holds no .py file. The code is copied aside (testlab/asks/<tool>_pack/brought/); later changes by the
   requester do not move it.
4. **The steps run as for a new tool.** Each step's text says what it means on brought code:
   - R0, J1, T2: the fresh reader, the judge and the tests come from the request alone, before anyone reads the code, so the tests do
     not just repeat what the code does.
   - B1 to B6: scope from the request (where the code does more or less), the coding rules it breaks, how to prove it, what existing
     tool it repeats or should reuse, its contract, and its architecture as it is and what must change.
   - B7: the builder starts from the brought code and changes only what a failing test or a broken rule needs, each change listed
     with its reason in CHANGES_FROM_BROUGHT.md.
   - T3, V1, X1, B8: every level, real days, a fresh agent, the register, as for any tool.
5. **The requester accepts it** on their own real case, with CHANGES_FROM_BROUGHT.md. Then it is released.

## Checks
testlab/keeper/run_review_test.py (V1-V10, proof testlab/proofs/KEEPER_REVIEW_20261209T074406Z.txt).
