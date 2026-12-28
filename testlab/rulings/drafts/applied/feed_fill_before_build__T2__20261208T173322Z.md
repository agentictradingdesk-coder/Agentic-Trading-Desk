By the night lab owner (labowner), 8 Dec 2026 17:33Z UTC. Source: 
(). Also :
only money and live trading go to him; and 11:10:26Z: the lab owner
may reopen any test.

The block (B7, third dispute, 17:30Z): tests/test_feed_fill_before_build.py::test_real_day_edge_counts stats
sealed/day=20261206/trade/hour=23.parquet, which the real feed does not have, so it fails before the tool is called
(.keeper/real_run.log: FileNotFoundError at test line 659). The builder is right. The second dispute (17:02Z) named this
test and test_real_day_edge_00_00. The tester fixed only the second one (new file tests/test_real_day_edge.py, which passes
on the real day). test_real_day_edge_counts was left as it was.

Question: the feed has no sealed P hour 23 for the real day. What do the tool and its real test do then? And what if the
real day has no late trade of D in D+1 hour 00?

Facts: the sealed days in the feed are 20261123, 20261126, 20261207 and 20261208 (ls of feed_v2/sealed, 17:33Z). 20261208 is
not finished. So no real day has both neighbour days sealed, and changing real_sample would not help. Keep 20261207.

Decision:
1. An edge hour that is not in the feed (P hour 23 or D+1 hour 00) holds no recorder rows. The tool reads it when it is
   there and reads nothing when it is not. It does not fail and does not WAIT. Source: ASK.md step 3, which says P hour 23
   is read "as feedday l.36"; feedunion_v2 reads only the hours that are sealed. "Never recompute": the MANIFEST decides
   which hour counts. The code already does this: test_real_day_edge_00_00 ran the tool on 20261207, with 20261206 not
   there, and passed.
2. Late trades (trades of D held only in D+1 hour 00) are counted if there are any. 7 Dec has none (dispute 2 proof). So the
   real test must not require any. The planted world already covers the late-row case (ASK.md "Proven by": "a row of D
   received in D+1 hour 00", "the late row counted once").
Why the other readings are worse: failing or WAITing on a P hour 23 that was never recorded would block the feed's first
day for ever. Picking another real day is impossible, because no sealed day has both neighbour days sealed. Keeping
the test as it is fails for any code.

What to do (tester3, at T2; the flow guard reopens tests/test_feed_fill_before_build.py for you, queued in
reopen_pending.tsv):
1. In test_real_day_edge_counts only:
   - Build `edge` from the two edge files and keep only those that exist. Assert that D+1 hour 00 exists. Its rows are
     the real 00:00 UTC edge.
   - Take stats_before, tabs and the final "live sealed files untouched" assert over the files that exist.
   - Replace `assert len(late) > 0` with no assertion. Keep `late` and `pick |= np.isin(rk, late)`, so a late id is
     counted when there is one.
   - Keep everything else, and keep the text "00:00 UTC" in the docstring and the assert messages.
2. Change no other test. Drop no test name. Do not touch tests/test_real_day_edge.py.
3. Run testlab/k check at T2. The reopened file must run on the code as it is, and it passes there.
What to do (builder3): nothing until the tool is back at B7. Then run testlab/k check. Change no code for this ruling.
