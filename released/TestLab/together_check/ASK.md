Build the event coincidence check. Question: do events of stream A follow events of stream B within a window more often than chance? Event coincidence analysis with pyunicorn EventSeries (window and lag from the caller), against a null that keeps the bursts (shift whole waves in time, or shuffle within the same hour of day), not the Poisson null. Output: one row per pair, window and lag with the coincidence rate, the null rate and its spread, and the share of null draws at or beyond.
Package: pyunicorn.
Analysis shelf (source: ~/volat_lab/BOOK/research/
PROBLEM_SOLVER_20261207/reports/analysis_lab.md, section 2 job J7 and section 3 step 3 and section 5). Wrap the package thinly: never
re-implement what it already does; the wrapper maps the lab's table to the package and the package's answer back to
parquet. Runs in the analysis env testlab/.venv_analysis (the keeper sets it). Input: a parquet table cut from the one big
table (everything stays in one big table; read with ONE_PLACE/code/one_table_v0_1.py) through guard_v9g
(${HOME_DIR}/volat_release/TestLab/day_guard/current/src/guard_v9g.py):
only the 116 allowed coin-days Oct 2025 - Mar 2026, look-back and look-forward included; nothing from 1 Jun 2026 on; a
disallowed day stops the run with an error. Generic: any coins, any readings named by the caller. Where a return after
costs is needed, it is worked out on read: the sum of the next minutes' one-minute moves minus the cost (measured round
trip 0.17%, HYPE 0.13%; or the table's own per-minute "cost to buy / sell $10k" when the caller asks). Output in parquet,
plus one receipt in the lab's shape (testlab/tools/receipt). Keep it small.


Owner's yes for this tool (thread message; his word to TESTLAB's question):. A design decision taken from this ask's words or the standard method it names may cite as its source. A choice the ask does not cover still needs a judge receipt or a new owner word.


## Lab owner ruling 1 (2026-12-08T10:51:11Z; testlab/rulings/together_check_1.md)
By the night lab owner (labowner), 8 Dec 2026 10:49Z UTC. Source: .

Question (the block at T2, tester2): there are three problems.
(a) The contract says "--guard is the path of guard_v9g, run as its own command through subprocess, never imported", but guard_v9g.py has no command line. It is a module: ALLOWED_CD, check, open_table, and no `__main__`.
(b) "pyunicorn not installed".
(c) real_sample is unset, so the REAL GATE (keeper.py l.1236-1290) cannot pass. Under it lies a gap: the contract's --a and --b take only boolean or 0/1 event columns, and the lab's real cut has none. In testlab/real_cases/cuts/CUT_SOL_20251014.parquet the only non-float columns are coin, t and minute_t. So no test_real_* can run the tool on a real store as it is.

Decision: the tool goes back to B5. The tests are not locked yet, so no reopen is needed.
1. EVENTS. A stream is given as `COL>=LEVEL`, `COL<=LEVEL`, or a bare `COL`. With a level, an event is every minute where the named reading is at or above the level (or at or below it). A bare COL is a boolean or 0/1 column as stored, where true or 1 is an event. --a and --b take a comma list of these, for example `--a ret_1m>=0.004 --b oi_change<=-0.002`. The level is the caller's, as the window and lag are. The tool picks no level, quantile or reading itself.
2. GUARD. Keep `--guard GUARD_V9G.py`. "Run as its own command through subprocess, never imported" means this: the tool starts one child process with its own interpreter (sys.executable). The child loads guard_v9g from the path given, as trade_sim's load_guard does with importlib.util.spec_from_file_location, and answers for each coin-day of the input whether it is in the guard's ALLOWED_CD. The tool reads the answer back, for example as JSON on stdout. The main process never imports the guard, so the guard's open-log hook and its OPENLOG_V9 writes stay in the child. A planted guard file with the same names (ALLOWED_CD, NotAllowedDay) is what the refusal test passes. The tool still refuses any time on or after 2026-06-01 itself. Write this sentence into the command field instead of the present one.
3. PYUNICORN. testlab/.venv_analysis/lib/python3.11/site-packages now holds pyunicorn and pyunicorn-1.0.0.dist-info. Take out the sentence "until it is, every run is refused with result FAIL" and the research note "not installed". If `import pyunicorn` fails in that env when you open it at B5, write a plain block naming the error. Do not work around it.
4. REAL SAMPLE. At B5, `K set real_sample` to the lab's real cuts, as predict_check does: ${HOME_DIR}/dev/AI_Trading_Team/testlab/real_cases/cuts/CUT_SOL_20251014.parquet, plus CUT_BTC_20251125.parquet, CUT_ETH_20260309.parquet and CUT_HYPE_20260101.parquet in the same folder if more coins are needed for every_coin_pair. They are cut through guard_v9g by testlab/keeper/make_real_cut.py, which is what the ask's "a parquet table cut from the one big table through guard_v9g" means.

