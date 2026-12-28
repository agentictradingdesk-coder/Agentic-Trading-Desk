# TRUTH_NET: the card (edition 3)

**Edition 3 (HCK2 for the JUDGE, 6 Oct 2026, board gH: IMPORT ONLY; PAPER F258)** = CARD_TRUTH_NET_V2.md (6a81c6e1e55f89f5) with one change and nothing else: the producer is code/prod_TRUTH_NET_v3.py (69ad3702fdbd8964) = edition 2 (prod_TRUTH_NET_v2.py eacf3b9da1c64763, which imported edition 1 prod_TRUTH_NET_v1.py c8ea830df625f4a1 whole) in one file: edition 1's lines byte for byte and edition 2's l0b() and stamp_rows(), with TRUTH_PATH loaded through code/edition_loader_v1.py (EL.load('TRUTH_PATH'): the newest row of registers/PRODUCER_EDITIONS.tsv, its sha16 checked), never prod_TRUTH_PATH_v1.py by name (FOR ALL 21:41:50Z, THE IMPORT FIX SPLIT; the guard list work_DB2/v36/t1/guard_pairs_1.txt row 66). The two names the in-force TRUTH_PATH edition does not carry itself (US, day_of) are read from its edition-1 core TP.E1, inside TRUTH_PATH's own chain. Every rule, setting, edge case and value of edition 2 holds unchanged; the producer stamp and the manifest name the in-force TRUTH_PATH file. Its day driver: work_HCK2/drivers/drive_fid_TRUTH_GN_v3.py (7e88b217dd71b53e; = work_FID/drive_fid_TRUTH_GN_v2.py b812b5b65aa9950c through the loader); its prover code/prove_TRUTH_NET_v3.py (f14732d46ad73cd3) and the TRUTH_PATH prover code/prove_TRUTH_PATH_v5.py (ba1d9393e0d39520), both import only. Edition 2's card follows unchanged; the proof of edition 3 is at the end of part 5.

**Edition 2 (FID, the JUDGE lane, 5 Oct 2026, package FID, board item 1g)** = CARD_TRUTH_NET_V1.md (51f59317aefacb00) plus THE FIRE ID FORM, nothing else changed: rule 11 (part 3), the built day's rows (part 2), case E22 (part 4), the tests of this edition (part 5, at the end). Producer: code/prod_TRUTH_NET_v2.py (eacf3b9da1c64763) = code/prod_TRUTH_NET_v1.py (c8ea830df625f4a1) imported whole and checked by its sha16 at import (every value, row, call and stamp of that edition unchanged), plus l0b(out, fires); the form's one helper code/l0b_fire_form_v1.py (ddabd763d8519738). Settings registers/SETTINGS_TRUTH_NET_V1.tsv and the reading code/oracle_TRUTH_NET_v1.py unchanged (the new case is a structure case: its exact flags are checked by T1).


Producer TRUTH_NET: 80 metrics in 80 settings, built on TRUTH_PATH (its rows taken as arguments, STEP2_BUILD_SKILL_V2): per fire and entry, the net result of each plan of the owner's money ladder (THOUGHT_PROCESS_V2 s4): take +X, stop -Y, out at the window W; X in 0.5, 0.6, 0.8, 1.0; Y in 0.5, 0.75, 1.0, 1.5, 2.0; W in 60 and 240 minutes; the first touch decides, the rest close at W, after fee. Input: TRUTH_PATH's 60-minute and 240-minute paths (CARD_TRUTH_PATH_V1.md S02 to S05) and their quotes beside. Brief: BRIEF_TRUTH_V1.md. The ladder is the owner's, never changed. Status: defined; build and test next. No measured number is written here: the scale is T6's.

## 1. Purpose and meaning

**What it is.** For one fire, one entry and one plan (X, Y, W): what the plan made, in points net of fee. The take pays +X when the path reaches +X before it reaches -Y within W; the stop costs -Y when -Y comes first; when neither comes within W the position is closed at W, at the path's value then (s4: "hit rate = the offer first; loss rate = the heat first; the rest close where they are at W"; "net per fire = hits x X minus losses x Y plus the rest's close, after fee").

