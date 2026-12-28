# SIDE: the card (edition 4)

Edition 4 (5 Oct 2026, the JUDGE lane WI, PAPER F258: edition 3 (7ba4540c86ab6b52) with case E4 as the planter plants a bad row (plant_Y_v4 writes it with mode IGNITION, so it is no fire of rule 1 and rule 2 is proven through V-ALLMODES), found by T1; edition 3 was edition 2 (d12436d42bd66f90) with the refusal on its own line, off the Empty reasons line (edges_check_v14 EG6 reads every code of that line); edition 2 was edition 1 (772258e145726955) with REFUSED taken off the Empty reasons line, since a refusal gives nothing, and case E15's flag on both settings, as rule 3 says; found by edges_check_v14 on the independent reading): producer SIDE gives the two names of E1_WHY_LABELS_V1's dialect that no producer gives, side and up (registers/WORD_INPUTS_MAP_V1.tsv: HOW-FRESH, WHY-SCOPE in both tables read them; NEWLOW reads them). Sources: E1_WHY_LABELS_V1.tsv line 2 ("side the fire's side; c the minute; up = (side == 'SHORT') the alarm's way is up"); E1_LABELS_V2.tsv HOW-FRESH and WHY-SCOPE (s('side') == 'LONG' with long_liq_60s; 'SHORT' with short_liq_60s); CARD_Y3_V2.md part 1 (the trigger's dir: up = the CUSUM saw the price rise, the reader's LONG; down, its SHORT; "a fade trades against its trigger (spec Q-L1), so his LONG fade (we buy the dip) is a fade of a down fire, his SHORT fade (we sell the rip) a fade of an up fire"); EDGES_Y3_V2.tsv line 1 (the owner's fire-list ruling, 5 Oct 2026 04:40 UTC: the fires are the engine's CUSUM EXHAUSTION triggers, base, W30, W40); code/prod_reader_fire_list_v1.py (bd163d9fe632c1b3, SOURCE_SPEC_fire_list). Old values and old code are never a source.

## 1. Purpose and meaning

**What it is.** The side of a fire in the owner's words: the side our fade takes. A fire is one trigger of one coin at one second (the fire list); the trigger's dir is the way the price went (up or down). The owner's side is the fade's: SHORT for an up fire (we sell the rip), LONG for a down fire (we buy the dip). up says the alarm's way: 1 for an up fire (side SHORT), 0 for a down fire (side LONG).

**What it is used for.** The why families that read the alarm's way: HOW-FRESH (are liquidations of the alarm's way running: LONG reads long_liq_60s, SHORT short_liq_60s), WHY-SCOPE (MARKET-WIDE: part_dn_1h for LONG, part_up_1h for SHORT), and NEWLOW (a new extreme the alarm's way).

**How to read it.** side is a word, LONG or SHORT, never the file's dir: the fire list writes an up trigger as dir 'LONG' (the reader's LONG), and its fade's side is SHORT. This flip is the whole producer and the first thing its tests prove. up is 1 or 0. Empty, with its reason, when the fire has no valid dir, when no fire of the coin is at e, or when the list's file is missing.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)








**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings** (registers/SETTINGS_SIDE_V1.tsv).

| Setting | scope | list | value | Metrics |
|---|---|---|---|---|
| S01 | fire | the engine's CUSUM EXHAUSTION triggers (base, W30, W40) | side: SHORT for dir up, LONG for dir down | side |
| S02 | fire | the same | up: 1 for dir up, 0 for dir down | up |

The scale and the limits: filled by the test run (T6).

## 2. Inputs and outputs

**Inputs.** The fire list of the UTC day D, read only through the reader code/prod_reader_fire_list_v1.py (one pack per list and day; SOURCE_SPEC_fire_list): the engine's triggers layer2_fires_<D>.jsonl, else .jsonl.gz (fields coin, t, dir, mode, trigger_type, fid; arr = t), the list applied (the owner's ruling, 5 Oct 2026 04:40 UTC); the replayed triggers FIRES_<D>.tsv beside, switched off ('.replay_off'). A read at a moment e reads the list of the UTC day of e only (a fire is in the day of its t).

**Outputs.** One row per fire of D (scope fire; no minute-end rows: a side belongs to a fire, not to a minute), keyed by the fire's fid, as_of its t: S01 the word LONG or SHORT, S02 the number 1 or 0, or empty with its reason. day(D) gives every fire of D once; at(e, coin, fid=None) gives the row of the fire named by fid, else the coin's one fire of the list at e exactly.

