# COIN_C5 coin_history: the card (edition 5)

Edition 5 (CLK for the JUDGE, 6 Oct 2026 22:4xZ, board cf) = edition 4 (CARD_COIN_C5_V4.md) with one rule, 22, the position id form, and Y1 through the loader (FOR CLK 21:44:51Z (a)); the producer is code/prod_COIN_C5_v4.py (edition 3's prod_COIN_C5_v3.py and its wrapped prod_COIN_C5_v2.py written out whole with the two changes). Nothing else changed.

**Edition 4 (FID, the JUDGE lane, 5 Oct 2026, package FID, board item 1g)** = CARD_COIN_C5_V3.md (8aa5d837eba9285f) plus THE FIRE ID FORM, nothing else changed: rule 21 (part 3), the built day's rows (part 2), case E29 (part 4), the tests of this edition (part 5, at the end). Producer: code/prod_COIN_C5_v3.py (749a9a927cc05f7d) = code/prod_COIN_C5_v2.py (2044fcbeac4acde3) imported whole and checked by its sha16 at import (every value, row, call and stamp of that edition unchanged), plus l0b(out, fires); the form's one helper code/l0b_fire_form_v1.py (ddabd763d8519738). Settings registers/SETTINGS_COIN_C5_V1.tsv and the reading code/oracle_COIN_C5_v2.py unchanged (the new case is a structure case: its exact flags are checked by T1).


**Edition 3 (the JUDGE lane P2B, 5 Oct 2026)** = edition 2 (CARD_COIN_C5_V2.md dbb938552f94bdc8) on the owner's fire-list ruling (5 Oct 2026, 04:40 UTC; OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100, ruling 1 A): the fires are the ENGINE'S RECORDED CUSUM EXHAUSTION TRIGGERS (E:<fid>, the value; 213 on 17 Sep, 115 on 20 Jul), the positions it booked beside, switched off (P:<pid>, '<setting>.positions_off'); the replay is a separate run later and is never read. Built on Y1 edition 2 (code/prod_Y1_v2.py 3f786fafa094e138, registers/CARD_Y1_V4.md), its fires() (the engine list) and positions(). Changed: part 1 (inputs, reading, the scale), part 2 (inputs, outputs, the variants), part 3 (rules 1, 8, 9, 16, 18 and the new rule 20; O1; the new O8), part 4 (the lists E and P; N1c, N5c, E10, E19 moved from the replay to the engine list; the at() cases of the positions marked; the minute variants of the positions removed; E19a and E22 to E28 new), part 5. The producer code/prod_COIN_C5_v2.py, the reading code/oracle_COIN_C5_v2.py, the cases registers/EDGES_COIN_C5_V2.tsv, the prover code/prove_COIN_C5_v2.py; the settings registers/SETTINGS_COIN_C5_V1.tsv unchanged. The meaning on the engine list: a trigger has no card, so the card numbers (S03, S06, S07, S14 to S17) are empty NO_CARD on the value, as on edition 2's replayed list; the positions beside carry them (O8).

Edition 2 = edition 1 (CARD_COIN_C5_V1.md dafb60afcc42cf09) with the test results: part 1 the scale (T6), part 5b every test line. No rule changed; the producer is prod_COIN_C5_v1.py, the reading oracle_COIN_C5_v1.py.

Producer COIN_C5 (class 'coin register', REST_CLASSES_V1.tsv e4721f099c15a968): 18 metrics in 18 settings, and 9 of them at the fire (the '_f' metrics: the same producer's at(e)). Built on Y1 fire_outcome edition 2 (code/prod_Y1_v2.py, registers/CARD_Y1_V4.md, the engine list; edition 1 was code/prod_Y1_v1.py; its tests ended with every test passed, job 5046 T3 ALL EQUAL, $HOME/work_F/progress.txt 03:04:28) and the fire list (code/prod_reader_fire_list_v1.py, spec registers/SOURCE_SPEC_fire_list_V2.md) through Y1 edition 2's own fire rules (prod_Y1_v2.fires: the engine's CUSUM EXHAUSTION triggers; prod_Y1_v2.positions: the positions, beside). Status: defined, built and tested in one pass (steps 1 to 3, the JUDGE lane, agent CO2b, 5 Oct 2026). Written from registers/BRIEF_COIN_V1.md, the keyed card C5 of coin1_20261002/COIN_METRICS_CARDS_V1.md (64de7cb05242a0be, lines 138 to 175, KEYED 5350: its one-sentence DEFINITION, its computation and fixture), CARD_Y1_V2.md and A1's example. The cards' code (c5_coin_history_v1/v2.py), stores and proofs are not a source. No measured number is written here: the scale is T6's.

## 1. Purpose and meaning

**What it is.** For one fire of one coin, at the fire's second t: the coin's own history as known at t. The definition (the keyed card): the coin's own last fire (every fire of the same coin before t, over 00:00 of D-1 to t) and what was KNOWN of it at t: its reference net only when its grade has been written by t (else not known), the same for reached_06 and stop_touched_3pct; the count of the coin's own fires since 00:00 of t's day and in the last 4 hours; the coin's own book under the reference plan: fires whose card is not yet written at t (OPEN) and fires whose card is written by t (RESOLVED), with the resolved net sum and win share. Edition 2 of the keyed card counts every fire of the list, graded or not, with the ungraded ones named (c5_last_ungraded, c5_ungraded_own_n). The grades are Y1's: the reference net is the position's card (Y1 S16, known at the card's resolved_t), reached_06 and stop_touched_3pct are Y1 S12 and S14 (known at t0 + 240 minutes).

**What it is used for.** Did this coin just fire, and did its last fire pay. The test bed's hypotheses (the keyed card, Q7): does a coin whose last fire paid pay again; does a coin with two open own fires pay the third. No rule reads it yet.

**How to read it.**
- since_last_s low (a minute or less): the coin fired again at once; empty FIRST_TODAY: no own fire of the same list since 00:00 of D-1.
- last_net_pp: the last own fire's card net (percent, net of the card's fee), a value only when its card was written by t; empty NOT_KNOWN when it was not (the most common case inside 2 hours), NO_CARD on the engine list, the value (a trigger has no card): the positions beside carry it.
- last_known 1: the last own fire's net is known at t; 0: not yet. The words beside the three flags (KNOWN or UNKNOWN, TRUNCATED or WHOLE, UNGRADED or GRADED) say the same in a word.
- fires_today_n, fires_4h_n: counts, 0 is a value (no own fire), never empty for that.
- open_own_n, res_own_n, res_own_net_pp, res_own_win_share: the coin's own book on the positions list (beside, '<S>.positions_off'); empty NO_CARD on the engine list.
- Every value is as of the fire's second: never a grade written after t (the as-of law of the keyed card, read on Y1's known_at).
- It is thin: the engine's triggers are 213 on 17 Sep and 115 on 20 Jul; the positions 109 and 48 (spec F1, F7).

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)







**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.** Every setting is a fire's (scope: one fire of one list, its coin, at its second t); the '_f' twin of a metric is the same setting read at a moment e (at(e), rule 18). The grades are Y1's settings: S16 (the card's net_pct, known at the card's resolved_t), S12 (reached +0.6 in 240 minutes) and S14 (touched -3), both known at t0 + 240 minutes, S22 (the entry mid, known at t0), S15's row (the fire's t0).

