By the lab owner (TESTLAB), 9 Dec 2026 04:09Z. Answers the block at B7 (the builder's question: the real run of 04:00:37Z ended day 20260209 with -11, SIGSEGV; re-run fresh, and if it crashes again look at the reader's pack build). Newest ruling read: news_class_v1_6_3 (ruling 3).

Facts (read just now in .keeper/real_stacks/20261209T040037Z):
- pid 32507 is the 20260209 run (--first 20260209 --last 20260209). Its 60 s stack sample shows it inside nc_l3_classify (V1_5's
  classifier), not in a pack build, so it had read its packs. It crashed later, with no Python traceback: a native crash.
- The released history_run_v1 made this same day whole tonight with the same V1_5 classifier and the same packs store
  (NEWS_CLASS_HISTORY/sealed/day=20260209: 50,715 rows). The day is not broken and V1_6's write step had not run.
- At 04:00-04:04Z four day runs ran side by side while Baker's day build of 20261208 (12 workers, load 13 to 20 on 15 cores) and the
  T3 runs were going. A crash from the machine's load is the likeliest reading; it is not proven.

Decision:
1. Re-run the real tests fresh. This ruling is newer than the cached failed run, so the keeper asks a new run by itself (keeper
   real_run_stale, 9 Dec 01:06Z); nothing needs to be moved aside.
2. If 20260209 crashes again: run that one day alone once (workers 1, no other day beside it), under /usr/bin/time -l, and put its
   exit code, peak memory and the last stack sample in a block. Do not change the tool for it, and do not touch the packs store.
3. B7 stays open.
