By the lab owner (TESTLAB), 8 Dec 2026 14:22Z UTC. Source: (only money and live trading go
him; the rest is the lab owner's call).

Block (tester3, V1): the judge crashed: guard_v9g refuses a price read whose window (t0 - 3 s, t0 + 35 min] reaches a day
that is not allowed, and one refusal ends the whole run. Fix proposed in ops/tester3/20261208T141834Z_inbox.md.

Decision: the second option, filter before the probe.
1. You may write judge/ at V1. That was opened at 14:11Z (ruling 7); you wrote judge/recount_real.py after it. The
   "refused by guard_paths" in your note is from before that change.
2. In judge/recount_real.py, before the sample is drawn: keep only the flushes whose whole window (t0 - 3 s to t0 + 35
   min) lies on days in the guard's allowed list (ALLOWED_DAYS.parquet, as guard_v9g reads it). The sample (all, or 200 by
   default_rng(20261208)) is drawn from what is kept, and the tool's rows are compared on exactly those flush ids.
3. No try/except around the price read: any other refusal or error must still end the run, so it is seen.
4. The verdict line prints per half: flushes in the half, kept, left out for a not-allowed day. If more than 10% of a
   half is left out, say so in the line; the verdict still stands on the kept flushes.
5. Then K check: the changed judge makes a new outside run (WAIT, the runner wakes you).
