# COIN_C10 leader_grade: the card (edition 2)

Edition 2 = edition 1 (4394cc21303aa3d5) with the test results written into part 5 (the step 3 skill); no rule, case, answer or OPEN changed.

Producer COIN_C10: 14 metrics in 12 settings (6 also at the fire, the same producer's at(e)). A fire producer: one value per fire of the follower list, at its fire second. Built on Y3 other_fires (the minute's leader: M4's m4_leader, code/prod_Y3_v1.py, registers/CARD_Y3_V1.md), on the top of book of the leader through code/prod_reader_book_ticker_v2.py (quotes beside, switched off, code/prod_reader_quotes_v2.py), on COIN_C1 (the leader's dial) and on the fire list through code/prod_reader_fire_list_v1.py (which list is the owner's OPEN-1: the list's rows are an argument). Status: defined, built and tested in one pass (steps 1 to 3, the JUDGE lane, 5 Oct 2026). Written from registers/BRIEF_COIN_V1.md, the keyed card COIN_METRICS_CARDS_V1.md (64de7cb05242a0be) lines 176 to 205 (C10, line 180; KEYED by the JUDGE, BOARD 5350), registers/SOURCE_SPEC_fire_list_V2.md, registers/SOURCE_SPEC_book_ticker_V2.md, registers/CARD_Y3_V1.md, registers/CARD_COIN_C1_V1.md and the example of A1. The definition is the keyed card's one-sentence DEFINITION; its code, stores and proofs are old and never a source. No measured number is written here: the scale is T6's.

## 1. Purpose and meaning

**What it is.** Inside a minute where several fires come, what the minute's first fire (the leader) has done by the moment a later fire (a follower) comes: the leader's price move from its fire second to the follower's, in points and in the leader's own dials, signed for the leader's side, its best and worst on the way, the seconds between, how many quotes of the leader came between, and whether the follower is on the leader's side. DEFINITION (keyed): "for a follower fire f at second t_f in a minute whose leader (M4's m4_leader, the first fire of the minute, t_l < t_f) is another coin, the leader's mid at t_f minus its mid at t_l (the last quote at or before each second), in points and in the leader's own 2-hour dial (C1a), signed for the leader's side (+ = the leader's trade is in profit at the follower's second), with the leader's best and worst since t_l (mfe, mae), the seconds between, and whether the follower's side is the leader's."

