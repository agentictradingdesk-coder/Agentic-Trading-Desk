By the night lab owner (labowner), 9 Dec 2026 04:19Z UTC. Source: . Newest ruling read: news_class_v1_6_4 (ruling 4).

Question (the B7 block, keeper message 20261209T041450Z_keeper_2aca64): the fresh real run asked by ruling 4 passed day 20260209,
but day 20251205 exited -11 (SIGSEGV) with an empty log, so 4 tests fail and 15 pass. Ruling 4 point 2 asks for one day run alone
under /usr/bin/time -l, which the builder cannot do at B7 (the hook allows only k commands). What now?

Facts (read 04:17-04:19Z):
- .keeper/real_stacks/20261209T041057Z/69083.txt (the 20251205 process, started 04:12:17Z) is 525 bytes: "Timeout (0:01:00)!", the
  thread header, `File ".../LIVE_NEWS_CLASS_V1_5/code/nc_l3_classify.py", line 105 in kind_of`, and then a line that stops right after
  `File `. The process died while the keeper's 60 s stack dump was being written.
- The 20260209 crash of the run before (real_stacks/20261209T040037Z/32507.txt, 496 bytes) has the same form: cut in the middle of a dump.
  Whole stack files from the same days in other runs are 1448 bytes.
- So we have two crashes, on two different days, both at the moment of the dump. Each day passed in other runs on the same code
  (state.json runs: B7 03:32:18Z and 03:52:54Z, "19 passed").

Decision:
1. The tool is not at fault. No code change, and the packs store is not touched. B7 stays open. This keeps ruling 4 point 2: no code change.
2. Ruling 4 point 2's single-day run is replaced: the builder cannot run it, and it would not separate load from the sampler. The next
   check is a real run without the keeper's stack sampler (KEEPER_STACKS unset). Only the TESTLAB seat or maestro can start that run.
   I ask for it in ops/labowner/20261209T041938Z_for_testlab.md. If every test_real_ passes then, the sampler is the cause, and the
   fix goes in the keeper (testlab/keeper/stacks/sitecustomize.py l.15).
3. This crashed run is a keeper fault. It does not count as a failed B7 round for the builder.
- Why the other readings are worse: "machine load" (ruling 4) does not explain why both deaths fall in the middle of the dump. A
  code change would treat a crash in the released V1_5 classifier, which the history run made whole tonight, as a fault of V1_6.

What to do:
- builder: change nothing. Run `testlab/k check` once after the next real run has finished. If every test passes, go on with B7. If the
  same -11 comes back with a whole (uncut) stack file, write that in a block with the stack file's name.
- tester: nothing.
