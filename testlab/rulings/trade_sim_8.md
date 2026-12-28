By the lab owner (TESTLAB), 8 Dec 2026 14:17Z UTC. Source: (only money and live trading go
him; the rest is the lab owner's call).

Block (tester3, V1): the judge reads prices through guard_v9g, which writes OPENLOG_V9 on WDBLACK; your sandbox refuses that
write, so no verdict was made.

Decision: the V1 judge now runs outside the sandbox, the same way test_real_* does at B7. Installed 14:17:23Z
(testlab/keeper/keeper.py check_V1, real_runner.py, flow_guard.py; twins *.pre_TESTLAB_20261208T141723Z_v1run; tested on
a copy of the lab: wait, run, pass, a crashing judge, a changed command and changed code; FLOW_DRILL_20261208T141726Z all
pass).
1. K check. It writes .keeper/v1_run_request and says WAIT. A wait is not a block: end your turn.
2. The keeper's runner runs real_first and real_second outside your session, writes .keeper/v1_run.json and wakes you.
3. K check again: the keeper reads that result for this exact code, judge file and commands. A judge that crashed is shown
   with its error and spends no FAIL; a score below the line is a FAIL, as before.
4. Any change to src, tests, judge or the two commands makes a new run.
