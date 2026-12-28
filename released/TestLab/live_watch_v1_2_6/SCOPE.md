# Scope: live_watch_v1_2_6

## Job
The same as live_watch V1_2_5 with one change: the fast check (code/lw_fast_v3.py) "also judges how full each live file is, from the cell counts it already writes ("cells N of M")", giving "AMBER when one line of a file is under 90 % of that file's usual fill" and "RED when two lines in a row are under 50 % of it" (ASK.md, Job).

## Not its job
- "It does not restart anything, and it does not read new files: the counts are already in each fast line." (ASK.md, Not its job)
- "It does not change the lag and age rules, the slow checks, or any other part of live_watch." (ASK.md, Not its job)
- "It does not judge whether a live strategy read the empty minutes." (ASK.md, Not its job)
- It does not recompute the counts: "The counts are read from the lines the check already writes." (ASK.md, Never recompute)
- It does not restart on its own: "No restart of its own." (ASK.md, Rules that apply); it is "switched in at the next restart with its own reason, or by Scribe's switch (no live trading)" (ASK.md, Accepted when).

## Who calls it
- "Scribe (the live layer's owner) and the screens watch: a live file that stops filling shows AMBER or RED at once instead of GREEN, so the outage is seen in minutes." (ASK.md, Who uses it and for which decision)
- "Tidy's and the lab owner's alarms read the same lines." (ASK.md, Who uses it and for which decision)
- It runs as the fast check of live_watch, in place of V1_2_5's code/lw_fast_v3.py, once switched in (ASK.md, Job and Accepted when).
