# Y2 track_record: the card (edition 3)

**Edition 3 (the JUDGE lane FL, 5 Oct 2026)** = edition 2 on the owner's fire-list ruling (5 Oct 2026, 04:40 UTC): the fires are the engine's CUSUM EXHAUSTION triggers, Y1 edition 3's E:<fid> rows (prod_Y1_v2); the replay is never read; Y1's positions beside ('<S>.positions_off') are never read by Y2. Rule 1 and the case coin column (R:<COIN> to E:<COIN>) changed; every other rule, setting and answer unchanged. The history Y2 reads is the engine list's, which starts on 4 Jul 2026 (5 Jul missing): the 14 days before 20 Jul exist. Producer code/prod_Y2_v2.py, reading code/oracle_Y2_v2.py, cases registers/EDGES_Y2_V3.tsv, settings registers/SETTINGS_Y2_V1.tsv (unchanged).

Edition 2 = edition 1 (CARD_Y2_V1.md) with one fault found by the independent reading (edges_check_v14 EG4 on N1 and N1a): rule 10 said every setting is NO_INPUT when a Y1 day is missing, rule 9 that S10 is always NOT_DEFINED; S10 reads no input, so rule 10 is every setting but S10, and the expected answers of N1 and N1a are S01 to S09 NO_INPUT, S10 NOT_DEFINED.

Producer Y2: 20 metrics in 10 settings. Built on Y1 fire_outcome (CARD_Y1_V1.md, prod_Y1_v1.py): its rows of the replayed triggers, nothing else. Status: defined; build and test next. Rulings applied (the JUDGE, 4 Oct 2026; the owner rules in the morning): Y2 is built from Y1 on the replayed triggers (spec SOURCE_SPEC_fire_list_V2 OPEN-1 A: a year of history behind every fire, one rule and one clock every day); an earlier fire counts only when its Y1 value was known by the fire's moment (spec: a card or an outcome is known when it resolves). 10 of the 20 metrics rest on Y1 numbers that Y1 does not define (S24 of Y1) or on levels no record gives: they are one setting, S10, always empty NOT_DEFINED, with the questions in part 3. No measured number is written here: the scale is T6's.

## 1. Purpose and meaning

**What it is.** At a replayed EXHAUSTION trigger (a fade), what the earlier fades already told: of today's earlier fades, how many were resolved at 30 minutes and what share of them were in profit; how many were done at 240 minutes, their mean best move and how many had no path; of the fire's own coin, how many fades were graded, what share of its last 5 and last 10 graded fades were in profit at 240 minutes, and how many days since its last fade. Only what was known at the fire counts: an earlier fade is counted when its outcome was known (Y1's known_at) at or before the fire's moment.

**What it is used for.** Is today (or this coin) treating our fades well or badly: a run of losers says stand aside, a run of winners says the regime pays.

**How to read it.**
- 0 = the history was there and held nothing of that kind; empty = no earlier fade to take a share or a mean of (NO_HISTORY), too few for the lookback (SHORT_HISTORY), or not defined (NOT_DEFINED). Never read empty as 0.
- A share or a mean is over the counted fades only; a fade whose Y1 value is empty (no top, no file) is not counted (S05 counts the done fades with no path).
- The history is the Y1 rows the caller hands in: the day builder hands the fire's day and the day before (D-1 and D); a coin's lookback of 5 or 10 fades reaches no further back.
- Thin: early in a day the day's counts are small (a fade's 30-minute outcome is known 30 minutes after it, the 240-minute one 4 hours after).

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)






**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The scale and the limits.** Filled by the test run (T6).

**The settings.** Every setting is per fire (a replayed EXHAUSTION trigger of D, at its moment tf) or for a coin at a moment (at()). Blanks: the population (today's earlier fades of every coin, or the fire's coin's earlier fades), the lookback (today; the last 5 or 10 graded fades), the side (the fade: Y1's own side), the Y1 setting read.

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
| Y1's rows | prod_Y1_v1.day(day): the rows of its replayed triggers (who R:<fid>), settings S01, S04 and S05 with their as_of (= known_at); the fire list's t of each fire | D-1 and D (inputs={'Y1': {day: rows}}; day() calls Y1 itself only when inputs is None) |
| the fire | the fires of D: Y1's R rows of D (each fire's tf and coin from the replay list through the reader, as Y1); at(): the moment e and the coin | |

