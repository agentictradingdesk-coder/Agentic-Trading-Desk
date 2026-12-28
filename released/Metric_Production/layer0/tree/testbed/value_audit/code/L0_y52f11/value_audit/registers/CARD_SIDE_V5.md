# SIDE: the card (edition 5)

**Edition 5 (NAU, the JUDGE lane, 6 Oct 2026, PAPER F258)** = edition 4 (registers/CARD_SIDE_V4.md 17e006de3b074da5) on the JUDGE's ruling of 6 Oct 2026 17:23Z (board 4e; hb/JUDGE.txt ; the work order: "S03 kind (CUSUM, W_THIRTY, W_FORTY from the engine row's trigger_type, your O1 A, the fid's suffix checked to agree) and S04 twin count (your O5 A); your O3 A (no row on a day with no engine file) and O4 A (twins joined by _AND_ in fid order) apply; the clock and fifths rows AT_FIRE and NO; the fires exactly as SIDE v1 and Y3 read them; keyed by fid="). S01 and S02 are unchanged: rules 1 to 9 keep their numbers and their meaning (rule 3 now says which row is a repeat, rule 8 names both lists, as edition 1 of the producer does); added: S03 kind (rule 10), S04 twins (rule 11), the read at e of twins (rule 12), THE FIRE ID FORM (rule 13). The producer is code/prod_SIDE_v2.py, the cases registers/EDGES_SIDE_V4.tsv (23: the 17 of edition 4 with S03 and S04 answered, E17 to E22 new), the settings registers/SETTINGS_SIDE_V2.tsv. NAU's FIRE drafts (registers/CARD_FIRE_V1.md c0a793da16375657, CARD_FIRE_V2.md 009da041962a8a45) stay drafts, superseded by this card: their S01 kind is S03 here, their S03 trade side is S01 here, their S04 twins is S04 here, their S02 trigger dir is S02 here (up 1 or 0).

Producer SIDE gives, for every fire of a day, the side our fade takes (S01, LONG or SHORT), the alarm's way (S02, up 1 or 0), the fire's window (S03, its kind) and the number of fires of its coin at that same moment (S04, its twins). Sources: E1_WHY_LABELS_V1.tsv line 2 ("side the fire's side; c the minute; up = (side == 'SHORT') the alarm's way is up"); E1_LABELS_V2.tsv HOW-FRESH and WHY-SCOPE; CARD_Y3_V9.md 5db54644b448e8f1 line 17 (the trigger's dir: up = the CUSUM saw the price rise, the reader's LONG; down, its SHORT), line 24 ("his LONG fade (we buy the dip) is a fade of a down fire, his SHORT fade (we sell the rip) a fade of an up fire"), rule 1 (every window a fire of its own, tagged by its trigger_type and its fid: base coin_<int t>, W30 and W40 suffixed _w30, _w40) and rule 24 (THE FIRE ID FORM); SOURCE_SPEC_fire_list_V2.md 4ed4a72d3c850aaa line 18 (trade_dir is ours, the fade, against the trigger's dir: Q-L1); the owner's fire-list ruling (5 Oct 2026 04:40 UTC: the fires are the engine's CUSUM EXHAUSTION triggers, base, W30, W40); LYD 10:43:55Z (L1's SIDE OWN and L2's LONG and SHORT cells need the fire's side by fid: no built day holds it); code/prod_reader_fire_list_v1.py (bd163d9fe632c1b3). Old values and old code are never a source.

## 1. Purpose and meaning

**What it is.** A fire is one trigger of one coin at one moment t, in one CUSUM window (base, W30, W40), of mode EXHAUSTION (the fire list). Its trigger's dir is the way the price went (up or down). The owner's side is the fade's: SHORT for an up fire (we sell the rip), LONG for a down fire (we buy the dip). up says the alarm's way: 1 for an up fire (side SHORT), 0 for a down fire (side LONG). kind says which window fired: CUSUM (the base window), W_THIRTY (CUSUM_W30) or W_FORTY (CUSUM_W40), words without a digit as the house writes them. twins says how many fires the coin had at that very moment, the fire included: 1 alone; 2 or 3 when one move fired more than one window at once.

**What it is used for.** The why families that read the alarm's way: HOW-FRESH (LONG reads long_liq_60s, SHORT short_liq_60s), WHY-SCOPE (MARKET-WIDE: part_dn_1h for LONG, part_up_1h for SHORT) and NEWLOW. Layer 1's SIDE OWN setting and layer 2's LONG and SHORT cells (LYD, registers/ARCH_REDESIGN_L1_V1.md 17c80fb8686455bd): they read S01 by fid (their cells read NO_SOURCE today). Any split of the fires by window (S03) or with a twin (S04).

**How to read it.**
- side is a word, LONG or SHORT, never the file's dir: the fire list writes an up trigger as dir 'LONG' (the reader's LONG), and its fade's side is SHORT. This flip is the first thing the tests prove.
- up is 1 or 0; kind is one word (at a moment with twins, the words of the fires joined by _AND_ in the order of their fids, as CUSUM_AND_W_THIRTY); twins is a count.
- A row of day() is a fire, keyed by its fid: its flags carry the word fid=<fid> (rule 13). Join SIDE to Y1, Y3 and the layers by fid; the fid is the engine's own (never rebuilt from t).
- Empty, with its reason: the side when the fire has no valid dir (its kind and twins stay); the kind when the fid names another window than the trigger_type; every setting when no fire of the coin is at e, or the list's file is missing.
- Thin: the engine feeds 18 to 32 coins a day and never BTC (spec F7); 100 to 301 fires a day on the 5 days measured (CARD_FIRE_V2 part 6).

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)









