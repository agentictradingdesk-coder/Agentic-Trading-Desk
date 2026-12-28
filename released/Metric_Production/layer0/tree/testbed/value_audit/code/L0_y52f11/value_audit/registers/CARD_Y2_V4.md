# Y2 track_record: the card (edition 4)

**Edition 4 (the JUDGE lane FL, 5 Oct 2026)** = edition 3 (CARD_Y2_V3.md a2df2bce0890ab3b) with: (a) the test results written into part 5 (the step 3 skill); (b) the prover's edition 3, code/prove_Y2_v3.py (6458b9c96e64e8ed): its T1, BREAK and T3 lines name the module that runs and its sha16 (prod_Y2_v2 938ccdd985ae62cc on prod_Y1_v2 3f786fafa094e138); the prover's edition 2 (prove_Y2_v2.py 6e04a263d0dd49bd) printed prod_Y2_v1 in its T1 and BREAK lines and "replayed fires" in its day() line by mistake while it ran prod_Y2_v2 on prod_Y1_v2's engine rows (its runner job 5130 checked their sha16 before the run); (c) the words of parts 1 to 5 brought to edition 3's rule 1, which edition 3 changed without its other parts: "replayed (EXHAUSTION) trigger" now reads "engine CUSUM EXHAUSTION trigger", R:<fid> and R rows read E:<fid> and E rows, the Y1 edition read is prod_Y1_v2 (CARD_Y1_V4.md), the reading and the prover are oracle_Y2_v2 and prove_Y2_v3, and OPEN-2 B reads the engine list back to its start (4 Jul 2026, 5 Jul missing) in place of the replay year. No rule, setting, case, answer or recommended option changed. Status: defined, built and tested (steps 1 to 3) on the owner's fire list.

**Reading note (spec SOURCE_SPEC_fire_list_V2 F6, F7).** The engine list is silent on 16 Sep 2026 until 10:50:27: an outage, not a quiet market. On 16 Sep, today's counts (S01 to S05) start at 10:50:27; on 17 Sep, a coin's history of D-1 (S06 to S09) holds no fade of 16 Sep before 10:50:27. Y2 cannot tell an outage from a quiet market: there its counts are thin by the rules, not wrong. BTC is never fed to the engine: Y2 has no BTC fire.

**Edition 3 (the JUDGE lane FL, 5 Oct 2026)** = edition 2 on the owner's fire-list ruling (5 Oct 2026, 04:40 UTC): the fires are the engine's CUSUM EXHAUSTION triggers, Y1 edition 3's E:<fid> rows (prod_Y1_v2); the replay is never read; Y1's positions beside ('<S>.positions_off') are never read by Y2. Rule 1 and the case coin column (R:<COIN> to E:<COIN>) changed; every other rule, setting and answer unchanged. The history Y2 reads is the engine list's, which starts on 4 Jul 2026 (5 Jul missing): the 14 days before 20 Jul exist. Producer code/prod_Y2_v2.py, reading code/oracle_Y2_v2.py, cases registers/EDGES_Y2_V3.tsv, settings registers/SETTINGS_Y2_V1.tsv (unchanged).

Edition 2 = edition 1 (CARD_Y2_V1.md) with one fault found by the independent reading (edges_check_v14 EG4 on N1 and N1a): rule 10 said every setting is NO_INPUT when a Y1 day is missing, rule 9 that S10 is always NOT_DEFINED; S10 reads no input, so rule 10 is every setting but S10, and the expected answers of N1 and N1a are S01 to S09 NO_INPUT, S10 NOT_DEFINED.

Producer Y2: 20 metrics in 10 settings. Built on Y1 fire_outcome (CARD_Y1_V4.md, prod_Y1_v2.py): its rows of the engine's CUSUM EXHAUSTION triggers (E:<fid>), nothing else. Status: defined, built and tested (steps 1 to 3) on the owner's fire list. Rulings applied: Y2 is built from Y1 on the engine's CUSUM EXHAUSTION triggers (the owner, 5 Oct 2026, 04:40 UTC; it replaces the JUDGE's application of 4 Oct, spec SOURCE_SPEC_fire_list_V2 OPEN-1 A, the replayed triggers); an earlier fire counts only when its Y1 value was known by the fire's moment (spec: a card or an outcome is known when it resolves). 10 of the 20 metrics rest on Y1 numbers that Y1 does not define (S24 of Y1) or on levels no record gives: they are one setting, S10, always empty NOT_DEFINED, with the questions in part 3. No measured number is written here: the scale is T6's.

