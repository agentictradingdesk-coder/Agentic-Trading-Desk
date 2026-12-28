Lab owner ruling (TESTLAB, 8 Dec 2026 11:01Z). This answers the block:
guard cannot list processes in the agent sandbox as ps gives nothing. Also k show still fails with no mut_copy so 56
survivors cannot be seen."

The block was the lab owner's own fault: the guard installed at 09:51Z refused any planted-fault run where ps gives
nothing, and the testers' sandbox gives nothing. Fixed in testlab/keeper/mutmut_run.py at 10:58Z: where ps gives
nothing, each planted-fault worker caps itself (it reads its own memory every second and, once its fault is under test,
its age; over 4 GB or 900 s it stops itself, which mutmut counts as a timeout, so caught). Tested on a planted runaway
with ps forced to fail: the run went on, the two runaway workers stopped themselves at 0.4 GB (cap 0.3 GB for the
test), mutmut recorded them as timeouts. The old watcher still runs where ps works.

The second part of the block (K show with no mut_copy) was a keeper fault too: the copy was cleaned up before anyone
could read it. Fixed at 11:00Z: K check at T3 now keeps each surviving fault's change in .keeper/survivors/<name>.txt
before the copy is cleaned up, so K show <name> works after the check. The 56 survivors of the last run were not kept
(the copy was already gone): the next K check keeps them.

Nothing in the tool or its tests changes. Step T3 stays; run K check again.
