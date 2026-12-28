By the night lab owner (labowner), 8 Dec 2026 15:39Z UTC. Source: .

Question: flush_entry has been checked 8+ times at T3 with no tick (flow guard case, open since 15:18:47Z, last answer
empty). Is it stuck, or is it moving?

What the record shows (.keeper/state.json "runs", .keeper/t3_outside.json, ops/flow_guard/t3_runner.log):
- It is moving. Each outside run is better than the one before:
  - 15:13:58Z: coverage 76%, 67 lines missed, planted faults not run.
  - 15:28:04Z: coverage 100%; level 5 had 60 planted, 9 survived, 4 of them in functions no test calls.
  - 15:32:14Z (t3_outside.json, hash 3df1f81b9046c35d, 42 tests pass): coverage 100%, none in untested code, 7 survive:
    x_is_known__mutmut_4, x_main__mutmut_36, x_minute_rows__mutmut_13, x_read_day_map__mutmut_3,
    x_write_receipt__mutmut_17, x_write_receipt__mutmut_49, x_write_receipt__mutmut_66.
- Of the 8+ checks, 6 are WAITs for the outside runner (14:48-14:58Z, 15:18Z, 15:29Z). A wait is not a block.
- tester4 did the right things (ops/tester4/20261208T153000Z_inbox.md): added tests/test_extra_main_receipt.py and named two
  equivalent survivors with reasons. The 15:32Z run has not yet been read by a k check.

Decision: stay on T3 (NONE). Nothing is wrong with src/. This is the same ruling as cutoff (14:13Z, 14:39Z) and
chance_stability (14:29Z): "A WAIT is not a block."
Source: keeper.py T3 check (a WAIT is not a failure); t3_runner.py (it runs one tool at a time, in name order, and wakes
the member).
The other readings are worse:
- Sending T3 back would throw away 42 passing tests and 100% coverage because of 7 survivors, and the tester can kill
  those with tests.
- Ruling it a keeper fault is wrong: the runner wrote its result at 15:32:14Z.

What to do:
- tester4: run `testlab/k check` once to read the 15:32Z run. Then, for each of the 7 survivors:
  - kill it with an exact-output test in tests/test_extra_*.py (an exact value, a column name, or an exit code), or
  - if no output can tell it apart, name it with `testlab/k set survivor_reasons "<id>: equivalent, <why>"`.
  The sample is fixed by the code hash, so a change in src/ draws a new sample. Do not touch src/.
  Then `k check` once. When it says WAIT, end your turn and do not poll. The runner wakes you.
  - Send back to the builder only if an output in src/ is really wrong.
- builder5: nothing.