## 1. Purpose and meaning

**What it is.** At an engine CUSUM EXHAUSTION trigger (a fade; any window: CUSUM, CUSUM_W30 or CUSUM_W40), what the earlier fades already told: of today's earlier fades, how many were resolved at 30 minutes and what share of them were in profit; how many were done at 240 minutes, their mean best move and how many had no path; of the fire's own coin, how many fades were graded, what share of its last 5 and last 10 graded fades were in profit at 240 minutes, and how many days since its last fade. Only what was known at the fire counts: an earlier fade is counted when its outcome was known (Y1's known_at) at or before the fire's moment.

**What it is used for.** Is today (or this coin) treating our fades well or badly: a run of losers says stand aside, a run of winners says the regime pays.

**How to read it.**
- 0 = the history was there and held nothing of that kind; empty = no earlier fade to take a share or a mean of (NO_HISTORY), too few for the lookback (SHORT_HISTORY), or not defined (NOT_DEFINED). Never read empty as 0.
- A share or a mean is over the counted fades only; a fade whose Y1 value is empty (no top, no file) is not counted (S05 counts the done fades with no path).
- The history is the Y1 rows the caller hands in: the day builder hands the fire's day and the day before (D-1 and D); a coin's lookback of 5 or 10 fades reaches no further back.
- Thin: early in a day the day's counts are small (a fade's 30-minute outcome is known 30 minutes after it, the 240-minute one 4 hours after).

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)






**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The scale and the limits.** Filled by the test run (T6).

**The settings.** Every setting is per fire (an engine CUSUM EXHAUSTION trigger of D, at its moment tf) or for a coin at a moment (at()). Blanks: the population (today's earlier fades of every coin, or the fire's coin's earlier fades), the lookback (today; the last 5 or 10 graded fades), the side (the fade: Y1's own side), the Y1 setting read.

| Setting | Population | Y1 setting read | Given | Metrics |
|---|---|---|---|---|
| S01 | today's earlier fades, every coin | S01 (in profit at 30 min), known by tf | the fades with a value | W.n_earlier_resolved30_today |
| S02 | as S01 | S01 | the share of them in profit, 4 decimals | W.share_earlier_paid30_today |
| S03 | today's earlier fades, every coin | S05 (the peak of 240 min), known by tf | the fades with a value (the done book) | ff_done_today_n, m12_ride_done_today_n |
| S04 | as S03 | S05 | their mean peak, 4 decimals | ff_done_mean_best |
| S05 | today's earlier fades whose 240 minutes closed by tf | S05 | the fades with no value (no path) | m12_done_no_path_n |
| S06 | the coin's earlier fades in the history | S04 (in profit at 240 min), known by tf | the fades with a value (graded) | M.n_graded_hist |
| S07 | the coin's last 5 graded fades | S04 | the share in profit, 4 decimals | M.paid_share_5 |
| S08 | the coin's last 10 graded fades | S04 | the share in profit, 4 decimals | M.paid_share_10 |
| S09 | the coin's earlier fades in the history | none (the fire list's t) | days since the latest, 4 decimals | M.days_since_last |
| S10 | not defined: always empty NOT_DEFINED | | | M.offer_decay_mean_10, M.offer_decay_mean_5, T.giveback_mean_5, T.stop_share_decay_5, ff_done_mean_close_240, ff_done_stopped15_share, ff_done_sum_close_240, m12_ride_done_mean_best, m12_ride_done_mean_close_240, m12_ride_done_stopped15_share |

m12_ride_done_today_n counts the same fades as ff_done_today_n (the ride side's done book is the fade side's, mirrored): its twin, in S03.

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | From | Days read |
|---|---|---|
| Y1's rows | prod_Y1_v2.day(day): the rows of its engine CUSUM EXHAUSTION triggers (who E:<fid>), settings S01, S04 and S05 with their as_of (= known_at); the fire list's t of each fire | D-1 and D (inputs={'Y1': {day: rows}}; day() calls Y1 itself only when inputs is None) |
| the fire | the fires of D: Y1's E rows of D (each fire's tf and coin from the engine list through the reader, as Y1); at(): the moment e and the coin | |

