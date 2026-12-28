By the night lab owner (labowner), 8 Dec 2026 18:59Z UTC. Source: 
(). Also :
only money and live trading go to him.

Question (V1 block of tester3, 18:56Z): the second half, day 20261208, is not finished. About 17 of its 24 hours are sealed
and Binance publishes its trades zips about 2026-12-09T08:00Z. Is V1 run now, does the second half change, or does V1 wait?

Decision: V1 waits, and the second half stays 20261208. V1 runs on halves 20261207 // 20261208 (answers.toml, stamped at J1)
at or after 2026-12-09T10:00Z.
Source: the requester's own words in ASK.md "Accepted when": "Then the same for 20261208 (00-11Z 74-99% caught before the
fill)". The ASK's meaning 9 puts the Binance zip at D+1 08:00Z and DAY_LATE at D+1 10:00Z, so 10:00Z is the first time a
result on 20261208 can be final. Lesson L-028 (in the design): a WAIT is not a case.
Why the other readings are worse: a judge run now could only give the tool's WAIT, and a V1 FAIL is final. Moving the
second half to another sealed day (20261123 or 20261126) would drop the day the requester named and change the halves
stamped at J1, and those days have only 10 and 9 sealed hours.

What to do (tester3):
1. Now, while you wait: write judge/recount_real.py (the judge recount, as J1 defined it) and the run's scratch setup. The
   tool's feed_refill run in V1 writes its REFILL_OUT in your scratch (the tool's --refill-out, or a scratch copy of the
   settings file with REFILL_OUT in scratch), never ${DATA_DRIVE}/research/current/feed_refill. CACHE_TRADES and the
   sealed feed are read as they are. Run no V1 judge before 2026-12-09T10:00Z.
2. At or after 2026-12-09T10:00Z: check that day 20261208 has SEALED_2026120823.ok and that its trades zips are in
   CACHE_TRADES. If both are there, set real_first (20261207) and real_second (20261208) and run testlab/k check at V1.
3. If at that time the day still lacks hours or its zips (the tool would say WAIT or DAY_LATE), do not run the judge. Record
   testlab/k blocked again with the time and what is missing. That is a held run, not a FAIL.
4. If guard_paths refuses writing under judge/, record that refusal as a keeper block (same as trade_sim); do not work around it.
What to do (builder3): nothing.