| Setting | Given | Reads | Metrics |
|---|---|---|---|
| S01 | seconds since the last own fire | the own fires | c5_since_last_s, c5_since_last_s_f |
| S02 | the last own fire's side, LONG or SHORT | the last own fire | c5_last_side |
| S03 | the last own fire's card net, when known at t | its Y1 S16 | c5_last_net_pp, c5_last_net_pp_f |
| S04 | the last own fire's reached_06, when known at t | its Y1 S12 | c5_last_reached_06 |
| S05 | the last own fire's stop_touched_3pct, when known at t | its Y1 S14 | c5_last_stopped |
| S06 | 1 when S03 is known, 0 when not yet | its Y1 S16 | c5_last_known |
| S07 | the word of S06: KNOWN or UNKNOWN | S06 | c5_last_known_w |
| S08 | 1 when the last own fire's grade was cut at midnight, else 0 | Y1's rule | c5_last_truncated |
| S09 | the word of S08: TRUNCATED or WHOLE | S08 | c5_last_truncated_w |
| S10 | 1 when the last own fire has no entry price (never graded), else 0 | its Y1 S22 | c5_last_ungraded |
| S11 | the word of S10: UNGRADED or GRADED | S10 | c5_last_ungraded_w |
| S12 | own fires since 00:00 of t's day | the own fires | c5_fires_today_n, c5_fires_today_n_f |
| S13 | own fires in the last 4 hours (14,400 s) | the own fires | c5_fires_4h_n, c5_fires_4h_n_f |
| S14 | own fires OPEN at t (card not yet written) | their Y1 S16 | c5_open_own_n, c5_open_own_n_f |
| S15 | own fires RESOLVED by t (card written) | their Y1 S16 | c5_res_own_n, c5_res_own_n_f |
| S16 | the sum of the RESOLVED nets | their Y1 S16 | c5_res_own_net_pp, c5_res_own_net_pp_f |
| S17 | the share of RESOLVED with net above 0, 4 decimals | their Y1 S16 | c5_res_own_win_share, c5_res_own_win_share_f |
| S18 | own fires with no entry price | their Y1 S22 | c5_ungraded_own_n, c5_ungraded_own_n_f |

