# CARD_DAY_COMPLETE_V4: the checks that say a built day is complete (XDAY for the JUDGE, 5 Oct 2026, PAPER F258; board goal 6, items 6a to 6e)

The tool: code/day_complete_v10.py 718deb675444bdd6 (editions v1 fb968feeccc88406 to v10, each a new file; what each added is in its docstring). One command for any built day or pair of days:

    python3 day_complete_v10.py 20260720 20260721_r2 --workers 8        (a pair: every check; a runner job, about 30 s for 63 million rows)
    python3 day_complete_v10.py 20260917                                (one day: coverage, stamps, streams)
    python3 day_complete_v10.py --selftest                              (two planted pairs of days; every break below must be caught)

## 1. The rules (each one requirement, as the tool states them)

```
day_complete_v10.py (XDAY for the JUDGE, 5 Oct 2026) = day_complete_v9.py (db600ed50e3bfe6d) with the registers' first line naming
the tool's own file (v9 wrote day_complete_v1.py there beside its true sha16).
day_complete_v9.py = day_complete_v8.py (2b326ef5a42ff2b1) with R10 in (d): a move of a setting whose
base (registers/DAY_COMPLETE_BASES_V<newest>.tsv: the setting it is a part of, A1 S01 to S07 inside S08 and S09) moved the same way more
than 10 times on the same coin is explained by its base, the two ratios written beside.
day_complete_v8.py = day_complete_v7.py (c26fdee5bb33fedf) with a '.positions_off' name read as position
rows only when its rows number the positions of the day; when they number the engine fires (LEVELS: the fifths at each fire against the
positions baseline) they are fire rows, keyed by the fid, and counted against the fires.
day_complete_v7.py = day_complete_v6.py (726d5dd393856f1f) with the position rows apart in B6 (FID, 14:43Z):
a row of a '.positions_off' name belongs to a booked position, keyed 'pid=<pid>' (Y1's form, the reader's p_pid); its id is checked
against the positions list, and a position row without one is a NOTE (FID's open choice 2 for the owner), never counted as a fire row.
day_complete_v6.py = day_complete_v5.py (a3ee303f4d188541) with the board lines of --board written as
'XDAY FINAL <check> PASS' or 'XDAY FINAL <check> FAIL: <why>', and as 'XDAY FINAL <check> WAIT: ...' while either day lacks a producer it
expects (a check that holds on part of a day is never written as a pass: my error of 14:36Z, the midnight line on the 33 basic).
day_complete_v5.py = day_complete_v4.py (77a782da80f2ca8c) with: the report verdict first (a table, the
faults grouped by producer); --board <heartbeat> appends the board lines ('XDAY COVERAGE PASS' ... or FAIL with why) after a pair run;
E2 takes a reason of class HOLE from the reasons register (a value that names the hole itself, Z2 S05).
day_complete_v4.py = day_complete_v3.py (0afbe146bd49108e) with R9 in (d): a flag of a setting whose
values of both days EXTCHECK checked against outside records with 0 different (its registers EXTERNAL_CHECK_<D>_SUMMARY_V<newest>.tsv)
is explained by the market; and R7 beside, switched off (a median near 0 on both days), counted for the owner, never applied.
day_complete_v3.py = day_complete_v2.py (da20d25fa9fcc23a) with two changes found on 17 Sep: the news
reader is a stream by the call a producer makes (gdelt() reads GDELT, calendar() the macro calendar, no stream); STREAM_HEALTH, which
names the holes, is not one of the values they touch. And the pair names each producer whose edition differs between the two days.
day_complete_v2.py = day_complete_v1.py (fb968feeccc88406)
with three changes found on the real days: a stream whose state is empty (NO_FILE) is a hole like DOWN (17 Sep GDELT); the
'.any_coin_off' names of TRUTH_COPIES count the minutes of every fire (its card line 11); E3 reads the holes EXTCHECK found in the
recording (MISSING_TRADES.tsv of 20 and 21 Jul) and lists every trades reader's value they touch. THE CHECKS THAT SAY A BUILT DAY OF
LAYER 0B (l0b), OR TWO DAYS IN A ROW, IS COMPLETE. Nothing is fixed here: every fault is named with its rows.

USE  python3 day_complete_v1.py <F> [<F2>] [--root R] [--workers N] [--cache DIR] [--reg DIR] [--md PATH] [--full DIR] [--label TXT]
     python3 day_complete_v1.py --selftest --work DIR   (two planted days; every break of every check planted once; each must be caught)
  <F> a day folder of the l0b home: YYYYMMDD or YYYYMMDD_r<n> (21 Jul's full build: 20260721_r2); the day is its first 8 digits.
  With <F2> (the day after <F>) the pair checks run too (MIDNIGHT, DAY TO DAY); with one folder they print NOT_RUN.
READS, read only: every part of the folder (<P>.tsv.gz and the last line of parts/<P>.manifest.tsv); the catalogue
  registers/L0B_METRIC_CATALOGUE_V2.tsv (cc46a73a1ea5a486); the roster knowledge/roster/ROSTER_<Monday of D>.csv; the engine and the
  positions lists of D through code/prod_reader_fire_list_v1.py (the packs of $VOLAT_PACKS); each part's edition code/<edition> (its
  sha16, the settings file it names, the readers it imports); the newest card of each producer (its 'Empty reasons' line, the lines
  naming 00:00).
WRITES, every file opened 'x' (a later run takes the next free _r<n>): <cache>/<F>/<P>_<file sha16>.pkl (the scan of one part file,
  reused while the file is the same); <reg>/DAY_COMPLETE_<D>_V1.tsv per day (one row per finding, SUMMARY rows per check);
  <md> = DAY_COMPLETE_<D1>_<D2>_V1.md (one line per check, every flag); <full>/DAY_TO_DAY_<D1>_<D2>_V1.tsv.gz (both days side by side).
THE RULES (each one requirement; the self-test plants a break of each and sees it caught)
FORMS. F1 MINUTE: a value at each of the 1,440 minute ends of D, as_of = D 00:00 + k minutes, k = 0 to 1439 (V1.50, the cards' part 2).
  F2 DAY: one row per coin for the whole day (HEALTH as_of D 23:59, CARD_HEALTH_V5 line 244; LEVELS' day levels as_of D 00:00).
  F3 EVENT: rows at the fires (one per fire of the engine's CUSUM EXHAUSTION list of D: CARD_Y3_V6 rule 1, ruling 1; '<S>.positions_off':
  one per position), at the minutes holding a fire (TRUTH_COPIES, its card line 68), or per path point (TRUTH_PATH, ruling 16).
  F1b MINUTE_SHIFTED: one row per minute end whose as_of is the end of what the value reads (TRUTH_MINUTE rule 10, the WORDS PATH words):
  1,440 rows per coin, counted (as_of is not read as the minute). A name's form is read from its rows: every row on the minute grid and
  more than one row on a coin: MINUTE; 1,440 rows on every coin, some off the grid: MINUTE_SHIFTED; exactly one row per coin, at 00:00
  or 23:59: DAY; else EVENT. F4 a name whose form is not one its producer's card gives (FORMS_CARD; the 33 basic: MINUTE) is a FAULT.
(a) COVERAGE. A1 every expected producer has a part (the 33 basic producers of the catalogue and ABOVE). A2 every catalogue name of a
  basic producer is in its part unless the settings file its edition reads has no such setting (DROPPED, named with that file); every
  setting of an above producer's settings file is among its names (a shape's names end in it), unless the reasons register states why
  (class MISSING_SETTING: a NOTE with the quote). A3 a MINUTE name has a row at every
  minute end for every coin of its scope (catalogue scope: coin = the roster, btc = BTC, market = MARKET; above the catalogue: MARKET
  when seen, the whole roster when any roster coin is seen; STREAM_HEALTH: the streams its settings name), with a value or empty with
  its reason. A4 a DAY name: one row per coin. A5 an EVENT name of a fire form: one row per fire of the list on its coin (positions
  for .positions_off, a NOTE when it differs: a producer may read its own positions list); with the fire ids on the rows, the fids
  equal the list's. A6 every gap named: producer, name, coin, minutes as
  ranges, or fires. PASS: no gap.
(b) STAMPS (the rules of l0b_minute_check_v3.py aa47584fe1c28dbc, written here again, its code never imported). B1 as_of_us and
  known_at_us whole numbers, known_at_us <= as_of_us. B2 stale 0 or 1. B3 value empty if and only if empty_reason. B4 the banner's
  producer, day, edition and sha16 equal the part manifest's; the edition file in code/ has that sha16; the file's sha16, its text
  sha16, rows, names and coins equal the manifest's. B5 rows sorted by name, coin, as_of_us; no key twice (name, coin, as_of_us, fid).
  B6 THE FIRE ID FORM: every row of an EVENT name carries 'fid=<fid>' among its comma-joined flags (V1.50), the fid one of the day's
  lists. PASS: no fault and the fire id form on every fire row.
(c) MIDNIGHT (a pair). Every MINUTE series (producer, name, coin) of both days: the 15 values of D 23:45 to 23:59, the 16 of D+1
  00:00 to 00:15. M1 CARRIES: the step at midnight no larger than the largest of the 29 steps beside it. M2 SHIFT: one value all 15
  minutes before and another all 16 after: a day value whose window moved by one day. M3 RESTART: present before and empty after, or
  the step larger than every step beside and the value after it 0 (or under a tenth of the value before and rising): a FAULT unless
  its card says so. M4 JUMP: larger than every step beside, neither SHIFT nor RESTART. Every RESTART and JUMP is listed; a name is a
  FAULT when it restarts or jumps on more than half of its coins (5 at least; a restart of a name with fewer than 5 series), unless its
  card says so: registers/DAY_COMPLETE_MIDNIGHT_CARDS_V<newest>.tsv (the line quoted word for word), or a card line naming 00:00 on
  the setting. PASS: no FAULT.
(d) DAY TO DAY (a pair). Per producer, name and coin, both days: present share, empty share, minimum, median, maximum. Flags: D1 EMPTY
  ALL DAY; D2 CONSTANT ALL DAY (two values at least, all equal); D3 the median, or the range (maximum less minimum), more than 10 times
  larger on one day (both non zero; medians of one sign). A flag takes a reason from R0 to R5, else it is a FAULT: R0 a reason a card
  or a settings file states, in registers/DAY_COMPLETE_REASONS_V<newest>.tsv (quoted; '*.coverage' every coverage count); R1 empty with one
  reason the producer's card lists ('Empty reasons'); R2 the name moves on another coin, or on this coin the other day; R3 a word or a
  tag holding one state; R4 one value all day, another the other day (a day value); R5 the same move on more than half of the name's
  coins (5 at least). PASS: no FAULT.
(e) STREAMS (STREAM_HEALTH built). E1 every minute end of each day has every stream's state (S01). E2 a hole (a stream DOWN at a
  minute end, S01; a coin beyond its gap, S04) is named on the values it touches: every value at that minute of every producer whose
  edition imports that stream's reader, for the coins of the hole, is empty with its reason, stale 1, or flagged; each clean value is
  listed (a state empty with a reason, NO_FILE, is a hole too). E3 the holes found outside STREAM_HEALTH: the trades the recording
  lacks (EXTCHECK's MISSING_TRADES.tsv: coin and candle; the touched minute end is the candle's end, read by every window of 60 s or
  more): every value of a trades reader there marked, else a FAULT with the counts; the 19 Jul extremes read by 20 Jul's prior day
  (C11 S06 to S08): listed. PASS: E1, E2 and E3 hold.
```

