# Card: unattended.py

- level: B

## Purpose
The test's clock for book chapter 63: it counts every owner action since a test began, from what the lab already
keeps, and runs the whole lab over a living made-up world in simulated time (tools/world_feed.py) with nothing of the
owner's but his planted actions. It serves the decision the plan names: whether the lab ran for weeks without the
owner. A fault misses an owner action (a false pass of "unattended"), counts the system's own writes as the owner's (a
true fail), or runs the simulation on the real lab. Proposed level B (the limits' recheck and the paper ledger's check
stand behind the run); the owner sets the level.

## Requirements
- R1: The tool shall write the test's baseline once (ops/unattended/START.json) and refuse a second start, so no program restarts the clock.
- R2: The tool's count shall find every owner action of each kind (limits, charter, schedule, owner_file, halt_set, halt_lifted, peak_reset, throttle_lifted, commit, session, answer, touch) at the hour of the first watch line that shows it, and shall not count the system's own writes (a HALT by the peak guard, a throttle by tools/limits.py, the conductor's lines, a stand-in's record inside its launch).
- R3: The tool's count shall give every stretch between owner actions with its 95% upper bound, -ln(0.05)/days a day.
- R4: The tool's run shall refuse a lab whose tools live in it and a start not made through the copy's own tools link (so every program it runs takes the copy as its project), and run each simulated day through tools/night_world.py simulate with the world's hours published at their release times, the paper job's real step for every strategy of the account through tools/paper.py and the limits, the world's holes in the seal, the crew's stand-ins inside the night budget, the morning page and the day before's trading report each morning, and a watch line every hour; no job's scheduled start is written twice by the run itself.
- R5: The tool's run shall do nothing of the owner's but what the owner's folder plans (PLAN.json): each HALT reset at 09:00 on the planned day after its halt line, and the machine's planted faults on their days.

## Design
- inputs: the lab (ops/LIMITS.toml, ops/MORNING.toml, ops/running/, docs/CHARTER.toml, docs/STANDARD_CHANGES.toml, team.toml, .claude/, ops/HALT, ops/THROTTLED/, ops/PEAK_RESETS.tsv, ops/OWNER_TOUCHES.tsv, work/*/QUESTION.md, work/*/records/ and ops/records/, ops/night/conductor/LAUNCHES.tsv, git); for run, the owner's folder (world/ from world_feed.py, PLAN.json) and ops/night/paper/STRATEGY/STRATEGY.json
- outputs: ops/unattended/START.json, WATCH.jsonl, RUN.json; through the tools it runs: the night's files, the paper ledgers, the morning pages, ops/reports/DAY/
- reads: the lab; the owner's folder (run only: the world and the plan)
- writes: ops/unattended/; run: what night_world, paper, limits (reset, as the owner's planted action) and report write in the copy
- clock: --now, or the simulated time of each event in run
- reuses: tools/night_world.py (simulate and its hooks), tools/world_feed.py, tools/paper.py (step), tools/limits.py (reset), tools/report.py, tools/conductor.py (through night_world), tools/heartbeat.py, tools/measures.py

## Hazards
- H1: count the owner's actions | not done when it should | an owner action unseen: weeks called unattended that were not | guard: R2
- H2: count the owner's actions | done when it should not be | the system's own HALT or throttle counted as the owner's | guard: R2
- H3: restart the clock | done when it should not be | a program erases the interventions before it | guard: R1
- H4: run the simulation | done when it should not be | the real lab's files written by a simulation, or the copy's programs taking another folder as their project (a ledger checked against the wrong head) | guard: R4
- H5: act for the owner | done when it should not be | the run lifts a HALT or does any owner step the plan did not name | guard: R5
- H6: give the bound | too long or too short | a claim of fewer interventions than the days support | guard: R3

## Review