**What it is used for.** Does a follower pay when the leader already runs, and does the last follower of a many-coin minute pay (the keyed card's Q6 hypotheses for the test bed): a follower reads how far the minute's move has already gone on the coin that started it.

**How to read it.**
- Points: 0.5 = the leader's mid is 0.5 percent above (S04) or, signed, in the leader's direction (S05) at the follower's second. In dials: the same over the leader's 2-hour dial. 0 is a value. Empty = not known; the reason says why. Never read empty as 0.
- LOW move_for (negative): the leader is already going against its side when the follower comes (the minute's move faded); HIGH: the leader runs.
- S11 known: 1 when the leader's move is read, else 0, and S12 says why not: LEADER (the fire is the first of its minute, alone or at the leader's own second), OWN_COIN_LED (the leader is the follower's coin), UNDER_QUOTE_MIN (under 1 s after the leader), LIST_SILENT or NO_FILE (the list not seen), BOOK_HOLE or NO_FILE (no top of the leader at one of the two seconds).
- The side is the trigger's (up = LONG, down = SHORT, as the reader writes it; OPEN-2): for an EXHAUSTION leader, which our trade fades, the fade's profit is minus move_for.
- Most followers on the replayed list fire on its 20, 30 and 40 s grid, so a follower is 10 s or more after its leader; a minute whose first second holds several coins takes the first coin in alphabetical order as its leader (OPEN-1).

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)








**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.** Blanks: the quantity, its unit. Scope: a fire (one fire of the follower list, at its second). Every metric of the brief (registers/REST_CLASSES_V1.tsv, class 'coin register', COIN C10: 14) is in exactly one setting; c10_same_side_w and c10_known_w are the word forms of S10 and S11 (the register's flag words, COIN_LAYER_ARCHITECTURE_V2.md line 4), the same value. The 6 'at the fire' twins are S03 to S08 read through at(e).

| Setting | Quantity | Unit | Scope | Read at | Metrics |
|---|---|---|---|---|---|
| S01 | the leader's coin | a word | fire | fire second | c10_leader |
| S02 | the leader's side | LONG or SHORT | fire | fire second | c10_leader_side |
| S03 | t_f - t_l | seconds | fire | fire second | c10_secs_after_leader |
| S04 | 100 x (the leader's mid at t_f / its mid at t_l - 1) | points | fire | fire second | c10_leader_move_pp |
| S05 | S04 signed for the leader's side | points | fire | fire second | c10_leader_move_for |
| S06 | S05 over the leader's 2-hour dial | dials | fire | fire second | c10_leader_move_dial |
| S07 | the best S05 on the way, t_l to t_f | points | fire | fire second | c10_leader_mfe_pp |
| S08 | the worst S05 on the way | points | fire | fire second | c10_leader_mae_pp |
| S09 | the leader's quotes coming in force between | a count | fire | fire second | c10_n |
| S10 | the follower on the leader's side | 1 or 0 (SAME or OTHER) | fire | fire second | c10_same_side, c10_same_side_w |
| S11 | the leader's move known | 1 or 0 (KNOWN or UNKNOWN) | fire | fire second | c10_known, c10_known_w |
| S12 | why the move is not known | KNOWN or the reason | fire | fire second | c10_reason |

**The scale and the limits.** Filled by the test run (T6): no measured number is written in step 1.

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | From | Days |
|---|---|---|
| the follower fires | the fire list through prod_reader_fire_list_v1.py, one list per run (the owner's OPEN-1): 'replay' (the default, Y3's list), 'engine' (its CUSUM, CUSUM_W30, CUSUM_W40 rows) or 'positions' (the record's positions, each at its card's t, its side its card's fire_dir); passed as inputs["FIRES"] = (kind, the reader's pack of D) | D |
| the minute's leader | Y3 other_fires, by Y3's own code: prod_Y3_v1.FireList on Y3's list (the replay; the engine's CUSUM rows when the followers are the engine's), its window, seen, nofile and flags (Y3's rules 1, 8, 9, 13 to 15); passed as inputs["Y3_LIST"], else built through the reader | D and D-1 (the seen rule) |
| the leader's top of book | book_ticker_<SYM>_<day>.csv.gz through prod_reader_book_ticker_v2.py (quotes_<SYM> through prod_reader_quotes_v2.py beside); the symbol from the roster file (1000PEPE for PEPE), else <COIN>USDT | D; D-1 when no row of D stands |
| the leader's 2-hour dial | COIN_C1's S01 rows of D (and S01.quotes_off): inputs["COIN_C1"] = {D: rows} | D |
| the moment e (at(e)) | the caller: e, the coin, the side (up or down) and the list | |

**Outputs**, per setting and per fire of the follower list on D (the row keyed by its fid, or the position's pid, as_of its t), and at any moment e for a fire (coin, side) the caller names. A value is a word (S01, S02, S12), seconds exact (S03), a decimal with 6 places at most (S04 to S08), a count (S09), 0 or 1 (S10, S11), or empty with its reason. With every value the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | COIN_C10, Y3, COIN_C1, C13, the readers, the stamper, each with sha16 |
| source | every file read, each with sha16 |
| as_of | t_f, the follower's fire second |
| known_at | S01, S02: t_l (a fire is known at its t, spec A1); S03, S10, S11, S12: t_f; S04, S05: the later arrival of the two rows in force; S07 to S09: the latest arrival on the way; S06: the later of S05's and the dial's; empty: t_f |
| age_at_entry | at a fire: the fire second less as_of (0) |
| max_staleness | 30 s for S04 to S09 (the book's normal gap); the list's normal gap (900 s replay, 739 s engine) for the others |
| stale | true when the value is empty because the list or the book went silent (LIST_SILENT, BOOK_HOLE) |
| empty_reason | none, or the reason |

- Beside, switched off: S04 to S09 on the leader's quotes file and its quotes dial, '<S>.quotes_off' (V-QUOTES). Not produced: the keyed card's STRICT reading (a quote stamped at t_f never read), which the readers' in_force rule replaces (OPEN-5); the side of our trade (OPEN-2 B).
- Empty reasons: NO_FILE, LIST_SILENT, LEADER, OWN_COIN_LED, UNDER_QUOTE_MIN, BOOK_HOLE, NO_ROSTER, SHORT_WINDOW, ZERO_RANGE.
- Flags: DUPLICATE_ROW, SKIPPED_BAD_ROW.

NO_FILE, LIST_SILENT and DUPLICATE_ROW pass through from Y3's list (Y3's BAD_INPUT passes the same way; no bad list row is plantable here and none was seen on the 6 scanned days, spec F2), NO_FILE, BOOK_HOLE and SKIPPED_BAD_ROW from the book (C13's meaning), NO_ROSTER, SHORT_WINDOW and ZERO_RANGE from COIN_C1's dial (NO_ROSTER: the leader is off the roster, so it has no dial). LEADER, OWN_COIN_LED and UNDER_QUOTE_MIN are new: the keyed card's own words for a fire with no other coin's leader before it.

## 3. Where the information comes from, and how it is processed

**Source.** The fire list (SOURCE_SPEC_fire_list_V2: the replayed triggers FIRES_<D>.tsv on the 20, 30 and 40 s UTC grid, the engine's layer2_fires_<D>.jsonl, the record's positions; a trigger is known at its t, spec A1; dir is the trigger's side), read through prod_reader_fire_list_v1.py and, for the leader, through Y3's FireList; the leader's book_ticker rows (SOURCE_SPEC_book_ticker_V2: one row a change of the best bid and ask, a state from its stamp to the next row) through prod_reader_book_ticker_v2.py; COIN_C1's dial.

**Processing.** Each line is a requirement; its ruling is in brackets.
1. The followers: every fire of the list on D: replay and engine rows with a valid t, neither bad nor repeated, the engine's of the three CUSUM types (Y3 rule 1); the positions with no bad and no repeated card, each at its card's t (spec OPEN-2 A), its side its card's fire_dir [the owner's OPEN-1: the list is an argument].
2. The leader's list is Y3's: the replayed triggers, and the engine's CUSUM rows when the followers are the engine's [the JUDGE: Y3 on the replay, the engine beside; OPEN-3 for the positions].
3. The span of a follower at t_f is [the start of t_f's UTC minute, t_f]. NO_FILE (not stale) when a day the span reads has no list file; LIST_SILENT (stale) unless the list was seen at every moment of the span (a row within its normal gap, 900 s replay, 739 s engine) [Y3 rules 13 and 14, the span of S08 to S11].
4. The leader: the first fire of Y3's list stamped in [the start of t_f's minute, t_f) (the follower's own second left out); none: the follower is LEADER [Y3 rule 8; the keyed card: t_l < t_f]. Fires at the first second of several coins: the first coin in alphabetical order (Y3's S15 order) [OPEN-1 A]; its side the dir of that coin's first row at t_l in the list.
5. OWN_COIN_LED when the leader's coin is the follower's; UNDER_QUOTE_MIN when t_f - t_l is under 1 s [the keyed card: QUOTE_MIN 1 second].
6. S01 the leader's coin, S02 its side (LONG up, SHORT down), S03 t_f - t_l (seconds, exact), S10 1 when the follower's side is the leader's, else 0: a value whenever a leader exists (rule 4), even OWN_COIN_LED or UNDER_QUOTE_MIN; else empty with rule 3's or LEADER.
7. The leader's top at a moment u: the last good row of its book_ticker file, in file order, stamped by u and received by u (the readers' in_force rule); D-1's file when no row of D stands; NO_FILE when the file is missing; BOOK_HOLE (stale) when no row stands or the row in force was stamped more than 30 s before u; SKIPPED_BAD_ROW:<leader> when a bad row stamped and received by u comes after it [C13 rules 9 to 12, the JUDGE's ruling: book_ticker the top; OPEN-5].
8. S04 = 100 x (mid_1 / mid_0 - 1), mid_0 the mid in force at t_l, mid_1 at t_f; S05 = S04 x (+1 LONG, -1 SHORT of the leader); exact, rounded once to 6 decimals, half up. Empty with rules 3 to 5 first (LEADER, OWN_COIN_LED, UNDER_QUOTE_MIN), then the top at t_l, then at t_f (rule 7) [the keyed card; COIN_C1 OPEN-3].
9. The way: the rows in force at some moment of (t_l, t_f]: each row that comes into force there. S09 counts those that come into force in (t_l, t_f) (the open span); S07 and S08 are the largest and the smallest S05 over mid_0 and the mids of the way (so S07 is 0 or more, S08 0 or less) [the keyed card: n the quotes in (t_l, t_f); mfe and mae the best and worst since t_l].
10. S06 = S05 (exact) over the leader's dial: COIN_C1's S01 at the minute end at or before t_l, as published; rounded once. Empty with S05's reason first, then the dial's (NO_ROSTER when the leader is off the roster, SHORT_WINDOW, BOOK_HOLE, NO_FILE), ZERO_RANGE when the dial is 0 [the keyed card: the leader's c1_dial_2h of the minute before t_l, signed for the leader's side].
11. S11 is 1 when S04 has a value, else 0; S12 is KNOWN, or S04's reason [the keyed card's c10_known and its edition 2 reason per row].
12. known_at as the stamps table; stale only with LIST_SILENT and BOOK_HOLE. Flags: the list's flags over the span (Y3 rule 15: DUPLICATE_ROW:<coin>, BAD_INPUT:<coin>) on every value, and SKIPPED_BAD_ROW:<leader> from rule 7 at t_l or t_f on S04 to S09; an empty value carries none [A1 rule 10, O8].
13. day(D): one row per follower fire (rule 1), keyed by its fid (pid for a position), as_of its t; at(e, coin, side): the same rules for a fire (coin, side) at e [STEP2_BUILD_SKILL_V2].
14. Beside, switched off: rules 7 to 10 on the quotes file and COIN_C1's S01.quotes_off, '<S>.quotes_off' [the JUDGE's ruling: quotes beside].
15. A changed file stops the run (REFUSED) and nothing is written [A1 rule 15].