## 2. The registers it reads beside the cards

- registers/DAY_COMPLETE_MIDNIGHT_CARDS_V2.tsv (e33063ed3bc67ad5): the settings whose card says they start again or step at 00:00 (C10 today's swings and legs, rules 8, 10, 11; C11 the day's high and low; A6 the cold start of rule 14), each line quoted.
- registers/DAY_COMPLETE_REASONS_V3.tsv (0facebf52087b94c): reasons a card or a settings file states (coverage counts, 0/1 flags that did not switch, ruled floors, copies, the WORDS test family, Z2 S05 naming its hole).
- registers/EXTERNAL_CHECK_<D>_SUMMARY_V<newest>.tsv (EXTCHECK): R9, a setting checked equal to outside records on both days.
- ${DATA_DRIVE}/judge_scratch/extcheck/<D>/G1_*/MISSING_TRADES.tsv (EXTCHECK): E3, the trades the recording lacks.
- registers/DAY_COMPLETE_BASES_V1.tsv (fdeca8cf767e127f): R10, the base of a setting on the same coin (A1 S01 to S07, S10, S11 inside S08 and S09).

## 3. The test: every break planted once, each caught (the self-test, 42 expectations)

| Day | Check | Rule | Producer | Name | Coin | Verdict | The finding holds |
|---|---|---|---|---|---|---|---|
| D1 | COVERAGE | A2 | X1 | S06 | - | FAULT | MISSING |
| D1 | COVERAGE | A2 | X1 | S05 | - | NOTE | DROPPED |
| D1 | COVERAGE | A3 | X1 | S01 | AAA | FAULT | 1 minutes without a row |
| D1 | COVERAGE | A5 | XE | S01 | CCC | FAULT | rows 0 |
| D1 | STAMPS | B1 | X1 | - | - | FAULT | B1_known_after_as_of |
| D1 | STAMPS | B2 | X1 | - | - | FAULT | B2_stale_not_0_1 |
| D1 | STAMPS | B3 | X1 | - | - | FAULT | B3_value_reason_disagree |
| D1 | STAMPS | B5 | X1 | - | - | FAULT | B5_key_twice |
| D1 | STAMPS | B6 | XE | S01 | - | FAULT | not in the day |
| D1 | STAMPS | B4 | X2 | - | - | FAULT | edition file sha16 |
| D1 | STREAMS | E2 | X1 | S01 | - | FAULT | trades hole |
| D1 | COVERAGE | F | STREAM_HEALTH | S09 | - | FAULT | rows laid out as EVENT |
| D2 | COVERAGE | A1 | X2 | - | - | FAULT | absent |
| D2 | STAMPS | B4 | X1 | - | - | FAULT | text_sha16 |
| D2 | STREAMS | E1 | STREAM_HEALTH | S01 | liquidations | FAULT | without a state |
| D2 | COVERAGE | A3 | STREAM_HEALTH | S01 | liquidations | FAULT | minutes without a row |
| PAIR | MIDNIGHT | M3 | X1 | S02 | MARKET | FAULT | RESTART |
| PAIR | MIDNIGHT | M4 | X1 | S07 | - | FAULT | JUMP on 6 of 6 |
| PAIR | DAY_TO_DAY | D | X1 | S03 | AAA | FAULT | CONSTANT_ALL_DAY |
| PAIR | DAY_TO_DAY | R3 | X1 | S04 | AAA | NOTE | CONSTANT_ALL_DAY |
| PAIR | DAY_TO_DAY | R5 | X1 | S07 | AAA | NOTE | MOVE_MEDIAN_UP |
| PAIR | DAY_TO_DAY | R4 | X1 | S08 | AAA | NOTE | CONSTANT_ALL_DAY |
| PAIR | DAY_TO_DAY | D | X1 | S09 | FFF | FAULT | MOVE_MEDIAN_UP |
| PAIR | DAY_TO_DAY | R1 | X1 | S10 | AAA | NOTE | EMPTY_ALL_DAY |
| PAIR | DAY_TO_DAY | D | X1 | S10 | BBB | FAULT | EMPTY_ALL_DAY |
| D1 | COVERAGE | F | X1 | S11 | - | FAULT | rows laid out as MINUTE_SHIFTED |
| D1 | COVERAGE | A3 | TRUTH_MINUTE | S01 | - | NOTE | as_of after the minute end on 20 rows |
| PAIR | DAY_TO_DAY | RR | X1 | S12 | AAA | NOTE | CONSTANT_ALL_DAY |
| PAIR | MIDNIGHT | M3 | X1 | S13 | MARKET | NOTE | BY_CARD |
| D1 | STREAMS | E3 | X1 | - | - | FAULT | planted missing trades |
| D2 | STREAMS | E2 | X1 | S01 | - | FAULT | trades hole |
| D1 | STREAMS | E2 | X2 | S01 | - | FAULT | gdelt hole |
| PAIR | DAY_TO_DAY | R9 | X1 | S14 | FFF | NOTE | MOVE_MEDIAN_UP |
| PAIR | DAY_TO_DAY | R7_off | X1 | S15 | FFF | NOTE | switched off |
| D1 | STAMPS | B6 | XE | S01.positions_off | - | NOTE | the position id (pid=) on 1 of 2 |
| D1 | STAMPS | B6 | XE | S02.positions_off | - | FAULT | the fire id on 2 of 3 rows |
| PAIR | DAY_TO_DAY | D | X1 | S15 | FFF | FAULT | MOVE_MEDIAN_UP |
| PAIR | DAY_TO_DAY | R10 | X1 | S16 | FFF | NOTE | MOVE_RANGE_UP |
| PAIR | DAY_TO_DAY | D | X1 | S17 | FFF | FAULT | MOVE_RANGE_UP |
| D1, D2, PAIR | all | control | X1 | S01.strict_off, S01 FFF, S01 and S08 at midnight | - | none | no finding but the hole (E2) |
| broken pair | all | - | - | - | - | FAIL | every verdict FAIL |
| clean pair | all | - | - | - | - | PASS | every verdict PASS, 0 FAULT rows |

Result: SELFTEST ALL EXPECTATIONS HOLD, 42 of 42 (5 Oct 2026 15:45Z, in the workspace; planted days under ${DATA_DRIVE}/judge_scratch/work_XDAY/selftest).
