# Z1 macro_calendar: the card (edition 2)

Producer Z1: 20 metrics in 13 settings. Stream: the macro calendar knowledge/MACROCAL_V2.csv, read through prod_reader_news_v1.py (3686aeac1ae2a21f; spec SOURCE_SPEC_news_V2.md). Status: defined; build and test next. Rulings applied (the JUDGE, 4 Oct 2026; the owner rules in the morning): the calendar MACROCAL_V2 (spec OPEN-N1 A); the raw calendar rows, not the old store's MACRO_CLOCK (OPEN-N2 A); a day counts as covered only when the calendar holds its 24 FUNDING_RESET_1H rows, else the value is empty and named NOT_COVERED (OPEN-N6 A). No measured number is written here: the scale is T6's.

## 1. Purpose and meaning

**What it is.** The scheduled macro prints (CPI, PPI, NFP, the FOMC statement, press conference, meeting and minutes, the Deribit expiry, the other US releases) around one moment u: the minutes to the next print and its kind, the minutes since the last print and its kind, the window word (a print due within 5 or 30 minutes, or one that hit within 15 or 60 minutes), the kind of the print that names the window, how many prints are inside the windows, the four window flags, which clock reached its 2-day cap, and whether the calendar covers the day. One value for the whole market per moment: a calendar has no coin.

**What it is used for.** Is a macro number about to print, or did one just print: stay out before a print, and read a move just after one as news, not as flow.

**How to read it.**
- Empty is never "no print": NOT_COVERED = the calendar does not cover a day the value reads (MACROCAL_V2 covers 7 to 15 Aug 2025, 7 to 15 Dec 2025, 7 to 15 Jan 2026 and 7 Mar to 31 Dec 2026, spec F10 and F12, so most of the replay year before March 2026 is NOT_COVERED); NO_FILE = no calendar file.
- 2,880 with the cap word = no print within 2 days (a weekend or a quiet stretch); the clocks never look further than 2,880 minutes.
- The calendar is a schedule, known before the time it names (spec A3): a value has no arrival delay. It was fetched on 12 Aug and 2 Oct 2026: a print moved after its fetch is wrong for the days before the move.
- The prints of V2 sit on whole minutes (every time_utc ends in :00), so at a minute end the two clocks are exact whole minutes; at a fire second they are rounded (rule 3, rule 4).
- The window words are spelled in letters (PRE_FIVE, PRE_THIRTY, POST_FIFTEEN, POST_SIXTY, NONE): the record's PRE5, PRE30, POST15, POST60.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)





**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The scale and the limits.** Filled by the test run (T6).

**The settings.** Every setting is market wide, read at the minute end (the value at the moment u = the minute end); at a fire, the last full minute end. Blanks: what is given (a clock, a kind, a word, a count, a flag), how far back and how far ahead it reads, and the kinds (the macro kinds; OTHER_MACRO left out beside).

| Setting | Given | Reads back | Reads ahead | Metrics |
|---|---|---|---|---|
| S01 | minutes to the next print, rounded up | | 2,880 min | m8_min_to_next@m0, m8_min_to_next |
| S02 | the next print's kinds | | 2,880 min | m8_next_kind@m0, m8_next_kind |
| S03 | minutes since the last print, rounded down | 2,880 min | | m8_min_since_last@m0, m8_min_since_last |
| S04 | the last print's kinds | 2,880 min | | m8_last_kind@m0, m8_last_kind |
| S05 | the window word | 60 min | 30 min | m8_window@m0, m8_window |
| S06 | the cap word: NONE, NEXT, LAST or BOTH | 2,880 min | 2,880 min | m8_capped@m0, m8_capped |
| S07 | 1 when u's day is not covered, else 0 | | | m8_hole@m0, m8_hole |
| S08 | the kinds of the print that names the window | 60 min | 30 min | O.macro_event_type |
| S09 | the prints inside the windows | 60 min | 30 min | O.macro_n_prints_active |
| S10 | 1 when a print is due within 30 min | | 30 min | O.macro_is_pre30 |
| S11 | 1 when a print is due within 5 min | | 5 min | O.macro_is_pre5 |
| S12 | 1 when a print hit within 15 min | 15 min | | O.macro_is_post15 |
| S13 | 1 when a print hit within 60 min | 60 min | | O.macro_is_post60 |