**What it is used for.** The money grade of a pile (s4): its net per fire under each plan, the asymmetry (one loss eats Y/X wins), a plan allowed only when hits over losses beats Y/X with room on the learning and the unseen days; a pile graded by its best plan that passes both periods; a pile positive on learning and negative on unseen is UNKNOWN. The pile sums are the truth register's (s8 step 2); this producer gives each fire's number. Hindsight, never an input at the fire (brief s6).

**How to read it.**
- +X: the take came first (a hit); -Y: the stop came first (a loss); anything else is the close at W (the rest), for example -0.09 when the price did not move: the fee.
- The path is net of fee, so a take of +0.5 is 0.59 percent of price for the fade; the stop of -0.5 is 0.41 percent against it.
- The 60-minute and the 240-minute nets of one fire and plan agree when the take or the stop comes within 60 minutes; they differ when it comes later or never.
- Empty = TRUTH_PATH's path of that window is empty (NO_FILE, FEED_HOLE: its reason passes through); a 60-minute net can stand while the 240-minute one is empty (a hole after the first hour). Known at e + W.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)







**The five decisions.** None at the fire (hindsight). After the fact: exit is scored here (which take, stop and window paid for the pile); side and fade or ride by the fade's nets against the ride's; entry and why: none.

**The settings.** Blanks: the entry (fade, ride), the take X, the stop Y, the window W; S<n> with n - 1 = 40 x entry (fade 0, ride 1) + 10 x X (0.5, 0.6, 0.8, 1.0: 0 to 3) + 2 x Y (0.5, 0.75, 1.0, 1.5, 2.0: 0 to 4) + W (60: 0, 240: 1). One metric each, net_<entry>_<X>_<Y>_<W>.