**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings** (registers/SETTINGS_SIDE_V2.tsv).

| Setting | scope | list | value | Metrics |
|---|---|---|---|---|
| S01 | fire | the engine's CUSUM EXHAUSTION triggers (base, W30, W40) | side: SHORT for dir up, LONG for dir down | side |
| S02 | fire | the same | up: 1 for dir up, 0 for dir down | up |
| S03 | fire | the same | kind: CUSUM, W_THIRTY or W_FORTY from the trigger_type CUSUM, CUSUM_W30, CUSUM_W40 (rule 10) | kind (new) |
| S04 | fire | the same | twins: the fires of the coin at the fire's t, itself included (rule 11) | twins (new) |

Unit: S01 and S03 a word, S02 a number 1 or 0, S04 a count. **Clock**: AT_FIRE for the four (one row per fire, as_of its t; read at a fire). **Fifths**: NO for the four (words and small counts; AT_FIRE information). The 4 proposed rows of the list of record (registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718, which has no SIDE row yet): judge_scratch/work_NAU/side/CLOCK_FIFTHS_ROWS_SIDE_V2.tsv.

**The scale and the limits** (T6, part 5): per day, rows per setting = the fires of the day: 115 (20 Jul), 100 (21 Jul), 213 (17 Sep); the counts by side, by kind and twins are in part 5.

## 2. Inputs and outputs

**Inputs.** The fire list of the UTC day D, read only through the reader code/prod_reader_fire_list_v1.py (one pack per list and day; SOURCE_SPEC_fire_list): the engine's triggers layer2_fires_<D>.jsonl, else .jsonl.gz (fields coin, t, dir, mode, trigger_type, fid; arr = t), the list applied (the owner's ruling, 5 Oct 2026 04:40 UTC); the replayed triggers FIRES_<D>.tsv beside, switched off ('.replay_off'). A read at a moment e reads the lists of the UTC day of e only (a fire is in the day of its t). No roster is read: every fire of the list is written, whatever its coin (a day built on fewer coins gives the same rows).

**Outputs.** One row per fire of D and setting (scope fire; no minute-end rows: a side belongs to a fire, not to a minute), keyed by the fire's fid, as_of its t: S01 the word LONG or SHORT, S02 the number 1 or 0, S03 a word, S04 a count, or empty with its reason. day(D) gives every fire of D once per setting, each row with the word fid=<fid> in its flags (rule 13); at(e, coin, fid=None) gives the row of the fire named by fid, else the coin's fires at e exactly (rules 6 and 12), with no fid in its flags. The driver writes a row's who (the fid) as the fire's coin, the fid staying in the flags (THE FIRE ID FORM).