**OPEN choices** (the recommended one first, applied; the JUDGE rules in this lane):
- OPEN-1 Coins tied at the leader's second (the replay's grid puts many fires at :00, :20, :30, :40). A (applied): the first coin in alphabetical order, the order Y3's S15 names them in and the record's pid order (second, coin, side), which the keyed card's M4 rule breaks ties by. B: empty LEADER_TIE: no single leader.
- OPEN-2 The side. A (applied): the trigger's side as the list writes it (dir; a position's fire_dir), the side Y3 reads; + = the leader's price went its trigger's way. B: our trade's side (an EXHAUSTION trigger is faded, spec Q-L1), which is what the definition's "the leader's trade is in profit" means for a fade; an IGNITION trigger is never traded in the record (every position of 16 Sep, 17 Sep and 19 Aug is a fade).
- OPEN-3 The leader of a position. A (applied): Y3's list, the replayed triggers. B: the engine's CUSUM rows, the positions' own engine.
- OPEN-4 A position known at. A (applied): its card's t (the entry, the engine's own act). B: its card's resolved_t (spec F4: the row is written then), which leaves almost no follower a known leader.
- OPEN-5 A quote stamped exactly at the follower's second. A (applied): the readers' in_force rule (stamped by t_f and received by t_f: read). B: the keyed card's STRICT (a stamp at t_f is never read). They differ only for a row received at its own stamp.