m8_x and m8_x@m0 are one series at the minute ends (the old store read the same rows): at a fire the setting gives the last full minute end, the fire minute's start, which is m8_x@m0's read; m8_x read the minute end before it (the old minute store's as-of m0 - 1), given beside, switched off (V-PREV). The O.macro_* metrics have no description in the brief: their names give the windows (30, 5, 15, 60 minutes), the rules of part 3 give the rest (OPEN-4, OPEN-5).

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | File | Days read |
|---|---|---|
| the macro calendar | FOR/knowledge/MACROCAL_V2.csv (one file for every day), through NewsReader(calendar='V2').calendar() | the rows of D - 2 to D + 2 a value's span touches (rule 11) |
| the moment | the caller: a minute end of D (day()), or a fire second e (at()) | |

**Outputs**, per setting: one value for the market at each of the 1,440 minute ends of D (00:00 to 23:59); at a fire, the value at the last full minute end and the variants. A value is a whole number of minutes (S01, S03), a word (S02, S04, S08: kinds, several joined by _AND_ in alphabetical order, or NONE; S05: PRE_FIVE, PRE_THIRTY, POST_FIFTEEN, POST_SIXTY or NONE; S06: NONE, NEXT, LAST or BOTH), a count (S09), 0 or 1 (S07, S10 to S13), or empty with its reason.

With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | Z1, its reader and stamper, each with sha16 |
| source | the calendar file, with sha16 |
| as_of | u (the minute end, or the fire second for V-FIRE) |
| known_at | as_of: a schedule is known before the time it names (spec A3) |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 0 s: no feed, nothing goes stale |
| stale | always false |
| empty_reason | none, or the reason |

Beside, switched off:
- V-FIRE (named <setting>.fire_second_off, at a fire): the value at the fire second e itself.
- V-PREV (<setting>.prev_minute_off, at a fire): the value at the minute end before the last full one, m_r - 60 s (the old register's read of m8_x).
- V-NOOTHER (<setting>.noother_off): OTHER_MACRO left out of the prints (the brief's dial note: the owner may drop OTHER_MACRO, the BLS monthly schedule).
- V-OWNDAY (<setting>.ownday_off): a value empty NOT_COVERED only when u's own day is not covered (the ruling read word for word; rule 11).

Empty reasons: NO_FILE, NOT_COVERED.
Flags: DUPLICATE_ROW.
A changed file: REFUSED, nothing written (A1 rule 15).

## 3. Where the information comes from, and how it is processed

**Source.** The calendar (spec SOURCE_SPEC_news_V2.md, quoted there word for word): FOR/knowledge/MACROCAL_V2.csv, a header and one scheduled event a row: utc_ts (UTC seconds), date, time_utc, event_type (CPI, PPI, NFP, FOMC_STMT, FOMC_PRESS, FOMC_MEET, FOMC_MINUTES, OPEX_DERIBIT, OTHER_MACRO, FUNDING_RESET_1H, FUNDING_RESET_8H), event_name, region, source_method, confidence (CONFIRMED, DERIVED, MEETING-DAY, REFUSED), notes and the local time. The reader keeps every row: t = utc_ts checked against date + time_utc (a row whose two times differ, or with no date, is bad: the 4 REFUSED FOMC_MINUTES rows of V2 have no date, spec F8, Q-K1); dup = a row whose (utc_ts, event_type, event_name) was seen before. The funding grid is DERIVED, 24 FUNDING_RESET_1H rows and 3 FUNDING_RESET_8H rows a day on the days V2 covers (spec F10).

The file is read only through prod_reader_news_v1.py (NewsReader(for_root, packs, calendar='V2', expected).calendar()).

**Processing.** Each line is a requirement; its ruling is in brackets. CAP = 2,880 minutes (the brief's M8 dial). Times are exact, in microseconds; a print's t is whole seconds.
1. The prints: the calendar rows that are not bad, whose event_type does not start with FUNDING_, and whose confidence is not REFUSED; a print is at its row's t; a repeated row counts once. On V2 the kinds are CPI, PPI, NFP, FOMC_STMT, FOMC_PRESS, FOMC_MEET, FOMC_MINUTES, OPEX_DERIBIT and OTHER_MACRO. [spec: the FUNDING kinds are the funding grid, Z3's clock (OPEN-9); Q-K1 for REFUSED (OPEN-10)]
2. A value describes a moment u: a minute end of D, or a moment at a fire (rule 14).
3. The next print: the earliest print time t_n with u < t_n <= u + CAP. S01 = t_n - u in minutes, rounded up to a whole minute; S02 = the distinct kinds of the prints at t_n, in alphabetical order, joined by _AND_. No print in (u, u + CAP]: S01 = 2,880 and S02 = NONE. [the brief, M8: the first print after the moment, capped; OPEN-1]
4. The last print: the latest print time t_l with u - CAP <= t_l <= u (a print at u is the last, 0 minutes since). S03 = u - t_l in minutes, rounded down; S04 = its kinds, as S02. No print in [u - CAP, u]: S03 = 2,880 and S04 = NONE. [the brief, M8]
5. S06: NONE when rules 3 and 4 both found a print; NEXT when only rule 3 found none; LAST when only rule 4 found none; BOTH when neither did. [OPEN-2]
6. S05: the next print is a candidate when t_n - u <= 30 min, the last print when u - t_l <= 60 min. One candidate: the next gives PRE_FIVE when t_n - u <= 5 min, else PRE_THIRTY; the last gives POST_FIFTEEN when u - t_l <= 15 min, else POST_SIXTY. Two candidates: the nearer print names the window (the smaller of t_n - u and u - t_l), the next one at equal distance. No candidate: NONE. [the brief, M8: the nearer print names the window, the 5 and 15 words win over 30 and 60; OPEN-3, OPEN-6]
7. S08: the kinds of the prints at the time of the print that names the window, as S02; NONE when S05 is NONE.
8. S09: the prints (rows, a repeated row once) with u < t <= u + 30 min or u - 60 min <= t <= u. [OPEN-5]
9. S10 = 1 when a print is in (u, u + 30 min], else 0; S11 the same over (u, u + 5 min]; S12 = 1 when a print is in [u - 15 min, u], else 0; S13 the same over [u - 60 min, u]. Each flag stands alone. [OPEN-4]
10. Coverage: a UTC day is covered when the calendar holds a FUNDING_RESET_1H row, not bad, at each of its 24 whole hours (00:00 to 23:00). S07 = 1 when u's day is not covered, else 0. [the JUDGE: OPEN-N6 A]
11. A value is empty NOT_COVERED unless every day its span touches is covered. The spans: S01, S02 (u, t_n], or (u, u + CAP] when no print is found; S03, S04 [t_l, u], or [u - CAP, u]; S06 both of them; S05, S08, S09 [u - 60 min, u + 30 min]; S10 (u, u + 30 min]; S11 (u, u + 5 min]; S12 [u - 15 min, u]; S13 [u - 60 min, u]. A span touches the days from the day of its first moment (a span open at u starts on u's day) to the day of its last moment. S07 reads only u's day and is never NOT_COVERED. Beside, switched off, V-OWNDAY: empty only when u's own day is not covered. [the JUDGE's ruling, applied to every day the value reads: OPEN-7]
12. No calendar file (or only a .part): every setting is empty NO_FILE, not stale.
13. A bad row is never a print and never a coverage row, and flags nothing (OPEN-8). A repeated print row counts once; when its t is inside a value's span (rule 11), the value is flagged DUPLICATE_ROW:<its kind>. A FUNDING_* or REFUSED row flags nothing. An empty value carries no flag. [A1 rule 10, A1 O8]
14. At a fire e: every setting gives the value at the last full minute end m_r (the minute end at or before e); beside, switched off, V-FIRE (rules 3 to 13 at u = e) and V-PREV (rules 3 to 13 at u = m_r - 60 s). [A1 rule 12; V-PREV is the old register's read of m8_x]
15. Beside every setting, switched off: V-NOOTHER (rules 1 to 14 with OTHER_MACRO not a print) and V-OWNDAY (rule 11).
16. known_at = as_of; stale is false; max_staleness 0 s. [spec A3: a schedule known before its time]
17. The calendar file is checked against its expected sha16: a changed file stops the run and nothing is written. [A1 rule 15]

**Choices no record decides** (OPEN, the recommended option first; the JUDGE applies A until the owner rules):
- OPEN-1 The clocks at a moment that is not a whole minute (a fire second): A whole minutes, the clock to the next print rounded up and the clock since the last rounded down (a print due in 30 s reads 1, never 0); B exact minutes to 2 decimals.
- OPEN-2 The cap: A a word, NONE, NEXT, LAST or BOTH (which clock found no print within 2,880 minutes); B 1 when either clock is capped, else 0.
- OPEN-3 The window edges: A closed (a print exactly 5 minutes ahead is PRE_FIVE, one exactly 15 minutes ago POST_FIFTEEN); B the windows after a print half open (exactly 15 minutes ago is POST_SIXTY).
- OPEN-4 The four flags: A each alone (a print due within 5 minutes sets S10 and S11); B one hot from S05 (S10 = 1 only when S05 is PRE_THIRTY).
- OPEN-5 S09: A every print row (CPI and OTHER_MACRO at one second count 2); B every print time (they count 1).
- OPEN-6 A tie between the next and the last print: A the next names the window (the print a trade must still face); B the last.
- OPEN-7 NOT_COVERED: A every day the span touches (a clock that runs into a day the calendar does not hold cannot say no print is there); B u's own day only (V-OWNDAY, the ruling's words).
- OPEN-8 A bad row: A no print and no flag (the 4 bad rows of V2 are REFUSED rows with no date, spec F8); B a bad row with a time flags the values whose span holds it, BAD_INPUT.
- OPEN-9 The kinds: A every kind but FUNDING_*; B OTHER_MACRO left out too (V-NOOTHER).
- OPEN-10 A REFUSED row with a date: A never a print (the lane refused to date it, Q-K1); B a print.

## 4. Edge cases

Each case is a small planted input and its exact answer. Day D = 2026-08-21 (a Friday), m = 12:00 unless said; times are seconds after (+) or before (-) m; a print is CONFIRMED unless said. Every plant holds the funding grid (FUNDING_RESET_1H at every whole hour, FUNDING_RESET_8H at 00:00, 08:00 and 16:00) on D-3 to D+3 (18 to 24 Aug) unless said, so those days are covered, and no print unless said. A minute end is read through day() at m; a case at a fire through at().

**The stream cases (Z1 reads the calendar itself; A1's stream cases are of the liquidation stream and do not apply):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | the calendar changed after its sha16 was taken | every setting refused, nothing written |
| E2 | no file | no calendar file | every setting empty NO_FILE, not stale |
| E3 | no print | the grid alone | S01 2,880; S02 NONE; S03 2,880; S04 NONE; S05 NONE; S06 BOTH; S07 0; S08 NONE; S09 0; S10 to S13 0; known_at = m, not stale |
| E4 | funding rows are not prints | at 16:00 (a FUNDING_RESET_1H and a FUNDING_RESET_8H row at m) | S03 2,880; S04 NONE; S09 0; S12 0 |
| E23 | a REFUSED row with a date | FOMC_MINUTES, REFUSED, at +600 | S01 2,880; S02 NONE; S05 NONE; S09 0 |
| E24 | a bad row | a REFUSED FOMC_MINUTES row with no date | S01 2,880; S02 NONE; no flag |
| E26 | a repeated row | CPI at +600 written twice | S01 10 and S09 1, both flagged DUPLICATE_ROW:CPI; S03 2,880, no flag |
| E27 | a repeated row outside the span | CPI at -7,200 written twice | S03 120, flagged DUPLICATE_ROW:CPI; S05 NONE and S13 0, no flag |
| E28 | D not covered | no funding row on D | S07 1; S01, S03, S05, S10 empty NOT_COVERED (V-OWNDAY the same) |
| E29 | 23 hourly rows | D's 05:00 FUNDING_RESET_1H row missing | S07 1; S01 empty NOT_COVERED |
| E41 | nothing in reach | no funding row on D-3 to D+3 | S07 1; S01, S03 empty NOT_COVERED |
| E42 | the flag of an empty value | D not covered; CPI at +600 written twice | S01 empty NOT_COVERED, no flag |
| E37 | a full day | the grid alone | S01 and S05: 1,440 rows |

**Z1's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E5 | 30 minutes ahead | CPI at +1,800 | S01 30; S02 CPI; S05 PRE_THIRTY; S08 CPI; S09 1; S10 1; S11 0; S06 LAST |
| E6 | just past 30 | CPI at +1,801 | S01 31 (rounded up); S05 NONE; S08 NONE; S09 0; S10 0 |
| E7 | 5 minutes ahead | CPI at +300 | S01 5; S05 PRE_FIVE; S09 1; S10 1; S11 1 |
| E8 | just past 5 | CPI at +301 | S01 6; S05 PRE_THIRTY; S10 1; S11 0 |
| E9 | a print at m | CPI at 0 | S01 2,880; S03 0; S04 CPI; S05 POST_FIFTEEN; S06 NEXT; S08 CPI; S09 1; S12 1; S13 1 |
| E10 | 15 minutes after | CPI at -900 | S03 15; S05 POST_FIFTEEN; S12 1; S13 1 |
| E11 | just past 15 | CPI at -901 | S03 15 (rounded down); S05 POST_SIXTY; S12 0; S13 1 |
| E12 | 60 minutes after | CPI at -3,600 | S03 60; S05 POST_SIXTY; S09 1; S13 1 |
| E13 | just past 60 | CPI at -3,601 | S03 60; S05 NONE; S08 NONE; S09 0; S13 0 |
| E14 | the nearer print names the window | CPI at -600, PPI at +180 | S01 3; S03 10; S05 PRE_FIVE; S06 NONE; S08 PPI; S09 2; S10 1; S11 1; S12 1; S13 1 |
| E15 | the nearer is the last | CPI at -120, PPI at +1,500 | S01 25; S03 2; S05 POST_FIFTEEN; S08 CPI; S10 1; S11 0; S12 1 |
| E16 | a tie | CPI at -300, PPI at +300 | S05 PRE_FIVE; S08 PPI |
| E17 | two prints at one second | CPI and OTHER_MACRO at +1,800 | S01 30; S02 CPI_AND_OTHER_MACRO; S08 CPI_AND_OTHER_MACRO; S09 2; V-NOOTHER: S02 CPI, S08 CPI, S09 1 |
| E18 | OTHER_MACRO alone | OTHER_MACRO at +600 | S01 10; S02 OTHER_MACRO; S05 PRE_THIRTY; V-NOOTHER: S01 2,880, S02 NONE, S05 NONE |
| E19 | the kinds' order | PPI, then CPI, at +600 | S02 CPI_AND_PPI |
| E44 | three kinds | OPEX_DERIBIT, NFP and FOMC_STMT at +600 | S02 FOMC_STMT_AND_NFP_AND_OPEX_DERIBIT; S09 3 |
| E20 | the cap reached exactly | CPI at +172,800 | S01 2,880; S02 CPI; S06 LAST |
| E21 | past the cap | CPI at +172,860 | S01 2,880; S02 NONE; S06 BOTH |
| E22 | the last print at the cap | CPI at -172,800 | S03 2,880; S04 CPI; S06 NEXT |
| E25 | MEETING-DAY and DERIVED rows are prints | FOMC_MEET (MEETING-DAY) at +600, FOMC_PRESS (DERIVED) at -600 | S01 10; S02 FOMC_MEET; S03 10; S04 FOMC_PRESS; S05 PRE_THIRTY (a tie: the next); S08 FOMC_MEET |
| E43 | S09's edges | CPI at +1,800, PPI at -3,600, NFP at +1,801 | S01 30; S02 CPI; S05 PRE_THIRTY; S08 CPI; S09 2 |
| E30 | D+1 not covered, a print before it | D+1 not covered; CPI at +3,600 | S01 60; S02 CPI; S03 2,880; S05 NONE; S06 LAST |
| E31 | D+1 not covered, no print before it | D+1 not covered | S01 and S06 empty NOT_COVERED; S03 2,880; S07 0; V-OWNDAY: S01 2,880, S06 BOTH |
| E32 | D-1 not covered, at 00:30 | m 00:30; D-1 not covered | S01 2,880; S03, S05, S13 empty NOT_COVERED; S07 0; S10, S11, S12 0; V-OWNDAY: S05 NONE |
| E33 | the edge of that span | m 01:00; D-1 not covered | S05 NONE; S13 0 (their spans start at 00:00 of D) |
| E34 | one minute before it | m 00:59; D-1 not covered | S05 and S13 empty NOT_COVERED |
| E35 | midnight | m 00:00; CPI at -60 (23:59 of D-1) | S03 1; S04 CPI; S05 POST_FIFTEEN; S12 1 |
| E36 | the day's last minute end | m 23:59; CPI at +60 (00:00 of D+1) | S01 1; S02 CPI; S05 PRE_FIVE; S11 1 |
| E45 | a clock over midnight | m 23:00; CPI at +34,200 (08:30 of D+1) | S01 570; S02 CPI |
| E38 | a fire 30 s after m | at +30; CPI at +330 | S01 6; S05 PRE_THIRTY; S11 0; V-FIRE: S01 5, S05 PRE_FIVE, S11 1; V-PREV: S01 7, S05 PRE_THIRTY |
| E39 | the 15 minute edge at a fire | at +31; CPI at -870 | S03 14; S05 POST_FIFTEEN; S12 1; V-FIRE: S03 15, S05 POST_SIXTY, S12 0; V-PREV: S03 13 |
| E40 | a fire at a minute end | at +0; CPI at +300 | S01 5; V-FIRE: S01 5; V-PREV: S01 6 |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as files (code/plant_Y_v1.py: the calendar MACROCAL_V2.csv with its funding grid and prints), run through the producer: a minute end through day() at m, a fire through at() | every setting the case is about gives its exact answer, flags, stated stamps and stated variants |
| T2 Two readings | each case through the independent reading (code/oracle_Z1_v1.py), before building: edges_check_v14.py --card | it equals the hand answer |
| T3 Real day | 17 Sep (20260917): every setting and variant at the 1,440 minute ends, against the independent reading run on the raw calendar rows (read apart from the reader) | every value equal, every difference explained |
| T4 Stamps and empties | every value of T3 through stamp_rows | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | the day built twice | the same hash |
| T6 Levels | from T3 | the scale written (part 1) |

**Results (the JUDGE lane F, 4 Oct 2026; edition 2 = edition 1 with these lines, nothing else changed):**
- T2: edges_check_v14.py --card CARD_Z1_V1.md --selftest: SELFTEST ALL EXPECTATIONS HOLD; EDGES Z1: 45 cases, 13 settings: PASS, against oracle_Z1_v2.py 54d1123a047dfee4 (oracle_Z1_v1.py 579625e56cc18de3 failed 19 answers: a Decimal // truncates toward 0 before D, so the day of a time before 00:00 of D was wrong; the hand answers stood, the reading was fixed in v2).
- T1: prove_Z1_v1.py --root plants_Z1_r1: 45 cases through prod_Z1_v1 834a46727580e8b7: PASS (2.1 s).
- Breaks, each caught: ROUND (rule 3 rounded down) 4 failures; EDGE (rule 6 PRE_FIVE half open) 3; TIE (rule 6, a tie to the last) 4; COVER (rule 11, u's own day only) 7; REFUSED (rule 1, a REFUSED row a print) 4.
- T3 (runner job 5009): 17 Sep, 59,943 values (13 settings x 3 at the 1,440 minute ends, and 97 at() reads x 13 x 3 with V-FIRE and V-PREV) against oracle_Z1_v2.real() on the raw MACROCAL_V2.csv: ALL EQUAL. At 00:00 of 17 Sep: 1,920 minutes to OPEX_DERIBIT (08:00 of 18 Sep), 330 since FOMC_PRESS (18:30 of 16 Sep), window NONE.
- T4: 56,160 values stamped, 0 empty (17 Sep is covered), 0 stamps wrong; the stamper refused 2 of 2 planted faults: PASS.
- T5: day(20260917) twice: 24d688cd92d180c9 and 24d688cd92d180c9: SAME; one day() run 0.15 s on the Mac (56,160 rows, 39 names).
