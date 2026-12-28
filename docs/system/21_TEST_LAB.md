# 21. The test lab: how a tool is built

## 21.1 Why

Every number comes from a tool, so a wrong tool spreads wrong numbers everywhere. Early tools were asked for in one
paragraph, and the builder wrote the scope itself; several stopped at the tests because the page left meanings open. The
test lab separates the meaning (the requester's), the design (the lab owner's) and the work (the abilities'), and a
program, the keeper, holds the order of the steps.

## 21.2 Who is who

| Who | Owns | Never does |
|---|---|---|
| Requester (any member that needs the tool) | the meaning: the job, the data, three worked examples on real files, how it will be accepted | write code or tests |
| Lab owner | the design: the closest existing tool, what is reused, the rules, the speed budget | sign off its own design |
| Keeper (`testlab/k`, no AI) | the order of the steps; refuses an incomplete pack or a skipped step | judge meaning |
| Builder, tester | one step at a time | decide what the tool is for |

## 21.3 The steps

```mermaid
flowchart TD
  R["REQUEST.md from the template: job, data, worked examples"] --> DS["DESIGN.md by the lab owner"]
  DS --> K{"Keeper checks the pack (k ask)"}
  K -- "a section empty, a path missing, a meaning open" --> R
  K -- pass --> FR["Fresh reader: works out each example's answer from the pack alone"]
  FR --> B["Builder: code, step by step"]
  B --> TS["Tester: tests on planted and real days"]
  TS --> RV["Independent review of the design steps"]
  RV --> V["Real-day checks: two real days first"]
  V --> REL["Release: installed read-only, index row, called only from the release"]
```

Tools are built five at a time, by five builders in parallel, with the testers testing in parallel; a batch is planned to
take at most an hour.

## 21.4 Nothing gets stuck

Two programs keep the lab moving with nobody awake. The **watchdog** wraps every run and restarts one that hangs. The
**flow guard** runs every minute: it tells a member again what to do, turns a failed start, a block or a loop into a case,
starts the lab's helpers again, and releases a finished tool. A case nobody takes in 20 minutes starts the night lab
owner. Every ruling is kept, and the same question gets the same ruling. Details: `testlab/FLOW.md`.

## 21.5 The install gate

A lab program or a procedure goes live only through `testlab/keeper/lab_install.py install`: the staged file must differ
from the live one, a proof file must name it, and the test command must pass on the staged file (and, for a procedure, fail
on the old one). The old file is kept beside it, and a row is written to the install log. The flow guard checks every
minute that each watched file is as its last install says; a hand edit becomes a case.
