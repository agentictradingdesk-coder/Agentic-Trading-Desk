# COIN_C10 leader_grade: the card (edition 10)

**Edition 10 (ARC for the JUDGE, 7 Oct 2026; FOR ARC 13:48:05Z and 14:00:37Z, the BANNER SCAN: COIN_C1 v5 installed (row 145, CLK): the day driver edition 5's list of COIN_C1's editions named v1, v2 and v4 only)** = edition 9 (registers/CARD_COIN_C10_V9.md 058f73619c64cd02) with only the day driver edition 6 ${DATA_DRIVE}/judge_scratch/work_ARC/banner/code2/drive_fid_COIN_C10_v6.py 479db4e9e760b03c (= drive_fid_COIN_C10_v5.py 029644e9af641d8b with ONE change: the driver's read_c1 accepts the editions named and every edition of that producer with a row in registers/PRODUCER_EDITIONS.tsv (class _Editions, CLK's, prod_COIN_C1_v5.py 4d5813bbdd5a735e, copied)); the producer edition unchanged (code/prod_COIN_C10_v7.py ba23ebfa92de3168). No rule, value or stamp changed: the T5 body (every line after the banner) equal to the built part, in the r8 situation (the part of D by the new edition, of D-1 by the old), and the old edition stops there.

| test | result |
|---|---|
| COIN_C10 driver v6 | job 9129: 20260720 rc 0: body 63c7b6bbcae20873 built r7 63c7b6bbcae20873, wall 30.23 s cpu 18.3 s maxrss 2306 MB |
| CONTROL driver v5 | job 9129: 20260720 rc 1: PASS (stops on the v5 part): STOP: ${DATA_DRIVE}/judge_scratch/work_ARC/banner/t5_9129/c1root/20260720/COIN_C1.tsv.gz is not a COIN_C1 part of 20260720: # era TARDIS; l0b builder 42623d6 |

Edition 9 follows.


