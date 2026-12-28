By the night lab owner (labowner), 8 Dec 2026 18:49Z UTC. Source: .

Question (the block at T2, tester2, ops/tester2/20261208T184648Z_inbox.md): ARCHITECTURE.md section 19 and decisions.toml leave three meanings open "for the judge at B7", but the judge is tests, so no judge receipt will come:
(a) which pyunicorn rate is the coincidence rate of "A follows B": trigger or precursor;
(b) which A stream goes with which B stream: every A with every B, or A1 with B1 in order;
(c) shift null: minutes pushed past the end of the series wrap round to its start, or are dropped.

Decision:
1. RATE: the coincidence rate is the TRIGGER coincidence rate of B to A: the share of B events followed by at least one A event within [lag, lag + window] (Donges et al. 2016). In pyunicorn 1.0.0 it is the trigger rate that event_coincidence_analysis returns with B as the triggering series; the wrapper takes that number and computes no rate of its own. n_b_events is its denominator. Precursor is not written.
2. PAIRING OF STREAMS: every A stream with every B stream (the cross product of the --a list and the --b list), crossed with every window and every lag, and with the coin pairs --pairing gives. A caller who wants one pair gives one A and one B. Lists of different lengths are allowed.
3. SHIFT NULL END: wrap round. The shift is circular inside the one series being shifted: a minute pushed past the end comes back at the start of the same series (with --gaps stretch, the same run of back-to-back minutes; with --gaps fill, the coin's series). The number of A events never changes under a draw. Nothing wraps across a gap or into another coin.

Source:
- The requester's words, ASK.md line 1: "do events of stream A follow events of stream B within a window", "Output: one row per pair, window and lag with the coincidence rate" (one rate), and "shift whole waves in time".
- The standard method the ask names: event coincidence analysis (Donges, Schleussner, Siegmund and Donner 2016, Eur. Phys. J. Special Topics 225, 471-487; pyunicorn EventSeries.event_coincidence_analysis, which returns precursor and trigger rates for both directions, pyunicorn/eventseries/event_series.py l.768-791). There the trigger rate is worded "the share of B events followed by an A event", the ask's own verb "follow"; the precursor rate is worded with "preceded".
- The standard surrogate for a whole-series time shift: the circular (cyclic) time-shift surrogate, which keeps every event and every wave shape and only breaks the timing between A and B.
- The contract as it stands: answers.toml output_row and claims C2 and C6 already name the trigger rate and key the empty case on "no B event"; key_columns carry stream_a and stream_b, as window and lag lists are already crossed.
- The owner's yes for this tool (ASK.md line 16), which covers choices from the ask's words and its standard methods.

Why the other readings are worse:
- Precursor: the ask names "follow", the trigger rate's word; it would contradict answers.toml C2/C6 and the n_b_events column and send a finished contract back to B5 for nothing. Both rates: the ask names one coincidence rate, and two would change the schema.
- A1 with B1 in order: it needs equal list lengths, a refusal the ask never names, and it treats the streams unlike window and lag, which are crossed.
- Dropping the minutes past the end: each draw then loses A events, so the null rate is biased low and the check calls chance "more often than chance"; it also breaks "shift whole waves" for the wave at the end.
Nothing here changes the owner's goal: the days, coins and money are untouched. The contract already agrees, so the tool stays on T2 (NONE). The tests are at T2 round 1, which the keeper re-locks at each check, so no reopen row is needed.

What to do:
- tester (T2): keep the tests on the trigger rate. Add or keep: one known test with hand-made 0/1 series where the trigger rate is worked out by hand and differs from the precursor rate on the same series (so the two cannot be mixed up); one test with two A streams and three B streams that expects six rows per coin pair, window and lag; one shift-null test showing that every draw keeps the A event count and that with --gaps stretch nothing wraps across a missing minute. Cite this ruling in the test docstrings. Then k check.
- builder (B7): add three decisions.toml entries with this ruling as their value and source (standard method: ECA, Donges et al. 2016; circular time-shift surrogate): "which rate is the coincidence rate" = trigger, B to A; "which A stream goes with which B stream" = every A with every B; "what the shift does at the series end" = wrap round inside the series. Close the three section 19 rows the same way. Check at B7 that the trigger rate you take from pyunicorn is the one with B as the trigger (XY versus YX in the return list, and which series the lag moves); that is a code fact, not a meaning, and the hand-worked test decides it.