**Outputs**, per setting: one value per engine CUSUM EXHAUSTION trigger of D (keyed E:<fid>, as Y1), as_of its tf; and for a coin at a moment e (at()). A value is a count, a share or a mean (4 decimals, rounded once, half up), days (4 decimals), or empty with its reason.

With every value, the 8 stamps:

| Stamp | Content |
|---|---|
| producer | Y2, Y1 (prod_Y1_v2.py) and the stamper, each with sha16 |
| source | Y1's day rows by name and sha16 (the manifest of Y1's days) |
| as_of | tf, the fire's moment (a reading at the fire) |
| known_at | the latest Y1 as_of of the fades counted (each at or before tf), else tf |
| age_at_entry | at the fire: 0 |
| max_staleness | none: a count over the day |
| stale | always false |
| empty_reason | none, or the reason |

Empty reasons: NO_HISTORY, SHORT_HISTORY, NOT_DEFINED, NO_INPUT.
Flags: none (Y1's rows carry none).

## 3. Where the information comes from, and how it is processed

**Source.** Y1 fire_outcome's rows (CARD_Y1_V4.md): for each engine CUSUM EXHAUSTION trigger (a fade, our side against its trigger's dir), S01 in_profit_30 (1 or 0), S04 in_profit_240, S05 peak_240 (the largest move of 240 minutes, 4 decimals), each with as_of = known_at = t0 + its horizon, or empty with its reason (NO_TOP, NO_FILE). The fire's moment and coin: the engine list through prod_reader_fire_list_v1.py, as Y1 reads it.

