# How a tool is built (V1, 8 Dec 2026)

Why: builder and tester need a proper procedure to build and test anything. The seat with the knowledge requests what it needs,
with a proper definition and the templates; the lab owner has the abilities (builder and tester), which follow the keeper and
implement, step by step, what the requester and the lab owner defined.

Why: on 7-8 Dec the asks were one paragraph and the builder wrote the scope itself. Seven tools stopped at the tests step because the
page left meanings open (how the guard is called, the shape of the big table, which contract the old tests belong to).

## Who is who
| Who | What they own | What they never do |
|---|---|---|
| Requester (STRATEGY or any seat that needs the tool) | the meaning: what the tool must do, on which data, with worked examples; accepts it at the end | write code or tests |
| Lab owner (the TESTLAB seat) | the design: how it is built, what it reuses, how it stays generic, the rules, the speed budget; runs the process; answers every question of the abilities | sign off its own design without the keeper's check |
| Keeper (`testlab/k`, a program, no AI) | the order of the steps; refuses an incomplete pack and any skipped step | judge meaning |
| Builder, tester (abilities) | one step at a time, as the keeper hands it | decide what the tool is for; the builder never writes tests, the tester never writes code |
| the owner | the goal; a choice only when it changes the goal | approve technical things |

## The steps
1. **The requester writes REQUEST.md** from `testlab/templates/REQUEST_TEMPLATE.md`: job, not its job, who uses it and for which
   decision, the data it reads (real paths and columns), input, output, three worked examples on real files (normal, edge, must
   refuse) with the expected answer and how it was worked, and how they will accept it.
2. **The lab owner writes DESIGN.md** from `testlab/templates/DESIGN_TEMPLATE.md`: the closest existing tool and why it cannot do
   the job, what it reuses by path, the steps inside the tool, what can vary and the test that proves it, what it must never
   recompute, the rules that apply, the speed budget (which columns and rows each read takes, what is computed once, what is
   written; rule R15), and every open meaning closed with its source.
3. **The keeper checks the pack**: `testlab/k ask <tool> <folder with REQUEST.md and DESIGN.md>`. Refused when a section is empty or
   still holds a template mark, when a data path or an example file does not exist, when an example has no expected answer, or when a
   meaning is still open. Nothing enters the queue until it passes.
4. **A fresh reader (the tester's first step)** works out each example's expected output from the pack alone. A question means the
   pack goes back to whoever owns that part (meaning: requester; design: lab owner), never to the owner.
5. **The tester turns the examples into tests**, before any code.
6. **The builder writes the code** until those tests pass, through the keeper's steps (rules, reuse, build).
7. **The tester tries to break it**: every level, planted faults, real days, speed.
8. **The requester accepts it** on their own real case. Then it is released.

## When something is stuck
A blocked tool goes to the lab owner first. The lab owner answers, or asks the requester; only a choice that changes the owner's goal goes
to him, once, with a recommendation, and every other tool keeps going (lesson L-028: the team keeps moving while he sleeps).

## Tools already in progress
They finish under the step list they started with (flow_one.toml). New requests use this procedure.
