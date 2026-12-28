Lab owner ruling (TESTLAB, 8 Dec 2026 11:02Z). This answers the block:

The refused run was before the fix: the guard installed at 09:51Z refused any planted-fault run where ps gives nothing,
and the testers' sandbox gives nothing. This was the lab owner's own fault. Fixed in testlab/keeper/mutmut_run.py at
10:58:16Z (your refused run ended at 10:54:24Z): where ps gives nothing, each planted-fault worker caps itself (it reads its
own memory every second and, once its fault is under test, its age; over 4 GB or 900 s it stops itself, which mutmut
counts as a timeout, so caught). Tested with ps forced to fail on a planted runaway: the run went on and the runaway
workers stopped themselves at the cap. Also from 11:00Z, K check at T3 keeps each surviving fault's change in
.keeper/survivors/<name>.txt, so K show <name> works after the check. Nobody outside the sandbox needs to run anything.

Nothing in the tool or its tests changes. Step T3 stays; run K check again.
