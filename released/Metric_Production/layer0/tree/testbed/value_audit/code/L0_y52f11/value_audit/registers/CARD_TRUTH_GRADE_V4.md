# TRUTH_GRADE: the card (edition 3)

**Edition 3 (HCK2 for the JUDGE, 6 Oct 2026, board gH: IMPORT ONLY; PAPER F258)** = CARD_TRUTH_GRADE_V2.md (037c642510eadb75) with one change and nothing else: the producer is code/prod_TRUTH_GRADE_v3.py (e081d72c3d4d1e6c) = edition 2 (prod_TRUTH_GRADE_v2.py 6d16a69c9ba0fba3, which imported edition 1 prod_TRUTH_GRADE_v1.py 8051b7eb374a6493 whole) in one file: edition 1's lines byte for byte and edition 2's l0b() and stamp_rows(), with TRUTH_PATH loaded through code/edition_loader_v1.py (EL.load('TRUTH_PATH'): the newest row of registers/PRODUCER_EDITIONS.tsv, its sha16 checked), never prod_TRUTH_PATH_v1.py by name (FOR ALL 21:41:50Z, THE IMPORT FIX SPLIT; the guard list work_DB2/v36/t1/guard_pairs_1.txt row 64). The two names the in-force TRUTH_PATH edition does not carry itself (US, day_of) are read from its edition-1 core TP.E1, inside TRUTH_PATH's own chain. Every rule, setting, edge case and value of edition 2 holds unchanged; the producer stamp and the manifest name the in-force TRUTH_PATH file. Its day driver: work_HCK2/drivers/drive_fid_TRUTH_GN_v3.py (7e88b217dd71b53e; = work_FID/drive_fid_TRUTH_GN_v2.py b812b5b65aa9950c through the loader); its prover code/prove_TRUTH_GRADE_v2.py (27bff5af8caea3f2) and the TRUTH_PATH prover code/prove_TRUTH_PATH_v5.py (ba1d9393e0d39520), both import only. Edition 2's card follows unchanged; the proof of edition 3 is at the end of part 5.

**Edition 2 (FID, the JUDGE lane, 5 Oct 2026, package FID, board item 1g)** = CARD_TRUTH_GRADE_V1.md (a4b3bfdfc55fd308) plus THE FIRE ID FORM, nothing else changed: rule 14 (part 3), the built day's rows (part 2), case E35 (part 4), the tests of this edition (part 5, at the end). Producer: code/prod_TRUTH_GRADE_v2.py (6d16a69c9ba0fba3) = code/prod_TRUTH_GRADE_v1.py (8051b7eb374a6493) imported whole and checked by its sha16 at import (every value, row, call and stamp of that edition unchanged), plus l0b(out, fires); the form's one helper code/l0b_fire_form_v1.py (ddabd763d8519738). Settings registers/SETTINGS_TRUTH_GRADE_V1.tsv and the reading code/oracle_TRUTH_GRADE_v1.py unchanged (the new case is a structure case: its exact flags are checked by T1).


Producer TRUTH_GRADE: 38 metrics in 38 settings, built on TRUTH_PATH (its rows taken as arguments, STEP2_BUILD_SKILL_V2): per fire and entry (fade, ride), the owner's gradings of the path: at each offer level the first touch, its speed, the heat before it and its band; the offer size, the line and the verdict. Input: TRUTH_PATH's 240-minute paths (CARD_TRUTH_PATH_V1.md S03, S05) and their quotes beside. Brief: BRIEF_TRUTH_V1.md. Definitions: the owner's THOUGHT_PROCESS_V2.md (0d4e3bf9bf621462) s2 and s3, his words and his numbers, never changed. Status: defined; build and test next. No measured number is written here: the scale is T6's.

## 1. Purpose and meaning

**What it is.** For one fire and one entry, the shape of its 240-minute path in the owner's vocabulary (s2): THE OFFER, the highest level reached from the entry within the window and when (size SMALL +0.5, FAIR +0.8, FULL +1.0, BIG +1.5; speed FAST within 60 minutes, SLOW within 240, NONE); THE HEAT BEFORE THE OFFER, the deepest point between the entry and the first touch of the offer level (NO HEAT never below -0.25, SMALL down to -0.5, MEDIUM down to -1.0, BIG down to -1.5, DEEP down to -2.0, BURN below -2.0), read at each offer level separately; the line "offer <size>, <speed>, after a <heat> heat"; and the verdict (s3): GOOD ENTER, GOOD WAIT or GOOD SKIP.

