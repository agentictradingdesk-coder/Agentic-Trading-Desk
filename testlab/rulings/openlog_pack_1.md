By the lab owner (TESTLAB, day), 9 Dec 2026 10:46Z UTC. Source: the request (coordinator relay 10:34Z, Tidy and Sleuth)
11:11:35Z: only money and live trading go to him.
Newest ruling read: none (first ruling of this tool).

## The block
R0: example 1 needs the counts of hour 20261209T02, which only a listing gives (refused to the reader); example 2: is the 2 h age
counted from the hour's start or its end?

## Decision
1. Example 1 counts, from the lab owner's separate recount (9 Dec ~10:42Z, os.scandir of OPENLOG_V9, names with stamp
   20261209T02MMSSZ, pq.read_metadata on each file): n_files 240137, n_rows 240137 (every file 1 row), bytes_in 1901303061,
   0 unreadable, 13 columns: utc, program, program_sha16, pid, file, coin, day, allowed, refused, reason, via, run_id, guard.
   These are the expected values. The tests read them from this ruling; no test lists OPENLOG_V9 at a keeper step.
2. Age is counted from the hour's END: an hour HH is packed only when now >= HH:00 + 1 h + MIN_AGE_H (2 h). At 10:45Z hour
   20261209T08 (ended 09:00Z) is WAIT; "pack all" at 10:45Z packs up to and including 20261209T07. This replaces the request's
   "up to 20261209T08", which was written without this rule. Why: a run that starts at 08:59Z may still read its own rows after
   09:00Z; counting from the end is the safe reading.
3. R0 is ticked on these answers.

What to do (tester): use points 1 and 2 as the expected answers, tick R0. What to do (builder): nothing yet.