**Processing.** Each line is a requirement; its ruling is in brackets.
1. The fires: Y1's E rows of D (every engine CUSUM, CUSUM_W30 or CUSUM_W40 trigger of mode EXHAUSTION of D, neither bad nor repeated, keyed E:<fid>; Y1 edition 3), each with its tf (the trigger's t) and coin; Y1's positions beside are never read. [the owner, 5 Oct 2026, 04:40 UTC]
2. An earlier fade of a fire at tf: a fade f of the history (Y1's E rows of D-1 and D) with t_f < tf. A Y1 value of f counts at tf when it has a value and its as_of <= tf. [the spec: a value is known when it resolves]
3. Today: the UTC day of tf. S01: the earlier fades of today (every coin) whose S01 counts at tf. S02: the share of them with S01 = 1, rounded once to 4 decimals, half up; none: empty NO_HISTORY. [OPEN-1]
4. S03: the earlier fades of today (every coin) whose S05 counts at tf (the done book). S04: the mean of their S05, rounded once to 4 decimals, half up; none: empty NO_HISTORY.
5. S05: the earlier fades of today with t_f + 240 min <= tf whose S05 is empty (no path: Y1 found no top or no file).
6. S06: the coin's earlier fades in the history whose S04 counts at tf (graded). [OPEN-2]
7. S07: of the coin's graded fades (rule 6), the 5 latest by t_f: the share with S04 = 1, 4 decimals; fewer than 5: empty SHORT_HISTORY. S08: the same with 10. ["paid" = in profit at 240 minutes: OPEN-3]
8. S09: (tf - t_f of the coin's latest earlier fade in the history) in days, rounded once to 4 decimals, half up; none: empty NO_HISTORY. [the fire list's t is known at the fire: no outcome is needed]
9. S10: empty NOT_DEFINED. [OPEN-4]
10. A Y1 day the history needs that the caller did not hand in (and day() could not compute): every setting but S10 empty NO_INPUT (S10 reads no input: rule 9).
11. as_of = tf; known_at = the latest as_of of the Y1 values counted, else tf; stale false; no flags.
12. at(e, coin): the settings for the coin at the moment e, with tf = e and today the UTC day of e.

**Choices no record decides** (OPEN, the recommended option first; the JUDGE applies A until the owner rules):
- OPEN-1 Today's population: A every coin's fades (the day's regime); B the fire's coin only.
- OPEN-2 The coin's history: A the Y1 rows handed in (the day builder hands D-1 and D: a lookback of 5 or 10 fades reaches no further); B every day of the engine list back to its start (4 Jul 2026; 5 Jul missing), up to 77 Y1 days per fire day (19 Sep: 4 Jul to 19 Sep, 5 Jul missing; the replay year of edition 3's text is never read).
- OPEN-3 "Paid": A in profit at 240 minutes (Y1 S04, the longest horizon; "paid30" names the 30); B in profit at 30 minutes (Y1 S01).
- OPEN-4 The 10 metrics of S10: M.offer_decay_mean_5 and _10 (Y1's offer_pp is not defined, and "decay" gives no weights); T.giveback_mean_5 (Y1's giveback_after_arm is not defined); T.stop_share_decay_5 (no decay weights); ff_done_mean_close_240 and ff_done_sum_close_240 (Y1 gives no move at 240 minutes: a Y1 edition 2 can add it); ff_done_stopped15_share (a touch of -1.5: Y1 gives -1 and -3; read by the labels DAY-BLEEDING and DAY-PAYING: a Y1 edition 2 can add the -1.5 touch, the name's level); the ride side m12_ride_done_mean_best, _mean_close_240, _stopped15_share (Y1 grades our side only: a Y1 edition 2 can add the mirrored moves).

## 4. Edge cases

Each case is a small planted input and its exact answer. The input is Y1's rows (Y2 reads nothing else): a fade is an engine CUSUM EXHAUSTION trigger of a coin at a moment t (planted as E:<COIN>_<t>) with its Y1 values S01 (1 unless said), S04 (1 unless said) and S05 (0.5000 unless said), each known at Y1's as_of (S01 at t + 1,800 s, S04 and S05 at t + 14,400 s), or empty (E). Day D = 2026-08-21, m = 12:00 unless said; times are seconds after (+) or before (-) m. The fire is the ETH fade at m unless said (tf = m); the caller hands Y1's rows of D-1 and D.

**Shared input cases (Y2 is built on Y1):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N1 | the input empty | no Y1 rows handed in for D-1 | S01 to S09 empty NO_INPUT; S10 empty NOT_DEFINED |
| N1a | no input for D | at(): ETH at +0, no Y1 rows for D | S01 to S09 empty NO_INPUT; S10 empty NOT_DEFINED |
| N2 | the input 0 | earlier fades with S01 0 (SOL at -3,600, XRP at -2,000) | S01 2; S02 0.0000 |
| N3 | at the edge of known | SOL at -3,600 (S01 known at -1,800), XRP at -1,800 (known at m), ADA at -1,799 (known 1 s after m); S01 of XRP 0 | S01 2; S02 0.5000; S01 known at m |
| N4 | across 00:00 | m 00:00; SOL at -60 (23:59 of D-1) | S01 0 (yesterday's); S09 of SOL's fire not read; S09 empty NO_HISTORY |
| N5 | the read at a fire | the fire at m; nothing earlier | S01 0; S02 empty NO_HISTORY; S03 0; S04 empty NO_HISTORY; S05 0; S06 0; S07 and S08 empty SHORT_HISTORY; S09 empty NO_HISTORY; S10 empty NOT_DEFINED; known at m, not stale |
| N6 | too little history | 4 graded ETH fades | S06 4; S07 empty SHORT_HISTORY |
| N7 | earlier fades with no value | SOL at -3,600 with S01 empty | S01 0; S02 empty NO_HISTORY |
| N8 | a value known after tf | SOL at -1,799 (S01 known 1 s after m) | S01 0 |

**Y2's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | the done book | SOL at -14,400 (S05 0.6000, known at m), XRP at -14,399 (known 1 s after) | S03 1; S04 0.6000 |
| E2 | the mean | SOL at -20,000 (0.1), XRP at -19,000 (0.2), ADA at -18,000 (0.4) | S03 3; S04 0.2333 |
| E3 | no path | SOL at -14,400 with S05 empty | S05 1; S03 0 |
| E4 | no path, not closed | SOL at -14,399 with S05 empty | S05 0 |
| E5 | the coin's graded fades | ETH at -20,000 and -15,000, SOL at -20,000 | S06 2; S07 empty SHORT_HISTORY |
| E6 | the 5 latest | ETH at -30,000 to -25,000 every 1,000 s, S04 1, 1, 0, 1, 0, 1 in time order | S06 6; S07 0.6000 |
| E7 | the 10 latest | ETH at -40,000 to -31,000 every 1,000 s, S04 1, 0, 1, 1, 1, 0, 1, 1, 0, 1 in time order | S08 0.7000; S07 0.6000 |
| E8 | days since the last | ETH at -43,200 | S09 0.5000 |
| E9 | from D-1 | ETH at -129,600 (00:00 of D-1) | S09 1.5000 |
| E10 | beyond the history | ETH at -129,601 (23:59:59 of D-2: not handed in) | S09 empty NO_HISTORY |
| E11 | yesterday is not today | SOL at -50,000 (22:06:40 of D-1, S01 known by m) | S01 0; S03 0 |
| E12 | days rounded | m 00:00; ETH at -60 | S09 0.0007 |
| E13 | not graded | ETH at -20,000 with S04 empty | S06 0 |
| E14 | at a moment | at(): ETH at +30; ETH at -3,600 | S01 1; S09 0.0420 |
| E15 | two fires | the fire at m and SOL at +600 | two rows |

N3 by hand: SOL's S01 is known at -1,800 and XRP's at m (as_of = tf counts), ADA's 1 s after m (not counted): 2 fades, one in profit (SOL 1, XRP 0): 0.5000. E2: (0.1 + 0.2 + 0.4) / 3 = 0.23333, so 0.2333. E7: the 10 latest hold seven 1s: 0.7000; the 5 latest (1, 0, 1, 1, 0 reversed: -35,000 to -31,000 hold 0, 1, 1, 0, 1): 3 of 5. E12: 60 / 86,400 = 0.000694, so 0.0007. E14: (30 + 3,600) / 86,400 = 0.042014, so 0.0420.

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case's Y1 rows (built by code/prove_Y2_v3.py from the plant grammar of code/oracle_Y2_v2.py) handed to the producer: day(D, inputs) and the row of the case's fire, or at() | every setting the case is about gives its exact answer, stated stamps |
| T2 Two readings | each case through the independent reading (code/oracle_Y2_v2.py), before building: edges_check_v14.py --card | it equals the hand answer |
| T3 Real day | 17 Sep (20260917): Y1's rows of 16 and 17 Sep (prod_Y1_v2.day), every setting at every engine CUSUM EXHAUSTION fire of 17 Sep, against the independent reading on the same Y1 rows | every value equal, every difference explained |
| T4 Stamps and empties | every value of T3 through stamp_rows | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | the day built twice | the same hash |
| T6 Levels | from T3 | the scale written (part 1) |

**Results** (the JUDGE lane FL, 5 Oct 2026; T2, T1 and the breaks in the workspace; T3 to T5 in runner job 5130, 06:36:21Z to 06:54:35Z, 1,094 s, rc 0, log ${DATA_DRIVE}/judge_scratch/work_FL/JOB5130.log, run by prove_Y2_v2.py after the sha16 checks of prove_Y2_v2, prod_Y2_v2, oracle_Y2_v2, prod_Y1_v2, the fire-list reader and the stamper; and again in runner job 5288, 07:14:14Z to 07:28:19Z, 845 s, rc 0, log JOB5288.log, by prove_Y2_v3.py from 5130's packs (read only), after the sha16 checks of the same, the book_ticker and quotes readers and paths_v1, then the empties split by setting by work_FL/y2_split_v1.py (59c46cef7563088b)):

| Test | Result |
|---|---|
| T2 | edges_check_v14.py --producer Y2 --tag Y2 --card ../registers/CARD_Y2_V4.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES Y2: 24 cases, 10 settings: PASS (0.0 s) |
| T1 | prove_Y2_v3.py --root $HOME/mnt/WDBLACK/judge_scratch/plants_Y2_r5: T1 Y2: 24 cases planted as Y1 rows and run through prod_Y2_v2 (938ccdd985ae62cc) from EDGES_Y2_V3.tsv: PASS (0.0 s). The same 24 cases passed at 06:13Z under prove_Y2_v2 (plants_Y2_r3), whose line named prod_Y2_v1 by mistake, and at 06:54Z under prove_Y2_v3 (plants_Y2_r4) |
| Breaks | one process, the break compiled into the module that runs (Y2's T1 has no pool), over all 24 cases, plants_Y2_r5_b_<name>: KNOWN (rule 2: a value known 1 s after tf counted): CAUGHT, 6 failures; EARLY (rule 2: a fade at tf counted): CAUGHT, 6; FIRST (rule 7: the 5 earliest, not the latest): CAUGHT, 1; TODAY (rule 3: today is every day handed in): CAUGHT, 2; DOWN (rule 8: the days rounded down): CAUGHT, 1; LIST (rule 1: Y1's R rows read in place of its E rows; work_FL/brk_y2_list3.py): CAUGHT, 54 |
| T3 | day(20260917): 10 names, 2,130 rows = 10 settings x 213 engine CUSUM EXHAUSTION fires (Y1 v2's E rows of 17 Sep; the history holds 484 fades, 271 of 16 Sep and 213 of 17 Sep). 2,130 values against oracle_Y2_v2 (the reading, written from the card) on the same Y1 rows: ALL EQUAL, 0 differences, in 5130 and again in 5288. Empty by reason: NOT_DEFINED 213 = S10 at every fire (rule 9). NO_HISTORY 14 = S02 3 + S04 11, S09 0: S02 at the day's first 3 fires (DOT 00:10:21, TAO 00:12:52, INJ W30 00:29:51), before any earlier fade's 30-minute outcome is known (the first fade at 00:10:21 + 30 min = 00:40:21 at the earliest); S04 at the first 11 fires (00:10:21 to NEAR W30 03:37:50), before any 240-minute peak is known (04:10:21 at the earliest); S09 none: every fire's coin has an earlier fade on 16 or 17 Sep. SHORT_HISTORY 156 = S07 37 + S08 119, the fires whose coin has fewer than 5 (S07) or 10 (S08) graded fades by tf: 30 fires with none (ALGO, FET, OP, STX and TIA, the engine's 5 coins off the roster with no book_ticker file: Y1's S01, S04 and S05 are empty NO_FILE at their 55 fades of 16 Sep and 30 of 17 Sep, so never graded), 3 with 3 and 4 with 4 (S07: 30 + 3 + 4 = 37), then 7 with 5, 11 with 6, 11 with 7, 24 with 8 and 29 with 9 (S08: 37 + 7 + 11 + 11 + 24 + 29 = 119); 94 fires have 10 or more (94 + 119 = 213). T3 tests Y2 on Y1's rows; Y1's own values are tested by Y1's T3 (CARD_Y1_V4.md, job 5123: ALL EQUAL against oracle_Y1_v4 on the raw files) |
| T4 | 2,130 values stamped, 0 stamps wrong; the stamper refused 2 of 2 planted faults: PASS (5130 and 5288) |
| T5 | day() twice: 0f3d29d4ca2dac57 and 0f3d29d4ca2dac57: SAME (5130 and 5288 give the same hash) |
| day() timed | Y2's day(): 0.08 s (5130) and 0.11 s (5288) for 213 fires from Y1's rows handed in. Y1 v2's two days: 1,093.2 s in 5130 (the readers built the packs of 15 to 18 Sep in the new folder packs_Y2v2_5130), 523.1 s and 319.8 s in 5288 from those packs (a new process re-hashes every raw source) |
| Memory | 5288 by /usr/bin/time -l: maximum resident set size 15,284,371,456 bytes (prove_Y2_v3: Y1's two days and Y2) and 15,437,332,480 bytes (the split). 5288 declared 8,000 MB, too low; 5130 declared 24,000 MB. A job that runs Y1 v2's day() declares 16,000 MB |
| T6 | not run in this edition |

**Not covered by a case (for the next edition):** no case plants a Y1 row that is not an E row (a positions row '<S>.positions_off' or an R row) beside the E rows, so a producer that read both would pass the 24 cases; the LIST break proves only that the E rows are read. The producer's docstrings of day() and history() still say "replayed EXHAUSTION trigger" and "Y1's R rows" (prod_Y2_v2, words only: its code reads the E rows, M:r1_engine_exhaustion_triggers_only).