**Outputs**, per setting: one value per replayed EXHAUSTION trigger of D (keyed R:<fid>, as Y1), as_of its tf; and for a coin at a moment e (at()). A value is a count, a share or a mean (4 decimals, rounded once, half up), days (4 decimals), or empty with its reason.

With every value, the 8 stamps:

| Stamp | Content |
|---|---|
| producer | Y2, Y1 (prod_Y1_v1.py) and the stamper, each with sha16 |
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

**Source.** Y1 fire_outcome's rows (CARD_Y1_V1.md): for each replayed EXHAUSTION trigger (a fade, our side against its trigger's dir), S01 in_profit_30 (1 or 0), S04 in_profit_240, S05 peak_240 (the largest move of 240 minutes, 4 decimals), each with as_of = known_at = t0 + its horizon, or empty with its reason (NO_TOP, NO_FILE). The fire's moment and coin: the replay list through prod_reader_fire_list_v1.py, as Y1 reads it.

**Processing.** Each line is a requirement; its ruling is in brackets.
1. The fires: Y1's E rows of D (every engine CUSUM, CUSUM_W30 or CUSUM_W40 trigger of mode EXHAUSTION of D, neither bad nor repeated, keyed E:<fid>; Y1 edition 3), each with its tf (the trigger's t) and coin; Y1's positions beside are never read. [the owner, 5 Oct 2026, 04:40 UTC]
2. An earlier fade of a fire at tf: a fade f of the history (Y1's R rows of D-1 and D) with t_f < tf. A Y1 value of f counts at tf when it has a value and its as_of <= tf. [the spec: a value is known when it resolves]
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
- OPEN-2 The coin's history: A the Y1 rows handed in (the day builder hands D-1 and D: a lookback of 5 or 10 fades reaches no further); B every day back to the replay year's start (29 Sep 2025), a year of Y1 days per fire day.
- OPEN-3 "Paid": A in profit at 240 minutes (Y1 S04, the longest horizon; "paid30" names the 30); B in profit at 30 minutes (Y1 S01).
- OPEN-4 The 10 metrics of S10: M.offer_decay_mean_5 and _10 (Y1's offer_pp is not defined, and "decay" gives no weights); T.giveback_mean_5 (Y1's giveback_after_arm is not defined); T.stop_share_decay_5 (no decay weights); ff_done_mean_close_240 and ff_done_sum_close_240 (Y1 gives no move at 240 minutes: a Y1 edition 2 can add it); ff_done_stopped15_share (a touch of -1.5: Y1 gives -1 and -3; read by the labels DAY-BLEEDING and DAY-PAYING: a Y1 edition 2 can add the -1.5 touch, the name's level); the ride side m12_ride_done_mean_best, _mean_close_240, _stopped15_share (Y1 grades our side only: a Y1 edition 2 can add the mirrored moves).

## 4. Edge cases

Each case is a small planted input and its exact answer. The input is Y1's rows (Y2 reads nothing else): a fade is a replayed EXHAUSTION trigger of a coin at a moment t with its Y1 values S01 (1 unless said), S04 (1 unless said) and S05 (0.5000 unless said), each known at Y1's as_of (S01 at t + 1,800 s, S04 and S05 at t + 14,400 s), or empty (E). Day D = 2026-08-21, m = 12:00 unless said; times are seconds after (+) or before (-) m. The fire is the ETH fade at m unless said (tf = m); the caller hands Y1's rows of D-1 and D.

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
| T1 Edge cases | each case's Y1 rows (built by code/prove_Y2_v1.py from the plant grammar of code/oracle_Y2_v1.py) handed to the producer: day(D, inputs) and the row of the case's fire, or at() | every setting the case is about gives its exact answer, stated stamps |
| T2 Two readings | each case through the independent reading (code/oracle_Y2_v1.py), before building: edges_check_v14.py --card | it equals the hand answer |
| T3 Real day | 17 Sep (20260917): Y1's rows of 16 and 17 Sep (prod_Y1_v1.day), every setting at every replayed fire of 17 Sep, against the independent reading on the same Y1 rows | every value equal, every difference explained |
| T4 Stamps and empties | every value of T3 through stamp_rows | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | the day built twice | the same hash |
| T6 Levels | from T3 | the scale written (part 1) |