| Setting | Entry | Take X | Stop Y | W min | Metric |
|---|---|---|---|---|---|
| S01 | fade | +0.5 | -0.5 | 60 | net_fade_0.5_0.5_60 |
| S02 | fade | +0.5 | -0.5 | 240 | net_fade_0.5_0.5_240 |
| S03 | fade | +0.5 | -0.75 | 60 | net_fade_0.5_0.75_60 |
| S04 | fade | +0.5 | -0.75 | 240 | net_fade_0.5_0.75_240 |
| S05 | fade | +0.5 | -1 | 60 | net_fade_0.5_1_60 |
| S06 | fade | +0.5 | -1 | 240 | net_fade_0.5_1_240 |
| S07 | fade | +0.5 | -1.5 | 60 | net_fade_0.5_1.5_60 |
| S08 | fade | +0.5 | -1.5 | 240 | net_fade_0.5_1.5_240 |
| S09 | fade | +0.5 | -2 | 60 | net_fade_0.5_2_60 |
| S10 | fade | +0.5 | -2 | 240 | net_fade_0.5_2_240 |
| S11 | fade | +0.6 | -0.5 | 60 | net_fade_0.6_0.5_60 |
| S12 | fade | +0.6 | -0.5 | 240 | net_fade_0.6_0.5_240 |
| S13 | fade | +0.6 | -0.75 | 60 | net_fade_0.6_0.75_60 |
| S14 | fade | +0.6 | -0.75 | 240 | net_fade_0.6_0.75_240 |
| S15 | fade | +0.6 | -1 | 60 | net_fade_0.6_1_60 |
| S16 | fade | +0.6 | -1 | 240 | net_fade_0.6_1_240 |
| S17 | fade | +0.6 | -1.5 | 60 | net_fade_0.6_1.5_60 |
| S18 | fade | +0.6 | -1.5 | 240 | net_fade_0.6_1.5_240 |
| S19 | fade | +0.6 | -2 | 60 | net_fade_0.6_2_60 |
| S20 | fade | +0.6 | -2 | 240 | net_fade_0.6_2_240 |
| S21 | fade | +0.8 | -0.5 | 60 | net_fade_0.8_0.5_60 |
| S22 | fade | +0.8 | -0.5 | 240 | net_fade_0.8_0.5_240 |
| S23 | fade | +0.8 | -0.75 | 60 | net_fade_0.8_0.75_60 |
| S24 | fade | +0.8 | -0.75 | 240 | net_fade_0.8_0.75_240 |
| S25 | fade | +0.8 | -1 | 60 | net_fade_0.8_1_60 |
| S26 | fade | +0.8 | -1 | 240 | net_fade_0.8_1_240 |
| S27 | fade | +0.8 | -1.5 | 60 | net_fade_0.8_1.5_60 |
| S28 | fade | +0.8 | -1.5 | 240 | net_fade_0.8_1.5_240 |
| S29 | fade | +0.8 | -2 | 60 | net_fade_0.8_2_60 |
| S30 | fade | +0.8 | -2 | 240 | net_fade_0.8_2_240 |
| S31 | fade | +1 | -0.5 | 60 | net_fade_1_0.5_60 |
| S32 | fade | +1 | -0.5 | 240 | net_fade_1_0.5_240 |
| S33 | fade | +1 | -0.75 | 60 | net_fade_1_0.75_60 |
| S34 | fade | +1 | -0.75 | 240 | net_fade_1_0.75_240 |
| S35 | fade | +1 | -1 | 60 | net_fade_1_1_60 |
| S36 | fade | +1 | -1 | 240 | net_fade_1_1_240 |
| S37 | fade | +1 | -1.5 | 60 | net_fade_1_1.5_60 |
| S38 | fade | +1 | -1.5 | 240 | net_fade_1_1.5_240 |
| S39 | fade | +1 | -2 | 60 | net_fade_1_2_60 |
| S40 | fade | +1 | -2 | 240 | net_fade_1_2_240 |
| S41 | ride | +0.5 | -0.5 | 60 | net_ride_0.5_0.5_60 |
| S42 | ride | +0.5 | -0.5 | 240 | net_ride_0.5_0.5_240 |
| S43 | ride | +0.5 | -0.75 | 60 | net_ride_0.5_0.75_60 |
| S44 | ride | +0.5 | -0.75 | 240 | net_ride_0.5_0.75_240 |
| S45 | ride | +0.5 | -1 | 60 | net_ride_0.5_1_60 |
| S46 | ride | +0.5 | -1 | 240 | net_ride_0.5_1_240 |
| S47 | ride | +0.5 | -1.5 | 60 | net_ride_0.5_1.5_60 |
| S48 | ride | +0.5 | -1.5 | 240 | net_ride_0.5_1.5_240 |
| S49 | ride | +0.5 | -2 | 60 | net_ride_0.5_2_60 |
| S50 | ride | +0.5 | -2 | 240 | net_ride_0.5_2_240 |
| S51 | ride | +0.6 | -0.5 | 60 | net_ride_0.6_0.5_60 |
| S52 | ride | +0.6 | -0.5 | 240 | net_ride_0.6_0.5_240 |
| S53 | ride | +0.6 | -0.75 | 60 | net_ride_0.6_0.75_60 |
| S54 | ride | +0.6 | -0.75 | 240 | net_ride_0.6_0.75_240 |
| S55 | ride | +0.6 | -1 | 60 | net_ride_0.6_1_60 |
| S56 | ride | +0.6 | -1 | 240 | net_ride_0.6_1_240 |
| S57 | ride | +0.6 | -1.5 | 60 | net_ride_0.6_1.5_60 |
| S58 | ride | +0.6 | -1.5 | 240 | net_ride_0.6_1.5_240 |
| S59 | ride | +0.6 | -2 | 60 | net_ride_0.6_2_60 |
| S60 | ride | +0.6 | -2 | 240 | net_ride_0.6_2_240 |
| S61 | ride | +0.8 | -0.5 | 60 | net_ride_0.8_0.5_60 |
| S62 | ride | +0.8 | -0.5 | 240 | net_ride_0.8_0.5_240 |
| S63 | ride | +0.8 | -0.75 | 60 | net_ride_0.8_0.75_60 |
| S64 | ride | +0.8 | -0.75 | 240 | net_ride_0.8_0.75_240 |
| S65 | ride | +0.8 | -1 | 60 | net_ride_0.8_1_60 |
| S66 | ride | +0.8 | -1 | 240 | net_ride_0.8_1_240 |
| S67 | ride | +0.8 | -1.5 | 60 | net_ride_0.8_1.5_60 |
| S68 | ride | +0.8 | -1.5 | 240 | net_ride_0.8_1.5_240 |
| S69 | ride | +0.8 | -2 | 60 | net_ride_0.8_2_60 |
| S70 | ride | +0.8 | -2 | 240 | net_ride_0.8_2_240 |
| S71 | ride | +1 | -0.5 | 60 | net_ride_1_0.5_60 |
| S72 | ride | +1 | -0.5 | 240 | net_ride_1_0.5_240 |
| S73 | ride | +1 | -0.75 | 60 | net_ride_1_0.75_60 |
| S74 | ride | +1 | -0.75 | 240 | net_ride_1_0.75_240 |
| S75 | ride | +1 | -1 | 60 | net_ride_1_1_60 |
| S76 | ride | +1 | -1 | 240 | net_ride_1_1_240 |
| S77 | ride | +1 | -1.5 | 60 | net_ride_1_1.5_60 |
| S78 | ride | +1 | -1.5 | 240 | net_ride_1_1.5_240 |
| S79 | ride | +1 | -2 | 60 | net_ride_1_2_60 |
| S80 | ride | +1 | -2 | 240 | net_ride_1_2_240 |