**What it is used for.** The truth register (s8 step 2): every filled fire, fade and ride, its shape line at each offer level and its verdict; then each of the eight questions is read against it (s8 step 3): the SKIP pile must burn or die more, the ENTER pile pay the offer before any big heat, the WAIT pile take its heat first and pay after (s1). It is hindsight, never an input at the fire (brief s6).

**How to read it.**
- Every number is in points net of fee (TRUTH_PATH): +0.5 is 0.59 percent of price in the fade's favour.
- A touch is the seconds from the entry to the first moment the path stands at or above the level; empty NO_TOUCH when it never does within 240 minutes (then the speed is NONE). Never read NO_TOUCH as a time.
- The heat at a level is read before that level's first touch: the heat before +0.5 can be SMALL while the heat before +1.0 is MEDIUM (s2). With no touch it is the deepest point of the whole window.
- The headline line and the verdict read the heat at the SMALL offer (+0.5), s2 and s3.
- Empty = TRUTH_PATH's path is empty (NO_FILE, FEED_HOLE: its reason passes through); known at e + 240 minutes, never at the fire.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)









**The five decisions.** None at the fire (hindsight). After the fact: entry (enter, wait or skip) is scored by the verdict; side and fade or ride by the fade's settings against the ride's; exit: the touches and speeds say when the offer came (the money is TRUTH_NET's); why: none.

**The settings.** Blanks: the entry (fade: the fire's side; ride: the mirror), the level L (the offer levels of s2: +0.5, +0.8, +1.0, +1.5), what is given. Every setting reads the entry's 240-minute path; one metric each.

| Setting | Entry | Level | What | Value | Metrics |
|---|---|---|---|---|---|
| S01 | fade | +0.5 | touch | seconds from e to the first touch of the level within 240 min | fade_touch_0.5 |
| S02 | fade | +0.8 | touch | seconds from e to the first touch of the level within 240 min | fade_touch_0.8 |
| S03 | fade | +1 | touch | seconds from e to the first touch of the level within 240 min | fade_touch_1 |
| S04 | fade | +1.5 | touch | seconds from e to the first touch of the level within 240 min | fade_touch_1.5 |
| S05 | fade | +0.5 | speed | FAST, SLOW or NONE | fade_speed_0.5 |
| S06 | fade | +0.8 | speed | FAST, SLOW or NONE | fade_speed_0.8 |
| S07 | fade | +1 | speed | FAST, SLOW or NONE | fade_speed_1 |
| S08 | fade | +1.5 | speed | FAST, SLOW or NONE | fade_speed_1.5 |
| S09 | fade | +0.5 | heat | the deepest point before the first touch (the whole window with none), points | fade_heat_0.5 |
| S10 | fade | +0.8 | heat | the deepest point before the first touch (the whole window with none), points | fade_heat_0.8 |
| S11 | fade | +1 | heat | the deepest point before the first touch (the whole window with none), points | fade_heat_1 |
| S12 | fade | +1.5 | heat | the deepest point before the first touch (the whole window with none), points | fade_heat_1.5 |
| S13 | fade | +0.5 | heatband | NO_HEAT, SMALL, MEDIUM, BIG, DEEP or BURN | fade_heatband_0.5 |
| S14 | fade | +0.8 | heatband | NO_HEAT, SMALL, MEDIUM, BIG, DEEP or BURN | fade_heatband_0.8 |
| S15 | fade | +1 | heatband | NO_HEAT, SMALL, MEDIUM, BIG, DEEP or BURN | fade_heatband_1 |
| S16 | fade | +1.5 | heatband | NO_HEAT, SMALL, MEDIUM, BIG, DEEP or BURN | fade_heatband_1.5 |
| S17 | fade | the highest reached | offer_size | NONE, SMALL, FAIR, FULL or BIG | fade_offer_size |
| S18 | fade | +0.5 | line | offer <size>, <speed>, after a <heat> heat | fade_line |
| S19 | fade | +0.5 | verdict | GOOD_ENTER, GOOD_WAIT or GOOD_SKIP | fade_verdict |
| S20 | ride | +0.5 | touch | seconds from e to the first touch of the level within 240 min | ride_touch_0.5 |
| S21 | ride | +0.8 | touch | seconds from e to the first touch of the level within 240 min | ride_touch_0.8 |
| S22 | ride | +1 | touch | seconds from e to the first touch of the level within 240 min | ride_touch_1 |
| S23 | ride | +1.5 | touch | seconds from e to the first touch of the level within 240 min | ride_touch_1.5 |
| S24 | ride | +0.5 | speed | FAST, SLOW or NONE | ride_speed_0.5 |
| S25 | ride | +0.8 | speed | FAST, SLOW or NONE | ride_speed_0.8 |
| S26 | ride | +1 | speed | FAST, SLOW or NONE | ride_speed_1 |
| S27 | ride | +1.5 | speed | FAST, SLOW or NONE | ride_speed_1.5 |
| S28 | ride | +0.5 | heat | the deepest point before the first touch (the whole window with none), points | ride_heat_0.5 |
| S29 | ride | +0.8 | heat | the deepest point before the first touch (the whole window with none), points | ride_heat_0.8 |
| S30 | ride | +1 | heat | the deepest point before the first touch (the whole window with none), points | ride_heat_1 |
| S31 | ride | +1.5 | heat | the deepest point before the first touch (the whole window with none), points | ride_heat_1.5 |
| S32 | ride | +0.5 | heatband | NO_HEAT, SMALL, MEDIUM, BIG, DEEP or BURN | ride_heatband_0.5 |
| S33 | ride | +0.8 | heatband | NO_HEAT, SMALL, MEDIUM, BIG, DEEP or BURN | ride_heatband_0.8 |
| S34 | ride | +1 | heatband | NO_HEAT, SMALL, MEDIUM, BIG, DEEP or BURN | ride_heatband_1 |
| S35 | ride | +1.5 | heatband | NO_HEAT, SMALL, MEDIUM, BIG, DEEP or BURN | ride_heatband_1.5 |
| S36 | ride | the highest reached | offer_size | NONE, SMALL, FAIR, FULL or BIG | ride_offer_size |
| S37 | ride | +0.5 | line | offer <size>, <speed>, after a <heat> heat | ride_line |
| S38 | ride | +0.5 | verdict | GOOD_ENTER, GOOD_WAIT or GOOD_SKIP | ride_verdict |

The line and the verdict read the heat at +0.5 (the headline, s2); the line's speed is the speed at the level of its offer size. Every metric of the brief's 38 gradings is in exactly one setting.

**The scale and the limits.** Filled by the test run (T6).
## 2. Inputs and outputs

**Inputs**, for the fires of a day D:

| Input | Producer and settings | Days |
|---|---|---|
| the fires | the caller's argument, as TRUTH_PATH's (fire_rows) | D |
| the 240-minute paths | TRUTH_PATH S03 (fade) and S05 (ride), and S03.quotes_off, S05.quotes_off: its day rows, taken as an argument (inputs = {'TRUTH_PATH': {D: (rows, manifest)}}); TRUTH_PATH is run only when none are given | D (TRUTH_PATH reads D-1 and D+1 itself) |

**Outputs**, per setting, for every fire of the rows given, keyed by its fid:
- touch: seconds, exact to the microsecond (up to 6 decimals), or empty NO_TOUCH; speed and heatband, offer_size and verdict: a word; heat: points, 6 decimals; line: the owner's words, for example "offer SMALL, FAST, after a NO HEAT heat" (written in the edge cases in capitals, every other run of characters one underscore: OFFER_SMALL_FAST_AFTER_A_NO_HEAT_HEAT).
- at(e', fire): the read at a moment e': empty NOT_YET before e + 240 minutes, else the day's row.
- The 8 stamps: as TRUTH_PATH's table, with as_of = known_at = e + 240 minutes for every setting (it reads the whole window: a level not touched is known only at its end), age_at_entry -14,400 s, max_staleness 30 s, stale true only when the path is empty FEED_HOLE.
- Beside, switched off: every setting from TRUTH_PATH's quotes paths (V-QUOTES, named <setting>.quotes_off).
- Empty reasons: NO_FILE, FEED_HOLE, NOT_YET, NO_TOUCH.
- Flags: BAD_INPUT, OFF_ROSTER.
- A changed file: REFUSED, nothing written (through TRUTH_PATH).

- **The built day (FID, rule 14)**: l0b(out, fires) gives the rows the l0b driver writes: each fire's row (keyed by fid in day()) to the fire's coin, as_of e + 240 minutes, the flags with fid=<fid> after them (B20's conversion ab2_common_v1.by_coin with the fid kept). Every row of a fire carries 'fid=<fid>' after its flags; the fid is the row's key, not a code of its value, so the reasons and flags lines of this part are unchanged.

## 3. Where the information comes from, and how it is processed

**Source.** TRUTH_PATH's rows only (its card: the mid of the top of book in force at every moment from e to e + 240 minutes, points net of fee; a path kept as its new highs and new lows with their moments, exact integers). No stream is read here.

**Processing.** Each line is a requirement; its ruling is in brackets. P(u) is the entry's path value at the moment u; every comparison with a level or a band edge is exact (on TRUTH_PATH's integers), never on a written value.
1. The input of an entry is TRUTH_PATH's 240-minute path of the fire (fade: S03; ride: S05); when it is empty, every setting of the entry is empty with its reason (NO_FILE, or FEED_HOLE, stale), and so are its quotes beside from S03.quotes_off and S05.quotes_off. [brief s4: built on TRUTH_PATH]
2. The first touch of a level L is the first moment u in [e, e + 240 min] with P(u) at or above L: the first of the path's new highs that reaches L. touch_L is u - e in seconds, exact; empty NO_TOUCH (not stale) when no moment of the window reaches L. [s2: "the first touch of the size's level"; OPEN-G1]
3. speed_L: FAST when touch_L is at most 3,600 s; SLOW when it is above 3,600 s and at most 14,400 s; NONE when L is not touched. [s2: FAST within 60 min, SLOW within 240, NONE not within 240]
4. heat_L: the lowest P(u) over the moments from e up to the first touch of L, the touch's own moment left out (its value is at least L); over the whole window [e, e + 240 min] when L is not touched; the entry's own value (minus the fee) is a moment of it. [s2: the heat before the offer, read at each offer level separately]
5. heatband_L: NO_HEAT when heat_L is -0.25 or above; SMALL when it is below -0.25 and -0.5 or above; MEDIUM below -0.5 and -1.0 or above; BIG below -1.0 and -1.5 or above; DEEP below -1.5 and -2.0 or above; BURN below -2.0. [s2: NO HEAT never below -0.25, SMALL down to -0.5, MEDIUM down to -1.0, BIG down to -1.5, DEEP down to -2.0, BURN below -2.0]
6. offer_size: the highest level reached within 240 minutes: BIG when the path's highest value is +1.5 or above, FULL when +1.0 or above, FAIR when +0.8 or above, SMALL when +0.5 or above, else NONE. [s2: the highest band reached within 240]
7. line: "offer <size>, <speed>, after a <heat> heat": size the offer_size, speed the speed at the size's level (NONE when the size is NONE), heat heatband_0.5 in the owner's words (NO HEAT, SMALL, MEDIUM, BIG, DEEP, BURN). [s2: the headline reads the heat at the SMALL offer]
8. verdict: GOOD_ENTER when +0.5 is touched within 240 minutes and heatband_0.5 is NO_HEAT or SMALL; GOOD_WAIT when it is touched and heatband_0.5 is MEDIUM or BIG; GOOD_SKIP when it is not touched, or heatband_0.5 is DEEP or BURN. [s3; OPEN-G2, OPEN-G3]
9. Time: as_of = known_at = e + 240 minutes for every setting; at(e', fire) is empty NOT_YET (as_of and known_at e', not stale) when e' is before e + 240 minutes, else the day's row. [brief s6]
10. Values: touch exact seconds; heat rounded once to 6 decimals, a half away from zero (TRUTH_PATH rule 11); the rest are words.
11. Flags: the path's flags pass through to every value of the entry (BAD_INPUT, OFF_ROSTER); an empty value carries none. [A1 O8]
12. Beside every setting, switched off: the same rules 1 to 11 on TRUTH_PATH's quotes paths (V-QUOTES, <setting>.quotes_off). [the JUDGE's ruling of 4 Oct]
13. A changed file stops the run through TRUTH_PATH (REFUSED), and nothing is written. [A1 rule 15]

**Choices no record decides** (OPEN, the recommended option first; the JUDGE applies A until the owner rules):
- OPEN-G1 The touch. A: the exact moment, seconds after e to the microsecond (754.2); the brief's "the second of the first touch" read as its time. B: the whole second (754).
- OPEN-G2 The level the verdict reads. A: the SMALL offer, +0.5: s3's "an offer of at least SMALL came" and s2's headline. B: the level of the offer size reached.
- OPEN-G3 SMALL heat in a good enter. A: it counts (his words today). B: NO HEAT only; what a SMALL heat then is (WAIT or its own pile) is his to say. Listed, not built: B is not defined yet.

14. **The fire id form** (FID): flags carries fid=<fid> of the row's fire: every row of the built day that belongs to a fire carries 'fid=<fid>' after any flag already there, comma joined (l0b_fire_form_v1.join), an empty row too (the row's key, not a word about its value), exactly one per row; the fid exactly as prod_reader_fire_list_v1.py writes it (the engine log's fid: <COIN>_<whole second>, with _w30 or _w40 for CUSUM_W30 and CUSUM_W40); a reader keys a fire row by (name, coin, as_of_us, fid). The fire is the one day() keys the row by (its fid). [the JUDGE's fire id form for every package, 5 Oct 2026, board item 1g; the owner's ruling 17 (both rows kept) now for every producer; DRAFT_UI_INTERFACE_V1_50_RIDER8_FIRE_ID.md]

## 4. Edge cases

Each case is a small planted input and its exact answer, in the grammar of code/plant_TR_v1.py (read again by oracle_TRUTH_GRADE_v1.py through oracle_TRUTH_PATH_v1.py). The base is TRUTH_PATH's: D = 2026-08-21, m = 12:00 unless said, the fire f1 a LONG position of ETH at m, the book one row a second at mid 100 received 2 ms late, the fee 0.09; so the fade is mid - 100.09 and the ride 99.91 - mid. A planted book row stands from its moment until the next row 2 ms after the next whole second; a level sets the background rows of a span. An offer row at mid 100.59 is +0.5 on the fade. A line is written in capitals with underscores.

**The input cases (TRUTH_GRADE is built on TRUTH_PATH; N3 is the band and level edges below; N6, too little history, and N7, a market input, do not apply: a truth number reads the fire's own future and no market):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N1a | the input empty: no file | ETH's book_ticker of D missing | S01, S17, S19, S38 empty NO_FILE, not stale; quotes beside: S19 GOOD_SKIP |
| N1b | the input empty: a feed hole | no background row in (+5,000, +5,100) | S01, S19, S38 empty FEED_HOLE, stale |
| N2 | the input flat | the book flat | S01 empty NO_TOUCH; S05 NONE; S09 -0.09; S13 NO_HEAT; S17 NONE; S18 OFFER_NONE_NONE_AFTER_A_NO_HEAT_HEAT; S19 GOOD_SKIP; S20 empty NO_TOUCH; S38 GOOD_SKIP; known_at 14,400 s |
| N4 | a window crossing 00:00 | m 22:00; the offer row at +10,800 (01:00 of D+1) | S01 10800; S05 SLOW |
| N5a | the read 1 microsecond before the end | at() at e + 14,399.999999 s | S01 and S19 empty NOT_YET |
| N5b | the read at the end | at() at e + 14,400 s | S19 GOOD_SKIP; S01 empty NO_TOUCH |
| N8 | a row received after its stamp | the offer row stamped at +599, received at +601 | S01 601: it stands from its arrival |

**TRUTH_GRADE's own cases** (the offer row at +600 unless said; a dip is a level from +100 to +200 before it):

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | an offer of exactly +0.5 | the row at mid 100.59 | S01 600; S02 empty NO_TOUCH; S05 FAST; S06 NONE; S09 and S10 -0.09; S13 NO_HEAT; S17 SMALL; S18 OFFER_SMALL_FAST_AFTER_A_NO_HEAT_HEAT; S19 GOOD_ENTER |
| E2 | just under +0.5 | mid 100.589999 (+0.499999) | S01 empty NO_TOUCH; S17 NONE; S19 GOOD_SKIP |
| E3 | exactly +0.8 | mid 100.89 | S01 600; S02 600; S03 empty NO_TOUCH; S17 FAIR; S18 OFFER_FAIR_FAST_AFTER_A_NO_HEAT_HEAT |
| E4 | just under +0.8 | mid 100.889999 | S02 empty NO_TOUCH; S17 SMALL |
| E5 | exactly +1.0 | mid 101.09 | S03 600; S07 FAST; S17 FULL |
| E6 | just under +1.0 | mid 101.089999 | S03 empty NO_TOUCH; S17 FAIR |
| E7 | exactly +1.5 | mid 101.59 | S04 600; S17 BIG; S18 OFFER_BIG_FAST_AFTER_A_NO_HEAT_HEAT |
| E8 | just under +1.5 | mid 101.589999 | S04 empty NO_TOUCH; S17 FULL |
| E9 | a heat of exactly -0.25 | a dip at mid 99.84, the offer after | S09 -0.25; S13 NO_HEAT; S19 GOOD_ENTER |
| E10 | just below -0.25 | the dip at mid 99.839999 | S09 -0.250001; S13 SMALL; S18 OFFER_SMALL_FAST_AFTER_A_SMALL_HEAT; S19 GOOD_ENTER |
| E11 | exactly -0.5 | the dip at mid 99.59 | S13 SMALL; S19 GOOD_ENTER |
| E12 | just below -0.5 | mid 99.589999 | S13 MEDIUM; S18 OFFER_SMALL_FAST_AFTER_A_MEDIUM_HEAT; S19 GOOD_WAIT |
| E13 | exactly -1.0 | mid 99.09 | S13 MEDIUM; S19 GOOD_WAIT |
| E14 | just below -1.0 | mid 99.089999 | S13 BIG; S19 GOOD_WAIT |
| E15 | exactly -1.5 | mid 98.59 | S13 BIG; S19 GOOD_WAIT |
| E16 | just below -1.5 | mid 98.589999 | S13 DEEP; S19 GOOD_SKIP |
| E17 | exactly -2.0 | mid 98.09 | S13 DEEP; S19 GOOD_SKIP |
| E18 | just below -2.0 | mid 98.089999 | S13 BURN; S18 OFFER_SMALL_FAST_AFTER_A_BURN_HEAT; S19 GOOD_SKIP |
| E19 | a touch at exactly 60 minutes | the offer row at +3,600 | S01 3600; S05 FAST |
| E20 | 1 microsecond later | at +3,600.000001 | S01 3600.000001; S05 SLOW; S18 OFFER_SMALL_SLOW_AFTER_A_NO_HEAT_HEAT |
| E21 | a touch at exactly 240 minutes | at +14,400 | S01 14400; S05 SLOW; S17 SMALL |
| E22 | 1 microsecond after the window | at +14,400.000001 | S01 empty NO_TOUCH; S05 NONE; S17 NONE; S19 GOOD_SKIP |
| E23 | the heat read at each level | a dip to -0.35 (+100 to +200), +0.5 at +600, a dip to -0.75 (+1,000 to +1,100), +1.0 at +2,000 | S09 -0.35; S13 SMALL; S10 and S11 -0.75; S15 MEDIUM; S12 -0.75; S01 600; S03 2000; S17 FULL; S18 OFFER_FULL_FAST_AFTER_A_SMALL_HEAT; S19 GOOD_ENTER |
| E24 | a heat after the offer is not before it | +0.5 at +600, then mid 97 from +1,000 to +1,100 | S09 -0.09; S13 NO_HEAT; S19 GOOD_ENTER; S10 -3.09; S14 BURN |
| E25 | no offer: the heat of the whole window | mid 99.39 from +1,000 to +1,100 | S09 -0.7; S13 MEDIUM; S17 NONE; S18 OFFER_NONE_NONE_AFTER_A_MEDIUM_HEAT; S19 GOOD_SKIP |
| E26 | the ride is the mirror | mid 99.41 from +1,000 to +1,100 | S20 1000.002; S24 FAST; S28 -0.09; S32 NO_HEAT; S36 SMALL; S38 GOOD_ENTER; S13 MEDIUM; S19 GOOD_SKIP |
| E27 | a SHORT fire | the card SHORT; the row at mid 100.59 at +600 | S20 600; S38 GOOD_ENTER; S09 -0.68; S13 MEDIUM; S19 GOOD_SKIP |
| E28 | two rows at one moment | mid 100.59 and then mid 100, both at +600 | S01 empty NO_TOUCH; S17 NONE |
| E29 | the quotes beside | a quotes row at mid 100.59 at +600, the book flat | S01 empty NO_TOUCH, beside 600; S19 GOOD_SKIP, beside GOOD_ENTER |
| E30 | the heat's rounding | the entry at mid 102 (a level from -20 to 0) | S09 -2.050784; S13 BURN; S19 GOOD_SKIP |
| E31 | a bad row's flag passes through | a row with no ask at +600 | S09 -0.09 and S19 GOOD_SKIP, flagged BAD_INPUT:ETH; S01 empty NO_TOUCH, no flag |
| E32 | the off-roster flag passes through | roster BTC | S19 GOOD_SKIP, flagged OFF_ROSTER:ETH |
| E33 | the ride at every level | rows at mid 99.41 (+600), 99.11 (+700), 98.91 (+800), 98.41 (+900) | S20 600, S21 700, S22 800, S23 900; S24 to S27 FAST; S28 to S31 -0.09; S32 to S35 NO_HEAT; S36 BIG; S37 OFFER_BIG_FAST_AFTER_A_NO_HEAT_HEAT; S38 GOOD_ENTER |
| E34 | the fade at every level | rows at mid 100.59 (+600), 100.89 (+700), 101.09 (+800), 101.59 (+900) | S01 600, S02 700, S03 800, S04 900; S05 to S08 FAST; S09 to S12 -0.09; S13 to S16 NO_HEAT; S17 BIG; S18 OFFER_BIG_FAST_AFTER_A_NO_HEAT_HEAT; S19 GOOD_ENTER |


The fire id form (FID):

| case | edge | planted | expected |
|---|---|---|---|
| E35 | two fires of one coin at one second and microsecond (CUSUM_W30 and CUSUM_W40) | list:engine; fire:f1:ETH:0.94:down:EXH:w30:E; fire:f2:ETH:0.94:down:EXH:w40:E; book:b1:ETH:600:100.54:100.64 | S01 rows=2: 599.06 twice (the offer touched at m + 600 s, 599.06 s after the fires); S19 GOOD_ENTER twice; fid=ETH_1787313600_w30 and fid=ETH_1787313600_w40, every other column equal |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted (code/plant_TR_v1.py), TRUTH_PATH run on it, its rows handed to TRUTH_GRADE (day(), or at() for read+) | every setting the case is about gives its exact answer, flags, stated stamps and stated variants |
| T2 Two readings | each case through the independent reading (code/oracle_TRUTH_GRADE_v1.py, on oracle_TRUTH_PATH_v1's reading of the plant), before building: edges_check_v14.py --card | it equals the hand answer |
| T3 Real day | 20260917: every fire of the positions list and of the engine list, fade and ride, every setting and the quotes beside, against the reading run on the readers' rows (oracle_TRUTH_PATH_v1.reading_rows, then oracle_TRUTH_GRADE_v1's own scans: written apart from both producers) | every value equal, every difference explained |
| T4 Stamps and empties | every value of T3 through stamp_rows | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | the day built twice | the same hash |
| T6 Levels | from T3 | the scale written into part 1 |

### FID, 5 Oct 2026: the tests of edition 2

| test | how | result |
|---|---|---|
| T2 | edges_check_v14 --producer TRUTH_GRADE --tag TRUTH_GRADE --card ../registers/CARD_TRUTH_GRADE_V2.md --selftest, job 6666 | in hb/FID.txt and the package return |
| T1 | work_FID/pair_fid_v4.py (4c3166c2f8672e38), job 6636: case E35 through prod_TRUTH_GRADE_v2 (P1 one fid per row, the planted fire's; P2 the two fires' rows equal but the fid; P3 the flags = join(the producer's flags, fid); P4 keys unique); the cases before E35: edition 1's T1 stands, day() and at() are its own function objects (identity printed True) | E35 PASS |
| breaks | job 6636: FB1 380 failures; FB2 304 failures; FB3 0 failures | FB1 CAUGHT, FB2 CAUGHT, FB3 NOT CAUGHT (FB3, the fid in place of the flags, is seen only where the case's rows carry a flag) |
| T3 20260917 | job 6611 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 16188 rows equal but the flag, the flags = join(old, fid); F2 every fid an engine CUSUM EXHAUSTION trigger of its coin, at or before its row; F3 keys unique; F4 1 pairs at one coin and microsecond | PASS |
| T3 20260720 | job 6612 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 8740 rows equal but the flag, the flags = join(old, fid); F2 every fid an engine CUSUM EXHAUSTION trigger of its coin, at or before its row; F3 keys unique; F4 3 pairs at one coin and microsecond | PASS |
| T4 20260917 | job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files | 16188 rows stamped, 0 refused, 0 without a fid: PASS |
| T4 20260720 | job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files | 8740 rows stamped, 0 refused, 0 without a fid: PASS |
| T5 20260917 | day() hash in job 6611, against the recorded T5 | 517f12decce37e6e EQUAL (recorded 517f12decce37e6e); the written text 92b680df991e0185 (the rebuild must give the same text) |
| T5 20260720 | day() hash in job 6612, against the recorded T5 | b9cbc33db55fee87 NO_T5 (recorded None); the written text f640beac965e36c1 (the rebuild must give the same text) |
| scale (T6) | unchanged: part 1 of edition 1 | the values are edition 1's |

### Edition 3 (import only): THE IMPORT FAST PATH (FOR ALL 21:41:50Z, 21:53:22Z; HCK2, 6 Oct 2026)

The harness work_HCK2/imports/prove_import_only_v1.py 744c327e632023cc ran the edition in force (prod_TRUTH_GRADE_v2.py) and the new file on the engine fires of 20 and 21 Jul (TRUTH_PATH in force, prod_TRUTH_PATH_v4.py 9544f3f6109adf50, computed once a day and given to both), in one process, with DB2_PE = E1R's L0B_EDITIONS_E1_DRAFT_V7.tsv 66b7d66af0e83c34 (registers/PRODUCER_EDITIONS.tsv not seeded at the run): day() rows byte-equal, l0b() rows equal, the stamps equal in every key but producer and source (the in-force TRUTH_PATH file named), the manifest equal but its TRUTH_PATH line (prod_TRUTH_PATH_v1.py@c470cd10d20d1e55 -> prod_TRUTH_PATH_v4.py@9544f3f6109adf50), T5 the new day() twice the same hash. Job 8621 (rc 0; work_HCK2/JOB8621.log, work_HCK2/imports/fastGN_r1/FAST_<D>.txt):

| day | digest (prove_TRUTH_PATH_v2.digest) v2 = v3 | rows | l0b | stamps compared | T5 | verdict |
|---|---|---|---|---|---|---|
| 20260720 | cae48ec294c7c4fb | EQUAL | EQUAL | 83,760 rows (the first 60 names): producer and source only | SAME | IMPORT FAST PATH PASS |
| 20260721 | 816446766b49f887 | EQUAL | EQUAL | 79,260 rows (the first 60 names): producer and source only | SAME | IMPORT FAST PATH PASS |

No rule, setting, edge case, answer or value changed, so T1 to T4 are edition 2's (above) and stand; no test is called T3 that was not run as T3 (FOR ALL 21:53:22Z).

INSTALL PASS TRUTH_GRADE prod_TRUTH_GRADE_v3.py e081d72c3d4d1e6c IMPORT FAST PATH PASS jobs 8621

**Edition 4 (ARC for the JUDGE, 7 Oct 2026; board spA, SPEED S1: the TRUTH_PATH keep)** = edition 3 (CARD_TRUTH_GRADE_V3.md c85edbcb7729e14f) with only the day driver: work_ARC/speed/drive_fid_TRUTH_GN_v5.py f7b51d70b8e919f6 = work_HCK2/drivers/drive_fid_TRUTH_GN_v3.py 7e88b217dd71b53e + --keep <the day build's {PKL}>: TRUTH_PATH's day() rows of the engine fires and of the EXHAUSTION fires taken from TPKEEP_<D>_<prod_TRUTH_PATH_v4 sha16>.pkl.gz (made by the TRUTH_PATH member, drive_l0b_TRUTH_PATH_v6), each only when its fire ids are this run's and prove_TRUTH_PATH_v5.digest of the rows loaded equals the keep's; given --keep and no usable keep the member STOPS (it never falls back to the raw packs inside the build's live share). The member needs TRUTH_PATH. Producer edition 3, every rule, value and setting unchanged. Jobs 8857 (driver v4, the same keep path) and 8874 (v5): the file's rows (the text after its banner) equal to the built part's on 20 Jul r7 b8d7c44099cfb24a and 21 Jul r7 e25390fae3799e9f; cpu 5.3 s and 4.1 s, max RSS 302 and 285 MB (pool 8834: cpu 56.0 s, peak 24,805 MB).

INSTALL PASS TRUTH_GRADE prod_TRUTH_GRADE_v3.py e081d72c3d4d1e6c IMPORT FAST PATH PASS jobs 8621,8857,8874