**Edition 9 (ARC for the JUDGE, 7 Oct 2026, board spX; FOR ARC 12:52:20Z 'the lean Top (6 GB)')** = CARD_COIN_C10_V8.md (554a7eaf810a54be) with the producer EDITION 7, MEMORY ONLY: code/prod_COIN_C10_v7.py ba23ebfa92de3168 = edition 6 (prod_COIN_C10_v6.py 80ffb4d89b37914d, imported whole and checked by its sha16) with rule 7's leader top of book built lean (LeanTop): each day's pack read, its columns taken and the pack dropped before the next day; the state tables (the key-sorted prefix maximum of the good rows, of the bad rows, of each day's good rows) hold only the rows they select, in the same stable order (a lookup at a moment under BIG never reaches the rows edition 5 put at BIG), their positions int32, the day of each row int8, every temporary freed at once and the freed pages given back to the system; group_job, run, day and at are edition 5's line for line with LeanTop (this module's own group_job, so a spawned worker imports edition 7); every rule, value and stamp unchanged. The day driver: work_ARC/speed/c10/drive_fid_COIN_C10_v5.py 029644e9af641d8b (= driver edition 4, COIN_C1 from its part, with edition 7).

| test | job | result |
|---|---|---|
| T1 | job 9085: T1 COIN_C10 edition 7: 37 cases of EDGES_COIN_C10_V4.tsv planted and run through prod_COIN_C10_v6 and prod_COIN_C10_v7: v7 = v6 case by case: SAME; cases failing their answers: v6 0, v7 0 (124.1 s) | PASS |
| BREAKS | job 9085: BREAKS COIN_C10 edition 7: PASS (every break caught, the control clean) (LT1 the first row stands, LT2 both day tables D's rows, LT3 no bad row skipped, LT4 a row stands by its stamp; the control clean) | PASS |
| T5 body | job 9085: every line after the banner (which names edition 7) equal to the built part's, 20 Jul r7 and 21 Jul r7 (19 Jul r6 holds no COIN_C10 part) | PASS |
| cost | job 9085 at 2 workers: 20260720 wall 9.14 s cpu 14.9 s maxrss 2535 MB; 20260721 wall 16.62 s cpu 19.1 s maxrss 6625 MB (edition 6, job 8942: 6,029 and 13,474 MB) | |

Edition 8 follows.

# COIN_C10 leader_grade: the card (edition 8)

**Edition 8 (ARC for the JUDGE, 7 Oct 2026, board spX; FOR ARC 11:41:44Z: a driver edition, the producer unchanged)** = CARD_COIN_C10_V7.md (dae8b9dbcb57e697) with ONE change, where COIN_C1's rows come from: the driver edition 4 (work_ARC/speed/c10/drive_fid_COIN_C10_v4.py 4b1bc1d1c8eded2e) reads COIN_C1's S01 and S01.quotes_off of D (the only names dials() reads) from its BUILT PART at the l0b root the builder passes ({ROOT}), restored as COIN_C3 edition 4 reads that part (rule 18a: the banner names COIN_C1 and one of its editions and the day, the whole text's sha16 is the manifest part's text_sha16; 18b: value Decimal or None, as_of and known_at int, stale True for '1', the empty reason or None, the flags string), never C13 of D and D-1 and COIN_C1 of D computed again inside the job. The producer code/prod_COIN_C10_v6.py 80ffb4d89b37914d, every rule, value and stamp, unchanged; needs COIN_C1.

| test | job | result |
|---|---|---|
| T5 whole text | job 8942 (exit 0, 2 workers; through run_banner_v2.py aef3e4c048b3a098, the pool's banner): 20 Jul r7 54e81a4f53bb3882 = built 54e81a4f53bb3882 (2,070 rows), 21 Jul r7 8294e04b427935bb = built 8294e04b427935bb (1,800 rows); day() twice the same digest both days; the fid form check YES | PASS |
| cost | job 8942: 20 Jul wall 17.0 s, cpu 18.3 s, peak 6,029 MB; 21 Jul wall 29.8 s, cpu 23.7 s, peak 13,474 MB (its largest worker: a leader's Top of D-1 and D); the inputs 0.2 s (pool 8834 on 21 Jul: inputs 49.7 s, cpu 115.9 s, peak 22,912 MB) | the inputs gone |
| T1 to T4 | carried: the producer and its rules unchanged (edition 7's job 8647) | as below |

Edition 7 follows.

# COIN_C10 leader_grade: the card (edition 5)

**Edition 7 (ARC for the JUDGE, 6 Oct 2026, board im; FOR ALL 21:41:50Z: an import-only edition)** = CARD_COIN_C10_V5.md (2fbf3ba98e7aec28) with this one line: Y3 (the leader list), C13 (the roster) and COIN_C1 are loaded through the one loader (edition 5, the core = edition 2 with only that change; edition 6 = edition 3 wrapping edition 5). (Card V6 is DB2's OPT edition 4, never installed; this edition is on edition 3, FOR ARC 21:01:05Z.), code/edition_loader_v1.py 175ef84d1e97c41a (EL.load(P): the newest row of P in registers/PRODUCER_EDITIONS.tsv); producer code/prod_COIN_C10_v6.py 80ffb4d89b37914d on its core code/prod_COIN_C10_v5.py e40069dabf99efd1; its day driver work_ARC/im_ed/drivers/drive_fid_COIN_C10_v3.py. Every rule, value, setting, case and name unchanged.

**Edition 5 (FID, the JUDGE lane, 5 Oct 2026, package FID, board item 1g)** = CARD_COIN_C10_V4.md (c1867e71b156f369) plus THE FIRE ID FORM, nothing else changed: rule 16 (part 3), the built day's rows (part 2), case E34 (part 4), the tests of this edition (part 5, at the end). Producer: code/prod_COIN_C10_v3.py (3dd1b9f0b84cdee3) = code/prod_COIN_C10_v2.py (0cd515c49a3d1b0a) imported whole and checked by its sha16 at import (every value, row, call and stamp of that edition unchanged), plus l0b(out, pk, kind); the form's one helper code/l0b_fire_form_v1.py (ddabd763d8519738). Settings registers/SETTINGS_COIN_C10_V1.tsv and the reading code/oracle_COIN_C10_v2.py unchanged (the new case is a structure case: its exact flags are checked by T1).


**Edition 4 (the JUDGE lane P2B, 5 Oct 2026)** = edition 3 (CARD_COIN_C10_V3.md 2480362e70cecc5b) with the fix the JUDGE's P0 verdict names (board/P0_VERDICTS.tsv: "TESTS PASS; CARD NOT DONE"): case E33 for the owner's ruling 17 (two fires of one coin at the same microsecond: two followers, two rows, both kept), its data in registers/EDGES_COIN_C10_V3.tsv (36 cases), and part 5 naming exactly what runner job 5953 ran (the edition, the reading, the prover, the planter, the cases and the plants) beside what edition 4's own run ran. The owner's ruling 15 (rule 4 kept as written: the minute's first fire is its own leader) and ruling 17 are written in rules 4 and 13 and in part 1. No rule or answer changed; the producer is prod_COIN_C10_v2.py (0cd515c49a3d1b0a) unchanged.

**Registered (the JUDGE lane P2B, 5 Oct 2026, 09:07 UTC)** from the draft the tests ran against: work_FL/sc4/CARD_COIN_C10_V3_b.md (65be56498f5b59e4; 35 cases, the 35 of registers/EDGES_COIN_C10_V2.tsv d661f20739d17434; the draft _a, fe0762930d9f4dcc, is an earlier step of the same edition with 29 cases and is not the tested card). Written in: the owner's rulings 15 and 17 of 5 Oct 2026 (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100), in rules 4 and 13 and in part 1; part 5 names the edition-3 files and holds the results of runner job 5953 and of T2; part 1 holds the T6 counts of job 5953. No rule, case, answer or OPEN changed: both rulings keep what the tested producer prod_COIN_C10_v2.py (0cd515c49a3d1b0a) does.

**Edition 3 (the JUDGE lane FL, 5 Oct 2026)** = edition 2 (CARD_COIN_C10_V2.md 3900f1386031fe70) on the owner's fire-list ruling (5 Oct 2026, 04:40 UTC, above any brief or card): the fires are the ENGINE'S RECORDED CUSUM EXHAUSTION TRIGGERS (VA/db/data_storage/layer2_fires_<D>.jsonl, mode EXHAUSTION, trigger_type CUSUM, CUSUM_W30 or CUSUM_W40, neither bad nor repeated, every window kept and tagged by its fid; 213 on 17 Sep, spec F1, F8); the replay is a separate run later and is never read; the positions sit beside, switched off. Applied as option A of the brief of 06:48Z: code/prod_COIN_C10_v2.py imports prod_Y3_v2 (the EXHAUSTION FireList) for the leader, followers() keeps only the engine's EXHAUSTION rows, the default kind is 'engine', the positions' leader is the engine's list (OPEN-3 settled) and the kind 'replay' is refused. Changed: part 1 (the followers), part 2 (inputs, max_staleness), part 3 (source; rules 1, 2, 3; OPEN-3), part 4 (every fire moved to the engine's list as an EXHAUSTION row; E1, E18, E19, E20, E23 reworded; E27 to E32 new), part 5. Reading code/oracle_COIN_C10_v2.py, cases registers/EDGES_COIN_C10_V2.tsv, prover code/prove_COIN_C10_v2.py; the planter code/plant_CO1_v1.py and the settings registers/SETTINGS_COIN_C10_V1.tsv unchanged. The 16 Sep silence (no engine row before 10:50:27, spec F6) is an outage: a follower whose span reaches into it is LIST_SILENT (E31). BTC is never fed to the engine (F7), so BTC is never a follower nor a leader.

Edition 2 = edition 1 (4394cc21303aa3d5) with the test results written into part 5 (the step 3 skill); no rule, case, answer or OPEN changed.

Producer COIN_C10: 14 metrics in 12 settings (6 also at the fire, the same producer's at(e)). A fire producer: one value per fire of the follower list, at its fire second. Built on Y3 other_fires edition 2 (the minute's leader: M4's m4_leader, code/prod_Y3_v2.py, registers/CARD_Y3_V4.md), on the top of book of the leader through code/prod_reader_book_ticker_v2.py (quotes beside, switched off, code/prod_reader_quotes_v2.py), on COIN_C1 (the leader's dial) and on the fire list through code/prod_reader_fire_list_v1.py (the owner's ruling of 5 Oct 2026, 04:40 UTC: the engine's CUSUM EXHAUSTION triggers; the list's rows are an argument). Status: defined, built and tested in one pass (steps 1 to 3, the JUDGE lane, 5 Oct 2026); edition 3 tested by the lane FL (T2 07:54 UTC, runner job 5953 08:00 UTC: every test passed), registered by the lane P2B. Written from registers/BRIEF_COIN_V1.md, the keyed card COIN_METRICS_CARDS_V1.md (64de7cb05242a0be) lines 176 to 205 (C10, line 180; KEYED by the JUDGE, BOARD 5350), registers/SOURCE_SPEC_fire_list_V2.md, registers/SOURCE_SPEC_book_ticker_V2.md, registers/CARD_Y3_V1.md, registers/CARD_COIN_C1_V1.md and the example of A1. The definition is the keyed card's one-sentence DEFINITION; its code, stores and proofs are old and never a source. No measured number is written here: the scale is T6's.

## 1. Purpose and meaning

**What it is.** Inside a minute where several fires come, what the minute's first fire (the leader) has done by the moment a later fire (a follower) comes: the leader's price move from its fire second to the follower's, in points and in the leader's own dials, signed for the leader's side, its best and worst on the way, the seconds between, how many quotes of the leader came between, and whether the follower is on the leader's side. DEFINITION (keyed): "for a follower fire f at second t_f in a minute whose leader (M4's m4_leader, the first fire of the minute, t_l < t_f) is another coin, the leader's mid at t_f minus its mid at t_l (the last quote at or before each second), in points and in the leader's own 2-hour dial (C1a), signed for the leader's side (+ = the leader's trade is in profit at the follower's second), with the leader's best and worst since t_l (mfe, mae), the seconds between, and whether the follower's side is the leader's."

**What it is used for.** Does a follower pay when the leader already runs, and does the last follower of a many-coin minute pay (the keyed card's Q6 hypotheses for the test bed): a follower reads how far the minute's move has already gone on the coin that started it.

**How to read it.**
- Points: 0.5 = the leader's mid is 0.5 percent above (S04) or, signed, in the leader's direction (S05) at the follower's second. In dials: the same over the leader's 2-hour dial. 0 is a value. Empty = not known; the reason says why. Never read empty as 0.
- LOW move_for (negative): the leader is already going against its side when the follower comes (the minute's move faded); HIGH: the leader runs.
- S11 known: 1 when the leader's move is read, else 0, and S12 says why not: LEADER (the fire is the first of its minute, alone or at the leader's own second), OWN_COIN_LED (the leader is the follower's coin), UNDER_QUOTE_MIN (under 1 s after the leader), LIST_SILENT or NO_FILE (the list not seen), BOOK_HOLE or NO_FILE (no top of the leader at one of the two seconds).
- The side is the trigger's (up = LONG, down = SHORT, as the reader writes it; OPEN-2): for an EXHAUSTION leader, which our trade fades, the fade's profit is minus move_for.
- The followers are the engine's recorded CUSUM EXHAUSTION triggers (the owner's ruling: 213 on 17 Sep, every window kept and tagged by its fid); the replay is never read. Two fires of one coin at the same microsecond (17 Sep: FIL CUSUM_W30 and CUSUM_W40 at 1789659455.83) are two followers and two rows, both kept (the owner's ruling 17, 5 Oct 2026).
- The minute's first fire is its own leader: it reads empty LEADER, so the leader copies at a minute's first fire are mostly empty (the owner's ruling 15, 5 Oct 2026: rule 4 kept as written). A minute whose first second holds several coins takes the first coin in alphabetical order as its leader (OPEN-1).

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

**The scale and the limits** (T6, from runner job 5953 on 17 Sep 2026; counts only). The engine's list: 213 follower fires, 3,834 rows; S12 KNOWN 45, LEADER 154, OWN_COIN_LED 8, NO_FILE 6 (a leader with no book_ticker file); no UNDER_QUOTE_MIN. The positions beside: 109 fires, 1,962 rows; S12 KNOWN 15, LEADER 54, OWN_COIN_LED 33, UNDER_QUOTE_MIN 7. Most followers are the first fire of their minute (LEADER, rule 4, the owner's ruling 15).

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | From | Days |
|---|---|---|
| the follower fires | the fire list through prod_reader_fire_list_v1.py (the owner's ruling): 'engine' (the default and the value: its CUSUM, CUSUM_W30 and CUSUM_W40 rows of mode EXHAUSTION) or 'positions' (beside, switched off: the record's positions, each at its card's t, its side its card's fire_dir); the replay is never read (the kind 'replay' is refused); passed as inputs["FIRES"] = the reader's pack of D | D |
| the minute's leader | Y3 other_fires edition 2, by Y3's own code: prod_Y3_v2.FireList on the engine's list (its CUSUM EXHAUSTION rows; every row with a time keeps the list seen, G = 739 s), for the engine's followers and the positions alike, its window, seen, nofile and flags (Y3's rules 1, 8, 9, 13 to 15); passed as inputs["Y3_LIST"], else built through the reader | D and D-1 (the seen rule) |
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
| max_staleness | 30 s for S04 to S09 (the book's normal gap); the engine list's normal gap, 739 s, for the others |
| stale | true when the value is empty because the list or the book went silent (LIST_SILENT, BOOK_HOLE) |
| empty_reason | none, or the reason |

- Beside, switched off: S04 to S09 on the leader's quotes file and its quotes dial, '<S>.quotes_off' (V-QUOTES). Not produced: the keyed card's STRICT reading (a quote stamped at t_f never read), which the readers' in_force rule replaces (OPEN-5); the side of our trade (OPEN-2 B).
- Empty reasons: NO_FILE, LIST_SILENT, LEADER, OWN_COIN_LED, UNDER_QUOTE_MIN, BOOK_HOLE, NO_ROSTER, SHORT_WINDOW, ZERO_RANGE.
- Flags: DUPLICATE_ROW, SKIPPED_BAD_ROW.

NO_FILE, LIST_SILENT and DUPLICATE_ROW pass through from Y3's list (Y3's BAD_INPUT passes the same way; no bad list row is plantable here and none was seen on the 6 scanned days, spec F2), NO_FILE, BOOK_HOLE and SKIPPED_BAD_ROW from the book (C13's meaning), NO_ROSTER, SHORT_WINDOW and ZERO_RANGE from COIN_C1's dial (NO_ROSTER: the leader is off the roster, so it has no dial). LEADER, OWN_COIN_LED and UNDER_QUOTE_MIN are new: the keyed card's own words for a fire with no other coin's leader before it.

- **The built day (FID, rule 16)**: l0b(out, pk, 'engine') gives the rows the l0b driver writes: each follower fire's row (keyed by fid) to its coin by followers(pk), as_of checked equal to the fire's t, the flags with fid=<fid> after them. Every row of a fire carries 'fid=<fid>' after its flags; the fid is the row's key, not a code of its value, so the reasons and flags lines of this part are unchanged.

## 3. Where the information comes from, and how it is processed

**Source.** The fire list (SOURCE_SPEC_fire_list_V2: the engine's layer2_fires_<D>.jsonl, its CUSUM EXHAUSTION rows the fires, F1 and F8; 16 Sep silent until 10:50:27, an outage, F6; BTC never fed to the engine, F7; the record's positions beside; the replay never read; a trigger is known at its t, spec A1; dir is the trigger's side), read through prod_reader_fire_list_v1.py and, for the leader, through Y3's FireList; the leader's book_ticker rows (SOURCE_SPEC_book_ticker_V2: one row a change of the best bid and ask, a state from its stamp to the next row) through prod_reader_book_ticker_v2.py; COIN_C1's dial.

**Processing.** Each line is a requirement; its ruling is in brackets.
1. The followers: every fire of the list on D: the engine's rows with a valid t, neither bad nor repeated, of the three CUSUM types (CUSUM, CUSUM_W30, CUSUM_W40, each window kept and tagged by its fid) and of mode EXHAUSTION (an IGNITION or V2 row is no fire); beside, switched off, the positions with no bad and no repeated card, each at its card's t (spec OPEN-2 A), its side its card's fire_dir; the replay is never read: the kind 'replay' is refused [the owner's ruling, 5 Oct 2026, 04:40 UTC; Y3 rule 1, edition 2].
2. The leader's list is Y3's edition 2 (prod_Y3_v2.FireList): the engine's CUSUM EXHAUSTION rows, for the engine's followers and for the positions alike; every engine row with a time (IGNITION and V2 too) keeps the list seen [the owner's ruling; OPEN-3 settled: the engine, the positions' own engine].
3. The span of a follower at t_f is [the start of t_f's UTC minute, t_f]. NO_FILE (not stale) when a day the span reads has no list file; LIST_SILENT (stale) unless the list was seen at every moment of the span (a row within the engine's normal gap, 739 s) [Y3 rules 13 and 14, the span of S08 to S11].
4. The leader: the first fire of Y3's list stamped in [the start of t_f's minute, t_f) (the follower's own second left out); none: the follower is LEADER [Y3 rule 8; the keyed card: t_l < t_f; the owner's ruling 15, 5 Oct 2026: rule 4 kept as written, the minute's first fire is its own leader]. Fires at the first second of several coins: the first coin in alphabetical order (Y3's S15 order) [OPEN-1 A]; its side the dir of that coin's first row at t_l in the list.
5. OWN_COIN_LED when the leader's coin is the follower's; UNDER_QUOTE_MIN when t_f - t_l is under 1 s [the keyed card: QUOTE_MIN 1 second].
6. S01 the leader's coin, S02 its side (LONG up, SHORT down), S03 t_f - t_l (seconds, exact), S10 1 when the follower's side is the leader's, else 0: a value whenever a leader exists (rule 4), even OWN_COIN_LED or UNDER_QUOTE_MIN; else empty with rule 3's or LEADER.
7. The leader's top at a moment u: the last good row of its book_ticker file, in file order, stamped by u and received by u (the readers' in_force rule); D-1's file when no row of D stands; NO_FILE when the file is missing; BOOK_HOLE (stale) when no row stands or the row in force was stamped more than 30 s before u; SKIPPED_BAD_ROW:<leader> when a bad row stamped and received by u comes after it [C13 rules 9 to 12, the JUDGE's ruling: book_ticker the top; OPEN-5].
8. S04 = 100 x (mid_1 / mid_0 - 1), mid_0 the mid in force at t_l, mid_1 at t_f; S05 = S04 x (+1 LONG, -1 SHORT of the leader); exact, rounded once to 6 decimals, half up. Empty with rules 3 to 5 first (LEADER, OWN_COIN_LED, UNDER_QUOTE_MIN), then the top at t_l, then at t_f (rule 7) [the keyed card; COIN_C1 OPEN-3].
9. The way: the rows in force at some moment of (t_l, t_f]: each row that comes into force there. S09 counts those that come into force in (t_l, t_f) (the open span); S07 and S08 are the largest and the smallest S05 over mid_0 and the mids of the way (so S07 is 0 or more, S08 0 or less) [the keyed card: n the quotes in (t_l, t_f); mfe and mae the best and worst since t_l].
10. S06 = S05 (exact) over the leader's dial: COIN_C1's S01 at the minute end at or before t_l, as published; rounded once. Empty with S05's reason first, then the dial's (NO_ROSTER when the leader is off the roster, SHORT_WINDOW, BOOK_HOLE, NO_FILE), ZERO_RANGE when the dial is 0 [the keyed card: the leader's c1_dial_2h of the minute before t_l, signed for the leader's side].
11. S11 is 1 when S04 has a value, else 0; S12 is KNOWN, or S04's reason [the keyed card's c10_known and its edition 2 reason per row].
12. known_at as the stamps table; stale only with LIST_SILENT and BOOK_HOLE. Flags: the list's flags over the span (Y3 rule 15: DUPLICATE_ROW:<coin>, BAD_INPUT:<coin>) on every value, and SKIPPED_BAD_ROW:<leader> from rule 7 at t_l or t_f on S04 to S09; an empty value carries none [A1 rule 10, O8].
13. day(D): one row per follower fire (rule 1), keyed by its fid (pid for a position), as_of its t; two fires of one coin at the same microsecond are two follower fires and give two rows, both kept (17 Sep: FIL CUSUM_W30 and CUSUM_W40 at 1789659455.83) [the owner's ruling 17, 5 Oct 2026; case E33]; at(e, coin, side): the same rules for a fire (coin, side) at e [STEP2_BUILD_SKILL_V2].
14. Beside, switched off: rules 7 to 10 on the quotes file and COIN_C1's S01.quotes_off, '<S>.quotes_off' [the JUDGE's ruling: quotes beside].
15. A changed file stops the run (REFUSED) and nothing is written [A1 rule 15].

**OPEN choices** (the recommended one first, applied; the JUDGE rules in this lane):
- OPEN-1 Coins tied at the leader's second (the replay's grid puts many fires at :00, :20, :30, :40). A (applied): the first coin in alphabetical order, the order Y3's S15 names them in and the record's pid order (second, coin, side), which the keyed card's M4 rule breaks ties by. B: empty LEADER_TIE: no single leader.
- OPEN-2 The side. A (applied): the trigger's side as the list writes it (dir; a position's fire_dir), the side Y3 reads; + = the leader's price went its trigger's way. B: our trade's side (an EXHAUSTION trigger is faded, spec Q-L1), which is what the definition's "the leader's trade is in profit" means for a fade; an IGNITION trigger is never traded in the record (every position of 16 Sep, 17 Sep and 19 Aug is a fade).
- OPEN-3 The leader of a position. Settled by the owner's ruling (the replay is never read): the engine's CUSUM EXHAUSTION rows, Y3 edition 2's list; edition 2's A (the replayed triggers) is gone.
- OPEN-4 A position known at. A (applied): its card's t (the entry, the engine's own act). B: its card's resolved_t (spec F4: the row is written then), which leaves almost no follower a known leader.
- OPEN-5 A quote stamped exactly at the follower's second. A (applied): the readers' in_force rule (stamped by t_f and received by t_f: read). B: the keyed card's STRICT (a stamp at t_f is never read). They differ only for a row received at its own stamp.

16. **The fire id form** (FID): flags carries fid=<fid> of the row's fire: every row of the built day that belongs to a fire carries 'fid=<fid>' after any flag already there, comma joined (l0b_fire_form_v1.join), an empty row too (the row's key, not a word about its value), exactly one per row; the fid exactly as prod_reader_fire_list_v1.py writes it (the engine log's fid: <COIN>_<whole second>, with _w30 or _w40 for CUSUM_W30 and CUSUM_W40); a reader keys a fire row by (name, coin, as_of_us, fid). The fire is the follower fire the row is keyed by (rule 13); two fires of one coin at one microsecond are two rows (rule 13, ruling 17), now told apart. [the JUDGE's fire id form for every package, 5 Oct 2026, board item 1g; the owner's ruling 17 (both rows kept) now for every producer; DRAFT_UI_INTERFACE_V1_50_RIDER8_FIRE_ID.md]

## 4. Edge cases

Each case is a small planted input and its exact answer, in the grammar of code/plant_CO1_v1.py (the reading code/oracle_COIN_C10_v2.py builds the same rows through oracle_COIN_C1_v1.py, apart from the planter). Day D = 2026-08-21, m = 12:00, roster AAA, BBB and CCC; t in seconds from m; a fire is in the engine's list, base stream (CUSUM), EXHAUSTION, up, unless said (fire:<id>:<COIN>:<t>:<dir>:EXH:base:E); the answer is for the follower BBB at its fire second (the case's at), from day() when its fire is planted, from at() otherwise (a coin written BBB:up). BBB reads the engine's list (the default), BBB@P the positions. The background of every roster coin: a book_ticker row every whole second of D-1 and D at mid 100, received 2 ms late (so the row in force at a whole second t is the one stamped at t - 1 s); the list fillers of plant_Y_v1 keep the lists seen (the engine's: a V2 row of ZZZ every 739 s, no fire); no close is planted, so a leader's dial is 0 (S06 empty ZERO_RANGE) unless said.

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
| E1 | a changed file | the engine file of D changed after the expected list | every setting REFUSED |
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
| E18 | no list file | no engine file of D; at() for BBB up at +20 | S01, S04 empty NO_FILE; S11 0, S12 NO_FILE |
| E19 | a V2 row is no leader | AAA at +5, BBB at +20, a V2 row of CCC at +3; AAA at 101 from +5 | S01 AAA (the V2 row is no fire), S04 1, S09 15, S11 1 |
| E20 | a position follower | AAA at +5 (the engine's EXHAUSTION row); a position of BBB at +20 trading LONG (fire_dir SHORT); AAA at 101 from +5 | BBB@P: S01 AAA, S04 1, S10 0 |
| E21 | quotes beside | AAA's quotes files; a quotes row of AAA at +19.5 at 102 | S04 0; quotes beside: S04 2, S05 2 |
| E22 | half up | AAA at 160 from -10 s, 160.00002 from +10 s | S04 0.000013, S05 0.000013 |
| E23 | a full day | the fillers alone (the engine's V2 rows of ZZZ) | 0 rows of each setting for ZZZ: a V2 row is no fire |
| E24 | a repeated fire | AAA's fire at +5 written twice | BBB's values flagged DUPLICATE_ROW:AAA (S01 AAA, S04 1, S12 KNOWN) |
| E25 | a bad book row | a crossed AAA row at +19.5 | S04 0, S09 15, flagged SKIPPED_BAD_ROW:AAA; S01 no flag |
| E26 | the dial short | m = 00:30, AAA's book_ticker file of D-1 missing, AAA at 101 from +5 | S04 1; S06 empty SHORT_WINDOW |
| E27 | an IGNITION row is no follower | AAA at +5, BBB IGNITION at +20; AAA at 101 from +5 | 0 rows for BBB |
| E28 | an IGNITION row is no leader | CCC IGNITION at +2, AAA at +5, BBB at +20; AAA at 101 from +5 | S01 AAA, S03 15, S04 1 (with the IGNITION row CCC would lead at +2) |
| E29 | an EXHAUSTION row of each window | AAA at +5 (CUSUM), +25 (CUSUM_W30), +45 (CUSUM_W40) | 3 rows for AAA |
| E30 | a W40 leader, a W30 follower | AAA at +5 (CUSUM_W40), BBB at +20 (CUSUM_W30); AAA at 101 from +5 | S01 AAA, S03 15, S04 1, S11 1 |
| E31 | the 16 Sep silence (spec F6) | m = 10:50; no engine row from 00:00 to 10:50:27; AAA at +27 (10:50:27), BBB at +40 | S01, S04 empty LIST_SILENT, stale; S11 0, S12 LIST_SILENT |
| E32 | a replayed EXHAUSTION trigger is no leader | AAA EXHAUSTION at +5 in the replay, BBB at +20 in the engine's list | S01 empty LEADER; S11 0, S12 LEADER (the replay is never read) |
| E33 | two fires of one coin at the same microsecond (the owner's ruling 17) | AAA at +5 (CUSUM); BBB at +20 twice, CUSUM_W30 and CUSUM_W40 at the same microsecond; AAA at 101 from +5 | 2 rows for BBB, both kept, each S03 15, S04 1, S11 1 (the same leader AAA) |


The fire id form (FID):

| case | edge | planted | expected |
|---|---|---|---|
| E34 | two fires of one coin at one second and microsecond (CUSUM_W30 and CUSUM_W40) | roster:AAA,BBB,CCC; fire:f1:AAA:5:up:EXH:base:E; fire:f2:BBB:20.94:up:EXH:w30:E; fire:f3:BBB:20.94:up:EXH:w40:E; bookmid:AAA:5:30:101 | S12 rows=2 at BBB, m + 20.94 s (KNOWN twice); fid=BBB_1787313620_w30 and fid=BBB_1787313620_w40, every other column equal |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case of registers/EDGES_COIN_C10_V3.tsv (36; edition 3's run: EDGES_COIN_C10_V2.tsv, 35) planted as real files (code/plant_CO1_v1.py, a new folder per run on the SSD: ${DATA_DRIVE}/judge_scratch/plants_COIN_C10_r3 for edition 4, plants_COIN_C10_r2 for job 5953), run through prod_COIN_C10_v2.py, which calls the fire list reader, Y3's FireList, C13 and COIN_C1 and the book_ticker reader on the plant: day() for a planted follower, at() for a moment (code/prove_COIN_C10_v2.py) | every setting the case is about gives its exact answer, flags, stated stamps and stated variants; a changed file stops the run |
| T2 Two readings | each case through code/oracle_COIN_C10_v2.py (from this card): edges_check_v14.py --producer COIN_C10 --tag COIN_C10 --card ../registers/CARD_COIN_C10_V4.md --selftest | ALL EXPECTATIONS HOLD and EDGES COIN_C10: ... PASS |
| Breaks | one rule changed in memory (the leader's second counted, the tie by the file order, QUOTE_MIN, the book received-by rule, the open count, an IGNITION row taken as a follower, the leader from every CUSUM row of any mode), over the T1 plants | every break fails |
| T3 Real day | 20260917 on the runner: every fire of the engine's list (the value) and of the positions (beside) | every value equals the independent reading run on the day's rows (oracle_COIN_C10_v2.py: plain loops over the list rows and each leader's book rows); the leader also equals Y3 edition 2's day rows at every engine fire; every difference explained |
| T4 Stamps and empties | every value of the day | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | day() of 20260917, the engine's list, twice | the same hash |
| T6 Levels | from T3 | the scale written into part 1 (a later edition, the fires baseline the keyed card names) |

**Results of edition 4** (the JUDGE lane P2B, 5 Oct 2026; the same producer, reading, prover and planter as job 5953: prod_COIN_C10_v2.py 0cd515c49a3d1b0a, oracle_COIN_C10_v2.py 3beea08d9cac9765, prove_COIN_C10_v2.py 915349e4bfccfc0a, plant_CO1_v1.py f6d03c355c13d408; the cases registers/EDGES_COIN_C10_V3.tsv d129f9832c20770d, 36; runner job 6003, 09:39:13Z to 09:42:44Z, 212 s, rc 0; log ${DATA_DRIVE}/judge_scratch/work_P2B/JOB6003.log):

| Test | Result |
|---|---|
| T2 | edges_check_v14.py (e19171305bb52189) --producer COIN_C10 --tag COIN_C10 --card ../registers/CARD_COIN_C10_V4.md --selftest with oracle_COIN_C10_v2.py, EDGES_COIN_C10_V3.tsv, SETTINGS_COIN_C10_V1.tsv e39ce60fdb8ea7ba: the 8 planted faults each caught, SELFTEST: ALL EXPECTATIONS HOLD; EDGES COIN_C10: 36 cases, 12 settings: PASS |
| T1 | T1 COIN_C10: 36 cases planted (46.3 s, ${DATA_DRIVE}/judge_scratch/plants_COIN_C10_r3) and run through prod_COIN_C10_v2 (0cd515c49a3d1b0a) from EDGES_COIN_C10_V3.tsv: PASS (78.1 s); E33 (ruling 17) also through the producer in the workspace before the job: PASS |
| Breaks | the 7 of job 5953 over the 36 cases, each FAIL, caught: own_second 9 differences in 3 cases; tie_file_order 2 in 1; quote_min 5 in 1; book_stamped 46 in 19; n_closed 1 in 1; mode 3 in 1; leader_mode 3 in 1 |
| T3, T4, T5 | the producer is unchanged, so job 5953's results below stand: T3 17 Sep 0 differences (engine 213 fires, positions 109), T4 PASS, T5 bbb3a51581ee33fb twice |

**Results of edition 3** (what runner job 5953 ran: prod_COIN_C10_v2.py 0cd515c49a3d1b0a on prod_Y3_v2.py 82787e0d8a5d16d7; the reading oracle_COIN_C10_v2.py 3beea08d9cac9765; the prover prove_COIN_C10_v2.py 915349e4bfccfc0a; the planter plant_CO1_v1.py f6d03c355c13d408; the cases registers/EDGES_COIN_C10_V2.tsv d661f20739d17434, 35; the plants ${DATA_DRIVE}/judge_scratch/plants_COIN_C10_r2; the lane FL ran T2 at 07:54 UTC and runner job 5953 07:54:01Z to 08:00:19Z, 378 s, rc 0, peak RSS 12,249,661,440 bytes; log ${DATA_DRIVE}/judge_scratch/work_FL/JOB5953.log):

| Test | Result |
|---|---|
| T2 | edges_check_v14.py (e19171305bb52189) --producer COIN_C10 --tag COIN_C10 --card ../registers/CARD_COIN_C10_V3.md --selftest with oracle_COIN_C10_v2.py 3beea08d9cac9765, EDGES_COIN_C10_V2.tsv d661f20739d17434, SETTINGS_COIN_C10_V1.tsv e39ce60fdb8ea7ba: the 8 planted faults each caught, SELFTEST: ALL EXPECTATIONS HOLD; EDGES COIN_C10: 35 cases, 12 settings: PASS (0.6 s; on this text before this line was filled, the lane P2B, and on the draft _b, the lane FL 07:54 UTC) |
| T1 | T1 COIN_C10: 35 cases planted (16.7 s) and run through prod_COIN_C10_v2 (0cd515c49a3d1b0a) from EDGES_COIN_C10_V2.tsv: PASS (34.5 s), plants ${DATA_DRIVE}/judge_scratch/plants_COIN_C10_r2 |
| Breaks | 7, each FAIL, caught: own_second (rule 4) 9 differences in 3 cases (E7, E10, E32); tie_file_order (rule 4) 2 in 1 (E9); quote_min (rule 5, half a second) 5 in 1 (E5); book_stamped (rule 7) 45 in 18; n_closed (rule 9) 1 in 1 (E14); mode (rule 1, an IGNITION row as a follower) 3 in 1 (E27); leader_mode (rule 2, the leader from every CUSUM row of any mode) 3 in 1 (E28) |
| T3 | 20260917 (C13 of 16 and 17 Sep and COIN_C1 of 17 Sep in 127.4 s). The engine's list: 213 fires, 3,834 rows, day() 23.7 s with 8 workers; every setting and its quotes twin (18 series) against oracle_COIN_C10_v2.day_rows: 213 of 213 equal each, 0 differ; the leader against Y3 edition 2's day rows (S11 at the fire, S10 = S03, S15's first name = S01): 207 fires checked, 0 differ. The positions beside: 109 fires, 1,962 rows, 16.4 s; 18 series, 109 of 109 equal each, 0 differ. T3 PASS (0 differences) |
| T4 | 3,834 rows of the engine's list stamped, 0 faults; the stamper refused 2 of 2 planted faults: PASS |
| T5 | day() of the engine's list twice: bbb3a51581ee33fb and bbb3a51581ee33fb: SAME, PASS |
| T6 | the counts written into part 1 |

**Results of edition 2** (prod_COIN_C10_v1, kept as the record of edition 2; not this edition's tests) (the JUDGE lane, 5 Oct 2026; runner job 5063, 03:53:11Z to 04:00:35Z, 444 s, rc 0; log ${DATA_DRIVE}/judge_scratch/work_CO1/JOB5063.log):

| Test | Result |
|---|---|
| T2 | edges_check_v14.py --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES COIN_C10: 29 cases, 12 settings: PASS (0.5 s) |
| T1 | T1 COIN_C10: 29 cases planted (9.5 s) and run through prod_COIN_C10_v1 from EDGES_COIN_C10_V1.tsv: PASS (16.6 s) |
| Breaks | own_second (the follower's own second in the leader's window): FAIL, caught (7 differences in 2 cases); tie_file_order: caught (2 in 1, E9 CCC); quote_min (half a second): caught (5 in 1, E5); book_stamped (a row standing by its stamp alone): caught (43 in 16); n_closed (S09 over the closed span): caught (1 in 1, E14) |
| T3 | 20260917 (C13 of 16 and 17 Sep and COIN_C1 in 94.6 s). Positions: 109 fires, KNOWN 77, LEADER 21, OWN_COIN_LED 11. Engine: 2,385 fires, KNOWN 936, LEADER 1,196, OWN_COIN_LED 105, NO_FILE 148 (leaders ALGO, FET, OP, STX and TIA: engine coins off the roster, spec F7, with no book_ticker file on the drive). Replay: 3,460 fires, KNOWN 1,539, LEADER 1,817, OWN_COIN_LED 104. No UNDER_QUOTE_MIN on any list. Every setting and its quotes twin equal the reading (oracle_COIN_C10_v1.day_rows, plain loops) at every fire: 54 series, 0 differences. The replay's leader equals Y3's day rows at all 3,460 fires (S11 at the fire, S10 = S03, S15's first name = S01): 0 differ |
| T4 | 62,280 rows of the replay stamped, 0 faults; the stamper refused 2 of 2 planted faults: PASS |
| T5 | day() of the replay twice: 61b3c5a8e9908cde twice: SAME, PASS |
| day() timed | 8 workers on COIN_C1's rows: positions 1,962 rows in 17.5 s, engine 42,930 rows in 14.8 s, replay 62,280 rows in 33.5 s |

### FID, 5 Oct 2026: the tests of edition 5

| test | how | result |
|---|---|---|
| T2 | edges_check_v14 --producer COIN_C10 --tag COIN_C10 --card ../registers/CARD_COIN_C10_V5.md --selftest, job 6704 | in hb/FID.txt and the package return |
| T1 | work_FID/pair_fid_v4.py (4c3166c2f8672e38), job 6636: case E34 through prod_COIN_C10_v3 (P1 one fid per row, the planted fire's; P2 the two fires' rows equal but the fid; P3 the flags = join(the producer's flags, fid); P4 keys unique); the cases before E34: edition 2's T1 stands, day() and at() are its own function objects (identity printed True) | E34 PASS |
| breaks | job 6636: FB1 108 failures; FB2 72 failures; FB3 0 failures | FB1 CAUGHT, FB2 CAUGHT, FB3 NOT CAUGHT (FB3, the fid in place of the flags, is seen only where the case's rows carry a flag) |
| T3 20260917 | job 6643 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 3834 rows equal but the flag, the flags = join(old, fid); F2 every fid an engine CUSUM EXHAUSTION trigger of its coin, at or before its row; F3 keys unique; F4 1 pairs at one coin and microsecond | PASS |
| T3 20260720 | job 6644 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 2070 rows equal but the flag, the flags = join(old, fid); F2 every fid an engine CUSUM EXHAUSTION trigger of its coin, at or before its row; F3 keys unique; F4 3 pairs at one coin and microsecond | PASS |
| T4 20260917 | the workspace 14:33Z (work_FID/t4_fid_v1.py on the written day of the T3 job): every row through prod_stamper_v2 with this edition's producer files | 3834 rows stamped, 0 refused, 0 without a fid: PASS |
| T4 20260720 | the workspace 14:33Z (work_FID/t4_fid_v1.py on the written day of the T3 job): every row through prod_stamper_v2 with this edition's producer files | 2070 rows stamped, 0 refused, 0 without a fid: PASS |
| T5 20260917 | day() hash in job 6643, against the recorded T5 | bbb3a51581ee33fb EQUAL (recorded bbb3a51581ee33fb); the written text 2a434f3226cecead (the rebuild must give the same text) |
| T5 20260720 | day() hash in job 6644, against the recorded T5 | cc4fd48f84b1c7e1 NO_T5 (recorded None); the written text c0cb780c66a81b71 (the rebuild must give the same text) |
| scale (T6) | unchanged: part 1 of edition 4 | the values are edition 2's |

### ARC, 6 Oct 2026: the tests of edition 7 (code/prod_COIN_C10_v6.py 80ffb4d89b37914d: an import-only edition, THE FAST PATH of FOR ALL 21:41:50Z; logs and results in ${DATA_DRIVE}/judge_scratch/work_ARC/imf/JOB8647.log and R8647.tsv)

| test | how | result |
|---|---|---|
| T1, T2 | carried: the same rules, cases and reading as the edition in force (code/prod_COIN_C10_v3.py; only the import lines differ) | as the card above |
| day() byte-equal | job 8647 (exit 0, 406 s, 2 cores, peak 682 MB parent, 13,380 MB worker): C13 of D-1 and D, COIN_C1 and the roster computed in the job by each edition's own editions, then day(D, 'engine') of 20 and 21 Jul on the 37 coins (ROSTER_20260720 372bbe28c97e914b), the edition in force (prod_COIN_C10_v3 on C13 v1, COIN_C1 v1) against this edition: 2,070 and 1,800 rows and l0b() rows, 0 differ, manifests equal | SAME: PASS |
| T5 | job 8647: day() twice per day: cf6cb4e346856de3 and 10b41b2c81e3e929 both times | PASS |

INSTALL PASS COIN_C10 prod_COIN_C10_v6.py 80ffb4d89b37914d IMPORT FAST PATH PASS jobs 8647

INSTALL PASS COIN_C10 prod_COIN_C10_v6.py 80ffb4d89b37914d IMPORT FAST PATH PASS jobs 8647,8942

INSTALL PASS COIN_C10 prod_COIN_C10_v7.py ba23ebfa92de3168 IMPORT FAST PATH PASS jobs 8647,8942,9085

INSTALL PASS COIN_C10 prod_COIN_C10_v7.py ba23ebfa92de3168 IMPORT FAST PATH PASS jobs 9129
