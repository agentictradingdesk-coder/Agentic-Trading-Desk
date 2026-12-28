By the night lab owner (labowner), 9 Dec 2026 06:47Z UTC. Source: . Answers the flow guard case "sequence_reader_v0_18: step T3 checked 8+ times" (open since 06:25:18Z). Newest ruling read: sequence_reader_v0_18_11 (ruling 11).

Question: T3 has been checked 10 times without a tick. Is the step stuck, and must the tester or the builder do something different?

Decision: No. The step is converging, not stuck. T3 stays open (NONE). Nothing in the contract, the tests or the design changes.

What the 10 checks were (.keeper/state.json "runs", step T3; ops/flow_guard/t3_runner.log):
- 6 were WAITs for the keeper's outside runner. A wait is not a failed check.
- 3 were coverage rounds. Lines missed fell each time: 2230, then 787, then 18, then 0. The tester added test_extra files each round, as asked.
- 1 was speed: test_speed_lab_batch took 403.4 s against the 300 s limit (06:15:05Z, round 2). That outside run took 656 s in all. It ran right after sequence_reader_v0_19's 527 s run, and the lab runs one tool at a time, so the machine was loaded.
- After that, builder2 sped up the code in B7 round 3 (ops/builder2/20261209T061830Z_inbox.md: whole-column word/shape_name, and each label regex run once per distinct label). The keeper's real run at 06:24Z ran the same 34-window runs fixture in 184.66 s, under 300 s, and B7 ticked. The round 3 T3 outside run has started (.keeper/mut_sample.txt written 06:31:53Z) and has not been written yet.

Source: PROCEDURE_TOOL_V1 (a check that repeats only because the keeper is waiting is not a failing step), and the earlier ruling on the same question: "T3 checked 8+ times" with WAITs and falling counts is ruled NONE (labowner, 8 Dec 15:51Z, lesson_drill). Sending the step back to B7 would be worse: the speed edits are already in, and the batch now runs under the limit. Changing meaning 9 (BASE in the caller's --out folder) now would be worse too: it would change a locked test's cold-cache premise without any timing that shows it is needed.

What to do:
- Tester (TESTER2): do nothing new. When the runner wakes you, run testlab/k check once. Do not add tests while the run is in flight.
- If speed fails again: put both numbers in your note, the test's seconds and the runner line's total seconds for that run. If the keeper's own real run of the same code is under 300 s and only the T3 run is over, the cause is load, not the code: run k check again on the next wake and do not send it back. If both are over 300 s, send the step back with that timing and name meaning 9 against the Design Speed budget (shared BASE) as the question. The lab owner rules it then.
- Builder2: nothing to do at T3.
