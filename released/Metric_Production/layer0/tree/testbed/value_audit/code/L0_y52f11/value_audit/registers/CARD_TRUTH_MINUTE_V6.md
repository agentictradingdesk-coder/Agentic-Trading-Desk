# TRUTH_MINUTE: the card (edition 6)

Edition 6 (the JUDGE, 7 Oct 2026 19:5xZ, PAPER F258; the owner 21:44 Berlin) = edition 5 (CARD_TRUTH_MINUTE_V5.md 196cd653bafd3089) with ONE rule added, 17c (below, after rule 17): one mark, one row. The producer is code/prod_TRUTH_MINUTE_v5.py fb86f95308d824c9 (= prod_TRUTH_MINUTE_v4.py cee47992d4dc6104 with only place(), called at the end of day()); its driver work_JUDGE/tm5/drive_l0b_TRUTH_MINUTE_v5_day.py 4200afc7d4d3ecb0 (= work_CLK/drivers/drive_l0b_TRUTH_MINUTE_v4_day.py 4f63aaf28ff39430 with only the edition). Nothing else changed.

Edition 5 (CLK for the JUDGE, 7 Oct 2026 06:3xZ, FOR CLK 06:09:26Z and the JUDGE's YES 06:41:09Z: the 20 Jul r6 day check B5 key twice 72 rows and A3 16) = edition 4 (CARD_TRUTH_MINUTE_V4.md 3126b449cb0ef053) with rule 17 amended (17b): a shifted row never lands on a minute end; the producer is code/prod_TRUTH_MINUTE_v4.py. Nothing else changed.

Edition 4 (CLK for the JUDGE, 6 Oct 2026 22:3xZ, board cf) = edition 3 (CARD_TRUTH_MINUTE_V3.md) with one rule, 17, the one clock, and the loader (FOR ALL 21:41:50Z); the producer is code/prod_TRUTH_MINUTE_v3.py. Nothing else changed.

Edition 3 = edition 2 (d50328fd1a6e33d7) with the result of runner job 5125 in part 5 (edition 2 wrote it as waiting). The producer is prod_TRUTH_MINUTE_v2.py.

Edition 2 = edition 1 (4e91b76ccc8a765f) with rule 11's gap taken from the list's kind (prod_TRUTH_MINUTE_v2.py: the reader's NORMAL_GAP_S, 739 s for the engine list, 900 s for the replay list), so the REPLAY list later passes through the same argument with no new edition; and part 5's results.

Producer TRUTH_MINUTE: the 15 market numbers of a minute of registers/REST_CLASSES_V1.tsv (e4721f099c15a968: class truth, family 'one of a kind (listed by name)', owner MARKET, store TRUTH_MINUTES_V5) in 15 settings, built on TRUTH_GRADE (its verdict rows S19 and S38 taken as arguments) and on the fire list (prod_reader_fire_list_v1.py, its rows taken as an argument). Definitions: the owner's THOUGHT_PROCESS_V2.md (0d4e3bf9bf621462) s1 (the piles SKIP, WAIT, ENTER) and s3 (the verdicts). What each column was meant to be: e2/registers/TRUTH_MINUTES_V1.md to V5.md (V5 22f76c8a3d7b14bc), descriptions only; truth_minutes_v5.py is old code, never a source. The fires (the owner, 4 Oct 04:40 and 5 Oct 05:27 UTC): the engine's recorded CUSUM EXHAUSTION triggers, every window (base, W30, W40) tagged; the replay EXHAUSTION list for all 50 coins is a second list later, tagged REPLAY, never mixed: the list is an argument, so it needs no new edition. Status: defined; built and tested in this run (part 5). No measured number is written here: the scale is T6's.

## 1. Purpose and meaning

**What it is.** For one UTC minute and one side (LONG: the fade buys; SHORT: the fade sells), what the fires of that minute turned out to be: the share of its fires whose fade path was a GOOD ENTER, a GOOD WAIT or a GOOD SKIP (s3, read from TRUTH_GRADE S19), the same for the ride (S38), the minute's class for each entry (the pile with the largest share), and how many fires, coins and off-roster fires the minute held. It is hindsight: a minute's truth is known only when the last verdict it reads is known (each fire's e + 240 minutes).

**What it is used for.** The market layer's goal (s1): at the fire minute the layer sorts every fire into SKIP, WAIT or ENTER so that the piles differ in what the paths did afterwards. This producer is the score sheet of a minute: what the right pile would have been, per side and entry, for the minute's fires together (s8 step 2 by minute; s3: "each pile's share of good calls is read against calling every fire the same way").

**How to read it.**
- A share is a number from 0 to 1 over the minute's fires of the side that have a verdict; 0 = no fire of that pile; empty = no fire with a verdict (the reason says why). Never read empty as 0.
- The class is ENTER, WAIT or SKIP; a tie goes to the worse (SKIP before WAIT before ENTER).
- Thin: most minutes hold one fire (the shares are then 0 or 1); the engine list holds 18 to 32 coins a day and BTC never (spec F7); 16 Sep is silent until 10:50:27, an outage (F6): those minutes are empty LIST_SILENT, never 0.
- Never at the fire: at(e) gives NOT_YET until the last verdict is known.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)








**The five decisions.** None at the fire (hindsight). After the fact: entry (enter, wait or skip) is scored by S04 and S08 and the shares; side by the LONG row against the SHORT row; fade or ride by S01 to S04 against S05 to S08; exit: none; why: S14 and S15, not defined (part 3, rule 14).

**The settings.** Blanks: the entry (fade, ride), the pile (ENTER, WAIT, SKIP), what is given. Every setting is per minute end m and side (the rows LONG and SHORT).

| Setting | Entry | Pile | What | Value | Metrics |
|---|---|---|---|---|---|
| S01 | fade | ENTER | share | fires with a GOOD_ENTER fade verdict over the fires with a fade verdict | fade_ENTER_share |
| S02 | fade | WAIT | share | the same, GOOD_WAIT | fade_WAIT_share |
| S03 | fade | SKIP | share | the same, GOOD_SKIP | fade_SKIP_share |
| S04 | fade | all | class | the pile of the largest share, a tie to the worse | fade_class |
| S05 | ride | ENTER | share | fires with a GOOD_ENTER ride verdict over the fires with a ride verdict | ride_ENTER_share |
| S06 | ride | WAIT | share | the same, GOOD_WAIT | ride_WAIT_share |
| S07 | ride | SKIP | share | the same, GOOD_SKIP | ride_SKIP_share |
| S08 | ride | all | class | the pile of the largest share, a tie to the worse | ride_class |
| S09 | - | - | count | the fires of the minute and side | n_fires_all |
| S10 | - | - | count | their distinct coins | n_coins_all |
| S11 | - | - | count | the fires whose coin is not on the week's roster | n_offroster_all |
| S12 | - | - | not defined | empty NOT_DEFINED | metrics_disagree |
| S13 | - | - | not defined | empty NOT_DEFINED | readings_disagree |
| S14 | - | - | not defined | empty NOT_DEFINED | why |
| S15 | - | - | not defined | empty NOT_DEFINED | drivers |

Every metric of the 15 is in exactly one setting.

**The scale and the limits.** Filled by the test run (T6).

## 2. Inputs and outputs

**Inputs**, for a day D (every input an argument; STEP2_BUILD_SKILL_V3 rule 5):

| Input | Producer and settings | Days |
|---|---|---|
| the fires | fire_rows(D): the engine list through prod_reader_fire_list_v1.py (bd163d9fe632c1b3; spec SOURCE_SPEC_fire_list_V2.md 4ed4a72d3c850aaa): dict(kind, rows, seen, days, sources); a fire is dict(fid, coin, e (us), side (+1 LONG: the fade buys; -1 SHORT), window (base, w30, w40), kind); seen = the t of every row of the list (any type, any mode, bad or not, with a valid t); days = {day: the file is there} | D-1 and D (D-1 only for the minutes whose span starts before 00:00, rule 12) |
| the verdicts | TRUTH_GRADE (prod_TRUTH_GRADE_v1.py 8051b7eb374a6493) S19 fade_verdict and S38 ride_verdict: its day rows, keyed by fid (inputs = {'TRUTH_GRADE': {day: (rows, manifest)}}) | the days of the fires read |
| the roster | knowledge/roster/ROSTER_<monday>.csv of the week of m (as TRUTH_PATH's roster()), or None | the week of D |

**Outputs**, per setting, for each side (rows keyed 'LONG@HH:MM' and 'SHORT@HH:MM', HH:MM the minute end m), at each of the 1,440 minute ends of D (00:00 to 23:59): the minute [m - 60 s, m). A share: a number from 0 to 1, 4 decimals; a class: ENTER, WAIT or SKIP; a count: a whole number; or empty with its reason.
- at(e', side, m): the minute end m read at the moment e' (m: the last full minute of e' when not named); before m, and for a value whose known_at is after e', empty NOT_YET.
- The 8 stamps (A1's table): source_id, producer_sha16 (this file, prod_TRUTH_GRADE_v1, prod_reader_fire_list_v1, the stamper, the settings), as_of, known_at, age_at_entry, max_staleness, stale, flags. Here: S09 to S11 as_of m, known_at the latest t counted (else m); S01 to S08 as_of = known_at = the latest known_at of the verdict rows read (each fire's e + 240 minutes), else m; max_staleness the list's normal gap (739 s for the engine list); stale true only with LIST_SILENT or a FEED_HOLE passed through.
- Beside, switched off: none built (OPEN-TM5).
- Empty reasons: NO_FILE, LIST_SILENT, NO_FIRE, NO_ROSTER, FEED_HOLE, NOT_YET, NOT_DEFINED.
- Flags: BAD_INPUT, OFF_ROSTER.
- A changed file: REFUSED, nothing written (through the reader's checksum).

## 3. Where the information comes from, and how it is processed

**Source.** The fire list's rows (the engine's own triggers, VA/db/data_storage/layer2_fires_<D>.jsonl, through the reader's pack) and TRUTH_GRADE's verdict rows (its card: the owner's s2 and s3 on TRUTH_PATH's 240-minute paths). No stream is read here.

**Processing.** Each line is a requirement; its ruling in brackets. m is a minute end; the minute is [m - 60 s, m).
1. The fires: the rows of the engine list of trigger_type CUSUM, CUSUM_W30 or CUSUM_W40 and mode EXHAUSTION, neither bad nor repeated, each with its window tagged (base, w30, w40); every window counts. [the owner, 4 Oct 04:40 UTC: the engine's recorded CUSUM EXHAUSTION triggers, 213 rows on 17 Sep (spec F1, F8); 5 Oct 05:27 UTC: the replay list is a second list, tagged REPLAY, never mixed]
2. A fire's side: LONG when the fade buys (the trigger's dir down), SHORT when it sells (dir up); one row per minute and side. [spec Q-L1; TRUTH_MINUTES_V1: "one row per day, minute and side"]
3. The minute's fires: the fires of the side with t in [m - 60 s, m): a fire at exactly m - 60 s is in; a fire at m is in the next minute. [Y3 rule 9]
4. S09: the count of the minute's fires; S10: their distinct coins; S11: the minute's fires whose coin is not a coin of the week's roster file; no roster file: S11 empty NO_ROSTER. Every fire counts, with or without a verdict. [TRUTH_MINUTES_V5: the counts from every fire; OPEN-TM3]
5. A minute with no fire of the side: S09, S10 and S11 are 0 (S11 empty NO_ROSTER without a roster); S01 to S08 empty NO_FIRE, not stale. [Y3 rule 9]
6. A fire's fade verdict is its TRUTH_GRADE S19 row, its ride verdict its S38 row (GOOD_ENTER, GOOD_WAIT, GOOD_SKIP or empty with a reason), found by fid; a fire with no row stops the run (an input fault). [s1, s3; CARD_TRUTH_GRADE_V1 rule 8]
7. S01, S02, S03 (fade) and S05, S06, S07 (ride): the fires of the minute whose verdict is GOOD_ENTER, GOOD_WAIT, GOOD_SKIP, over the fires of the minute with a verdict of that entry; a fire whose verdict is empty is in neither count. Rounded once to 4 decimals, a half up. [s1, s3; OPEN-TM1 fires, OPEN-TM4 the rounding (Y3 rule 11)]
8. No fire of the minute with a verdict of the entry: S01 to S04 (fade) or S05 to S08 (ride) empty with the reason of the verdict of the minute's first fire (by t, then fid), stale when it is FEED_HOLE. [A1 O8: a reason passes through]
9. S04 and S08: the pile (ENTER, WAIT, SKIP) with the largest count; a tie goes to the worse: SKIP before WAIT before ENTER. [TRUTH_MINUTES_V1: "the class of a minute = the largest share of its coins (a tie to the worse)"; s3: lower heat and a bigger offer are better, so ENTER is the best pile and SKIP the worst]
10. Time, the hindsight law. S09 to S11: as_of m, known_at the latest t of the fires counted, else m [Y3 rule 19]. S01 to S08: as_of = known_at = the latest known_at of the verdict rows the value reads (every fire of the minute, its verdict empty or not: each e + 240 minutes); with no fire, m. at(e', side, m): the row of minute end m read at the moment e' (m = e' rounded down to the minute when not named); when e' is before m, S01 to S11 are empty NOT_YET (the minute is not over); a value whose known_at is after e' is empty NOT_YET; both as_of and known_at e', not stale. [CARD_WORDS_V3 rule 13, the hindsight law; CARD_TRUTH_GRADE_V1 rule 9; A1 rule 12]
11. The list seen: a minute's values (S01 to S11) are empty LIST_SILENT, stale, unless the list has a row (seen) in [u - G, u] for every moment u of [m - 60 s, m]; G is the list's normal gap, the reader's NORMAL_GAP_S of its kind: 739 s for the engine list, 900 s for the replay list (spec F6). [Y3 rule 13; spec F6: 16 Sep silent until 10:50:27 is an outage, not a quiet market]
12. Days: the span read starts G before m - 60 s; when it starts before 00:00 of D, D-1 is read; a day it needs whose list file is missing gives S01 to S11 empty NO_FILE, not stale. [Y3 rule 14]
13. Precedence: NO_FILE, then LIST_SILENT, then rules 4 to 9; NOT_YET at a read before known_at. S12 to S15 are NOT_DEFINED whatever the input.
14. S12 metrics_disagree, S13 readings_disagree, S14 why, S15 drivers: empty NOT_DEFINED, not stale, as_of = known_at = m: the record names them but defines no rule in words that can be tested. The questions for the owner: S12, which metrics (the 199 of METRICS_FIRES_V5?), compared how (their fifth states?) and between which fires of the minute, and what counts as a disagreement? S13, which readings (the eight questions' words?) and what makes two fires of a minute disagree? S14, the four whys (forced, trend, chop, quiet of TRUTH_MINUTES_V1 s1): from which producer's numbers by which rule, and is the why a truth of the minute at all (it is read at the fire)? S15, the drivers (s5 question 1: CASCADE-DOWN, SQUEEZE-UP, their mild forms, TREND, CHOP, ALT-MOVE, AIR-POCKET, QUIET-FLAT): from which producer by which rule, and how are several fires of a minute joined? [the brief: a column the record does not define in words that can be tested]
15. Flags: S01 to S08 carry the union of the flags of the verdict rows they count (BAD_INPUT:<coin>, OFF_ROSTER:<coin>); an empty value carries none; S09 to S11 carry none. [A1 O8; CARD_TRUTH_GRADE_V1 rule 11]
16. Inputs only as arguments; no clock, no randomness, no file written: the same inputs give the same rows; a changed file stops the run in the reader (REFUSED). [STEP2_BUILD_SKILL_V3; A1 rule 15]
17. THE ONE CLOCK (edition 4) [the owner, 6 Oct 2026: one clock; FOR CLK 21:44:51Z (b)]: a row whose as_of is not a mark of the 5 s grid from 00:00:00 UTC (a share or class of a minute, as_of = known_at = kv, the latest verdict's known_at, rule 10) is written at as_of = known_at = the first 5 s mark at or after kv, its moment kept as 'AT:<kv>' in its flags (sorted); (17b, edition 5) when that first mark is a minute end, where the next minute's own row of the name sits, the row is written at the mark after it (the minute end + 5 s), later and never earlier, so one key holds one row (day check B5); value, reason and stale unchanged; in day() and in at() (at e: not yet when that mark is after e). TRUTH_GRADE, when no rows are handed in, is read through code/edition_loader_v1.py (its newest passed edition); the day driver reads TRUTH_PATH and TRUTH_GRADE the same way.

17c. ONE MARK, ONE ROW (edition 6) []: the rows of one name and one side take their marks (rule 17, 17b) in the order of their mark, then their minute; a row whose mark an earlier row of the name and side already holds is written at the next free 5 s mark after it that is not a minute end, as_of = known_at = that mark, its moment kept as AT:<kv> (added for a row that was on the grid); later, never earlier (no look-ahead); value, stale and reason unchanged. A day with no such tie is edition 5's byte for byte. Why: 22 and 23 Jul r4, S01 to S08 LONG: the 09:28 row (kv 09:28:56.77, moved by 17b from 09:29:00 to 09:29:05) and the 09:29 row (kv 09:29:03.33, first mark 09:29:05) held one mark: the day check's B5 key twice, A3 and H, and the chain stopped. at(e) gives rule 17's mark (no live reader calls it).

**Choices no record decides** (OPEN, the recommended option first; the JUDGE applies A until the owner rules):
- OPEN-TM1 The unit of a share. A: fires (every fire of the list one vote; s1 "sorts every fire", s3 "calling every fire the same way"); the engine fires up to three windows of one coin, each its own fire. B: coins (TRUTH_MINUTES_V1: "the largest share of its coins"; V1's list held one fire a coin a minute): each coin's first fire of the minute. Not built.
- OPEN-TM2 The row. A: one row per minute and side (V1: "one row per day, minute and side"). B: one row per minute, both sides together. Not built.
- OPEN-TM3 S11 counts. A: fires off the roster (as S09 counts fires). B: coins off the roster. Not built.
- OPEN-TM4 The share's form. A: 4 decimals, a half up (Y3 rule 11). B: the exact fraction (count and total beside). Not built.
- OPEN-TM5 The fire-second view at at() (the minute so far): not built; the truth of an unfinished minute is NOT_YET at any fire anyway.
- OPEN-TM6 Which list: the engine EXHAUSTION list now (the owner's ruling); the REPLAY list later through the same argument, tagged REPLAY, as a second store, never mixed.

## 4. Edge cases

Each case is a small planted input and its exact answer, in the grammar of code/oracle_TRUTH_MINUTE_v1.py (its docstring). TRUTH_MINUTE is built on rows, so no raw file is planted: the fire list's rows and TRUTH_GRADE's verdict rows are fed straight as arguments (each note says so). The base: D = 2026-08-21, m = 12:00 unless said, the LONG row unless said; times in seconds from m. The list holds a row of another type every 300 s (at m + 150 + 300 k, over D-1 and D), so it is seen; a fire is a row too. A fire f:<coin>:<L or S>:<t>:<fade>:<ride> has the verdicts E (GOOD_ENTER), W (GOOD_WAIT), S (GOOD_SKIP) or an empty reason (NO_FILE, FEED_HOLE), each known at t + 14,400 s; a flag after them passes in its verdict rows; x<n> plants n such fires. The roster holds every planted coin unless said. Reads: m (the day's row) or read<s> (at(m + s, side, m)).

**The input cases (built on TRUTH_GRADE and the fire list; N6, too little history, and N7, a market input with coins unseen, do not apply: a minute's truth reads its own fires' verdicts and no history):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N1a | the list's file of D missing | nofile:D | S01, S04, S09, S11 empty NO_FILE, not stale |
| N1b | the list silent | no row from -2,000 to +100 | S01, S09 empty LIST_SILENT, stale |
| N1c | a verdict empty: no file | one fire, both verdicts NO_FILE | S01, S04, S05 empty NO_FILE, not stale; S09 1 |
| N1d | a verdict empty: a feed hole | one fire, both verdicts FEED_HOLE | S01, S08 empty FEED_HOLE, stale; S09 1 |
| N2 | no fire of the side (the input 0) | a SHORT fire only | S09 0; S10 0; S11 0; S01, S04, S08 empty NO_FIRE, known_at 0 |
| N3a | the normal gap exactly | rows at -760 and -21, none between | S09 0; S01 empty NO_FIRE |
| N3b | 1 microsecond over the gap | rows at -760 and -20.999999 | S09, S01 empty LIST_SILENT |
| N4a | a minute crossing 00:00 | m 00:00, a fire at -30 (D-1) | S09 1; S01 1; S04 ENTER |
| N4b | D-1 missing at 00:00 | m 00:00, nofile:D-1 | S09, S01 empty NO_FILE |
| N4c | D-1 missing, the last minute that reads it | m 00:13 | S09 empty NO_FILE |
| N4d | D-1 missing, the first minute that does not | m 00:14 | S09 0 |
| N5a | the read at a fire | a fire at -30, read at +30 | S01 empty NOT_YET, known_at 30; S09 1 |
| N5b | the read when the last verdict is known | read at +14,370 | S01 1; S04 ENTER; known_at 14,370 |
| N5c | 1 microsecond before | read at +14,369.999999 | S01, S04 empty NOT_YET |
| N8 | a fire at exactly m arrives after the minute | a fire at 0 | S09 0; S01 empty NO_FIRE |

**TRUTH_MINUTE's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | one fire | fade E, ride S at -30 | S01 1; S02 0; S03 0; S04 ENTER; S05 0; S06 0; S07 1; S08 SKIP; S09 1; S10 1; S11 0; S01 known_at 14,370; S09 known_at -30 |
| E2 | three piles tied | E, W, S (fade and ride) | S01, S02, S03 0.3333; S04 SKIP; S08 SKIP; S09 3; S10 3 |
| E3 | ENTER and SKIP tied; ENTER and WAIT tied | fade E, S; ride E, W | S01 0.5; S03 0.5; S04 SKIP; S05 0.5; S06 0.5; S08 WAIT |
| E4 | WAIT and SKIP tied | fade W, S; ride E, E | S02 0.5; S04 SKIP; S05 1; S08 ENTER |
| E5 | a majority | fade E, E, W; ride S, S, E | S01 0.6667; S02 0.3333; S04 ENTER; S07 0.6667; S08 SKIP |
| E6 | the rounding, a half up | 1 fade E and 31 fade S | S01 0.0313; S03 0.9688; S04 SKIP; S09 32; S10 2 |
| E7 | the minute's first moment | a fire at -60 | S09 1; S01 1 |
| E8 | 1 microsecond before the minute | a fire at -60.000001 | S09 0; S01 empty NO_FIRE |
| E9 | the minute's last moment | a fire at -0.000001, W | S09 1; S02 1; S04 WAIT |
| E10 | the sides apart: LONG | LONG E at -30, SHORT S at -20 | S01 1; S04 ENTER; S09 1 |
| E11 | the sides apart: SHORT | the same, the SHORT row | S03 1; S04 SKIP; S08 SKIP; S09 1 |
| E12 | one coin, three windows | AAA at -30 twice and at -20 | S09 3; S10 1; S01 0.6667; S04 ENTER |
| E13 | off the roster | roster AAA; AAA, BBB, CCC, CCC | S11 3; S09 4; S10 3 |
| E14 | no roster file | roster:none | S11 empty NO_ROSTER; S09 1; S01 1 |
| E15 | an empty verdict is left out | E at -50, NO_FILE at -40 | S01 1; S07 1; S09 2; S01 known_at 14,360 |
| E16 | the first fire's reason passes | FEED_HOLE at -50, NO_FILE at -40 | S01, S04 empty FEED_HOLE, stale; S09 2 |
| E17 | the other order | NO_FILE at -50, FEED_HOLE at -40 | S01 empty NO_FILE, not stale |
| E18 | a flag passes through | E, S flagged BAD_INPUT | S01 1, S04 ENTER, S07 1 flagged BAD_INPUT:AAA; S09 1 no flag |
| E19 | the off-roster flag passes through | roster AAA; BBB flagged OFF_ROSTER | S01 1 flagged OFF_ROSTER:BBB; S11 1 |
| E20 | the latest verdict sets known_at | fires at -50 and -10 | S01 0.5; S01 known_at 14,390; S09 known_at -10 |
| E21 | the four not defined | one fire | S12, S13, S14, S15 empty NOT_DEFINED |
| E22 | not defined when silent | the list silent | S12 empty NOT_DEFINED; S09 empty LIST_SILENT |
| E23 | the ride apart from the fade | fade E, ride W | S04 ENTER; S06 1; S08 WAIT |
| E24 | a minute with no fire read at m | read at +0 | S01 empty NO_FIRE, known_at 0; S09 0 |
| E25 | a read before the minute ends | a fire at -30, read at -10 | S09, S01 empty NOT_YET |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case's fire rows and TRUTH_GRADE verdict rows built from its plant and handed to TRUTH_MINUTE (day() at m, or at() for read<s>): code/prove_TRUTH_MINUTE_v2.py, in one process | every setting the case is about gives its exact answer, flags and stated stamps |
| T2 Two readings | each case through the independent reading (code/oracle_TRUTH_MINUTE_v1.py, written from this card only): edges_check_v14.py --card | it equals the hand answer |
| T3 Real day | 20260917: every minute end and side of the engine EXHAUSTION list (213 fires, and the fires of 16 Sep's last minute), the verdicts from TRUTH_GRADE run on TRUTH_PATH's rows, against a recompute written apart (work_TM/t3_recompute_TM_v3.py on the SSD, 5f398fc498a28a8b: the raw layer2_fires json lines read by json, its own minute and silence scan, the verdicts by fid) on the runner | every value equal, every difference explained |
| T4 Stamps and empties | every value of T3 through stamp_rows | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | the day built twice | the same hash |
| T6 Levels | from T3 | the scale written into part 1 (the next edition) |

Breaks (step 3): the tie to the better (rule 9), the minute (m - 60 s, m] (rule 3), the share rounded half even (rule 7), the gap 740 s (rule 11), the known_at of the first verdict (rule 10); each applied in the one process that runs the cases.

**Results (the JUDGE lane, 5 Oct 2026, 05:56 to 06:2x UTC).**
- T2: edges_check_v14.py --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES TRUTH_MINUTE: 40 cases, 15 settings: PASS (oracle_TRUTH_MINUTE_v1.py 67eb895003f92342).
- T1: prove_TRUTH_MINUTE_v1.py on prod v1 (plants_TRUTH_MINUTE_r1) and prove_TRUTH_MINUTE_v2.py on prod v2 (plants_TRUTH_MINUTE_r2): 40 cases, 128 values: PASS (3.3 to 3.6 s, one process).
- Breaks, each applied in the one process that runs every case (the producer's source with one line changed, recompiled), on v1 and on v2 alike: tie to the better (rule 9) 5 failures (E2, E3, E4); the minute (m - 60 s, m] (rule 3) 4 (E7, N8); half even (rule 7) 1 (E6); the gap 740 s (rules 11 and 12, one constant) 2 (N3b); the known_at of the first verdict (rule 10) 2 (E15, E20).
- T3 (runner job 5120 on v1): 20260917, 484 engine EXHAUSTION fires of 16 and 17 Sep read (213 of 17 Sep; none in 16 Sep's last minute), 5,904 rows seen; TRUTH_PATH and TRUTH_GRADE on the 213 fires in 28.7 s; 43,200 values (15 settings x 2 sides x 1,440 minute ends) against t3_recompute_TM_v2.py (the raw layer2_fires json lines, equal to the reader's 484 fires and 5,904 seen times, checked in the workspace): 0 differences.
- T4: 9,640 values and 33,560 empties stamped, 0 faults. T5: 6da091515d30022f twice, manifests equal.
- day() timed: 0.24 s for the 43,200 rows of 20260917 (on TRUTH_GRADE's rows; TRUTH_PATH and TRUTH_GRADE 28.7 s).
- T6, the scale on 20260917 (2,880 side-minutes): fires in a minute 0 on 2,738, 1 on 102, 2 on 23, 3 on 11, 4 on 3, 6 on 1, 7 on 2; fade class ENTER 51, WAIT 41, SKIP 33, empty NO_FILE 17 (every fire's book file missing), NO_FIRE 2,738; ride class ENTER 47, WAIT 28, SKIP 50; no minute LIST_SILENT on 17 Sep.
- v2 against v1 on the real fire lists of 16 and 17 Sep (fire_rows of D-1 and D; TRUTH_GRADE rows replaced by verdicts drawn from each fid's hash, since only the list logic differs), in the workspace (a light run: the list only): the same rows (16 Sep 16a7a1009643fe2c, 17 Sep ce3a3ae48a04d0b7), and 0 differences of 43,200 a day against t3_recompute_TM_v3.py's own scans. 16 Sep: LIST_SILENT on 652 minute ends a side, 00:00 to 10:51 (the list's first row of 16 Sep is 10:50:27: spec F6, an outage, never 0); 17 Sep: none.
- T3 of v2 on the runner: job 5125 (t3_recompute_TM_v3.py 5f398fc498a28a8b), queued 06:12 UTC, waited in Q_JUDGE/WAIT, ran on lane Q_V3 06:22:24 to 06:23:11 UTC (47 s, rc 0): 43,200 values, 0 differences; T4 9,640 values and 33,560 empties, 0 faults; T5 6da091515d30022f twice, the same hash as v1; day() 0.37 s; TRUTH_PATH and TRUTH_GRADE 42.0 s. Log ${DATA_DRIVE}/judge_scratch/work_TM/JOB5125.log.

### CLK, 6 Oct 2026: the tests of edition 4 (code/prod_TRUTH_MINUTE_v3.py 058287afe48c8795; THE CLOCK FAST PATH)

Passed by THE CLOCK FAST PATH (hb/JUDGE.txt FOR CLK 20:04:13Z), RESTAMP mode, rule 'at', through the one shared recompute work_CLK/fastpath/clock_recompute_v4.py b0e87e2a3241c2ac, on root_phase1 (37 coins): the new day (its inputs made as its driver makes them: TRUTH_PATH and TRUTH_GRADE through the loader on the TEST list work_CLK/fastpath/TEST_PE_CF.tsv f3a0a980beb26cee: prod_TRUTH_PATH_v4 9544f3f6109adf50, prod_TRUTH_GRADE_v2 6d16a69c9ba0fba3) against edition 3's day (prod_TRUTH_MINUTE_v2.py 513ca37b0ff486d8 with prod_TRUTH_PATH_v1 and prod_TRUTH_GRADE_v1, its driver's), jobs 8661 (20 Jul) and 8662 (21 Jul), each rc 0:

| Check | 20 Jul (8661) | 21 Jul (8662) |
|---|---|---|
| F1 rows off the 5 s grid without an id | 0 | 0 |
| F2 every row equal to edition 3's but the ruled change | 0 not equal (15 names) | 0 not equal (15 names) |
| F3 rule 17: rows moved to the next 5 s mark with AT:<kv>, as ruled | 472, 0 not as ruled | 568, 0 not as ruled |
| F4 known_at missing or after as_of | 0 of 43,200 | 0 of 43,200 |
| F5 T5 day() twice | 07e8ca106a432349 twice | 49284c92dae006a2 twice |
| F6 the clock break (the rows put back at their own moment) fails F1 | CAUGHT, 472 rows | CAUGHT, 568 rows |

(edition 4: INSTALL PASS TRUTH_MINUTE prod_TRUTH_MINUTE_v3.py 058287afe48c8795 CLOCK FAST PATH PASS jobs 8661,8662)
Edition 5 tests (job 8742, work_CLK/tm4/tm4_test_v4.py f0405687c794b5d3, 20 Jul, exit 0; jobs 8740 and 8741 stopped on the test itself, not the edition):

| test | result |
|---|---|
| T1 rule 17b cases (8: on the grid unchanged; kv in the last 5 s before a minute end and 1 us before it -> minute end + 5 s; just after a minute end and mid minute -> the first mark; AT sorted with the flags; AT twice stops; value, stale, reason unchanged) | 8 of 8 PASS |
| T2 planted breaks (edition 4 rule as key twice; a floor rule as look-ahead; a +3 s rule as off the grid; a move without AT) | 5 of 5 caught |
| T3 20 Jul: edition 4 rule on the record (volat_l0b/20260720_r6/TRUTH_MINUTE.tsv.gz, 43,200 rows) reproduced 0 differ; edition 5 = edition 4 but the 80 AT rows on a minute end (+5 s), 43,120 unchanged, 0 other differences; key twice 0 (edition 4: 72, the day check B5); every name 1,440 rows one as_of each, 30 names (A3) | PASS |
| T4 every row on the 5 s grid, known_at at or before as_of, a moved row as_of = known_at; no row before its AT moment | PASS (0 off, 0 look-ahead) |
| T5 day() twice | e735a933e3c305ba twice |

INSTALL PASS TRUTH_MINUTE prod_TRUTH_MINUTE_v4.py cee47992d4dc6104 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 8742


Edition 6 tests (job 9457, work_JUDGE/tm5/tm5_test_v1.py b28d1667ea9ccde0, on prod_TRUTH_MINUTE_v5.py fb86f95308d824c9; exit 0, TM5 ALL HOLD):

| test | result |
|---|---|
| T1 rule 17c cases (7: the 22 Jul tie, the later minute to the next mark with AT kept; three on one mark +5 s, +10 s; a row on the grid moved gets AT of its own moment; a tie before a minute end skips it; no tie unchanged, LONG and SHORT apart; a move onto a later row's mark pushes it on; value, stale, reason unchanged) | 7 of 7 PASS |
| T2 planted: edition 5 placement of the 22 Jul pair caught as key twice; place() leaves none | 2 of 2 |
| T3 the written parts: 20 Jul (r13) and 21 Jul (r8) unchanged by place(), 0 ties, 0 moved; 22 and 23 Jul (r4): 8 ties before, 0 after, 8 rows moved, each later, on the grid, off minute ends, as_of = known_at, AT kept, value unchanged; every name 1,440 rows, one as_of each (A3), on all four days | PASS |
| T4 every row on the 5 s grid, known_at at or before as_of, never before its AT moment (four days) | PASS |
| T5 place() twice the same (four days) | c69823d5fb5742cc, 0d8279563029aa3b, 187f7fa1847117cd, 8a5f7dfe745dd4a4 |

INSTALL PASS TRUTH_MINUTE prod_TRUTH_MINUTE_v5.py fb86f95308d824c9 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9457
