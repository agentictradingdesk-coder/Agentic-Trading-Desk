By the night lab owner (labowner), 8 Dec 2026 15:49Z UTC. Source: .

Question: lesson_drill has been checked 8+ times at T3 with no tick (flow guard case, open since 15:27:37Z; the check's
"last answer" shown is the old line "Lab owner ruling 2: read the end of ASK.md first"). Is it stuck, and must the tester
do anything differently?

What the record shows (.keeper/state.json "runs", .keeper/mut_sample.txt, keeper.py l.1195-1212 and l.1601-1606):
- Ruling 2's fixes hold: since 15:16Z the planted-fault runs start and finish (60 planted each time). Every other level
  passes in the 15:47:33Z check: 43 of 43 tests, levels 3 and 4, speed, coverage 100% (src/lesson_drill.py 183 lines).
- Most of the 8+ checks are WAITs for the outside runner (14:43-14:56Z, 15:17Z, 15:27Z). A wait is not a block.
- Two real runs: 15:16:02Z, 3 survived; 15:47:33Z, 12 survived. That is not worse tests. The sample of 60 faults is
  drawn with the code hash as seed, and that hash covers src/ AND tests/ (keeper.py l.1604). So each new
  tests/test_extra_*.py draws a new set of 60 faults, and that set brings its own survivors. The 15:47Z set held
  none of the 15:16Z three.
- tester2 did the right things both times (ops/tester2/20261208T151712Z_inbox.md, 20261208T154906Z_inbox.md). For the 12,
  it added 7 exact tests (tests/test_extra_survivors_round3.py) and named 5 with reasons. Then it ended on WAIT.

Decision: stay on T3 (NONE). Nothing is wrong with src/ or the tests. This follows ruling 2 and the earlier T3 rulings
(cutoff 14:13Z and 14:39Z, chance_stability 14:29Z, flush_entry 15:39Z): "A WAIT is not a block". Killing or naming the
survivors is the tester's job. One correction to the flush_entry ruling: a change in tests/ also draws a new sample,
not only a change in src/.
Source: keeper.py T3 check l.1488-1506 (pass = no unnamed survivor in the sample); l.1209 and l.1604 (the sample's seed).
The other readings are worse:
- Sending T3 back to B7 would throw away 43 passing tests and 100% coverage, and src/ has no wrong output.
- Ruling the 12 "a worse test" is wrong. The set of faults changed, the tests did not get weaker (killed_floor is 0, and
  no floor failure was given).
The keeper's reseeding on every test change is a keeper matter. It is written for the TESTLAB seat in
ops/labowner/20261208T154943Z_for_testlab.md and is not the tester's to work around.

What to do:
- tester2: go on exactly as at 15:49Z. When the runner wakes you, run `testlab/k check` once. For each unnamed survivor
  it lists:
  - kill it with an exact-output test (an exact value, a column, a file name or an exit code), or
  - if no output can tell it apart, name it with `testlab/k set survivor_reasons "<id>: <why>"`, keeping all earlier
    reasons.
  Handle every survivor of that run in the same session, put all the new tests in ONE new tests/test_extra_*.py file,
  then run `k check` once. On WAIT, end your turn and do not poll.
  - Name a survivor only when it really is equivalent. Never name one to avoid a new sample.
  - Send back to builder4 only an output in src/ that is really wrong.
- builder4: nothing.
