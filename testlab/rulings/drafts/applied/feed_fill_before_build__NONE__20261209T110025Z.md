By the night lab owner (labowner), 9 Dec 2026 11:00Z UTC. Source: 
(). Also :
only money and live trading go to him.
Newest ruling read: ruling 11 (testlab/rulings/feed_fill_before_build_11.md).

## The block
V1 held a third time (10:57Z): real_first fill rc 3; the printout shows a list of 7 Dec trades zips (ICPUSDT ... LINKUSDT)
then "HELD fill rc 3". Asked: why does feed_refill report 2026-12-07 zips as open.

## What I read
- The list in the printout is NOT feed_refill's open list. It is the report's "files" list: the zips feed_refill found,
  checked (sha256 against .CHECKSUM) and read (feed_v16_refill.py l.123 files.append after a good fetch;
  run_vision_refill_v1.py l.40 writes 'files' before 'open'). judge/recount_real.py l.190 prints only the first 1500
  characters of REFILL_REPORT_<D>.json, so the cut falls inside "files" and "open" is never shown. ICP..LINK 7 Dec zips
  are fine.
- "fill rc 3" does not prove a trades zip is missing. feed_refill.sh l.159 returns 3 when EITHER runner is not 0: the
  trades runner (rc 3 = open, rc 1 = error) OR the aggTrade runner (run_vision_aggrefill_v1.py, its own cache CACHE_AGG).
  The tool (src l.369-372) reads any rc 3 as "WAIT" and names the first coin of the trades report's open, or "unknown".
- The second half (20261208) passed with fill rc 0 in the same runner, so the network and the settings copy work.
  The first half differs only by the archive-extracted FEED_ROOT and the 7 Dec marks; no live REFILL_REPORT_20261207.json
  exists to compare (${DATA_DRIVE}/research/current/feed_refill holds only 20261208's).
- Not read: CACHE_TRADES / CACHE_AGG on SEAGATE8 (refused to my shell) and the run's scratch (deleted at the end).

## Decision
1. The third hold is a judge printout fault (tester's file), not a verdict and not a tool fault yet. Ruling 9 point 3
   stands: a held run is not a FAIL.
2. The judge must name the cause in a short summary that survives the keeper's cut. In show_why_held, instead of the
   first 1500 characters, print from REFILL_REPORT_<D>.json and REFILL_REPORT_AGG_<D>.json (each if written) only:
   rows, ids, open (whole list), open_ids, unfillable_ids, and the count of files; plus the last "trade rc" and
   "aggTrade rc" lines of feed_refill's run log under the scratch OUT (refill_home). Put that summary, in under 400
   characters, INSIDE the final "HELD ..." SystemExit text, so it is the last thing on stderr.
3. One more run (the fourth) through the keeper's runner. Then, by what the summary names:
   a. Trades open is not empty, coin X, day 2026-12-07 or 2026-12-06: block with the open list word for word. I rule on it
      (a 404 on a day that Binance has published is not a WAIT).
   b. Trades open is empty and trade rc 0, but aggTrade rc is not 0: the trades fill is complete; the rc 3 is feed_refill's
      aggTrade half, which this tool does not merge (ASK meaning 11). Block with that text; it is a contract matter
      (step 2 reads feed_refill.sh rc 3 as "trades zip not out"), and I rule it to B5 then.
   c. Both runners rc 0 but the tool still exits 3: a tool fault; block with the WAIT file's line.
   d. A verdict on both halves: it stands.
Why not the other readings: ruling now that the 7 Dec zips are "not published" would be false (they were read); sending
the tool back to B5 now would change the contract on a guess, since case (a) needs no contract change.

What to do (tester3): change judge/recount_real.py show_why_held and the HELD message as in point 2 (no other change),
then testlab/k check at V1, once. If it holds, block quoting the summary.
What to do (builder3): nothing.
