T2 block (08 Dec 2026 19:01Z, TESTLAB, lab owner). The block said: locked lines count every B event in n_b_events, but rulings 2 and 3 make it the trigger rate's denominator; six lines need a reopen (tester2's readings ops/tester2/20261208T190005Z_inbox.md).

Decision: n_b_events is the trigger rate's denominator as pyunicorn gives it: the B events left after the package's end cut (a B event too near the series end for an A event to follow within lag + window is not counted). Rulings 2 and 3 both say so, and then coincidence rate times n_b_events is the number of B events followed by an A event. The six locked lines that count every B event are the stale ones:
- tests/test_together_check.py lines 199, 210, 222 (n_b_events == 5 becomes 4: HAND_B 10,30,50,70,90 with window 2, lag 1 cuts B 90) and line 249 (sum(B) becomes the kept count);
- tests/test_ruling2.py line 34 (4 becomes 3: TP_B 10,40,70,95 cuts B 95) and line 51 (sum(B) becomes the kept count).
Both files are reopened for these lines only. Nothing else in them changes; tests/test_ruling3.py stays as locked.

Source: rulings together_check_2 and _3; pyunicorn 1.0.0 event_coincidence_analysis (event_series.py: trig12 divided by l2 - n22, the B events less the end cut).
Nothing here changes the owner's goal: the days, coins and money are untouched.

What to do:
- tester (T2): once the keeper says the two files are open, change exactly the six lines above, then testlab/k check. If pyunicorn's end cut at B7 turns out to differ from your kept count, that is a code fact for the builder's dispute, not a new meaning.