Every metric of the brief's 80 nets is in exactly one setting.

**The scale and the limits.** Filled by the test run (T6).
## 2. Inputs and outputs

**Inputs**, for the fires of a day D:

| Input | Producer and settings | Days |
|---|---|---|
| the fires | the caller's argument, as TRUTH_PATH's (fire_rows) | D |
| the paths | TRUTH_PATH S02 (fade, 60 min), S03 (fade, 240), S04 (ride, 60), S05 (ride, 240), and their .quotes_off: its day rows, taken as an argument (inputs = {'TRUTH_PATH': {D: (rows, manifest)}}); TRUTH_PATH is run only when none are given | D (TRUTH_PATH reads D-1 and D+1 itself) |

**Outputs**, per setting, for every fire of the rows given, keyed by its fid: a number in points net of fee (+X or -Y exactly as the owner writes them, or the close at W to 6 decimals), or empty with its reason.
- at(e', fire): the read at a moment e': empty NOT_YET before e + W, else the day's row.
- The 8 stamps: as TRUTH_PATH's table, with as_of = known_at = e + W (W of the setting), age_at_entry -3,600 s or -14,400 s, max_staleness 30 s, stale true only when the path is empty FEED_HOLE.
- Beside, switched off: every setting from TRUTH_PATH's quotes paths (V-QUOTES, named <setting>.quotes_off).
- Empty reasons: NO_FILE, FEED_HOLE, NOT_YET.
- Flags: BAD_INPUT, OFF_ROSTER.
- A changed file: REFUSED, nothing written (through TRUTH_PATH).

- **The built day (FID, rule 11)**: l0b(out, fires) gives the rows the l0b driver writes: each fire's row (keyed by fid in day()) to the fire's coin, as_of e + W, the flags with fid=<fid> after them (B20's conversion with the fid kept). Every row of a fire carries 'fid=<fid>' after its flags; the fid is the row's key, not a code of its value, so the reasons and flags lines of this part are unchanged.

## 3. Where the information comes from, and how it is processed

**Source.** TRUTH_PATH's rows only (its card: the mid of the top of book in force at every moment from e to e + W, points net of fee; a path kept as its value at each whole minute and its new highs and new lows with their moments, exact integers). No stream is read here.

**Processing.** Each line is a requirement; its ruling is in brackets. P(u) is the entry's path value at a moment u; every comparison is exact (on TRUTH_PATH's integers).
1. The input of a setting is TRUTH_PATH's path of its entry and window (fade: S02 for 60 minutes, S03 for 240; ride: S04, S05); when it is empty, the setting is empty with its reason (NO_FILE, or FEED_HOLE, stale). [brief s4: built on TRUTH_PATH]
2. The take: the first moment u in [e, e + W] with P(u) at or above +X: the first of the path's new highs that reaches +X. [s4: take +X]
3. The stop: the first moment u in [e, e + W] with P(u) at or below -Y: the first of the path's new lows that reaches -Y. [s4: stop at -Y]
4. The first touch decides: the take before the stop gives +X; the stop before the take gives -Y; neither within W gives the close, P(e + W). A take and a stop are never at one moment: one row stands for a moment (TRUTH_PATH rule 5) and no value is both at or above +X and at or below -Y. Inside one second they are told apart by their moments. [s4: the first touch decides, the rest close at W; OPEN-P1 A]
5. The take pays +X and the stop costs -Y exactly, as the owner's formula counts them (hits x X minus losses x Y), even when the first row past the level jumped beyond it. [s4; OPEN-N1 A]
6. Values: +X and -Y written as the owner's numbers; the close rounded once to 6 decimals, a half away from zero (TRUTH_PATH rule 11). All are net of the fee, which TRUTH_PATH's path already holds. [s4: after fee]
7. Time: as_of = known_at = e + W; at(e', fire) is empty NOT_YET (as_of and known_at e', not stale) when e' is before e + W, else the day's row. [brief s6: the end of what it reads]
8. Flags: the path's flags pass through (BAD_INPUT, OFF_ROSTER); an empty value carries none. [A1 O8]
9. Beside every setting, switched off: the same rules 1 to 8 on TRUTH_PATH's quotes paths (V-QUOTES, <setting>.quotes_off). [the JUDGE's ruling of 4 Oct]
10. A changed file stops the run through TRUTH_PATH (REFUSED), and nothing is written. [A1 rule 15]