Every metric of the brief is in exactly one setting (18, and the 9 '_f' twins). The keyed card's FIRES baseline and fifths are not this producer's (LEVELS's).

**The scale and the limits** (T6 of edition 3, runner job 5992 on 17 Sep 2026; Y1 edition 2's rows and the fires of 16 and 17 Sep: 271 engine fires and 117 positions on 16 Sep, 213 and 109 on 17 Sep):
- The engine list (the value): 213 fires; none FIRST_TODAY (every coin that fires on 17 Sep fired on the engine list since 00:00 of 16 Sep); the card numbers S03, S06, S07, S14 to S17 empty NO_CARD at all 213 (a trigger has no card, O8); reached_06 of the last own fire (S04) a value at 48, NOT_KNOWN at 161 (240 minutes must pass), NO_FILE at 4; since_last_s, the middle: 2,217.34 s; own fires today before the fire, the middle 3, the largest 15.
- The positions (beside): 109 fires; none FIRST_TODAY; the last own card known at 74, not yet at 35 (as edition 2 measured); S04 a value at 42, NOT_KNOWN at 63, NO_FILE at 4; since_last_s, the middle: 11,209.8 s; own fires today, the middle 1, the largest 6.
- The minute rule beside (S04, S05 of the value) changes no value on 17 Sep.

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | What is read | Through | Days |
|---|---|---|---|
| the fires | (who, coin, t0, side) of every fire: E every engine CUSUM EXHAUSTION trigger neither bad nor repeated (the value), then P every position whose representing card is good (beside), in Y1 edition 2's order (the engine list in file order, then the positions in file order) | prod_Y1_v2.fires() and prod_Y1_v2.positions() on prod_reader_fire_list_v1.FireListReader (Y1 edition 2 rules 1, 2 and 22) | D-1 and D |
| Y1 fire_outcome | S12, S14, S16, S22 of every fire: value, reason, known_at (as_of = known_at, Y1 rule 18), keyed by who: the engine fires under the setting's name, the positions under '<S>.positions_off' | prod_Y1_v2.day() (its rows as an argument) | D-1 and D |
| the moment e | given by the caller (at(e)) | | |

A producer built on others takes their rows as arguments: day(D, inputs=None) and at(e, coin, lst='P', inputs=None), inputs = {'Y1': {d: (rows, manifest)}, 'FIRES': {d: (fires, manifest)}} for d = D-1 and D; an input not given is computed by calling its producer (Y1.day, Y1.fires and Y1.positions).

**Outputs.** day(D): one row per engine fire of D under the setting's name, keyed by Y1's who (E:<fid>), as_of the fire's t0; beside, one row per position of D under '<setting>.positions_off' (P:<pid>). at(e, coin, lst): the row of each setting for a fire of the coin on the list (E, the default, or P with the names '<setting>.positions_off') at the moment e. S01 seconds, exact (the microseconds of the stamps over 10^6, never rounded); S02 a word; S03 the card's net as written (percent, 3 decimals); S04, S05, S06, S08, S10 0 or 1; S07, S09, S11 a word; S12 to S15 and S18 counts; S16 an exact sum of nets; S17 a share rounded once to 4 decimals, half up. Or empty with its reason. With every value, the 8 stamps:

| Stamp | Content |
|---|---|
| producer | COIN_C5 and Y1, the fire list reader, Y1's book readers and the stamper, each with sha16 |
| source | the inputs' manifests (every file with its sha16), by name and sha16 |
| as_of | t: the fire's t0 (day()), the moment e (at()) |
| known_at | t: every value is a function of the moment t (since_last, the counts, what is known by t), made from Y1 rows known at or before t |
| age_at_entry | at(e): 0 |
| max_staleness | 0 s: read at the fire's own second |
| stale | false: no reason here is a feed going quiet (Y1's NO_TOP of a last fire is that fire's, long before t) |
| empty_reason | none, or the reason |

- Beside, switched off: '<setting>.minute_rule_off' (V-MINUTE; S04 and S05 of the value, the only settings the rule can change on the engine list, whose card numbers are NO_CARD): the keyed card's knowledge rule, a Y1 row known when the minute of its known_at is at or before the minute of t (OPEN O2 B); '<setting>.positions_off' (V-POSITIONS; every setting): the positions, by the value's rules (rule 20).
- Empty reasons: FIRST_TODAY, NOT_KNOWN, NO_CARD, NO_TOP, NO_FILE, NONE_RESOLVED, NO_INPUT
- Flags: none

FIRST_TODAY is the keyed card's name for no own fire in the window (FIRST-TODAY, written with the underscore). NOT_KNOWN: the last own fire's grade not yet written at t (the keyed card's NaN with last_known 0). NO_CARD, NO_TOP and NO_FILE are Y1's, passed through from the last own fire's row when it is known at t. NONE_RESOLVED: no own fire resolved by t (the keyed card's NaN of the win share). NO_INPUT is Y2's name: a day of Y1's rows not handed in.

- **The built day (FID, rule 21)**: l0b(out, fires) gives the rows the l0b driver writes: an engine fire's row (who E:<fid>) to its coin with fid=<fid> after its flags; a position's row ('<S>.positions_off', who P:<pid>) to its coin unchanged, no fid (a booked position is no fire: ruling 1; its key (name, coin, as_of_us) is unique). Every row of a fire carries 'fid=<fid>' after its flags; the fid is the row's key, not a code of its value, so the reasons and flags lines of this part are unchanged.

## 3. Where the information comes from, and how it is processed

**Source.** Y1 edition 2's day rows of D-1 and D (S12, S14, S16, S22 and their '.positions_off' rows; Y1 reads the fire list and the book through their proven readers and checks every file's sha16) and the fires of D-1 and D by Y1 edition 2's own rules (prod_Y1_v2.fires and prod_Y1_v2.positions on the fire list reader), never the old record (FIRE_GRADINGS, COIN_FIRES) or the keyed card's code.

**Processing.** Each line is a requirement; its ruling is in brackets. t is a fire's moment in microseconds; "the minute of u" is floor(u / 60 s).
1. The fires: Y1 edition 2's (CARD_Y1_V4 rules 1, 2 and 22): E, every engine CUSUM EXHAUSTION trigger (CUSUM, CUSUM_W30, CUSUM_W40, each window its own fid) neither bad nor repeated, the value; P, every position of the day whose representing card is good, beside; each with who, coin, t0 and our side (E the fade, P its trade_dir), in Y1 edition 2's order (the engine list, then the positions). The replay is never read. [the owner's ruling, 5 Oct 2026, 04:40 UTC, and ruling 1 A: the engine's recorded triggers, the positions beside; spec OPEN-1 A: both lists, each tagged]
2. The days read: D-1 and D. A day of Y1's rows or fires not handed in: every value of every fire of D empty NO_INPUT. [the keyed card's window LOOKBACK_DAYS 1, OPEN O7 A; Y2 rule 10's name]
3. The own fires of a fire f of D (coin c, list L, moment t): the fires g of list L and coin c with 00:00 of D-1 <= t_g < t, and the fires of D of list L and coin c with t_g = t that come before f in Y1's order. [the keyed card: t_last < t, the window from 00:00 of D-1, the earlier pid is last for the later; OPEN O1 A: the same list]
4. At a moment e (at(e, coin, lst)): the own fires are the fires of list lst and coin c with 00:00 of D-1 <= t_g < e, D the UTC day of e; no fire at e itself is own. [the keyed card: t_last < t]
5. last: the own fire with the largest t_g, and of several at that second the latest in Y1's order. No own fire: S01 to S11 empty FIRST_TODAY. [the keyed card]
6. S01 since_last_s = t - t_last, in seconds, exact (microseconds over 10^6, never rounded).
7. S02 last_side = last's side, LONG or SHORT.
8. Known: a Y1 row of a fire is known at t when its known_at <= t. [the keyed card's as-of law, at the second: OPEN O2 A; beside, '.minute_rule_off': known when the minute of its known_at <= the minute of t, on the value's S04 and S05 (rule 20 has no minute variant)]
9. S03 last_net_pp: last's Y1 S16 when known at t and a value (as written); empty NOT_KNOWN when not known at t; empty with Y1's reason when known at t and empty (an engine trigger: NO_CARD, known at its t0: a trigger has no card, Y1 edition 2 rule 14). [the keyed card; Y1 rules 14, 18]
10. S04 last_reached_06 and S05 last_stopped: the same on last's Y1 S12 and S14 (known at t_last + 240 minutes): the value 0 or 1, NOT_KNOWN, or Y1's reason (NO_TOP, NO_FILE).
11. S06 last_known: 1 when S03 is a value, 0 when S03 is NOT_KNOWN, else empty with S03's reason.
12. S08 last_truncated: 0 when a last fire exists: Y1 never cuts a grade at midnight (its 240 minutes read the book of D+1, CARD_Y1_V2 rules 6 and 17, case E21). [the keyed card's precision (ii) is the old ruler's cut; OPEN O5 A]
13. S10 last_ungraded: 1 when last's Y1 S22 (the entry mid, known at t_last) is empty (NO_TOP or NO_FILE: no grade can ever be made, Y1 rule 5), else 0. [the keyed card's edition 2; OPEN O3 A]
14. The words: S07 KNOWN when S06 is 1, UNKNOWN when 0; S09 TRUNCATED or WHOLE (S08 1 or 0); S11 UNGRADED or GRADED (S10 1 or 0); each empty with its flag's reason. [the keyed card's word UNKNOWN; OPEN O4 A]
15. S12 fires_today_n: the number of own fires with t_g >= 00:00 of t's UTC day; S13 fires_4h_n: with t_g >= t - 14,400 s, the edge counted; S18 ungraded_own_n: with an empty Y1 S22. Each 0 when none (a value). [the keyed card: t_last >= 00:00Z of D, t_last >= t - 14,400]
16. The book (rule 3's own fires): RESOLVED: the own fires whose Y1 S16 is a value known at t; OPEN: those whose Y1 S16 is a value not known at t (the card is written when the position closes: still inside its hold, the keyed card's precision (i)). S14 open_own_n = the number OPEN; S15 res_own_n = the number RESOLVED; S16 res_own_net_pp = the sum of the RESOLVED nets, exact (0 when none, OPEN O6 A); S17 res_own_win_share = the number RESOLVED with net > 0 over the number RESOLVED, rounded once to 4 decimals, half up; empty NONE_RESOLVED when none is RESOLVED. A fire of the engine list (no card, no reference plan): S14 to S17 empty NO_CARD. [the keyed card; O8 A]
17. as_of = known_at = t; stale false; no flag. [rule 6 to 16 read only rows known by t]
18. day(D): one row per engine fire of D in Y1's order under the setting's name, keyed by Y1's who (E:<fid>); two fires of one coin at one moment (two windows) are two rows, both kept; at(e, coin, lst='E'): every setting for a fire of the coin on the list at e (rules 4 to 17), E the default; the '_f' metrics are at(e) on the engine list.
19. A changed file stops the run (REFUSED): Y1's and the fire list reader's own check (A1 rule 15); COIN_C5 reads no file itself.
20. Beside, switched off (V-POSITIONS): every setting on every position of D, by rules 2 to 17 on the positions list (own fires: the coin's earlier positions), named '<setting>.positions_off', keyed P:<pid>; at(e, coin, 'P') gives the same names. [ruling 1 A: the positions beside; Y1 edition 2 rule 22]

**Open choices** (the recommended one first, applied; the JUDGE's seat rules, the owner may change):
- O1 whose fires are own. A, APPLIED: the same list as the fire (an engine trigger reads the coin's earlier triggers, a position its earlier positions): the reference plan (the card) exists on the positions only. B, not built: both lists merged.
- O2 the knowledge rule. A, APPLIED: known_at <= t at the second (Y1's known_at is exact: no grade written after t is read). B, beside ('.minute_rule_off'): the keyed card's minute rule (as_of minute <= the minute of t), which reads a grade up to 59 s before it is written.
- O3 ungraded. A, APPLIED: no entry price (Y1 S22 empty, known at t0). B: any of S12, S14, S16 empty for a data reason (known only later).
- O4 the words. A, APPLIED: KNOWN or UNKNOWN (the keyed card's word UNKNOWN), TRUNCATED or WHOLE, UNGRADED or GRADED. B: the record's own words (old values: not read here; the owner names them).
- O5 truncated. A, APPLIED: 0 (Y1 reads past midnight: no grade is cut). B: NOT_DEFINED.
- O6 the resolved sum with none resolved. A, APPLIED: 0 (the keyed card names NaN for the win share only). B: empty NONE_RESOLVED.
- O7 the window. A, APPLIED: D-1 and D (the keyed card's LOOKBACK_DAYS 1). B: wider (the owner's call).
- O8 the card numbers on the engine list (S03, S06, S07, S14 to S17). A, APPLIED: empty NO_CARD (a trigger has no card; the definition is the card's net), the positions beside carry them. B, not built: the card of the position booked at the trigger's second (17 Sep: 84 of 109 positions sit on a trigger second; 20 Jul: 44 of 48) as the trigger's card.

21. **The fire id form** (FID): flags carries fid=<fid> of the row's fire: every row of the built day that belongs to a fire carries 'fid=<fid>' after any flag already there, comma joined (l0b_fire_form_v1.join), an empty row too (the row's key, not a word about its value), exactly one per row; the fid exactly as prod_reader_fire_list_v1.py writes it (the engine log's fid: <COIN>_<whole second>, with _w30 or _w40 for CUSUM_W30 and CUSUM_W40); a reader keys a fire row by (name, coin, as_of_us, fid). The fire is the row's who less E:; rows of positions carry none. [the JUDGE's fire id form for every package, 5 Oct 2026, board item 1g; the owner's ruling 17 (both rows kept) now for every producer; DRAFT_UI_INTERFACE_V1_50_RIDER8_FIRE_ID.md]
22. **The position id form** (edition 5) [FOR CLK 21:44:51Z (a): a position is no fire, ruling 1]: every row of a position (who P:<pid>, '<S>.positions_off') carries 'pid=<pid>' after its flags in the written rows, as Y1 writes it on its own position rows; never a fid. Y1 is read through code/edition_loader_v1.py (its newest passed edition). Every value, reason, stale, known_at and as_of is edition 4's.

## 4. Edge cases

Each case is a small planted input and its exact answer (the plant grammar: code/plant_CO2_v2.py's docstring, the C5 items, with the lists E and P of edition 3, fire:<id>:<E|P>:<COIN>:<t>:<side>, planted by code/prove_COIN_C5_v2.py; the data: registers/EDGES_COIN_C5_V2.tsv). D = 21 Aug 2026, m = 12:00 unless said; times are seconds from m (m - 43,200 is 00:00 of D, m - 129,600 is 00:00 of D-1); the fires are ETH's unless said; a fire is planted as its Y1 edition 2 rows (an engine fire's under the setting's name, a position's under '<S>.positions_off') and its fire-list row (Y1's who, coin, t0, side), handed in as the arguments for D-1 and D (and any other day holding a planted fire). Defaults: a position's card net 0.25 written at t0 + 3,600 s; an engine trigger's S16 NO_CARD at t0; reach and stop 0 at t0 + 14,400 s (Y1 rule 18); entry mid 100 at t0. "read at fire:f" is the day() row of the fire f (a position's under '<S>.positions_off'); "read at fire+s" is at(m + s, ETH, the engine list, or P when said). A shown number is the value normalized (2.0 shows 2).

**Shared: the input cases of a producer built on others** (the skill's N1 to N8: N1 to N1c the input empty, one per reason; N2 the input 0 (no own fire); N3 has no floor here (no setting uses a floor); N4a to N4c the window across 00:00 and its start; N5a to N5c the read at a moment; N6 is N1 (a day missing is too little history); N7 is E9 and E10 (fires of other coins and of the other list left out); N8 to N8c a grade written after t leaves the value unchanged.)

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N1 | a day of Y1 not handed in: NO_INPUT | Y1 rows of D-1 not handed in; read at fire:f | S01 EMPTY:NO_INPUT, S03 EMPTY:NO_INPUT, S12 EMPTY:NO_INPUT, S14 EMPTY:NO_INPUT, S17 EMPTY:NO_INPUT |
| N1a | the last fire's grade empty NO_TOP | g at -15,000 with no entry top: entry, reach and stop NO_TOP; read at fire:f | S01 15000, S03 0.25, S04 EMPTY:NO_TOP, S05 EMPTY:NO_TOP, S10 1, S11 UNGRADED, S18 1 |
| N1b | the last fire's grade empty NO_FILE | as N1a with NO_FILE; read at fire:f | S04 EMPTY:NO_FILE, S05 EMPTY:NO_FILE, S10 1, S18 1 |
| N1c | the engine list: NO_CARD | E fires g at -600 (SHORT) and f at 0; read at fire:f | S01 600, S02 SHORT, S03 EMPTY:NO_CARD, S04 EMPTY:NOT_KNOWN, S06 EMPTY:NO_CARD, S07 EMPTY:NO_CARD, S12 1, S13 1, S14 EMPTY:NO_CARD, S15 EMPTY:NO_CARD, S16 EMPTY:NO_CARD, S17 EMPTY:NO_CARD, S18 0 |
| N2 | no own fire: the input 0 | f alone; read at fire:f | S01 EMPTY:FIRST_TODAY, S02 EMPTY:FIRST_TODAY, S03 EMPTY:FIRST_TODAY, S04 EMPTY:FIRST_TODAY, S05 EMPTY:FIRST_TODAY, S06 EMPTY:FIRST_TODAY, S07 EMPTY:FIRST_TODAY, S08 EMPTY:FIRST_TODAY, S09 EMPTY:FIRST_TODAY, S10 EMPTY:FIRST_TODAY, S11 EMPTY:FIRST_TODAY, S12 0, S13 0, S14 0, S15 0, S16 0, S17 EMPTY:NONE_RESOLVED, S18 0 |
| N4a | a window crossing 00:00 | m 00:10; g at 23:50:00 of D-1; read at fire:f | S01 1200, S02 LONG, S08 0, S09 WHOLE, S12 0, S13 1, S14 1, S15 0 |
| N4b | the window starts at 00:00 of D-1 | g at 00:00:00 of D-1; read at fire:f | S01 129600, S12 0, S13 0, S15 1, S16 0.25, S17 1 |
| N4c | a fire of D-2 is not read | g at 23:59:59 of D-2 (its day handed in); read at fire:f | S01 EMPTY:FIRST_TODAY, S12 0, S15 0 |
| N5a | the read at a moment: at(e) on the positions | g at -600; read at m + 30 s on P; read at fire+30:P | S01 630, S12 1, S13 1, S14 1, S15 0, S17 EMPTY:NONE_RESOLVED; S01:known_at=30,stale=false |
| N5b | at(e) at a fire's own second | g at 0; read at m on P; read at fire+0:P | S01 EMPTY:FIRST_TODAY, S12 0 |
| N5c | at(e) on the engine list (the default list) | E g at -600; read at m + 30 s; read at fire+30 | S01 630, S02 SHORT, S14 EMPTY:NO_CARD |
| N8 | a grade written 1 s after t: not known | g's card written at +1 s; read at fire:f | S03 EMPTY:NOT_KNOWN, S06 0, S07 UNKNOWN, S14 1, S15 0, S16 0, S17 EMPTY:NONE_RESOLVED (the positions: no minute rule beside them) |
| N8a | a grade written exactly at t: known | g's card written at 0; read at fire:f | S03 2.5, S06 1, S07 KNOWN, S14 0, S15 1, S16 2.5, S17 1 |
| N8b | a grade written 1 microsecond after t | g's card written at +0.000001 s; read at fire:f | S03 EMPTY:NOT_KNOWN, S06 0 (the positions: no minute rule beside them) |
| N8c | reached_06 written inside the minute of t, after t | g at -14,370: its reach and stop known at +30; read at fire:f | S03 0.25, S04 EMPTY:NOT_KNOWN, S05 EMPTY:NOT_KNOWN (the positions; the minute rule on the engine list: E23) |

**COIN_C5's own cases** (every boundary of the rules of part 3; E1 to E4 are the keyed card's fixture, its grades on Y1's clock).

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | the fixture at the second fire (08:40:00) | the keyed card's four fires (08:00:10, 08:40:00, 09:00:30, 11:00:00; cards written at 10:00, 11:40, 11:40, 13:20; nets 2.0, -1.5, 0.5, 1.0); read at fire:b | S01 2390, S03 EMPTY:NOT_KNOWN, S06 0, S07 UNKNOWN, S12 1, S13 1, S14 1, S15 0, S16 0, S17 EMPTY:NONE_RESOLVED; S01:known_at=-12000,stale=false; S12:known_at=-12000,stale=false |
| E2 | the fixture at the third fire (09:00:30) | the keyed card's four fires (08:00:10, 08:40:00, 09:00:30, 11:00:00; cards written at 10:00, 11:40, 11:40, 13:20; nets 2.0, -1.5, 0.5, 1.0); read at fire:c | S01 1230, S03 EMPTY:NOT_KNOWN, S06 0, S12 2, S13 2, S14 2, S15 0 |
| E3 | the fixture at the fourth fire (11:00:00) | the keyed card's four fires (08:00:10, 08:40:00, 09:00:30, 11:00:00; cards written at 10:00, 11:40, 11:40, 13:20; nets 2.0, -1.5, 0.5, 1.0); read at fire:d | S01 7170, S03 EMPTY:NOT_KNOWN, S06 0, S07 UNKNOWN, S12 3, S13 3, S14 2, S15 1, S16 2, S17 1 |
| E4 | the fixture read at 13:20:00 by at(e) | the keyed card's four fires (08:00:10, 08:40:00, 09:00:30, 11:00:00; cards written at 10:00, 11:40, 11:40, 13:20; nets 2.0, -1.5, 0.5, 1.0); read at fire+4800:P | S01 8400, S03 1, S04 EMPTY:NOT_KNOWN, S06 1, S12 4, S13 1, S14 0, S15 4, S16 2, S17 0.75 |
| E5 | the 4-hour edge | g1 at -14,401, g2 at -14,400; read at fire:f | S01 14400, S02 SHORT, S12 2, S13 1 |
| E6 | the day edge | g1 at 23:59:59 of D-1, g2 at 00:00:00 of D; read at fire:f | S01 43200, S12 1, S13 0 |
| E7 | two fires of one second: the later reads the earlier | f1 and f2 at 0, f1 first; read at fire:f2 | S01 0, S02 LONG, S12 1, S13 1, S14 1 |
| E7a | two fires of one second: the earlier does not read the later | f1 and f2 at 0, f1 first; read at fire:f1 | S01 EMPTY:FIRST_TODAY, S12 0 |
| E8 | two own fires of one second: the later in order is last | g1 and g2 at -600; read at fire:f | S01 600, S02 SHORT, S12 2 |
| E9 | another coin's fire is not own | BTC at -600; read at fire:f | S01 EMPTY:FIRST_TODAY, S12 0 |
| E10 | the other list's fire is not own (an engine fire for a position) | an E fire of ETH at -600; read at fire:f | S01 EMPTY:FIRST_TODAY, S12 0 |
| E11 | the last grade known | g at -15,000 reached +0.6, not stopped; read at fire:f | S03 0.25, S04 1, S05 0, S06 1, S07 KNOWN, S10 0, S11 GRADED |
| E12 | the last grade not yet known | g at -600 reached and stopped; read at fire:f | S04 EMPTY:NOT_KNOWN, S05 EMPTY:NOT_KNOWN |
| E13 | the last fire stopped | g at -15,000 touched -3; read at fire:f | S04 0, S05 1 |
| E14 | the last fire ungraded | g at -600 with no entry top; read at fire:f | S08 0, S09 WHOLE, S10 1, S11 UNGRADED, S18 1 |
| E15 | an earlier fire ungraded, the last graded | g1 at -1,200 with no book file, g2 at -600; read at fire:f | S10 0, S11 GRADED, S18 1 |
| E16 | the win share rounded | three resolved: nets 1.0, -1.0, 0.5; read at fire:f | S14 0, S15 3, S16 0.5, S17 0.6667 |
| E17 | a net of 0 is not a win | nets 0 and 0.1; read at fire:f | S15 2, S16 0.1, S17 0.5 |
| E18 | the resolved sum exact | nets 0.333, 0.333, 0.334; read at fire:f | S16 1, S17 1 |
| E19 | one row per position of D (beside) | f1 P ETH, f2 E ETH, f3 P BTC on D and g on D-1; read at fire:f1 | S01.positions_off rows 2 |
| E20 | since_last exact | g at -600.5; read at fire:f | S01 600.5 |
| E21 | at(e) at the moment the card is written | g at -600, its card at 3,000; read at m + 3,000 s on P; read at fire+3000:P | S14 0, S15 1, S16 0.25, S17 1 |
| E21a | at(e) one second before | the same; read at m + 2,999 s on P; read at fire+2999:P | S14 1, S15 0, S16 0, S17 EMPTY:NONE_RESOLVED |
| E19a | one row per engine fire of D | the plant of E19; read at fire:f2 | S01 rows 1 (the value holds the engine fires of D only) |
| E22 | the engine list: the last grade known | E g at -15,000 reached +0.6, not stopped; E f at 0; read at fire:f | S03 EMPTY:NO_CARD, S04 1, S05 0, S06 EMPTY:NO_CARD, S07 EMPTY:NO_CARD, S10 0, S11 GRADED |
| E23 | the minute rule beside on the engine list | E g at -14,370 reached +0.6: its reach and stop known at +30; E f at 0; read at fire:f | S03 EMPTY:NO_CARD, S04 EMPTY:NOT_KNOWN, S05 EMPTY:NOT_KNOWN; beside (the minute rule): S04 1, S05 0 |
| E24 | a position is not own for an engine fire | a P fire of ETH at -600, E f at 0; read at fire:f | S01 EMPTY:FIRST_TODAY, S12 0 |
| E25 | a day of Y1 not handed in, the engine list | Y1 rows of D-1 not handed in; E f at 0; read at fire:f | S01 EMPTY:NO_INPUT, S03 EMPTY:NO_INPUT, S04 EMPTY:NO_INPUT, S12 EMPTY:NO_INPUT, S14 EMPTY:NO_INPUT |
| E26 | the 4-hour edge, the engine list | E g1 at -14,401, E g2 at -14,400 (SHORT), E f at 0; read at fire:f | S01 14400, S02 SHORT, S12 2, S13 1 |
| E27 | two engine fires of one coin at one second (two windows): the later reads the earlier | E f1 and E f2 (SHORT) at 0, f1 first; read at fire:f2 | S01 0, S02 LONG, S12 1, S13 1 |
| E27a | two engine fires of one coin at one second: the earlier does not read the later | the same; read at fire:f1 | S01 EMPTY:FIRST_TODAY, S12 0 |
| E28 | an engine fire ungraded | E g at -600 with no entry top (entry, reach and stop NO_TOP), E f at 0; read at fire:f | S08 0, S09 WHOLE, S10 1, S11 UNGRADED, S18 1 |


The fire id form (FID):

| case | edge | planted | expected |
|---|---|---|---|
| E29 | two fires of one coin at one second and microsecond (CUSUM_W30 and CUSUM_W40) | fire:ETH_1787313600_w30:E:ETH:0.94:LONG; fire:ETH_1787313600_w40:E:ETH:0.94:LONG | S01 rows=2 (EMPTY:FIRST_TODAY for the first, 0 for the second: rule 3, the later reads the earlier), S12 rows=2 (0 and 1); fid=ETH_1787313600_w30 and fid=ETH_1787313600_w40 |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case of registers/EDGES_COIN_C5_V2.tsv planted as Y1 edition 2's rows and the fires (code/prove_COIN_C5_v2.py c5v2_plant: an engine fire's rows under the setting's name, a position's under '<S>.positions_off'; nothing written) handed in as inputs and run through prod_COIN_C5_v2: day() for a fire of D, or at() at a moment. Y1 edition 2 and the fire list reader are proven on their own files (CARD_Y1_V4; the JUDGE's P0 verdict: Y1 v2 PASS); COIN_C5 reads no file | every target setting gives its exact answer, stamps and variants |
| T2 Two readings | each case through the independent reading code/oracle_COIN_C5_v2.py (written from this card), checked by edges_check_v14.py --producer COIN_C5 --tag COIN_C5 --card ../registers/CARD_COIN_C5_V3.md --selftest | SELFTEST: ALL EXPECTATIONS HOLD; EDGES COIN_C5: PASS |
| Breaks | one rule changed in memory, every case run again (one process, no pool): edition 2's five (rule 3 own at t_g <= t; rule 8 known before t + 60 s; rule 15 the 4 hours 14,399 s; rule 16 a net of 0 a win; rule 3 the window from 00:00 of D) and three of edition 3 (rule 16 the engine list given a book; rule 3 and O1 the own fires of both lists; rule 20 the positions under the value's names) | each break fails |
| T3 Real day | 20260917 (on the runner): Y1 edition 2's rows and fires of 16 and 17 Sep (rows_Y1v2_v1.py pickles, jobs 5964 and 5965), every setting, the minute rule beside and the positions beside at every fire of 17 Sep against the independent reading run on the same rows | every value equal, or the difference explained to the row |
| T4 Stamps and empties | every row of the day through stamp_rows | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | day() twice on the rows and once with no inputs (Y1 edition 2 and the fires inside) | the same hash |
| T6 Levels | from T3 | the counts per list written into part 1 |

## 5b. Results (edition 3, the JUDGE lane P2B, 5 Oct 2026)

| Test | Result |
|---|---|
| T2 | edges_check_v14.py (e19171305bb52189) --card --selftest with oracle_COIN_C5_v2.py e8002229e6a08afb, EDGES_COIN_C5_V2.tsv 1d0b30de005c4fc2, SETTINGS_COIN_C5_V1.tsv b753fa5dd592d952: the 8 planted faults each caught, SELFTEST: ALL EXPECTATIONS HOLD; EDGES COIN_C5: 47 cases, 18 settings: PASS (on the draft text of this card in a scratch copy, then in code/ on this card) |
| T1 | prove_COIN_C5_v2.py af492f614be5381c --t1 on prod_COIN_C5_v2.py 2044fcbeac4acde3 (on prod_Y1_v2.py 3f786fafa094e138): 47 cases PASS, in the workspace and in code/ |
| Breaks | own_at_t (rule 3) 105 differences in 33 cases; known_minute (rule 8) 17 in 5; h4_14399 (rule 15) 2 in 2; zero_win (rule 16) 1 in 1; window_d (rule 3) 10 in 2; card_on_engine (rule 16) 5 in 2; lists_merged (rule 3, O1) 4 in 2; positions_in_value (rule 20) 175 in 37. Each FAIL, caught |
| T3 | runner job 5992 (09:33:57Z to 09:39:08Z, 311 s, rc 0, peak RSS 11,856,756,736 bytes; log ${DATA_DRIVE}/judge_scratch/work_P2B/JOB5992.log): 20260917, 213 engine fires (the value) and 109 positions (beside), 6,222 rows, 38 names (18 settings, S04 and S05 '.minute_rule_off', 18 '.positions_off'), every one against oracle_COIN_C5_v2.real_rows on the same rows: 0 differences; known_at = as_of on every row: PASS |
| T4 | 6,222 rows stamped, 0 faults; the stamper refused 2 of 2 planted faults: PASS |
| T5 | day() on the rows twice: 08448f2409e46511 and 08448f2409e46511; day() with no inputs (Y1 edition 2 and the fires computed inside, 309.1 s): 08448f2409e46511: SAME, PASS |
| day() | 6,222 rows in 0.01 s on the input rows; Y1 edition 2's rows of one day 172 s to 509 s (jobs 5964 to 5967, peak 9.0 GB to 12.5 GB) |
| T6 | written into part 1 |

### FID, 5 Oct 2026: the tests of edition 4

| test | how | result |
|---|---|---|
| T2 | edges_check_v14 --producer COIN_C5 --tag COIN_C5 --card ../registers/CARD_COIN_C5_V4.md --selftest, job 6666 | in hb/FID.txt and the package return |
| T1 | work_FID/pair_fid_v4.py (4c3166c2f8672e38), job 6636: case E29 through prod_COIN_C5_v3 (P1 one fid per row, the planted fire's; P2 the two fires' rows equal but the fid; P3 the flags = join(the producer's flags, fid); P4 keys unique); the cases before E29: edition 2's T1 stands, day() and at() are its own function objects (identity printed True) | E29 PASS |
| breaks | job 6636: FB1 100 failures; FB2 80 failures; FB3 0 failures | FB1 CAUGHT, FB2 CAUGHT, FB3 NOT CAUGHT (FB3, the fid in place of the flags, is seen only where the case's rows carry a flag) |
| T3 20260917 | job 6645 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 6222 rows equal but the flag, the flags = join(old, fid); F2 every fid an engine CUSUM EXHAUSTION trigger of its coin, at or before its row; F3 keys unique; F4 1 pairs at one coin and microsecond | PASS |
| T3 20260720 | job 6646 (the l0b driver of the edition before, this edition's rows, into a scratch root; work_FID/t3_fid_v4.py against the built file and the fire list read apart): F1 3164 rows equal but the flag, the flags = join(old, fid); F2 every fid an engine CUSUM EXHAUSTION trigger of its coin, at or before its row; F3 keys unique; F4 3 pairs at one coin and microsecond | PASS |
| T4 20260917 | job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files | 6222 rows stamped, 0 refused, 1962 without a fid: PASS |
| T4 20260720 | job 6659 (work_FID/t4_fid_v1.py on the written day): every row through prod_stamper_v2 with this edition's producer files | 3164 rows stamped, 0 refused, 864 without a fid: PASS |
| T5 20260917 | day() hash in job 6645, against the recorded T5 | 08448f2409e46511 EQUAL (recorded 08448f2409e46511); the written text f862bf893f6c6854 (the rebuild must give the same text) |
| T5 20260720 | day() hash in job 6646, against the recorded T5 | e5e9800d2a575867 NO_T5 (recorded None); the written text 5aae70b57b116987 (the rebuild must give the same text) |
| scale (T6) | unchanged: part 1 of edition 3 | the values are edition 2's |

### CLK, 6 Oct 2026: the tests of edition 5 (code/prod_COIN_C5_v4.py 2f0362c4fa52023c; THE CLOCK FAST PATH)

Passed by THE CLOCK FAST PATH (hb/JUDGE.txt FOR CLK 20:04:13Z), RESTAMP mode, rule 'pid', on root_phase1 (37 coins): the new written rows (day() with Y1 through the loader on the TEST list work_CLK/fastpath/TEST_PE_CF.tsv f3a0a980beb26cee: prod_Y1_v4 cefddf0d25996312, then l0b() with its fires of D) against edition 4's (prod_COIN_C5_v3.py 749a9a927cc05f7d with its Y1, prod_Y1_v2), jobs 8669 (20 Jul, work_CLK/fastpath/clock_recompute_v6.py 35e2b455f452dafe) and 8627 (21 Jul, clock_recompute_v4.py b0e87e2a3241c2ac), each rc 0:

| Check | 20 Jul (8669) | 21 Jul (8627) |
|---|---|---|
| F1 rows off the 5 s grid without an id | 0 (3,128 with fid= or pid=) | 0 (2,846) |
| F2 every row equal to edition 4's but the flags (38 names) | 0 not equal | 0 not equal |
| F3 rule 22: position rows given pid=<coin>|<second>|<side>, the row's coin and as_of second | 864, 0 not as ruled | 846, 0 not as ruled |
| F4 known_at missing or after as_of | 0 of 3,164 | 0 of 2,846 |
| F5 T5 day() twice | 1cd11b8ec67e0398 twice | feffd419d48898f6 twice |
| F6 the break (the ids taken off) fails F1 | CAUGHT, 3,128 | CAUGHT, 2,846 |

Job 8626 (20 Jul on clock_recompute_v4) failed F3 on the 2 position rows a name whose as_of is on the 5 s grid: the edition gave them pid= as ruled, the check expected it off the grid only; v6 checks every position row (8669). Y1 edition 4 gave COIN_C5's inputs equal to Y1 edition 2's (F2: 0).

INSTALL PASS COIN_C5 prod_COIN_C5_v4.py 2f0362c4fa52023c CLOCK FAST PATH PASS jobs 8669,8627