## 4. Edge cases

Each case is a small planted input and its exact answer, in the grammar of code/plant_CO1_v1.py (the reading code/oracle_COIN_C10_v1.py builds the same rows through oracle_COIN_C1_v1.py, apart from the planter). Day D = 2026-08-21, m = 12:00, roster AAA, BBB and CCC; t in seconds from m; a fire is in the replay, base stream, IGNITION, up, unless said; the answer is for the follower BBB at its fire second (the case's at), from day() when its fire is planted, from at() otherwise (a coin written BBB:up). BBB@E reads the engine's list, BBB@P the positions. The background of every roster coin: a book_ticker row every whole second of D-1 and D at mid 100, received 2 ms late (so the row in force at a whole second t is the one stamped at t - 1 s); the list fillers of plant_Y_v1 keep both lists seen; no close is planted, so a leader's dial is 0 (S06 empty ZERO_RANGE) unless said.

**Shared: the input cases of a producer built on others, with C10's answers.**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N4 | midnight: the leader's top from D-1's file | m = 00:00; AAA at 0, BBB at +20; AAA's rows stamped -30 s to -1 s at mid 99 | S04 1.010101 (100 / 99), S09 20, S06 1 (the dial 1.010101) |
| N5 | the read at a moment | AAA at +5 and its rows stamped +5 to +30 at 101; at() for BBB up at +20 | S01 AAA, S03 15, S04 1, S09 15, S10 1, S11 1, S12 KNOWN |
| N8 | a later fire leaves the reading unchanged | the same and BBB at +20, CCC at +30 | BBB: S04 1, S09 15 |

The empty inputs (N1) are E11 (the leader's book file: NO_FILE), E12 and E13 (BOOK_HOLE), E16 (no dial: NO_ROSTER), E17 (LIST_SILENT), E18 (no list file: NO_FILE), E26 (the dial: SHORT_WINDOW); the floors (N3) are E5 and E6 (QUOTE_MIN); the inputs after e (N8) also E15.

**COIN_C10's own cases.**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | the replay file of D changed after the index | every setting REFUSED |
| E2 | a follower | AAA at +5, BBB at +20; AAA's rows stamped +5 to +30 at 101; AAA's close of 102 at k = -30 (its dial 2) | S01 AAA, S02 LONG, S03 15, S04 1, S05 1, S06 0.5, S07 1, S08 0, S09 15, S10 1, S11 1, S12 KNOWN; known_at S01 5, S04 19.002 |
| E3 | a down leader | AAA down at +5, the same rows | S02 SHORT, S04 1, S05 -1, S07 0, S08 -1, S10 0, S06 empty ZERO_RANGE |
| E4 | best and worst on the way | AAA at +5, BBB at +40; AAA at 101 from +5, 99 from +15, 100.5 from +25 | S04 0.5, S07 1, S08 -1, S09 35, S03 35 |
| E5 | under 1 s | AAA at +5, BBB at +5.5 | S01 AAA, S03 0.5, S10 1; S04, S07, S09 empty UNDER_QUOTE_MIN; S11 0, S12 UNDER_QUOTE_MIN |
| E6 | exactly 1 s | AAA at +5, BBB at +6, AAA at 101 from +5 | S04 1, S09 1, S07 1, S08 0, S03 1, S11 1 |
| E7 | the follower at the leader's second | AAA and BBB at +5 | S01, S03, S04, S10 empty LEADER; S11 0, S12 LEADER |
| E8 | the leader is the follower's coin | AAA at +5 and +20 (the follower AAA at +20) | S01 AAA, S03 15, S10 1; S04 empty OWN_COIN_LED; S11 0, S12 OWN_COIN_LED |
| E9 | coins tied at the leader's second | CCC then AAA at +5, BBB at +20; AAA at 101, CCC at 102 from +5 | S01 AAA (alphabetical), S04 1 |
| E10 | a fire alone in its minute | AAA at +5, read for AAA | S01 empty LEADER, S11 0, S12 LEADER |
| E11 | the leader's book file missing | AAA at +5, BBB at +20, AAA's book_ticker file of D missing | S01 AAA; S04, S06 empty NO_FILE, not stale; S11 0, S12 NO_FILE |
| E12 | no top at the follower's second | no AAA row stamped between -15 s and +21 s | S03 15; S04 empty BOOK_HOLE, stale; S12 BOOK_HOLE |
| E13 | no top at the leader's second | no AAA row stamped between -40 s and +6 s | S04 empty BOOK_HOLE |
| E14 | a quote stamped and received at t_f | AAA's row at +20 at 101, received at +20 | S04 1, S07 1, S08 0, S09 15 (it counts at t_f, not between) |
| E15 | a quote received after t_f | AAA's row at +19.5 at 102, received at +20.5 | S04 0, S07 0, S08 0, S09 15 |
| E16 | the leader off the roster | roster BBB and CCC; AAA's rows at +4 (100) and +10 (101) only | S04 1, S09 1, S07 1, S08 0; S06 empty NO_ROSTER |
| E17 | the list silent | no filler from -1,800 s to +1,800 s | S01, S04 empty LIST_SILENT, stale; S11 0, S12 LIST_SILENT |
| E18 | no list file | no replay file of D; at() for BBB up at +20 | S01, S04 empty NO_FILE; S11 0, S12 NO_FILE |
| E19 | the engine's list | AAA and BBB in the engine's list, a V2 row of CCC at +3; AAA at 101 from +5 | BBB@E: S01 AAA (the V2 row is no fire), S04 1, S09 15, S11 1 |
| E20 | a position follower | AAA at +5 in the replay; a position of BBB at +20 trading LONG (fire_dir SHORT); AAA at 101 from +5 | BBB@P: S01 AAA, S04 1, S10 0 |
| E21 | quotes beside | AAA's quotes files; a quotes row of AAA at +19.5 at 102 | S04 0; quotes beside: S04 2, S05 2 |
| E22 | half up | AAA at 160 from -10 s, 160.00002 from +10 s | S04 0.000013, S05 0.000013 |
| E23 | a full day | the fillers alone | 96 rows of each setting for ZZZ (its 96 fillers of D, each LEADER) |
| E24 | a repeated fire | AAA's fire at +5 written twice | BBB's values flagged DUPLICATE_ROW:AAA (S01 AAA, S04 1, S12 KNOWN) |
| E25 | a bad book row | a crossed AAA row at +19.5 | S04 0, S09 15, flagged SKIPPED_BAD_ROW:AAA; S01 no flag |
| E26 | the dial short | m = 00:30, AAA's book_ticker file of D-1 missing, AAA at 101 from +5 | S04 1; S06 empty SHORT_WINDOW |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as real files (code/plant_CO1_v1.py, a new folder per run on the SSD, $HOME/mnt/WDBLACK/judge_scratch/plants_COIN_C10_r1), run through prod_COIN_C10_v1.py, which calls the fire list reader, Y3's FireList, C13 and COIN_C1 and the book_ticker reader on the plant: day() for a planted follower, at() for a moment (code/prove_COIN_C10_v1.py) | every setting the case is about gives its exact answer, flags, stated stamps and stated variants; a changed file stops the run |
| T2 Two readings | each case through code/oracle_COIN_C10_v1.py (from this card): edges_check_v14.py --producer COIN_C10 --tag COIN_C10 --card ../registers/CARD_COIN_C10_V1.md --selftest | ALL EXPECTATIONS HOLD and EDGES COIN_C10: ... PASS |
| Breaks | one rule changed in memory (the leader's second counted, the tie by the file order, QUOTE_MIN, the book received-by rule, the open count), over the T1 plants | every break fails |
| T3 Real day | 20260917 on the runner: every fire of the positions, of the engine's list and of the replay | every value equals the independent reading run on the day's rows (oracle_COIN_C10_v1.py: plain loops over the list rows and each leader's book rows); the leader also equals Y3's day rows (S10, S11 at every replay fire); every difference explained |
| T4 Stamps and empties | every value of the day | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | day() of 20260917 twice | the same hash |
| T6 Levels | from T3 | the scale written into part 1 (a later edition, the fires baseline the keyed card names) |

**Results** (the JUDGE lane, 5 Oct 2026; runner job 5063, 03:53:11Z to 04:00:35Z, 444 s, rc 0; log ${DATA_DRIVE}/judge_scratch/work_CO1/JOB5063.log):

| Test | Result |
|---|---|
| T2 | edges_check_v14.py --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES COIN_C10: 29 cases, 12 settings: PASS (0.5 s) |
| T1 | T1 COIN_C10: 29 cases planted (9.5 s) and run through prod_COIN_C10_v1 from EDGES_COIN_C10_V1.tsv: PASS (16.6 s) |
| Breaks | own_second (the follower's own second in the leader's window): FAIL, caught (7 differences in 2 cases); tie_file_order: caught (2 in 1, E9 CCC); quote_min (half a second): caught (5 in 1, E5); book_stamped (a row standing by its stamp alone): caught (43 in 16); n_closed (S09 over the closed span): caught (1 in 1, E14) |
| T3 | 20260917 (C13 of 16 and 17 Sep and COIN_C1 in 94.6 s). Positions: 109 fires, KNOWN 77, LEADER 21, OWN_COIN_LED 11. Engine: 2,385 fires, KNOWN 936, LEADER 1,196, OWN_COIN_LED 105, NO_FILE 148 (leaders ALGO, FET, OP, STX and TIA: engine coins off the roster, spec F7, with no book_ticker file on the drive). Replay: 3,460 fires, KNOWN 1,539, LEADER 1,817, OWN_COIN_LED 104. No UNDER_QUOTE_MIN on any list. Every setting and its quotes twin equal the reading (oracle_COIN_C10_v1.day_rows, plain loops) at every fire: 54 series, 0 differences. The replay's leader equals Y3's day rows at all 3,460 fires (S11 at the fire, S10 = S03, S15's first name = S01): 0 differ |
| T4 | 62,280 rows of the replay stamped, 0 faults; the stamper refused 2 of 2 planted faults: PASS |
| T5 | day() of the replay twice: 61b3c5a8e9908cde twice: SAME, PASS |
| day() timed | 8 workers on COIN_C1's rows: positions 1,962 rows in 17.5 s, engine 42,930 rows in 14.8 s, replay 62,280 rows in 33.5 s |