The 8 stamps (A1's table):

| Stamp | Content |
|---|---|
| producer | SIDE, the fire-list reader and the stamper, each with sha16 |
| source | the lists' files of D, with sha16 |
| as_of | the fire's t (at(e): e) |
| known_at | the fire's arr: t for the engine and the replay (the trigger is written when it fires) |
| age_at_entry | at a fire: the fire second less as_of (0) |
| max_staleness | 0 s (a fire's side, kind and twins never age) |
| stale | false always (an empty value is never stale) |
| empty_reason | none, or the reason |

- Beside, switched off: V-REPLAY ('<setting>.replay_off': the replayed triggers instead of the engine's) and V-ALLMODES ('<setting>.all_modes_off': every mode, not only EXHAUSTION), for the four settings. The record's positions (a card's trade_dir, known at its resolved_t, after the fire) are not a source of the side at the fire.
- Empty reasons: NO_FILE (Y3's: no file of the list for D, or only a .part), NO_FIRE (Y3's: no fire of the coin at e in the list), TWO_SIDES (new: at(e, coin) without fid finds fires of the coin at e on both sides; A1 and Y3 have no name for it).
- One more empty reason, on its own line because the planted cases give it only beside (V-ALLMODES: E4, E21; the planter writes a bad engine row as IGNITION and every EXHAUSTION fire with the fid of its window, and edges_check_v14 EG6 counts the main answers only; the same reason put the refusal on its own line in edition 3): BAD_INPUT (A1's: the fire's own row is bad: no valid dir, for the side and the alarm's way; a fid naming another window than its trigger_type, for the kind).
- A refusal, not an empty reason: a file of D that differs from its expected sha16 stops the run (the reader's ChecksumError) and nothing is given (REFUSED).
- Flags: DUPLICATE_ROW (Y3's: a repeated fid, kept once). On the rows of day() the word fid=<fid> besides (rule 13).

## 3. Where the information comes from, and how it is processed

**Source.** The reader's packs of D: the engine's (each row's coin, t in integer microseconds, exact, dir: the file's 'LONG' or 'SHORT', the reader's SIDES: LONG = up, SHORT = down; mode, trigger_type, fid, its bad bits and its dup mark) and the replay's beside. The reader never decides a value; SIDE never reads a file itself.

**The rules** (rules 1 to 9 as edition 4, unchanged in meaning; 10 to 13 new).
1. The fires of D: the engine rows of trigger_type CUSUM, CUSUM_W30 or CUSUM_W40 and mode EXHAUSTION, with a coin and a valid t whose UTC day is D [the owner's fire-list ruling, 5 Oct 2026 04:40 UTC; Y3 rule 1]. Beside, switched off: V-ALLMODES every mode; V-REPLAY the replay's rows by the same rule.
2. A row marked bad by the reader for its dir (bit DIR) or with a dir other than 'LONG' or 'SHORT' is a fire whose side is empty BAD_INPUT, S01 and S02 both; its kind and its twins are given (rules 10, 11) [A1 rule 4: a bad row is kept and marked, never dropped].
3. A row of rule 1 whose fid the reader saw on an earlier row of the file (its dup) is no second fire: the first row of that fid stands, and when it is a fire it carries the flag DUPLICATE_ROW, an empty value aside [Y3 rule 1; the reader's dup rule].
4. S01: the file's dir 'LONG' (up) gives SHORT; 'SHORT' (down) gives LONG [CARD_Y3_V9 line 24 and spec Q-L1: a fade trades against its trigger; E1_LABELS_V2 HOW-FRESH: LONG reads long_liq_60s, the liquidations of a fall].
5. S02: 1 when S01 is SHORT, 0 when S01 is LONG, empty with S01's reason when S01 is empty [E1_WHY_LABELS_V1 line 2: up = (side == 'SHORT') the alarm's way is up].
6. at(e, coin, fid) for S01 and S02: with fid, that fire's row whatever its t (NO_FIRE when the fid is not a fire of the day of e); without fid, the coin's fires of rule 1 with t equal to e to the microsecond: one gives its row; none NO_FIRE; two or more on one side the first by the file's order (the same side either way), its flag with it; fires on both sides TWO_SIDES (OPEN-1); fires with no valid dir only: BAD_INPUT.
7. known_at is the row's arr; a row whose known_at is after e is never read: NOT_YET [WORDS rule 4]. For the engine and the replay arr = t: a fire is known at the fire (no case can make it NOT_YET; the reason stays for a list whose arr is later).
8. No file of the list for D (or only a .part): every at(e) of D empty NO_FILE, day(D) no rows of that list [Y3 rule 14: no file is not a silence; NAU's FIRE O3 A]. A file of D of either list (the engine's, the replay's) that differs from its expected sha16: REFUSED, nothing given (a read builds both lists) [the reader].
9. day(D) and at(e, coin, fid) give a fire's row through one function, so the two cannot disagree [STEP2 skill 4].
10. S03: CUSUM for trigger_type CUSUM, W_THIRTY for CUSUM_W30, W_FORTY for CUSUM_W40; the fid's suffix is checked to agree (_w30 names W_THIRTY, _w40 W_FORTY, any other ending the base window CUSUM): a fid naming another window than its trigger_type leaves S03 empty BAD_INPUT (never guessed; OPEN-3); a fire with a bad dir keeps its kind [the JUDGE 17:23Z on NAU's FIRE O1 A; CARD_Y3_V9 rule 1: every window tagged by its trigger_type and its fid].
11. S04: the number of fires of rule 1 (rules 2 and 3 applied: a bad dir counts, a repeat does not) of the fire's coin whose t equals the fire's t to the microsecond, the fire itself included [NAU's FIRE O5 A, the JUDGE 17:23Z].
12. at(e, coin) without fid for S03 and S04: the coin's fires of rule 1 at e exactly: S03 their kinds joined by _AND_ in the order of their fids (one fire: its kind; any kind empty: BAD_INPUT), S04 their twins (their count); the flag DUPLICATE_ROW when any of them was repeated; none NO_FIRE. With fid: that fire's own row, as day() [NAU's FIRE O4 A, the JUDGE 17:23Z; CARD_Y3_V9 S15's _AND_ for ties].
13. THE FIRE ID FORM: every row of day(), the variants' too, carries the word fid=<fid> in its flags, the fid as the reader gives it from the row (never rebuilt from t), joined to the row's other flags by a comma, the words in sorted order; an empty row carries it too (it is the row's key). The rows of at() carry none (at() reads a moment). [the JUDGE, 5 Oct 2026: THE FIRE ID FORM, for every package; CARD_Y3_V9 rule 24]

**OPEN** (each applied at its recommendation until ruled).
- OPEN-1 two fires of a coin at one e on both sides (the windows base, W30, W40 at one second): A (recommended) S01 and S02 empty TWO_SIDES unless the caller names the fid (S03 and S04 still say what fired); B the base window's fire.
- OPEN-2 the fire list of the why families: A (recommended) the owner's ruling, the engine's CUSUM EXHAUSTION triggers, the replay beside; B the replay as its own run of the same rules.
- OPEN-3 a fid naming another window than its trigger_type: A (recommended) S03 empty BAD_INPUT (the row contradicts itself); B the trigger_type's window. Never seen: 0 of 893 fires of 5 days (CARD_FIRE_V2 part 6), 0 of 428 on the 3 test days.

## 4. Edge cases

Day D = 2026-08-21, m = 12:00 unless said; a time is seconds after m; the plant grammar of code/oracle_Y3_v2.py ('fire:<id>:<COIN>:<t>:<up|down>:<EXH|IGN>:<base|w30|w40>:<R|E>'; up is the trigger's dir, the file's 'LONG'; 'v2:<COIN>:<t>:<TYPE>' an engine row of mode V2; 'bad:<id>:<COIN>:<t>:nodir:E' a bad engine row, which the planter writes as IGNITION, trigger_type CUSUM, fid BAD_<id>), planted by code/plant_Y_v4.py (d715849629dc40cb; fids <COIN>_<int t>[_w30|_w40]); read at fire+<s> for the coin of the case. Every case is a row of registers/EDGES_SIDE_V4.tsv. On every case the prover also reads day(D): every setting holds one row per engine EXHAUSTION fire of D of the plant, keyed by its fid with one word fid=<fid> (rule 13), every row equal to at(its t, fid) (rule 9).

**Shared (SIDE reads the fire list itself: Y3's stream cases said with SIDE's answers):** E4 (a bad row), E5 (no file), E6 (a changed file).

| Case | Edge | Planted | Answer |
|---|---|---|---|
| E1 | an up fire | ETH up, EXHAUSTION, base, engine, at +10 | S01 SHORT; S02 1; S03 CUSUM; S04 1; known_at +10, stale false |
| E2 | a down fire | ETH down at +10 | S01 LONG; S02 0; S03 CUSUM; S04 1 |
| E3 | the flip: the file's dir 'LONG' is up | ETH up at +10 in window w30 | S01 SHORT (a copy of the dir gives LONG: caught); S02 1; S03 W_THIRTY; S04 1 |
| E4 | a bad row with no dir (the planter writes it as IGNITION) | a bad row of ETH at +10, no dir | S01 to S04 EMPTY NO_FIRE (rule 1); V-ALLMODES: S01, S02 EMPTY BAD_INPUT (rule 2), S03 CUSUM, S04 1 (its kind and twins stay) |
| E5 | no engine file for D | ETH up at +10; no file | S01 to S04 EMPTY NO_FILE |
| E6 | the file changed after the expected list | ETH up at +10; one row more | S01 to S04 REFUSED (day() too) |
| E7 | another coin's fire at e | BBB up at +10; read ETH | S01 to S04 EMPTY NO_FIRE |
| E8 | the coin's fire one second later | ETH up at +11; read at +10 | S01, S03, S04 EMPTY NO_FIRE |
| E9 | a non-whole second | ETH down at +10.37; read at +10.37 | S01 LONG; S02 0; S03 CUSUM; S04 1 |
| E9b | a non-whole second, read 0.01 s early | ETH down at +10.37; read at +10.36 | S01, S03, S04 EMPTY NO_FIRE |
| E10 | an ignition, not a fade | ETH up IGNITION at +10 | S01, S03, S04 EMPTY NO_FIRE; V-ALLMODES SHORT, CUSUM, 1 |
| E11 | a V2 row of the coin | ETH COIL at +10 | S01, S03 EMPTY NO_FIRE |
| E12 | the replay only | ETH up at +10 in the replay | S01, S03, S04 EMPTY NO_FIRE; V-REPLAY SHORT, CUSUM, 1 |
| E13 | both sides at one second (OPEN-1 A) | ETH up base and ETH down w30 at +10 | S01, S02 EMPTY TWO_SIDES; S03 CUSUM_AND_W_THIRTY; S04 2 |
| E14 | two fires of one side at one second | ETH up base and up w40 at +10 | S01 SHORT; S02 1; S03 CUSUM_AND_W_FORTY; S04 2 |
| E15 | a repeated row | ETH up at +10 written twice | S01 SHORT; S02 1; S03 CUSUM; S04 1 (the repeat is no second fire); flag DUPLICATE_ROW on the four |
| E16 | the first second of D | m = 00:00, ETH up at +0 | S01 SHORT; S02 1; S03 CUSUM; S04 1 |
| E17 | a W40 fire, down | ETH down at +10 in window w40 | S01 LONG; S02 0; S03 W_FORTY; S04 1 |
| E18 | three fires of one side at one second, written W40, base, W30 | ETH down w40, base, w30 at +10, in that file order | S01 LONG; S02 0; S03 CUSUM_AND_W_THIRTY_AND_W_FORTY (the order of the fids, not of the file); S04 3 |
| E19 | another coin fires at the same second | ETH up base and BBB up w30 at +10 | S03 CUSUM; S04 1 (twins are the fire's coin's) |
| E20 | two fires of the coin 0.01 s apart | ETH up base at +10, ETH up w30 at +10.01 | S03 CUSUM; S04 1 (t equal to the microsecond) |
| E21 | a fid naming another window than its trigger_type | a V2 row of ETH at +10 of trigger_type CUSUM_W30 (the planter names it ETH_<int t>_base) | S01, S03, S04 EMPTY NO_FIRE (mode V2); V-ALLMODES: S01 SHORT, S03 EMPTY BAD_INPUT (rule 10, OPEN-3 A), S04 1 |
| E22 | two fires of one side at one second, the second repeated | ETH up base and up w40 at +10; the w40 row written twice | S01 SHORT; S02 1 (the first fire's row: no flag, rule 6); S03 CUSUM_AND_W_FORTY; S04 2; flag DUPLICATE_ROW on S03 and S04 (rule 12) |

N1 to N8 (a producer built on another producer's values) do not apply: SIDE reads the fire's own row; its empty inputs are E4, E5, E6; a fire is never read before its t (rule 7: arr = t).

## 5. Test cases

| Test | For SIDE |
|---|---|
| T1 Edge cases | the 23 cases of EDGES_SIDE_V4.tsv planted as files (plant_Y_v4.py, a new root per run under judge_scratch/work_NAU/side) through code/prod_SIDE_v2.py by code/prove_SIDE_v2.py: every answer, flag, stamp and variant exact at at(fire, coin); on every case day(D) keyed by fid with one word fid=<fid> on every row (empty rows and variants too) and each row equal to at(its t, fid). Breaks, one rule at a time, in the prover's own process: SIDEFLIP (rule 4), MODE (rule 1), DUP (rule 3), TWOSIDES (rule 6), KINDSWAP (rule 10, both lines), SUFFIX (rule 10), TWINCOIN and TWINSECOND (rule 11, both lines), JOINORDER and JOINFLAG (rule 12), FIDDROP and FIDEMPTY (rule 13): each must fail |
| T2 The independent reading | code/oracle_SIDE_v3.py, written from this card only (the plant parsed by oracle_Y3_v2.parse), gives the same 23 answers: edges_check_v14.py --producer SIDE --tag SIDE --card ../registers/CARD_SIDE_V5.md --selftest |
| T3 The real days | 20 Jul, 21 Jul and 17 Sep 2026: every setting and variant at every fire against oracle_SIDE_v3.real(), the raw files read apart (the engine's layer2_fires with json, the replay's FIRES through the chain's index; no reader): value, reason, flags, as_of, known_at, stale, the fids in their order: 0 differ; S01, S02 and their variants equal to prod_SIDE_v1.day() (the fid word aside); the fids equal to prod_Y3_v4.day()'s fire rows |
| T4 Stamps and empties | every row of T3: the 8 stamps filled, known_at = t, max_staleness 0, stale false, an empty never 0, the fid word kept; the stamper refuses a value beside a reason and a known_at after as_of |
| T5 Same bytes | day(D) twice: the same hash, per day |
| T6 Scale and limits | the fires of each day by side, by kind and by twins (part 1) |

**Edition 5's results** (NAU, 6 Oct 2026; every log under judge_scratch/work_NAU/side; the runner's lanes Q_V1 to Q_V3).
- T1 (job 8530, rc 0, 5 s, peak 52 MB): code/prove_SIDE_v2.py (e6b700bfb495b658) --root work_NAU/side/plants_r1 --workers 2 --breaks ALL: "T1 SIDE: 23 cases planted (0.3 s) and run through prod_SIDE_v2 dcd25efb722cab55 from EDGES_SIDE_V4.tsv (at() at the fire; day() and the fid form on every case): PASS". BREAKS 12 of 12 caught (failures, cases): DUP 12, 2; FIDDROP 200, 20; FIDEMPTY 3, 2; JOINFLAG 2, 1; JOINORDER 1, 1; KINDSWAP 6, 6; MODE 15, 2; SIDEFLIP 13, 13; SUFFIX 1, 1; TWINCOIN 1, 1; TWINSECOND 1, 1; TWOSIDES 2, 1 (each run in the prover's own process, no pool: the spawn lesson).
- T2: edges_check_v14.py (e19171305bb52189) --producer SIDE --tag SIDE --selftest with code/oracle_SIDE_v3.py (cc0765e8414b9c37), SETTINGS_SIDE_V2 (f53016045a4f2dff), EDGES_SIDE_V4 (1b5119e3b630ea2c): on the draft of this card (parts 1 to 4 as here: work_NAU/side/CARD_SIDE_V5_draft2.md 1d28df6156697270, a small check in the workspace): SELFTEST: ALL EXPECTATIONS HOLD; EDGES SIDE: 23 cases, 4 settings: PASS. On this card: a runner job, its line in hb/NAU.txt. Edition 4's EG6 stayed open (hb 5 Oct 06:40:22Z: BAD_INPUT only a variant); here BAD_INPUT stands on its own line (part 2) and is proven where the plants can give it: V-ALLMODES of E4 and E21, through T1 and T2 alike.
- T3 (jobs 8531, 8532, 8533, rc 0, 1 to 3 s each, peak 208 to 244 MB; the reader's packs built from the raw files in each job's own folder work_NAU/side/packs_t3_<D>): every setting and variant at every fire against oracle_SIDE_v3.real() on the raw files read apart: 20260720 7,232 values (4 x (115 engine EXHAUSTION fires + 297 replay fires + 1,396 engine fires of every mode)), 20260721 6,680 (4 x (100 + 249 + 1,321)), 20260917 11,576 (4 x (213 + 296 + 2,385)): ALL EQUAL; FID: every row with one word fid=<its key>, the keys the raw files' fids in their order: PASS; S01, S02 and their 4 variants equal to prod_SIDE_v1.day() (04e9bd99e7136bde) row for row, the fid word aside, the manifests the same: SAME on the 3 days; the fids of S01 equal to prod_Y3_v4.day() (452c4814f13533da) S01's fire rows: 115, 100, 213: SAME (the fires exactly as SIDE v1 and Y3 read them).
- T4: 7,232, 6,680 and 11,576 values stamped, 0 faults (8 stamps, max_staleness 0, stale false, known_at = as_of = t, the fid word kept), 0 empty, the stamper refused 2 of 2 planted faults: PASS on the 3 days.
- T5: day() twice: 20260720 e0de0e12024616d9, 20260721 9325e15ada28faf3, 20260917 e410f3ec04c2b76e: SAME (day() 0.26 s, 0.26 s, 0.35 s).
- T6 (the scale): per day the fires, S03 CUSUM / W_THIRTY / W_FORTY, S01 SHORT / LONG, the fires with a twin (S04 2): 20 Jul 115: 52 / 36 / 27, 81 / 34, 6 (3 pairs); 21 Jul 100: 50 / 28 / 22, 65 / 35, 16 (8 pairs); 17 Sep 213: 99 / 65 / 49, 176 / 37, 2 (1 pair). Empty values: 0 on the 3 days (no bad dir, no repeat, no fid naming another window). Rows per day: 4 x (fires + replay fires + every-mode fires): 7,232, 6,680, 11,576.
- The driver (for the editions row, not a test of the producer): work_NAU/side/drive_day_SIDE_v2.py (45b58e3590ae5d98) wrote the 3 days into a test root EQUAL to T5 (job 8548: 20260720 7,232 rows on 47 coins, SIDE.tsv.gz 6b79a6f58bef38c4, text 741ce661fdf464f2; 20260721 6,680 rows on 50 coins, a7d65b35dc735658, 089d25344a2de269; 20260917 11,576 rows on 50 coins, ddcefebf3c36b115, 774a7dc8e3a466dc; 0 to 0.9 s) and stopped on BLD's 37-coin root (VOLAT_FOR work_BLD/root_phase1): the same rows, the manifest's two lines in the other order (job 8552: the manifest lists the sources by full path; the reader resolves the engine's link to /Volumes/Expansion and keeps the replay under the root). Its edition drive_day_SIDE_v2b.py (f00f264f6763ec47) hashes the manifest's lines in sorted order: the recorded T5 on every root. No roster is read: a 37-coin day has the 50-coin day's rows.

## 6. For the owner and the JUDGE

- Ruled by the JUDGE on NAU's FIRE card (CARD_FIRE_V2.md part 6), 6 Oct 2026 17:23Z: O6, one source per meaning: these facts go into SIDE, no producer FIRE; O1 A (the kind from the trigger_type, the fid's suffix checked: rule 10); O3 A (no row on a day with no engine file: rule 8); O4 A (twins joined by _AND_ in fid order: rule 12); O5 A (the twin count: S04). O2 (UP and DOWN for the trigger's side) does not arise: SIDE keeps S02 up 1 or 0.
- Open, applied at the recommendation: OPEN-1 A, OPEN-2 A, OPEN-3 A (part 3).
- Clock and fifths (the owner rules every new name): AT_FIRE and NO for S01 to S04, the rows in judge_scratch/work_NAU/side/CLOCK_FIFTHS_ROWS_SIDE_V2.tsv.
- The difference SIDE keeps from Y3 (rule 2, edition 1's): a CUSUM EXHAUSTION row with no valid dir is a fire with an empty side (Y3 drops every bad row). On the 3 test days and on the 5 days of CARD_FIRE_V2 there is no such row, so the two lists are the same fires (T3).
