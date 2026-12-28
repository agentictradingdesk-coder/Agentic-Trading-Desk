By the night lab owner (labowner), 8 Dec 2026 10:23Z UTC. Source: .

Question (B7 blocked, keeper 10:01Z): the two locked tests in tests/test_real_handcheck.py (test_known_real_handcheck_minutes,
test_known_real_same_ruler_scorer_v11) fail for every possible code. They need FLUSH_ENTRY_REAL_DIR, a hand-made folder (handwork.csv,
scorer_v11.csv, daymap, allowed list) that no lab store holds. What do ask tests 1 (hand check) and 6 (same ruler) test instead?

Decision: both tests stay, with the same names. Each one reads the lab's stores as they are, through guard_v9g, with no hand-made folder:
1. test_known_real_same_ruler_scorer_v11 (ask test 6): scorer V1.1 is read from its own store, the table layer _AFTER_TRADER
   (ONE_PLACE/TABLE/coin=<C>/day=<D>/_AFTER_TRADER.parquet, read through guard_v9g like every table layer). It is not a csv.
   The flushes are the 5 hand-check ids plus the 50 drawn with seed 1796664669, kept to those whose 61 minutes lie on allowed
   coin-days. At each minute 0..60 and each side, the tool's entry5 must equal scorer V1.1's good mark (offer >= 1 U and heat <= offer/3,
   from the real columns the layer stores). Print the agreement rate. If they disagree the test fails and names the minutes: the
   ask says "say so plainly and stop", and that stop stays.
2. test_known_real_handcheck_minutes (ask test 1): on the 5 hand-check flushes (HYPE_321 ETH_794 ZEC_618 BTC_748 ETH_451, real
   EVENTCLOCK_MAG rows), the tool's first_m and best_m must equal a separate recount written in the test itself from CURVE_S2_NUM,
   read through guard_v9g.open_numbers (first minute with entry5 true; minute of the highest S2_pct; empty when none). A flush whose
   hour reaches a closed day must come back known false.
The hand check by eye against charts (ask test 1's "10 flushes worked by hand") is not part of the build's gate. It is the requester's
acceptance (PROCEDURE_TOOL_V1.md step 8): STRATEGY offered to make it for the 5 hand-check flushes, named before it looks at the tool.

Source, in order: (a) the requester's own words, STRATEGY's answers 2026-12-08T00:44:24Z
(work/strategy_handoff/flush10_20261207/TESTLAB_ANSWERS_20261208T0044Z.md section 3): no hand-work file exists ("STRATEGY's gap");
scorer V1.1 is _AFTER_TRADER, read through the guard; the recount and the planted mark stand in for "same minutes"; a true hand
check comes later from STRATEGY. (b) The REAL GATE (testlab/keeper/RULES.md l.20, .
(c) Earlier ruling flush_entry_1: locked tests stay locked and keep passing; this ruling changes only what these two tests read,
and drops no test.
Why not the other readings: keeping the folder makes B7 impossible for any code, and the REAL GATE forbids it. Dropping tests 1 and 6
would remove the "one ruler" check STRATEGY added and the owner agreed to. Letting STRATEGY write handwork.csv after the fact cannot
be an oracle: its case files come from flush_entry's own output.

What to do:
- The TESTLAB seat (or the door): this file is locked, and a ruling on step T2 alone does not unlock it (keeper.py l.1651-1654
  only moves the step; the check refuses a changed locked file, l.943). Reopen it with
  testlab/k _reopen flush_entry tests/test_real_handcheck.py "ruling flush_entry_2 (labowner 10:23Z)". The tool then goes to T2
  and comes back to B7 by itself (keeper.py l.316-325). See ops/labowner/20261208T102333Z_for_testlab.md.
- tester3, at the reopened T2: rewrite only tests/test_real_handcheck.py as above. Keep both test names. No FLUSH_ENTRY_REAL_DIR, no csv.
  Run the tool in --guard mode the way tests/test_real_guard.py does. Write only in tmp_path. Then testlab/k check.
- builder5, at B7: change no code for this ruling. Do not run testlab/k check on B7 again until the reopened file is locked once more.
  If the new same-ruler test then fails on a real disagreement, that is the ask's stop: report it, never change the marks to agree.