Source:
- The requester's words, ASK.md line 10: "Generic: any coins, any readings named by the caller", and line 1: "events of stream A ... window and lag from the caller".
- The standard method the ask names: event coincidence analysis (Donges, Schleussner, Siegmund and Donner 2016, Eur. Phys. J. Special Topics 225, 471-487; pyunicorn EventSeries). It turns a continuous reading into an event series by marking every time step where the reading passes a threshold.
- The lab's own choice for the same question on rule_sweep: the owner's owner choice 3, "one reading at or above a level, or at or below it".
- The owner's yes for this tool (ASK.md line 16), which covers standard methods.
- The REAL GATE, .
Why the other readings are worse:
- Boolean columns only: the tool could not run on any real store as it is, and the REAL GATE forbids a hand-made event table.
- A quantile threshold: it would read the whole table to set the level, which is a look across all the days.
- Only crossings as events: this is not the ECA standard, and the burst-keeping null already handles runs of event minutes.
- Importing the guard in-process: this contradicts the contract's own words. Reading ALLOWED_DAYS.parquet directly would bypass the guard the ask names.
Nothing here changes the owner's goal: the days, coins and money are untouched.

What to do:
- builder (B5):
  - In answers.toml, change command (the stream form, the guard sentence of item 2, and the pyunicorn sentence taken out), input (the event columns become readings with an optional level) and the claims to match.
  - Add a decisions.toml entry "what an event is" with value = item 1 and source (ECA standard method), and say lab precedent rule_sweep D1.
  - Set real_sample as in item 4.
  - Then go through B6 (ARCHITECTURE.md: stream parsing and the guard child) and J1 as the keeper asks.
- tester (T2), after that: the test_real_* tests run the tool on the real cut(s) with streams given by a reading and a level, using columns that are really in the cut. Read the names from the real_sample receipt real_sample_schema.parquet; do not guess them. They also touch the guard's day edge. Add one known test with hand-made 0/1 series where the coincidence rate is worked out by hand, one with a bare boolean column, and one refusal test with a planted guard that leaves out one coin-day.

(This ruling answers the block: T2: guard_v9g has no command line but the card runs it by subprocess, pyunicorn not installed, real_sample unset)


## Lab owner ruling 2 (2026-12-08T18:48:39Z; testlab/rulings/together_check_2.md)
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

(This ruling answers the block: T2: T2: trigger or precursor rate, column pairing and shift end are open in decisions.toml and ARCHITECTURE section 19, the judge is tests, a choice changes every number. Readings and a recommendation in ops/tester2/20261208T184648Z_inbox.md)


## Lab owner ruling 3 (2026-12-08T18:50:06Z; testlab/rulings/together_check_3.md)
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


## Lab owner ruling 4 (2026-12-08T19:01:38Z; testlab/rulings/together_check_4.md)
T2 block (08 Dec 2026 19:01Z, TESTLAB, lab owner). The block said: locked lines count every B event in n_b_events, but rulings 2 and 3 make it the trigger rate's denominator; six lines need a reopen (tester2's readings ops/tester2/20261208T190005Z_inbox.md).

Decision: n_b_events is the trigger rate's denominator as pyunicorn gives it: the B events left after the package's end cut (a B event too near the series end for an A event to follow within lag + window is not counted). Rulings 2 and 3 both say so, and then coincidence rate times n_b_events is the number of B events followed by an A event. The six locked lines that count every B event are the stale ones:
- tests/test_together_check.py lines 199, 210, 222 (n_b_events == 5 becomes 4: HAND_B 10,30,50,70,90 with window 2, lag 1 cuts B 90) and line 249 (sum(B) becomes the kept count);
- tests/test_ruling2.py line 34 (4 becomes 3: TP_B 10,40,70,95 cuts B 95) and line 51 (sum(B) becomes the kept count).
Both files are reopened for these lines only. Nothing else in them changes; tests/test_ruling3.py stays as locked.

Source: rulings together_check_2 and _3; pyunicorn 1.0.0 event_coincidence_analysis (event_series.py: trig12 divided by l2 - n22, the B events less the end cut).
Nothing here changes the owner's goal: the days, coins and money are untouched.

What to do:
- tester (T2): once the keeper says the two files are open, change exactly the six lines above, then testlab/k check. If pyunicorn's end cut at B7 turns out to differ from your kept count, that is a code fact for the builder's dispute, not a new meaning.

(This ruling answers the block: T2: T2: locked lines count every B event in n_b_events but rulings 2 and 3 make it the trigger denominator, six lines need a reopen, readings in ops/tester2/20261208T190005Z_inbox.md)
