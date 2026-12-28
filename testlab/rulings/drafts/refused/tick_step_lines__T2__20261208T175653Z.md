By the lab owner (TESTLAB), 2026-12-08 17:56Z. Source: 
and 11:11:35Z (only money and live trading go to him). Follows ruling 5 (night lab owner, 17:50Z).

The block (T2, the tester's question): after ruling 5 the go line matches, but test_known_v24_cmd_replay_go_fails still fails
in the sandbox on a second limit: v24 line 52's exec 2 to a process substitution is refused (/dev/fd/62 Operation not
permitted), so one stderr line has no UTC time. Should the ruling be widened, or should the check run outside the sandbox?

Decision: the check runs outside; no test changes for a sandbox limit.
1. Your sandbox refuses things the real machine allows (nice, /dev/fd). A failure seen only there is neither the tool's nor
   the test's. The keeper's outside T3 run is the judge: at 17:40:49Z it ran all 81 tests outside, 0 failed, 100% lines.
   The reopen check at T2 only records the suite's run; it does not fail on it.
2. Do not widen ruling 5 and do not add more sandbox allowances to the test. Finish ruling 5 as written and run
   testlab/k check once at T2.
3. The planted faults found nothing for a lab reason, now fixed in the keeper: mutmut's clean run failed in its copy, so
   every fault was "not checked". The copy now carries the home's files, and the two tests that cannot pass in any copy
   (test_known_v24_cmd_delivered_file_is_its_output: the script holds the home's own path;
   test_known_v24_cmd_replay_go_fails: it runs the tool's file in a child process) are left out of the copy only and still
   run in the normal T3 run. On a copy of this tool: 60 of 60 faults checked, 1 survived (before: 0 checked). Proof:
   testlab/proofs/MUT_COPY_TEST_20261208T175637Z.txt. Expect that one survivor at T3; it goes to the builder as usual.
What to do (builder): nothing for this ruling.