The 8 stamps (A1's table):

| Stamp | Content |
|---|---|
| producer | SIDE, the fire-list reader and the stamper, each with sha16 |
| source | the list's file of D, with sha16 |
| as_of | the fire's t (at(e): e) |
| known_at | the fire's arr: t for the engine and the replay (the trigger is written when it fires) |
| age_at_entry | at a fire: the fire second less as_of (0) |
| max_staleness | 0 s (a fire's side never ages) |
| stale | false always (a side does not go quiet; an empty side is never stale) |
| empty_reason | none, or the reason |

- Beside, switched off: V-REPLAY ('<setting>.replay_off': the replayed triggers instead of the engine's) and V-ALLMODES ('<setting>.all_modes_off': every mode, not only EXHAUSTION). The record's positions (a card's trade_dir, known at its resolved_t, after the fire) are not a source of the side at the fire.
- Empty reasons: NO_FILE (Y3's: no file of the list for D, or only a .part), NO_FIRE (Y3's: no fire of the coin at e in the list), BAD_INPUT (A1's: the fire's own row is bad: no valid dir), TWO_SIDES (new: at(e, coin) without fid finds fires of the coin at e on both sides; A1 and Y3 have no name for it).
- A refusal, not an empty reason: a file that differs from its expected sha16 stops the run (the reader's ChecksumError) and nothing is given (REFUSED).
- Flags: DUPLICATE_ROW (Y3's: a repeated fid, kept once).

## 3. Where the information comes from, and how it is processed

**Source.** The reader's engine pack of D: each row's coin, t (integer microseconds, exact), dir (the file's 'LONG' or 'SHORT', the reader's SIDES: LONG = up, SHORT = down), mode, trigger_type, fid, its bad bits and its dup mark. The reader never decides a value; SIDE never reads a file itself.

**The rules.**
1. The fires of D: the engine rows of trigger_type CUSUM, CUSUM_W30 or CUSUM_W40 and mode EXHAUSTION, with a valid t whose UTC day is D [the owner's fire-list ruling, 5 Oct 2026 04:40 UTC; Y3 rule 1]. Beside, switched off: V-ALLMODES every mode; V-REPLAY the replay's rows by the same rule.
2. A row marked bad by the reader for its dir (bit DIR) or with a dir other than 'LONG' or 'SHORT' is a fire whose side is empty BAD_INPUT, S01 and S02 both [A1 rule 4: a bad row is kept and marked, never dropped].
3. A repeated row (the reader's dup: a fid seen before) is not a second fire: the first row by the file's order stands, flag DUPLICATE_ROW on its row [Y3 rule 1; the reader's dup rule].
4. S01: the file's dir 'LONG' (up) gives SHORT; 'SHORT' (down) gives LONG [CARD_Y3_V2 part 1 and spec Q-L1: a fade trades against its trigger; E1_LABELS_V2 HOW-FRESH: LONG reads long_liq_60s, the liquidations of a fall].
5. S02: 1 when S01 is SHORT, 0 when S01 is LONG, empty with S01's reason when S01 is empty [E1_WHY_LABELS_V1 line 2: up = (side == 'SHORT') the alarm's way is up].
6. at(e, coin, fid): with fid, that fire's row whatever its t (NO_FIRE when the fid is not a fire of the day of e); without fid, the coin's fires of rule 1 with t equal to e to the microsecond: one gives its row; none NO_FIRE; two or more on one side the first by the file's order (the same side either way); fires on both sides TWO_SIDES (OPEN-1).
7. known_at is the row's arr; a row whose known_at is after e is never read: NOT_YET [WORDS rule 4]. For the engine and the replay arr = t: a fire's side is known at the fire (no case can make it NOT_YET; the reason stays for a list whose arr is later).
8. No file of the list for D (or only a .part): every at(e) of D empty NO_FILE, day(D) no rows [Y3 rule 14: no file is not a silence]. A file that differs from the expected sha16: REFUSED, nothing given [the reader].
9. day(D) and at() call one function, so the two cannot disagree [STEP2 skill 4].

**OPEN.**
- OPEN-1 two fires of a coin at one e on both sides (the streams base, W30, W40 at one second): A (recommended) empty TWO_SIDES unless the caller names the fid; B the base stream's fire.
- OPEN-2 the fire list of the why families: A (recommended) the owner's ruling, the engine's CUSUM EXHAUSTION triggers, the replay beside; B the replay as its own run of the same rules.

## 4. Edge cases

Day D = 2026-08-21, m = 12:00 unless said; a time is seconds after m; the plant grammar of code/oracle_Y3_v2.py ('fire:<id>:<COIN>:<t>:<up|down>:<EXH|IGN>:<base|w30|w40>:<R|E>'; up is the trigger's dir, the file's 'LONG'); read at fire+<s> for the coin of the case. Every case is a row of registers/EDGES_SIDE_V3.tsv.

**Shared (SIDE reads the fire list itself: Y3's stream cases E1, E2, E8 said with SIDE's answers):** E4 (a bad row), E5 (no file), E6 (a changed file).

| Case | Edge | Planted | Answer |
|---|---|---|---|
| E1 | an up fire | ETH up, EXHAUSTION, base, engine, at +10 | S01 SHORT; S02 1; known_at +10, stale false |
| E2 | a down fire | ETH down at +10 | S01 LONG; S02 0 |
| E3 | the flip: the file's dir 'LONG' is up | ETH up at +10 in stream w30 | S01 SHORT (a copy of the dir gives LONG: caught); S02 1 |
| E4 | a bad row with no dir (the planter writes it as IGNITION) | a bad row of ETH at +10, no dir | S01, S02 EMPTY NO_FIRE (rule 1); V-ALLMODES EMPTY BAD_INPUT (rule 2) |
| E5 | no engine file for D | ETH up at +10; no file | S01, S02 EMPTY NO_FILE |
| E6 | the file changed after the expected list | ETH up at +10; one row more | S01, S02 REFUSED |
| E7 | another coin's fire at e | BBB up at +10; read ETH | S01, S02 EMPTY NO_FIRE |
| E8 | the coin's fire one second later | ETH up at +11; read at +10 | S01 EMPTY NO_FIRE |
| E9 | a non-whole second | ETH down at +10.37; read at +10.37 | S01 LONG; S02 0 |
| E9b | a non-whole second, read 0.01 s early | ETH down at +10.37; read at +10.36 | S01 EMPTY NO_FIRE |
| E10 | an ignition, not a fade | ETH up IGNITION at +10 | S01 EMPTY NO_FIRE; V-ALLMODES SHORT |
| E11 | a V2 row of the coin | ETH COIL at +10 | S01 EMPTY NO_FIRE |
| E12 | the replay only | ETH up at +10 in the replay | S01 EMPTY NO_FIRE; V-REPLAY SHORT |
| E13 | both sides at one second (OPEN-1 A) | ETH up base and ETH down w30 at +10 | S01, S02 EMPTY TWO_SIDES |
| E14 | two fires of one side at one second | ETH up base and up w40 at +10 | S01 SHORT; S02 1 |
| E15 | a repeated row | ETH up at +10 written twice | S01 SHORT; S02 1; flag DUPLICATE_ROW on both |
| E16 | the first second of D | m = 00:00, ETH up at +0 | S01 SHORT; S02 1 |

N1 to N8 (a producer built on another producer's values) do not apply: SIDE reads one field of the fire's own row; its empty inputs are E4, E5, E6; a fire is never read before its t (rule 7: arr = t).

## 5. Test cases

| Test | For SIDE |
|---|---|
| T1 Edge cases | the 17 cases of EDGES_SIDE_V3.tsv planted as files through prod_SIDE_v1.py: every answer, flag, stamp and variant exact |
| T2 The independent reading | code/oracle_SIDE_v1.py, written from this card only (the plant parsed by oracle_Y3_v2.parse), gives the same 17 answers: edges_check_v14.py --producer SIDE --tag SIDE --card ../registers/CARD_SIDE_V1.md |
| T3 The real days | 17 Sep 2026 (and 28 Jul, 19 Aug): every engine EXHAUSTION fire's side from the raw layer2_fires file read apart (json, no reader), flipped by rule 4, against day(D): 0 differ |
| T4 Stamps and empties | every row of T3: the 8 stamps filled, known_at = t, stale false, an empty never 0 |
| T5 Same bytes | day(D) twice: the same sha16 |
| T6 Scale and limits | the fires of each day by side (LONG, SHORT, empty by reason), written into part 1 |

