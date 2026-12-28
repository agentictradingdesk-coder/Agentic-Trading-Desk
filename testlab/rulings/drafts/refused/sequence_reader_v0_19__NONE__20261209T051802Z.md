By the night lab owner (labowner), 9 Dec 2026 05:18Z UTC. Source: . Newest ruling read: sequence_reader_v0_19_3 (ruling 3).

Question (the T3 block, keeper message 20261209T051543Z_keeper_a21c5f): "T3: still failing after 3 rounds: speed: not passed.
test_speed_lab_batch_within_limit: 18 windows took 313 s with 5 workers, 312.78 <= 300.0". Is the code too slow, is the limit wrong,
or is the measure wrong?

Facts (state.json runs, ops/flow_guard/t3_runner.log l.106-107, .keeper/t3_outside.json):
- The same src passed the speed test in the first outside run (04:59Z, whole T3 run 136.5 s). Only tests were added after it
  (test_extra_branches.py, coverage 88% -> 100%); src did not change (builder3, ops/builder3/20261209T051536Z_inbox.md).
- In the second outside run (05:09Z, 377.3 s) the batch took 313 s. In the same minutes the real-sample run of the same five
  test_real_* went from 148.3 s to 351.1 s: the same 2.4 times slower on unchanged code. That is load on the machine, not the code.
- Rounds 2 and 3 measured nothing: the keeper reuses t3_outside.json while its hash equals the code hash (keeper.py l.1607-1623),
  so every B7 -> T3 round re-read the same 313 s (same 94.29 s, same 312.78) until MAX_ROUNDS.
- v0_19's own work is under 1 s per window (design, Speed budget); the rest is sequence_reader_v0_18's command, which v0_19 must
  run as it is and never remake (design, Never recompute).

Decision: the code is not at fault and the limit stands. The 300 s limit of the lab run (design, Speed budget) is not changed and
no locked test changes; no reopen. A speed test passes or fails on a fresh run of the code, not on one run taken while the machine
was busy and then reused. Standard method: Python's timeit documentation (repeat timing; the lowest time is the one that tells what
the code can do, higher ones are typically other processes interfering). A fresh outside run is the keeper's, asked for in
ops/labowner/20261209T051802Z_for_testlab.md.
Why the other readings are worse: raising the limit would hide a real slowdown of v0_18's chain later; sending the step back to B7
asks the builder to speed up v0_18, which v0_19 may not touch, and a B7 round without a change only re-reads the same record.

What to do:
- builder3: nothing. Do not resend B7 without a code change.
- tester3 (T3): when the fresh outside run is written (the keeper's runner wakes you), run testlab/k check. If speed passes, go on.
  If a fresh run, on the same code, again takes over 300 s, that is a new block: name both runs' seconds and the real-sample
  seconds of the same run, and the lab owner rules on the measure then.