**Choices no record decides** (OPEN, the recommended option first; the JUDGE applies A until the owner rules):
- OPEN-N1 A take or a stop jumped through. A: +X and -Y exactly (s4's formula counts hits x X and losses x Y). B: the value of the first row at or past the level (the price a market order would get); listed, not built.
- OPEN-N2 The close of a hole. A: a window with a silence over 30 s is empty (TRUTH_PATH rule 9), even when the take or the stop came before the hole. B: the result as soon as the take or the stop is known; listed, not built.

11. **The fire id form** (FID): flags carries fid=<fid> of the row's fire: every row of the built day that belongs to a fire carries 'fid=<fid>' after any flag already there, comma joined (l0b_fire_form_v1.join), an empty row too (the row's key, not a word about its value), exactly one per row; the fid exactly as prod_reader_fire_list_v1.py writes it (the engine log's fid: <COIN>_<whole second>, with _w30 or _w40 for CUSUM_W30 and CUSUM_W40); a reader keys a fire row by (name, coin, as_of_us, fid). The fire is the one day() keys the row by (its fid). [the JUDGE's fire id form for every package, 5 Oct 2026, board item 1g; the owner's ruling 17 (both rows kept) now for every producer; DRAFT_UI_INTERFACE_V1_50_RIDER8_FIRE_ID.md]

## 4. Edge cases

Each case is a small planted input and its exact answer, in the grammar of code/plant_TR_v1.py (read again by oracle_TRUTH_NET_v1.py through oracle_TRUTH_PATH_v2.py). The base is TRUTH_PATH's: D = 2026-08-21, m = 12:00 unless said, the fire f1 a LONG position of ETH at m, the book one row a second at mid 100, received 2 ms late, the fee 0.09; the fade is mid - 100.09 and the ride 99.91 - mid. A planted book row stands from its moment until the next background row; mid 100.59 is +0.5 on the fade, mid 99.59 is -0.5. S<n> as part 1: S01 is the fade's +0.5 / -0.5 / 60, S02 the same at 240, S41 the ride's +0.5 / -0.5 / 60.

**The input cases (TRUTH_NET is built on TRUTH_PATH; N6, too little history, and N7, a market input, do not apply):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N1a | the input empty: no file | ETH's book_ticker of D missing | S01, S02, S41, S80 empty NO_FILE, not stale; quotes beside: S02 -0.09 |
| N1b | a hole after the first hour | no background row in (+5,000, +5,100) | S01 -0.09, S41 -0.09; S02 and S42 empty FEED_HOLE, stale |
| N1c | the window passes the end of the data | m 22:00; D+1's book file missing | S01 -0.09; S02 empty NO_FILE |
| N2 | the input flat | the book flat | S01, S02, S40, S41, S80 -0.09 (the fee); known_at S01 3,600 s, S02 14,400 s |
| N4 | a window crossing 00:00 | m 22:00; mid 100.59 at +10,800 (01:00 of D+1) | S02 0.5; S01 -0.09 |
| N5a | the read 1 microsecond before the hour | at() at e + 3,599.999999 s | S01 and S02 empty NOT_YET |
| N5b | the read at the hour | at() at e + 3,600 s | S01 -0.09; S02 empty NOT_YET |
| N8 | a row received after its stamp | mid 100.59 stamped at +599, received at +601; mid 99.59 at +600 | S01 -0.5 and S02 -0.5 (the stop stands first); S03 0.5 |

**TRUTH_NET's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | the take first | mid 100.59 at +600, mid 99.59 at +1,200 | S01 0.5, S02 0.5; S11 and S12 -0.5 (+0.6 never comes) |
| E2 | the stop first | mid 99.59 at +600, mid 100.59 at +1,200 | S01 -0.5, S02 -0.5; S03 and S04 0.5 (-0.75 never comes) |
| E3 | a take of exactly +X | mid 100.59 at +600 | S01 0.5 |
| E4 | just under +X | mid 100.589999 at +600 | S01 -0.09 (the close) |
| E5 | a stop of exactly -Y | mid 99.59 at +600 | S01 -0.5 |
| E6 | just above -Y | mid 99.590001 at +600 | S01 -0.09 |
| E7 | a take at exactly 60 minutes | mid 100.59 at +3,600 | S01 0.5, S02 0.5 |
| E8 | 1 microsecond after 60 minutes | at +3,600.000001 | S01 -0.09; S02 0.5 |
| E9 | a stop at exactly 240 minutes | mid 99.59 at +14,400 | S02 -0.5; S01 -0.09 |
| E10 | a stop and a take in one second, the stop first | mid 99.59 at +600.2, mid 100.59 at +600.7 | S01 -0.5 |
| E11 | the take first in one second | mid 100.59 at +600.2, mid 99.59 at +600.7 | S01 0.5 |
| E12 | two rows at one moment | mid 100.59 and then mid 100, both at +600 | S01 -0.09: the take never stands |
| E13 | a gap through the stop | mid 98 at +600 (-2.09) | S01 -0.5; S07 -1.5; S09 -2: each stop pays -Y exactly |
| E14 | the close, rounded | the entry at mid 102, mid 101.5 after | S01 -0.5; S03 -0.580196; S41 0.400196 |
| E15 | 60 against 240 minutes | mid 100.59 at +5,000 | S01 -0.09; S02 0.5 |
| E16 | the ride is the mirror | mid 99.41 at +600 (fade -0.68, ride +0.5) | S41 0.5; S01 -0.5; S03 -0.09 |
| E17 | a SHORT fire | the card SHORT; mid 100.59 at +600 | S41 0.5; S01 -0.5 |
| E18 | the quotes beside | a quotes row at mid 100.59 at +600, the book flat | S01 -0.09; beside 0.5 |
| E19 | a bad row's flag passes through | a row with no ask at +600 | S01 and S02 -0.09, flagged BAD_INPUT:ETH |
| E20 | the off-roster flag passes through | roster BTC | S02 -0.09, flagged OFF_ROSTER:ETH |
| E21 | every plan of the ladder | mid 101.09 at +600 (fade +1.0, ride -1.18), mid 98.09 at +7,200 (fade -2.0, ride +1.82) | the fade's 40 plans +X (S01 to S10 0.5, S11 to S20 0.6, S21 to S30 0.8, S31 to S40 1); the ride: stop -Y for Y up to 1.0; for Y 1.5 and 2.0, -0.09 at 60 minutes and +X at 240 |


The fire id form (FID):

| case | edge | planted | expected |
|---|---|---|---|
| E22 | two fires of one coin at one second and microsecond (CUSUM_W30 and CUSUM_W40) | list:engine; fire:f1:ETH:0.94:down:EXH:w30:E; fire:f2:ETH:0.94:down:EXH:w40:E; book:b1:ETH:600:100.54:100.64 | S01 rows=2 (0.5 twice), S41 rows=2; fid=ETH_1787313600_w30 and fid=ETH_1787313600_w40, every other column equal |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted (code/plant_TR_v1.py), TRUTH_PATH run on it, its rows handed to TRUTH_NET (day(), or at() for read+) | every setting the case is about gives its exact answer, flags, stated stamps and stated variants |
| T2 Two readings | each case through the independent reading (code/oracle_TRUTH_NET_v1.py on oracle_TRUTH_PATH_v2's reading), before building: edges_check_v14.py --card | it equals the hand answer |
| T3 Real day | 20260917: every fire of the positions list and of the engine list, fade and ride, all 80 plans and the quotes beside, against the reading run on the readers' rows (oracle_TRUTH_PATH_v2.reading_rows, then oracle_TRUTH_NET_v1's own scans) | every value equal, every difference explained |
| T4 Stamps and empties | every value of T3 through stamp_rows | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | the day built twice | the same hash |
| T6 Levels | from T3 | the scale written into part 1 |

### FID, 5 Oct 2026: the tests of edition 2

| test | how | result |
|---|---|---|
| T2 | edges_check_v14 --producer TRUTH_NET --tag TRUTH_NET --card ../registers/CARD_TRUTH_NET_V2.md --selftest, job 6666 | in hb/FID.txt and the package return |
| T1 | work_FID/pair_fid_v4.py (4c3166c2f8672e38), job 6636: case E22 through prod_TRUTH_NET_v2 (P1 one fid per row, the planted fire's; P2 the two fires' rows equal but the fid; P3 the flags = join(the producer's flags, fid); P4 keys unique); the cases before E22: edition 1's T1 stands, day() and at() are its own function objects (identity printed True) | E22 PASS |
| breaks | job 6636: FB1 800 failures; FB2 640 failures; FB3 0 failures | FB1 CAUGHT, FB2 CAUGHT, FB3 NOT CAUGHT (FB3, the fid in place of the flags, is seen only where the case's rows carry a flag) |
| T3 20260917 | job 6613 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 34080 rows equal but the flag, the flags = join(old, fid); F2 every fid an engine CUSUM EXHAUSTION trigger of its coin, at or before its row; F3 keys unique; F4 1 pairs at one coin and microsecond | PASS |
| T3 20260720 | job 6614 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 18400 rows equal but the flag, the flags = join(old, fid); F2 every fid an engine CUSUM EXHAUSTION trigger of its coin, at or before its row; F3 keys unique; F4 3 pairs at one coin and microsecond | PASS |
| T4 20260917 | job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files | 34080 rows stamped, 0 refused, 0 without a fid: PASS |
| T4 20260720 | job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files | 18400 rows stamped, 0 refused, 0 without a fid: PASS |
| T5 20260917 | day() hash in job 6613, against the recorded T5 | 1f0fc793ff162ae5 EQUAL (recorded 1f0fc793ff162ae5); the written text 0784ff81539a05c2 (the rebuild must give the same text) |
| T5 20260720 | day() hash in job 6614, against the recorded T5 | 86e1c116098f2c5e NO_T5 (recorded None); the written text e456c9c1a1fbeb76 (the rebuild must give the same text) |
| scale (T6) | unchanged: part 1 of edition 1 | the values are edition 1's |

### Edition 3 (import only): THE IMPORT FAST PATH (FOR ALL 21:41:50Z, 21:53:22Z; HCK2, 6 Oct 2026)

The harness work_HCK2/imports/prove_import_only_v1.py 744c327e632023cc ran the edition in force (prod_TRUTH_NET_v2.py) and the new file on the engine fires of 20 and 21 Jul (TRUTH_PATH in force, prod_TRUTH_PATH_v4.py 9544f3f6109adf50, computed once a day and given to both), in one process, with DB2_PE = E1R's L0B_EDITIONS_E1_DRAFT_V7.tsv 66b7d66af0e83c34 (registers/PRODUCER_EDITIONS.tsv not seeded at the run): day() rows byte-equal, l0b() rows equal, the stamps equal in every key but producer and source (the in-force TRUTH_PATH file named), the manifest equal but its TRUTH_PATH line (prod_TRUTH_PATH_v1.py@c470cd10d20d1e55 -> prod_TRUTH_PATH_v4.py@9544f3f6109adf50), T5 the new day() twice the same hash. Job 8621 (rc 0; work_HCK2/JOB8621.log, work_HCK2/imports/fastGN_r1/FAST_<D>.txt):

| day | digest (prove_TRUTH_PATH_v2.digest) v2 = v3 | rows | l0b | stamps compared | T5 | verdict |
|---|---|---|---|---|---|---|
| 20260720 | 42843845f2ec2280 | EQUAL | EQUAL | 83,760 rows (the first 60 names): producer and source only | SAME | IMPORT FAST PATH PASS |
| 20260721 | 812b81cc991a386e | EQUAL | EQUAL | 79,260 rows (the first 60 names): producer and source only | SAME | IMPORT FAST PATH PASS |

No rule, setting, edge case, answer or value changed, so T1 to T4 are edition 2's (above) and stand; no test is called T3 that was not run as T3 (FOR ALL 21:53:22Z).

INSTALL PASS TRUTH_NET prod_TRUTH_NET_v3.py 69ad3702fdbd8964 IMPORT FAST PATH PASS jobs 8621

**Edition 4 (ARC for the JUDGE, 7 Oct 2026; board spA, SPEED S1: the TRUTH_PATH keep)** = edition 3 (CARD_TRUTH_NET_V3.md e3012a10a8a195c7) with only the day driver: work_ARC/speed/drive_fid_TRUTH_GN_v5.py f7b51d70b8e919f6 = work_HCK2/drivers/drive_fid_TRUTH_GN_v3.py 7e88b217dd71b53e + --keep <the day build's {PKL}>: TRUTH_PATH's day() rows of the engine fires and of the EXHAUSTION fires taken from TPKEEP_<D>_<prod_TRUTH_PATH_v4 sha16>.pkl.gz (made by the TRUTH_PATH member, drive_l0b_TRUTH_PATH_v6), each only when its fire ids are this run's and prove_TRUTH_PATH_v5.digest of the rows loaded equals the keep's; given --keep and no usable keep the member STOPS (it never falls back to the raw packs inside the build's live share). The member needs TRUTH_PATH. Producer edition 3, every rule, value and setting unchanged. Jobs 8857 (driver v4, the same keep path) and 8874 (v5): the file's rows (the text after its banner) equal to the built part's on 20 Jul r7 6e7f13d5df9ed477 and 21 Jul r7 b33072b43a14765d; cpu 71.6 s and 56.8 s, max RSS 333 and 329 MB (pool 8834: cpu 95.0 s, peak 20,397 MB).

INSTALL PASS TRUTH_NET prod_TRUTH_NET_v3.py 69ad3702fdbd8964 IMPORT FAST PATH PASS jobs 8621,8857,8874
