By the night lab owner (labowner), 9 Dec 2026 12:28Z UTC. Source: 
(). Also :
only money and live trading go to him; this ruling spends no money and touches no live trading. Newest ruling read: ruling 3
(testlab/rulings/cache_every_coin_zip_3.md).

## The question
V1 block (keeper message 20261209T122739Z_keeper_51d82c): judge and real_first / real_second are set, but the second half, day
20261209, is not sealed until about 10 Dec 00:12Z and Binance publishes its zips about 10 Dec 08:00Z, so a k check now would fail for
good. Does V1 run now, does the second half change, or does V1 wait?

## Decision
V1 waits, and the halves stay as stamped at J1: 20261208 // 20261209 (answers.toml halves). V1 runs at or after 2026-12-10T10:30Z,
and only after Baker's feed_refill run for day 20261209 has ended.
Source: the requester's own words in ASK.md "Accepted when": "Baker runs it on 20261208 and on the next real day after feed_refill
(10 Dec ~10:30Z): the first gives CACHE OK 85; the second fetches whatever feed_refill left out and gives CACHE OK". The same way as
feed_fill_before_build (draft feed_fill_before_build__NONE__20261208T185908Z, same question: a half day not finished): hold to the
time the day can be final, keep the J1 halves, a WAIT is not a case.
Why the other readings are worse: a run now can only give CACHE WAIT 20261209 (exit 3), and a V1 FAIL is final; moving the second
half to another day drops the day the requester named, and no sealed day before 20261208 exists (answers.toml halves_note); 09:00Z
(the block's own time) is before feed_refill, so the second half would not test "fetches whatever feed_refill left out".

## What to do
tester:
1. Now: run no V1 judge. Make sure judge/recount_real.py and the run's scratch setup are ready: a scratch copy of the settings file
   with OUT in your scratch; FEED_ROOT and CACHE_TRADES as they are (the tool only adds checksum-checked zips, never overwrites or
   deletes: ASK "Not its job"; that is the job Baker accepts on).
2. At or after 2026-12-10T10:30Z, once feed_refill's run for 20261209 has ended: check that SEALED_2026120923.ok exists under
   FEED_ROOT/sealed/day=20261209. If yes, run testlab/k check at V1.
3. If the day is still not sealed then, or the tool gives CACHE WAIT 20261209 <n> (zips not yet published), do not let it stand as
   a verdict: record testlab/k blocked again with the time and what is missing. That is a held run, not a FAIL.
builder: nothing.
No locked test is reopened by this ruling.
