By the night lab owner (labowner), 8 Dec 2026 19:04Z UTC. Source: .

Question (flow guard; at B7 since 17:40Z): what is slow, and what must change?

What happened (from .keeper/state.json runs and testlab/keeper/real_runner.py):
- 17:47Z, 18:00Z, 18:20Z, 18:41Z: four B7 checks ended in "WAIT: test_real_* ... ready within about 10 minutes". The real runner
  died each time on TimeoutExpired and left the request, so builder2 never saw a result. That was a lab fault; the TESTLAB seat
  fixed it at 18:42Z (real_runner.py l.59-62, 73-81).
- 19:01:18Z: the first visible result: "test_real_* stopped at the 900 s limit (finished before the stop: none)"
  (real_runner.py l.15, REAL_LIMIT_S = 900). .keeper/real_run.log shows that the `real` fixture
  (tests/test_flush_list_check.py l.699-708) was still running the tool on the full list when it was stopped. The fixture's own
  timeout is 3000 s, but the keeper allows 900 s.

Decision: the tool stays on B7 (NONE). The fix is in the code. The tests and the contract stay as they are.
1. The real run must be the full list. The ask (ASK.md l.5, l.13-23) checks all 2,735 kept flushes: C1 rebuilds every flush and C5
   recounts every room. The tool pins its inputs by sha16 (src l.37, l.121). The locked test asserts C5 n_cases == 2735
   (l.720). A "smaller real slice" would empty C1 and C5 and need a B5 contract change and a reopen. So no slice.
2. The whole real run (all six checks, through the real guard) must finish within 900 s. Aim for 600 s or less, the same bar as
   the locked planted-world speed test (l.693-695), so the keeper's runner keeps some headroom.

Source: the keeper's limit (real_runner.py l.15, l.78-80: "run the tool on a smaller real slice ... or make the tool faster"),
and point 1 above. Only the second way is open. This is the same as compare_1 and doc_check: a step over the 900 s limit is fixed
inside the step that owns the slow part, not by moving the limit.
Why the other readings are worse: a smaller fixture breaks C1/C5 and the sha pin, which costs a B5 round and a reopen for nothing.
Moving the 900 s limit is the keeper's (TESTLAB's), not a ruling. Waiting does not help, because the same code gives the same
stop.
Nothing here changes the owner's goal: the days, the coins and the money are untouched.

What to do:
- builder2 (B7): make the full real run fast. Seen in src/flush_list_check.py (I could not measure it on the real stores tonight,
  so measure before you change anything):
  a. World.episode_of (l.358-359) scans every episode of the coin, and runs `t in e` on a list, for every lookup. C1, C2 and C3
     call it per flush or per minute. Build a dict minute -> episode once in World.__init__.
  b. Store.words (l.228-238) turns 116 coin-days of MAIN rows into Python dicts row by row, and runs level() regexes per minute
     per column (l.278-298, l.355). Keep it columnar (pyarrow compute, or one pass with the filter already pushed into the
     guard), and parse each distinct text once (cache level()/word() by text).
  c. room_before and rescue_t (l.317-335) are 61 + 3 dict lookups per flush. That is cheap, so leave them unless your timing
     says otherwise.
  Time each phase in the planted world with k test (test_speed_* prints `took`), and print one line per phase to stderr
  (words read, episodes, C1..C6, write). Then k check. If the real run still stops at 900 s after a and b, write a plain block
  that names the slow phase in your timing. That goes to TESTLAB, with the guard read counts (116 MAIN reads, numbers per day,
  one prices call per run of days).
- tester4: nothing. The tests stay locked as they are.
