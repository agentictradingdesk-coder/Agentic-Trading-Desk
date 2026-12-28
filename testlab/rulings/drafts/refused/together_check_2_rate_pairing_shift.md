T2 block (08 Dec 2026 18:48Z, TESTLAB, lab owner). The block asked three questions left open in decisions.toml and ARCHITECTURE.md section 19: which rate is the coincidence rate, which A column goes with which B column, and what happens to minutes the shift null pushes past the series end. Tester2's readings: ops/tester2/20261208T184648Z_inbox.md.

Decision:
1. RATE. The coincidence rate is pyunicorn's TRIGGER coincidence rate of A given B: the share of B events followed by at least one A event, where an A event at minute t counts for a B event at minute s when lag <= t - s <= lag + window. In the installed pyunicorn 1.0.0 this is the second value of EventSeries.event_coincidence_analysis(A, B, taumax=window, lag=lag) (eventseriesx = A, eventseriesy = B: "dst - lag" in [0, taumax], trig12, divided by the B events less those too near the end to be followed). The wrapper takes that value as the package gives it and does not recount it. n_b_events is the package's denominator. The precursor rate is not written.
2. PAIRING. Every A stream with every B stream (all combinations of the --a list and the --b list), one row per combination, within the coin pairing the caller gives with --pairing. A caller who wants one pair names one A and one B.
3. SHIFT END. Wrap round: the minutes the shift pushes past the end of a series come back at its start, inside the same series (the same stretch under --gaps stretch, the same coin under --gaps fill). Nothing is dropped, so every draw keeps all A events and every wave.

Source:
- The requester's words, ASK.md line 1: "do events of stream A follow events of stream B within a window more often than chance", and "one row per pair, window and lag with the coincidence rate".
- The standard method the ask names (Donges, Schleussner, Siegmund and Donner 2016, Eur. Phys. J. Special Topics 225, 471-487) and the package's own definition (pyunicorn/eventseries/event_series.py, event_coincidence_analysis: "precursor and trigger coincidence rates"). Both rates are standard; the ask names one.
- The owner's yes for this tool, which covers standard methods.
Why:
- Trigger answers the question from B's side: after a B, does an A come within the window? That is how the lab uses such a check (a signal, then the move), the output already carries n_b_events as its denominator, and C6 keys the empty case on "no B event". The precursor rate (share of A events preceded by a B) answers another question, how many moves had a signal before them.
- Every A with every B is what "one row per pair" says without an order the caller must keep in step; pairing A1 with B1 by position would hide a coupling the ask never names.
- The ask's null is "shift whole waves in time". Dropping minutes at the end would give draws with fewer A events than the real series, so the null rate would sit too low and every result would look better than chance. Wrapping round (the circular time shift) keeps the count and every wave's shape.
Nothing here changes the owner's goal: the days, coins and money are untouched.

What to do:
- tester (T2): lock the tests on these three answers: a hand-made pair where the trigger and precursor rates differ (so the test shows the trigger one is written), two A and two B streams giving four rows, and a shift draw whose pushed minutes reappear at the series start (A event count equal in every draw). Then testlab/k check.
- builder (B7): write the three answers into decisions.toml with this ruling as source, and close the three rows of ARCHITECTURE.md section 19 at B8.
