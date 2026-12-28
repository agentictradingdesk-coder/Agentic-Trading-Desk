# CARD_DAY_COMPLETE_V13 (HCK2 for the JUDGE, 7 Oct 2026, PAPER F258): code/day_complete_v26.py d06b2fca301144d2

Asked by: the JUDGE, FOR HCK2 06:41:09Z ("YES to v26 as the next day check: finish it with its tests"), from the triage of job 8724's close of 20260720_r6 (registers/DAY_COMPLETE_20260720_V1_r14.tsv 4e829c7fc79ebde1) and the JUDGE's question of 06:03:58Z ((1) A5 on LEVELS: the check or the part).

## What it is
v25 (0d6feba31d483667, loaded whole by sha16; card CARD_DAY_COMPLETE_V12.md) plus ONLY two changes. Both make the check read in-force cards it did not read before.

(L) The own clock of an above producer.
- Applies to a producer outside the catalogue whose forms the check holds (v17 FORMS_CARD), whose in-force card gives the own clock (names step_s), and whose in-force settings file has step_s below 60.
- Today that is LEVELS: CARD_LEVELS_V14.md 9b3413aa6a4a3292 line 81, rule 29; SETTINGS_LEVELS_V6.tsv 113b87accd3b83ab: A1.S01 and A1.S02 every 5 s; A1.S03, A1.S04 and A1.S07 every 30 s.
- Which names: a setting itself, or a setting with a variant after a dot (A1.S01.few_off).
- How checked: as v24 checks a catalogue name of that step (STEP_<s>S; 86,400 / s rows a coin; then the minute ends as MINUTE).
- Exception: a name laid out as DAY stays v17's DAY. These are the setting's cut and count rows, one a coin at 00:00 (CARD_LEVELS_V14 line 51: "the cut and count rows").

(S) A variant on another fire list by its card.
- SIDE's '<setting>.replay_off' (the replayed triggers) and '<setting>.all_modes_off' (every mode), CARD_SIDE_V5.md 54e750f25df2cfd3 line 72.
- These are not on the day's CUSUM list. So their COVERAGE A5 and STAMPS B6 rows are NOTEs quoting that line.

Every other rule and check is v25's, line for line.

## Call
Unchanged: day_complete_v26.py <D> --root <root> --for <roster root> --workers 2. It prints 'V26 own clocks: LEVELS A1.S01=5s,...'.

## Tests
- Selftest: V26 SELFTEST PASS, which is v25's (v20, v21, v22, v23, v24 G+P 11, v25 RANGE) plus L+S 8 cases:
  - LEVELS 5 s whole; a variant whole; a step missing; minute ends only for a 5 s name;
  - a cut row stays DAY; no clock stays MINUTE; A1.S010 is not A1.S01;
  - SIDE's two variants NOTE; SIDE S01 and another producer stay FAULT.
- Real day 20260720_r6 (sealed), jobs 8727 (d1), 8728 (d3), 8731 (the pair). Of v25's FAULT rows, exactly the check-side ones go:
  - LEVELS A5 740: now 20 NOTE STEP_5S/30S, every step present;
  - SIDE A5 260 and B6 8: now 268 NOTE;
  - the STAMPS B6 '*' row.
  Every data row is kept: STREAMS E2 150, HEALTH 115, TRUTH_MINUTE A3 16 and B5 1, EDITION E4 LEVELS 1, COVERAGE A1 HEALTH 1.
- Real day 20260721_r6 (the 6 Oct build): 20 more FAULT rows than v25, LEVELS's old minute layout against CARD_LEVELS_V14's own clock: 'rows laid out as MINUTE; the card gives STEP_5S'.
